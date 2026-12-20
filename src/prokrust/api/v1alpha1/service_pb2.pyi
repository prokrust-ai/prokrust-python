from google.protobuf import struct_pb2 as _struct_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class WatchEventType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    WATCH_EVENT_TYPE_UNSPECIFIED: _ClassVar[WatchEventType]
    WATCH_EVENT_TYPE_SNAPSHOT: _ClassVar[WatchEventType]
    WATCH_EVENT_TYPE_MODIFIED: _ClassVar[WatchEventType]
    WATCH_EVENT_TYPE_DELETED: _ClassVar[WatchEventType]

class CancellationDisposition(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    CANCELLATION_DISPOSITION_UNSPECIFIED: _ClassVar[CancellationDisposition]
    CANCELLATION_DISPOSITION_REQUESTED: _ClassVar[CancellationDisposition]
    CANCELLATION_DISPOSITION_ALREADY_TERMINAL: _ClassVar[CancellationDisposition]
    CANCELLATION_DISPOSITION_TOO_LATE: _ClassVar[CancellationDisposition]

class ActivityEdgeKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ACTIVITY_EDGE_KIND_UNSPECIFIED: _ClassVar[ActivityEdgeKind]
    ACTIVITY_EDGE_KIND_OWNS: _ClassVar[ActivityEdgeKind]
    ACTIVITY_EDGE_KIND_DEPENDS_ON: _ClassVar[ActivityEdgeKind]
    ACTIVITY_EDGE_KIND_REUSED_INPUT: _ClassVar[ActivityEdgeKind]
WATCH_EVENT_TYPE_UNSPECIFIED: WatchEventType
WATCH_EVENT_TYPE_SNAPSHOT: WatchEventType
WATCH_EVENT_TYPE_MODIFIED: WatchEventType
WATCH_EVENT_TYPE_DELETED: WatchEventType
CANCELLATION_DISPOSITION_UNSPECIFIED: CancellationDisposition
CANCELLATION_DISPOSITION_REQUESTED: CancellationDisposition
CANCELLATION_DISPOSITION_ALREADY_TERMINAL: CancellationDisposition
CANCELLATION_DISPOSITION_TOO_LATE: CancellationDisposition
ACTIVITY_EDGE_KIND_UNSPECIFIED: ActivityEdgeKind
ACTIVITY_EDGE_KIND_OWNS: ActivityEdgeKind
ACTIVITY_EDGE_KIND_DEPENDS_ON: ActivityEdgeKind
ACTIVITY_EDGE_KIND_REUSED_INPUT: ActivityEdgeKind

class Resource(_message.Message):
    __slots__ = ("namespace", "name", "uid", "resource_version", "generation", "spec", "status", "labels", "annotations", "creation_timestamp", "deletion_timestamp")
    class LabelsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class AnnotationsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    GENERATION_FIELD_NUMBER: _ClassVar[int]
    SPEC_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    LABELS_FIELD_NUMBER: _ClassVar[int]
    ANNOTATIONS_FIELD_NUMBER: _ClassVar[int]
    CREATION_TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    DELETION_TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    resource_version: str
    generation: int
    spec: _struct_pb2.Struct
    status: _struct_pb2.Struct
    labels: _containers.ScalarMap[str, str]
    annotations: _containers.ScalarMap[str, str]
    creation_timestamp: str
    deletion_timestamp: str
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., resource_version: _Optional[str] = ..., generation: _Optional[int] = ..., spec: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., status: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., labels: _Optional[_Mapping[str, str]] = ..., annotations: _Optional[_Mapping[str, str]] = ..., creation_timestamp: _Optional[str] = ..., deletion_timestamp: _Optional[str] = ...) -> None: ...

class CreateResourceRequest(_message.Message):
    __slots__ = ("namespace", "name", "spec")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    SPEC_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    spec: _struct_pb2.Struct
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., spec: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ...) -> None: ...

class UpdateResourceRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "resource_version", "spec")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    SPEC_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    resource_version: str
    spec: _struct_pb2.Struct
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., resource_version: _Optional[str] = ..., spec: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ...) -> None: ...

class SetResourceTitleRequest(_message.Message):
    __slots__ = ("kind", "namespace", "name", "uid", "resource_version", "title")
    KIND_FIELD_NUMBER: _ClassVar[int]
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    kind: str
    namespace: str
    name: str
    uid: str
    resource_version: str
    title: str
    def __init__(self, kind: _Optional[str] = ..., namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., resource_version: _Optional[str] = ..., title: _Optional[str] = ...) -> None: ...

class GetResourceRequest(_message.Message):
    __slots__ = ("namespace", "name")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ...) -> None: ...

class ListResourcesRequest(_message.Message):
    __slots__ = ("namespace", "page_size", "page_token")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    page_size: int
    page_token: str
    def __init__(self, namespace: _Optional[str] = ..., page_size: _Optional[int] = ..., page_token: _Optional[str] = ...) -> None: ...

class ListResourcesResponse(_message.Message):
    __slots__ = ("resources", "next_page_token", "resource_version")
    RESOURCES_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    resources: _containers.RepeatedCompositeFieldContainer[Resource]
    next_page_token: str
    resource_version: str
    def __init__(self, resources: _Optional[_Iterable[_Union[Resource, _Mapping]]] = ..., next_page_token: _Optional[str] = ..., resource_version: _Optional[str] = ...) -> None: ...

class WatchResourceRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ...) -> None: ...

class WatchResourceResponse(_message.Message):
    __slots__ = ("type", "resource")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_FIELD_NUMBER: _ClassVar[int]
    type: WatchEventType
    resource: Resource
    def __init__(self, type: _Optional[_Union[WatchEventType, str]] = ..., resource: _Optional[_Union[Resource, _Mapping]] = ...) -> None: ...

class CancelResourceRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "resource_version")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    resource_version: str
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., resource_version: _Optional[str] = ...) -> None: ...

class DeleteResourceRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "resource_version", "study_children", "query_cascade")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    STUDY_CHILDREN_FIELD_NUMBER: _ClassVar[int]
    QUERY_CASCADE_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    resource_version: str
    study_children: StudyChildDeletionRequest
    query_cascade: QueryCascadeRequest
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., resource_version: _Optional[str] = ..., study_children: _Optional[_Union[StudyChildDeletionRequest, _Mapping]] = ..., query_cascade: _Optional[_Union[QueryCascadeRequest, _Mapping]] = ...) -> None: ...

class QueryCascadeRequest(_message.Message):
    __slots__ = ("request_id", "children")
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    CHILDREN_FIELD_NUMBER: _ClassVar[int]
    request_id: str
    children: _containers.RepeatedCompositeFieldContainer[ResourceReference]
    def __init__(self, request_id: _Optional[str] = ..., children: _Optional[_Iterable[_Union[ResourceReference, _Mapping]]] = ...) -> None: ...

class StudyChildDeletionRequest(_message.Message):
    __slots__ = ("request_id", "children")
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    CHILDREN_FIELD_NUMBER: _ClassVar[int]
    request_id: str
    children: _containers.RepeatedCompositeFieldContainer[ResourceReference]
    def __init__(self, request_id: _Optional[str] = ..., children: _Optional[_Iterable[_Union[ResourceReference, _Mapping]]] = ...) -> None: ...

class DeleteResourceResponse(_message.Message):
    __slots__ = ("resource", "deletion_requested")
    RESOURCE_FIELD_NUMBER: _ClassVar[int]
    DELETION_REQUESTED_FIELD_NUMBER: _ClassVar[int]
    resource: Resource
    deletion_requested: bool
    def __init__(self, resource: _Optional[_Union[Resource, _Mapping]] = ..., deletion_requested: _Optional[bool] = ...) -> None: ...

class ReviewDeletionRequest(_message.Message):
    __slots__ = ("namespace", "kind", "name", "uid")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    kind: str
    name: str
    uid: str
    def __init__(self, namespace: _Optional[str] = ..., kind: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ...) -> None: ...

class ResourceReference(_message.Message):
    __slots__ = ("kind", "name", "uid")
    KIND_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    kind: str
    name: str
    uid: str
    def __init__(self, kind: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ...) -> None: ...

class ReviewDeletionResponse(_message.Message):
    __slots__ = ("resource", "dependants", "allowed", "permissions_known", "reason", "managed", "finalizers", "retention_notice", "study_children", "query_cascade")
    RESOURCE_FIELD_NUMBER: _ClassVar[int]
    DEPENDANTS_FIELD_NUMBER: _ClassVar[int]
    ALLOWED_FIELD_NUMBER: _ClassVar[int]
    PERMISSIONS_KNOWN_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    MANAGED_FIELD_NUMBER: _ClassVar[int]
    FINALIZERS_FIELD_NUMBER: _ClassVar[int]
    RETENTION_NOTICE_FIELD_NUMBER: _ClassVar[int]
    STUDY_CHILDREN_FIELD_NUMBER: _ClassVar[int]
    QUERY_CASCADE_FIELD_NUMBER: _ClassVar[int]
    resource: Resource
    dependants: _containers.RepeatedCompositeFieldContainer[ResourceReference]
    allowed: bool
    permissions_known: bool
    reason: str
    managed: bool
    finalizers: _containers.RepeatedScalarFieldContainer[str]
    retention_notice: str
    study_children: StudyChildDeletionReview
    query_cascade: QueryCascadeReview
    def __init__(self, resource: _Optional[_Union[Resource, _Mapping]] = ..., dependants: _Optional[_Iterable[_Union[ResourceReference, _Mapping]]] = ..., allowed: _Optional[bool] = ..., permissions_known: _Optional[bool] = ..., reason: _Optional[str] = ..., managed: _Optional[bool] = ..., finalizers: _Optional[_Iterable[str]] = ..., retention_notice: _Optional[str] = ..., study_children: _Optional[_Union[StudyChildDeletionReview, _Mapping]] = ..., query_cascade: _Optional[_Union[QueryCascadeReview, _Mapping]] = ...) -> None: ...

class QueryCascadeReview(_message.Message):
    __slots__ = ("children", "active_count", "allowed", "permissions_known", "reason", "blockers")
    CHILDREN_FIELD_NUMBER: _ClassVar[int]
    ACTIVE_COUNT_FIELD_NUMBER: _ClassVar[int]
    ALLOWED_FIELD_NUMBER: _ClassVar[int]
    PERMISSIONS_KNOWN_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    BLOCKERS_FIELD_NUMBER: _ClassVar[int]
    children: _containers.RepeatedCompositeFieldContainer[ResourceReference]
    active_count: int
    allowed: bool
    permissions_known: bool
    reason: str
    blockers: _containers.RepeatedCompositeFieldContainer[ResourceReference]
    def __init__(self, children: _Optional[_Iterable[_Union[ResourceReference, _Mapping]]] = ..., active_count: _Optional[int] = ..., allowed: _Optional[bool] = ..., permissions_known: _Optional[bool] = ..., reason: _Optional[str] = ..., blockers: _Optional[_Iterable[_Union[ResourceReference, _Mapping]]] = ...) -> None: ...

class StudyChildDeletionReview(_message.Message):
    __slots__ = ("children", "active_count", "allowed", "permissions_known", "reason")
    CHILDREN_FIELD_NUMBER: _ClassVar[int]
    ACTIVE_COUNT_FIELD_NUMBER: _ClassVar[int]
    ALLOWED_FIELD_NUMBER: _ClassVar[int]
    PERMISSIONS_KNOWN_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    children: _containers.RepeatedCompositeFieldContainer[ResourceReference]
    active_count: int
    allowed: bool
    permissions_known: bool
    reason: str
    def __init__(self, children: _Optional[_Iterable[_Union[ResourceReference, _Mapping]]] = ..., active_count: _Optional[int] = ..., allowed: _Optional[bool] = ..., permissions_known: _Optional[bool] = ..., reason: _Optional[str] = ...) -> None: ...

class ListLogTargetsRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ...) -> None: ...

class LogTarget(_message.Message):
    __slots__ = ("pod_name", "container", "phase")
    POD_NAME_FIELD_NUMBER: _ClassVar[int]
    CONTAINER_FIELD_NUMBER: _ClassVar[int]
    PHASE_FIELD_NUMBER: _ClassVar[int]
    pod_name: str
    container: str
    phase: str
    def __init__(self, pod_name: _Optional[str] = ..., container: _Optional[str] = ..., phase: _Optional[str] = ...) -> None: ...

class ListLogTargetsResponse(_message.Message):
    __slots__ = ("targets",)
    TARGETS_FIELD_NUMBER: _ClassVar[int]
    targets: _containers.RepeatedCompositeFieldContainer[LogTarget]
    def __init__(self, targets: _Optional[_Iterable[_Union[LogTarget, _Mapping]]] = ...) -> None: ...

class StreamLogsRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "pod_name", "container", "tail_lines", "follow")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    POD_NAME_FIELD_NUMBER: _ClassVar[int]
    CONTAINER_FIELD_NUMBER: _ClassVar[int]
    TAIL_LINES_FIELD_NUMBER: _ClassVar[int]
    FOLLOW_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    pod_name: str
    container: str
    tail_lines: int
    follow: bool
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., pod_name: _Optional[str] = ..., container: _Optional[str] = ..., tail_lines: _Optional[int] = ..., follow: _Optional[bool] = ...) -> None: ...

class StreamLogsResponse(_message.Message):
    __slots__ = ("pod_name", "container", "line")
    POD_NAME_FIELD_NUMBER: _ClassVar[int]
    CONTAINER_FIELD_NUMBER: _ClassVar[int]
    LINE_FIELD_NUMBER: _ClassVar[int]
    pod_name: str
    container: str
    line: str
    def __init__(self, pod_name: _Optional[str] = ..., container: _Optional[str] = ..., line: _Optional[str] = ...) -> None: ...

class GetArtifactRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ...) -> None: ...

class ListArtifactFilesRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "offset", "page_size")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    offset: int
    page_size: int
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., offset: _Optional[int] = ..., page_size: _Optional[int] = ...) -> None: ...

class ArtifactFile(_message.Message):
    __slots__ = ("index", "filename", "media_type", "size_bytes", "digest")
    INDEX_FIELD_NUMBER: _ClassVar[int]
    FILENAME_FIELD_NUMBER: _ClassVar[int]
    MEDIA_TYPE_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    DIGEST_FIELD_NUMBER: _ClassVar[int]
    index: int
    filename: str
    media_type: str
    size_bytes: int
    digest: str
    def __init__(self, index: _Optional[int] = ..., filename: _Optional[str] = ..., media_type: _Optional[str] = ..., size_bytes: _Optional[int] = ..., digest: _Optional[str] = ...) -> None: ...

class ListArtifactFilesResponse(_message.Message):
    __slots__ = ("manifest_digest", "files", "next_offset", "has_more")
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    FILES_FIELD_NUMBER: _ClassVar[int]
    NEXT_OFFSET_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    manifest_digest: str
    files: _containers.RepeatedCompositeFieldContainer[ArtifactFile]
    next_offset: int
    has_more: bool
    def __init__(self, manifest_digest: _Optional[str] = ..., files: _Optional[_Iterable[_Union[ArtifactFile, _Mapping]]] = ..., next_offset: _Optional[int] = ..., has_more: _Optional[bool] = ...) -> None: ...

class PreviewArtifactRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "manifest_digest", "file_index", "row_offset", "row_limit", "max_bytes")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    FILE_INDEX_FIELD_NUMBER: _ClassVar[int]
    ROW_OFFSET_FIELD_NUMBER: _ClassVar[int]
    ROW_LIMIT_FIELD_NUMBER: _ClassVar[int]
    MAX_BYTES_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    manifest_digest: str
    file_index: int
    row_offset: int
    row_limit: int
    max_bytes: int
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., manifest_digest: _Optional[str] = ..., file_index: _Optional[int] = ..., row_offset: _Optional[int] = ..., row_limit: _Optional[int] = ..., max_bytes: _Optional[int] = ...) -> None: ...

class PreviewColumn(_message.Message):
    __slots__ = ("name", "data_type", "nullable")
    NAME_FIELD_NUMBER: _ClassVar[int]
    DATA_TYPE_FIELD_NUMBER: _ClassVar[int]
    NULLABLE_FIELD_NUMBER: _ClassVar[int]
    name: str
    data_type: str
    nullable: bool
    def __init__(self, name: _Optional[str] = ..., data_type: _Optional[str] = ..., nullable: _Optional[bool] = ...) -> None: ...

class PreviewValue(_message.Message):
    __slots__ = ("is_null", "text", "items")
    IS_NULL_FIELD_NUMBER: _ClassVar[int]
    TEXT_FIELD_NUMBER: _ClassVar[int]
    ITEMS_FIELD_NUMBER: _ClassVar[int]
    is_null: bool
    text: str
    items: _containers.RepeatedCompositeFieldContainer[PreviewValue]
    def __init__(self, is_null: _Optional[bool] = ..., text: _Optional[str] = ..., items: _Optional[_Iterable[_Union[PreviewValue, _Mapping]]] = ...) -> None: ...

class PreviewRow(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedCompositeFieldContainer[PreviewValue]
    def __init__(self, values: _Optional[_Iterable[_Union[PreviewValue, _Mapping]]] = ...) -> None: ...

class PreviewArtifactResponse(_message.Message):
    __slots__ = ("manifest_digest", "file", "columns", "rows", "total_rows", "next_row_offset", "has_more")
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    FILE_FIELD_NUMBER: _ClassVar[int]
    COLUMNS_FIELD_NUMBER: _ClassVar[int]
    ROWS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_ROWS_FIELD_NUMBER: _ClassVar[int]
    NEXT_ROW_OFFSET_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    manifest_digest: str
    file: ArtifactFile
    columns: _containers.RepeatedCompositeFieldContainer[PreviewColumn]
    rows: _containers.RepeatedCompositeFieldContainer[PreviewRow]
    total_rows: int
    next_row_offset: int
    has_more: bool
    def __init__(self, manifest_digest: _Optional[str] = ..., file: _Optional[_Union[ArtifactFile, _Mapping]] = ..., columns: _Optional[_Iterable[_Union[PreviewColumn, _Mapping]]] = ..., rows: _Optional[_Iterable[_Union[PreviewRow, _Mapping]]] = ..., total_rows: _Optional[int] = ..., next_row_offset: _Optional[int] = ..., has_more: _Optional[bool] = ...) -> None: ...

class PreviewTableRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "resource_version", "row_limit", "max_bytes")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    ROW_LIMIT_FIELD_NUMBER: _ClassVar[int]
    MAX_BYTES_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    resource_version: str
    row_limit: int
    max_bytes: int
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., resource_version: _Optional[str] = ..., row_limit: _Optional[int] = ..., max_bytes: _Optional[int] = ...) -> None: ...

class SourcePreviewObject(_message.Message):
    __slots__ = ("key", "version_id", "etag", "size_bytes")
    KEY_FIELD_NUMBER: _ClassVar[int]
    VERSION_ID_FIELD_NUMBER: _ClassVar[int]
    ETAG_FIELD_NUMBER: _ClassVar[int]
    SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    key: str
    version_id: str
    etag: str
    size_bytes: int
    def __init__(self, key: _Optional[str] = ..., version_id: _Optional[str] = ..., etag: _Optional[str] = ..., size_bytes: _Optional[int] = ...) -> None: ...

class PreviewTableResponse(_message.Message):
    __slots__ = ("columns", "rows", "source_path", "objects", "ready_marker", "retrieved_at", "truncated")
    COLUMNS_FIELD_NUMBER: _ClassVar[int]
    ROWS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_PATH_FIELD_NUMBER: _ClassVar[int]
    OBJECTS_FIELD_NUMBER: _ClassVar[int]
    READY_MARKER_FIELD_NUMBER: _ClassVar[int]
    RETRIEVED_AT_FIELD_NUMBER: _ClassVar[int]
    TRUNCATED_FIELD_NUMBER: _ClassVar[int]
    columns: _containers.RepeatedCompositeFieldContainer[PreviewColumn]
    rows: _containers.RepeatedCompositeFieldContainer[PreviewRow]
    source_path: str
    objects: _containers.RepeatedCompositeFieldContainer[SourcePreviewObject]
    ready_marker: SourcePreviewObject
    retrieved_at: str
    truncated: bool
    def __init__(self, columns: _Optional[_Iterable[_Union[PreviewColumn, _Mapping]]] = ..., rows: _Optional[_Iterable[_Union[PreviewRow, _Mapping]]] = ..., source_path: _Optional[str] = ..., objects: _Optional[_Iterable[_Union[SourcePreviewObject, _Mapping]]] = ..., ready_marker: _Optional[_Union[SourcePreviewObject, _Mapping]] = ..., retrieved_at: _Optional[str] = ..., truncated: _Optional[bool] = ...) -> None: ...

class InspectSourceRequest(_message.Message):
    __slots__ = ("namespace", "connection_name", "connection_uid", "connection_resource_version", "path", "format", "read_options", "discovery", "row_limit", "max_bytes", "accepted_table_spec", "connection_kind", "lakehouse", "catalog_browse", "page_token")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    CONNECTION_NAME_FIELD_NUMBER: _ClassVar[int]
    CONNECTION_UID_FIELD_NUMBER: _ClassVar[int]
    CONNECTION_RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    PATH_FIELD_NUMBER: _ClassVar[int]
    FORMAT_FIELD_NUMBER: _ClassVar[int]
    READ_OPTIONS_FIELD_NUMBER: _ClassVar[int]
    DISCOVERY_FIELD_NUMBER: _ClassVar[int]
    ROW_LIMIT_FIELD_NUMBER: _ClassVar[int]
    MAX_BYTES_FIELD_NUMBER: _ClassVar[int]
    ACCEPTED_TABLE_SPEC_FIELD_NUMBER: _ClassVar[int]
    CONNECTION_KIND_FIELD_NUMBER: _ClassVar[int]
    LAKEHOUSE_FIELD_NUMBER: _ClassVar[int]
    CATALOG_BROWSE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    connection_name: str
    connection_uid: str
    connection_resource_version: str
    path: str
    format: str
    read_options: _struct_pb2.Struct
    discovery: _struct_pb2.Struct
    row_limit: int
    max_bytes: int
    accepted_table_spec: _struct_pb2.Struct
    connection_kind: str
    lakehouse: _struct_pb2.Struct
    catalog_browse: str
    page_token: str
    def __init__(self, namespace: _Optional[str] = ..., connection_name: _Optional[str] = ..., connection_uid: _Optional[str] = ..., connection_resource_version: _Optional[str] = ..., path: _Optional[str] = ..., format: _Optional[str] = ..., read_options: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., discovery: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., row_limit: _Optional[int] = ..., max_bytes: _Optional[int] = ..., accepted_table_spec: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., connection_kind: _Optional[str] = ..., lakehouse: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., catalog_browse: _Optional[str] = ..., page_token: _Optional[str] = ...) -> None: ...

class SourceColumn(_message.Message):
    __slots__ = ("source_name", "source_position", "source_type", "proposed_name", "physical_type", "nullable", "needs_review", "review_reason")
    SOURCE_NAME_FIELD_NUMBER: _ClassVar[int]
    SOURCE_POSITION_FIELD_NUMBER: _ClassVar[int]
    SOURCE_TYPE_FIELD_NUMBER: _ClassVar[int]
    PROPOSED_NAME_FIELD_NUMBER: _ClassVar[int]
    PHYSICAL_TYPE_FIELD_NUMBER: _ClassVar[int]
    NULLABLE_FIELD_NUMBER: _ClassVar[int]
    NEEDS_REVIEW_FIELD_NUMBER: _ClassVar[int]
    REVIEW_REASON_FIELD_NUMBER: _ClassVar[int]
    source_name: str
    source_position: int
    source_type: str
    proposed_name: str
    physical_type: str
    nullable: bool
    needs_review: bool
    review_reason: str
    def __init__(self, source_name: _Optional[str] = ..., source_position: _Optional[int] = ..., source_type: _Optional[str] = ..., proposed_name: _Optional[str] = ..., physical_type: _Optional[str] = ..., nullable: _Optional[bool] = ..., needs_review: _Optional[bool] = ..., review_reason: _Optional[str] = ...) -> None: ...

class InspectSourceResponse(_message.Message):
    __slots__ = ("columns", "raw_rows", "normalized_rows", "objects", "proposed_table_spec", "warnings", "truncated", "sampled_rows", "sampled_objects", "retrieved_at", "resolved_format", "resolved_read_options", "lakehouse_snapshot", "catalog_entries", "next_page_token")
    COLUMNS_FIELD_NUMBER: _ClassVar[int]
    RAW_ROWS_FIELD_NUMBER: _ClassVar[int]
    NORMALIZED_ROWS_FIELD_NUMBER: _ClassVar[int]
    OBJECTS_FIELD_NUMBER: _ClassVar[int]
    PROPOSED_TABLE_SPEC_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    TRUNCATED_FIELD_NUMBER: _ClassVar[int]
    SAMPLED_ROWS_FIELD_NUMBER: _ClassVar[int]
    SAMPLED_OBJECTS_FIELD_NUMBER: _ClassVar[int]
    RETRIEVED_AT_FIELD_NUMBER: _ClassVar[int]
    RESOLVED_FORMAT_FIELD_NUMBER: _ClassVar[int]
    RESOLVED_READ_OPTIONS_FIELD_NUMBER: _ClassVar[int]
    LAKEHOUSE_SNAPSHOT_FIELD_NUMBER: _ClassVar[int]
    CATALOG_ENTRIES_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    columns: _containers.RepeatedCompositeFieldContainer[SourceColumn]
    raw_rows: _containers.RepeatedCompositeFieldContainer[PreviewRow]
    normalized_rows: _containers.RepeatedCompositeFieldContainer[PreviewRow]
    objects: _containers.RepeatedCompositeFieldContainer[SourcePreviewObject]
    proposed_table_spec: _struct_pb2.Struct
    warnings: _containers.RepeatedScalarFieldContainer[str]
    truncated: bool
    sampled_rows: int
    sampled_objects: int
    retrieved_at: str
    resolved_format: str
    resolved_read_options: _struct_pb2.Struct
    lakehouse_snapshot: _struct_pb2.Struct
    catalog_entries: _containers.RepeatedScalarFieldContainer[str]
    next_page_token: str
    def __init__(self, columns: _Optional[_Iterable[_Union[SourceColumn, _Mapping]]] = ..., raw_rows: _Optional[_Iterable[_Union[PreviewRow, _Mapping]]] = ..., normalized_rows: _Optional[_Iterable[_Union[PreviewRow, _Mapping]]] = ..., objects: _Optional[_Iterable[_Union[SourcePreviewObject, _Mapping]]] = ..., proposed_table_spec: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., warnings: _Optional[_Iterable[str]] = ..., truncated: _Optional[bool] = ..., sampled_rows: _Optional[int] = ..., sampled_objects: _Optional[int] = ..., retrieved_at: _Optional[str] = ..., resolved_format: _Optional[str] = ..., resolved_read_options: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., lakehouse_snapshot: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., catalog_entries: _Optional[_Iterable[str]] = ..., next_page_token: _Optional[str] = ...) -> None: ...

class GetConversionReportRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "manifest_digest", "report_index")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    REPORT_INDEX_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    manifest_digest: str
    report_index: int
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., manifest_digest: _Optional[str] = ..., report_index: _Optional[int] = ...) -> None: ...

class ConversionReportResponse(_message.Message):
    __slots__ = ("manifest_digest", "report_digest", "report_json", "truncated", "total_reports")
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    REPORT_DIGEST_FIELD_NUMBER: _ClassVar[int]
    REPORT_JSON_FIELD_NUMBER: _ClassVar[int]
    TRUNCATED_FIELD_NUMBER: _ClassVar[int]
    TOTAL_REPORTS_FIELD_NUMBER: _ClassVar[int]
    manifest_digest: str
    report_digest: str
    report_json: str
    truncated: bool
    total_reports: int
    def __init__(self, manifest_digest: _Optional[str] = ..., report_digest: _Optional[str] = ..., report_json: _Optional[str] = ..., truncated: _Optional[bool] = ..., total_reports: _Optional[int] = ...) -> None: ...

class DownloadArtifactFileRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "manifest_digest", "file_index")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    FILE_INDEX_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    manifest_digest: str
    file_index: int
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., manifest_digest: _Optional[str] = ..., file_index: _Optional[int] = ...) -> None: ...

class DownloadArtifactFileResponse(_message.Message):
    __slots__ = ("manifest_digest", "file", "offset", "data")
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    FILE_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    DATA_FIELD_NUMBER: _ClassVar[int]
    manifest_digest: str
    file: ArtifactFile
    offset: int
    data: bytes
    def __init__(self, manifest_digest: _Optional[str] = ..., file: _Optional[_Union[ArtifactFile, _Mapping]] = ..., offset: _Optional[int] = ..., data: _Optional[bytes] = ...) -> None: ...

class TrainingReportResponse(_message.Message):
    __slots__ = ("manifest_digest", "report_digest", "training_run_uid", "evaluation_mode", "contract_version", "report_json")
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    REPORT_DIGEST_FIELD_NUMBER: _ClassVar[int]
    TRAINING_RUN_UID_FIELD_NUMBER: _ClassVar[int]
    EVALUATION_MODE_FIELD_NUMBER: _ClassVar[int]
    CONTRACT_VERSION_FIELD_NUMBER: _ClassVar[int]
    REPORT_JSON_FIELD_NUMBER: _ClassVar[int]
    manifest_digest: str
    report_digest: str
    training_run_uid: str
    evaluation_mode: str
    contract_version: str
    report_json: str
    def __init__(self, manifest_digest: _Optional[str] = ..., report_digest: _Optional[str] = ..., training_run_uid: _Optional[str] = ..., evaluation_mode: _Optional[str] = ..., contract_version: _Optional[str] = ..., report_json: _Optional[str] = ...) -> None: ...

class TrainingDiagnosticScope(_message.Message):
    __slots__ = ("resource_kind", "namespace", "name", "uid", "attempt_uid")
    RESOURCE_KIND_FIELD_NUMBER: _ClassVar[int]
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    ATTEMPT_UID_FIELD_NUMBER: _ClassVar[int]
    resource_kind: str
    namespace: str
    name: str
    uid: str
    attempt_uid: str
    def __init__(self, resource_kind: _Optional[str] = ..., namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., attempt_uid: _Optional[str] = ...) -> None: ...

class GetTrainingDiagnosticsSummaryRequest(_message.Message):
    __slots__ = ("scope", "if_revision", "if_state_token")
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    IF_REVISION_FIELD_NUMBER: _ClassVar[int]
    IF_STATE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    scope: TrainingDiagnosticScope
    if_revision: int
    if_state_token: str
    def __init__(self, scope: _Optional[_Union[TrainingDiagnosticScope, _Mapping]] = ..., if_revision: _Optional[int] = ..., if_state_token: _Optional[str] = ...) -> None: ...

class TrainingDiagnosticAttempt(_message.Message):
    __slots__ = ("uid", "phase", "sealed")
    UID_FIELD_NUMBER: _ClassVar[int]
    PHASE_FIELD_NUMBER: _ClassVar[int]
    SEALED_FIELD_NUMBER: _ClassVar[int]
    uid: str
    phase: str
    sealed: bool
    def __init__(self, uid: _Optional[str] = ..., phase: _Optional[str] = ..., sealed: _Optional[bool] = ...) -> None: ...

class TrainingMetricDescriptor(_message.Message):
    __slots__ = ("key", "label", "unit", "direction", "reduction", "split", "semantics", "count_unit", "parameters")
    class ParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    KEY_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    UNIT_FIELD_NUMBER: _ClassVar[int]
    DIRECTION_FIELD_NUMBER: _ClassVar[int]
    REDUCTION_FIELD_NUMBER: _ClassVar[int]
    SPLIT_FIELD_NUMBER: _ClassVar[int]
    SEMANTICS_FIELD_NUMBER: _ClassVar[int]
    COUNT_UNIT_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    key: str
    label: str
    unit: str
    direction: str
    reduction: str
    split: str
    semantics: str
    count_unit: str
    parameters: _containers.ScalarMap[str, str]
    def __init__(self, key: _Optional[str] = ..., label: _Optional[str] = ..., unit: _Optional[str] = ..., direction: _Optional[str] = ..., reduction: _Optional[str] = ..., split: _Optional[str] = ..., semantics: _Optional[str] = ..., count_unit: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ...) -> None: ...

class TrainingDiagnosticEvent(_message.Message):
    __slots__ = ("sequence", "kind", "stage", "elapsed_ms", "epoch", "optimizer_step", "metric_key", "value", "checkpoint_id", "evaluation_id", "reason", "dropped_count", "recorded_at")
    SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    ELAPSED_MS_FIELD_NUMBER: _ClassVar[int]
    EPOCH_FIELD_NUMBER: _ClassVar[int]
    OPTIMIZER_STEP_FIELD_NUMBER: _ClassVar[int]
    METRIC_KEY_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    CHECKPOINT_ID_FIELD_NUMBER: _ClassVar[int]
    EVALUATION_ID_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    DROPPED_COUNT_FIELD_NUMBER: _ClassVar[int]
    RECORDED_AT_FIELD_NUMBER: _ClassVar[int]
    sequence: int
    kind: str
    stage: str
    elapsed_ms: int
    epoch: int
    optimizer_step: int
    metric_key: str
    value: float
    checkpoint_id: str
    evaluation_id: str
    reason: str
    dropped_count: int
    recorded_at: str
    def __init__(self, sequence: _Optional[int] = ..., kind: _Optional[str] = ..., stage: _Optional[str] = ..., elapsed_ms: _Optional[int] = ..., epoch: _Optional[int] = ..., optimizer_step: _Optional[int] = ..., metric_key: _Optional[str] = ..., value: _Optional[float] = ..., checkpoint_id: _Optional[str] = ..., evaluation_id: _Optional[str] = ..., reason: _Optional[str] = ..., dropped_count: _Optional[int] = ..., recorded_at: _Optional[str] = ...) -> None: ...

class TrainingDiagnosticsSummaryResponse(_message.Message):
    __slots__ = ("resource_uid", "training_run_uid", "attempt_uid", "attempts", "revision", "not_modified", "availability", "phase", "stage", "updated_at", "elapsed_ms", "epoch", "epoch_limit", "optimizer_step", "descriptors", "selection", "final_report_digest", "model_manifest_digest", "axes", "completed_epochs", "stop_reason", "incomplete", "sampling_interval_ms", "evaluation_mode", "provenance", "state_token")
    class ProvenanceEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    RESOURCE_UID_FIELD_NUMBER: _ClassVar[int]
    TRAINING_RUN_UID_FIELD_NUMBER: _ClassVar[int]
    ATTEMPT_UID_FIELD_NUMBER: _ClassVar[int]
    ATTEMPTS_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    NOT_MODIFIED_FIELD_NUMBER: _ClassVar[int]
    AVAILABILITY_FIELD_NUMBER: _ClassVar[int]
    PHASE_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    ELAPSED_MS_FIELD_NUMBER: _ClassVar[int]
    EPOCH_FIELD_NUMBER: _ClassVar[int]
    EPOCH_LIMIT_FIELD_NUMBER: _ClassVar[int]
    OPTIMIZER_STEP_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTORS_FIELD_NUMBER: _ClassVar[int]
    SELECTION_FIELD_NUMBER: _ClassVar[int]
    FINAL_REPORT_DIGEST_FIELD_NUMBER: _ClassVar[int]
    MODEL_MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    AXES_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_EPOCHS_FIELD_NUMBER: _ClassVar[int]
    STOP_REASON_FIELD_NUMBER: _ClassVar[int]
    INCOMPLETE_FIELD_NUMBER: _ClassVar[int]
    SAMPLING_INTERVAL_MS_FIELD_NUMBER: _ClassVar[int]
    EVALUATION_MODE_FIELD_NUMBER: _ClassVar[int]
    PROVENANCE_FIELD_NUMBER: _ClassVar[int]
    STATE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    resource_uid: str
    training_run_uid: str
    attempt_uid: str
    attempts: _containers.RepeatedCompositeFieldContainer[TrainingDiagnosticAttempt]
    revision: int
    not_modified: bool
    availability: str
    phase: str
    stage: str
    updated_at: str
    elapsed_ms: int
    epoch: int
    epoch_limit: int
    optimizer_step: int
    descriptors: _containers.RepeatedCompositeFieldContainer[TrainingMetricDescriptor]
    selection: TrainingDiagnosticEvent
    final_report_digest: str
    model_manifest_digest: str
    axes: _containers.RepeatedScalarFieldContainer[str]
    completed_epochs: int
    stop_reason: str
    incomplete: bool
    sampling_interval_ms: int
    evaluation_mode: str
    provenance: _containers.ScalarMap[str, str]
    state_token: str
    def __init__(self, resource_uid: _Optional[str] = ..., training_run_uid: _Optional[str] = ..., attempt_uid: _Optional[str] = ..., attempts: _Optional[_Iterable[_Union[TrainingDiagnosticAttempt, _Mapping]]] = ..., revision: _Optional[int] = ..., not_modified: _Optional[bool] = ..., availability: _Optional[str] = ..., phase: _Optional[str] = ..., stage: _Optional[str] = ..., updated_at: _Optional[str] = ..., elapsed_ms: _Optional[int] = ..., epoch: _Optional[int] = ..., epoch_limit: _Optional[int] = ..., optimizer_step: _Optional[int] = ..., descriptors: _Optional[_Iterable[_Union[TrainingMetricDescriptor, _Mapping]]] = ..., selection: _Optional[_Union[TrainingDiagnosticEvent, _Mapping]] = ..., final_report_digest: _Optional[str] = ..., model_manifest_digest: _Optional[str] = ..., axes: _Optional[_Iterable[str]] = ..., completed_epochs: _Optional[int] = ..., stop_reason: _Optional[str] = ..., incomplete: _Optional[bool] = ..., sampling_interval_ms: _Optional[int] = ..., evaluation_mode: _Optional[str] = ..., provenance: _Optional[_Mapping[str, str]] = ..., state_token: _Optional[str] = ...) -> None: ...

class GetTrainingMetricSeriesRequest(_message.Message):
    __slots__ = ("scope", "metric_keys", "axis", "to", "max_points", "cursor")
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    METRIC_KEYS_FIELD_NUMBER: _ClassVar[int]
    AXIS_FIELD_NUMBER: _ClassVar[int]
    FROM_FIELD_NUMBER: _ClassVar[int]
    TO_FIELD_NUMBER: _ClassVar[int]
    MAX_POINTS_FIELD_NUMBER: _ClassVar[int]
    CURSOR_FIELD_NUMBER: _ClassVar[int]
    scope: TrainingDiagnosticScope
    metric_keys: _containers.RepeatedScalarFieldContainer[str]
    axis: str
    to: int
    max_points: int
    cursor: str
    def __init__(self, scope: _Optional[_Union[TrainingDiagnosticScope, _Mapping]] = ..., metric_keys: _Optional[_Iterable[str]] = ..., axis: _Optional[str] = ..., to: _Optional[int] = ..., max_points: _Optional[int] = ..., cursor: _Optional[str] = ..., **kwargs) -> None: ...

class TrainingMetricPoint(_message.Message):
    __slots__ = ("sequence", "epoch", "optimizer_step", "elapsed_ms", "value", "count", "checkpoint_id", "evaluation_id", "weight_sum", "window_start_elapsed_ms", "window_start_optimizer_step")
    SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    EPOCH_FIELD_NUMBER: _ClassVar[int]
    OPTIMIZER_STEP_FIELD_NUMBER: _ClassVar[int]
    ELAPSED_MS_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    COUNT_FIELD_NUMBER: _ClassVar[int]
    CHECKPOINT_ID_FIELD_NUMBER: _ClassVar[int]
    EVALUATION_ID_FIELD_NUMBER: _ClassVar[int]
    WEIGHT_SUM_FIELD_NUMBER: _ClassVar[int]
    WINDOW_START_ELAPSED_MS_FIELD_NUMBER: _ClassVar[int]
    WINDOW_START_OPTIMIZER_STEP_FIELD_NUMBER: _ClassVar[int]
    sequence: int
    epoch: int
    optimizer_step: int
    elapsed_ms: int
    value: float
    count: int
    checkpoint_id: str
    evaluation_id: str
    weight_sum: float
    window_start_elapsed_ms: int
    window_start_optimizer_step: int
    def __init__(self, sequence: _Optional[int] = ..., epoch: _Optional[int] = ..., optimizer_step: _Optional[int] = ..., elapsed_ms: _Optional[int] = ..., value: _Optional[float] = ..., count: _Optional[int] = ..., checkpoint_id: _Optional[str] = ..., evaluation_id: _Optional[str] = ..., weight_sum: _Optional[float] = ..., window_start_elapsed_ms: _Optional[int] = ..., window_start_optimizer_step: _Optional[int] = ...) -> None: ...

class TrainingMetricSeries(_message.Message):
    __slots__ = ("key", "points")
    KEY_FIELD_NUMBER: _ClassVar[int]
    POINTS_FIELD_NUMBER: _ClassVar[int]
    key: str
    points: _containers.RepeatedCompositeFieldContainer[TrainingMetricPoint]
    def __init__(self, key: _Optional[str] = ..., points: _Optional[_Iterable[_Union[TrainingMetricPoint, _Mapping]]] = ...) -> None: ...

class TrainingMetricSeriesResponse(_message.Message):
    __slots__ = ("resource_uid", "attempt_uid", "revision", "series", "gaps", "cursor", "resync", "downsampled", "has_more")
    RESOURCE_UID_FIELD_NUMBER: _ClassVar[int]
    ATTEMPT_UID_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    SERIES_FIELD_NUMBER: _ClassVar[int]
    GAPS_FIELD_NUMBER: _ClassVar[int]
    CURSOR_FIELD_NUMBER: _ClassVar[int]
    RESYNC_FIELD_NUMBER: _ClassVar[int]
    DOWNSAMPLED_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    resource_uid: str
    attempt_uid: str
    revision: int
    series: _containers.RepeatedCompositeFieldContainer[TrainingMetricSeries]
    gaps: _containers.RepeatedCompositeFieldContainer[TrainingDiagnosticEvent]
    cursor: str
    resync: bool
    downsampled: bool
    has_more: bool
    def __init__(self, resource_uid: _Optional[str] = ..., attempt_uid: _Optional[str] = ..., revision: _Optional[int] = ..., series: _Optional[_Iterable[_Union[TrainingMetricSeries, _Mapping]]] = ..., gaps: _Optional[_Iterable[_Union[TrainingDiagnosticEvent, _Mapping]]] = ..., cursor: _Optional[str] = ..., resync: _Optional[bool] = ..., downsampled: _Optional[bool] = ..., has_more: _Optional[bool] = ...) -> None: ...

class GetTrainingDiagnosticEventsRequest(_message.Message):
    __slots__ = ("scope", "cursor", "limit")
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    CURSOR_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    scope: TrainingDiagnosticScope
    cursor: str
    limit: int
    def __init__(self, scope: _Optional[_Union[TrainingDiagnosticScope, _Mapping]] = ..., cursor: _Optional[str] = ..., limit: _Optional[int] = ...) -> None: ...

class TrainingDiagnosticEventsResponse(_message.Message):
    __slots__ = ("resource_uid", "attempt_uid", "revision", "events", "cursor", "resync", "has_more")
    RESOURCE_UID_FIELD_NUMBER: _ClassVar[int]
    ATTEMPT_UID_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    EVENTS_FIELD_NUMBER: _ClassVar[int]
    CURSOR_FIELD_NUMBER: _ClassVar[int]
    RESYNC_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    resource_uid: str
    attempt_uid: str
    revision: int
    events: _containers.RepeatedCompositeFieldContainer[TrainingDiagnosticEvent]
    cursor: str
    resync: bool
    has_more: bool
    def __init__(self, resource_uid: _Optional[str] = ..., attempt_uid: _Optional[str] = ..., revision: _Optional[int] = ..., events: _Optional[_Iterable[_Union[TrainingDiagnosticEvent, _Mapping]]] = ..., cursor: _Optional[str] = ..., resync: _Optional[bool] = ..., has_more: _Optional[bool] = ...) -> None: ...

class ExportTrainingDiagnosticsRequest(_message.Message):
    __slots__ = ("scope", "cursor")
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    CURSOR_FIELD_NUMBER: _ClassVar[int]
    scope: TrainingDiagnosticScope
    cursor: str
    def __init__(self, scope: _Optional[_Union[TrainingDiagnosticScope, _Mapping]] = ..., cursor: _Optional[str] = ...) -> None: ...

class TrainingDiagnosticsExportResponse(_message.Message):
    __slots__ = ("resource_uid", "attempt_uid", "revision", "jsonl", "cursor", "resync", "has_more")
    RESOURCE_UID_FIELD_NUMBER: _ClassVar[int]
    ATTEMPT_UID_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    JSONL_FIELD_NUMBER: _ClassVar[int]
    CURSOR_FIELD_NUMBER: _ClassVar[int]
    RESYNC_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    resource_uid: str
    attempt_uid: str
    revision: int
    jsonl: str
    cursor: str
    resync: bool
    has_more: bool
    def __init__(self, resource_uid: _Optional[str] = ..., attempt_uid: _Optional[str] = ..., revision: _Optional[int] = ..., jsonl: _Optional[str] = ..., cursor: _Optional[str] = ..., resync: _Optional[bool] = ..., has_more: _Optional[bool] = ...) -> None: ...

class GetNamespaceSetupRequest(_message.Message):
    __slots__ = ("namespace",)
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    def __init__(self, namespace: _Optional[str] = ...) -> None: ...

class SetupResourceCapabilities(_message.Message):
    __slots__ = ("get", "create", "update", "known", "message")
    GET_FIELD_NUMBER: _ClassVar[int]
    CREATE_FIELD_NUMBER: _ClassVar[int]
    UPDATE_FIELD_NUMBER: _ClassVar[int]
    KNOWN_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    get: bool
    create: bool
    update: bool
    known: bool
    message: str
    def __init__(self, get: _Optional[bool] = ..., create: _Optional[bool] = ..., update: _Optional[bool] = ..., known: _Optional[bool] = ..., message: _Optional[str] = ...) -> None: ...

class GetNamespaceSetupResponse(_message.Message):
    __slots__ = ("artifact_store", "prokrust_policy", "installed_policy_defaults", "default_policy_available", "guidance", "policy_defaults_forbidden", "ballista_cluster")
    ARTIFACT_STORE_FIELD_NUMBER: _ClassVar[int]
    PROKRUST_POLICY_FIELD_NUMBER: _ClassVar[int]
    INSTALLED_POLICY_DEFAULTS_FIELD_NUMBER: _ClassVar[int]
    DEFAULT_POLICY_AVAILABLE_FIELD_NUMBER: _ClassVar[int]
    GUIDANCE_FIELD_NUMBER: _ClassVar[int]
    POLICY_DEFAULTS_FORBIDDEN_FIELD_NUMBER: _ClassVar[int]
    BALLISTA_CLUSTER_FIELD_NUMBER: _ClassVar[int]
    artifact_store: SetupResourceCapabilities
    prokrust_policy: SetupResourceCapabilities
    installed_policy_defaults: _struct_pb2.Struct
    default_policy_available: bool
    guidance: str
    policy_defaults_forbidden: bool
    ballista_cluster: SetupResourceCapabilities
    def __init__(self, artifact_store: _Optional[_Union[SetupResourceCapabilities, _Mapping]] = ..., prokrust_policy: _Optional[_Union[SetupResourceCapabilities, _Mapping]] = ..., installed_policy_defaults: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., default_policy_available: _Optional[bool] = ..., guidance: _Optional[str] = ..., policy_defaults_forbidden: _Optional[bool] = ..., ballista_cluster: _Optional[_Union[SetupResourceCapabilities, _Mapping]] = ...) -> None: ...

class ListSnapshotHistoryRequest(_message.Message):
    __slots__ = ("namespace", "snapshot_kind", "parent_name", "orphaned_only", "page_size", "page_token")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    SNAPSHOT_KIND_FIELD_NUMBER: _ClassVar[int]
    PARENT_NAME_FIELD_NUMBER: _ClassVar[int]
    ORPHANED_ONLY_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    snapshot_kind: str
    parent_name: str
    orphaned_only: bool
    page_size: int
    page_token: str
    def __init__(self, namespace: _Optional[str] = ..., snapshot_kind: _Optional[str] = ..., parent_name: _Optional[str] = ..., orphaned_only: _Optional[bool] = ..., page_size: _Optional[int] = ..., page_token: _Optional[str] = ...) -> None: ...

class ListSnapshotHistoryResponse(_message.Message):
    __slots__ = ("resources", "next_page_token", "total_count", "running_count", "failed_count")
    RESOURCES_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    RUNNING_COUNT_FIELD_NUMBER: _ClassVar[int]
    FAILED_COUNT_FIELD_NUMBER: _ClassVar[int]
    resources: _containers.RepeatedCompositeFieldContainer[Resource]
    next_page_token: str
    total_count: int
    running_count: int
    failed_count: int
    def __init__(self, resources: _Optional[_Iterable[_Union[Resource, _Mapping]]] = ..., next_page_token: _Optional[str] = ..., total_count: _Optional[int] = ..., running_count: _Optional[int] = ..., failed_count: _Optional[int] = ...) -> None: ...

class RetrySnapshotPreparationRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid", "resource_version", "command_id", "sequence", "failed_build_refs", "resource_overrides")
    class ResourceOverridesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: _struct_pb2.Struct
        def __init__(self, key: _Optional[str] = ..., value: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ...) -> None: ...
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    COMMAND_ID_FIELD_NUMBER: _ClassVar[int]
    SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    FAILED_BUILD_REFS_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_OVERRIDES_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    resource_version: str
    command_id: str
    sequence: int
    failed_build_refs: _containers.RepeatedCompositeFieldContainer[BuildAttemptReference]
    resource_overrides: _containers.MessageMap[str, _struct_pb2.Struct]
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., resource_version: _Optional[str] = ..., command_id: _Optional[str] = ..., sequence: _Optional[int] = ..., failed_build_refs: _Optional[_Iterable[_Union[BuildAttemptReference, _Mapping]]] = ..., resource_overrides: _Optional[_Mapping[str, _struct_pb2.Struct]] = ...) -> None: ...

class BuildAttemptReference(_message.Message):
    __slots__ = ("name", "uid", "ordinal")
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    ORDINAL_FIELD_NUMBER: _ClassVar[int]
    name: str
    uid: str
    ordinal: int
    def __init__(self, name: _Optional[str] = ..., uid: _Optional[str] = ..., ordinal: _Optional[int] = ...) -> None: ...

class PlacementTemplateReference(_message.Message):
    __slots__ = ("name",)
    NAME_FIELD_NUMBER: _ClassVar[int]
    name: str
    def __init__(self, name: _Optional[str] = ...) -> None: ...

class RetrySnapshotRequest(_message.Message):
    __slots__ = ("namespace", "kind", "name", "uid", "request_id", "resources", "placement_template_ref")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    RESOURCES_FIELD_NUMBER: _ClassVar[int]
    PLACEMENT_TEMPLATE_REF_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    kind: str
    name: str
    uid: str
    request_id: str
    resources: _struct_pb2.Struct
    placement_template_ref: PlacementTemplateReference
    def __init__(self, namespace: _Optional[str] = ..., kind: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., request_id: _Optional[str] = ..., resources: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., placement_template_ref: _Optional[_Union[PlacementTemplateReference, _Mapping]] = ...) -> None: ...

class CancelBuildResponse(_message.Message):
    __slots__ = ("resource", "disposition")
    RESOURCE_FIELD_NUMBER: _ClassVar[int]
    DISPOSITION_FIELD_NUMBER: _ClassVar[int]
    resource: Resource
    disposition: CancellationDisposition
    def __init__(self, resource: _Optional[_Union[Resource, _Mapping]] = ..., disposition: _Optional[_Union[CancellationDisposition, str]] = ...) -> None: ...

class ActivityReference(_message.Message):
    __slots__ = ("namespace", "kind", "name", "uid")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    kind: str
    name: str
    uid: str
    def __init__(self, namespace: _Optional[str] = ..., kind: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ...) -> None: ...

class ActivityNode(_message.Message):
    __slots__ = ("id", "resource_ref", "resource_version", "observed_generation", "phase", "display_state", "reason_code", "message", "stage", "started_at", "finished_at", "blocking_refs", "progress", "unavailable_reason", "published", "display_name", "created_at")
    ID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_REF_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    OBSERVED_GENERATION_FIELD_NUMBER: _ClassVar[int]
    PHASE_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_STATE_FIELD_NUMBER: _ClassVar[int]
    REASON_CODE_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    STAGE_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    FINISHED_AT_FIELD_NUMBER: _ClassVar[int]
    BLOCKING_REFS_FIELD_NUMBER: _ClassVar[int]
    PROGRESS_FIELD_NUMBER: _ClassVar[int]
    UNAVAILABLE_REASON_FIELD_NUMBER: _ClassVar[int]
    PUBLISHED_FIELD_NUMBER: _ClassVar[int]
    DISPLAY_NAME_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    id: str
    resource_ref: ActivityReference
    resource_version: str
    observed_generation: int
    phase: str
    display_state: str
    reason_code: str
    message: str
    stage: str
    started_at: str
    finished_at: str
    blocking_refs: _containers.RepeatedCompositeFieldContainer[ActivityReference]
    progress: _struct_pb2.Struct
    unavailable_reason: str
    published: bool
    display_name: str
    created_at: str
    def __init__(self, id: _Optional[str] = ..., resource_ref: _Optional[_Union[ActivityReference, _Mapping]] = ..., resource_version: _Optional[str] = ..., observed_generation: _Optional[int] = ..., phase: _Optional[str] = ..., display_state: _Optional[str] = ..., reason_code: _Optional[str] = ..., message: _Optional[str] = ..., stage: _Optional[str] = ..., started_at: _Optional[str] = ..., finished_at: _Optional[str] = ..., blocking_refs: _Optional[_Iterable[_Union[ActivityReference, _Mapping]]] = ..., progress: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., unavailable_reason: _Optional[str] = ..., published: _Optional[bool] = ..., display_name: _Optional[str] = ..., created_at: _Optional[str] = ...) -> None: ...

class ActivityEdge(_message.Message):
    __slots__ = ("to", "kind", "label")
    FROM_FIELD_NUMBER: _ClassVar[int]
    TO_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    LABEL_FIELD_NUMBER: _ClassVar[int]
    to: str
    kind: ActivityEdgeKind
    label: str
    def __init__(self, to: _Optional[str] = ..., kind: _Optional[_Union[ActivityEdgeKind, str]] = ..., label: _Optional[str] = ..., **kwargs) -> None: ...

class ListActivitiesRequest(_message.Message):
    __slots__ = ("namespace", "kinds", "states", "page_size", "page_token")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    KINDS_FIELD_NUMBER: _ClassVar[int]
    STATES_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    kinds: _containers.RepeatedScalarFieldContainer[str]
    states: _containers.RepeatedScalarFieldContainer[str]
    page_size: int
    page_token: str
    def __init__(self, namespace: _Optional[str] = ..., kinds: _Optional[_Iterable[str]] = ..., states: _Optional[_Iterable[str]] = ..., page_size: _Optional[int] = ..., page_token: _Optional[str] = ...) -> None: ...

class ListActivitiesResponse(_message.Message):
    __slots__ = ("roots", "next_page_token", "revision")
    ROOTS_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    REVISION_FIELD_NUMBER: _ClassVar[int]
    roots: _containers.RepeatedCompositeFieldContainer[ActivityNode]
    next_page_token: str
    revision: str
    def __init__(self, roots: _Optional[_Iterable[_Union[ActivityNode, _Mapping]]] = ..., next_page_token: _Optional[str] = ..., revision: _Optional[str] = ...) -> None: ...

class GetActivityRequest(_message.Message):
    __slots__ = ("root_ref", "page_size", "page_token")
    ROOT_REF_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    root_ref: ActivityReference
    page_size: int
    page_token: str
    def __init__(self, root_ref: _Optional[_Union[ActivityReference, _Mapping]] = ..., page_size: _Optional[int] = ..., page_token: _Optional[str] = ...) -> None: ...

class GetActivityResponse(_message.Message):
    __slots__ = ("nodes", "edges", "next_page_token", "incomplete")
    NODES_FIELD_NUMBER: _ClassVar[int]
    EDGES_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    INCOMPLETE_FIELD_NUMBER: _ClassVar[int]
    nodes: _containers.RepeatedCompositeFieldContainer[ActivityNode]
    edges: _containers.RepeatedCompositeFieldContainer[ActivityEdge]
    next_page_token: str
    incomplete: bool
    def __init__(self, nodes: _Optional[_Iterable[_Union[ActivityNode, _Mapping]]] = ..., edges: _Optional[_Iterable[_Union[ActivityEdge, _Mapping]]] = ..., next_page_token: _Optional[str] = ..., incomplete: _Optional[bool] = ...) -> None: ...

class GetActivityExecutionRequest(_message.Message):
    __slots__ = ("owner_ref", "workflow_ref", "page_size", "page_token")
    OWNER_REF_FIELD_NUMBER: _ClassVar[int]
    WORKFLOW_REF_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    owner_ref: ActivityReference
    workflow_ref: ActivityReference
    page_size: int
    page_token: str
    def __init__(self, owner_ref: _Optional[_Union[ActivityReference, _Mapping]] = ..., workflow_ref: _Optional[_Union[ActivityReference, _Mapping]] = ..., page_size: _Optional[int] = ..., page_token: _Optional[str] = ...) -> None: ...

class GetActivityExecutionResponse(_message.Message):
    __slots__ = ("nodes", "next_page_token", "ui_url", "unavailable_reason", "workflow_ref", "phase", "message")
    NODES_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    UI_URL_FIELD_NUMBER: _ClassVar[int]
    UNAVAILABLE_REASON_FIELD_NUMBER: _ClassVar[int]
    WORKFLOW_REF_FIELD_NUMBER: _ClassVar[int]
    PHASE_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    nodes: _containers.RepeatedCompositeFieldContainer[ActivityNode]
    next_page_token: str
    ui_url: str
    unavailable_reason: str
    workflow_ref: ActivityReference
    phase: str
    message: str
    def __init__(self, nodes: _Optional[_Iterable[_Union[ActivityNode, _Mapping]]] = ..., next_page_token: _Optional[str] = ..., ui_url: _Optional[str] = ..., unavailable_reason: _Optional[str] = ..., workflow_ref: _Optional[_Union[ActivityReference, _Mapping]] = ..., phase: _Optional[str] = ..., message: _Optional[str] = ...) -> None: ...

class GetTableSnapshotProfileRequest(_message.Message):
    __slots__ = ("namespace", "name", "uid")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    name: str
    uid: str
    def __init__(self, namespace: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ...) -> None: ...

class GetTableSnapshotProfileResponse(_message.Message):
    __slots__ = ("snapshot_ref", "manifest_digest", "row_count", "event_time_column", "minimum_event_time", "maximum_event_time", "null_count", "declared_coverage", "scope", "unavailable_reason", "published_artifact_digest")
    SNAPSHOT_REF_FIELD_NUMBER: _ClassVar[int]
    MANIFEST_DIGEST_FIELD_NUMBER: _ClassVar[int]
    ROW_COUNT_FIELD_NUMBER: _ClassVar[int]
    EVENT_TIME_COLUMN_FIELD_NUMBER: _ClassVar[int]
    MINIMUM_EVENT_TIME_FIELD_NUMBER: _ClassVar[int]
    MAXIMUM_EVENT_TIME_FIELD_NUMBER: _ClassVar[int]
    NULL_COUNT_FIELD_NUMBER: _ClassVar[int]
    DECLARED_COVERAGE_FIELD_NUMBER: _ClassVar[int]
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    UNAVAILABLE_REASON_FIELD_NUMBER: _ClassVar[int]
    PUBLISHED_ARTIFACT_DIGEST_FIELD_NUMBER: _ClassVar[int]
    snapshot_ref: ActivityReference
    manifest_digest: str
    row_count: int
    event_time_column: str
    minimum_event_time: str
    maximum_event_time: str
    null_count: int
    declared_coverage: _struct_pb2.Struct
    scope: str
    unavailable_reason: str
    published_artifact_digest: str
    def __init__(self, snapshot_ref: _Optional[_Union[ActivityReference, _Mapping]] = ..., manifest_digest: _Optional[str] = ..., row_count: _Optional[int] = ..., event_time_column: _Optional[str] = ..., minimum_event_time: _Optional[str] = ..., maximum_event_time: _Optional[str] = ..., null_count: _Optional[int] = ..., declared_coverage: _Optional[_Union[_struct_pb2.Struct, _Mapping]] = ..., scope: _Optional[str] = ..., unavailable_reason: _Optional[str] = ..., published_artifact_digest: _Optional[str] = ...) -> None: ...
