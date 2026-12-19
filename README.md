# Prokrust for Python

Read a workspace, submit training runs and preview batch predictions from Python 3.11 or newer. Install from a checkout with `python -m pip install .`. No protobuf compiler or Kubernetes client is required at runtime.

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

## Train and preview

Start with an existing prediction query and a successful snapshot preparation. Prepare two JSON files with the respective TrainingRun and PredictionRun `spec` objects. Set the prediction's model source to the training run named below. Use unused names for both runs.

```python
import json
from pathlib import Path

with Client(**settings) as client:
    training = json.loads(Path("training.json").read_text())
    run = client.training.create("event-model", training)
    ready = client.training.wait(run, timeout=1800)
    report = client.training.report(ready)
    print(report.evaluation_mode, report.report_digest)

    prediction = json.loads(Path("prediction.json").read_text())
    scores = client.predictions.create("event-scores", prediction)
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

Await single results and use `async for` on list and file iterators. Durations are in seconds. The per-call default is 30 seconds. Both wait helpers default to 30 minutes.

## Development

In a fresh virtual environment, run `python -m pip install -e . -r requirements-dev.txt`, then `scripts/check.sh`. The scripts use Bash, curl, jq, tar and OpenSSL. Tests run against local TLS fixtures.

[The schema pin](sdk.lock.json) selects all five control services. Generated modules are under `prokrust.api.v1alpha1`. Eighteen legacy RPCs return unimplemented. Use the provider catalog for connections and source inspection, and the separate profile API for live table samples. After changing the pin or the native async facade, run `scripts/generate.sh` to refresh the wire code and blocking facade.

## Release channels

Open a pull request from this repository’s `main` to `pre-release` for a
candidate or to `release` for a stable version. Choose **Create a merge commit**.
The shared workflow checks the merge and tags its second parent, the reviewed
main commit. The first version is `v0.1.0-rc.1` or `v0.1.0`. Subsequent
promotions follow the [shared version rules](https://github.com/prokrust-ai/github-workflows).

The initial workflow pin tracks [control SDK support](https://github.com/prokrust-ai/github-workflows/pull/12).
Before the first promotion, switch to the reviewed release of those workflows
and complete release App and identity federation enrollment.
The tag workflow creates a GitHub Release. Registry publication is separate.
