from prokrust.api.v1alpha1 import service_pb2 as _service_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class ConnectionType(_message.Message):
    __slots__ = ("api_version", "kind")
    API_VERSION_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    api_version: str
    kind: str
    def __init__(self, api_version: _Optional[str] = ..., kind: _Optional[str] = ...) -> None: ...

class ListConnectorProvidersRequest(_message.Message):
    __slots__ = ("namespace",)
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    def __init__(self, namespace: _Optional[str] = ...) -> None: ...

class SelectorForm(_message.Message):
    __slots__ = ("schema_version", "default_for_new", "schema_json")
    SCHEMA_VERSION_FIELD_NUMBER: _ClassVar[int]
    DEFAULT_FOR_NEW_FIELD_NUMBER: _ClassVar[int]
    SCHEMA_JSON_FIELD_NUMBER: _ClassVar[int]
    schema_version: str
    default_for_new: bool
    schema_json: bytes
    def __init__(self, schema_version: _Optional[str] = ..., default_for_new: _Optional[bool] = ..., schema_json: _Optional[bytes] = ...) -> None: ...

class ConnectionForm(_message.Message):
    __slots__ = ("type", "plural", "schema_json", "display_name")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    PLURAL_FIELD_NUMBER: _ClassVar[int]
    SCHEMA_JSON_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_NAME_FIELD_NUMBER: _ClassVar[int]
    type: ConnectionType
    plural: str
    schema_json: bytes
    display_name: str
    def __init__(self, type: _Optional[_Union[ConnectionType, _Mapping]] = ..., plural: _Optional[str] = ..., schema_json: _Optional[bytes] = ..., display_name: _Optional[str] = ...) -> None: ...

class ConnectorProvider(_message.Message):
    __slots__ = ("id", "release", "enabled", "connections", "selectors", "capabilities", "display_name")
    ID_FIELD_NUMBER: _ClassVar[int]
    RELEASE_FIELD_NUMBER: _ClassVar[int]
    ENABLED_FIELD_NUMBER: _ClassVar[int]
    CONNECTIONS_FIELD_NUMBER: _ClassVar[int]
    SELECTORS_FIELD_NUMBER: _ClassVar[int]
    CAPABILITIES_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    release: str
    enabled: bool
    connections: _containers.RepeatedCompositeFieldContainer[ConnectionForm]
    selectors: _containers.RepeatedCompositeFieldContainer[SelectorForm]
    capabilities: _containers.RepeatedScalarFieldContainer[str]
    display_name: str
    def __init__(self, id: _Optional[str] = ..., release: _Optional[str] = ..., enabled: _Optional[bool] = ..., connections: _Optional[_Iterable[_Union[ConnectionForm, _Mapping]]] = ..., selectors: _Optional[_Iterable[_Union[SelectorForm, _Mapping]]] = ..., capabilities: _Optional[_Iterable[str]] = ..., display_name: _Optional[str] = ...) -> None: ...

class ListConnectorProvidersResponse(_message.Message):
    __slots__ = ("providers",)
    PROVIDERS_FIELD_NUMBER: _ClassVar[int]
    providers: _containers.RepeatedCompositeFieldContainer[ConnectorProvider]
    def __init__(self, providers: _Optional[_Iterable[_Union[ConnectorProvider, _Mapping]]] = ...) -> None: ...

class CreateSourceConnectionRequest(_message.Message):
    __slots__ = ("namespace", "type", "name", "spec_json")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    SPEC_JSON_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    type: ConnectionType
    name: str
    spec_json: bytes
    def __init__(self, namespace: _Optional[str] = ..., type: _Optional[_Union[ConnectionType, _Mapping]] = ..., name: _Optional[str] = ..., spec_json: _Optional[bytes] = ...) -> None: ...

class GetSourceConnectionRequest(_message.Message):
    __slots__ = ("namespace", "type", "name")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    type: ConnectionType
    name: str
    def __init__(self, namespace: _Optional[str] = ..., type: _Optional[_Union[ConnectionType, _Mapping]] = ..., name: _Optional[str] = ...) -> None: ...

class ListSourceConnectionsRequest(_message.Message):
    __slots__ = ("namespace", "type", "continue_token", "page_size")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    CONTINUE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    type: ConnectionType
    continue_token: str
    page_size: int
    def __init__(self, namespace: _Optional[str] = ..., type: _Optional[_Union[ConnectionType, _Mapping]] = ..., continue_token: _Optional[str] = ..., page_size: _Optional[int] = ...) -> None: ...

class ListSourceConnectionsResponse(_message.Message):
    __slots__ = ("connections", "continue_token")
    CONNECTIONS_FIELD_NUMBER: _ClassVar[int]
    CONTINUE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    connections: _containers.RepeatedCompositeFieldContainer[_service_pb2.Resource]
    continue_token: str
    def __init__(self, connections: _Optional[_Iterable[_Union[_service_pb2.Resource, _Mapping]]] = ..., continue_token: _Optional[str] = ...) -> None: ...

class DeleteSourceConnectionRequest(_message.Message):
    __slots__ = ("namespace", "type", "name", "uid", "resource_version")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    type: ConnectionType
    name: str
    uid: str
    resource_version: str
    def __init__(self, namespace: _Optional[str] = ..., type: _Optional[_Union[ConnectionType, _Mapping]] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., resource_version: _Optional[str] = ...) -> None: ...

class SourceConnectionRef(_message.Message):
    __slots__ = ("type", "name", "uid")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    type: ConnectionType
    name: str
    uid: str
    def __init__(self, type: _Optional[_Union[ConnectionType, _Mapping]] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ...) -> None: ...

class SourceSelector(_message.Message):
    __slots__ = ("schema_version", "config_json")
    SCHEMA_VERSION_FIELD_NUMBER: _ClassVar[int]
    CONFIG_JSON_FIELD_NUMBER: _ClassVar[int]
    schema_version: str
    config_json: bytes
    def __init__(self, schema_version: _Optional[str] = ..., config_json: _Optional[bytes] = ...) -> None: ...

class ProbeSourceConnectionRequest(_message.Message):
    __slots__ = ("namespace", "connection")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    CONNECTION_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    connection: SourceConnectionRef
    def __init__(self, namespace: _Optional[str] = ..., connection: _Optional[_Union[SourceConnectionRef, _Mapping]] = ...) -> None: ...

class BrowseConnectorSourcesRequest(_message.Message):
    __slots__ = ("namespace", "connection", "parent", "page_size", "page_token")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    CONNECTION_FIELD_NUMBER: _ClassVar[int]
    PARENT_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    connection: SourceConnectionRef
    parent: SourceSelector
    page_size: int
    page_token: bytes
    def __init__(self, namespace: _Optional[str] = ..., connection: _Optional[_Union[SourceConnectionRef, _Mapping]] = ..., parent: _Optional[_Union[SourceSelector, _Mapping]] = ..., page_size: _Optional[int] = ..., page_token: _Optional[bytes] = ...) -> None: ...

class InspectConnectorSourceRequest(_message.Message):
    __slots__ = ("namespace", "connection", "selector")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    CONNECTION_FIELD_NUMBER: _ClassVar[int]
    SELECTOR_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    connection: SourceConnectionRef
    selector: SourceSelector
    def __init__(self, namespace: _Optional[str] = ..., connection: _Optional[_Union[SourceConnectionRef, _Mapping]] = ..., selector: _Optional[_Union[SourceSelector, _Mapping]] = ...) -> None: ...

class ConnectorDiscoveryResponse(_message.Message):
    __slots__ = ("response_json",)
    RESPONSE_JSON_FIELD_NUMBER: _ClassVar[int]
    response_json: bytes
    def __init__(self, response_json: _Optional[bytes] = ...) -> None: ...
