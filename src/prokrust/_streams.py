"""Stream identity checks shared by both client interfaces."""

import hashlib
import re
from dataclasses import dataclass

from ._common import PublishedFile
from .api.v1alpha1 import service_pb2 as pb


@dataclass(frozen=True)
class LogTarget:
    """A pod and container listed for a particular workspace resource."""

    pod_name: str
    container: str
    phase: str
    kind: str
    namespace: str
    name: str
    uid: str


def watch_identity(namespace: str, resource: pb.Resource | str) -> dict[str, str]:
    if isinstance(resource, str):
        name, uid = resource, ""
    else:
        if resource.namespace != namespace:
            raise ValueError("Expected a resource in this workspace")
        name, uid = resource.name, resource.uid
    if not name.strip() or (uid and not uid.strip()):
        raise ValueError("Invalid watch identity")
    result = {"namespace": namespace, "name": name}
    if uid:
        result["uid"] = uid
    return result


def validate_event(
    event: pb.WatchResourceResponse, identity: dict[str, str], previous: int | None
) -> None:
    if not event.resource.uid.strip() or any(
        getattr(event.resource, key) != value for key, value in identity.items()
    ):
        raise RuntimeError("Watch resource identity changed")
    if previous is None:
        if event.type != pb.WATCH_EVENT_TYPE_SNAPSHOT:
            raise RuntimeError("Expected a watch snapshot")
        identity.setdefault("uid", event.resource.uid)
    elif previous == pb.WATCH_EVENT_TYPE_DELETED or event.type not in (
        pb.WATCH_EVENT_TYPE_MODIFIED,
        pb.WATCH_EVENT_TYPE_DELETED,
    ):
        raise RuntimeError("Unexpected watch event sequence")


def log_request(
    kind: str,
    identity: dict[str, str],
    target: LogTarget,
    tail_lines: int,
    follow: bool,
) -> pb.StreamLogsRequest:
    if (
        target.kind != kind
        or any(getattr(target, k) != v for k, v in identity.items())
        or not target.pod_name.strip()
        or not target.container.strip()
    ):
        raise ValueError("Expected a listed target for this resource")
    if not 0 <= tail_lines <= 10_000:
        raise ValueError("Tail lines must be 0..10000")
    return pb.StreamLogsRequest(
        **identity,
        pod_name=target.pod_name,
        container=target.container,
        tail_lines=tail_lines,
        follow=follow,
    )


class Download:
    """Buffer at most 16 MiB. The caller must consume the clean end before finish."""

    def __init__(self, identity: dict[str, str], entry: PublishedFile):
        self.size = entry.file.size_bytes
        self.digest = entry.file.digest
        self.filename = entry.file.filename
        self.media_type = entry.file.media_type
        if self.size > 16 * 1024 * 1024:
            raise ValueError("File exceeds 16 MiB")
        if not all(
            re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
            for digest in (entry.manifest_digest, self.digest)
        ):
            raise ValueError("Expected SHA-256 manifest and file digests")
        self.request = pb.DownloadArtifactFileRequest(
            **identity,
            manifest_digest=entry.manifest_digest,
            file_index=entry.file.index,
        )
        self._data = bytearray()
        self._seen = False

    def append(self, chunk: pb.DownloadArtifactFileResponse) -> None:
        if (
            chunk.manifest_digest != self.request.manifest_digest
            or not chunk.HasField("file")
            or chunk.file.index != self.request.file_index
            or chunk.file.size_bytes != self.size
            or chunk.file.digest != self.digest
            or chunk.file.filename != self.filename
            or chunk.file.media_type != self.media_type
        ):
            raise RuntimeError("Download identity mismatch")
        data = chunk.data
        if (
            chunk.offset != len(self._data)
            or len(data) > 64 * 1024
            or len(self._data) + len(data) > self.size
            or (not data and (self.size or self._seen))
        ):
            raise RuntimeError("Invalid download chunk size or offset")
        self._seen = True
        self._data.extend(data)

    def finish(self) -> bytes:
        if not self._seen or len(self._data) != self.size:
            raise RuntimeError("Incomplete download")
        if "sha256:" + hashlib.sha256(self._data).hexdigest() != self.digest:
            raise RuntimeError("Download checksum mismatch")
        return bytes(self._data)
