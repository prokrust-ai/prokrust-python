"""Validation and resource identity shared by both client interfaces."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from google.protobuf.struct_pb2 import Struct

from .api.v1alpha1.service_pb2 import ArtifactFile, CreateResourceRequest, Resource


class RunError(RuntimeError):
    def __init__(self, message: str, resource: Resource):
        super().__init__(message)
        self.resource = resource


@dataclass(frozen=True)
class PublishedFile:
    manifest_digest: str
    file: ArtifactFile


def positive(value: float) -> float:
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Timeout and polling interval must be positive and finite")
    return value


def check_value(value: object) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError("Spec keys must be strings")
            check_value(item)
    elif isinstance(value, list):
        for item in value:
            check_value(item)
    elif isinstance(value, (float, int)):
        if abs(value) > 2**53 - 1 and (isinstance(value, int) or value.is_integer()):
            raise ValueError("Spec contains an unsafe integer")
        if not math.isfinite(value):
            raise ValueError("Spec contains a non-finite number")
    elif value is not None and not isinstance(value, str):
        raise TypeError("Spec must contain JSON values")


def create_request(namespace: str, name: str, spec: dict) -> CreateResourceRequest:
    return CreateResourceRequest(namespace=namespace, name=name, spec=spec_object(spec))


def spec_object(spec: dict) -> Struct:
    if not isinstance(spec, dict):
        raise TypeError("Expected a JSON object for spec")
    check_value(spec)
    data = Struct()
    data.update(spec)
    return data


def succeeded(current: Resource, identity: dict[str, str]) -> bool:
    if (
        any(getattr(current, k) != v for k, v in identity.items())
        or current.deletion_timestamp
    ):
        raise RunError("Run replaced or deleting", current)
    status = dict(current.status)
    observed = status.get("observedGeneration")
    if (
        current.generation <= 0
        or current.generation > 2**53 - 1
        or isinstance(observed, bool)
        or observed != current.generation
    ):
        return False
    phase = status.get("phase")
    if phase in ("Cancelled", "Canceled", "Failed", "Deleting"):
        raise RunError(f"Run {phase}", current)
    return phase == "Succeeded"


class Config:
    def __init__(
        self,
        origin: str,
        namespace: str,
        ksa_token_file: str | Path | None,
        ksa_token: Callable[[], str] | None,
        timeout: float,
    ):
        url = urlsplit(origin)
        if (
            url.scheme != "https"
            or not url.hostname
            or url.username is not None
            or url.password is not None
            or url.path not in ("", "/")
            or url.query
            or url.fragment
            or not namespace.strip()
        ):
            raise ValueError("Expected an HTTPS origin and workspace namespace")
        if (ksa_token_file is None) == (ksa_token is None):
            raise ValueError("Specify exactly one KSA token file or callback")
        self.origin = origin.rstrip("/")
        self.namespace = namespace
        self.timeout = positive(timeout)
        if ksa_token_file is not None:
            path = Path(ksa_token_file)
            self._token = lambda: path.read_text(encoding="utf-8")
        else:
            assert ksa_token is not None
            self._token = ksa_token

    def headers(self) -> dict[str, str]:
        try:
            token = self._token().strip()
        except Exception:
            raise ValueError("Could not read KSA token") from None
        if not token or not token.isascii() or not token.isprintable() or " " in token:
            raise ValueError("Invalid KSA token")
        return {"Authorization": "Bearer " + token}

    def identity(self, run: Resource) -> dict[str, str]:
        if (
            not run.uid.strip()
            or not run.name.strip()
            or run.namespace != self.namespace
        ):
            raise ValueError("Expected a resource UID and name in this namespace")
        return {"namespace": self.namespace, "name": run.name, "uid": run.uid}
