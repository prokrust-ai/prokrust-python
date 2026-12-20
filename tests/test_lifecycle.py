import re
from contextlib import asynccontextmanager
from inspect import isawaitable

import pytest

from prokrust import (
    AsyncClient,
    BuildAttemptReference,
    CancellationDisposition,
    Client,
    Code,
    ConnectError,
    ConnectionType,
    Resource,
)

IDENTITY = dict(namespace="work", name="item", uid="u")
VERSION = "001:rv/+=="
CURRENT = dict(IDENTITY, resourceVersion=VERSION)
CHANGED = dict(IDENTITY, resourceVersion="reviewed/rv")
TARGET = Resource(**IDENTITY, resource_version=VERSION)
REF = dict(kind="TrainingRun", name="trial", uid="trial-uid")
ACCEPTED = dict(deletionRequested=True, resource=CHANGED)
CATALOG = "CatalogService/"
TRAINING = "TrainingService/"
PREDICTION = "PredictionService/"


@asynccontextmanager
async def client(settings, asynchronous):
    if asynchronous:
        async with AsyncClient(**settings, ksa_token=lambda: "test") as c:
            yield c
    else:
        with Client(**settings, ksa_token=lambda: "test") as c:
            yield c


async def invoke(method, *args, **kwargs):
    result = method(*args, **kwargs)
    return await result if isawaitable(result) else result


def sent(path, body):
    return ("/prokrust.api.v1alpha1." + path, "Bearer test", body)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_lifecycle_routes(server, asynchronous):
    settings, calls, replies = server
    groups = {
        "Update": {
            CATALOG: "Table Graph PredictionQuery BallistaCluster ProkrustPolicy",
            PREDICTION: "InferenceEndpoint",
        },
        "Cancel": {
            CATALOG: "TableSnapshot GraphSnapshot SnapshotPreparation",
            TRAINING: "TrainingRun TrainingStudy",
            PREDICTION: "PredictionRun",
        },
        "Delete": {
            CATALOG: "Table Graph TableSnapshot GraphSnapshot SnapshotBuild SnapshotPreparation PredictionQuery BallistaCluster ProkrustPolicy ArtifactStore",
            TRAINING: "TrainingRun TrainingStudy Model",
            PREDICTION: "PredictionRun InferenceEndpoint",
        },
    }
    spec = {"preserved": {"nested": ["a", True, None]}}
    async with client(settings, asynchronous) as c:
        expected = []
        for action, services in groups.items():
            for service, kinds in services.items():
                for kind in kinds.split():
                    rpc = action + kind
                    method = getattr(
                        c, re.sub("([A-Z])", r"_\1", rpc).lower().lstrip("_")
                    )
                    values = {"spec": spec} if action == "Update" else {}
                    response = (
                        dict(deletionRequested=True, resource=CURRENT)
                        if action == "Delete"
                        else CHANGED
                    )
                    replies.append((200, response))
                    result = await invoke(method, TARGET, **values)
                    if action == "Delete":
                        assert result.deletion_requested
                    else:
                        assert result.resource_version == "reviewed/rv"
                    expected.append(sent(service + rpc, dict(CURRENT, **values)))
        assert calls == expected

        replies.extend(
            [
                (200, CHANGED),
                (
                    200,
                    dict(
                        resource=CHANGED,
                        disposition="CANCELLATION_DISPOSITION_TOO_LATE",
                    ),
                ),
                (200, dict(deletionRequested=True)),
            ]
        )
        await invoke(c.set_resource_title, "Table", TARGET, "")
        result = await invoke(c.cancel_snapshot_build, TARGET)
        assert (
            result.disposition
            == CancellationDisposition.CANCELLATION_DISPOSITION_TOO_LATE
        )
        kind = ConnectionType(
            api_version="sources.prokrust.ai/v1beta1", kind="SyntheticConnection"
        )
        assert (
            await invoke(c.delete_source_connection, kind, TARGET)
        ).deletion_requested
        assert calls[-3:] == [
            sent(CATALOG + "SetResourceTitle", dict(CURRENT, kind="Table", title="")),
            sent(CATALOG + "CancelSnapshotBuild", CURRENT),
            sent(
                "ProviderCatalogService/DeleteSourceConnection",
                dict(CURRENT, type=dict(kind=kind.kind, apiVersion=kind.api_version)),
            ),
        ]


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_retries(server, asynchronous):
    settings, calls, replies = server
    intent = "retry-123"
    ref = dict(kind="TableSnapshot", name="item", uid="u")
    resources = {"requests": {"cpu": "2"}}
    build = dict(
        CHANGED,
        name="build-1",
        uid="build-uid",
        spec=dict(request=dict(requestId=intent, snapshotRef=ref)),
    )
    replies.extend([(200, build), (200, CHANGED)])
    async with client(settings, asynchronous) as c:
        result = await invoke(
            c.retry_snapshot,
            "TableSnapshot",
            Resource(**IDENTITY),
            intent,
            resources=resources,
            placement_template="standard-cpu",
        )
        assert result.uid == "build-uid"
        attempt = dict(name="build-1", uid="build-uid", ordinal=1)
        await invoke(
            c.retry_snapshot_preparation,
            TARGET,
            command_id=intent,
            sequence=2,
            failed_build_refs=[BuildAttemptReference(**attempt)],
            resource_overrides={"$graph": resources},
        )
        assert calls == [
            sent(
                CATALOG + "RetrySnapshot",
                dict(
                    IDENTITY,
                    kind="TableSnapshot",
                    requestId=intent,
                    resources=resources,
                    placementTemplateRef=dict(name="standard-cpu"),
                ),
            ),
            sent(
                CATALOG + "RetrySnapshotPreparation",
                dict(
                    CURRENT,
                    commandId=intent,
                    sequence="2",
                    failedBuildRefs=[attempt],
                    resourceOverrides={"$graph": resources},
                ),
            ),
        ]
        for request in [
            {},
            dict(requestId="other-id", snapshotRef=ref),
            dict(requestId=intent, snapshotRef=dict(ref, uid="replaced")),
        ]:
            replies.append((200, dict(build, spec=dict(request=request))))
            with pytest.raises(RuntimeError, match="Build"):
                await invoke(c.retry_snapshot, "TableSnapshot", TARGET, intent)


def test_invalid_inputs_do_not_send(server):
    settings, calls, _ = server
    with Client(**settings, ksa_token=lambda: "test") as c:
        for field in [
            dict(uid=""),
            dict(namespace="elsewhere"),
            dict(name=" "),
            dict(resource_version=""),
        ]:
            resource = Resource(
                **dict(dict(IDENTITY, resource_version=VERSION), **field)
            )
            with pytest.raises(ValueError):
                c.delete_table(resource)
            with pytest.raises(ValueError):
                c.cancel_training_run(resource)
        for title in [None, "a\nb", "x" * 121]:
            with pytest.raises(ValueError):
                c.set_resource_title("Table", TARGET, title)
        with pytest.raises(TypeError):
            c.set_resource_title("Table", TARGET)
        with pytest.raises(TypeError):
            c.update_table(TARGET, None)
        with pytest.raises(ValueError):
            c.update_graph(TARGET, {"huge": 2**54})
        with pytest.raises(ValueError):
            c.retry_snapshot("TableSnapshot", TARGET, "BAD-ID")
        ref = BuildAttemptReference(name="build", uid="id", ordinal=1)
        for sequence, refs in [(1, [ref, ref]), (2**53, [ref]), (1, []), (True, [ref])]:
            with pytest.raises(ValueError):
                c.retry_snapshot_preparation(
                    TARGET,
                    command_id="retry-123",
                    sequence=sequence,
                    failed_build_refs=refs,
                )
    assert not calls


def test_conflicts_and_invalid_replies(server):
    settings, calls, replies = server
    replies.extend(
        [
            (409, dict(code="aborted", message="stale")),
            (200, dict(CHANGED, uid="other")),
            (200, dict(resource=CURRENT)),
            (200, ACCEPTED),
            (200, dict(resource=CHANGED)),
        ]
    )
    with Client(**settings, ksa_token=lambda: "test") as c:
        with pytest.raises(ConnectError) as exc:
            c.cancel_training_run(TARGET)
        assert exc.value.code == Code.ABORTED
        assert len(calls) == 1
        with pytest.raises(RuntimeError, match="identity"):
            c.cancel_training_run(TARGET)
        with pytest.raises(RuntimeError, match="acknowledgement"):
            c.delete_table(TARGET)
        with pytest.raises(RuntimeError, match="version"):
            c.delete_table(TARGET)
        with pytest.raises(RuntimeError, match="disposition"):
            c.cancel_snapshot_build(TARGET)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_reviewed_removal(server, asynchronous):
    settings, calls, replies = server
    async with client(settings, asynchronous) as c:
        for study in [True, False]:
            if study:
                kind, field, path = (
                    "TrainingStudy",
                    "studyChildren",
                    TRAINING + "DeleteTrainingStudy",
                )
                children = [REF]
                remove = c.delete_training_study_with_children
            else:
                kind, field, path = (
                    "PredictionQuery",
                    "queryCascade",
                    CATALOG + "DeletePredictionQuery",
                )
                children = [
                    REF,
                    dict(kind="TrainingStudy", name="study", uid="study-uid"),
                ]
                remove = c.delete_prediction_query_cascade
            details = {
                "resource": CHANGED,
                "permissionsKnown": True,
                "allowed": study,
                field: dict(allowed=True, permissionsKnown=True, children=children),
            }
            replies.extend(
                [(200, details), (503, dict(code="unavailable")), (200, ACCEPTED)]
            )
            review = await invoke(c.review_deletion, kind, TARGET)
            intent = "intent-123"
            with pytest.raises(ConnectError) as exc:
                await invoke(remove, review, intent)
            assert exc.value.code == Code.UNAVAILABLE
            with pytest.raises(ValueError, match="original"):
                await invoke(remove, review, "different-id")
            assert (await invoke(remove, review, intent)).deletion_requested
            expected = sent(
                path,
                dict(CHANGED, **{field: dict(requestId=intent, children=children)}),
            )
            assert calls[-3:] == [
                sent(CATALOG + "ReviewDeletion", dict(IDENTITY, kind=kind)),
                expected,
                expected,
            ]
            if study:
                review.details.study_children.children[0].uid = "other"
            else:
                del review.details.query_cascade.children[1]
            with pytest.raises(ValueError, match="unchanged"):
                await invoke(remove, review, intent)


def test_invalid_cascades(server):
    settings, calls, replies = server
    selected = dict(allowed=True, permissionsKnown=True, children=[REF])
    query = dict(resource=CHANGED, permissionsKnown=True, queryCascade=selected)
    study = dict(
        resource=CHANGED, permissionsKnown=True, allowed=True, studyChildren=selected
    )

    def children(n):
        return [dict(REF, name=f"run-{i}", uid=str(i)) for i in range(n)]

    with Client(**settings, ksa_token=lambda: "test") as c:
        for details in [
            dict(query, managed=True),
            dict(query, permissionsKnown=False),
            dict(query, queryCascade=dict(selected, allowed=False)),
            dict(query, queryCascade=dict(selected, permissionsKnown=False)),
            dict(query, queryCascade=dict(selected, blockers=[REF])),
            dict(query, queryCascade=dict(selected, children=[])),
            dict(
                query,
                queryCascade=dict(selected, children=[REF, dict(REF, name="other")]),
            ),
            dict(
                query,
                queryCascade=dict(selected, children=[REF, dict(REF, uid="other")]),
            ),
            dict(query, queryCascade=dict(selected, children=children(513))),
            dict(study, allowed=False),
            dict(
                study, studyChildren=dict(selected, children=[dict(REF, kind="Model")])
            ),
            dict(study, studyChildren=dict(selected, children=children(17))),
        ]:
            replies.append((200, details))
            if "studyChildren" in details:
                review = c.review_deletion("TrainingStudy", TARGET)
                remove = c.delete_training_study_with_children
            else:
                review = c.review_deletion("PredictionQuery", TARGET)
                remove = c.delete_prediction_query_cascade
            with pytest.raises(ValueError):
                remove(review, "intent-123")
        replies.append((200, study))
        review = c.review_deletion("TrainingStudy", TARGET)
        with pytest.raises(ValueError):
            c.delete_prediction_query_cascade(review, "intent-123")
        with Client(**settings, ksa_token=lambda: "test") as other:
            with pytest.raises(ValueError):
                other.delete_training_study_with_children(review, "intent-123")
        assert all(path.endswith("/ReviewDeletion") for path, _, _ in calls)
