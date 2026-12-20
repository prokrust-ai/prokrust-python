"""Generate static Python declarations offline from the extracted model bundle."""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEST = ROOT / "src/prokrust/models.py"
INPUT = Path(__file__).with_name("models.json")

HEADER = '''"""Typed Prokrust resource specs and connector selectors."""
# Generated from scripts/models.json by scripts/generate_models.py. Do not edit.

import re
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from ._model import ControlModel, Spec
'''

# Cross-field rules in the connector descriptors. Kubernetes CEL and admission
# checks (including workspace-specific policy) remain authoritative on the server.
RULES = {
    "BigQueryConnectionSpec": """
        if (self.auth_mode == "federation") != (self.federation_audience is not None):
            raise ValueError("Only federation requires an audience")
""",
    "BigQuerySelector": """
        if (self.kind == "table") != (self.table is not None):
            raise ValueError("Only a table selector requires a table")
""",
    "IcebergSelector": """
        if self.table is not None and self.namespace is None:
            raise ValueError("A table requires a namespace")
""",
    "GitHubConnectionSpec": """
        if self.host not in (None, "github.com") and self.credentials_secret_ref is None:
            raise ValueError("A custom GitHub host requires a secret reference")
        if len({file.path for file in self.files}) != len(self.files):
            raise ValueError("Duplicate GitHub file path")
""",
    "RedshiftConnectionSpec": """
        if (self.auth_mode == "secretsManager") != (self.secret_arn is not None):
            raise ValueError("Only secretsManager requires a secret ARN")
        if self.secret_arn is not None:
            _, partition, _, _, account, _ = self.role_arn.split(":", 5)
            if not self.secret_arn.startswith(f"arn:{partition}:secretsmanager:{self.region}:{account}:secret:"):
                raise ValueError("Secret must match the role account, partition and target region")
""",
}

for prefix in ("Adls", "Databricks", "Snowflake"):
    RULES[prefix + "ConnectionSpec"] = """
        if (self.auth_mode == "federation") != (self.credentials_secret_ref is None):
            raise ValueError("Omit the secret reference for federation and supply it for other modes")
"""
for prefix in ("Databricks", "Postgres", "Redshift", "Snowflake"):
    RULES[prefix + "Selector"] = RULES["BigQuerySelector"]
for prefix in ("Postgres", "Redshift"):
    name = prefix + "ConnectionSpec"
    RULES[name] = (
        RULES.get(name, "")
        + """
        if any(schema.startswith("pg_") or schema == "information_schema" for schema in self.schemas):
            raise ValueError("System schemas are unavailable")
"""
    )
for prefix, path in (("Iceberg", "metadata_path"), ("Paimon", "warehouse_path")):
    RULES[prefix + "ConnectionSpec"] = f"""
        if (self.{path} is None) == (self.catalog is None):
            raise ValueError("Set exactly one of {path} or catalog")
"""
    RULES[prefix + "Selector"] = (
        RULES.get(prefix + "Selector", "")
        + """
        if self.tag is not None and self.snapshot_id is not None:
            raise ValueError("Specify either tag or snapshot_id")
"""
    )
for prefix in ("GCS", "BigQuery"):
    RULES[prefix + "ConnectionSpec"] = (
        RULES.get(prefix + "ConnectionSpec", "")
        + """
        if (self.auth_mode in (None,"serviceAccountKey")) != (self.credentials_secret_ref is not None):
            raise ValueError("Only serviceAccountKey requires a secret reference")
"""
    )

# Multiple providers share selector shapes. Use the actual connection kind
# to decode a returned table instead of guessing from a union's member order.
TABLE_VALIDATION = """
    @model_validator(mode="before")
    @classmethod
    def _decode_selector(cls, value):
        if isinstance(value,dict) and isinstance(value.get("selector"),dict):
            ref=value.get("connectionRef",value.get("connection_ref"))
            if isinstance(ref,dict):
                ref=TableSourceConnectionRef.model_validate(ref)
            if isinstance(ref,TableSourceConnectionRef):
                selector=value["selector"]
                config=selector.get("config")
                if isinstance(config,dict):
                    _,_,expected=_provider(ref.api_version,ref.kind)
                    return dict(value,selector=dict(selector,config=expected.model_validate(config)))
        return value

    @model_validator(mode="after")
    def _check_provider(self)->Self:
        ref=self.connection_ref
        version,_,expected=_provider(ref.api_version,ref.kind)
        if type(self.selector.config) is not expected or self.selector.schema_version!=version:
            raise ValueError("Selector must match the table connection type and version")
        return self
"""


def snake(name):
    if name == "oauthM2M":
        return "oauth_m2m"
    name = re.sub("([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    name = re.sub("([a-z0-9])([A-Z])", r"\1_\2", name)
    return re.sub("[^A-Za-z0-9_]+", "_", name).lower()


def child_name(parent, field):
    field = field[:1].upper() + field[1:]
    return parent.removesuffix("Spec") + field


def signature(schema):
    def simplify(value):
        if isinstance(value, dict):
            return {
                k: simplify(v)
                for k, v in value.items()
                if k != "description" and not k.startswith("x-")
            }
        return value

    return simplify(
        {k: v for k, v in schema.items() if k not in ("nullable", "default")}
    )


class Generator:
    def __init__(self, bundle):
        self.models = bundle["models"]
        self.connections = bundle["connections"]
        self.code = [HEADER]
        self.emitted = {}
        self.shared = {
            "ResourceRequirements": self.models["TrainingRunSpec"]["properties"][
                "resources"
            ],
            "ResourceRef": self.models["PredictionQuerySpec"]["properties"]["graphRef"],
            "SecretRef": self.models["S3ConnectionSpec"]["properties"][
                "credentialsSecretRef"
            ],
            "PlacementTemplateRef": self.models["S3ConnectionSpec"]["properties"][
                "placementTemplateRef"
            ],
        }

    def register(self, name, schema):
        shape = signature(schema)
        if name in self.emitted:
            if shape != self.emitted[name]:
                raise ValueError("Model name collision: " + name)
            return False
        self.emitted[name] = shape
        return True

    def annotation(self, name, schema):
        kind = schema["type"]
        limits = {}
        if "enum" in schema:
            if self.register(name, schema):
                members = [
                    f"    {snake(item).upper()} = {item!r}" for item in schema["enum"]
                ]
                self.code.append(f"class {name}(StrEnum):\n" + "\n".join(members))
            # Allow the exact enum strings in e.g. a decoded Resource.spec.
            return f"Annotated[{name},Field(strict=False)]"
        if kind == "object":
            if "properties" in schema:
                for shared, definition in self.shared.items():
                    if signature(schema) == signature(definition):
                        name = shared
                        break
                self.object(name, schema)
                return name
            value = self.annotation(
                name.removesuffix("s"), schema["additionalProperties"]
            )
            typ = f"dict[str,{value}]"
        elif kind == "array":
            item = self.annotation(name.removesuffix("s"), schema["items"])
            typ = f"list[{item}]"
        else:
            typ = {
                "integer": "int",
                "string": "str",
                "boolean": "bool",
                "number": "float",
            }[kind]
            if kind == "integer" and "format" in schema:
                unsigned = schema["format"].startswith("u")
                bits = int(schema["format"].split("int")[1]) - int(not unsigned)
                limits.update(ge=0 if unsigned else -(2**bits), le=2**bits - 1)
        for key, limit in [
            ("minimum", "ge"),
            ("maximum", "le"),
            ("pattern", "pattern"),
            ("maxLength", "max_length"),
            ("minLength", "min_length"),
            ("maxItems", "max_length"),
            ("minItems", "min_length"),
            ("maxProperties", "max_length"),
            ("minProperties", "min_length"),
        ]:
            if key in schema:
                limits[limit] = schema[key]
        if limits:
            params = ",".join(f"{k}={v!r}" for k, v in limits.items())
            typ = f"Annotated[{typ},Field({params})]"
        return typ

    def object(self, name, schema, base="ControlModel"):
        if not self.register(name, schema):
            return
        lines = [f"class {name}({base}):"]
        nullable = []
        rules = RULES.get(name, "")
        if name == "DatabricksConnectionSpec":
            principal = next(
                option["properties"]["principal"]["pattern"]
                for option in schema["oneOf"]
                if "principal" in option["properties"]
            )
            rules += f"""
        if self.auth_mode != "token" and not re.fullmatch({principal!r}, self.principal):
            raise ValueError("Federation and OAuth require a service principal application UUID")
"""
        for key, field in schema["properties"].items():
            # BaseModel.schema is a Pydantic method. Keep the exact wire alias.
            attr = "schema_" if key == "schema" else snake(key)
            typ = (
                "SourceSelector"
                if (name, key) == ("TableSource", "selector")
                else self.annotation(child_name(name, key), field)
            )
            required = key in schema.get("required", [])
            if field.get("nullable"):
                nullable.append(attr)
            if not required or field.get("nullable"):
                typ += " | None"
            default = "" if required else "=None"
            if key != attr:
                default = f"= Field({'' if required else 'default=None,'} validation_alias={key!r},serialization_alias={key!r})"
            lines.append(f"    {attr}: {typ}{default}")
            if field.get("uniqueItems"):
                rules += f"""
        if self.{attr} is not None and len(self.{attr}) != len(set(self.{attr})):
            raise ValueError("Duplicate item in {attr}")
"""
        if nullable:
            lines.append(f"    _nullable=frozenset({nullable!r})")
        if rules:
            lines.append(
                '    @model_validator(mode="after")\n    def _validate_options(self)->Self:'
                + rules
                + "        return self"
            )
        if name == "TableSource":
            lines.append(TABLE_VALIDATION)
        self.code.append("\n".join(lines))

    def generate(self):
        specs = []
        selectors = []
        rows = []
        for kind, d in self.connections.items():
            spec, selector = d["spec"], d["selector"]
            specs.append(spec)
            selectors.append(selector)
            self.object(spec, self.models[spec], "Spec")
            self.object(selector, self.models[selector])
            rows.append(
                f"{kind!r}:({d['apiVersion']!r},{d['schemaVersion']!r},{spec},{selector}),"
            )
        if {d["schemaVersion"] for d in self.connections.values()} != {"v1"}:
            raise ValueError("Update the source selector version union")
        self.code.append(f'''
ConnectionSpec={" | ".join(specs)}
SelectorConfig={" | ".join(selectors)}

class SourceSelector(ControlModel):
    """A versioned selector with a typed connector-specific configuration."""
    schema_version:Literal["v1"]=Field(validation_alias="schemaVersion",serialization_alias="schemaVersion")
    config:SelectorConfig

    @model_validator(mode="before")
    @classmethod
    def _require_config_model(cls,value):
        if isinstance(value,dict) and isinstance(value.get("config"),dict):
            raise ValueError("Construct a connector-specific selector model")
        return value

_PROVIDERS={{
{"".join(rows)}
}}

def _provider(api_version:str,kind:str):
    if kind not in _PROVIDERS or _PROVIDERS[kind][0]!=api_version:
        raise ValueError("Unsupported connection API version and kind")
    _,version,spec,selector=_PROVIDERS[kind]
    return version,spec,selector
''')
        # The retry RPC accepts requests and/or limits, including limits alone.
        self.object(
            "RetryResources", dict(self.shared["ResourceRequirements"], required=[])
        )
        for name, schema in self.models.items():
            if name not in specs + selectors:
                self.object(name, schema, "Spec")
        return subprocess.run(
            ["ruff", "format", "--stdin-filename", str(DEST), "-"],
            input="\n\n".join(self.code),
            text=True,
            capture_output=True,
            check=True,
        ).stdout


def main():
    code = Generator(json.loads(INPUT.read_text())).generate()
    if "--check" in sys.argv:
        if code != DEST.read_text():
            raise SystemExit("Regenerate models with python scripts/generate_models.py")
    else:
        DEST.write_text(code)


if __name__ == "__main__":
    main()
