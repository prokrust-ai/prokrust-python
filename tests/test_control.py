import pytest
from sdk_helpers import (
    CATALOG,
    CURRENT,
    IDENTITY,
    SPECS,
    TARGET,
    TRAINING,
    client,
    example,
    invoke,
    sent,
)

from prokrust import (
    ActivityReference,
    Client,
    Code,
    ConnectError,
    LicenseScope,
    PublishedFile,
    Resource,
)
from prokrust.api.v1alpha1.service_pb2 import ArtifactFile


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_control_resource_routes(server, asynchronous):
    settings, calls, replies = server
    async with client(settings, asynchronous) as c:
        for rpc, method in {
            "CatalogService/CreateArtifactStore": c.create_artifact_store,
            "CatalogService/CreateBallistaCluster": c.create_ballista_cluster,
            "CatalogService/CreateProkrustPolicy": c.create_prokrust_policy,
            "CatalogService/CreateTableSnapshot": c.create_table_snapshot,
            "CatalogService/CreateGraphSnapshot": c.create_graph_snapshot,
            "CatalogService/CreateSnapshotBuild": c.create_snapshot_build,
            "TrainingService/CreateTrainingStudy": c.create_training_study,
            "PredictionService/CreateInferenceEndpoint": c.create_inference_endpoint,
            "CatalogService/GetArtifactStore": c.get_artifact_store,
            "CatalogService/GetBallistaCluster": c.get_ballista_cluster,
            "CatalogService/GetProkrustPolicy": c.get_prokrust_policy,
            "CatalogService/GetTableSnapshot": c.get_table_snapshot,
            "CatalogService/GetGraphSnapshot": c.get_graph_snapshot,
            "CatalogService/GetSnapshotBuild": c.get_snapshot_build,
            "TrainingService/GetTrainingStudy": c.get_training_study,
            "PredictionService/GetInferenceEndpoint": c.get_inference_endpoint,
            "TrainingService/GetModel": c.get_model,
            "CatalogService/ListTableSnapshots": c.list_table_snapshots,
            "CatalogService/ListGraphSnapshots": c.list_graph_snapshots,
            "CatalogService/ListSnapshotBuilds": c.list_snapshot_builds,
            "TrainingService/ListTrainingStudies": c.list_training_studies,
            "PredictionService/ListInferenceEndpoints": c.list_inference_endpoints,
            "CatalogService/ListGraphs": c.list_graphs,
            "CatalogService/ListPredictionQueries": c.list_prediction_queries,
            "CatalogService/ListSnapshotPreparations": c.list_snapshot_preparations,
            "TrainingService/ListModels": c.list_models,
        }.items():
            verb = rpc.split("/")[1]
            if verb.startswith("List"):
                replies.append((200, dict(resources=[CURRENT], nextPageToken="later")))
                page = await invoke(method, page_size=2, page_token="opaque+")
                assert (
                    page.next_page_token == "later"
                    and page.resources[0].uid == TARGET.uid
                )
                expected = dict(namespace="work", pageSize=2, pageToken="opaque+")
            else:
                fixed = verb.endswith(
                    ("ArtifactStore", "ProkrustPolicy", "BallistaCluster")
                )
                name = "default" if fixed else "item"
                replies.append((200, dict(CURRENT, name=name)))
                kind = verb.removeprefix("Create")
                values = {"spec": example(kind)} if verb.startswith("Create") else {}
                args = () if fixed else (name,)
                result = await invoke(method, *args, **values)
                assert result.name == name and result.uid == "u"
                expected = dict(namespace="work", name=name)
                if values:
                    expected["spec"] = SPECS[kind + "Spec"]
            assert calls[-1] == sent(rpc, expected)
        assert len(calls) == 26


def test_pages_and_write_failure(server):
    settings, calls, replies = server
    replies.extend(
        [
            (200, dict(nextPageToken="old")),
            (200, dict(resources=[dict(CURRENT, namespace="other")])),
            (503, dict(code="unavailable", message="lost response")),
        ]
    )
    with Client(**settings, ksa_token=lambda: "test") as c:
        with pytest.raises(RuntimeError, match="Repeated"):
            c.list_graphs(page_token="old")
        with pytest.raises(RuntimeError, match="identity"):
            c.list_models()
        with pytest.raises(ValueError):
            c.list_inference_endpoints(page_size=501)
        with pytest.raises(ConnectError) as exc:
            c.create_table_snapshot("item", example("TableSnapshot"))
        assert exc.value.code == Code.UNAVAILABLE
    assert len(calls) == 3


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_snapshot_reads(server, asynchronous):
    settings, calls, replies = server
    digest = "sha256:" + "a" * 64
    file = dict(index=1, filename="part", digest="sha256:" + "b" * 64)
    entry = PublishedFile(digest, ArtifactFile(**file))
    profile = dict(
        snapshotRef=dict(IDENTITY, kind="TableSnapshot"),
        scope="FullSnapshot",
        manifestDigest=digest,
        rowCount="0",
    )
    replies.extend(
        [
            (200, dict(totalCount=5)),
            (200, dict(totalCount=2, resources=[CURRENT])),
            (200, profile),
            (
                200,
                dict(
                    reportDigest=file["digest"],
                    reportJson="{}",
                    truncated=True,
                    totalReports=1,
                ),
            ),
            (
                200,
                dict(
                    manifestDigest=digest,
                    file=file,
                    rows=[{}],
                    nextRowOffset="3",
                    hasMore=True,
                ),
            ),
            (200, dict(manifestDigest=digest, file=dict(file, filename="other"))),
            (200, dict(profile, snapshotRef=IDENTITY)),
        ]
    )
    async with client(settings, asynchronous) as c:
        counts = await invoke(
            c.list_snapshot_history, "TableSnapshot", parent_name="sales"
        )
        assert counts.total_count == 5
        page = await invoke(
            c.list_snapshot_history,
            "GraphSnapshot",
            orphaned_only=True,
            page_size=1,
            page_token="abc",
        )
        assert page.resources[0].uid == "u"
        with pytest.raises(ValueError):
            await invoke(
                c.list_snapshot_history,
                "GraphSnapshot",
                orphaned_only=True,
                parent_name="sales",
            )
        stats = await invoke(c.get_table_snapshot_profile, TARGET)
        assert stats.HasField("row_count") and not stats.HasField("null_count")
        report = await invoke(c.get_table_snapshot_conversion_report, TARGET, "")
        assert report.truncated
        preview = await invoke(
            c.preview_table_snapshot,
            TARGET,
            entry,
            row_offset=2,
            row_limit=1,
            max_bytes=4096,
        )
        assert preview.next_row_offset == 3
        assert calls == [
            sent(
                CATALOG + "ListSnapshotHistory",
                dict(
                    namespace="work", snapshotKind="TableSnapshot", parentName="sales"
                ),
            ),
            sent(
                CATALOG + "ListSnapshotHistory",
                dict(
                    namespace="work",
                    snapshotKind="GraphSnapshot",
                    orphanedOnly=True,
                    pageSize=1,
                    pageToken="abc",
                ),
            ),
            sent(CATALOG + "GetTableSnapshotProfile", IDENTITY),
            sent(CATALOG + "GetTableSnapshotConversionReport", IDENTITY),
            sent(
                CATALOG + "PreviewTableSnapshot",
                dict(
                    IDENTITY,
                    manifestDigest=digest,
                    fileIndex=1,
                    rowOffset="2",
                    rowLimit=1,
                    maxBytes=4096,
                ),
            ),
        ]
        with pytest.raises(RuntimeError, match="identity"):
            await invoke(c.preview_table_snapshot, TARGET, entry)
        with pytest.raises(RuntimeError, match="identity"):
            await invoke(c.get_table_snapshot_profile, TARGET)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_activity(server, asynchronous):
    settings, calls, replies = server
    root = dict(IDENTITY, kind="TrainingRun")
    workflow = dict(namespace="work", name="flow", uid="wf-id", kind="Workflow")
    replies.extend(
        [
            (
                200,
                dict(
                    roots=[dict(resourceRef=root), dict(unavailableReason="Forbidden")],
                    revision="rev",
                ),
            ),
            (
                200,
                dict(
                    nodes=[dict(id="planned"), dict(resourceRef=root)], incomplete=True
                ),
            ),
            (200, dict(workflowRef=workflow, nextPageToken="more")),
            (200, dict(unavailableReason="Forbidden")),
            (200, dict(workflowRef=dict(workflow, uid="other"))),
        ]
    )
    async with client(settings, asynchronous) as c:
        page = await invoke(
            c.list_activities, kinds=["TrainingRun"], states=["Running"]
        )
        assert page.roots[1].unavailable_reason == "Forbidden"
        ref = page.roots[0].resource_ref
        assert ref == ActivityReference(**root)
        graph = await invoke(c.get_activity, ref, page_size=2)
        assert graph.incomplete
        result = await invoke(c.get_activity_execution, ref)
        options = dict(workflow=result.workflow_ref, page_token=result.next_page_token)
        unavailable = await invoke(c.get_activity_execution, ref, **options)
        assert unavailable.unavailable_reason == "Forbidden"
        assert calls == [
            sent(
                CATALOG + "ListActivities",
                dict(namespace="work", kinds=["TrainingRun"], states=["Running"]),
            ),
            sent(CATALOG + "GetActivity", dict(rootRef=root, pageSize=2)),
            sent(CATALOG + "GetActivityExecution", dict(ownerRef=root)),
            sent(
                CATALOG + "GetActivityExecution",
                dict(ownerRef=root, workflowRef=workflow, pageToken="more"),
            ),
        ]
        with pytest.raises(RuntimeError, match="workflow"):
            await invoke(c.get_activity_execution, ref, **options)
        ref.namespace = "other"
        with pytest.raises(ValueError):
            await invoke(c.get_activity, ref)


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_license_scope(server, asynchronous):
    settings, calls, replies = server
    workspace = dict(scope="LICENSE_REPORT_SCOPE_NAMESPACE", namespace="work")
    installation = dict(scope="LICENSE_REPORT_SCOPE_INSTALLATION")
    status = dict(workspace, snapshotId="frame")
    replies.extend(
        [
            (200, dict(status=status)),
            (200, dict(status, workloads=[dict(IDENTITY, kind="TrainingRun")])),
            (200, dict(status, snapshotId="changed")),
            (200, dict(status=dict(installation, snapshotId="all"))),
            (200, dict(uid="activation", resourceVersion="rv", ready=True)),
            (200, dict(status=status)),
        ]
    )
    ns = LicenseScope.NAMESPACE
    global_scope = LicenseScope.INSTALLATION
    async with client(settings, asynchronous) as c:
        report = await invoke(c.get_license_status, ns)
        args = dict(
            expected_snapshot_id=report.snapshot_id, page_size=2, page_token="next"
        )
        page = await invoke(c.list_license_workloads, ns, **args)
        assert page.workloads[0].namespace == "work"
        with pytest.raises(RuntimeError, match="snapshot"):
            await invoke(c.list_license_workloads, ns, **args)
        assert (await invoke(c.get_license_status, global_scope)).snapshot_id == "all"
        with pytest.raises(ValueError):
            await invoke(c.get_license_activation, ns)
        with pytest.raises(ValueError):
            await invoke(c.get_license_status, None)
        assert (await invoke(c.get_license_activation, global_scope)).ready
        with pytest.raises(RuntimeError, match="scope"):
            await invoke(c.get_license_status, global_scope)
        service = "LicensingService/"
        listing = sent(
            service + "ListLicenseWorkloads",
            dict(workspace, expectedSnapshotId="frame", pageSize=2, pageToken="next"),
        )
        assert calls == [
            sent(service + "GetLicenseStatus", workspace),
            listing,
            listing,
            sent(service + "GetLicenseStatus", installation),
            sent(service + "GetLicenseActivation", {}),
            sent(service + "GetLicenseStatus", installation),
        ]


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_diagnostics(server, asynchronous):
    settings, calls, replies = server
    scope = dict(IDENTITY, resourceKind="Model", attemptUid="att")
    result = dict(resourceUid="u", attemptUid="att")
    model = Resource(**IDENTITY, spec=dict(trainingRunRef=dict(uid="producer")))
    replies.extend(
        [
            (200, dict(trainingRunUid="producer", reportJson="{}")),
            (200, dict(trainingRunUid="other", reportJson="{}")),
            (
                200,
                dict(
                    result,
                    trainingRunUid="producer",
                    notModified=True,
                    stateToken="token",
                ),
            ),
            (200, dict(result, resync=True)),
            (200, dict(result, cursor="same")),
            (200, dict(result, jsonl="{}\n", revision="9007199254740993")),
            (200, dict(result, hasMore=True, cursor="next")),
            (200, dict(result, attemptUid="other")),
        ]
    )
    async with client(settings, asynchronous) as c:
        assert (await invoke(c.get_model_report, model)).training_run_uid == "producer"
        with pytest.raises(RuntimeError, match="provenance"):
            await invoke(c.get_model_report, model)
        summary = await invoke(
            c.get_training_diagnostics_summary,
            "Model",
            model,
            attempt_uid="att",
            if_revision=0,
            if_state_token="token",
        )
        assert summary.not_modified
        metrics = await invoke(
            c.get_training_metric_series,
            "Model",
            model,
            attempt_uid="att",
            metric_keys=["loss"],
            axis="step",
            from_value=0,
            to_value=5,
            max_points=4,
            cursor="opaque+",
        )
        assert metrics.resync
        events = await invoke(
            c.get_training_diagnostic_events,
            "Model",
            model,
            attempt_uid="att",
            limit=1,
            cursor="same",
        )
        assert events.cursor == "same"
        export = await invoke(
            c.export_training_diagnostics,
            "Model",
            model,
            attempt_uid="att",
            cursor="next",
        )
        assert export.revision == 9007199254740993 and export.jsonl == "{}\n"
        assert calls == [
            sent(TRAINING + "GetModelReport", IDENTITY),
            sent(TRAINING + "GetModelReport", IDENTITY),
            sent(
                TRAINING + "GetTrainingDiagnosticsSummary",
                dict(scope=scope, ifRevision="0", ifStateToken="token"),
            ),
            sent(
                TRAINING + "GetTrainingMetricSeries",
                {
                    "scope": scope,
                    "axis": "step",
                    "metricKeys": ["loss"],
                    "from": "0",
                    "to": "5",
                    "maxPoints": 4,
                    "cursor": "opaque+",
                },
            ),
            sent(
                TRAINING + "GetTrainingDiagnosticEvents",
                dict(scope=scope, limit=1, cursor="same"),
            ),
            sent(
                TRAINING + "ExportTrainingDiagnostics", dict(scope=scope, cursor="next")
            ),
        ]
        with pytest.raises(RuntimeError, match="advance"):
            await invoke(
                c.export_training_diagnostics,
                "Model",
                model,
                attempt_uid="att",
                cursor="next",
            )
        with pytest.raises(RuntimeError, match="identity"):
            await invoke(
                c.get_training_diagnostic_events,
                "Model",
                model,
                attempt_uid="att",
                limit=1,
                cursor="same",
            )
        with pytest.raises(ValueError):
            await invoke(
                c.get_training_metric_series,
                "Model",
                model,
                attempt_uid="att",
                metric_keys=["loss"],
                axis="step",
                max_points=3,
            )
        with pytest.raises(ValueError):
            await invoke(c.export_training_diagnostics, "Model", model, attempt_uid="")
