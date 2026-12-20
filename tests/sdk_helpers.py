import json
from contextlib import asynccontextmanager
from inspect import isawaitable
from pathlib import Path

from prokrust import AsyncClient, Client, Resource, models

IDENTITY = dict(namespace="work", name="item", uid="u")
VERSION = "001:rv/+=="
CURRENT = dict(IDENTITY, resourceVersion=VERSION)
TARGET = Resource(**IDENTITY, resource_version=VERSION)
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


# Complete, schema-valid request examples for the fourteen writable resources.
SPECS = json.loads(Path(__file__).with_name("specs.json").read_text())


def example(kind: str):
    name = kind + "Spec"
    return getattr(models, name).model_validate(SPECS[name])
