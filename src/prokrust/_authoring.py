"""Connection identity and lossless connector ProtoJSON shared by both facades."""

import base64
import json
from dataclasses import dataclass

from ._model import checked_fields
from .api.v1alpha1.providers_pb2 import (
    ConnectionType,
    SourceConnectionRef,
)
from .api.v1alpha1.providers_pb2 import SourceSelector as WireSelector
from .api.v1alpha1.service_pb2 import Resource
from .models import ConnectionSpec, SourceSelector, _provider

SELECTOR_LIMIT = 64 * 1024
CONNECTION_LIMIT = 256 * 1024


def check_name(name: str) -> None:
    if not name.strip():
        raise ValueError("A resource name is required")


def checked_resource(
    resource: Resource, namespace: str, name: str, *, preview: bool = False
) -> Resource:
    if (
        resource.namespace != namespace
        or resource.name != name
        or not name.strip()
        or (preview and resource.uid != "")
        or (not preview and not resource.uid.strip())
    ):
        raise RuntimeError("Unexpected resource identity")
    return resource


def check_type(kind: ConnectionType) -> None:
    if (
        not isinstance(kind, ConnectionType)
        or not kind.api_version.strip()
        or not kind.kind.strip()
    ):
        raise ValueError("Expected a registered connection API version and kind")


def connection_ref(
    namespace: str, kind: ConnectionType, connection: Resource
) -> SourceConnectionRef:
    check_type(kind)
    if (
        connection.namespace != namespace
        or not connection.name.strip()
        or not connection.uid.strip()
        or connection.deletion_timestamp
    ):
        raise ValueError("Expected a current connection with a UID in this namespace")
    return SourceConnectionRef(type=kind, name=connection.name, uid=connection.uid)


def _invalid_constant(_: str):
    raise ValueError("Non-finite JSON number")


def json_object(data: bytes) -> dict:
    if not isinstance(data, bytes):
        raise ValueError("Expected UTF-8 JSON bytes")
    try:
        value = json.loads(data.decode("utf-8"), parse_constant=_invalid_constant)
    except (ValueError, RecursionError):
        raise ValueError("Invalid UTF-8 JSON object") from None
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def _encode(model, expected, limit: int) -> bytes:
    fields = checked_fields(model, expected)
    data = json.dumps(
        fields, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode()
    if len(data) > limit:
        raise ValueError("Provider payload exceeds the API limit")
    return data


def connection_spec(kind: ConnectionType, spec: ConnectionSpec) -> bytes:
    _, expected, _ = _provider(kind.api_version, kind.kind)
    return _encode(spec, expected, CONNECTION_LIMIT)


def selector_request(kind: ConnectionType, selector: SourceSelector) -> WireSelector:
    if type(selector) is not SourceSelector:
        raise TypeError("Expected a typed SourceSelector")
    version, _, expected = _provider(kind.api_version, kind.kind)
    if selector.schema_version != version:
        raise ValueError("Selector schema version does not match connection type")
    return WireSelector(
        schema_version=version,
        config_json=_encode(selector.config, expected, SELECTOR_LIMIT),
    )


@dataclass(frozen=True)
class SourceEntry:
    """A browse result. A selectable source can also have children."""

    display_name: str
    category: str
    selector: SourceSelector | None
    selectable: bool
    can_browse_children: bool | None


@dataclass(frozen=True)
class SourcePage:
    """One source page with the complete connector ProtoJSON preserved."""

    entries: tuple[SourceEntry, ...]
    next_page_token: bytes
    response_json: bytes


def source_page(data: bytes, previous: bytes, kind: ConnectionType) -> SourcePage:
    version, _, expected = _provider(kind.api_version, kind.kind)
    page = json_object(data)
    entries = []
    try:
        token = base64.b64decode(page.get("nextPageToken", ""), validate=True)
        for item in page.get("entries", []):
            selectable = item.get("selectable", False)
            children = item.get("canBrowseChildren")
            if not isinstance(selectable, bool) or (
                children is not None and not isinstance(children, bool)
            ):
                raise ValueError("Invalid source flags")
            selector = None
            if "selector" in item or selectable or children:
                raw = item["selector"]
                data_bytes = base64.b64decode(raw["canonicalJson"], validate=True)
                if raw["schemaVersion"] != version or len(data_bytes) > SELECTOR_LIMIT:
                    raise ValueError("Unsupported selector")
                selector = SourceSelector(
                    schema_version=version,
                    config=expected.model_validate_json(data_bytes),
                )
            entries.append(
                SourceEntry(
                    item.get("displayName", ""),
                    item.get("category", ""),
                    selector,
                    selectable,
                    children,
                )
            )
    except (ValueError, KeyError, TypeError, AttributeError):
        raise ValueError("Invalid connector source page") from None
    if token and token == previous:
        raise RuntimeError("Repeated source page token")
    return SourcePage(tuple(entries), token, data)
