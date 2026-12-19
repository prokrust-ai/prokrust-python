from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class LicenseReportScope(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    LICENSE_REPORT_SCOPE_UNSPECIFIED: _ClassVar[LicenseReportScope]
    LICENSE_REPORT_SCOPE_NAMESPACE: _ClassVar[LicenseReportScope]
    LICENSE_REPORT_SCOPE_INSTALLATION: _ClassVar[LicenseReportScope]

class LicenseReportState(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    LICENSE_REPORT_STATE_UNSPECIFIED: _ClassVar[LicenseReportState]
    LICENSE_REPORT_STATE_PENDING: _ClassVar[LicenseReportState]
    LICENSE_REPORT_STATE_ACTIVE: _ClassVar[LicenseReportState]
    LICENSE_REPORT_STATE_EXPIRED: _ClassVar[LicenseReportState]
    LICENSE_REPORT_STATE_UNAVAILABLE: _ClassVar[LicenseReportState]

class LicenseWorkloadClass(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    LICENSE_WORKLOAD_CLASS_UNSPECIFIED: _ClassVar[LicenseWorkloadClass]
    LICENSE_WORKLOAD_CLASS_TRAINING: _ClassVar[LicenseWorkloadClass]
    LICENSE_WORKLOAD_CLASS_PREDICTION: _ClassVar[LicenseWorkloadClass]
    LICENSE_WORKLOAD_CLASS_SERVING: _ClassVar[LicenseWorkloadClass]

class LicenseReportConditionKind(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    LICENSE_REPORT_CONDITION_KIND_UNSPECIFIED: _ClassVar[LicenseReportConditionKind]
    LICENSE_REPORT_CONDITION_KIND_ACTIVATION: _ClassVar[LicenseReportConditionKind]
    LICENSE_REPORT_CONDITION_KIND_RENEWAL: _ClassVar[LicenseReportConditionKind]
    LICENSE_REPORT_CONDITION_KIND_COLLECTION: _ClassVar[LicenseReportConditionKind]
LICENSE_REPORT_SCOPE_UNSPECIFIED: LicenseReportScope
LICENSE_REPORT_SCOPE_NAMESPACE: LicenseReportScope
LICENSE_REPORT_SCOPE_INSTALLATION: LicenseReportScope
LICENSE_REPORT_STATE_UNSPECIFIED: LicenseReportState
LICENSE_REPORT_STATE_PENDING: LicenseReportState
LICENSE_REPORT_STATE_ACTIVE: LicenseReportState
LICENSE_REPORT_STATE_EXPIRED: LicenseReportState
LICENSE_REPORT_STATE_UNAVAILABLE: LicenseReportState
LICENSE_WORKLOAD_CLASS_UNSPECIFIED: LicenseWorkloadClass
LICENSE_WORKLOAD_CLASS_TRAINING: LicenseWorkloadClass
LICENSE_WORKLOAD_CLASS_PREDICTION: LicenseWorkloadClass
LICENSE_WORKLOAD_CLASS_SERVING: LicenseWorkloadClass
LICENSE_REPORT_CONDITION_KIND_UNSPECIFIED: LicenseReportConditionKind
LICENSE_REPORT_CONDITION_KIND_ACTIVATION: LicenseReportConditionKind
LICENSE_REPORT_CONDITION_KIND_RENEWAL: LicenseReportConditionKind
LICENSE_REPORT_CONDITION_KIND_COLLECTION: LicenseReportConditionKind

class LicenseReportCondition(_message.Message):
    __slots__ = ("kind", "status")
    KIND_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    kind: LicenseReportConditionKind
    status: bool
    def __init__(self, kind: _Optional[_Union[LicenseReportConditionKind, str]] = ..., status: _Optional[bool] = ...) -> None: ...

class LicenseCapacity(_message.Message):
    __slots__ = ("cpu_millis", "gpus")
    CPU_MILLIS_FIELD_NUMBER: _ClassVar[int]
    GPUS_FIELD_NUMBER: _ClassVar[int]
    cpu_millis: int
    gpus: int
    def __init__(self, cpu_millis: _Optional[int] = ..., gpus: _Optional[int] = ...) -> None: ...

class LicenseAllowance(_message.Message):
    __slots__ = ("capacity", "expires_at_unix_seconds", "installation_shared")
    CAPACITY_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_UNIX_SECONDS_FIELD_NUMBER: _ClassVar[int]
    INSTALLATION_SHARED_FIELD_NUMBER: _ClassVar[int]
    capacity: LicenseCapacity
    expires_at_unix_seconds: int
    installation_shared: bool
    def __init__(self, capacity: _Optional[_Union[LicenseCapacity, _Mapping]] = ..., expires_at_unix_seconds: _Optional[int] = ..., installation_shared: _Optional[bool] = ...) -> None: ...

class LicenseUsageTotals(_message.Message):
    __slots__ = ("reserved", "allocated")
    RESERVED_FIELD_NUMBER: _ClassVar[int]
    ALLOCATED_FIELD_NUMBER: _ClassVar[int]
    reserved: LicenseCapacity
    allocated: LicenseCapacity
    def __init__(self, reserved: _Optional[_Union[LicenseCapacity, _Mapping]] = ..., allocated: _Optional[_Union[LicenseCapacity, _Mapping]] = ...) -> None: ...

class LicenseWorkloadUsage(_message.Message):
    __slots__ = ("namespace", "kind", "name", "uid", "reserved", "allocated", "admitted_workers", "allocated_workers", "running_workers", "gated_workers", "unresolved_workers", "closing")
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    KIND_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    UID_FIELD_NUMBER: _ClassVar[int]
    CLASS_FIELD_NUMBER: _ClassVar[int]
    RESERVED_FIELD_NUMBER: _ClassVar[int]
    ALLOCATED_FIELD_NUMBER: _ClassVar[int]
    ADMITTED_WORKERS_FIELD_NUMBER: _ClassVar[int]
    ALLOCATED_WORKERS_FIELD_NUMBER: _ClassVar[int]
    RUNNING_WORKERS_FIELD_NUMBER: _ClassVar[int]
    GATED_WORKERS_FIELD_NUMBER: _ClassVar[int]
    UNRESOLVED_WORKERS_FIELD_NUMBER: _ClassVar[int]
    CLOSING_FIELD_NUMBER: _ClassVar[int]
    namespace: str
    kind: str
    name: str
    uid: str
    reserved: LicenseCapacity
    allocated: LicenseCapacity
    admitted_workers: int
    allocated_workers: int
    running_workers: int
    gated_workers: int
    unresolved_workers: int
    closing: bool
    def __init__(self, namespace: _Optional[str] = ..., kind: _Optional[str] = ..., name: _Optional[str] = ..., uid: _Optional[str] = ..., reserved: _Optional[_Union[LicenseCapacity, _Mapping]] = ..., allocated: _Optional[_Union[LicenseCapacity, _Mapping]] = ..., admitted_workers: _Optional[int] = ..., allocated_workers: _Optional[int] = ..., running_workers: _Optional[int] = ..., gated_workers: _Optional[int] = ..., unresolved_workers: _Optional[int] = ..., closing: _Optional[bool] = ..., **kwargs) -> None: ...

class LicenseStatus(_message.Message):
    __slots__ = ("schema_version", "scope", "namespace", "snapshot_id", "generated_at_unix_seconds", "state", "collection_success", "stale", "allowance", "usage", "renewal_failed", "admission_allowed", "conditions")
    SCHEMA_VERSION_FIELD_NUMBER: _ClassVar[int]
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    SNAPSHOT_ID_FIELD_NUMBER: _ClassVar[int]
    GENERATED_AT_UNIX_SECONDS_FIELD_NUMBER: _ClassVar[int]
    STATE_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_SUCCESS_FIELD_NUMBER: _ClassVar[int]
    STALE_FIELD_NUMBER: _ClassVar[int]
    ALLOWANCE_FIELD_NUMBER: _ClassVar[int]
    USAGE_FIELD_NUMBER: _ClassVar[int]
    RENEWAL_FAILED_FIELD_NUMBER: _ClassVar[int]
    ADMISSION_ALLOWED_FIELD_NUMBER: _ClassVar[int]
    CONDITIONS_FIELD_NUMBER: _ClassVar[int]
    schema_version: int
    scope: LicenseReportScope
    namespace: str
    snapshot_id: str
    generated_at_unix_seconds: int
    state: LicenseReportState
    collection_success: bool
    stale: bool
    allowance: LicenseAllowance
    usage: LicenseUsageTotals
    renewal_failed: bool
    admission_allowed: bool
    conditions: _containers.RepeatedCompositeFieldContainer[LicenseReportCondition]
    def __init__(self, schema_version: _Optional[int] = ..., scope: _Optional[_Union[LicenseReportScope, str]] = ..., namespace: _Optional[str] = ..., snapshot_id: _Optional[str] = ..., generated_at_unix_seconds: _Optional[int] = ..., state: _Optional[_Union[LicenseReportState, str]] = ..., collection_success: _Optional[bool] = ..., stale: _Optional[bool] = ..., allowance: _Optional[_Union[LicenseAllowance, _Mapping]] = ..., usage: _Optional[_Union[LicenseUsageTotals, _Mapping]] = ..., renewal_failed: _Optional[bool] = ..., admission_allowed: _Optional[bool] = ..., conditions: _Optional[_Iterable[_Union[LicenseReportCondition, _Mapping]]] = ...) -> None: ...

class GetLicenseStatusRequest(_message.Message):
    __slots__ = ("scope", "namespace")
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    scope: LicenseReportScope
    namespace: str
    def __init__(self, scope: _Optional[_Union[LicenseReportScope, str]] = ..., namespace: _Optional[str] = ...) -> None: ...

class GetLicenseStatusResponse(_message.Message):
    __slots__ = ("status",)
    STATUS_FIELD_NUMBER: _ClassVar[int]
    status: LicenseStatus
    def __init__(self, status: _Optional[_Union[LicenseStatus, _Mapping]] = ...) -> None: ...

class ListLicenseWorkloadsRequest(_message.Message):
    __slots__ = ("scope", "namespace", "page_size", "page_token", "expected_snapshot_id")
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    PAGE_SIZE_FIELD_NUMBER: _ClassVar[int]
    PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    EXPECTED_SNAPSHOT_ID_FIELD_NUMBER: _ClassVar[int]
    scope: LicenseReportScope
    namespace: str
    page_size: int
    page_token: str
    expected_snapshot_id: str
    def __init__(self, scope: _Optional[_Union[LicenseReportScope, str]] = ..., namespace: _Optional[str] = ..., page_size: _Optional[int] = ..., page_token: _Optional[str] = ..., expected_snapshot_id: _Optional[str] = ...) -> None: ...

class ListLicenseWorkloadsResponse(_message.Message):
    __slots__ = ("workloads", "next_page_token", "snapshot_id", "generated_at_unix_seconds", "collection_success", "stale", "scope", "namespace")
    WORKLOADS_FIELD_NUMBER: _ClassVar[int]
    NEXT_PAGE_TOKEN_FIELD_NUMBER: _ClassVar[int]
    SNAPSHOT_ID_FIELD_NUMBER: _ClassVar[int]
    GENERATED_AT_UNIX_SECONDS_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_SUCCESS_FIELD_NUMBER: _ClassVar[int]
    STALE_FIELD_NUMBER: _ClassVar[int]
    SCOPE_FIELD_NUMBER: _ClassVar[int]
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    workloads: _containers.RepeatedCompositeFieldContainer[LicenseWorkloadUsage]
    next_page_token: str
    snapshot_id: str
    generated_at_unix_seconds: int
    collection_success: bool
    stale: bool
    scope: LicenseReportScope
    namespace: str
    def __init__(self, workloads: _Optional[_Iterable[_Union[LicenseWorkloadUsage, _Mapping]]] = ..., next_page_token: _Optional[str] = ..., snapshot_id: _Optional[str] = ..., generated_at_unix_seconds: _Optional[int] = ..., collection_success: _Optional[bool] = ..., stale: _Optional[bool] = ..., scope: _Optional[_Union[LicenseReportScope, str]] = ..., namespace: _Optional[str] = ...) -> None: ...

class GetLicenseActivationRequest(_message.Message):
    __slots__ = ()
    def __init__(self) -> None: ...

class GetLicenseActivationResponse(_message.Message):
    __slots__ = ("uid", "resource_version", "ready", "dns_name", "dns_value", "message", "retry_interval_seconds")
    UID_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_VERSION_FIELD_NUMBER: _ClassVar[int]
    READY_FIELD_NUMBER: _ClassVar[int]
    DNS_NAME_FIELD_NUMBER: _ClassVar[int]
    DNS_VALUE_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RETRY_INTERVAL_SECONDS_FIELD_NUMBER: _ClassVar[int]
    uid: str
    resource_version: str
    ready: bool
    dns_name: str
    dns_value: str
    message: str
    retry_interval_seconds: int
    def __init__(self, uid: _Optional[str] = ..., resource_version: _Optional[str] = ..., ready: _Optional[bool] = ..., dns_name: _Optional[str] = ..., dns_value: _Optional[str] = ..., message: _Optional[str] = ..., retry_interval_seconds: _Optional[int] = ...) -> None: ...
