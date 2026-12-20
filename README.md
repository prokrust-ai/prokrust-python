# Prokrust for Python

Read a workspace, submit training runs and preview batch predictions from Python 3.11 or newer. No protobuf compiler or Kubernetes client is required at runtime.

## Install

In a virtual environment, install the stable release from [PyPI](https://pypi.org/project/prokrust/) and check the installed version.

```sh
python -m pip install "prokrust==0.4.0"
python -m pip show prokrust
```

Version 0.4.0 adds typed connections and selectors for GitHub, Azure Data Lake Storage Gen2, Databricks, PostgreSQL, Amazon Redshift and Snowflake. Both clients have required typed specs since 0.3.0. Run examples from the [v0.4.0 source tree](https://github.com/prokrust-ai/prokrust-python/tree/v0.4.0) with the virtual environment active. For the older dictionary and byte inputs, see the [v0.2.0 guide](https://github.com/prokrust-ai/prokrust-python/tree/v0.2.0).

## Read tables

Set `PROKRUST_URL` to the installation HTTPS origin, `PROKRUST_NAMESPACE` to the workspace name and `PROKRUST_TOKEN_FILE` to the path of a projected Kubernetes ServiceAccount (KSA) token. The token must be valid for the installation's Kubernetes API and the account needs permission to read tables.

```python
import os
from prokrust import Client

settings = {
    "origin": os.environ["PROKRUST_URL"],
    "namespace": os.environ["PROKRUST_NAMESPACE"],
    "ksa_token_file": os.environ["PROKRUST_TOKEN_FILE"],
}

with Client(**settings) as client:
    for table in client.tables.list(page_size=25):
        print(table.name, table.uid)
```

The SDK reloads the token on every call, including pagination and polling. You may instead pass a synchronous `ksa_token` callback returning just the token. Keep credentials out of notebooks and logs. Both clients use Connect JSON over HTTPS, disable redirects and have no browser or SSO flow. Supply `ca_cert` as PEM bytes to trust a private CA.

## Build and read typed specs

`Client` and `AsyncClient` take the same [Pydantic models](src/prokrust/models.py) for creates, full updates, previews and retry resources. Pass the concrete spec for the method. Raw specs, connector bytes and the wrong model type fail before submission. For example, with an existing `event-graph` and a fresh query name, create and read a query in one call.

```python
from prokrust import models as m

spec = m.PredictionQuerySpec(
    graph_ref=m.ResourceRef(name="event-graph"),
    pql="PREDICT events.reading FOR EACH events.event_id",
)
with Client(**settings) as client:
    created = client.create_prediction_query("reading-query", spec)
    query = m.PredictionQuerySpec.from_resource(created)
    print(query.graph_ref.name)
```

Use snake_case keywords. The SDK maps them to the wire field names and preserves explicit false, zero, empty containers and permitted nulls. Leave an optional field out to let the server default it. Constructor checks include required fields, unknown keys, enum values, scalar types, ranges, patterns, list and map lengths, and provider-specific choices. The API applies Kubernetes CEL rules, workspace policy and resource checks. Struct integers must be safe for exact transmission through a double.

Responses remain protobuf resources. Use the matching `Spec.from_resource(resource)` to validate and decode a complete spec, including `m.ModelSpec` for read-only models. Decoding rejects missing required fields and unknown fields. Inspect the original resource if it uses a different schema.

## Choose a connector

Use `client.list_connector_providers()` to check which providers your installation supports. Both the API version and kind must match the registered connection. Both clients accept these models from `prokrust.models`.

| Provider | Connection spec | Selector configuration |
| --- | --- | --- |
| GitHub 1.1.1 | `GitHubConnectionSpec` | `GitHubSelector` |
| Azure Data Lake Storage Gen2 1.0.0 | `AdlsConnectionSpec` | `AdlsSelector` |
| Databricks SQL 1.0.0 | `DatabricksConnectionSpec` | `DatabricksSelector` |
| PostgreSQL 1.0.0 | `PostgresConnectionSpec` | `PostgresSelector` |
| Amazon Redshift 1.0.0 | `RedshiftConnectionSpec` | `RedshiftSelector` |
| Snowflake 1.0.0 | `SnowflakeConnectionSpec` | `SnowflakeSelector` |
| Amazon S3 | `S3ConnectionSpec` | `S3Selector` |
| Google Cloud Storage | `GCSConnectionSpec` | `GCSSelector` |
| BigQuery | `BigQueryConnectionSpec` | `BigQuerySelector` |
| Apache Iceberg | `IcebergConnectionSpec` | `IcebergSelector` |
| Apache Paimon | `PaimonConnectionSpec` | `PaimonSelector` |
| Synthetic | `SyntheticConnectionSpec` | `SyntheticSelector` |

For Databricks, PostgreSQL, Redshift and Snowflake, use `schema_` in Python. It maps to `schema` on the wire. For example, `m.PostgresSelector(kind=m.PostgresSelectorKind.TABLE, schema_="retail", table="invoices")` selects one table. To browse a schema, choose `SCHEMA` and omit `table`.

## Connect a public GitHub file

Use the settings above and a workspace with the [GitHub provider](https://github.com/prokrust-ai/connector-github/tree/v1.1.1) installed. This example creates a connection with one file from the [UCI Retail manifest](https://github.com/prokrust-ai/datasets/blob/e78434217f72860a6c3c2ba698de0693d5b42c9a/uci-retail/v1/manifest.json). Run once with an unused name. It leaves the connection in your workspace.

```python
from prokrust import Client, ConnectionType, models as m

kind = ConnectionType(api_version="sources.prokrust.ai/v1beta1", kind="GitHubConnection")
customers = m.GitHubConnectionFile(
    path="uci-retail/v1/customers.parquet",
    sha256="67b73d2605c5737b04d4c9a78683004bfecd404265f89ac00ad5f82392a45201",
    bytes=68691,
)
spec = m.GitHubConnectionSpec(
    repository="prokrust-ai/datasets",
    commit="e78434217f72860a6c3c2ba698de0693d5b42c9a",
    files=[customers],
)
selector = m.SourceSelector(
    schema_version="v1", config=m.GitHubSelector(path=customers.path)
)
with Client(**settings) as client:
    connection = client.create_source_connection(kind, "retail-customers", spec)
    print(connection.name, connection.uid)
```

Keep repository credentials in a workspace Secret. For a private repository, pass `credentials_secret_ref=m.SecretRef(name="github-reader")`. A custom `host` also requires a Secret. The public example uses the default host `github.com`.

Use `get_source_connection` or iterate `list_source_connections` to read existing connections. Once the runtime is ready, pass the current connection and its selector to `client.inspect_connector_source(kind, connection, selector)`. Use the same selector in `m.TableSource`. The probe and inspection calls return connector ProtoJSON bytes. Browsing returns typed selectors, opaque `next_page_token` bytes and the complete `response_json`.

## Prepare inputs from scratch

The [Synthetic example](examples/authoring.py) creates a connection, tables, graph, prediction query and snapshot preparation. Use a disposable workspace with Synthetic enabled, artifact access and a ServiceAccount allowed to create and read these resources. Configure the three environment variables above. The example uses compute and storage and leaves all resources in place. Start with unused names.

```sh
python examples/authoring.py
```

The example discovers the connection type and default selector, creates `fixture` and waits for `RuntimeReady`, `ArtifactAccessReady` and `AcceptingNewScans`. It probes the connection, browses and inspects the Events source, then creates `events`, `reference`, `event-graph` and `predict-reading`. It previews and creates the `event-data` snapshot preparation. Preview is advisory and has no UID. Each wait checks the created UID and current generation. The example stops polling after 30 minutes. On interruption inspect existing resources by name and UID before attempting another create.

## Train and preview

Use the prediction query and successful snapshot preparation from the Synthetic example. The [typed training and prediction builders](examples/training.py) set the model, split, resources and output format. Choose unused names for both runs. Submitting these jobs consumes workspace resources.

```python
from examples.training import prediction, training

with Client(**settings) as client:
    spec = training("predict-reading", "event-data")
    run = client.training.create("event-model", spec)
    ready = client.training.wait(run, timeout=1800)
    report = client.training.report(ready)
    print(report.evaluation_mode, report.report_digest)

    output = prediction(ready.name, "event-data")
    scores = client.predictions.create("event-scores", output)
    finished = client.predictions.wait(scores)
    entry = next(client.predictions.files(finished))
    preview = client.predictions.preview(finished, entry, row_limit=5)
    print(preview.total_rows, [column.name for column in preview.columns])
```

Use `get_namespace_setup()`, `list_connector_providers()`, `get_prediction_query(name)` and `get_snapshot_preparation(name)` to inspect prerequisites. Tables, training runs and prediction runs all expose `get(name)` and lazy `list()`. Results are protobuf messages. Keep the original `report_json` for exact JSON values.

Waits check the creation UID and observed generation. A `RunError` carries the last resource. A timeout stops local waiting only. Inspect the named run after an ambiguous create error before submitting again. Connect errors expose `code` and `message`. The client never automatically repeats a create.

## Async applications

```python
from prokrust import AsyncClient

async def read_tables(settings):
    async with AsyncClient(**settings) as client:
        return [t.name async for t in client.tables.list()]
```

Await single results and use `async for` on list and file iterators. Durations are in seconds. The unary call default is 30 seconds. Both wait helpers default to 30 minutes.

## Watch resources, read logs and verify files

The [async stream example](examples/streams.py) inspects one run. With the workspace variables above, set `PROKRUST_PREDICTION_RUN` to a successful run with retained logs and a published file up to 16 MiB. Run `python examples/streams.py` to inspect the initial snapshot, count up to ten recent log lines and verify the first file without printing its contents.

Both clients accept a resource with a known UID or a name. Starting by name pins the UID from the initial snapshot. Here the blocking client reads one snapshot and the last ten lines of one target.

```python
from contextlib import closing

with Client(**settings) as client:
    with closing(client.watch_table_snapshot("events-snapshot")) as events:
        snapshot = next(events).resource
    targets = client.list_table_snapshot_log_targets(snapshot)
    if targets:
        for line in client.stream_table_snapshot_logs(snapshot, targets[0], tail_lines=10):
            print(line.pod_name, line.container, len(line.line))
```

Watch methods exist for `training_run`, `training_study`, `prediction_run`, `inference_endpoint`, `table_snapshot`, `graph_snapshot` and `snapshot_build`. All except studies and endpoints have matching target listings and log streams. Keep targets with the original resource. Set `follow=True` for live updates. Zero tail lines starts at the beginning. The maximum tail is 10,000 lines.

Iteration opens the stream with a fresh KSA token. Each stream allows up to 900 seconds and 4 MiB per message. Pass `timeout` in seconds to shorten the deadline. Use `closing` or `aclosing` to close early, or cancel the async task. Consume to the end to see late errors. Nothing reconnects automatically. Reopen a watch with the last resource to retain the UID and expect another snapshot. Reopening logs can repeat or skip lines.

Pass the original resource and a `PublishedFile` from `list_table_snapshot_files` or `predictions.files` to `download_table_snapshot_file` or `download_prediction_run_file` respectively. Downloads buffer one file for up to 300 seconds. Both require matching manifest and file metadata, contiguous chunks no larger than 64 KiB, the declared size, SHA-256 and a clean end before returning bytes. Errors never return partial data.

## Update, cancel and review deletion

Both clients take a current resource from a read or watch. To use an existing Kubernetes read, copy all four fields from the same object.

```python
from prokrust import Resource

target = Resource(namespace=settings["namespace"], name=name, uid=uid, resource_version=version)
with Client(**settings) as client:
    updated = client.set_resource_title("Model", target, "Forecast baseline")
    print(updated.resource_version)
```

Keep the opaque version string unchanged. On a conflict, read again, verify the UID and reconsider the change. Pass an explicit `""` to clear a title. Omitting a title change leaves it untouched. `update_table`, `update_graph`, `update_prediction_query`, `update_inference_endpoint`, `update_ballista_cluster` and `update_prokrust_policy` replace the complete spec. Read the complete typed spec, for example `spec = m.PredictionQuerySpec.from_resource(current)`, edit `spec.pql`, then call `client.update_prediction_query(current, spec)`. Keep all other fields intact.

Use `cancel_training_run(run)` to request server cancellation. The same pattern covers training studies, prediction runs, both snapshot kinds and snapshot preparations. For `cancel_snapshot_build`, inspect `CancellationDisposition.Name(result.disposition)` to distinguish a requested cancellation from a terminal or committing build.

Set `PROKRUST_QUERY` to an existing name and run [the read-only example](examples/lifecycle.py) with `python examples/lifecycle.py`. `review_deletion("PredictionQuery", query)` resolves a name and UID to a fresh version. Inspect the decision, finalizers, retention, blockers and every child in `review.details` before deciding.

- Ordinary `delete_training_study` preserves child runs. `delete_prediction_query` requires no dependants. `delete_source_connection` takes the registered connection type and the versioned connection. Acceptance can precede finalizer cleanup. Web API v0.41.0 blocks BallistaCluster and InferenceEndpoint deletion pending drain support.
- Only `delete_training_study_with_children(review, request_id)` and `delete_prediction_query_cascade(review, request_id)` request child removal. Use the unchanged review on the same client. They require known permissions, explicit nested approval and the full inventory of 1–16 study runs or 1–512 query children. Query cascade permission is independent of ordinary `allowed`. A changed inventory requires another review.

Calls never retry automatically. Preserve the same 8–64 character deletion request ID and review when recovering an uncertain outcome. For a new intent choose a fresh ID.

- `retry_snapshot("TableSnapshot", snapshot, request_id)` uses the snapshot UID and returns a SnapshotBuild. GraphSnapshot works too. Use 8–64 lowercase ASCII letters, digits or hyphens and preserve the ID, `resources` and `placement_template` for a replay.
- `retry_snapshot_preparation(preparation, command_id=command_id, sequence=observed + 1, failed_build_refs=refs)` takes a stable 8–64 byte ID, observedCommandSequence plus one, and exact `BuildAttemptReference` objects copied from failed steps' lastBuildRef (name, UID and ordinal). Key optional `resource_overrides` by selected table alias or `$graph`. Replay only the identical command.

Use `m.RetryResources(limits={"cpu": "2"})` for a limits-only retry. Both `resources` and each value in `resource_overrides` take this model. Use `m.ResourceRequirements(requests={"cpu": "250m"})` for regular workload specs.

## Inspect activities, snapshots and models

With the same workspace settings, run [the activity example](examples/activities.py) with `python examples/activities.py` for a read-only summary of one graph. Both clients support the following methods. `list_activities` accepts kind and display-state filters. Pass a root's exact `resource_ref` to `get_activity`. Planned steps and forbidden inventories can lack resource references. Check `incomplete` and `unavailable_reason`. For `get_activity_execution`, supply a SnapshotBuild, TrainingRun or PredictionRun reference and pin the returned `workflow_ref` on later requests. Activity pages allow up to 200 nodes.

These top-level listing methods return one page. For example, `client.list_training_studies(page_size=25)` starts a listing. Pass `page_token=page.next_page_token` until empty, keeping filters fixed. Never merge pages across an expired cursor. Resource pages allow up to 500 entries, default 100.

| Resources | Operations |
| --- | --- |
| TableSnapshot, GraphSnapshot, SnapshotBuild, TrainingStudy, InferenceEndpoint | Create, get and list. Pass the name and complete spec to create. |
| Model | `list_models`, `get_model` and `get_model_report`. The report identifies its producing training run. |
| Graph, PredictionQuery, SnapshotPreparation | `list_graphs`, `list_prediction_queries`, `list_snapshot_preparations` |
| ArtifactStore, BallistaCluster, ProkrustPolicy | Get and create use the fixed name `default`. For example, `get_artifact_store()` and `create_artifact_store(spec)`. |

Use `list_snapshot_history("TableSnapshot", parent_name="events")` for counts, or set `page_size` to 1–100 for rows. GraphSnapshot also works. Use `orphaned_only=True` without a parent to find orphaned snapshots.

`get_table_snapshot_profile` reads full publication statistics. Use `profile.HasField("row_count")` to distinguish missing counts from zero. Pass an entry from `list_table_snapshot_files` to `preview_table_snapshot(snapshot, entry, row_limit=5)` and continue with `next_row_offset` while `has_more`. For `get_table_snapshot_conversion_report` use the manifest digest and zero-based report index. An empty digest explicitly selects failed conversion reports. Check `truncated` before interpreting display arrays.

## Read training diagnostics

```python
with Client(**settings) as client:
    run = client.training.get("train-values")
    summary = client.get_training_diagnostics_summary("TrainingRun", run)
    if summary.attempt_uid and summary.availability == "Live":
        events = client.get_training_diagnostic_events(
            "TrainingRun", run, attempt_uid=summary.attempt_uid, limit=20
        )
        print(len(events.events), events.resync)
```

Model diagnostics use the Model UID. For conditional refreshes pass the exact attempt with `if_revision` and `if_state_token` from the previous summary. Reuse the previous full summary on `not_modified`. `get_training_metric_series` takes 1–8 descriptor keys, an epoch, step or elapsed axis and optional inclusive `from_value` and `to_value` bounds. Preserve gaps and downsampling information.

Cursors are bound to the credential, target, attempt and query. Continue with `cursor` while `has_more`. Events and metrics can retain a cursor for later polling. A rotated token can cause `resync`. Discard cached history and start from a fresh summary. For `export_training_diagnostics`, collect JSON Lines pages from one revision only and discard partial output on resync or a revision change.

## License reports

Select `prokrust.LicenseScope.NAMESPACE` or `prokrust.LicenseScope.INSTALLATION` explicitly. Only namespace scope sends the workspace namespace. Pass the `snapshot_id` from `get_license_status` to `list_license_workloads(scope, expected_snapshot_id=status.snapshot_id, page_token=token)` on every page. On `ABORTED` refresh status and restart. Inspect `stale` and `collection_success` before interpreting usage. `get_license_activation` is a read-only administrator request requiring installation scope. Keep DNS challenge values out of logs.

## Development

In a fresh virtual environment, run `python -m pip install -e . -r requirements-dev.txt`, then `scripts/check.sh`. The scripts use Bash, curl, jq, tar and OpenSSL. Tests run against local TLS fixtures.

[The schema pin](sdk.lock.json) selects all five services in [Control v0.6.0](https://github.com/prokrust-ai/control-proto/tree/v0.6.0). The SDK wraps all 121 supported RPCs. Generated modules are under `prokrust.api.v1alpha1`. Eighteen legacy RPCs return unimplemented. Use the provider catalog for connections and source inspection, and the separate profile API for live table samples. After changing the pin or the native async facade, run `scripts/generate.sh` to refresh the wire code, models and blocking facade.

Run `python scripts/generate_models.py` to rebuild Python declarations offline from [the schema bundle](scripts/models.json). CI checks for drift, type checks the builders and loads the wheel. To refresh the bundle, run `python scripts/extract_models.py` with Helm and the development requirements. The extractor verifies the SHA-256 digests of the public `prokrust-crds` chart 0.43.0 and the connection and selector schemas for all 12 providers, including the six standalone releases. Review connector cross-field rules in the generator when changing schema versions.

## Release channels

Open a pull request from this repository’s `main` to `pre-release` for a
candidate or to `release` for a stable version. Choose **Create a merge commit**.
The shared workflow checks the merge and tags its second parent, the reviewed
main commit. The first version is `v0.1.0-rc.1` or `v0.1.0`. Subsequent
promotions follow the [shared version rules](https://github.com/prokrust-ai/github-workflows).

The [shared workflow v1.2.0](https://github.com/prokrust-ai/github-workflows/tree/v1.2.0)
verifies the protected tag and creates the GitHub Release. The package build
then maps the tag to a PEP 440 version in the runner checkout. For example,
`v0.1.0-rc.1` becomes `0.1.0rc1` and `v0.1.0` becomes `0.1.0`.

### Set up PyPI

1. Restrict the GitHub environment `pypi` to protected release tags. Complete
   release App and promotion identity enrollment before promoting.
2. In a PyPI account with two-factor authentication, register a
   [pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
   for project `prokrust`, owner `prokrust-ai`, repository `prokrust-python`,
   workflow filename `publish.yml` and environment `pypi`. For an existing
   project, add the same publisher in its Publishing settings. A pending
   publisher does not reserve a name.
3. After the first upload, confirm project ownership and the permanent
   publisher. The upload job uses GitHub OIDC and needs no PyPI token.

The build runs without publishing access. It checks metadata and imports
both the wheel and source distribution from separate clean environments.
Only the isolated upload job requests a PyPI credential. A final job checks
both PyPI SHA-256 digests and installs the exact version in a new environment.

If an upload is interrupted, inspect the files and hashes on PyPI and rerun
**all jobs** on the original protected tag event. A fresh comparison selects
only missing files. A different digest, unexpected file or yanked release stops
publication. Investigate discrepancies before promoting a new version. Never
move a release tag or overwrite a distribution.
