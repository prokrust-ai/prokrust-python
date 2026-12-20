from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncGenerator, AsyncIterator, Callable
from contextlib import aclosing, asynccontextmanager
from pathlib import Path

import pyqwest
from connectrpc.compat import google_protobuf_json_codec
from connectrpc.errors import ConnectError

from . import _lifecycle as life
from . import _reads as reads
from . import models
from ._authoring import (
    SELECTOR_LIMIT,
    SourcePage,
    check_name,
    check_type,
    checked_resource,
    connection_ref,
    connection_spec,
    json_object,
    selector_request,
    source_page,
)
from ._common import (
    Config,
    PublishedFile,
    create_request,
    positive,
    spec_object,
    succeeded,
)
from ._lifecycle import DeletionReview
from ._model import Spec, checked_fields
from ._reads import LicenseScope
from ._streams import Download, LogTarget, log_request, validate_event, watch_identity
from .api.v1alpha1 import (
    licensing_connect,
    providers_connect,
    providers_pb2,
    service_connect,
)
from .api.v1alpha1 import licensing_pb2 as lic
from .api.v1alpha1 import service_pb2 as pb
from .api.v1alpha1.providers_pb2 import ConnectionType
from .models import SourceSelector


class AsyncClient:
    """Prokrust client for one workspace. Durations are in seconds."""

    def __init__(
        self,
        origin: str,
        namespace: str,
        *,
        ksa_token_file: str | Path | None = None,
        ksa_token: Callable[[], str] | None = None,
        timeout: float = 30,
        ca_cert: bytes | None = None,
    ):
        self._config = Config(origin, namespace, ksa_token_file, ksa_token, timeout)
        self._review_scope = object()
        self._transport = pyqwest.HTTPTransport(
            follow_redirects=False,
            tls_include_system_certs=ca_cert is None,
            tls_ca_cert=ca_cert,
        )
        self._http = pyqwest.Client(self._transport)
        options = dict(
            codec=google_protobuf_json_codec(),
            http_client=self._http,
            send_compression=None,
            timeout_ms=max(1, int(timeout * 1000)),
        )
        base = self._config.origin
        self._catalog = service_connect.CatalogServiceClient(base, **options)
        self._licensing = licensing_connect.LicensingServiceClient(base, **options)
        self._providers = providers_connect.ProviderCatalogServiceClient(
            base, **options
        )
        self.tables = Resources(
            self, self._catalog.get_table, self._catalog.list_tables
        )
        self.training = Training(
            self, service_connect.TrainingServiceClient(base, **options)
        )
        self.predictions = Predictions(
            self, service_connect.PredictionServiceClient(base, **options)
        )

        # Keep the per-envelope bound off unary reports and resource pages.
        stream_options = dict(options, read_max_bytes=4 * 1024 * 1024)
        self._stream_catalog = service_connect.CatalogServiceClient(
            base, **stream_options
        )
        self._stream_training = service_connect.TrainingServiceClient(
            base, **stream_options
        )
        self._stream_prediction = service_connect.PredictionServiceClient(
            base, **stream_options
        )

    async def __aenter__(self) -> AsyncClient:
        return self

    async def __aexit__(self, *args) -> None:
        await self.close()

    async def close(self) -> None:
        await self._transport.aclose()

    async def _call(self, method, request, *, timeout: float | None = None):
        headers = await asyncio.to_thread(self._config.headers)
        limit = (
            self._config.timeout
            if timeout is None
            else min(timeout, self._config.timeout)
        )
        return await method(
            request, headers=headers, timeout_ms=max(1, int(positive(limit) * 1000))
        )

    async def get_namespace_setup(self) -> pb.GetNamespaceSetupResponse:
        return await self._call(
            self._catalog.get_namespace_setup,
            pb.GetNamespaceSetupRequest(namespace=self._config.namespace),
        )

    async def list_connector_providers(
        self,
    ) -> providers_pb2.ListConnectorProvidersResponse:
        return await self._call(
            self._providers.list_connector_providers,
            providers_pb2.ListConnectorProvidersRequest(
                namespace=self._config.namespace
            ),
        )

    async def _get(self, method, name: str) -> pb.Resource:
        check_name(name)
        namespace = self._config.namespace
        response = await self._call(
            method, pb.GetResourceRequest(namespace=namespace, name=name)
        )
        return checked_resource(response, namespace, name)

    async def _submit(
        self,
        method,
        name: str,
        spec: Spec,
        expected: type[Spec],
        *,
        preview: bool = False,
    ) -> pb.Resource:
        check_name(name)
        namespace = self._config.namespace
        response = await self._call(
            method, create_request(namespace, name, checked_fields(spec, expected))
        )
        return checked_resource(response, namespace, name, preview=preview)

    async def get_prediction_query(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_prediction_query, name)

    async def get_snapshot_preparation(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_snapshot_preparation, name)

    async def create_table(self, name: str, spec: models.TableSpec) -> pb.Resource:
        return await self._submit(
            self._catalog.create_table, name, spec, models.TableSpec
        )

    async def create_graph(self, name: str, spec: models.GraphSpec) -> pb.Resource:
        return await self._submit(
            self._catalog.create_graph, name, spec, models.GraphSpec
        )

    async def get_graph(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_graph, name)

    async def create_prediction_query(
        self, name: str, spec: models.PredictionQuerySpec
    ) -> pb.Resource:
        return await self._submit(
            self._catalog.create_prediction_query,
            name,
            spec,
            models.PredictionQuerySpec,
        )

    async def preview_snapshot_preparation(
        self, name: str, spec: models.SnapshotPreparationSpec
    ) -> pb.Resource:
        """Return an advisory preview without persisting a resource or reserving capacity."""
        return await self._submit(
            self._catalog.preview_snapshot_preparation,
            name,
            spec,
            models.SnapshotPreparationSpec,
            preview=True,
        )

    async def create_snapshot_preparation(
        self, name: str, spec: models.SnapshotPreparationSpec
    ) -> pb.Resource:
        return await self._submit(
            self._catalog.create_snapshot_preparation,
            name,
            spec,
            models.SnapshotPreparationSpec,
        )

    async def create_source_connection(
        self, kind: ConnectionType, name: str, spec: models.ConnectionSpec
    ) -> pb.Resource:
        """Create a connection using the discovered type and its matching spec."""
        check_type(kind)
        check_name(name)
        spec_json = connection_spec(kind, spec)
        namespace = self._config.namespace
        request = providers_pb2.CreateSourceConnectionRequest(
            namespace=namespace, type=kind, name=name, spec_json=spec_json
        )
        response = await self._call(self._providers.create_source_connection, request)
        return checked_resource(response, namespace, name)

    async def get_source_connection(
        self, kind: ConnectionType, name: str
    ) -> pb.Resource:
        check_type(kind)
        check_name(name)
        namespace = self._config.namespace
        request = providers_pb2.GetSourceConnectionRequest(
            namespace=namespace, type=kind, name=name
        )
        response = await self._call(self._providers.get_source_connection, request)
        return checked_resource(response, namespace, name)

    async def list_source_connections(
        self, kind: ConnectionType, *, page_size: int = 0
    ) -> AsyncIterator[pb.Resource]:
        """List one registered type lazily. Page size zero uses the server default."""
        check_type(kind)
        if not 0 <= page_size <= 12:
            raise ValueError("Connection page size must be 0..12")
        namespace = self._config.namespace
        request = providers_pb2.ListSourceConnectionsRequest(
            namespace=namespace, type=kind, page_size=page_size
        )
        seen = set()
        while True:
            page = await self._call(self._providers.list_source_connections, request)
            token = page.continue_token
            if token in seen or len(token.encode()) > 4096:
                raise RuntimeError("Invalid or repeated connection continuation token")
            for item in page.connections:
                yield checked_resource(item, namespace, item.name)
            if not token:
                return
            request.continue_token = token
            seen.add(token)

    async def probe_source_connection(
        self, kind: ConnectionType, connection: pb.Resource
    ) -> bytes:
        """Return connector ProtoJSON. Check usable even when the RPC succeeds."""
        namespace = self._config.namespace
        request = providers_pb2.ProbeSourceConnectionRequest(
            namespace=namespace, connection=connection_ref(namespace, kind, connection)
        )
        response = await self._call(self._providers.probe_source_connection, request)
        json_object(response.response_json)
        return response.response_json

    async def browse_connector_sources(
        self,
        kind: ConnectionType,
        connection: pb.Resource,
        *,
        parent: SourceSelector | None = None,
        page_size: int = 0,
        page_token: bytes = b"",
    ) -> SourcePage:
        """Browse the root or a selected parent. Pass next_page_token unchanged."""
        if (
            not 0 <= page_size <= 1000
            or not isinstance(page_token, bytes)
            or len(page_token) > SELECTOR_LIMIT
        ):
            raise ValueError("Invalid browse size or page token")
        namespace = self._config.namespace
        request = providers_pb2.BrowseConnectorSourcesRequest(
            namespace=namespace,
            connection=connection_ref(namespace, kind, connection),
            parent=selector_request(kind, parent) if parent is not None else None,
            page_size=page_size,
            page_token=page_token,
        )
        response = await self._call(self._providers.browse_connector_sources, request)
        return source_page(response.response_json, page_token, kind)

    async def inspect_connector_source(
        self, kind: ConnectionType, connection: pb.Resource, selector: SourceSelector
    ) -> bytes:
        """Inspect an advertised selector and return the connector's original ProtoJSON."""
        namespace = self._config.namespace
        request = providers_pb2.InspectConnectorSourceRequest(
            namespace=namespace,
            connection=connection_ref(namespace, kind, connection),
            selector=selector_request(kind, selector),
        )
        response = await self._call(self._providers.inspect_connector_source, request)
        json_object(response.response_json)
        return response.response_json

    @asynccontextmanager
    async def _stream(self, method, request, timeout):
        limit = max(1, int(min(positive(timeout), 900) * 1000))
        headers = await asyncio.to_thread(self._config.headers)
        try:
            async with aclosing(
                method(request, headers=headers, timeout_ms=limit)
            ) as responses:
                yield responses
        except ConnectError as exc:
            if headers["Authorization"].removeprefix("Bearer ") in exc.message:
                raise ConnectError(
                    exc.code, "Stream error contained a credential"
                ) from None
            raise

    async def _watch(
        self, method, identity, timeout
    ) -> AsyncGenerator[pb.WatchResourceResponse, None]:
        request = pb.WatchResourceRequest(**identity)
        previous = None
        async with self._stream(method, request, timeout) as responses:
            async for event in responses:
                validate_event(event, identity, previous)
                previous = event.type
                yield event
        if previous is None:
            raise RuntimeError("Watch ended without a snapshot")

    async def _log_targets(self, method, kind, resource) -> list[LogTarget]:
        identity = self._config.identity(resource)
        page = await self._call(method, pb.ListLogTargetsRequest(**identity))
        targets = []
        for item in page.targets:
            if not item.pod_name.strip() or not item.container.strip():
                raise RuntimeError("Invalid log target")
            targets.append(
                LogTarget(item.pod_name, item.container, item.phase, kind, **identity)
            )
        return targets

    async def _logs(
        self, method, request, timeout
    ) -> AsyncGenerator[pb.StreamLogsResponse, None]:
        async with self._stream(method, request, timeout) as responses:
            async for line in responses:
                if (
                    line.pod_name != request.pod_name
                    or line.container != request.container
                ):
                    raise RuntimeError("Log target changed")
                yield line

    async def _files(
        self, method, resource: pb.Resource, page_size: int
    ) -> AsyncIterator[PublishedFile]:
        if not 0 <= page_size <= 100:
            raise ValueError("File page size must be 0..100")
        request = pb.ListArtifactFilesRequest(
            **self._config.identity(resource), page_size=page_size
        )
        digest = ""
        while True:
            page = await self._call(method, request)
            if not page.manifest_digest or (digest and digest != page.manifest_digest):
                raise RuntimeError("Missing or changed manifest")
            digest = page.manifest_digest
            if page.has_more and page.next_offset <= request.offset:
                raise RuntimeError("File offset did not advance")
            for item in page.files:
                yield PublishedFile(digest, item)
            if not page.has_more:
                return
            request.offset = page.next_offset

    def list_table_snapshot_files(
        self, snapshot: pb.Resource, *, page_size: int = 0
    ) -> AsyncIterator[PublishedFile]:
        """Iterate over a single table snapshot manifest, fetching pages as needed."""
        return self._files(self._catalog.list_table_snapshot_files, snapshot, page_size)

    async def _download(self, method, resource, entry, timeout) -> bytes:
        if resource.deletion_timestamp:
            raise ValueError("Resource is deleting")
        download = Download(self._config.identity(resource), entry)
        async with self._stream(
            method, download.request, min(positive(timeout), 300)
        ) as responses:
            async for chunk in responses:
                download.append(chunk)
        return download.finish()

    async def download_table_snapshot_file(
        self, snapshot: pb.Resource, entry: PublishedFile, *, timeout: float = 300
    ) -> bytes:
        """Return verified bytes for an entry from list_table_snapshot_files."""
        return await self._download(
            self._stream_catalog.download_table_snapshot_file, snapshot, entry, timeout
        )

    async def download_prediction_run_file(
        self, run: pb.Resource, entry: PublishedFile, *, timeout: float = 300
    ) -> bytes:
        """Return verified bytes for an entry from predictions.files."""
        return await self._download(
            self._stream_prediction.download_prediction_run_file, run, entry, timeout
        )

    def watch_table_snapshot(
        self, resource: pb.Resource | str, *, timeout: float = 900
    ) -> AsyncGenerator[pb.WatchResourceResponse, None]:
        """Watch one TableSnapshot by resource or pin its initial UID by name."""
        return self._watch(
            self._stream_catalog.watch_table_snapshot,
            watch_identity(self._config.namespace, resource),
            timeout,
        )

    async def list_table_snapshot_log_targets(
        self, resource: pb.Resource
    ) -> list[LogTarget]:
        """Discover the available TableSnapshot containers for this UID."""
        return await self._log_targets(
            self._catalog.list_table_snapshot_log_targets, "TableSnapshot", resource
        )

    def stream_table_snapshot_logs(
        self,
        resource: pb.Resource,
        target: LogTarget,
        *,
        tail_lines: int = 0,
        follow: bool = False,
        timeout: float = 900,
    ) -> AsyncGenerator[pb.StreamLogsResponse, None]:
        """Stream this TableSnapshot target once. Zero tail_lines starts at the beginning."""
        request = log_request(
            "TableSnapshot", self._config.identity(resource), target, tail_lines, follow
        )
        return self._logs(
            self._stream_catalog.stream_table_snapshot_logs, request, timeout
        )

    def watch_graph_snapshot(
        self, resource: pb.Resource | str, *, timeout: float = 900
    ) -> AsyncGenerator[pb.WatchResourceResponse, None]:
        """Watch one GraphSnapshot by resource or pin its initial UID by name."""
        return self._watch(
            self._stream_catalog.watch_graph_snapshot,
            watch_identity(self._config.namespace, resource),
            timeout,
        )

    async def list_graph_snapshot_log_targets(
        self, resource: pb.Resource
    ) -> list[LogTarget]:
        """Discover the available GraphSnapshot containers for this UID."""
        return await self._log_targets(
            self._catalog.list_graph_snapshot_log_targets, "GraphSnapshot", resource
        )

    def stream_graph_snapshot_logs(
        self,
        resource: pb.Resource,
        target: LogTarget,
        *,
        tail_lines: int = 0,
        follow: bool = False,
        timeout: float = 900,
    ) -> AsyncGenerator[pb.StreamLogsResponse, None]:
        """Stream this GraphSnapshot target once. Zero tail_lines starts at the beginning."""
        request = log_request(
            "GraphSnapshot", self._config.identity(resource), target, tail_lines, follow
        )
        return self._logs(
            self._stream_catalog.stream_graph_snapshot_logs, request, timeout
        )

    def watch_snapshot_build(
        self, resource: pb.Resource | str, *, timeout: float = 900
    ) -> AsyncGenerator[pb.WatchResourceResponse, None]:
        """Watch one SnapshotBuild by resource or pin its initial UID by name."""
        return self._watch(
            self._stream_catalog.watch_snapshot_build,
            watch_identity(self._config.namespace, resource),
            timeout,
        )

    async def list_snapshot_build_log_targets(
        self, resource: pb.Resource
    ) -> list[LogTarget]:
        """Discover the available SnapshotBuild containers for this UID."""
        return await self._log_targets(
            self._catalog.list_snapshot_build_log_targets, "SnapshotBuild", resource
        )

    def stream_snapshot_build_logs(
        self,
        resource: pb.Resource,
        target: LogTarget,
        *,
        tail_lines: int = 0,
        follow: bool = False,
        timeout: float = 900,
    ) -> AsyncGenerator[pb.StreamLogsResponse, None]:
        """Stream this SnapshotBuild target once. Zero tail_lines starts at the beginning."""
        request = log_request(
            "SnapshotBuild", self._config.identity(resource), target, tail_lines, follow
        )
        return self._logs(
            self._stream_catalog.stream_snapshot_build_logs, request, timeout
        )

    def watch_training_run(
        self, resource: pb.Resource | str, *, timeout: float = 900
    ) -> AsyncGenerator[pb.WatchResourceResponse, None]:
        """Watch one TrainingRun by resource or pin its initial UID by name."""
        return self._watch(
            self._stream_training.watch_training_run,
            watch_identity(self._config.namespace, resource),
            timeout,
        )

    async def list_training_run_log_targets(
        self, resource: pb.Resource
    ) -> list[LogTarget]:
        """Discover the available TrainingRun containers for this UID."""
        return await self._log_targets(
            self.training._service.list_training_run_log_targets,
            "TrainingRun",
            resource,
        )

    def stream_training_run_logs(
        self,
        resource: pb.Resource,
        target: LogTarget,
        *,
        tail_lines: int = 0,
        follow: bool = False,
        timeout: float = 900,
    ) -> AsyncGenerator[pb.StreamLogsResponse, None]:
        """Stream this TrainingRun target once. Zero tail_lines starts at the beginning."""
        request = log_request(
            "TrainingRun", self._config.identity(resource), target, tail_lines, follow
        )
        return self._logs(
            self._stream_training.stream_training_run_logs, request, timeout
        )

    def watch_prediction_run(
        self, resource: pb.Resource | str, *, timeout: float = 900
    ) -> AsyncGenerator[pb.WatchResourceResponse, None]:
        """Watch one PredictionRun by resource or pin its initial UID by name."""
        return self._watch(
            self._stream_prediction.watch_prediction_run,
            watch_identity(self._config.namespace, resource),
            timeout,
        )

    async def list_prediction_run_log_targets(
        self, resource: pb.Resource
    ) -> list[LogTarget]:
        """Discover the available PredictionRun containers for this UID."""
        return await self._log_targets(
            self.predictions._service.list_prediction_run_log_targets,
            "PredictionRun",
            resource,
        )

    def stream_prediction_run_logs(
        self,
        resource: pb.Resource,
        target: LogTarget,
        *,
        tail_lines: int = 0,
        follow: bool = False,
        timeout: float = 900,
    ) -> AsyncGenerator[pb.StreamLogsResponse, None]:
        """Stream this PredictionRun target once. Zero tail_lines starts at the beginning."""
        request = log_request(
            "PredictionRun", self._config.identity(resource), target, tail_lines, follow
        )
        return self._logs(
            self._stream_prediction.stream_prediction_run_logs, request, timeout
        )

    def watch_training_study(
        self, resource: pb.Resource | str, *, timeout: float = 900
    ) -> AsyncGenerator[pb.WatchResourceResponse, None]:
        """Watch one TrainingStudy by resource or pin its initial UID by name."""
        return self._watch(
            self._stream_training.watch_training_study,
            watch_identity(self._config.namespace, resource),
            timeout,
        )

    def watch_inference_endpoint(
        self, resource: pb.Resource | str, *, timeout: float = 900
    ) -> AsyncGenerator[pb.WatchResourceResponse, None]:
        """Watch one InferenceEndpoint by resource or pin its initial UID by name."""
        return self._watch(
            self._stream_prediction.watch_inference_endpoint,
            watch_identity(self._config.namespace, resource),
            timeout,
        )

    async def _update(
        self, method, resource: pb.Resource, spec: Spec, expected: type[Spec]
    ) -> pb.Resource:
        request = pb.UpdateResourceRequest(
            **life.versioned(self._config, resource),
            spec=spec_object(checked_fields(spec, expected)),
        )
        return life.checked(request, await self._call(method, request))

    async def set_resource_title(
        self, kind: str, resource: pb.Resource, title: str
    ) -> pb.Resource:
        """Set the title annotation. Pass an explicit empty string to clear it."""
        life.check_title(kind, title)
        request = pb.SetResourceTitleRequest(
            **life.versioned(self._config, resource), kind=kind, title=title
        )
        return life.checked(
            request, await self._call(self._catalog.set_resource_title, request)
        )

    async def _cancel(self, method, resource: pb.Resource) -> pb.Resource:
        request = pb.CancelResourceRequest(**life.versioned(self._config, resource))
        return life.checked(request, await self._call(method, request))

    async def cancel_snapshot_build(
        self, resource: pb.Resource
    ) -> pb.CancelBuildResponse:
        """Request cancellation once. Inspect disposition before following the build."""
        request = pb.CancelResourceRequest(**life.versioned(self._config, resource))
        result = await self._call(self._catalog.cancel_snapshot_build, request)
        life.checked(request, result.resource)
        if result.disposition not in (
            pb.CANCELLATION_DISPOSITION_REQUESTED,
            pb.CANCELLATION_DISPOSITION_ALREADY_TERMINAL,
            pb.CANCELLATION_DISPOSITION_TOO_LATE,
        ):
            raise RuntimeError("Missing or unknown build cancellation disposition")
        return result

    async def retry_snapshot(
        self,
        kind: str,
        resource: pb.Resource,
        request_id: str,
        *,
        resources: models.RetryResources | None = None,
        placement_template: str | None = None,
    ) -> pb.Resource:
        """Start or recover one SnapshotBuild. Reuse the ID only for an identical intent."""
        request = life.snapshot_request(
            self._config, kind, resource, request_id, resources, placement_template
        )
        return life.checked_build(
            request, await self._call(self._catalog.retry_snapshot, request)
        )

    async def retry_snapshot_preparation(
        self,
        resource: pb.Resource,
        *,
        command_id: str,
        sequence: int,
        failed_build_refs: list[pb.BuildAttemptReference],
        resource_overrides: dict[str, models.RetryResources] | None = None,
    ) -> pb.Resource:
        """Submit one explicit retry command for failed preparation steps."""
        request = life.preparation_request(
            self._config,
            resource,
            command_id,
            sequence,
            failed_build_refs,
            resource_overrides,
        )
        return life.checked(
            request, await self._call(self._catalog.retry_snapshot_preparation, request)
        )

    async def review_deletion(self, kind: str, resource: pb.Resource) -> DeletionReview:
        """Fetch permission, dependency, retention and child information for this UID."""
        if kind not in life.REVIEW_KINDS:
            raise ValueError("Unsupported kind for deletion review")
        request = pb.ReviewDeletionRequest(**self._config.identity(resource), kind=kind)
        result = await self._call(self._catalog.review_deletion, request)
        life.checked(request, result.resource)
        return DeletionReview(self._review_scope, kind, result)

    async def _remove(self, method, resource: pb.Resource) -> pb.DeleteResourceResponse:
        request = pb.DeleteResourceRequest(**life.versioned(self._config, resource))
        return life.deleted(request, await self._call(method, request))

    async def delete_source_connection(
        self, kind: ConnectionType, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        """Request deletion of the exact registered connection type and UID."""
        check_type(kind)
        request = providers_pb2.DeleteSourceConnectionRequest(
            **life.versioned(self._config, resource), type=kind
        )
        return life.deleted(
            request,
            await self._call(self._providers.delete_source_connection, request),
            connection=True,
        )

    async def delete_prediction_query_cascade(
        self, review: DeletionReview, request_id: str
    ) -> pb.DeleteResourceResponse:
        """Explicitly request removal of the query and all reviewed children."""
        if not isinstance(review, DeletionReview):
            raise ValueError("A deletion review is required")
        request = review._cascade(self._review_scope, "PredictionQuery", request_id)
        return life.deleted(
            request, await self._call(self._catalog.delete_prediction_query, request)
        )

    async def delete_training_study_with_children(
        self, review: DeletionReview, request_id: str
    ) -> pb.DeleteResourceResponse:
        """Explicitly request removal of the study and all reviewed training runs."""
        if not isinstance(review, DeletionReview):
            raise ValueError("A deletion review is required")
        request = review._cascade(self._review_scope, "TrainingStudy", request_id)
        return life.deleted(
            request,
            await self._call(self.training._service.delete_training_study, request),
        )

    async def update_table(
        self, resource: pb.Resource, spec: models.TableSpec
    ) -> pb.Resource:
        return await self._update(
            self._catalog.update_table, resource, spec, models.TableSpec
        )

    async def update_graph(
        self, resource: pb.Resource, spec: models.GraphSpec
    ) -> pb.Resource:
        return await self._update(
            self._catalog.update_graph, resource, spec, models.GraphSpec
        )

    async def update_prediction_query(
        self, resource: pb.Resource, spec: models.PredictionQuerySpec
    ) -> pb.Resource:
        return await self._update(
            self._catalog.update_prediction_query,
            resource,
            spec,
            models.PredictionQuerySpec,
        )

    async def update_ballista_cluster(
        self, resource: pb.Resource, spec: models.BallistaClusterSpec
    ) -> pb.Resource:
        return await self._update(
            self._catalog.update_ballista_cluster,
            resource,
            spec,
            models.BallistaClusterSpec,
        )

    async def update_prokrust_policy(
        self, resource: pb.Resource, spec: models.ProkrustPolicySpec
    ) -> pb.Resource:
        return await self._update(
            self._catalog.update_prokrust_policy,
            resource,
            spec,
            models.ProkrustPolicySpec,
        )

    async def update_inference_endpoint(
        self, resource: pb.Resource, spec: models.InferenceEndpointSpec
    ) -> pb.Resource:
        return await self._update(
            self.predictions._service.update_inference_endpoint,
            resource,
            spec,
            models.InferenceEndpointSpec,
        )

    async def cancel_table_snapshot(self, resource: pb.Resource) -> pb.Resource:
        return await self._cancel(self._catalog.cancel_table_snapshot, resource)

    async def cancel_graph_snapshot(self, resource: pb.Resource) -> pb.Resource:
        return await self._cancel(self._catalog.cancel_graph_snapshot, resource)

    async def cancel_snapshot_preparation(self, resource: pb.Resource) -> pb.Resource:
        return await self._cancel(self._catalog.cancel_snapshot_preparation, resource)

    async def cancel_training_run(self, resource: pb.Resource) -> pb.Resource:
        return await self._cancel(self.training._service.cancel_training_run, resource)

    async def cancel_training_study(self, resource: pb.Resource) -> pb.Resource:
        return await self._cancel(
            self.training._service.cancel_training_study, resource
        )

    async def cancel_prediction_run(self, resource: pb.Resource) -> pb.Resource:
        return await self._cancel(
            self.predictions._service.cancel_prediction_run, resource
        )

    async def delete_table(self, resource: pb.Resource) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_table, resource)

    async def delete_graph(self, resource: pb.Resource) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_graph, resource)

    async def delete_table_snapshot(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_table_snapshot, resource)

    async def delete_graph_snapshot(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_graph_snapshot, resource)

    async def delete_snapshot_build(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_snapshot_build, resource)

    async def delete_snapshot_preparation(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_snapshot_preparation, resource)

    async def delete_prediction_query(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_prediction_query, resource)

    async def delete_ballista_cluster(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_ballista_cluster, resource)

    async def delete_prokrust_policy(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_prokrust_policy, resource)

    async def delete_artifact_store(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self._catalog.delete_artifact_store, resource)

    async def delete_training_run(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(self.training._service.delete_training_run, resource)

    async def delete_training_study(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(
            self.training._service.delete_training_study, resource
        )

    async def delete_model(self, resource: pb.Resource) -> pb.DeleteResourceResponse:
        return await self._remove(self.training._service.delete_model, resource)

    async def delete_prediction_run(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(
            self.predictions._service.delete_prediction_run, resource
        )

    async def delete_inference_endpoint(
        self, resource: pb.Resource
    ) -> pb.DeleteResourceResponse:
        return await self._remove(
            self.predictions._service.delete_inference_endpoint, resource
        )

    async def _resource_page(
        self, method, size: int, token: str
    ) -> pb.ListResourcesResponse:
        if not 0 <= size <= 500:
            raise ValueError("Resource page size must be 0..500")
        request = pb.ListResourcesRequest(
            namespace=self._config.namespace, page_size=size, page_token=token
        )
        page = await self._call(method, request)
        reads.check_page(token, page.next_page_token, len(page.resources), size or 100)
        reads.check_resources(self._config, page.resources)
        return page

    async def create_artifact_store(
        self, spec: models.ArtifactStoreSpec
    ) -> pb.Resource:
        return await self._submit(
            self._catalog.create_artifact_store,
            "default",
            spec,
            models.ArtifactStoreSpec,
        )

    async def create_ballista_cluster(
        self, spec: models.BallistaClusterSpec
    ) -> pb.Resource:
        return await self._submit(
            self._catalog.create_ballista_cluster,
            "default",
            spec,
            models.BallistaClusterSpec,
        )

    async def create_prokrust_policy(
        self, spec: models.ProkrustPolicySpec
    ) -> pb.Resource:
        return await self._submit(
            self._catalog.create_prokrust_policy,
            "default",
            spec,
            models.ProkrustPolicySpec,
        )

    async def create_table_snapshot(
        self, name: str, spec: models.TableSnapshotSpec
    ) -> pb.Resource:
        return await self._submit(
            self._catalog.create_table_snapshot, name, spec, models.TableSnapshotSpec
        )

    async def create_graph_snapshot(
        self, name: str, spec: models.GraphSnapshotSpec
    ) -> pb.Resource:
        return await self._submit(
            self._catalog.create_graph_snapshot, name, spec, models.GraphSnapshotSpec
        )

    async def create_snapshot_build(
        self, name: str, spec: models.SnapshotBuildSpec
    ) -> pb.Resource:
        return await self._submit(
            self._catalog.create_snapshot_build, name, spec, models.SnapshotBuildSpec
        )

    async def create_training_study(
        self, name: str, spec: models.TrainingStudySpec
    ) -> pb.Resource:
        return await self._submit(
            self.training._service.create_training_study,
            name,
            spec,
            models.TrainingStudySpec,
        )

    async def create_inference_endpoint(
        self, name: str, spec: models.InferenceEndpointSpec
    ) -> pb.Resource:
        return await self._submit(
            self.predictions._service.create_inference_endpoint,
            name,
            spec,
            models.InferenceEndpointSpec,
        )

    async def get_artifact_store(self) -> pb.Resource:
        return await self._get(self._catalog.get_artifact_store, "default")

    async def get_ballista_cluster(self) -> pb.Resource:
        return await self._get(self._catalog.get_ballista_cluster, "default")

    async def get_prokrust_policy(self) -> pb.Resource:
        return await self._get(self._catalog.get_prokrust_policy, "default")

    async def get_table_snapshot(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_table_snapshot, name)

    async def get_graph_snapshot(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_graph_snapshot, name)

    async def get_snapshot_build(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_snapshot_build, name)

    async def get_training_study(self, name: str) -> pb.Resource:
        return await self._get(self.training._service.get_training_study, name)

    async def get_inference_endpoint(self, name: str) -> pb.Resource:
        return await self._get(self.predictions._service.get_inference_endpoint, name)

    async def get_model(self, name: str) -> pb.Resource:
        return await self._get(self.training._service.get_model, name)

    async def list_table_snapshots(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        return await self._resource_page(
            self._catalog.list_table_snapshots, page_size, page_token
        )

    async def list_graph_snapshots(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        return await self._resource_page(
            self._catalog.list_graph_snapshots, page_size, page_token
        )

    async def list_snapshot_builds(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        return await self._resource_page(
            self._catalog.list_snapshot_builds, page_size, page_token
        )

    async def list_training_studies(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        return await self._resource_page(
            self.training._service.list_training_studies, page_size, page_token
        )

    async def list_inference_endpoints(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        return await self._resource_page(
            self.predictions._service.list_inference_endpoints, page_size, page_token
        )

    async def list_graphs(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        return await self._resource_page(
            self._catalog.list_graphs, page_size, page_token
        )

    async def list_prediction_queries(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        if len(page_token.encode()) > 2048:
            raise ValueError("Query token exceeds 2048 bytes")
        return await self._resource_page(
            self._catalog.list_prediction_queries, page_size, page_token
        )

    async def list_snapshot_preparations(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        return await self._resource_page(
            self._catalog.list_snapshot_preparations, page_size, page_token
        )

    async def list_models(
        self, *, page_size: int = 0, page_token: str = ""
    ) -> pb.ListResourcesResponse:
        return await self._resource_page(
            self.training._service.list_models, page_size, page_token
        )

    async def list_snapshot_history(
        self,
        kind: str,
        *,
        parent_name: str = "",
        orphaned_only: bool = False,
        page_size: int = 0,
        page_token: str = "",
    ) -> pb.ListSnapshotHistoryResponse:
        """Select a parent or orphaned snapshots. Zero page size gives counts only."""
        if (
            kind not in ("TableSnapshot", "GraphSnapshot")
            or (orphaned_only and parent_name)
            or (not orphaned_only and not parent_name.strip())
        ):
            raise ValueError(
                "Expected a snapshot kind and either a parent name or orphaned-only history"
            )
        if (
            not 0 <= page_size <= 100
            or len(page_token.encode()) > 2048
            or (not page_size and page_token)
        ):
            raise ValueError("Use 1..100 for pages or 0 without a token for counts")
        request = pb.ListSnapshotHistoryRequest(
            namespace=self._config.namespace,
            snapshot_kind=kind,
            parent_name=parent_name,
            orphaned_only=orphaned_only,
            page_size=page_size,
            page_token=page_token,
        )
        page = await self._call(self._catalog.list_snapshot_history, request)
        reads.check_page(
            page_token, page.next_page_token, len(page.resources), page_size
        )
        if not page_size and page.next_page_token:
            raise RuntimeError("Unexpected token on counts-only history")
        reads.check_resources(self._config, page.resources)
        return page

    async def get_table_snapshot_profile(
        self, resource: pb.Resource
    ) -> pb.GetTableSnapshotProfileResponse:
        """Read full-snapshot statistics. Use HasField to distinguish absent counts."""
        request = pb.GetTableSnapshotProfileRequest(**self._config.identity(resource))
        response = await self._call(self._catalog.get_table_snapshot_profile, request)
        ref = response.snapshot_ref
        if (
            ref.namespace != request.namespace
            or ref.kind != "TableSnapshot"
            or ref.name != request.name
            or ref.uid != request.uid
            or response.scope != "FullSnapshot"
            or not reads.valid_digest(response.manifest_digest)
        ):
            raise RuntimeError("Unexpected profile identity")
        return response

    async def get_table_snapshot_conversion_report(
        self, resource: pb.Resource, manifest_digest: str, *, report_index: int = 0
    ) -> pb.ConversionReportResponse:
        """Use the published manifest or an explicit empty digest for a failed conversion."""
        if manifest_digest != "" and not reads.valid_digest(manifest_digest):
            raise ValueError("Expected a manifest digest or an empty string")
        request = pb.GetConversionReportRequest(
            **self._config.identity(resource),
            manifest_digest=manifest_digest,
            report_index=report_index,
        )
        response = await self._call(
            self._catalog.get_table_snapshot_conversion_report, request
        )
        if (
            response.manifest_digest != manifest_digest
            or not reads.valid_digest(response.report_digest)
            or response.total_reports <= report_index
        ):
            raise RuntimeError("Unexpected conversion report identity")
        json_object(response.report_json.encode())
        return response

    async def preview_table_snapshot(
        self,
        resource: pb.Resource,
        entry: PublishedFile,
        *,
        row_offset: int = 0,
        row_limit: int = 5,
        max_bytes: int = 0,
    ) -> pb.PreviewArtifactResponse:
        """Read typed rows from one listed snapshot file."""
        if not reads.valid_digest(entry.manifest_digest) or not reads.valid_digest(
            entry.file.digest
        ):
            raise ValueError("Expected manifest and file digests")
        if not 0 <= row_limit <= 100 or not 0 <= max_bytes <= 1 << 20:
            raise ValueError("Preview exceeds 100 rows or 1 MiB")
        request = pb.PreviewArtifactRequest(
            **self._config.identity(resource),
            manifest_digest=entry.manifest_digest,
            file_index=entry.file.index,
            row_offset=row_offset,
            row_limit=row_limit,
            max_bytes=max_bytes,
        )
        response = await self._call(self._catalog.preview_table_snapshot, request)
        if (
            response.manifest_digest != request.manifest_digest
            or response.file != entry.file
        ):
            raise RuntimeError("Preview identity mismatch")
        if len(response.rows) > (row_limit or 100) or (
            response.has_more
            and (
                not response.rows
                or response.next_row_offset != row_offset + len(response.rows)
            )
        ):
            raise RuntimeError("Unexpected preview offset")
        return response

    async def list_activities(
        self,
        *,
        kinds: list[str] | None = None,
        states: list[str] | None = None,
        page_size: int = 0,
        page_token: str = "",
    ) -> pb.ListActivitiesResponse:
        """Return one inventory page including unavailable roots."""
        if kinds is not None and any(
            kind not in reads.ACTIVITY_KINDS for kind in kinds
        ):
            raise ValueError("Unsupported activity kind")
        request = pb.ListActivitiesRequest(
            namespace=self._config.namespace,
            kinds=kinds,
            states=states,
            **reads.activity_page(page_size, page_token),
        )
        return reads.check_nodes(
            self._config,
            request,
            await self._call(self._catalog.list_activities, request),
            roots=True,
        )

    async def get_activity(
        self, root: pb.ActivityReference, *, page_size: int = 0, page_token: str = ""
    ) -> pb.GetActivityResponse:
        """Inspect related nodes, planned steps and edges for a pinned root."""
        if not reads.valid_ref(self._config, root, reads.ACTIVITY_KINDS):
            raise ValueError("Expected an exact activity root in this workspace")
        request = pb.GetActivityRequest(
            root_ref=root, **reads.activity_page(page_size, page_token)
        )
        return reads.check_nodes(
            self._config,
            request,
            await self._call(self._catalog.get_activity, request),
            root=request.root_ref,
        )

    async def get_activity_execution(
        self,
        owner: pb.ActivityReference,
        *,
        workflow: pb.ActivityReference | None = None,
        page_size: int = 0,
        page_token: str = "",
    ) -> pb.GetActivityExecutionResponse:
        """Pass the returned workflow_ref on later reads to pin one execution."""
        if not reads.valid_ref(
            self._config, owner, {"SnapshotBuild", "TrainingRun", "PredictionRun"}
        ):
            raise ValueError("Expected a pinned build or run in this workspace")
        if workflow is not None and not reads.valid_ref(
            self._config, workflow, {"Workflow"}
        ):
            raise ValueError("Expected a pinned workflow in this workspace")
        request = pb.GetActivityExecutionRequest(
            owner_ref=owner,
            workflow_ref=workflow,
            **reads.activity_page(page_size, page_token),
        )
        return reads.check_execution(
            self._config,
            request,
            await self._call(self._catalog.get_activity_execution, request),
        )

    async def get_license_status(self, scope: LicenseScope) -> lic.LicenseStatus:
        """Read one published license report. Keep snapshot_id for the workload listing."""
        request = lic.GetLicenseStatusRequest(
            **reads.license_target(self._config, scope)
        )
        response = await self._call(self._licensing.get_license_status, request)
        return reads.check_report(request, response.status)

    async def list_license_workloads(
        self,
        scope: LicenseScope,
        *,
        expected_snapshot_id: str = "",
        page_size: int = 0,
        page_token: str = "",
    ) -> lic.ListLicenseWorkloadsResponse:
        """Read one page with the same scope and expected snapshot throughout."""
        if (
            not 0 <= page_size <= 500
            or len(page_token.encode()) > 2048
            or len(expected_snapshot_id.encode()) > 128
        ):
            raise ValueError("License report request exceeds server limits")
        request = lic.ListLicenseWorkloadsRequest(
            **reads.license_target(self._config, scope),
            expected_snapshot_id=expected_snapshot_id,
            page_size=page_size,
            page_token=page_token,
        )
        return reads.check_workloads(
            request, await self._call(self._licensing.list_license_workloads, request)
        )

    async def get_license_activation(
        self, scope: LicenseScope
    ) -> lic.GetLicenseActivationResponse:
        """Read installation activation status. Keep the DNS challenge out of logs."""
        if scope is not LicenseScope.INSTALLATION:
            raise ValueError("Activation status requires LicenseScope.INSTALLATION")
        res = await self._call(
            self._licensing.get_license_activation, lic.GetLicenseActivationRequest()
        )
        if not res.uid.strip() or not res.resource_version.strip():
            raise RuntimeError("Missing activation identity")
        return res

    async def get_model_report(self, model: pb.Resource) -> pb.TrainingReportResponse:
        """Read the producer's verified report using the Model UID."""
        request = pb.GetArtifactRequest(**self._config.identity(model))
        response = await self._call(self.training._service.get_model_report, request)
        return reads.check_model_report(model, response)

    async def get_training_diagnostics_summary(
        self,
        kind: str,
        resource: pb.Resource,
        *,
        attempt_uid: str = "",
        if_revision: int | None = None,
        if_state_token: str = "",
    ) -> pb.TrainingDiagnosticsSummaryResponse:
        """Choose an attempt, or supply a revision and token for a known attempt."""
        if (if_revision is not None) != bool(if_state_token):
            raise ValueError("Supply the previous revision and state token together")
        scope = reads.diagnostic_scope(
            self._config, kind, resource, attempt_uid, required=if_revision is not None
        )
        request = pb.GetTrainingDiagnosticsSummaryRequest(
            scope=scope, if_revision=if_revision, if_state_token=if_state_token
        )
        response = await self._call(
            self.training._service.get_training_diagnostics_summary, request
        )
        return reads.check_summary(resource, request, response)

    async def get_training_metric_series(
        self,
        kind: str,
        resource: pb.Resource,
        *,
        attempt_uid: str,
        metric_keys: list[str],
        axis: str,
        from_value: int | None = None,
        to_value: int | None = None,
        max_points: int = 0,
        cursor: str = "",
    ) -> pb.TrainingMetricSeriesResponse:
        """Read one metric delta, preserving gaps, downsampling and resync."""
        if (
            isinstance(metric_keys, str)
            or not 1 <= len(metric_keys) <= 8
            or any(not key.strip() or len(key.encode()) > 128 for key in metric_keys)
            or axis not in ("epoch", "step", "elapsed")
            or (
                from_value is not None
                and to_value is not None
                and from_value > to_value
            )
            or (max_points and not 4 <= max_points <= 2000)
        ):
            raise ValueError(
                "Expected 1..8 metrics, an epoch, step or elapsed axis, ordered bounds and 4..2000 points or zero"
            )
        request = pb.GetTrainingMetricSeriesRequest(
            scope=reads.diagnostic_scope(self._config, kind, resource, attempt_uid),
            metric_keys=metric_keys,
            axis=axis,
            max_points=max_points,
            cursor=cursor,
            **{"from": from_value, "to": to_value},
        )
        response = await self._call(
            self.training._service.get_training_metric_series, request
        )
        return reads.check_diagnostics(request, response)

    async def get_training_diagnostic_events(
        self,
        kind: str,
        resource: pb.Resource,
        *,
        attempt_uid: str,
        limit: int = 0,
        cursor: str = "",
    ) -> pb.TrainingDiagnosticEventsResponse:
        """Read the latest events or a delta after cursor."""
        if not 0 <= limit <= 200:
            raise ValueError("Event limit must be 0..200")
        request = pb.GetTrainingDiagnosticEventsRequest(
            scope=reads.diagnostic_scope(self._config, kind, resource, attempt_uid),
            limit=limit,
            cursor=cursor,
        )
        response = await self._call(
            self.training._service.get_training_diagnostic_events, request
        )
        return reads.check_diagnostics(request, response)

    async def export_training_diagnostics(
        self, kind: str, resource: pb.Resource, *, attempt_uid: str, cursor: str = ""
    ) -> pb.TrainingDiagnosticsExportResponse:
        """Read a JSON Lines page. Discard partial output on resync or a changed revision."""
        request = pb.ExportTrainingDiagnosticsRequest(
            scope=reads.diagnostic_scope(self._config, kind, resource, attempt_uid),
            cursor=cursor,
        )
        response = await self._call(
            self.training._service.export_training_diagnostics, request
        )
        return reads.check_diagnostics(request, response)


class Resources:
    def __init__(self, client: AsyncClient, get, listing):
        self._client = client
        self._config = client._config
        self._get = get
        self._list = listing

    async def get(self, name: str) -> pb.Resource:
        return await self._client._get(self._get, name)

    async def list(self, *, page_size: int = 0) -> AsyncIterator[pb.Resource]:
        token = ""
        seen = set()
        while True:
            page = await self._client._resource_page(self._list, page_size, token)
            if page.next_page_token in seen:
                raise RuntimeError("Repeated page token")
            for item in page.resources:
                yield item
            if not page.next_page_token:
                return
            token = page.next_page_token
            seen.add(token)


class Runs(Resources):
    def __init__(self, client, get, listing, create):
        super().__init__(client, get, listing)
        self._create = create

    async def wait(
        self, run: pb.Resource, *, timeout: float = 1800, interval: float = 2
    ) -> pb.Resource:
        """Wait for the recorded UID. A timeout leaves the remote job running."""
        identity = self._config.identity(run)
        request = pb.GetResourceRequest(namespace=run.namespace, name=run.name)
        positive(interval)
        deadline = time.monotonic() + positive(timeout)
        while (remaining := deadline - time.monotonic()) > 0:
            current = await self._client._call(self._get, request, timeout=remaining)
            if succeeded(current, identity):
                return current
            await asyncio.sleep(max(0, min(interval, deadline - time.monotonic())))
        raise TimeoutError("Run wait expired")


class Training(Runs):
    async def create(self, name: str, spec: models.TrainingRunSpec) -> pb.Resource:
        return await self._client._submit(
            self._create, name, spec, models.TrainingRunSpec
        )

    def __init__(self, client, service):
        super().__init__(
            client,
            service.get_training_run,
            service.list_training_runs,
            service.create_training_run,
        )
        self._service = service

    async def report(self, run: pb.Resource) -> pb.TrainingReportResponse:
        request = pb.GetArtifactRequest(**self._config.identity(run))
        response = await self._client._call(
            self._service.get_training_run_report, request
        )
        if response.training_run_uid != request.uid:
            raise RuntimeError("Report UID mismatch")
        return response


class Predictions(Runs):
    async def create(self, name: str, spec: models.PredictionRunSpec) -> pb.Resource:
        return await self._client._submit(
            self._create, name, spec, models.PredictionRunSpec
        )

    def __init__(self, client, service):
        super().__init__(
            client,
            service.get_prediction_run,
            service.list_prediction_runs,
            service.create_prediction_run,
        )
        self._service = service

    def files(
        self, run: pb.Resource, *, page_size: int = 0
    ) -> AsyncIterator[PublishedFile]:
        return self._client._files(
            self._service.list_prediction_run_files, run, page_size
        )

    async def preview(
        self,
        run: pb.Resource,
        entry: PublishedFile,
        *,
        row_limit: int = 5,
        row_offset: int = 0,
        max_bytes: int = 0,
    ) -> pb.PreviewArtifactResponse:
        if not entry.manifest_digest:
            raise ValueError("Missing manifest digest")
        request = pb.PreviewArtifactRequest(
            **self._config.identity(run),
            manifest_digest=entry.manifest_digest,
            file_index=entry.file.index,
            row_limit=row_limit,
            row_offset=row_offset,
            max_bytes=max_bytes,
        )
        result = await self._client._call(self._service.preview_prediction_run, request)
        if (
            result.manifest_digest != request.manifest_digest
            or not result.HasField("file")
            or result.file.index != request.file_index
        ):
            raise RuntimeError("Preview identity mismatch")
        if result.has_more and result.next_row_offset <= row_offset:
            raise RuntimeError("Preview offset did not advance")
        return result
