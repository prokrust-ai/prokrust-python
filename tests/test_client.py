import pytest
from sdk_helpers import example

from prokrust import AsyncClient, Client, Code, ConnectError, Resource, RunError

RUN = dict(namespace="work", name="model", uid="uid-1", generation="3")
READY = dict(RUN, status={"observedGeneration": 3, "phase": "Succeeded"})
FILE = dict(manifestDigest="sha256:digest", files=[{"sizeBytes": "9007199254740993"}])


def test_workflow(server, tmp_path):
    settings, calls, replies = server
    token = tmp_path / "token"
    token.write_text("test-one\n")
    stale = dict(RUN, status={"phase": "Succeeded", "observedGeneration": 2})
    replies.extend(
        (200, payload)
        for payload in [
            {},
            {},
            RUN,
            RUN,
            RUN,
            {"resources": [RUN], "nextPageToken": "opaque+"},
            {"resources": [RUN]},
            {"resources": []},
            RUN,
            stale,
            READY,
            {"trainingRunUid": "uid-1", "reportJson": "{}"},
            {"resources": []},
            RUN,
            READY,
            FILE,
            {"file": {}, "manifestDigest": "sha256:digest", "totalRows": "128"},
        ]
    )
    with Client(**settings, ksa_token_file=token) as c:
        c.get_namespace_setup()
        token.write_text("test-two")
        c.list_connector_providers()
        c.tables.get("model")
        c.get_prediction_query("model")
        c.get_snapshot_preparation("model")
        assert len(list(c.tables.list(page_size=1))) == 2
        assert list(c.training.list()) == []
        run = c.training.create("model", example("TrainingRun"))
        ready = c.training.wait(run, timeout=3, interval=0.001)
        assert c.training.report(ready).report_json == "{}"
        assert list(c.predictions.list()) == []
        scores = c.predictions.create("model", example("PredictionRun"))
        entry = next(c.predictions.files(c.predictions.wait(scores)))
        assert entry.file.size_bytes == 9007199254740993
        assert c.predictions.preview(scores, entry).total_rows == 128
    assert calls[0][1] == "Bearer test-one"
    assert all(token == "Bearer test-two" for _, token, _ in calls[1:])
    assert (
        calls[1][0]
        == "/prokrust.api.v1alpha1.ProviderCatalogService/ListConnectorProviders"
    )
    assert calls[6][2]["pageToken"] == "opaque+"
    assert calls[8][2]["spec"]["seed"] == "42"
    assert calls[-1][2]["uid"] == "uid-1" and calls[-1][2]["rowLimit"] == 5
    assert not replies


async def test_async(server):
    settings, calls, replies = server
    replies.extend(
        [
            (200, {"resources": [RUN]}),
            (200, RUN),
            (200, READY),
            (403, {"code": "permission_denied", "message": "denied"}),
        ]
    )
    async with AsyncClient(**settings, ksa_token=lambda: "test") as client:
        assert [r.name async for r in client.tables.list()] == ["model"]
        run = await client.training.create("model", example("TrainingRun"))
        assert (await client.training.wait(run)).uid == "uid-1"
        with pytest.raises(ConnectError) as err:
            await client.predictions.get("model")
        assert err.value.code == Code.PERMISSION_DENIED
    assert len(calls) == 4


def test_fail_closed(server):
    settings, calls, replies = server
    run = Resource(namespace="work", uid="uid-1", name="model")
    with pytest.raises(ValueError):
        Client(**settings)
    with Client(**settings, ksa_token=lambda: " ") as client, pytest.raises(ValueError):
        client.tables.get("model")
    assert not calls
    replies.extend(
        [
            (200, dict(READY, uid="replacement")),
            (200, dict(RUN, status={"phase": "Failed", "observedGeneration": 3})),
            (307, {}),
            (200, {"nextPageToken": "bad"}),
            (200, {"nextPageToken": "bad"}),
            (200, dict(FILE, hasMore=True)),
            (200, {"trainingRunUid": "other"}),
            (503, {"code": "unavailable", "message": "unavailable"}),
        ]
    )
    with Client(**settings, ksa_token=lambda: "test") as client:
        with pytest.raises(TypeError):
            client.predictions.create("model", {"nested": [2**53]})
        for _ in range(2):
            with pytest.raises(RunError):
                client.training.wait(run, timeout=1)
        with pytest.raises(ConnectError):
            client.tables.get("model")
        with pytest.raises(RuntimeError, match="Repeated"):
            list(client.tables.list())
        with pytest.raises(RuntimeError, match="advance"):
            list(client.predictions.files(run))
        with pytest.raises(RuntimeError, match="UID"):
            client.training.report(run)
        with pytest.raises(ConnectError):
            client.training.create("model", example("TrainingRun"))
    assert len(calls) == 8 and not replies
    assert all(path != "/login" for path, _, _ in calls)
