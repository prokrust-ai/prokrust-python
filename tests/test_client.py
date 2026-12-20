import json
import ssl
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from prokrust import AsyncClient, Client, Code, ConnectError, Resource, RunError

RUN = dict(namespace="work", name="model", uid="uid-1", generation="3")
READY = dict(RUN, status={"observedGeneration": 3, "phase": "Succeeded"})
FILE = dict(manifestDigest="sha256:digest", files=[{"sizeBytes": "9007199254740993"}])


@pytest.fixture
def server(tmp_path):
    key, cert = tmp_path / "key", tmp_path / "cert"
    subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "1",
            "-subj",
            "/CN=localhost",
            "-addext",
            "subjectAltName=IP:127.0.0.1",
            "-addext",
            "basicConstraints=critical,CA:FALSE",
            "-keyout",
            str(key),
            "-out",
            str(cert),
        ],
        check=True,
        capture_output=True,
    )
    replies = []
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            assert self.headers["Connect-Protocol-Version"] == "1"
            assert body["namespace"] == "work"
            assert not self.headers.get("Cookie")
            calls.append((self.path, self.headers.get("Authorization"), body))
            status, payload = replies.pop(0)
            self.send_response(status)
            if status == 307:
                self.send_header("Location", "/login")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(json.dumps(payload).encode())))
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode())

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(cert, key)
        http.socket = ctx.wrap_socket(http.socket, server_side=True)
        thread = threading.Thread(target=http.serve_forever, daemon=True)
        thread.start()
        try:
            yield (
                dict(
                    origin=f"https://127.0.0.1:{http.server_port}",
                    namespace="work",
                    ca_cert=cert.read_bytes(),
                ),
                calls,
                replies,
            )
        finally:
            http.shutdown()
            thread.join()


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
        run = c.training.create("model", {"seed": "42", "inputs": [1, True, None]})
        ready = c.training.wait(run, timeout=3, interval=0.001)
        assert c.training.report(ready).report_json == "{}"
        assert list(c.predictions.list()) == []
        scores = c.predictions.create("model", {"modelSource": {"name": "model"}})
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
        run = await client.training.create("model", {})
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
        with pytest.raises(ValueError):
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
            client.training.create("model", {})
    assert len(calls) == 8 and not replies
    assert all(path != "/login" for path, _, _ in calls)
