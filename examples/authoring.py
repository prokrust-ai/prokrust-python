"""Create and prepare a Synthetic graph in a disposable workspace."""

import json
import os
import time
from pathlib import Path

from prokrust import Client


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
    specs = json.loads(Path(__file__).with_name("synthetic.json").read_text())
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
        kind, "fixture", json.dumps(specs["fixture"]).encode()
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
    config = json.loads(selector.config_json)
    if config.get("dataset") != "events":
        raise RuntimeError("Expected the Synthetic events dataset")
    for name in ("events", "reference"):
        specs[name]["source"] = {
            "connectionRef": {
                "apiVersion": kind.api_version,
                "kind": kind.kind,
                "name": connection.name,
            },
            "selector": {"schemaVersion": version, "config": config},
        }
        wait(client.create_table(name, specs[name]), client.tables.get, deadline)
    graph = client.create_graph("event-graph", specs["event-graph"])
    wait(graph, client.get_graph, deadline)
    query = client.create_prediction_query("predict-reading", specs["predict-reading"])
    wait(query, client.get_prediction_query, deadline)
    preview = client.preview_snapshot_preparation("event-data", specs["event-data"])
    print("Advisory preview:", dict(preview.status).get("aliasValidation"))
    preparation = client.create_snapshot_preparation("event-data", specs["event-data"])
    return wait(preparation, client.get_snapshot_preparation, deadline)


if __name__ == "__main__":
    with Client(
        origin=os.environ["PROKRUST_URL"],
        namespace=os.environ["PROKRUST_NAMESPACE"],
        ksa_token_file=os.environ["PROKRUST_TOKEN_FILE"],
    ) as sdk:
        print("Ready:", prepare(sdk).uid)
