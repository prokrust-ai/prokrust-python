import base64
import json
import time
from pathlib import Path

import pytest
from sdk_helpers import example

from examples.authoring import prepare, wait
from prokrust import (
    AsyncClient,
    Client,
    Code,
    ConnectError,
    ConnectionType,
    Resource,
    SourceSelector,
    models,
)

TYPE = {"apiVersion": "sources.prokrust.ai/v1beta1", "kind": "SyntheticConnection"}
KIND = ConnectionType(api_version=TYPE["apiVersion"], kind=TYPE["kind"])
CONN = {"namespace": "work", "name": "fixture", "uid": "uid-fixture"}
REF = {"type": TYPE, "name": "fixture", "uid": "uid-fixture"}


def b64(data):
    return base64.b64encode(data).decode()


def discovery(payload):
    return {"responseJson": b64(json.dumps(payload).encode())}


def test_synthetic_example(server):
    settings, calls, replies = server
    specs = json.loads(Path(__file__).with_name("synthetic.json").read_text())
    providers = {
        "providers": [
            {
                "id": "prokrust.ai/synthetic",
                "enabled": True,
                "connections": [{"type": TYPE}],
                "capabilities": ["probe", "browse", "inspect"],
                "selectors": [{"schemaVersion": "v1", "defaultForNew": True}],
            }
        ]
    }
    selector = b64(b'{"dataset":"events"}')
    conditions = [
        dict(type=name, status="True", observedGeneration=1)
        for name in ["RuntimeReady", "ArtifactAccessReady", "AcceptingNewScans"]
    ]
    responses = [
        providers,
        CONN,
        dict(
            CONN,
            generation="1",
            status=dict(observedGeneration=1, conditions=conditions),
        ),
        discovery({"usable": True}),
        discovery(
            {
                "entries": [
                    {
                        "selectable": True,
                        "selector": {"schemaVersion": "v1", "canonicalJson": selector},
                    }
                ]
            }
        ),
        discovery({"metadata": {"estimatedRows": "128"}}),
    ]
    for name in ["events", "reference", "event-graph", "predict-reading", "event-data"]:
        resource = dict(namespace="work", name=name, uid="uid-" + name, generation="1")
        if name == "event-data":
            responses.append(
                dict(namespace="work", name=name, status={"advisory": True})
            )
        responses.extend(
            [
                resource,
                dict(resource, status={"phase": "Ready", "observedGeneration": 1}),
            ]
        )
    replies.extend((200, response) for response in responses)
    with Client(**settings, ksa_token=lambda: f"projected-{len(calls)}") as client:
        assert prepare(client).name == "event-data"
    assert not replies
    assert [path.split("/")[-1] for path, _, _ in calls] == (
        "ListConnectorProviders CreateSourceConnection GetSourceConnection ProbeSourceConnection "
        "BrowseConnectorSources InspectConnectorSource CreateTable GetTable CreateTable GetTable "
        "CreateGraph GetGraph CreatePredictionQuery GetPredictionQuery PreviewSnapshotPreparation "
        "CreateSnapshotPreparation GetSnapshotPreparation"
    ).split()
    assert all(
        header == f"Bearer projected-{i}" for i, (_, header, _) in enumerate(calls)
    )
    assert calls[1][2]["type"] == TYPE
    assert json.loads(base64.b64decode(calls[1][2]["specJson"])) == specs["fixture"]
    for _, _, body in calls[3:6]:
        assert body["connection"] == REF
    assert "parent" not in calls[4][2]
    assert calls[5][2]["selector"] == {"schemaVersion": "v1", "configJson": selector}
    for method, _, body in calls[6:]:
        if not method.split("/")[-1].startswith("Get"):
            assert body["spec"] == specs[body["name"]]


async def test_async_authoring_and_paging(server):
    settings, calls, replies = server
    config = b'{"dataset":"events"}'
    fixture = models.SyntheticConnectionSpec(
        seed=42, partitions=2, rows_per_partition=64
    )
    token = b"\x00\xff\x01"
    page = discovery(
        {
            "nextPageToken": b64(token),
            "entries": [
                {
                    "selectable": True,
                    "selector": {"schemaVersion": "v1", "canonicalJson": b64(config)},
                }
            ],
        }
    )
    responses = [
        CONN,
        CONN,
        {"continueToken": "opaque+/=="},
        {"connections": [CONN]},
        discovery({"usable": True}),
        page,
        discovery({}),
        {"responseJson": b64(config)},
        CONN,
        CONN,
        CONN,
        CONN,
        dict(namespace="work", name="fixture"),
        CONN,
    ]
    replies.extend((200, response) for response in responses)
    async with AsyncClient(**settings, ksa_token=lambda: "test") as c:
        await c.create_source_connection(KIND, "fixture", fixture)
        conn = await c.get_source_connection(KIND, "fixture")
        assert [
            item.uid async for item in c.list_source_connections(KIND, page_size=1)
        ] == [conn.uid]
        assert json.loads(await c.probe_source_connection(KIND, conn))["usable"]
        result = await c.browse_connector_sources(KIND, conn)
        assert result.response_json == base64.b64decode(page["responseJson"])
        assert result.next_page_token == token
        selector = result.entries[0].selector
        assert selector.config == models.SyntheticSelector(dataset="events")
        await c.browse_connector_sources(KIND, conn, parent=selector, page_token=token)
        assert await c.inspect_connector_source(KIND, conn, selector) == config
        await c.create_table("fixture", example("Table"))
        await c.create_graph("fixture", example("Graph"))
        await c.get_graph("fixture")
        await c.create_prediction_query("fixture", example("PredictionQuery"))
        assert not (
            await c.preview_snapshot_preparation(
                "fixture", example("SnapshotPreparation")
            )
        ).uid
        assert (
            await c.create_snapshot_preparation(
                "fixture", example("SnapshotPreparation")
            )
        ).uid
    assert not replies
    assert json.loads(base64.b64decode(calls[0][2]["specJson"])) == fixture.model_dump(
        exclude_unset=True
    )
    assert calls[2][2]["pageSize"] == 1 and calls[3][2]["continueToken"] == "opaque+/=="
    assert calls[6][2]["pageToken"] == b64(token)
    assert (
        calls[6][2]["parent"]
        == calls[7][2]["selector"]
        == {"configJson": b64(config), "schemaVersion": "v1"}
    )


def test_validation_before_credentials():
    with Client(
        "https://example.org",
        "work",
        ksa_token=lambda: pytest.fail("unexpected credential read"),
    ) as c:
        conn = Resource(**CONN)
        for bad in (b"[]", b"null", b'{"n":NaN}', b'{"key":"\xff"}', b" " * 262145):
            with pytest.raises(TypeError):
                c.create_source_connection(KIND, "fixture", bad)
        for bad_ref in [
            dict(CONN, namespace="other"),
            dict(CONN, uid=""),
            dict(CONN, deletion_timestamp="now"),
        ]:
            with pytest.raises(ValueError):
                c.probe_source_connection(KIND, Resource(**bad_ref))
        with pytest.raises(ValueError):
            c.get_source_connection(ConnectionType(), "fixture")
        with pytest.raises(TypeError):
            c.create_table("events", {"unsafe": 2**53})
        with pytest.raises(ValueError):
            list(c.list_source_connections(KIND, page_size=13))
        with pytest.raises(ValueError):
            c.browse_connector_sources(KIND, conn, page_size=1001)
        with pytest.raises(ValueError):
            c.inspect_connector_source(
                KIND, conn, SourceSelector(schema_version="v1", config_json=b"[]")
            )


def test_connection_and_preview_fail_closed(server):
    settings, calls, replies = server
    replies.extend(
        [
            (200, {"continueToken": "same"}),
            (200, {"continueToken": "same"}),
            (200, dict(CONN, namespace="other")),
            (200, dict(CONN, uid="")),
            (200, dict(CONN, uid="", namespace="other")),
            (200, discovery([])),
            (200, discovery({"entries": [{"selectable": True}]})),
            (200, discovery({"nextPageToken": b64(b"same")})),
            (403, {"code": "permission_denied", "message": "denied"}),
        ]
    )
    with Client(**settings, ksa_token=lambda: "test") as c:
        conn = Resource(**CONN)
        with pytest.raises(RuntimeError, match="repeated"):
            list(c.list_source_connections(KIND))
        with pytest.raises(RuntimeError, match="identity"):
            c.get_source_connection(KIND, "fixture")
        with pytest.raises(RuntimeError, match="identity"):
            c.create_graph("fixture", example("Graph"))
        with pytest.raises(RuntimeError, match="identity"):
            c.preview_snapshot_preparation("fixture", example("SnapshotPreparation"))
        with pytest.raises(ValueError):
            c.probe_source_connection(KIND, conn)
        with pytest.raises(ValueError):
            c.browse_connector_sources(KIND, conn)
        with pytest.raises(RuntimeError, match="Repeated"):
            c.browse_connector_sources(KIND, conn, page_token=b"same")
        with pytest.raises(ConnectError) as exc:
            c.create_source_connection(
                KIND,
                "fixture",
                models.SyntheticConnectionSpec(
                    seed=0, partitions=1, rows_per_partition=0
                ),
            )
        assert exc.value.code == Code.PERMISSION_DENIED
    assert len(calls) == 9 and not replies


def test_wait_rejects_replacement_and_stale_conditions(monkeypatch):
    original = Resource(**CONN)
    deadline = time.monotonic() + 1
    with pytest.raises(RuntimeError, match="replaced"):
        wait(original, lambda _: Resource(**dict(CONN, uid="new")), deadline)
    with pytest.raises(TimeoutError):
        wait(original, lambda _: original, 0)
    monkeypatch.setattr(time, "sleep", lambda _: None)

    def current(observed):
        return Resource(
            **CONN,
            generation=2,
            status={
                "observedGeneration": 2,
                "conditions": [
                    {
                        "type": "RuntimeReady",
                        "observedGeneration": observed,
                        "status": "True",
                    }
                ],
            },
        )

    stale, ready = current(1), current(2)
    replies = iter([stale, ready])
    assert wait(original, lambda _: next(replies), deadline, ("RuntimeReady",)) is ready
