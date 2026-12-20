import json
import ssl
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest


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
            if self.headers.get("Transfer-Encoding") == "chunked":
                raw = bytearray()
                while size := int(self.rfile.readline(), 16):
                    raw.extend(self.rfile.read(size))
                    assert self.rfile.read(2) == b"\r\n"
                self.rfile.readline()
            else:
                raw = self.rfile.read(int(self.headers["Content-Length"]))
            if self.headers.get_content_type() == "application/connect+json":
                assert raw[0] == 0 and int.from_bytes(raw[1:5], "big") == len(raw) - 5
                raw = raw[5:]
            body = json.loads(raw)
            assert self.headers["Connect-Protocol-Version"] == "1"
            if self.path.endswith("/GetLicenseActivation"):
                assert body == {}
            elif body.get("scope") == "LICENSE_REPORT_SCOPE_INSTALLATION":
                assert not body.get("namespace")
            else:
                workspace = next(
                    (
                        body[key]
                        for key in ("rootRef", "ownerRef", "scope")
                        if isinstance(body.get(key), dict)
                    ),
                    body,
                )
                assert workspace["namespace"] == "work"
            assert not self.headers.get("Cookie")
            calls.append((self.path, self.headers.get("Authorization"), body))
            status, payload = replies.pop(0)
            self.send_response(status)
            if isinstance(payload, list):
                self.send_header("Content-Type", "application/connect+json")
                self.send_header(
                    "Content-Length",
                    str(sum(len(p) for p in payload if isinstance(p, bytes))),
                )
                self.end_headers()
                for part in payload:
                    if isinstance(part, threading.Event):
                        part.wait(timeout=3)
                        continue
                    try:
                        self.wfile.write(part)
                        self.wfile.flush()
                    except OSError:
                        return  # The test cancelled the client.
                return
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
