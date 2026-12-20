"""Request boundaries, validation and typed decoding across both facades."""

import base64
import json

import pytest
from pydantic import ValidationError
from sdk_helpers import CURRENT, SPECS, TARGET, client, example, invoke

from examples.training import prediction, training
from prokrust import ConnectionType, Resource, SourceSelector
from prokrust import models as m


def test_training_example():
    train = training("value-query", "prepare-events")
    predict = prediction("train-values", "prepare-events")
    assert train.model_dump(mode="json", exclude_unset=True) == SPECS["TrainingRunSpec"]
    assert (
        predict.model_dump(mode="json", exclude_unset=True)
        == SPECS["PredictionRunSpec"]
    )
    assert train.model.validation_metric is m.TrainingRunModelValidationMetric.MAE


@pytest.mark.parametrize("name", SPECS)
def test_resource_round_trip(name):
    spec = getattr(m, name).from_resource(Resource(spec=SPECS[name]))
    assert spec.model_dump(mode="json", exclude_unset=True) == SPECS[name]
    with pytest.raises(ValueError):
        type(spec).from_resource(Resource())
    with pytest.raises(ValidationError):
        type(spec).from_resource(Resource(spec=dict(SPECS[name], unexpected="field")))


def test_read_model():
    digest = "sha256:" + "a" * 64
    spec = m.ModelSpec.from_resource(
        Resource(
            spec=dict(
                artifact=dict(
                    digest=digest,
                    sizeBytes=1024,
                    mediaType="application/octet-stream",
                    uri="s3://example/model",
                ),
                formatVersion="v1",
                graphSnapshotDigest=digest,
                queryDigest=digest,
                task="Regression",
                trainingInputDigest=digest,
                trainingResultDigest=digest,
                trainingRunRef=dict(name="train", uid="run"),
            )
        )
    )
    assert spec.task is m.ModelTask.REGRESSION
    assert type(spec.artifact.size_bytes) is int


def test_validation_and_field_presence():
    table = example("Table")
    table.candidate_end_time = None
    data = table.model_dump(mode="json", exclude_unset=True)
    assert data["candidateEndTime"] is None and "ingestion" not in data
    assert data["columns"][0]["feature"] is False
    assert table.columns[0].physical_type is m.TableColumnPhysicalType.UTF8
    with pytest.raises(ValidationError):
        table.columns[0].physical_type = "unknown"
    with pytest.raises(ValidationError):
        m.SyntheticConnectionSpec(seed=True, partitions=1, rows_per_partition=0)
    with pytest.raises(ValidationError):
        m.SyntheticConnectionSpec(seed=1, partitions=0, rows_per_partition=0)
    with pytest.raises(ValidationError):
        m.SyntheticConnectionSpec(
            seed=1, partitions=1, rows_per_partition=0, placement_template_ref=None
        )
    with pytest.raises(ValidationError):
        m.TrainingRunSpec(seed="42")
    with pytest.raises(ValidationError):
        m.RetryResources(requests={"cpu": 1})
    with pytest.raises(ValidationError):
        m.ResourceRequirements(limits={"cpu": "2"})
    with pytest.raises(ValidationError):
        m.TrainingRunSplit(
            type="HashRatio", train=0.1, test=0.1, validation=float("nan")
        )


SECRET = m.SecretRef(name="reader")
EMAIL = "reader@sample-project.iam.gserviceaccount.com"
PRINCIPAL = "arn:aws:iam::123456789012:role/reader"
STORAGE = dict(backend="s3", bucket="example", prefix="", expected_principal=PRINCIPAL)
SYNTHETIC = m.SyntheticConnectionSpec(seed=0, partitions=1, rows_per_partition=0)
PROVIDERS = [
    ("sources", SYNTHETIC, m.SyntheticSelector(dataset="events")),
    (
        "aws.sources",
        m.S3ConnectionSpec(
            bucket="example",
            bucket_owner="123456789012",
            prefix="",
            region="us-east-1",
            expected_principal_arn=PRINCIPAL,
            credentials_secret_ref=SECRET,
        ),
        m.S3Selector(kind="object", path="part.parquet"),
    ),
    (
        "google.sources",
        m.GCSConnectionSpec(
            auth_mode="impersonation",
            bucket="example",
            bucket_project_number="12345",
            prefix="",
            expected_service_account_email=EMAIL,
        ),
        m.GCSSelector(kind="object", path="part.parquet"),
    ),
    (
        "google.sources",
        m.BigQueryConnectionSpec(
            project="sample-project",
            billing_project="sample-project",
            location="us",
            datasets=["events"],
            credentials_secret_ref=SECRET,
            expected_service_account_email=EMAIL,
        ),
        m.BigQuerySelector(kind="table", dataset="events", table="items"),
    ),
    (
        "apache.sources",
        m.IcebergConnectionSpec(
            storage=m.IcebergConnectionStorage(**STORAGE),
            credentials_secret_ref=SECRET,
            metadata_path="table.json",
        ),
        m.IcebergSelector(
            namespace=["db"], table="items", snapshot_id="9007199254740993"
        ),
    ),
    (
        "apache.sources",
        m.PaimonConnectionSpec(
            storage=m.PaimonConnectionStorage(**STORAGE),
            credentials_secret_ref=SECRET,
            warehouse_path="warehouse",
        ),
        m.PaimonSelector(database="db", table="items", tag="v2"),
    ),
]


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_all_provider_requests(server, asynchronous):
    settings, calls, replies = server
    async with client(settings, asynchronous) as c:
        for group, spec, config in PROVIDERS:
            kind = ConnectionType(
                kind=type(spec).__name__.removesuffix("Spec"),
                api_version=group + ".prokrust.ai/v1beta1",
            )
            fields = spec.model_dump(mode="json", exclude_unset=True)
            assert type(spec).from_resource(Resource(spec=fields)) == spec
            raw = config.model_dump(mode="json", exclude_unset=True)
            selector = dict(
                schemaVersion="v1",
                canonicalJson=base64.b64encode(json.dumps(raw).encode()).decode(),
            )
            page = {"entries": [dict(selectable=True, selector=selector)]}
            replies.extend(
                [
                    (200, CURRENT),
                    (
                        200,
                        dict(
                            responseJson=base64.b64encode(
                                json.dumps(page).encode()
                            ).decode()
                        ),
                    ),
                    (200, dict(responseJson=base64.b64encode(b"{}").decode())),
                    (200, CURRENT),
                ]
            )
            connection = await invoke(c.create_source_connection, kind, "item", spec)
            assert json.loads(
                base64.b64decode(calls[-1][2]["specJson"])
            ) == spec.model_dump(mode="json", exclude_unset=True)
            result = await invoke(c.browse_connector_sources, kind, connection)
            selected = result.entries[0].selector
            assert selected == SourceSelector(schema_version="v1", config=config)
            await invoke(c.inspect_connector_source, kind, connection, selected)
            assert (
                json.loads(base64.b64decode(calls[-1][2]["selector"]["configJson"]))
                == raw
            )
            table = example("Table")
            table.source = m.TableSource(
                connection_ref=m.TableSourceConnectionRef(
                    api_version=kind.api_version, kind=kind.kind, name=connection.name
                ),
                selector=selected,
            )
            await invoke(c.create_table, "item", table)
            body = calls[-1][2]["spec"]
            assert body["source"]["selector"] == dict(schemaVersion="v1", config=raw)
            assert (
                m.TableSpec.from_resource(Resource(spec=body)).source.selector.config
                == config
            )
    assert not replies


def test_provider_constraints():
    with pytest.raises(ValidationError):
        m.BigQuerySelector(kind="table", dataset="events")
    with pytest.raises(ValidationError):
        m.IcebergSelector(table="items")
    with pytest.raises(ValidationError):
        m.PaimonSelector(database="db", snapshot_id="123", tag="sample")
    with pytest.raises(ValidationError):
        m.GCSConnectionSpec(
            bucket="example",
            bucket_project_number="123",
            prefix="",
            expected_service_account_email=EMAIL,
        )
    with pytest.raises(ValidationError):
        m.IcebergConnectionSpec(
            storage=m.IcebergConnectionStorage(**STORAGE), credentials_secret_ref=SECRET
        )
    with pytest.raises(ValidationError):
        SourceSelector(
            schema_version="v2", config=m.SyntheticSelector(dataset="events")
        )
    with pytest.raises(ValidationError):
        SourceSelector(schema_version="v1", config={"dataset": "events"})
    with pytest.raises(ValidationError):
        m.TableSource(
            connection_ref=m.TableSourceConnectionRef(
                api_version="aws.sources.prokrust.ai/v1beta1",
                kind="S3Connection",
                name="fixture",
            ),
            selector=SourceSelector(
                schema_version="v1", config=m.GCSSelector(kind="prefix", path="items")
            ),
        )


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_wrong_spec_rejected_before_transport(server, asynchronous):
    settings, calls, _ = server
    async with client(settings, asynchronous) as c:
        kind = ConnectionType(
            kind="SyntheticConnection", api_version="sources.prokrust.ai/v1beta1"
        )
        for wrong in (SPECS["TableSpec"], b"{}", example("Graph")):
            with pytest.raises(TypeError):
                await invoke(c.create_table, "item", wrong)
            with pytest.raises(TypeError):
                await invoke(c.update_table, TARGET, wrong)
        with pytest.raises(TypeError):
            await invoke(c.training.create, "item", example("PredictionRun"))
        with pytest.raises(TypeError):
            await invoke(c.preview_snapshot_preparation, "item", {})
        with pytest.raises(TypeError):
            await invoke(c.create_source_connection, kind, "item", PROVIDERS[1][1])
        with pytest.raises(TypeError):
            await invoke(
                c.inspect_connector_source,
                kind,
                TARGET,
                SourceSelector(schema_version="v1", config=PROVIDERS[1][2]),
            )
        with pytest.raises(TypeError):
            await invoke(
                c.retry_snapshot,
                "TableSnapshot",
                TARGET,
                "intent-1",
                resources={"limits": {"cpu": "1"}},
            )
        kind.api_version = "aws.sources.prokrust.ai/v1beta1"
        with pytest.raises(ValueError):
            await invoke(c.create_source_connection, kind, "item", SYNTHETIC)
        train = example("TrainingRun")
        train.model.validation_interval_steps = 2**53
        with pytest.raises(ValueError, match="unsafe integer"):
            await invoke(c.training.create, "item", train)
        train = example("TrainingRun")
        train.model.fanout.append(2**31)
        with pytest.raises(ValidationError):
            await invoke(c.training.create, "item", train)
    assert calls == []
