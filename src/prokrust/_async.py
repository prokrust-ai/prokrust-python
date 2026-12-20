from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncIterator, Callable
from pathlib import Path

import pyqwest
from connectrpc.compat import google_protobuf_json_codec

from ._authoring import (
    CONNECTION_LIMIT,
    SELECTOR_LIMIT,
    SourcePage,
    check_name,
    check_selector,
    check_type,
    checked_resource,
    connection_ref,
    json_object,
    source_page,
)
from ._common import Config, PublishedFile, create_request, positive, succeeded
from .api.v1alpha1 import providers_connect, providers_pb2, service_connect
from .api.v1alpha1 import service_pb2 as pb
from .api.v1alpha1.providers_pb2 import ConnectionType, SourceSelector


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
        self, method, name: str, spec: dict, *, preview: bool = False
    ) -> pb.Resource:
        check_name(name)
        namespace = self._config.namespace
        response = await self._call(method, create_request(namespace, name, spec))
        return checked_resource(response, namespace, name, preview=preview)

    async def get_prediction_query(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_prediction_query, name)

    async def get_snapshot_preparation(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_snapshot_preparation, name)

    async def create_table(self, name: str, spec: dict) -> pb.Resource:
        return await self._submit(self._catalog.create_table, name, spec)

    async def create_graph(self, name: str, spec: dict) -> pb.Resource:
        return await self._submit(self._catalog.create_graph, name, spec)

    async def get_graph(self, name: str) -> pb.Resource:
        return await self._get(self._catalog.get_graph, name)

    async def create_prediction_query(self, name: str, spec: dict) -> pb.Resource:
        return await self._submit(self._catalog.create_prediction_query, name, spec)

    async def preview_snapshot_preparation(self, name: str, spec: dict) -> pb.Resource:
        """Return an advisory preview without persisting a resource or reserving capacity."""
        return await self._submit(
            self._catalog.preview_snapshot_preparation, name, spec, preview=True
        )

    async def create_snapshot_preparation(self, name: str, spec: dict) -> pb.Resource:
        return await self._submit(self._catalog.create_snapshot_preparation, name, spec)

    async def create_source_connection(
        self, kind: ConnectionType, name: str, spec_json: bytes
    ) -> pb.Resource:
        """Submit a provider spec once, preserving the original UTF-8 JSON bytes."""
        check_type(kind)
        check_name(name)
        json_object(spec_json, CONNECTION_LIMIT)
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
        if parent is not None:
            check_selector(parent)
        namespace = self._config.namespace
        request = providers_pb2.BrowseConnectorSourcesRequest(
            namespace=namespace,
            connection=connection_ref(namespace, kind, connection),
            parent=parent,
            page_size=page_size,
            page_token=page_token,
        )
        response = await self._call(self._providers.browse_connector_sources, request)
        return source_page(response.response_json, page_token)

    async def inspect_connector_source(
        self, kind: ConnectionType, connection: pb.Resource, selector: SourceSelector
    ) -> bytes:
        """Inspect an advertised selector and return the connector's original ProtoJSON."""
        check_selector(selector)
        namespace = self._config.namespace
        request = providers_pb2.InspectConnectorSourceRequest(
            namespace=namespace,
            connection=connection_ref(namespace, kind, connection),
            selector=selector,
        )
        response = await self._call(self._providers.inspect_connector_source, request)
        json_object(response.response_json)
        return response.response_json


class Resources:
    def __init__(self, client: AsyncClient, get, listing):
        self._client = client
        self._config = client._config
        self._get = get
        self._list = listing

    async def get(self, name: str) -> pb.Resource:
        return await self._client._get(self._get, name)

    async def list(self, *, page_size: int = 0) -> AsyncIterator[pb.Resource]:
        request = pb.ListResourcesRequest(
            namespace=self._config.namespace, page_size=page_size
        )
        seen = set()
        while True:
            page = await self._client._call(self._list, request)
            for item in page.resources:
                yield item
            if not page.next_page_token:
                return
            if page.next_page_token in seen:
                raise RuntimeError("Repeated page token")
            request.page_token = page.next_page_token
            seen.add(request.page_token)


class Runs(Resources):
    def __init__(self, client, get, listing, create):
        super().__init__(client, get, listing)
        self._create = create

    async def create(self, name: str, spec: dict) -> pb.Resource:
        return await self._client._submit(self._create, name, spec)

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
    def __init__(self, client, service):
        super().__init__(
            client,
            service.get_prediction_run,
            service.list_prediction_runs,
            service.create_prediction_run,
        )
        self._service = service

    async def files(
        self, run: pb.Resource, *, page_size: int = 0
    ) -> AsyncIterator[PublishedFile]:
        request = pb.ListArtifactFilesRequest(
            **self._config.identity(run), page_size=page_size
        )
        digest = ""
        while True:
            page = await self._client._call(
                self._service.list_prediction_run_files, request
            )
            if not page.manifest_digest or (digest and digest != page.manifest_digest):
                raise RuntimeError("Missing or changed manifest")
            digest = page.manifest_digest
            for item in page.files:
                yield PublishedFile(digest, item)
            if not page.has_more:
                return
            if page.next_offset <= request.offset:
                raise RuntimeError("File offset did not advance")
            request.offset = page.next_offset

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
