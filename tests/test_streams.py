import asyncio
import base64
import hashlib
import json
import struct
import threading
from contextlib import closing

import pytest

from prokrust import (
    AsyncClient,
    Client,
    Code,
    ConnectError,
    PublishedFile,
    Resource,
    WatchEventType,
)
from prokrust.api.v1alpha1.service_pb2 import ArtifactFile

IDENTITY = dict(namespace="work", name="job", uid="original")
JOB = Resource(**IDENTITY)
TARGET = {"podName": "pod-a", "container": "work"}
LINE = dict(TARGET, line="hello")
WATCHES = [
    "training_run",
    "prediction_run",
    "training_study",
    "inference_endpoint",
    "table_snapshot",
    "snapshot_build",
    "graph_snapshot",
]
LOGS = [
    kind for kind in WATCHES if kind not in ("training_study", "inference_endpoint")
]


def frame(payload, flag=0):
    data = json.dumps(payload).encode()
    return struct.pack(">BI", flag, len(data)) + data


def event(kind="SNAPSHOT", **changes):
    return frame(
        dict(type="WATCH_EVENT_TYPE_" + kind, resource=dict(IDENTITY, **changes))
    )


END = frame({}, 2)
ERROR = frame({"error": {"code": "unavailable", "message": "late failure"}}, 2)


def test_watches_and_log_targets(server):
    settings, calls, replies = server
    with Client(**settings, ksa_token=lambda: f"test-{len(calls)}") as c:
        for kind in WATCHES:
            operation = "".join(w.title() for w in kind.split("_"))
            replies.append((200, [event(), event("MODIFIED"), event("DELETED"), END]))
            events = getattr(c, "watch_" + kind)(JOB)
            assert len(replies) == 1
            assert [e.type for e in events] == [1, 2, 3]
            assert calls[-1][0].endswith("/Watch" + operation)
            assert calls[-1][2] == IDENTITY
        for kind in LOGS:
            operation = "".join(w.title() for w in kind.split("_"))
            replies.extend([(200, {"targets": [TARGET]}), (200, [frame(LINE), END])])
            (target,) = getattr(c, "list_" + kind + "_log_targets")(JOB)
            assert calls[-1][0].endswith("/List" + operation + "LogTargets")
            lines = getattr(c, "stream_" + kind + "_logs")(
                JOB, target, tail_lines=10, follow=True
            )
            assert [item.line for item in lines] == ["hello"]
            assert calls[-1][0].endswith("/Stream" + operation + "Logs")
            assert calls[-1][2] == dict(IDENTITY, **TARGET, tailLines="10", follow=True)
    assert len(calls) == 17
    assert all(header == f"Bearer test-{i}" for i, (_, header, _) in enumerate(calls))


def test_no_replay_or_cross_target_reads(server):
    settings, calls, replies = server
    replies.extend(
        [
            (200, {"targets": [TARGET]}),
            (200, [frame(LINE), ERROR]),
            (200, [frame(dict(LINE, container="other")), END]),
            (200, [event(), event("MODIFIED", uid="other"), END]),
            (200, [event("MODIFIED"), END]),
            (200, [END]),
            (200, [event(), event("DELETED"), event("MODIFIED"), END]),
            (200, [event()]),
            (
                200,
                [
                    event(),
                    frame(
                        {
                            "error": {
                                "code": "unauthenticated",
                                "message": "expired projected-token",
                            }
                        },
                        2,
                    ),
                ],
            ),
        ]
    )
    with Client(**settings, ksa_token=lambda: "projected-token") as c:
        (target,) = c.list_training_run_log_targets(JOB)
        with pytest.raises(ValueError):
            c.watch_training_run(Resource(**dict(IDENTITY, namespace="other")))
        with pytest.raises(ValueError):
            c.stream_prediction_run_logs(JOB, target)
        with pytest.raises(ValueError):
            c.stream_training_run_logs(Resource(**dict(IDENTITY, uid="other")), target)
        with pytest.raises(ValueError):
            c.stream_training_run_logs(JOB, target, tail_lines=10001)
        lines = c.stream_training_run_logs(JOB, target)
        assert next(lines).line == "hello"
        with pytest.raises(ConnectError) as err:
            next(lines)
        assert err.value.code == Code.UNAVAILABLE
        with pytest.raises(RuntimeError, match="target"):
            list(c.stream_training_run_logs(JOB, target))
        for _ in range(4):
            with pytest.raises(RuntimeError):
                list(c.watch_training_run(JOB))
        with pytest.raises(ConnectError):
            list(c.watch_training_run(JOB))
        with pytest.raises(ConnectError) as err:
            list(c.watch_training_run(JOB))
        assert err.value.code == Code.UNAUTHENTICATED and "projected-token" not in str(
            err.value
        )
    assert len(calls) == 9 and not replies


async def test_on_demand_and_cancellation(server):
    settings, calls, replies = server
    gate = threading.Event()
    replies.extend(
        [
            (200, [event(), gate, END]),
            (200, {"targets": [TARGET]}),
            (200, [frame(LINE), ERROR]),
        ]
    )
    async with AsyncClient(**settings, ksa_token=lambda: "test") as c:
        stream = c.watch_training_run(JOB)
        assert not calls
        try:
            first = await asyncio.wait_for(anext(stream), 2)
            assert first.type == WatchEventType.WATCH_EVENT_TYPE_SNAPSHOT
            pending = asyncio.create_task(anext(stream))
            await asyncio.sleep(0.05)
            pending.cancel()
            with pytest.raises(asyncio.CancelledError):
                await pending
        finally:
            gate.set()
            await stream.aclose()
        (target,) = await c.list_table_snapshot_log_targets(JOB)
        logs = c.stream_table_snapshot_logs(JOB, target)
        assert (await anext(logs)).line == "hello"
        with pytest.raises(ConnectError) as err:
            await anext(logs)
        assert err.value.code == Code.UNAVAILABLE


def test_close_and_deadline(server):
    settings, calls, replies = server
    gate = threading.Event()
    replies.extend([(200, [event(), gate, END]), (200, [gate, END])])
    try:
        with Client(**settings, ksa_token=lambda: "test") as c:
            with closing(c.watch_training_run(JOB)) as stream:
                assert next(stream).resource.uid == JOB.uid
            with pytest.raises(ConnectError) as err:
                list(c.watch_training_run(JOB, timeout=0.2))
            assert err.value.code == Code.DEADLINE_EXCEEDED
    finally:
        gate.set()


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


MANIFEST = digest(b"manifest")
FILE = dict(index=0, sizeBytes="3", digest=digest(b"abc"))
ENTRY = PublishedFile(MANIFEST, ArtifactFile(size_bytes=3, digest=FILE["digest"]))


def chunk(data, offset=0, file=FILE, manifest=MANIFEST):
    return frame(
        dict(
            manifestDigest=manifest,
            file=file,
            offset=str(offset),
            data=base64.b64encode(data).decode(),
        )
    )


def test_verified_downloads(server):
    settings, calls, replies = server
    replies.extend(
        [
            (
                200,
                {
                    "manifestDigest": MANIFEST,
                    "files": [FILE],
                    "hasMore": True,
                    "nextOffset": 1,
                },
            ),
            (200, {"manifestDigest": MANIFEST}),
            (200, [chunk(b"a"), chunk(b"bc", 1), END]),
            (
                200,
                [
                    chunk(b"", file=dict(index=0, sizeBytes="0", digest=digest(b""))),
                    END,
                ],
            ),
        ]
    )
    with Client(**settings, ksa_token=lambda: "test") as c:
        (entry,) = c.list_table_snapshot_files(JOB, page_size=1)
        assert calls[1][2]["offset"] == 1
        assert c.download_table_snapshot_file(JOB, entry) == b"abc"
        assert calls[2][2] == dict(IDENTITY, manifestDigest=MANIFEST)
        empty = PublishedFile(MANIFEST, ArtifactFile(digest=digest(b"")))
        assert c.download_prediction_run_file(JOB, empty) == b""


async def test_async_download(server):
    settings, calls, replies = server
    replies.extend(
        [
            (200, {"manifestDigest": MANIFEST, "files": [FILE]}),
            (200, [chunk(b"abc"), END]),
            (200, [chunk(b"abc"), ERROR]),
        ]
    )
    async with AsyncClient(**settings, ksa_token=lambda: "test") as c:
        (entry,) = [entry async for entry in c.list_table_snapshot_files(JOB)]
        assert await c.download_prediction_run_file(JOB, entry) == b"abc"
        assert calls[-1][0].endswith("/DownloadPredictionRunFile")
        with pytest.raises(ConnectError) as err:
            await c.download_table_snapshot_file(JOB, entry)
        assert err.value.code == Code.UNAVAILABLE


def test_download_rejects_bad_or_incomplete_data(server):
    settings, calls, replies = server
    cases = [
        [END],
        [chunk(b"a"), END],
        [chunk(b"abc")],
        [chunk(b"abc"), ERROR],
        [chunk(b"abc"), chunk(b"", 3), END],
        [chunk(b"abc", offset=1), END],
        [chunk(b"abc", file=None), END],
        [chunk(b"abc", manifest=digest(b"other")), END],
        [chunk(b"abc", file=dict(FILE, index=1)), END],
        [chunk(b"abc", file=dict(FILE, filename="other")), END],
        [chunk(b"abc", file=dict(FILE, mediaType="other")), END],
        [chunk(b"abc", file=dict(FILE, sizeBytes="4")), END],
        [chunk(b"abc", file=dict(FILE, digest=digest(b"xyz"))), END],
        [chunk(b"xyz"), END],
        [chunk(b"abcd"), END],
        [chunk(b""), END],
    ]
    replies.extend((200, case) for case in cases)
    with Client(**settings, ksa_token=lambda: "test") as c:
        for _ in cases:
            with pytest.raises((RuntimeError, ConnectError)):
                c.download_table_snapshot_file(JOB, ENTRY)
        with pytest.raises(ValueError):
            c.download_prediction_run_file(
                JOB,
                PublishedFile(
                    MANIFEST,
                    ArtifactFile(
                        size_bytes=16 * 1024 * 1024 + 1, digest=FILE["digest"]
                    ),
                ),
            )
        extra = b"x" * 65537
        replies.append(
            (
                200,
                [
                    chunk(
                        extra,
                        file=dict(
                            index=0, sizeBytes=str(len(extra)), digest=digest(extra)
                        ),
                    ),
                    END,
                ],
            )
        )
        with pytest.raises(RuntimeError, match="chunk"):
            c.download_prediction_run_file(
                JOB,
                PublishedFile(
                    MANIFEST, ArtifactFile(size_bytes=len(extra), digest=digest(extra))
                ),
            )
    assert not replies and len(calls) == len(cases) + 1


async def test_watch_by_name_pins_snapshot_uid(server):
    settings, calls, replies = server
    replies.extend(
        [
            (200, [event(), event("MODIFIED"), END]),
            (200, [event(), event("MODIFIED", uid="other"), END]),
            (200, [event(uid=" "), END]),
            (200, [event(uid="other"), END]),
        ]
    )
    async with AsyncClient(**settings, ksa_token=lambda: "token") as c:
        events = [e async for e in c.watch_table_snapshot("job")]
        assert [e.resource.uid for e in events] == ["original", "original"]
        assert calls[0][2] == dict(namespace="work", name="job")
        for name in ["job", "job", JOB]:
            with pytest.raises(RuntimeError, match="identity"):
                [e async for e in c.watch_table_snapshot(name)]
        with pytest.raises(ValueError):
            c.watch_graph_snapshot(" ")
    assert len(calls) == 4
