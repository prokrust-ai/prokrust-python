"""Build typed requests for the resources created by authoring.py."""

from prokrust import models as m


def resources() -> m.ResourceRequirements:
    return m.ResourceRequirements(
        requests={"cpu": "250m", "memory": "512Mi", "ephemeral-storage": "512Mi"},
        limits={"cpu": "500m", "memory": "2Gi", "ephemeral-storage": "2Gi"},
    )


def training(query: str, preparation: str) -> m.TrainingRunSpec:
    return m.TrainingRunSpec(
        query_ref=m.ResourceRef(name=query),
        graph_snapshot_source=m.TrainingRunGraphSnapshotSource(
            kind=m.TrainingRunGraphSnapshotSourceKind.SNAPSHOT_PREPARATION,
            name=preparation,
        ),
        split=m.TrainingRunSplit(
            type=m.TrainingRunSplitType.HASH_RATIO,
            train=0.7,
            validation=0.15,
            test=0.15,
        ),
        model=m.TrainingRunModel(
            family=m.TrainingRunModelFamily.HETERO_COUNT_TIME_V2,
            hidden_dimension=4,
            layers=1,
            fanout=[2],
            temporal_strategy=m.TrainingRunModelTemporalStrategy.LAST,
            validation_metric=m.TrainingRunModelValidationMetric.MAE,
            dropout=0,
            learning_rate=0.01,
            batch_size=16,
            max_epochs=2,
            early_stopping_patience=0,
        ),
        cpu_workers=1,
        resources=resources(),
        seed="42",
        evaluation_mode=m.TrainingRunEvaluationMode.FULL,
    )


def prediction(run_name: str, preparation: str) -> m.PredictionRunSpec:
    return m.PredictionRunSpec(
        model_source=m.PredictionRunModelSource(
            kind=m.PredictionRunModelSourceKind.TRAINING_RUN,
            name=run_name,
        ),
        graph_snapshot_source=m.PredictionRunGraphSnapshotSource(
            kind=m.PredictionRunGraphSnapshotSourceKind.SNAPSHOT_PREPARATION,
            name=preparation,
        ),
        resources=resources(),
        output=m.PredictionRunOutput(
            format=m.PredictionRunOutputFormat.PARQUET,
            partition_count=1,
        ),
    )
