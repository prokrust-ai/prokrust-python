# Prokrust for Python

Read a workspace, submit training runs and preview batch predictions from Python 3.11 or newer. No protobuf compiler or Kubernetes client is required at runtime.

## Install

In a virtual environment, install the release candidate from [PyPI](https://pypi.org/project/prokrust/) and check the installed version.

```sh
python -m pip install "prokrust==0.1.0rc2"
python -m pip show prokrust
```

The Git tag `v0.1.0-rc.2` corresponds to `0.1.0rc2` on PyPI. To install from a checkout, run `python -m pip install .`.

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

## Prepare inputs from scratch

The [Synthetic example](examples/authoring.py) requires this checkout. The published RC2 predates these methods. Use a disposable workspace with Synthetic enabled, artifact access and a ServiceAccount allowed to create and read these resources. Configure the three environment variables above. The example uses compute and storage and leaves all resources in place. Start with unused names.

```sh
python -m pip install .
python examples/authoring.py
```

The example discovers the connection type and default selector, creates `fixture` and waits for `RuntimeReady`, `ArtifactAccessReady` and `AcceptingNewScans`. It probes the connection, browses and inspects the Events source, then creates `events`, `reference`, `event-graph` and `predict-reading`. It previews and creates the `event-data` snapshot preparation. Preview is advisory and has no UID. Each wait checks the created UID and current generation. The example stops polling after 30 minutes. On interruption inspect existing resources by name and UID before attempting another create.

Both clients implement these operations. For other providers, use the connection form and selector schema from `list_connector_providers()` and check the provider's capabilities. Pass raw UTF-8 JSON bytes to `create_source_connection`. Use `get_source_connection` or iterate `list_source_connections` to read connections by registered type. Discovery requires that type and the current resource with its UID. `probe_source_connection` and `inspect_connector_source` return the original connector ProtoJSON bytes. `browse_connector_sources` returns entries with decoded selectors, opaque `next_page_token` bytes and the complete `response_json`.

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

[The schema pin](sdk.lock.json) selects all five services in [Control v0.6.0](https://github.com/prokrust-ai/control-proto/tree/v0.6.0). The SDK wraps 27 RPCs. Generated modules are under `prokrust.api.v1alpha1`. Eighteen legacy RPCs return unimplemented. Use the provider catalog for connections and source inspection, and the separate profile API for live table samples. After changing the pin or the native async facade, run `scripts/generate.sh` to refresh the wire code and blocking facade.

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
