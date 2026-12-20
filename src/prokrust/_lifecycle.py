"""Write preconditions, retry identities and explicit child removal for both clients."""

import re
import unicodedata
from dataclasses import dataclass, field
from threading import Lock

from ._common import Config, spec_object
from ._model import checked_fields
from .api.v1alpha1 import service_pb2 as pb
from .models import RetryResources

TITLE_KINDS = frozenset(
    {
        "PredictionQuery",
        "TrainingRun",
        "TrainingStudy",
        "Model",
        "PredictionRun",
        "InferenceEndpoint",
        "Table",
        "Graph",
        "TableSnapshot",
        "GraphSnapshot",
    }
)
REVIEW_KINDS = TITLE_KINDS | {
    "SnapshotBuild",
    "SnapshotPreparation",
    "BallistaCluster",
    "ProkrustPolicy",
    "ArtifactStore",
}


def versioned(config: Config, resource: pb.Resource) -> dict[str, str]:
    identity = config.identity(resource)
    if not resource.resource_version.strip():
        raise ValueError("A current resource version is required")
    return dict(identity, resource_version=resource.resource_version)


def checked(request, resource: pb.Resource) -> pb.Resource:
    if (
        resource.namespace != request.namespace
        or resource.name != request.name
        or resource.uid != request.uid
        or not resource.resource_version.strip()
    ):
        raise RuntimeError("Unexpected resource identity or missing version")
    return resource


def check_title(kind: str, title: str) -> None:
    if kind not in TITLE_KINDS or not isinstance(title, str):
        raise ValueError("Supply a supported kind and an explicit title")
    trimmed = title.strip()
    if len(trimmed) > 120 or any(
        unicodedata.category(c) in {"Cc", "Zl", "Zp"} for c in trimmed
    ):
        raise ValueError("Title must be one line of up to 120 characters")


def snapshot_request(
    config: Config,
    kind: str,
    resource: pb.Resource,
    request_id: str,
    resources: RetryResources | None,
    placement_template: str | None,
) -> pb.RetrySnapshotRequest:
    if kind not in ("TableSnapshot", "GraphSnapshot") or not re.fullmatch(
        "[a-z0-9-]{8,64}", request_id
    ):
        raise ValueError(
            "Expected TableSnapshot or GraphSnapshot and an 8–64 character ID using a-z, 0-9 and hyphens"
        )
    request = pb.RetrySnapshotRequest(
        **config.identity(resource), kind=kind, request_id=request_id
    )
    if resources is not None:
        request.resources.CopyFrom(
            spec_object(checked_fields(resources, RetryResources))
        )
    if placement_template is not None:
        if not isinstance(placement_template, str) or not placement_template.strip():
            raise ValueError("Missing placement template name")
        request.placement_template_ref.name = placement_template
    return request


def checked_build(request: pb.RetrySnapshotRequest, build: pb.Resource) -> pb.Resource:
    # The result is a new build. Check the snapshot UID inside its persisted request.
    intent = build.spec.fields["request"].struct_value.fields
    ref = intent["snapshotRef"].struct_value.fields
    if (
        build.namespace != request.namespace
        or not build.name.strip()
        or not build.uid.strip()
        or build.uid == request.uid
        or not build.resource_version.strip()
        or intent["requestId"].string_value != request.request_id
        or any(
            ref[k].string_value != getattr(request, k) for k in ("kind", "name", "uid")
        )
    ):
        raise RuntimeError("Build does not match the requested snapshot retry")
    return build


def preparation_request(
    config: Config,
    resource: pb.Resource,
    command_id: str,
    sequence: int,
    failed_build_refs: list[pb.BuildAttemptReference],
    resource_overrides: dict[str, RetryResources] | None,
) -> pb.RetrySnapshotPreparationRequest:
    if (
        not isinstance(command_id, str)
        or not command_id.strip()
        or not 8 <= len(command_id.encode()) <= 64
        or type(sequence) is not int
        or not 1 <= sequence <= 2**53 - 1
        or not 1 <= len(failed_build_refs) <= 65
    ):
        raise ValueError(
            "Expected an 8–64 byte command ID, a positive safe sequence and 1–65 failed builds"
        )
    seen = set()
    for ref in failed_build_refs:
        if (
            not isinstance(ref, pb.BuildAttemptReference)
            or not ref.name.strip()
            or not ref.uid.strip()
            or not ref.ordinal
            or ref.uid in seen
        ):
            raise ValueError("Expected unique failed builds with name, UID and ordinal")
        seen.add(ref.uid)
    request = pb.RetrySnapshotPreparationRequest(
        **versioned(config, resource),
        command_id=command_id,
        sequence=sequence,
        failed_build_refs=failed_build_refs,
    )
    if resource_overrides is not None:
        for step, spec in resource_overrides.items():
            if not step.strip():
                raise ValueError("Missing step in resource overrides")
            request.resource_overrides[step].CopyFrom(
                spec_object(checked_fields(spec, RetryResources))
            )
    return request


def deleted(
    request, response: pb.DeleteResourceResponse, *, connection: bool = False
) -> pb.DeleteResourceResponse:
    if not response.deletion_requested:
        raise RuntimeError("Missing deletion acknowledgement")
    if not connection or response.HasField("resource"):
        checked(request, response.resource)
    # Persisting a child deletion intent can advance the version. Ordinary
    # deletion returns the exact version checked by the server.
    if (
        not connection
        and not request.HasField("query_cascade")
        and not request.HasField("study_children")
        and response.resource.resource_version != request.resource_version
    ):
        raise RuntimeError("Unexpected deletion version")
    return response


def _check_children(children, *, study: bool) -> None:
    limit = 16 if study else 512
    kinds = (
        {"TrainingRun"}
        if study
        else {"TrainingRun", "TrainingStudy", "PredictionRun", "Model"}
    )
    if not 1 <= len(children) <= limit:
        raise ValueError(f"Expected 1–{limit} reviewed children")
    names = set()
    uids = set()
    for child in children:
        key = (child.kind, child.name)
        if (
            child.kind not in kinds
            or not child.name.strip()
            or not child.uid.strip()
            or key in names
            or child.uid in uids
        ):
            raise ValueError("Expected unique reviewed child identities")
        names.add(key)
        uids.add(child.uid)


@dataclass
class _Intent:
    # Shallow copies of a review must share its first submitted ID.
    lock: Lock = field(default_factory=Lock)
    request_id: str | None = None


class DeletionReview:
    """Inspect details before opting in to deletion of all reviewed children.

    Keep this review unchanged and submit it on the same client with one request ID.
    """

    def __init__(self, scope: object, kind: str, details: pb.ReviewDeletionResponse):
        self.details = details
        self._scope = scope
        self._kind = kind
        self._original = details.SerializeToString(deterministic=True)
        self._intent = _Intent()

    def _cascade(
        self, scope: object, kind: str, request_id: str
    ) -> pb.DeleteResourceRequest:
        if (
            not isinstance(request_id, str)
            or not 8 <= len(request_id) <= 64
            or not request_id.strip()
        ):
            raise ValueError("Expected an 8–64 character deletion request ID")
        if (
            scope is not self._scope
            or kind != self._kind
            or self.details.SerializeToString(deterministic=True) != self._original
        ):
            raise ValueError(
                "Expected an unchanged deletion review from this client for the selected kind"
            )
        review = pb.ReviewDeletionResponse.FromString(self._original)
        r = review.resource
        if not review.permissions_known or review.managed or r.deletion_timestamp:
            raise ValueError("Deletion review does not permit child removal")
        request = pb.DeleteResourceRequest(
            namespace=r.namespace,
            name=r.name,
            uid=r.uid,
            resource_version=r.resource_version,
        )
        study = kind == "TrainingStudy"
        if study:
            if not review.allowed or review.HasField("query_cascade"):
                raise ValueError(
                    "Study child removal requires an approved study review"
                )
            selected = review.study_children
            intent = request.study_children
        else:
            # The presence of query children can itself block ordinary deletion.
            if review.HasField("study_children") or review.query_cascade.blockers:
                raise ValueError("Query cascade requires a review without blockers")
            selected = review.query_cascade
            intent = request.query_cascade
        if not selected.permissions_known or not selected.allowed:
            raise ValueError("Missing approval for child deletion")
        _check_children(selected.children, study=study)
        intent.request_id = request_id
        intent.children.extend(selected.children)
        with self._intent.lock:
            if self._intent.request_id and self._intent.request_id != request_id:
                raise ValueError("Use the original deletion request ID for this review")
            self._intent.request_id = request_id
        return request
