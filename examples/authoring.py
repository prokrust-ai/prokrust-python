"""Create and prepare a Synthetic graph in a disposable workspace."""

import json
import os
import time

from prokrust import Client
from prokrust import models as m


def wait(created, get, deadline, conditions=()):
    print("Waiting for", created.name, created.uid)
    while time.monotonic() < deadline:
        current = get(created.name)
        if current.uid != created.uid or current.deletion_timestamp:
            raise RuntimeError(f"{created.name} replaced or deleting")
        status = dict(current.status)
        generation = current.generation
        if generation > 0 and status.get("observedGeneration") == generation:
            phase = status.get("phase")
            if phase in {"Failed", "Cancelled", "Deleting"}:
                raise RuntimeError(f"{created.name} entered {phase}")
            if conditions:
                ready = {
                    condition["type"]
                    for condition in status.get("conditions", [])
                    if condition["status"] == "True"
                    and dict(condition).get("observedGeneration") == generation
                }
                if ready.issuperset(conditions):
                    return current
            elif phase == "Ready":
                return current
        time.sleep(2)
    raise TimeoutError(f"Timed out waiting for {created.name}")


def prepare(client: Client):
    deadline = time.monotonic() + 1800
    (provider,) = (
        p
        for p in client.list_connector_providers().providers
        if p.enabled and p.id == "prokrust.ai/synthetic"
    )
    if not {"probe", "browse", "inspect"}.issubset(provider.capabilities):
        raise RuntimeError(
            "Synthetic requires probe, browse and inspect for this example"
        )
    (kind,) = (
        form.type
        for form in provider.connections
        if form.type.kind == "SyntheticConnection"
    )
    (version,) = (s.schema_version for s in provider.selectors if s.default_for_new)

    connection = client.create_source_connection(
        kind,
        "fixture",
        m.SyntheticConnectionSpec(seed=42, partitions=2, rows_per_partition=64),
    )
    connection = wait(
        connection,
        lambda name: client.get_source_connection(kind, name),
        deadline,
        ("RuntimeReady", "ArtifactAccessReady", "AcceptingNewScans"),
    )
    if (
        json.loads(client.probe_source_connection(kind, connection)).get("usable")
        is not True
    ):
        raise RuntimeError("Synthetic connection is not usable")
    # Synthetic advertises one selectable Events source at the root.
    (entry,) = client.browse_connector_sources(kind, connection).entries
    selector = entry.selector
    if not entry.selectable or selector is None or selector.schema_version != version:
        raise RuntimeError(
            "Expected a selectable Synthetic source with the default schema"
        )
    client.inspect_connector_source(kind, connection, selector)

    source = m.TableSource(
        connection_ref=m.TableSourceConnectionRef(
            api_version=kind.api_version,
            kind=kind.kind,
            name=connection.name,
        ),
        selector=selector,
    )
    for name, table in tables(source).items():
        wait(client.create_table(name, table), client.tables.get, deadline)

    graph_spec = m.GraphSpec(
        tables={
            alias: m.GraphTable(table_ref=m.ResourceRef(name=alias))
            for alias in ("events", "reference")
        },
        relations=[
            m.GraphRelation(
                name="events-reference",
                source=m.GraphRelationSource(table="events", column="event_id"),
                destination=m.GraphRelationDestination(
                    table="reference", column="event_id"
                ),
                missing_destination=m.GraphRelationMissingDestination.ERROR,
            )
        ],
    )
    graph = client.create_graph("event-graph", graph_spec)
    wait(graph, client.get_graph, deadline)
    query_spec = m.PredictionQuerySpec(
        graph_ref=m.ResourceRef(name=graph.name),
        pql="PREDICT events.reading FOR EACH events.event_id",
    )
    query = client.create_prediction_query("predict-reading", query_spec)
    wait(query, client.get_prediction_query, deadline)

    resources = m.ResourceRequirements(
        requests={"cpu": "250m", "memory": "512Mi", "ephemeral-storage": "512Mi"},
        limits={"cpu": "1", "memory": "2Gi", "ephemeral-storage": "2Gi"},
    )
    spec = m.SnapshotPreparationSpec(
        graph_ref=m.SnapshotPreparationGraphRef(name=graph.name),
        coverage=m.SnapshotPreparationCoverage(complete_through="2026-02-01T00:00:00Z"),
        tables={
            alias: m.SnapshotPreparationTable(
                snapshot_template=m.SnapshotPreparationTableSnapshotTemplate()
            )
            for alias in graph_spec.tables
        },
        execution=m.SnapshotPreparationExecution(
            max_concurrent_table_builds=1,
            table_resources=resources,
            graph_resources=resources,
        ),
    )
    preview = client.preview_snapshot_preparation("event-data", spec)
    print("Advisory preview:", dict(preview.status).get("aliasValidation"))
    preparation = client.create_snapshot_preparation("event-data", spec)
    return wait(preparation, client.get_snapshot_preparation, deadline)


def tables(source: m.TableSource) -> dict[str, m.TableSpec]:
    primary = m.TableColumn(
        name="event_id",
        physical_type=m.TableColumnPhysicalType.UTF8,
        semantic_type=m.TableColumnSemanticType.ID,
        feature=False,
    )
    reading = m.TableColumn(
        name="reading",
        physical_type=m.TableColumnPhysicalType.FLOAT64,
        semantic_type=m.TableColumnSemanticType.NUMERICAL,
        feature=False,
    )
    day = m.TableColumn(
        name="day",
        physical_type=m.TableColumnPhysicalType.UTF8,
        semantic_type=m.TableColumnSemanticType.CATEGORICAL,
        feature=True,
    )

    def table(column: m.TableColumn, field: str) -> m.TableSpec:
        return m.TableSpec(
            source=source,
            columns=[primary, column],
            primary_key=primary.name,
            feature_time_policy=m.TableFeatureTimePolicy.STATIC,
            ingestion=m.TableIngestion(
                columns=[
                    m.TableIngestionColumn(
                        name=column.name,
                        source=m.TableIngestionColumnSource(name=field),
                    )
                ]
            ),
        )

    return {"events": table(reading, "value"), "reference": table(day, "event_time")}


if __name__ == "__main__":
    with Client(
        origin=os.environ["PROKRUST_URL"],
        namespace=os.environ["PROKRUST_NAMESPACE"],
        ksa_token_file=os.environ["PROKRUST_TOKEN_FILE"],
    ) as sdk:
        print("Ready:", prepare(sdk).uid)
