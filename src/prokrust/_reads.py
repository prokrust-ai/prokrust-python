"""Checks shared by typed pages and scoped reads."""

import re
from enum import Enum

from ._common import Config
from .api.v1alpha1 import licensing_pb2 as lic
from .api.v1alpha1 import service_pb2 as pb

ACTIVITY_KINDS = frozenset(
    {
        "SnapshotPreparation",
        "TableSnapshot",
        "GraphSnapshot",
        "SnapshotBuild",
        "TrainingStudy",
        "TrainingRun",
        "PredictionRun",
        "InferenceEndpoint",
        "Model",
        "Graph",
        "Table",
        "PredictionQuery",
    }
)


def check_page(token: str, next_token: str, count: int, limit: int) -> None:
    if next_token and token == next_token:
        raise RuntimeError("Repeated page token")
    if count > limit:
        raise RuntimeError("Response exceeds requested page size")


def check_resources(config: Config, resources) -> None:
    for item in resources:
        if (
            item.namespace != config.namespace
            or not item.name.strip()
            or not item.uid.strip()
        ):
            raise RuntimeError("Unexpected resource identity in page")


def activity_page(size: int, token: str):
    if not 0 <= size <= 200 or len(token.encode()) > 2048:
        raise ValueError(
            "Expected activity page size 0..200 and a token up to 2048 bytes"
        )
    return dict(page_size=size, page_token=token)


def valid_ref(config: Config, ref: pb.ActivityReference, kinds) -> bool:
    return bool(
        isinstance(ref, pb.ActivityReference)
        and ref.namespace == config.namespace
        and ref.kind in kinds
        and ref.name.strip()
        and ref.uid.strip()
    )


def check_nodes(
    config: Config,
    request,
    response,
    *,
    roots: bool = False,
    root: pb.ActivityReference | None = None,
):
    nodes = response.roots if roots else response.nodes
    check_page(
        request.page_token,
        response.next_page_token,
        len(nodes),
        request.page_size or 50,
    )
    for node in nodes:
        # Planned steps and forbidden inventories need no identity. Missing
        # dependencies can have a name without a UID.
        if not node.HasField("resource_ref"):
            if roots and not node.unavailable_reason:
                raise RuntimeError("Missing activity root")
            continue
        ref = node.resource_ref
        if (
            ref.namespace != config.namespace
            or ref.kind not in ACTIVITY_KINDS
            or not ref.name.strip()
            or (not ref.uid.strip() and (roots or not node.unavailable_reason))
            or (
                root is not None
                and ref.kind == root.kind
                and ref.name == root.name
                and ref.uid != root.uid
            )
        ):
            raise RuntimeError("Unexpected activity identity")
    return response


def check_execution(
    config: Config,
    request: pb.GetActivityExecutionRequest,
    response: pb.GetActivityExecutionResponse,
):
    if (
        not response.HasField("workflow_ref")
        and response.unavailable_reason
        and not response.nodes
        and not response.next_page_token
    ):
        return response
    if not valid_ref(config, response.workflow_ref, {"Workflow"}) or (
        request.HasField("workflow_ref")
        and request.workflow_ref != response.workflow_ref
    ):
        raise RuntimeError("Unexpected workflow identity")
    return check_nodes(config, request, response)


class LicenseScope(Enum):
    """Explicit scope for published license reports."""

    NAMESPACE = lic.LICENSE_REPORT_SCOPE_NAMESPACE
    INSTALLATION = lic.LICENSE_REPORT_SCOPE_INSTALLATION


def license_target(config: Config, scope: LicenseScope):
    if not isinstance(scope, LicenseScope):
        raise ValueError("Select LicenseScope.NAMESPACE or LicenseScope.INSTALLATION")
    return dict(
        scope=scope.value,
        namespace=config.namespace if scope is LicenseScope.NAMESPACE else "",
    )


def check_report(request, report, expected: str = ""):
    if (
        report.scope != request.scope
        or report.namespace != request.namespace
        or not report.snapshot_id.strip()
        or (expected and report.snapshot_id != expected)
    ):
        raise RuntimeError("Unexpected license scope or snapshot")
    return report


def check_workloads(
    request: lic.ListLicenseWorkloadsRequest, page: lic.ListLicenseWorkloadsResponse
):
    check_report(request, page, request.expected_snapshot_id)
    check_page(
        request.page_token,
        page.next_page_token,
        len(page.workloads),
        request.page_size or 100,
    )
    for w in page.workloads:
        if (
            not w.namespace.strip()
            or (request.namespace and w.namespace != request.namespace)
            or not w.kind.strip()
            or not w.name.strip()
            or not w.uid.strip()
        ):
            raise RuntimeError("Unexpected workload identity")
    return page


def valid_digest(value: str) -> bool:
    return bool(re.fullmatch("sha256:[0-9a-f]{64}", value))


def producer(model: pb.Resource) -> str:
    if "trainingRunRef" not in model.spec.fields:
        return ""
    ref = model.spec.fields["trainingRunRef"].struct_value
    return ref.fields["uid"].string_value if "uid" in ref.fields else ""


def check_model_report(
    model: pb.Resource, result: pb.TrainingReportResponse
) -> pb.TrainingReportResponse:
    fields = model.spec.fields
    owner = producer(model)
    artifact = fields["artifact"].struct_value.fields if "artifact" in fields else {}
    if (
        not result.training_run_uid.strip()
        or (owner and owner != result.training_run_uid)
        or (
            "trainingResultDigest" in fields
            and fields["trainingResultDigest"].string_value != result.report_digest
        )
        or (
            "digest" in artifact
            and artifact["digest"].string_value != result.manifest_digest
        )
    ):
        raise RuntimeError("Model report provenance changed")
    return result


def diagnostic_scope(
    config: Config,
    kind: str,
    resource: pb.Resource,
    attempt_uid: str,
    *,
    required: bool = True,
) -> pb.TrainingDiagnosticScope:
    identity = config.identity(resource)
    if (
        kind not in ("TrainingRun", "Model")
        or not re.fullmatch("[A-Za-z0-9-]{1,128}", resource.uid)
        or (
            (required or attempt_uid)
            and not re.fullmatch("[A-Za-z0-9-]{1,128}", attempt_uid)
        )
    ):
        raise ValueError(
            "Expected TrainingRun or Model and exact resource and attempt UIDs"
        )
    return pb.TrainingDiagnosticScope(
        **identity, resource_kind=kind, attempt_uid=attempt_uid
    )


def check_summary(
    resource: pb.Resource,
    request: pb.GetTrainingDiagnosticsSummaryRequest,
    response: pb.TrainingDiagnosticsSummaryResponse,
):
    scope = request.scope
    owner = scope.uid if scope.resource_kind == "TrainingRun" else producer(resource)
    if (
        response.resource_uid != scope.uid
        or (scope.attempt_uid and response.attempt_uid != scope.attempt_uid)
        or not response.training_run_uid.strip()
        or (owner and owner != response.training_run_uid)
        or (
            response.not_modified
            and (
                not request.HasField("if_revision")
                or request.if_revision != response.revision
                or request.if_state_token != response.state_token
            )
        )
    ):
        raise RuntimeError("Diagnostics summary identity or condition changed")
    return response


def check_diagnostics(request, page):
    if (
        page.resource_uid != request.scope.uid
        or page.attempt_uid != request.scope.attempt_uid
    ):
        raise RuntimeError("Unexpected diagnostics identity")
    # Polls can return the same cursor when caught up. Resync requires the
    # application to discard cached history and choose a fresh starting point.
    if (
        not page.resync
        and page.has_more
        and (not page.cursor or page.cursor == request.cursor)
    ):
        raise RuntimeError("Diagnostics cursor did not advance")
    return page
