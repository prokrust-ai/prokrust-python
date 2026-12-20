"""Connection identity and lossless connector ProtoJSON shared by both facades."""

import base64
import json
from dataclasses import dataclass

from .api.v1alpha1.providers_pb2 import (
    ConnectionType,
    SourceConnectionRef,
    SourceSelector,
)
from .api.v1alpha1.service_pb2 import Resource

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


def json_object(data: bytes, limit: int | None = None) -> dict:
    if not isinstance(data, bytes) or (limit is not None and len(data) > limit):
        raise ValueError("Expected UTF-8 JSON bytes within the provider API limits")
    try:
        value = json.loads(data.decode("utf-8"), parse_constant=_invalid_constant)
    except (ValueError, RecursionError):
        raise ValueError("Invalid UTF-8 JSON object") from None
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def check_selector(selector: SourceSelector) -> None:
    if not isinstance(selector, SourceSelector) or not selector.schema_version.strip():
        raise ValueError("A versioned source selector is required")
    json_object(selector.config_json, SELECTOR_LIMIT)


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


def source_page(data: bytes, previous: bytes) -> SourcePage:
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
                selector = SourceSelector(
                    schema_version=raw["schemaVersion"],
                    config_json=base64.b64decode(raw["canonicalJson"], validate=True),
                )
                check_selector(selector)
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
