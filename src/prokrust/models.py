"""Typed Prokrust resource specs and connector selectors."""
# Generated from scripts/models.json by scripts/generate_models.py. Do not edit.

import re
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from ._model import ControlModel, Spec


class AdlsConnectionAuthMode(StrEnum):
    FEDERATION = "federation"
    CLIENT_SECRET = "clientSecret"


class SecretRef(ControlModel):
    name: Annotated[
        str,
        Field(
            pattern="^[a-z0-9][a-z0-9.-]*[a-z0-9]$|^[a-z0-9]$",
            max_length=253,
            min_length=1,
        ),
    ]


class PlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class AdlsConnectionSpec(Spec):
    account_name: Annotated[str, Field(pattern="^[a-z0-9]{3,24}$", max_length=24)] = (
        Field(validation_alias="accountName", serialization_alias="accountName")
    )
    auth_mode: Annotated[AdlsConnectionAuthMode, Field(strict=False)] = Field(
        validation_alias="authMode", serialization_alias="authMode"
    )
    client_id: Annotated[
        str,
        Field(
            pattern="^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$",
            max_length=36,
        ),
    ] = Field(validation_alias="clientId", serialization_alias="clientId")
    credentials_secret_ref: SecretRef | None = Field(
        default=None,
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    file_system: Annotated[
        str, Field(pattern="^[a-z0-9]+(-[a-z0-9]+)*$", max_length=63, min_length=3)
    ] = Field(validation_alias="fileSystem", serialization_alias="fileSystem")
    files: Annotated[
        list[
            Annotated[
                str,
                Field(
                    pattern="^([A-Za-z0-9_][A-Za-z0-9_.=-]*/)*[A-Za-z0-9_][A-Za-z0-9_.=-]*[.](csv|parquet)$",
                    max_length=512,
                ),
            ]
        ],
        Field(max_length=64, min_length=1),
    ]
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    tenant_id: Annotated[
        str,
        Field(
            pattern="^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$",
            max_length=36,
        ),
    ] = Field(validation_alias="tenantId", serialization_alias="tenantId")

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.auth_mode == "federation") != (self.credentials_secret_ref is None):
            raise ValueError(
                "Omit the secret reference for federation and supply it for other modes"
            )

        if self.files is not None and len(self.files) != len(set(self.files)):
            raise ValueError("Duplicate item in files")
        return self


class AdlsSelector(ControlModel):
    path: Annotated[
        str,
        Field(
            pattern="^([A-Za-z0-9_][A-Za-z0-9_.=-]*/)*[A-Za-z0-9_][A-Za-z0-9_.=-]*[.](csv|parquet)$",
            max_length=512,
        ),
    ]


class BigQueryConnectionAuthMode(StrEnum):
    SERVICE_ACCOUNT_KEY = "serviceAccountKey"
    IMPERSONATION = "impersonation"
    FEDERATION = "federation"


class BigQueryConnectionSpec(Spec):
    auth_mode: Annotated[BigQueryConnectionAuthMode, Field(strict=False)] | None = (
        Field(default=None, validation_alias="authMode", serialization_alias="authMode")
    )
    billing_project: Annotated[
        str,
        Field(pattern="^[a-z][a-z0-9-]{4,28}[a-z0-9]$", max_length=30, min_length=6),
    ] = Field(validation_alias="billingProject", serialization_alias="billingProject")
    credentials_secret_ref: SecretRef | None = Field(
        default=None,
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    datasets: Annotated[
        list[
            Annotated[
                str, Field(pattern="^[A-Za-z0-9_]+$", max_length=256, min_length=1)
            ]
        ],
        Field(max_length=16, min_length=1),
    ]
    expected_service_account_email: Annotated[
        str,
        Field(
            pattern="^[a-z0-9][a-z0-9-]*@[a-z0-9][a-z0-9-]*[.]iam[.]gserviceaccount[.]com$",
            max_length=254,
            min_length=20,
        ),
    ] = Field(
        validation_alias="expectedServiceAccountEmail",
        serialization_alias="expectedServiceAccountEmail",
    )
    federation_audience: (
        Annotated[
            str,
            Field(
                pattern="^//iam[.]googleapis[.]com/projects/[0-9]{1,20}/locations/global/workloadIdentityPools/[a-z0-9][a-z0-9-]{0,30}[a-z0-9]/providers/[a-z0-9][a-z0-9-]{0,30}[a-z0-9]$",
                max_length=256,
            ),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="federationAudience",
        serialization_alias="federationAudience",
    )
    location: Annotated[
        str, Field(pattern="^[a-z][a-z0-9-]*[a-z0-9]$", max_length=40, min_length=2)
    ]
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    project: Annotated[
        str,
        Field(pattern="^[a-z][a-z0-9-]{4,28}[a-z0-9]$", max_length=30, min_length=6),
    ]

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.auth_mode == "federation") != (self.federation_audience is not None):
            raise ValueError("Only federation requires an audience")

        if (self.auth_mode in (None, "serviceAccountKey")) != (
            self.credentials_secret_ref is not None
        ):
            raise ValueError("Only serviceAccountKey requires a secret reference")

        if self.datasets is not None and len(self.datasets) != len(set(self.datasets)):
            raise ValueError("Duplicate item in datasets")
        return self


class BigQuerySelectorKind(StrEnum):
    DATASET = "dataset"
    TABLE = "table"


class BigQuerySelector(ControlModel):
    dataset: Annotated[
        str, Field(pattern="^[A-Za-z0-9_]+$", max_length=256, min_length=1)
    ]
    kind: Annotated[BigQuerySelectorKind, Field(strict=False)]
    table: (
        Annotated[str, Field(pattern="^[A-Za-z0-9_-]+$", max_length=256, min_length=1)]
        | None
    ) = None

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.kind == "table") != (self.table is not None):
            raise ValueError("Only a table selector requires a table")
        return self


class DatabricksConnectionAuthMode(StrEnum):
    FEDERATION = "federation"
    TOKEN = "token"
    OAUTH_M2M = "oauthM2M"


class DatabricksConnectionSpec(Spec):
    auth_mode: Annotated[DatabricksConnectionAuthMode, Field(strict=False)] = Field(
        validation_alias="authMode", serialization_alias="authMode"
    )
    catalog: Annotated[str, Field(pattern="^[A-Za-z0-9_-]+$", max_length=255)]
    credentials_secret_ref: SecretRef | None = Field(
        default=None,
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    principal: Annotated[str, Field(pattern="^[a-zA-Z0-9_+@.-]+$", max_length=255)]
    schemas: Annotated[
        list[Annotated[str, Field(pattern="^[A-Za-z0-9_-]+$", max_length=255)]],
        Field(max_length=32, min_length=1),
    ]
    warehouse_id: Annotated[str, Field(pattern="^[0-9a-f]{16}$", max_length=16)] = (
        Field(validation_alias="warehouseId", serialization_alias="warehouseId")
    )
    workspace_host: Annotated[
        str,
        Field(
            pattern="^([a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?[.])+(cloud[.]databricks[.]com|azuredatabricks[.]net|gcp[.]databricks[.]com)$",
            max_length=253,
        ),
    ] = Field(validation_alias="workspaceHost", serialization_alias="workspaceHost")

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.auth_mode == "federation") != (self.credentials_secret_ref is None):
            raise ValueError(
                "Omit the secret reference for federation and supply it for other modes"
            )

        if self.auth_mode != "token" and not re.fullmatch(
            "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
            self.principal,
        ):
            raise ValueError(
                "Federation and OAuth require a service principal application UUID"
            )

        if self.schemas is not None and len(self.schemas) != len(set(self.schemas)):
            raise ValueError("Duplicate item in schemas")
        return self


class DatabricksSelectorKind(StrEnum):
    SCHEMA = "schema"
    TABLE = "table"


class DatabricksSelector(ControlModel):
    kind: Annotated[DatabricksSelectorKind, Field(strict=False)]
    schema_: Annotated[str, Field(pattern="^[A-Za-z0-9_-]+$", max_length=255)] = Field(
        validation_alias="schema", serialization_alias="schema"
    )
    table: Annotated[str, Field(pattern="^[A-Za-z0-9_-]+$", max_length=255)] | None = (
        None
    )

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.kind == "table") != (self.table is not None):
            raise ValueError("Only a table selector requires a table")
        return self


class GCSConnectionAuthMode(StrEnum):
    SERVICE_ACCOUNT_KEY = "serviceAccountKey"
    IMPERSONATION = "impersonation"


class GCSConnectionSpec(Spec):
    auth_mode: Annotated[GCSConnectionAuthMode, Field(strict=False)] | None = Field(
        default=None, validation_alias="authMode", serialization_alias="authMode"
    )
    bucket: Annotated[
        str,
        Field(pattern="^[a-z0-9][a-z0-9._-]*[a-z0-9]$", max_length=222, min_length=3),
    ]
    bucket_project_number: Annotated[str, Field(pattern="^[1-9][0-9]{0,19}$")] = Field(
        validation_alias="bucketProjectNumber",
        serialization_alias="bucketProjectNumber",
    )
    credentials_secret_ref: SecretRef | None = Field(
        default=None,
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    expected_service_account_email: Annotated[
        str,
        Field(
            pattern="^[a-z0-9][a-z0-9-]*@[a-z0-9][a-z0-9-]*[.]iam[.]gserviceaccount[.]com$",
            max_length=254,
            min_length=20,
        ),
    ] = Field(
        validation_alias="expectedServiceAccountEmail",
        serialization_alias="expectedServiceAccountEmail",
    )
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    prefix: Annotated[str, Field(max_length=1024)]

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.auth_mode in (None, "serviceAccountKey")) != (
            self.credentials_secret_ref is not None
        ):
            raise ValueError("Only serviceAccountKey requires a secret reference")
        return self


class GCSSelectorKind(StrEnum):
    PREFIX = "prefix"
    OBJECT = "object"


class GCSSelector(ControlModel):
    kind: Annotated[GCSSelectorKind, Field(strict=False)]
    path: Annotated[str, Field(max_length=1024)]


class GitHubConnectionFile(ControlModel):
    bytes: Annotated[int, Field(ge=1, le=104857600)]
    path: Annotated[
        str,
        Field(
            pattern="^([A-Za-z0-9_][A-Za-z0-9_.-]*/)*[A-Za-z0-9_][A-Za-z0-9_.-]*[.](csv|parquet)$",
            max_length=512,
        ),
    ]
    sha256: Annotated[
        str, Field(pattern="^[0-9a-f]{64}$", max_length=64, min_length=64)
    ]


class GitHubConnectionSpec(Spec):
    commit: Annotated[
        str, Field(pattern="^[0-9a-f]{40}$", max_length=40, min_length=40)
    ]
    credentials_secret_ref: SecretRef | None = Field(
        default=None,
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    files: Annotated[list[GitHubConnectionFile], Field(max_length=64, min_length=1)]
    host: (
        Annotated[
            str,
            Field(
                pattern="^([a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?[.])+[a-z]([-a-z0-9]{0,61}[a-z0-9])?$",
                max_length=253,
            ),
        ]
        | None
    ) = None
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    repository: Annotated[
        str,
        Field(
            pattern="^[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}$",
            max_length=140,
        ),
    ]

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (
            self.host not in (None, "github.com")
            and self.credentials_secret_ref is None
        ):
            raise ValueError("A custom GitHub host requires a secret reference")
        if len({file.path for file in self.files}) != len(self.files):
            raise ValueError("Duplicate GitHub file path")
        return self


class GitHubSelector(ControlModel):
    path: Annotated[
        str,
        Field(
            pattern="^([A-Za-z0-9_][A-Za-z0-9_.-]*/)*[A-Za-z0-9_][A-Za-z0-9_.-]*[.](csv|parquet)$",
            max_length=512,
        ),
    ]


class IcebergConnectionCatalogAuth(StrEnum):
    ANONYMOUS = "anonymous"
    BEARER = "bearer"


class IcebergConnectionCatalog(ControlModel):
    allowed_namespaces: Annotated[
        list[
            Annotated[
                list[Annotated[str, Field(max_length=1024, min_length=1)]],
                Field(max_length=8, min_length=1),
            ]
        ],
        Field(max_length=512, min_length=1),
    ] = Field(
        validation_alias="allowedNamespaces", serialization_alias="allowedNamespaces"
    )
    auth: Annotated[IcebergConnectionCatalogAuth, Field(strict=False)]
    endpoint: Annotated[str, Field(max_length=2048, min_length=1)]
    policy_ref: Annotated[
        str, Field(pattern="^[A-Za-z0-9_-]+$", max_length=128, min_length=1)
    ] = Field(validation_alias="policyRef", serialization_alias="policyRef")


class IcebergConnectionStorageBackend(StrEnum):
    S3 = "s3"
    GCS = "gcs"


class IcebergConnectionStorage(ControlModel):
    backend: Annotated[IcebergConnectionStorageBackend, Field(strict=False)]
    bucket: Annotated[str, Field(max_length=63, min_length=3)]
    expected_principal: Annotated[str, Field(max_length=2048, min_length=1)] = Field(
        validation_alias="expectedPrincipal", serialization_alias="expectedPrincipal"
    )
    prefix: Annotated[str, Field(max_length=1024, min_length=0)]
    region: Annotated[str, Field(max_length=64, min_length=1)] | None = None


class IcebergConnectionSpec(Spec):
    catalog: IcebergConnectionCatalog | None = None
    credentials_secret_ref: SecretRef = Field(
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    metadata_path: Annotated[str, Field(max_length=1024, min_length=1)] | None = Field(
        default=None,
        validation_alias="metadataPath",
        serialization_alias="metadataPath",
    )
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    storage: IcebergConnectionStorage

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.metadata_path is None) == (self.catalog is None):
            raise ValueError("Set exactly one of metadata_path or catalog")
        return self


class IcebergSelector(ControlModel):
    namespace: (
        Annotated[
            list[Annotated[str, Field(max_length=1024, min_length=1)]],
            Field(max_length=8, min_length=1),
        ]
        | None
    ) = None
    snapshot_id: Annotated[str, Field(pattern="^[1-9][0-9]{0,18}$")] | None = Field(
        default=None, validation_alias="snapshotId", serialization_alias="snapshotId"
    )
    table: Annotated[str, Field(max_length=1024, min_length=1)] | None = None
    tag: Annotated[str, Field(max_length=256, min_length=1)] | None = None

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if self.table is not None and self.namespace is None:
            raise ValueError("A table requires a namespace")

        if self.tag is not None and self.snapshot_id is not None:
            raise ValueError("Specify either tag or snapshot_id")
        return self


class PaimonConnectionCatalogAuth(StrEnum):
    ANONYMOUS = "anonymous"
    BEARER = "bearer"


class PaimonConnectionCatalog(ControlModel):
    allowed_namespaces: Annotated[
        list[
            Annotated[
                list[Annotated[str, Field(max_length=1024, min_length=1)]],
                Field(max_length=1, min_length=1),
            ]
        ],
        Field(max_length=512, min_length=1),
    ] = Field(
        validation_alias="allowedNamespaces", serialization_alias="allowedNamespaces"
    )
    auth: Annotated[PaimonConnectionCatalogAuth, Field(strict=False)]
    endpoint: Annotated[str, Field(max_length=2048, min_length=1)]
    policy_ref: Annotated[
        str, Field(pattern="^[A-Za-z0-9_-]+$", max_length=128, min_length=1)
    ] = Field(validation_alias="policyRef", serialization_alias="policyRef")


class PaimonConnectionStorageBackend(StrEnum):
    S3 = "s3"
    GCS = "gcs"


class PaimonConnectionStorage(ControlModel):
    backend: Annotated[PaimonConnectionStorageBackend, Field(strict=False)]
    bucket: Annotated[str, Field(max_length=63, min_length=3)]
    expected_principal: Annotated[str, Field(max_length=2048, min_length=1)] = Field(
        validation_alias="expectedPrincipal", serialization_alias="expectedPrincipal"
    )
    prefix: Annotated[str, Field(max_length=1024, min_length=0)]
    region: Annotated[str, Field(max_length=64, min_length=1)] | None = None


class PaimonConnectionSpec(Spec):
    catalog: PaimonConnectionCatalog | None = None
    credentials_secret_ref: SecretRef = Field(
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    storage: PaimonConnectionStorage
    warehouse_path: Annotated[str, Field(max_length=1024, min_length=0)] | None = Field(
        default=None,
        validation_alias="warehousePath",
        serialization_alias="warehousePath",
    )

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.warehouse_path is None) == (self.catalog is None):
            raise ValueError("Set exactly one of warehouse_path or catalog")
        return self


class PaimonSelector(ControlModel):
    database: Annotated[str, Field(max_length=1024, min_length=1)]
    snapshot_id: Annotated[str, Field(pattern="^[1-9][0-9]{0,18}$")] | None = Field(
        default=None, validation_alias="snapshotId", serialization_alias="snapshotId"
    )
    table: Annotated[str, Field(max_length=1024, min_length=1)] | None = None
    tag: Annotated[str, Field(pattern="^[A-Za-z0-9_-]{1,128}$")] | None = None

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if self.tag is not None and self.snapshot_id is not None:
            raise ValueError("Specify either tag or snapshot_id")
        return self


class PostgresConnectionAuthMode(StrEnum):
    PASSWORD = "password"
    CLIENT_CERTIFICATE = "clientCertificate"


class PostgresConnectionSpec(Spec):
    auth_mode: Annotated[PostgresConnectionAuthMode, Field(strict=False)] = Field(
        validation_alias="authMode", serialization_alias="authMode"
    )
    credentials_secret_ref: SecretRef = Field(
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    database: Annotated[str, Field(pattern="^[A-Za-z_][A-Za-z0-9_.-]*$", max_length=63)]
    host: Annotated[
        str,
        Field(
            pattern="^([a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?[.])+[a-z]([-a-z0-9]{0,61}[a-z0-9])?$",
            max_length=253,
        ),
    ]
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    port: Annotated[int, Field(ge=1, le=65535)]
    role: Annotated[str, Field(pattern="^[A-Za-z_][A-Za-z0-9_.-]*$", max_length=63)]
    schemas: Annotated[
        list[Annotated[str, Field(pattern="^[A-Za-z_][A-Za-z0-9_]*$", max_length=63)]],
        Field(max_length=32, min_length=1),
    ]

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if any(
            schema.startswith("pg_") or schema == "information_schema"
            for schema in self.schemas
        ):
            raise ValueError("System schemas are unavailable")

        if self.schemas is not None and len(self.schemas) != len(set(self.schemas)):
            raise ValueError("Duplicate item in schemas")
        return self


class PostgresSelectorKind(StrEnum):
    SCHEMA = "schema"
    TABLE = "table"


class PostgresSelector(ControlModel):
    kind: Annotated[PostgresSelectorKind, Field(strict=False)]
    schema_: Annotated[
        str, Field(pattern="^[A-Za-z_][A-Za-z0-9_]*$", max_length=63)
    ] = Field(validation_alias="schema", serialization_alias="schema")
    table: (
        Annotated[str, Field(pattern="^[A-Za-z_][A-Za-z0-9_]*$", max_length=63)] | None
    ) = None

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.kind == "table") != (self.table is not None):
            raise ValueError("Only a table selector requires a table")
        return self


class RedshiftConnectionAuthMode(StrEnum):
    IAM = "iam"
    SECRETS_MANAGER = "secretsManager"


class RedshiftConnectionTargetType(StrEnum):
    CLUSTER = "cluster"
    WORKGROUP = "workgroup"


class RedshiftConnectionSpec(Spec):
    auth_mode: Annotated[RedshiftConnectionAuthMode, Field(strict=False)] = Field(
        validation_alias="authMode", serialization_alias="authMode"
    )
    database: Annotated[str, Field(pattern="^[a-z_][a-z0-9_]*$", max_length=127)]
    expected_user: Annotated[
        str, Field(pattern="^[a-zA-Z0-9_:@.+-]+$", max_length=128)
    ] = Field(validation_alias="expectedUser", serialization_alias="expectedUser")
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    region: Annotated[str, Field(pattern="^[a-z]{2}(-[a-z]+)+-[0-9]+$", max_length=64)]
    role_arn: Annotated[
        str,
        Field(
            pattern="^arn:(aws|aws-cn|aws-us-gov):iam::[0-9]{12}:role/[a-zA-Z0-9_+=,.@/-]+$",
            max_length=512,
        ),
    ] = Field(validation_alias="roleArn", serialization_alias="roleArn")
    schemas: Annotated[
        list[Annotated[str, Field(pattern="^[a-z_][a-z0-9_]*$", max_length=127)]],
        Field(max_length=32, min_length=1),
    ]
    secret_arn: (
        Annotated[
            str,
            Field(
                pattern="^arn:(aws|aws-cn|aws-us-gov):secretsmanager:[a-z0-9-]+:[0-9]{12}:secret:[A-Za-z0-9/_+=.@-]+-[a-zA-Z0-9]{6}$",
                max_length=512,
            ),
        ]
        | None
    ) = Field(
        default=None, validation_alias="secretArn", serialization_alias="secretArn"
    )
    target_name: Annotated[
        str, Field(pattern="^[a-z][a-z0-9]*(-[a-z0-9]+)*$", max_length=63)
    ] = Field(validation_alias="targetName", serialization_alias="targetName")
    target_type: Annotated[RedshiftConnectionTargetType, Field(strict=False)] = Field(
        validation_alias="targetType", serialization_alias="targetType"
    )

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.auth_mode == "secretsManager") != (self.secret_arn is not None):
            raise ValueError("Only secretsManager requires a secret ARN")
        if self.secret_arn is not None:
            _, partition, _, _, account, _ = self.role_arn.split(":", 5)
            if not self.secret_arn.startswith(
                f"arn:{partition}:secretsmanager:{self.region}:{account}:secret:"
            ):
                raise ValueError(
                    "Secret must match the role account, partition and target region"
                )

        if any(
            schema.startswith("pg_") or schema == "information_schema"
            for schema in self.schemas
        ):
            raise ValueError("System schemas are unavailable")

        if self.schemas is not None and len(self.schemas) != len(set(self.schemas)):
            raise ValueError("Duplicate item in schemas")
        return self


class RedshiftSelectorKind(StrEnum):
    SCHEMA = "schema"
    TABLE = "table"


class RedshiftSelector(ControlModel):
    kind: Annotated[RedshiftSelectorKind, Field(strict=False)]
    schema_: Annotated[str, Field(pattern="^[a-z_][a-z0-9_]*$", max_length=127)] = (
        Field(validation_alias="schema", serialization_alias="schema")
    )
    table: (
        Annotated[str, Field(pattern="^[a-z_][a-z0-9_]*$", max_length=127)] | None
    ) = None

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.kind == "table") != (self.table is not None):
            raise ValueError("Only a table selector requires a table")
        return self


class S3ConnectionSpec(Spec):
    bucket: Annotated[
        str, Field(pattern="^[a-z0-9][a-z0-9.-]*[a-z0-9]$", max_length=63, min_length=3)
    ]
    bucket_owner: Annotated[str, Field(pattern="^[0-9]{12}$")] = Field(
        validation_alias="bucketOwner", serialization_alias="bucketOwner"
    )
    credentials_secret_ref: SecretRef = Field(
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    expected_principal_arn: Annotated[str, Field(max_length=2048, min_length=20)] = (
        Field(
            validation_alias="expectedPrincipalArn",
            serialization_alias="expectedPrincipalArn",
        )
    )
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    prefix: Annotated[str, Field(max_length=1024)]
    region: Annotated[str, Field(pattern="^[a-z0-9-]+$", max_length=32, min_length=3)]


class S3SelectorKind(StrEnum):
    PREFIX = "prefix"
    OBJECT = "object"


class S3Selector(ControlModel):
    kind: Annotated[S3SelectorKind, Field(strict=False)]
    path: Annotated[str, Field(max_length=1024)]


class SnowflakeConnectionAuthMode(StrEnum):
    FEDERATION = "federation"
    TOKEN = "token"


class SnowflakeConnectionSpec(Spec):
    account_host: Annotated[
        str,
        Field(
            pattern="^([a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?[.])+snowflakecomputing[.]com$",
            max_length=253,
        ),
    ] = Field(validation_alias="accountHost", serialization_alias="accountHost")
    auth_mode: Annotated[SnowflakeConnectionAuthMode, Field(strict=False)] = Field(
        validation_alias="authMode", serialization_alias="authMode"
    )
    credentials_secret_ref: SecretRef | None = Field(
        default=None,
        validation_alias="credentialsSecretRef",
        serialization_alias="credentialsSecretRef",
    )
    database: Annotated[
        str, Field(pattern="^[A-Za-z_][A-Za-z0-9_$]{0,254}$", max_length=255)
    ]
    expected_user: Annotated[
        str, Field(pattern="^[A-Za-z_][A-Za-z0-9_$]{0,254}$", max_length=255)
    ] = Field(validation_alias="expectedUser", serialization_alias="expectedUser")
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    role: Annotated[
        str, Field(pattern="^[A-Za-z_][A-Za-z0-9_$]{0,254}$", max_length=255)
    ]
    schemas: Annotated[
        list[
            Annotated[
                str, Field(pattern="^[A-Za-z_][A-Za-z0-9_$]{0,254}$", max_length=255)
            ]
        ],
        Field(max_length=64, min_length=1),
    ]
    warehouse: Annotated[
        str, Field(pattern="^[A-Za-z_][A-Za-z0-9_$]{0,254}$", max_length=255)
    ]

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.auth_mode == "federation") != (self.credentials_secret_ref is None):
            raise ValueError(
                "Omit the secret reference for federation and supply it for other modes"
            )

        if self.schemas is not None and len(self.schemas) != len(set(self.schemas)):
            raise ValueError("Duplicate item in schemas")
        return self


class SnowflakeSelectorKind(StrEnum):
    SCHEMA = "schema"
    TABLE = "table"


class SnowflakeSelector(ControlModel):
    kind: Annotated[SnowflakeSelectorKind, Field(strict=False)]
    schema_: Annotated[
        str, Field(pattern="^[A-Za-z_][A-Za-z0-9_$]{0,254}$", max_length=255)
    ] = Field(validation_alias="schema", serialization_alias="schema")
    table: (
        Annotated[str, Field(pattern="^[A-Za-z_][A-Za-z0-9_$]{0,254}$", max_length=255)]
        | None
    ) = None

    @model_validator(mode="after")
    def _validate_options(self) -> Self:
        if (self.kind == "table") != (self.table is not None):
            raise ValueError("Only a table selector requires a table")
        return self


class SyntheticConnectionSpec(Spec):
    partitions: Annotated[int, Field(ge=1, le=100000)]
    placement_template_ref: PlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    rows_per_partition: Annotated[int, Field(ge=0, le=100000)] = Field(
        validation_alias="rowsPerPartition", serialization_alias="rowsPerPartition"
    )
    seed: Annotated[int, Field(ge=0, le=999999)]


class SyntheticSelectorDataset(StrEnum):
    EVENTS = "events"


class SyntheticSelector(ControlModel):
    dataset: Annotated[SyntheticSelectorDataset, Field(strict=False)]


ConnectionSpec = (
    AdlsConnectionSpec
    | BigQueryConnectionSpec
    | DatabricksConnectionSpec
    | GCSConnectionSpec
    | GitHubConnectionSpec
    | IcebergConnectionSpec
    | PaimonConnectionSpec
    | PostgresConnectionSpec
    | RedshiftConnectionSpec
    | S3ConnectionSpec
    | SnowflakeConnectionSpec
    | SyntheticConnectionSpec
)
SelectorConfig = (
    AdlsSelector
    | BigQuerySelector
    | DatabricksSelector
    | GCSSelector
    | GitHubSelector
    | IcebergSelector
    | PaimonSelector
    | PostgresSelector
    | RedshiftSelector
    | S3Selector
    | SnowflakeSelector
    | SyntheticSelector
)


class SourceSelector(ControlModel):
    """A versioned selector with a typed connector-specific configuration."""

    schema_version: Literal["v1"] = Field(
        validation_alias="schemaVersion", serialization_alias="schemaVersion"
    )
    config: SelectorConfig

    @model_validator(mode="before")
    @classmethod
    def _require_config_model(cls, value):
        if isinstance(value, dict) and isinstance(value.get("config"), dict):
            raise ValueError("Construct a connector-specific selector model")
        return value


_PROVIDERS = {
    "AdlsConnection": (
        "azure.sources.prokrust.ai/v1beta1",
        "v1",
        AdlsConnectionSpec,
        AdlsSelector,
    ),
    "BigQueryConnection": (
        "google.sources.prokrust.ai/v1beta1",
        "v1",
        BigQueryConnectionSpec,
        BigQuerySelector,
    ),
    "DatabricksConnection": (
        "sources.prokrust.ai/v1beta1",
        "v1",
        DatabricksConnectionSpec,
        DatabricksSelector,
    ),
    "GCSConnection": (
        "google.sources.prokrust.ai/v1beta1",
        "v1",
        GCSConnectionSpec,
        GCSSelector,
    ),
    "GitHubConnection": (
        "sources.prokrust.ai/v1beta1",
        "v1",
        GitHubConnectionSpec,
        GitHubSelector,
    ),
    "IcebergConnection": (
        "apache.sources.prokrust.ai/v1beta1",
        "v1",
        IcebergConnectionSpec,
        IcebergSelector,
    ),
    "PaimonConnection": (
        "apache.sources.prokrust.ai/v1beta1",
        "v1",
        PaimonConnectionSpec,
        PaimonSelector,
    ),
    "PostgresConnection": (
        "sources.prokrust.ai/v1beta1",
        "v1",
        PostgresConnectionSpec,
        PostgresSelector,
    ),
    "RedshiftConnection": (
        "aws.sources.prokrust.ai/v1beta1",
        "v1",
        RedshiftConnectionSpec,
        RedshiftSelector,
    ),
    "S3Connection": (
        "aws.sources.prokrust.ai/v1beta1",
        "v1",
        S3ConnectionSpec,
        S3Selector,
    ),
    "SnowflakeConnection": (
        "sources.prokrust.ai/v1beta1",
        "v1",
        SnowflakeConnectionSpec,
        SnowflakeSelector,
    ),
    "SyntheticConnection": (
        "sources.prokrust.ai/v1beta1",
        "v1",
        SyntheticConnectionSpec,
        SyntheticSelector,
    ),
}


def _provider(api_version: str, kind: str):
    if kind not in _PROVIDERS or _PROVIDERS[kind][0] != api_version:
        raise ValueError("Unsupported connection API version and kind")
    _, version, spec, selector = _PROVIDERS[kind]
    return version, spec, selector


class RetryResources(ControlModel):
    limits: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = None
    requests: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = None
    _nullable = frozenset(["limits"])


class ArtifactStoreBallistaAuthBackend(StrEnum):
    S3 = "S3"
    GCS = "GCS"


class ResourceRef(ControlModel):
    name: Annotated[str, Field(max_length=253)]


class ArtifactStoreBallistaAuthGcsFederation(ControlModel):
    audience: Annotated[str, Field(max_length=16384)]
    config_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="configKey", serialization_alias="configKey"
    )
    config_map_ref: ResourceRef = Field(
        validation_alias="configMapRef", serialization_alias="configMapRef"
    )


class ArtifactStoreBallistaAuthGcs(ControlModel):
    federation: ArtifactStoreBallistaAuthGcsFederation | None = None
    _nullable = frozenset(["federation"])


class ArtifactStoreBallistaAuthS3SecretRef(ControlModel):
    access_key_id_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="accessKeyIdKey", serialization_alias="accessKeyIdKey"
    )
    name: Annotated[str, Field(max_length=253)]
    secret_access_key_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="secretAccessKeyKey", serialization_alias="secretAccessKeyKey"
    )
    session_token_key: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="sessionTokenKey",
        serialization_alias="sessionTokenKey",
    )
    _nullable = frozenset(["session_token_key"])


class ArtifactStoreBallistaAuthS3Type(StrEnum):
    SECRET = "Secret"
    WORKLOAD_IDENTITY = "WorkloadIdentity"


class ArtifactStoreBallistaAuthS3WorkloadIdentityProvider(StrEnum):
    IRSA = "IRSA"
    EKS_POD_IDENTITY = "EKSPodIdentity"


class ArtifactStoreBallistaAuthS3WorkloadIdentity(ControlModel):
    provider: Annotated[
        ArtifactStoreBallistaAuthS3WorkloadIdentityProvider, Field(strict=False)
    ]
    role_arn: Annotated[
        str,
        Field(
            pattern="^arn:(aws|aws-us-gov|aws-cn):iam::[0-9]{12}:role/([A-Za-z0-9+=,.@_-]+/)*[A-Za-z0-9+=,.@_-]{1,64}$",
            max_length=2048,
        ),
    ] = Field(validation_alias="roleArn", serialization_alias="roleArn")


class ArtifactStoreBallistaAuthS3(ControlModel):
    secret_ref: ArtifactStoreBallistaAuthS3SecretRef | None = Field(
        default=None, validation_alias="secretRef", serialization_alias="secretRef"
    )
    type: Annotated[ArtifactStoreBallistaAuthS3Type, Field(strict=False)]
    workload_identity: ArtifactStoreBallistaAuthS3WorkloadIdentity | None = Field(
        default=None,
        validation_alias="workloadIdentity",
        serialization_alias="workloadIdentity",
    )
    _nullable = frozenset(["secret_ref", "workload_identity"])


class ArtifactStoreBallistaAuth(ControlModel):
    backend: Annotated[ArtifactStoreBallistaAuthBackend, Field(strict=False)]
    gcs: ArtifactStoreBallistaAuthGcs | None = None
    s3: ArtifactStoreBallistaAuthS3 | None = None
    _nullable = frozenset(["gcs", "s3"])


class ArtifactStoreProbePlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ResourceRequirements(ControlModel):
    limits: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = None
    requests: Annotated[
        dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
    ]
    _nullable = frozenset(["limits"])


class ArtifactStorePublication(StrEnum):
    MANIFEST_LAST = "ManifestLast"


class ArtifactStoreRetentionPolicy(StrEnum):
    RETAIN = "Retain"


class ArtifactStoreStorageBackend(StrEnum):
    S3 = "S3"
    GCS = "GCS"


class ArtifactStoreStorageGcsAuthFederation(ControlModel):
    audience: Annotated[str, Field(max_length=16384)]
    config_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="configKey", serialization_alias="configKey"
    )
    config_map_ref: ResourceRef = Field(
        validation_alias="configMapRef", serialization_alias="configMapRef"
    )


class ArtifactStoreStorageGcsAuth(ControlModel):
    federation: ArtifactStoreStorageGcsAuthFederation | None = None
    _nullable = frozenset(["federation"])


class ArtifactStoreStorageGcs(ControlModel):
    auth: ArtifactStoreStorageGcsAuth | None = None
    bucket: Annotated[str, Field(max_length=16384)]
    prefix: Annotated[str, Field(max_length=16384)]
    probe_resources: ResourceRequirements | None = Field(
        default=None,
        validation_alias="probeResources",
        serialization_alias="probeResources",
    )
    service_account_name: Annotated[str, Field(max_length=253)] | None = Field(
        default=None,
        validation_alias="serviceAccountName",
        serialization_alias="serviceAccountName",
    )
    _nullable = frozenset(["probe_resources", "service_account_name"])


class ArtifactStoreStorageS3AuthSecretRef(ControlModel):
    access_key_id_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="accessKeyIdKey", serialization_alias="accessKeyIdKey"
    )
    name: Annotated[str, Field(max_length=253)]
    secret_access_key_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="secretAccessKeyKey", serialization_alias="secretAccessKeyKey"
    )
    session_token_key: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="sessionTokenKey",
        serialization_alias="sessionTokenKey",
    )
    _nullable = frozenset(["session_token_key"])


class ArtifactStoreStorageS3AuthType(StrEnum):
    SECRET = "Secret"
    WORKLOAD_IDENTITY = "WorkloadIdentity"


class ArtifactStoreStorageS3AuthWorkloadIdentityProvider(StrEnum):
    IRSA = "IRSA"
    EKS_POD_IDENTITY = "EKSPodIdentity"


class ArtifactStoreStorageS3AuthWorkloadIdentity(ControlModel):
    provider: Annotated[
        ArtifactStoreStorageS3AuthWorkloadIdentityProvider, Field(strict=False)
    ]
    role_arn: Annotated[
        str,
        Field(
            pattern="^arn:(aws|aws-us-gov|aws-cn):iam::[0-9]{12}:role/([A-Za-z0-9+=,.@_-]+/)*[A-Za-z0-9+=,.@_-]{1,64}$",
            max_length=2048,
        ),
    ] = Field(validation_alias="roleArn", serialization_alias="roleArn")


class ArtifactStoreStorageS3Auth(ControlModel):
    secret_ref: ArtifactStoreStorageS3AuthSecretRef | None = Field(
        default=None, validation_alias="secretRef", serialization_alias="secretRef"
    )
    type: Annotated[ArtifactStoreStorageS3AuthType, Field(strict=False)]
    workload_identity: ArtifactStoreStorageS3AuthWorkloadIdentity | None = Field(
        default=None,
        validation_alias="workloadIdentity",
        serialization_alias="workloadIdentity",
    )
    _nullable = frozenset(["secret_ref", "workload_identity"])


class ArtifactStoreStorageS3Tls(ControlModel):
    ca_bundle_secret_ref: ResourceRef | None = Field(
        default=None,
        validation_alias="caBundleSecretRef",
        serialization_alias="caBundleSecretRef",
    )
    verify: bool
    _nullable = frozenset(["ca_bundle_secret_ref"])


class ArtifactStoreStorageS3(ControlModel):
    auth: ArtifactStoreStorageS3Auth
    bucket: Annotated[str, Field(max_length=16384)]
    endpoint: Annotated[str, Field(max_length=16384)] | None = None
    force_path_style: bool = Field(
        validation_alias="forcePathStyle", serialization_alias="forcePathStyle"
    )
    prefix: Annotated[str, Field(max_length=16384)]
    probe_resources: ResourceRequirements | None = Field(
        default=None,
        validation_alias="probeResources",
        serialization_alias="probeResources",
    )
    region: Annotated[str, Field(max_length=16384)]
    service_account_name: Annotated[str, Field(max_length=253)] | None = Field(
        default=None,
        validation_alias="serviceAccountName",
        serialization_alias="serviceAccountName",
    )
    tls: ArtifactStoreStorageS3Tls
    _nullable = frozenset(["endpoint", "probe_resources", "service_account_name"])


class ArtifactStoreStorage(ControlModel):
    backend: Annotated[ArtifactStoreStorageBackend, Field(strict=False)]
    gcs: ArtifactStoreStorageGcs | None = None
    s3: ArtifactStoreStorageS3 | None = None
    _nullable = frozenset(["gcs", "s3"])


class ArtifactStoreSpec(Spec):
    ballista_auth: ArtifactStoreBallistaAuth | None = Field(
        default=None,
        validation_alias="ballistaAuth",
        serialization_alias="ballistaAuth",
    )
    probe_placement_template_ref: ArtifactStoreProbePlacementTemplateRef | None = Field(
        default=None,
        validation_alias="probePlacementTemplateRef",
        serialization_alias="probePlacementTemplateRef",
    )
    probe_resources: ResourceRequirements | None = Field(
        default=None,
        validation_alias="probeResources",
        serialization_alias="probeResources",
    )
    publication: Annotated[ArtifactStorePublication, Field(strict=False)]
    retention_policy: Annotated[ArtifactStoreRetentionPolicy, Field(strict=False)] = (
        Field(validation_alias="retentionPolicy", serialization_alias="retentionPolicy")
    )
    storage: ArtifactStoreStorage
    _nullable = frozenset(
        ["ballista_auth", "probe_placement_template_ref", "probe_resources"]
    )


class BallistaClusterCapacityMode(StrEnum):
    ALWAYS_ON = "AlwaysOn"
    ON_DEMAND = "OnDemand"


class BallistaClusterCapacity(ControlModel):
    idle_timeout_seconds: Annotated[int, Field(ge=0.0, le=4294967295)] | None = Field(
        default=None,
        validation_alias="idleTimeoutSeconds",
        serialization_alias="idleTimeoutSeconds",
    )
    mode: Annotated[BallistaClusterCapacityMode, Field(strict=False)] | None = None


class BallistaClusterExecutor(ControlModel):
    memory_pool: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="memoryPool", serialization_alias="memoryPool"
    )
    resources: ResourceRequirements
    vcores: Annotated[int, Field(ge=-2147483648, le=2147483647)]


class BallistaClusterExecutorPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class BallistaClusterProbePlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class BallistaClusterSchedulerPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class BallistaClusterSpec(Spec):
    artifact_store_ref: ResourceRef = Field(
        validation_alias="artifactStoreRef", serialization_alias="artifactStoreRef"
    )
    capacity: BallistaClusterCapacity | None = None
    executor: BallistaClusterExecutor
    executor_image: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="executorImage", serialization_alias="executorImage"
    )
    executor_placement_template_ref: (
        BallistaClusterExecutorPlacementTemplateRef | None
    ) = Field(
        default=None,
        validation_alias="executorPlacementTemplateRef",
        serialization_alias="executorPlacementTemplateRef",
    )
    executor_replicas: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="executorReplicas", serialization_alias="executorReplicas"
    )
    max_concurrent_producers: Annotated[int, Field(ge=-2147483648, le=2147483647)] = (
        Field(
            validation_alias="maxConcurrentProducers",
            serialization_alias="maxConcurrentProducers",
        )
    )
    probe_placement_template_ref: BallistaClusterProbePlacementTemplateRef | None = (
        Field(
            default=None,
            validation_alias="probePlacementTemplateRef",
            serialization_alias="probePlacementTemplateRef",
        )
    )
    probe_resources: ResourceRequirements | None = Field(
        default=None,
        validation_alias="probeResources",
        serialization_alias="probeResources",
    )
    release: Annotated[str, Field(max_length=16384)]
    scheduler_image: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="schedulerImage", serialization_alias="schedulerImage"
    )
    scheduler_placement_template_ref: (
        BallistaClusterSchedulerPlacementTemplateRef | None
    ) = Field(
        default=None,
        validation_alias="schedulerPlacementTemplateRef",
        serialization_alias="schedulerPlacementTemplateRef",
    )
    scheduler_resources: ResourceRequirements | None = Field(
        default=None,
        validation_alias="schedulerResources",
        serialization_alias="schedulerResources",
    )
    target_partitions: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="targetPartitions", serialization_alias="targetPartitions"
    )
    _nullable = frozenset(
        [
            "capacity",
            "executor_placement_template_ref",
            "probe_placement_template_ref",
            "probe_resources",
            "scheduler_placement_template_ref",
            "scheduler_resources",
        ]
    )


class GraphSnapshotDataGraphRef(ControlModel):
    generation: Annotated[int, Field(ge=-9223372036854775808, le=9223372036854775807)]
    name: Annotated[str, Field(max_length=253)]
    semantic_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(validation_alias="semanticDigest", serialization_alias="semanticDigest")
    uid: Annotated[str, Field(max_length=128)]


class GraphSnapshotDataTableSnapshot(ControlModel):
    artifact_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(validation_alias="artifactDigest", serialization_alias="artifactDigest")
    data_identity: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(validation_alias="dataIdentity", serialization_alias="dataIdentity")
    name: Annotated[str, Field(max_length=253)]
    uid: Annotated[str, Field(max_length=128)]


class GraphSnapshotData(ControlModel):
    expected_graph_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(
        validation_alias="expectedGraphDigest",
        serialization_alias="expectedGraphDigest",
    )
    format_version: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="formatVersion", serialization_alias="formatVersion"
    )
    graph_ref: GraphSnapshotDataGraphRef = Field(
        validation_alias="graphRef", serialization_alias="graphRef"
    )
    sampler_version: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="samplerVersion", serialization_alias="samplerVersion"
    )
    table_snapshots: Annotated[
        dict[str, GraphSnapshotDataTableSnapshot], Field(max_length=1024)
    ] = Field(validation_alias="tableSnapshots", serialization_alias="tableSnapshots")


class GraphSnapshotSpec(Spec):
    data: GraphSnapshotData


class GraphRelationDestination(ControlModel):
    column: Annotated[str, Field(max_length=16384)]
    table: Annotated[str, Field(max_length=16384)]


class GraphRelationMissingDestination(StrEnum):
    WARNING = "Warning"
    ERROR = "Error"


class GraphRelationSource(ControlModel):
    column: Annotated[str, Field(max_length=16384)]
    table: Annotated[str, Field(max_length=16384)]


class GraphRelation(ControlModel):
    destination: GraphRelationDestination
    missing_destination: Annotated[
        GraphRelationMissingDestination, Field(strict=False)
    ] = Field(
        validation_alias="missingDestination", serialization_alias="missingDestination"
    )
    name: Annotated[str, Field(max_length=253)]
    source: GraphRelationSource


class GraphTable(ControlModel):
    table_ref: ResourceRef = Field(
        validation_alias="tableRef", serialization_alias="tableRef"
    )


class GraphSpec(Spec):
    relations: Annotated[list[GraphRelation], Field(max_length=256)]
    tables: Annotated[dict[str, GraphTable], Field(max_length=1024)]


class InferenceEndpointDeploymentMode(StrEnum):
    STANDARD = "Standard"


class InferenceEndpointGraphSnapshotSourceExpectedOutput(ControlModel):
    artifact_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="artifactDigest",
        serialization_alias="artifactDigest",
    )
    data_identity: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="dataIdentity",
        serialization_alias="dataIdentity",
    )
    uid: Annotated[str, Field(max_length=128, min_length=1)] | None = None
    _nullable = frozenset(["artifact_digest", "data_identity", "uid"])


class InferenceEndpointGraphSnapshotSourceExpected(ControlModel):
    output: InferenceEndpointGraphSnapshotSourceExpectedOutput | None = None
    producer_uid: Annotated[str, Field(max_length=128, min_length=1)] | None = Field(
        default=None, validation_alias="producerUid", serialization_alias="producerUid"
    )
    _nullable = frozenset(["output", "producer_uid"])


class InferenceEndpointGraphSnapshotSourceKind(StrEnum):
    SNAPSHOT_PREPARATION = "SnapshotPreparation"
    GRAPH_SNAPSHOT = "GraphSnapshot"


class InferenceEndpointGraphSnapshotSource(ControlModel):
    expected: InferenceEndpointGraphSnapshotSourceExpected | None = None
    kind: Annotated[InferenceEndpointGraphSnapshotSourceKind, Field(strict=False)]
    name: Annotated[str, Field(max_length=253, min_length=1)]
    _nullable = frozenset(["expected"])


class InferenceEndpointModelSourceExpectedOutput(ControlModel):
    artifact_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="artifactDigest",
        serialization_alias="artifactDigest",
    )
    uid: Annotated[str, Field(max_length=128, min_length=1)] | None = None
    _nullable = frozenset(["artifact_digest", "uid"])


class InferenceEndpointModelSourceExpected(ControlModel):
    output: InferenceEndpointModelSourceExpectedOutput | None = None
    producer_uid: Annotated[str, Field(max_length=128, min_length=1)] | None = Field(
        default=None, validation_alias="producerUid", serialization_alias="producerUid"
    )
    _nullable = frozenset(["output", "producer_uid"])


class InferenceEndpointModelSourceKind(StrEnum):
    TRAINING_STUDY = "TrainingStudy"
    TRAINING_RUN = "TrainingRun"
    MODEL = "Model"


class InferenceEndpointModelSource(ControlModel):
    expected: InferenceEndpointModelSourceExpected | None = None
    kind: Annotated[InferenceEndpointModelSourceKind, Field(strict=False)]
    name: Annotated[str, Field(max_length=253, min_length=1)]
    _nullable = frozenset(["expected"])


class InferenceEndpointPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class InferenceEndpointReplicas(ControlModel):
    max: Annotated[int, Field(ge=-2147483648, le=2147483647)]
    min: Annotated[int, Field(ge=-2147483648, le=2147483647)]


class InferenceEndpointRequestContextTable(ControlModel):
    alias: Annotated[str, Field(pattern="^[a-z0-9_-]+$", max_length=63, min_length=1)]
    max_rows: Annotated[int, Field(ge=1.0, le=1024.0)] = Field(
        validation_alias="maxRows", serialization_alias="maxRows"
    )


class InferenceEndpointRequestContext(ControlModel):
    exclude_context_candidates: bool | None = Field(
        default=None,
        validation_alias="excludeContextCandidates",
        serialization_alias="excludeContextCandidates",
    )
    max_bytes: Annotated[int, Field(ge=1.0, le=1048576.0)] = Field(
        validation_alias="maxBytes", serialization_alias="maxBytes"
    )
    max_staleness_seconds: Annotated[int, Field(ge=0.0, le=2592000.0)] | None = Field(
        default=None,
        validation_alias="maxStalenessSeconds",
        serialization_alias="maxStalenessSeconds",
    )
    tables: Annotated[
        list[InferenceEndpointRequestContextTable], Field(max_length=16, min_length=1)
    ]
    _nullable = frozenset(["exclude_context_candidates", "max_staleness_seconds"])


class InferenceEndpointSpec(Spec):
    deployment_mode: Annotated[InferenceEndpointDeploymentMode, Field(strict=False)] = (
        Field(validation_alias="deploymentMode", serialization_alias="deploymentMode")
    )
    graph_snapshot_source: InferenceEndpointGraphSnapshotSource = Field(
        validation_alias="graphSnapshotSource",
        serialization_alias="graphSnapshotSource",
    )
    max_batch_size: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxBatchSize", serialization_alias="maxBatchSize"
    )
    model_source: InferenceEndpointModelSource = Field(
        validation_alias="modelSource", serialization_alias="modelSource"
    )
    placement_template_ref: InferenceEndpointPlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    replicas: InferenceEndpointReplicas
    request_context: InferenceEndpointRequestContext | None = Field(
        default=None,
        validation_alias="requestContext",
        serialization_alias="requestContext",
    )
    resources: ResourceRequirements
    timeout_seconds: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="timeoutSeconds", serialization_alias="timeoutSeconds"
    )
    _nullable = frozenset(["placement_template_ref", "request_context"])


class ModelArtifact(ControlModel):
    digest: Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)]
    media_type: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="mediaType", serialization_alias="mediaType"
    )
    size_bytes: Annotated[
        int, Field(ge=-9223372036854775808, le=9223372036854775807)
    ] = Field(validation_alias="sizeBytes", serialization_alias="sizeBytes")
    uri: Annotated[str, Field(max_length=2048)]


class ModelTask(StrEnum):
    REGRESSION = "Regression"
    BINARY_CLASSIFICATION = "BinaryClassification"
    MULTICLASS_CLASSIFICATION = "MulticlassClassification"
    MULTILABEL_CLASSIFICATION = "MultilabelClassification"
    CATEGORY_RANKING = "CategoryRanking"
    STATIC_LINK_PREDICTION = "StaticLinkPrediction"
    TEMPORAL_LINK_PREDICTION = "TemporalLinkPrediction"
    FORECAST = "Forecast"


class ModelTrainingRunRef(ControlModel):
    name: Annotated[str, Field(max_length=253)]
    uid: Annotated[str, Field(max_length=128)]


class ModelSpec(Spec):
    artifact: ModelArtifact
    format_version: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="formatVersion", serialization_alias="formatVersion"
    )
    graph_snapshot_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(
        validation_alias="graphSnapshotDigest",
        serialization_alias="graphSnapshotDigest",
    )
    query_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(validation_alias="queryDigest", serialization_alias="queryDigest")
    task: Annotated[ModelTask, Field(strict=False)]
    training_input_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(
        validation_alias="trainingInputDigest",
        serialization_alias="trainingInputDigest",
    )
    training_result_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(
        validation_alias="trainingResultDigest",
        serialization_alias="trainingResultDigest",
    )
    training_run_ref: ModelTrainingRunRef = Field(
        validation_alias="trainingRunRef", serialization_alias="trainingRunRef"
    )


class PredictionQuerySpec(Spec):
    graph_ref: ResourceRef = Field(
        validation_alias="graphRef", serialization_alias="graphRef"
    )
    pql: Annotated[str, Field(max_length=16384)]


class PredictionRunExpertOverrides(ControlModel):
    discovery: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    repeat: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    seasonality: Annotated[float, Field(ge=0.0, le=1.0)] | None = None


class PredictionRunGraphSnapshotSourceExpectedOutput(ControlModel):
    artifact_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="artifactDigest",
        serialization_alias="artifactDigest",
    )
    data_identity: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="dataIdentity",
        serialization_alias="dataIdentity",
    )
    uid: Annotated[str, Field(max_length=128, min_length=1)] | None = None
    _nullable = frozenset(["artifact_digest", "data_identity", "uid"])


class PredictionRunGraphSnapshotSourceExpected(ControlModel):
    output: PredictionRunGraphSnapshotSourceExpectedOutput | None = None
    producer_uid: Annotated[str, Field(max_length=128, min_length=1)] | None = Field(
        default=None, validation_alias="producerUid", serialization_alias="producerUid"
    )
    _nullable = frozenset(["output", "producer_uid"])


class PredictionRunGraphSnapshotSourceKind(StrEnum):
    SNAPSHOT_PREPARATION = "SnapshotPreparation"
    GRAPH_SNAPSHOT = "GraphSnapshot"


class PredictionRunGraphSnapshotSource(ControlModel):
    expected: PredictionRunGraphSnapshotSourceExpected | None = None
    kind: Annotated[PredictionRunGraphSnapshotSourceKind, Field(strict=False)]
    name: Annotated[str, Field(max_length=253, min_length=1)]
    _nullable = frozenset(["expected"])


class PredictionRunMaterializationPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class PredictionRunModelSourceExpectedOutput(ControlModel):
    artifact_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="artifactDigest",
        serialization_alias="artifactDigest",
    )
    uid: Annotated[str, Field(max_length=128, min_length=1)] | None = None
    _nullable = frozenset(["artifact_digest", "uid"])


class PredictionRunModelSourceExpected(ControlModel):
    output: PredictionRunModelSourceExpectedOutput | None = None
    producer_uid: Annotated[str, Field(max_length=128, min_length=1)] | None = Field(
        default=None, validation_alias="producerUid", serialization_alias="producerUid"
    )
    _nullable = frozenset(["output", "producer_uid"])


class PredictionRunModelSourceKind(StrEnum):
    TRAINING_STUDY = "TrainingStudy"
    TRAINING_RUN = "TrainingRun"
    MODEL = "Model"


class PredictionRunModelSource(ControlModel):
    expected: PredictionRunModelSourceExpected | None = None
    kind: Annotated[PredictionRunModelSourceKind, Field(strict=False)]
    name: Annotated[str, Field(max_length=253, min_length=1)]
    _nullable = frozenset(["expected"])


class PredictionRunOutputDestinationConnectionRef(ControlModel):
    api_version: Annotated[str, Field(max_length=253, min_length=1)] = Field(
        validation_alias="apiVersion", serialization_alias="apiVersion"
    )
    kind: Annotated[str, Field(max_length=63, min_length=1)]
    name: Annotated[str, Field(max_length=253, min_length=1)]


class PredictionRunOutputDestinationStagingConnectionRef(ControlModel):
    api_version: Annotated[str, Field(max_length=253, min_length=1)] = Field(
        validation_alias="apiVersion", serialization_alias="apiVersion"
    )
    kind: Annotated[str, Field(max_length=63, min_length=1)]
    name: Annotated[str, Field(max_length=253, min_length=1)]


class PredictionRunOutputDestinationType(StrEnum):
    S3 = "S3"
    GCS = "GCS"
    BIG_QUERY = "BigQuery"


class PredictionRunOutputDestinationWriteMode(StrEnum):
    WRITE_IF_EMPTY = "WriteIfEmpty"
    APPEND = "Append"
    OVERWRITE = "Overwrite"


class PredictionRunOutputDestination(ControlModel):
    connection_ref: PredictionRunOutputDestinationConnectionRef = Field(
        validation_alias="connectionRef", serialization_alias="connectionRef"
    )
    dataset: Annotated[str, Field(max_length=16384)] | None = None
    prefix: Annotated[str, Field(max_length=16384)] | None = None
    staging_connection_ref: (
        PredictionRunOutputDestinationStagingConnectionRef | None
    ) = Field(
        default=None,
        validation_alias="stagingConnectionRef",
        serialization_alias="stagingConnectionRef",
    )
    table: Annotated[str, Field(max_length=16384)] | None = None
    type: Annotated[PredictionRunOutputDestinationType, Field(strict=False)]
    write_mode: (
        Annotated[PredictionRunOutputDestinationWriteMode, Field(strict=False)] | None
    ) = Field(
        default=None, validation_alias="writeMode", serialization_alias="writeMode"
    )
    _nullable = frozenset(
        ["dataset", "prefix", "staging_connection_ref", "table", "write_mode"]
    )


class PredictionRunOutputFormat(StrEnum):
    PARQUET = "Parquet"
    CSV = "Csv"
    TSV = "Tsv"


class PredictionRunOutput(ControlModel):
    destination: PredictionRunOutputDestination | None = None
    format: Annotated[PredictionRunOutputFormat, Field(strict=False)]
    partition_count: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="partitionCount", serialization_alias="partitionCount"
    )
    _nullable = frozenset(["destination"])


class PredictionRunPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class PredictionRunPopulation(StrEnum):
    GENERATED_MISSING = "GeneratedMissing"
    ALL_ELIGIBLE = "AllEligible"


class PredictionRunSpec(Spec):
    anchor_time: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None, validation_alias="anchorTime", serialization_alias="anchorTime"
    )
    expert_overrides: PredictionRunExpertOverrides | None = Field(
        default=None,
        validation_alias="expertOverrides",
        serialization_alias="expertOverrides",
    )
    graph_snapshot_source: PredictionRunGraphSnapshotSource = Field(
        validation_alias="graphSnapshotSource",
        serialization_alias="graphSnapshotSource",
    )
    materialization_placement_template_ref: (
        PredictionRunMaterializationPlacementTemplateRef | None
    ) = Field(
        default=None,
        validation_alias="materializationPlacementTemplateRef",
        serialization_alias="materializationPlacementTemplateRef",
    )
    model_source: PredictionRunModelSource = Field(
        validation_alias="modelSource", serialization_alias="modelSource"
    )
    output: PredictionRunOutput
    placement_template_ref: PredictionRunPlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    population: Annotated[PredictionRunPopulation, Field(strict=False)] | None = None
    predictor_resources: ResourceRequirements | None = Field(
        default=None,
        validation_alias="predictorResources",
        serialization_alias="predictorResources",
    )
    query_ref: ResourceRef | None = Field(
        default=None, validation_alias="queryRef", serialization_alias="queryRef"
    )
    resources: ResourceRequirements
    _nullable = frozenset(
        [
            "anchor_time",
            "materialization_placement_template_ref",
            "placement_template_ref",
            "population",
            "predictor_resources",
            "query_ref",
        ]
    )


class ProkrustPolicyAdmissionGraphShards(ControlModel):
    arrow_buffer_bytes_max: Annotated[
        int, Field(ge=-9223372036854775808, le=9223372036854775807)
    ] = Field(
        validation_alias="arrowBufferBytesMax",
        serialization_alias="arrowBufferBytesMax",
    )
    destination_nodes_max: Annotated[
        int, Field(ge=-9223372036854775808, le=9223372036854775807)
    ] = Field(
        validation_alias="destinationNodesMax",
        serialization_alias="destinationNodesMax",
    )
    edges_max: Annotated[
        int, Field(ge=-9223372036854775808, le=9223372036854775807)
    ] = Field(validation_alias="edgesMax", serialization_alias="edgesMax")
    node_rows_max: Annotated[
        int, Field(ge=-9223372036854775808, le=9223372036854775807)
    ] = Field(validation_alias="nodeRowsMax", serialization_alias="nodeRowsMax")
    object_bytes_max: Annotated[
        int, Field(ge=-9223372036854775808, le=9223372036854775807)
    ] = Field(validation_alias="objectBytesMax", serialization_alias="objectBytesMax")


class ProkrustPolicyAdmissionGraph(ControlModel):
    edges_max: Annotated[
        int, Field(ge=-9223372036854775808, le=9223372036854775807)
    ] = Field(validation_alias="edgesMax", serialization_alias="edgesMax")
    nodes_max: Annotated[
        int, Field(ge=-9223372036854775808, le=9223372036854775807)
    ] = Field(validation_alias="nodesMax", serialization_alias="nodesMax")
    shards: ProkrustPolicyAdmissionGraphShards


class ProkrustPolicyAdmissionPrediction(ControlModel):
    output_partitions_max: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="outputPartitionsMax",
        serialization_alias="outputPartitionsMax",
    )
    output_partitions_min: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="outputPartitionsMin",
        serialization_alias="outputPartitionsMin",
    )


class ProkrustPolicyAdmissionServing(ControlModel):
    max_batch_size: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxBatchSize", serialization_alias="maxBatchSize"
    )
    max_replicas: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxReplicas", serialization_alias="maxReplicas"
    )
    max_timeout_seconds: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxTimeoutSeconds", serialization_alias="maxTimeoutSeconds"
    )
    min_replicas: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="minReplicas", serialization_alias="minReplicas"
    )


class ProkrustPolicyAdmissionTrainingModel(ControlModel):
    batch_size_max: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="batchSizeMax", serialization_alias="batchSizeMax"
    )
    batch_size_min: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="batchSizeMin", serialization_alias="batchSizeMin"
    )
    dropout_max_exclusive: float = Field(
        validation_alias="dropoutMaxExclusive",
        serialization_alias="dropoutMaxExclusive",
    )
    dropout_min: float = Field(
        validation_alias="dropoutMin", serialization_alias="dropoutMin"
    )
    early_stopping_patience_max: Annotated[
        int, Field(ge=-2147483648, le=2147483647)
    ] = Field(
        validation_alias="earlyStoppingPatienceMax",
        serialization_alias="earlyStoppingPatienceMax",
    )
    early_stopping_patience_min: Annotated[
        int, Field(ge=-2147483648, le=2147483647)
    ] = Field(
        validation_alias="earlyStoppingPatienceMin",
        serialization_alias="earlyStoppingPatienceMin",
    )
    fanout_per_layer_max: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="fanoutPerLayerMax", serialization_alias="fanoutPerLayerMax"
    )
    fanout_per_layer_min: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="fanoutPerLayerMin", serialization_alias="fanoutPerLayerMin"
    )
    hidden_dimension_max: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="hiddenDimensionMax", serialization_alias="hiddenDimensionMax"
    )
    hidden_dimension_min: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="hiddenDimensionMin", serialization_alias="hiddenDimensionMin"
    )
    layers_max: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="layersMax", serialization_alias="layersMax"
    )
    layers_min: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="layersMin", serialization_alias="layersMin"
    )
    learning_rate_max: float = Field(
        validation_alias="learningRateMax", serialization_alias="learningRateMax"
    )
    learning_rate_min_exclusive: float = Field(
        validation_alias="learningRateMinExclusive",
        serialization_alias="learningRateMinExclusive",
    )
    max_epochs_max: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxEpochsMax", serialization_alias="maxEpochsMax"
    )
    max_epochs_min: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxEpochsMin", serialization_alias="maxEpochsMin"
    )


class ProkrustPolicyAdmissionTraining(ControlModel):
    max_null_label_ratio: float = Field(
        validation_alias="maxNullLabelRatio", serialization_alias="maxNullLabelRatio"
    )
    model: ProkrustPolicyAdmissionTrainingModel


class ProkrustPolicyAdmission(ControlModel):
    graph: ProkrustPolicyAdmissionGraph
    prediction: ProkrustPolicyAdmissionPrediction
    serving: ProkrustPolicyAdmissionServing
    training: ProkrustPolicyAdmissionTraining


class ProkrustPolicyAuthorizationConnectionProfile(StrEnum):
    SEAWEEDFS = "seaweedfs"
    AWS = "aws"
    GCP_S3_COMPATIBLE = "gcp-s3-compatible"


class ProkrustPolicyAuthorizationConnectionsCatalogRuleBearerSecretRef(ControlModel):
    key: Annotated[str, Field(max_length=16384)]
    name: Annotated[str, Field(max_length=253)]


class ProkrustPolicyAuthorizationConnectionsCatalogRuleEndpoint(ControlModel):
    allow_redirects: bool = Field(
        validation_alias="allowRedirects", serialization_alias="allowRedirects"
    )
    allowed_resolved_cidrs: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(
        validation_alias="allowedResolvedCidrs",
        serialization_alias="allowedResolvedCidrs",
    )
    deny_cidrs: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(validation_alias="denyCidrs", serialization_alias="denyCidrs")
    origin: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyAuthorizationConnectionsCatalogRule(ControlModel):
    allowed_namespaces: Annotated[
        list[
            Annotated[
                list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
            ]
        ],
        Field(max_length=256),
    ] = Field(
        validation_alias="allowedNamespaces", serialization_alias="allowedNamespaces"
    )
    allowed_tables: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="allowedTables",
        serialization_alias="allowedTables",
    )
    bearer_secret_refs: (
        Annotated[
            list[ProkrustPolicyAuthorizationConnectionsCatalogRuleBearerSecretRef],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="bearerSecretRefs",
        serialization_alias="bearerSecretRefs",
    )
    connection_name: Annotated[str, Field(max_length=253)] = Field(
        validation_alias="connectionName", serialization_alias="connectionName"
    )
    endpoint: ProkrustPolicyAuthorizationConnectionsCatalogRuleEndpoint
    service_accounts: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="serviceAccounts",
        serialization_alias="serviceAccounts",
    )


class ProkrustPolicyAuthorizationConnectionsGcpRuleBigQueryWriteMode(StrEnum):
    WRITE_IF_EMPTY = "WriteIfEmpty"
    APPEND = "Append"
    OVERWRITE = "Overwrite"


class ProkrustPolicyAuthorizationConnectionsGcpRuleConnectionKind(StrEnum):
    S3_CONNECTION = "S3Connection"
    GCS_CONNECTION = "GCSConnection"
    BIG_QUERY_CONNECTION = "BigQueryConnection"


class ProkrustPolicyAuthorizationConnectionsGcpRulePurpose(StrEnum):
    SOURCE = "Source"
    ARTIFACT = "Artifact"
    DESTINATION = "Destination"


class ProkrustPolicyAuthorizationConnectionsGcpRule(ControlModel):
    allowed_prefixes: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="allowedPrefixes",
        serialization_alias="allowedPrefixes",
    )
    big_query_write_modes: (
        Annotated[
            list[
                Annotated[
                    ProkrustPolicyAuthorizationConnectionsGcpRuleBigQueryWriteMode,
                    Field(strict=False),
                ]
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="bigQueryWriteModes",
        serialization_alias="bigQueryWriteModes",
    )
    bucket: Annotated[str, Field(max_length=16384)] | None = None
    connection_kind: Annotated[
        ProkrustPolicyAuthorizationConnectionsGcpRuleConnectionKind, Field(strict=False)
    ] = Field(validation_alias="connectionKind", serialization_alias="connectionKind")
    connection_name: Annotated[str, Field(max_length=253)] = Field(
        validation_alias="connectionName", serialization_alias="connectionName"
    )
    datasets: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None
    federation_audiences: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="federationAudiences",
        serialization_alias="federationAudiences",
    )
    federation_config_maps: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="federationConfigMaps",
        serialization_alias="federationConfigMaps",
    )
    job_projects: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None, validation_alias="jobProjects", serialization_alias="jobProjects"
    )
    locations: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None
    project: Annotated[str, Field(max_length=16384)] | None = None
    purpose: Annotated[
        ProkrustPolicyAuthorizationConnectionsGcpRulePurpose, Field(strict=False)
    ]
    service_accounts: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(validation_alias="serviceAccounts", serialization_alias="serviceAccounts")
    _nullable = frozenset(["bucket", "project"])


class ProkrustPolicyAuthorizationConnectionsRuleAuthSecretRef(ControlModel):
    access_key_id_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="accessKeyIdKey", serialization_alias="accessKeyIdKey"
    )
    name: Annotated[str, Field(max_length=253)]
    secret_access_key_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="secretAccessKeyKey", serialization_alias="secretAccessKeyKey"
    )
    session_token_key: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="sessionTokenKey",
        serialization_alias="sessionTokenKey",
    )
    _nullable = frozenset(["session_token_key"])


class ProkrustPolicyAuthorizationConnectionsRuleAuthWorkloadIdentityBindingProvider(
    StrEnum
):
    IRSA = "IRSA"
    EKS_POD_IDENTITY = "EKSPodIdentity"


class ProkrustPolicyAuthorizationConnectionsRuleAuthWorkloadIdentityBinding(
    ControlModel
):
    namespace: (
        Annotated[
            str,
            Field(
                pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1
            ),
        ]
        | None
    ) = None
    provider: Annotated[
        ProkrustPolicyAuthorizationConnectionsRuleAuthWorkloadIdentityBindingProvider,
        Field(strict=False),
    ]
    role_arn: Annotated[
        str,
        Field(
            pattern="^arn:(aws|aws-us-gov|aws-cn):iam::[0-9]{12}:role/([A-Za-z0-9+=,.@_-]+/)*[A-Za-z0-9+=,.@_-]{1,64}$",
            max_length=2048,
        ),
    ] = Field(validation_alias="roleArn", serialization_alias="roleArn")
    service_account: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9.]*[a-z0-9])?$", max_length=253, min_length=1),
    ] = Field(validation_alias="serviceAccount", serialization_alias="serviceAccount")
    _nullable = frozenset(["namespace"])


class ProkrustPolicyAuthorizationConnectionsRuleAuth(ControlModel):
    secret_refs: Annotated[
        list[ProkrustPolicyAuthorizationConnectionsRuleAuthSecretRef],
        Field(max_length=256),
    ] = Field(validation_alias="secretRefs", serialization_alias="secretRefs")
    service_accounts: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="serviceAccounts",
        serialization_alias="serviceAccounts",
    )
    workload_identity_bindings: (
        Annotated[
            list[ProkrustPolicyAuthorizationConnectionsRuleAuthWorkloadIdentityBinding],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="workloadIdentityBindings",
        serialization_alias="workloadIdentityBindings",
    )


class ProkrustPolicyAuthorizationConnectionsRuleEndpoint(ControlModel):
    allow_redirects: bool = Field(
        validation_alias="allowRedirects", serialization_alias="allowRedirects"
    )
    allowed_resolved_cidrs: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(
        validation_alias="allowedResolvedCidrs",
        serialization_alias="allowedResolvedCidrs",
    )
    deny_cidrs: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(validation_alias="denyCidrs", serialization_alias="denyCidrs")
    origin: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyAuthorizationConnectionsRulePurpose(StrEnum):
    SOURCE = "Source"
    ARTIFACT = "Artifact"
    DESTINATION = "Destination"


class ProkrustPolicyAuthorizationConnectionsRule(ControlModel):
    allowed_prefixes: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(validation_alias="allowedPrefixes", serialization_alias="allowedPrefixes")
    auth: ProkrustPolicyAuthorizationConnectionsRuleAuth
    bucket: Annotated[str, Field(max_length=16384)]
    connection_name: Annotated[str, Field(max_length=253)] = Field(
        validation_alias="connectionName", serialization_alias="connectionName"
    )
    endpoint: ProkrustPolicyAuthorizationConnectionsRuleEndpoint
    force_path_style: bool = Field(
        validation_alias="forcePathStyle", serialization_alias="forcePathStyle"
    )
    purpose: Annotated[
        ProkrustPolicyAuthorizationConnectionsRulePurpose, Field(strict=False)
    ]


class ProkrustPolicyAuthorizationConnections(ControlModel):
    catalog_rules: (
        Annotated[
            list[ProkrustPolicyAuthorizationConnectionsCatalogRule],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="catalogRules",
        serialization_alias="catalogRules",
    )
    gcp_rules: (
        Annotated[
            list[ProkrustPolicyAuthorizationConnectionsGcpRule], Field(max_length=256)
        ]
        | None
    ) = Field(default=None, validation_alias="gcpRules", serialization_alias="gcpRules")
    rules: Annotated[
        list[ProkrustPolicyAuthorizationConnectionsRule], Field(max_length=256)
    ]


class ProkrustPolicyAuthorization(ControlModel):
    connection_profile: Annotated[
        ProkrustPolicyAuthorizationConnectionProfile, Field(strict=False)
    ] = Field(
        validation_alias="connectionProfile", serialization_alias="connectionProfile"
    )
    connections: ProkrustPolicyAuthorizationConnections


class ProkrustPolicyExecutionBallistaCrateVersions(ControlModel):
    arrow: Annotated[str, Field(max_length=16384)]
    ballista: Annotated[str, Field(max_length=16384)]
    datafusion: Annotated[str, Field(max_length=16384)]
    object_store: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="objectStore", serialization_alias="objectStore"
    )
    parquet: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyExecutionBallistaPorts(ControlModel):
    executor_flight: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="executorFlight", serialization_alias="executorFlight"
    )
    executor_shuffle: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="executorShuffle", serialization_alias="executorShuffle"
    )
    workflow_grpc: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="workflowGrpc", serialization_alias="workflowGrpc"
    )
    workflow_rest: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="workflowRest", serialization_alias="workflowRest"
    )


class ProkrustPolicyExecutionBallistaServiceAccounts(ControlModel):
    executor: Annotated[str, Field(max_length=16384)]
    scheduler: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyExecutionBallista(ControlModel):
    cluster_name: Annotated[str, Field(max_length=253)] = Field(
        validation_alias="clusterName", serialization_alias="clusterName"
    )
    configuration_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(
        validation_alias="configurationDigest",
        serialization_alias="configurationDigest",
    )
    crate_versions: ProkrustPolicyExecutionBallistaCrateVersions = Field(
        validation_alias="crateVersions", serialization_alias="crateVersions"
    )
    max_concurrent_producers: Annotated[int, Field(ge=1.0, le=16.0)] = Field(
        validation_alias="maxConcurrentProducers",
        serialization_alias="maxConcurrentProducers",
    )
    ports: ProkrustPolicyExecutionBallistaPorts
    release: Annotated[str, Field(max_length=16384)]
    service_accounts: ProkrustPolicyExecutionBallistaServiceAccounts = Field(
        validation_alias="serviceAccounts", serialization_alias="serviceAccounts"
    )
    upstream_commit: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="upstreamCommit", serialization_alias="upstreamCommit"
    )


class ProkrustPolicyExecutionController(ControlModel):
    artifact_store_probe_ttl_seconds: (
        Annotated[int, Field(ge=-2147483648, le=2147483647)] | None
    ) = Field(
        default=None,
        validation_alias="artifactStoreProbeTtlSeconds",
        serialization_alias="artifactStoreProbeTtlSeconds",
    )
    cancellation_grace_seconds: (
        Annotated[int, Field(ge=-2147483648, le=2147483647)] | None
    ) = Field(
        default=None,
        validation_alias="cancellationGraceSeconds",
        serialization_alias="cancellationGraceSeconds",
    )
    connection_probe_ttl_seconds: (
        Annotated[int, Field(ge=-2147483648, le=2147483647)] | None
    ) = Field(
        default=None,
        validation_alias="connectionProbeTtlSeconds",
        serialization_alias="connectionProbeTtlSeconds",
    )
    conversion_parallelism: Annotated[int, Field(ge=1.0, le=128.0)] | None = Field(
        default=None,
        validation_alias="conversionParallelism",
        serialization_alias="conversionParallelism",
    )
    conversion_worker_deadline_seconds: (
        Annotated[int, Field(ge=60.0, le=172800.0)] | None
    ) = Field(
        default=None,
        validation_alias="conversionWorkerDeadlineSeconds",
        serialization_alias="conversionWorkerDeadlineSeconds",
    )
    workflow_active_deadline_seconds: (
        Annotated[int, Field(ge=60.0, le=604800.0)] | None
    ) = Field(
        default=None,
        validation_alias="workflowActiveDeadlineSeconds",
        serialization_alias="workflowActiveDeadlineSeconds",
    )
    workflow_recovery_limit: (
        Annotated[int, Field(ge=-2147483648, le=2147483647)] | None
    ) = Field(
        default=None,
        validation_alias="workflowRecoveryLimit",
        serialization_alias="workflowRecoveryLimit",
    )
    workflow_ttl_after_terminal_seconds: (
        Annotated[int, Field(ge=-2147483648, le=2147483647)] | None
    ) = Field(
        default=None,
        validation_alias="workflowTtlAfterTerminalSeconds",
        serialization_alias="workflowTtlAfterTerminalSeconds",
    )
    _nullable = frozenset(
        [
            "conversion_parallelism",
            "conversion_worker_deadline_seconds",
            "workflow_active_deadline_seconds",
        ]
    )


class ProkrustPolicyExecutionEventsProfileRequestCoverage(ControlModel):
    complete_from: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="completeFrom",
        serialization_alias="completeFrom",
    )
    complete_through: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="completeThrough", serialization_alias="completeThrough"
    )
    _nullable = frozenset(["complete_from"])


class ProkrustPolicyExecutionEventsProfileRequestTable(ControlModel):
    expected_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(validation_alias="expectedDigest", serialization_alias="expectedDigest")
    name: Annotated[str, Field(max_length=253)]


class ProkrustPolicyExecutionEventsProfileRequest(ControlModel):
    coverage: ProkrustPolicyExecutionEventsProfileRequestCoverage
    table: ProkrustPolicyExecutionEventsProfileRequestTable


class ProkrustPolicyExecutionEventsProfileTransportAws(ControlModel):
    queue_arn: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="queueArn", serialization_alias="queueArn"
    )
    queue_url: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="queueUrl", serialization_alias="queueUrl"
    )
    region: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyExecutionEventsProfileTransport(ControlModel):
    aws: ProkrustPolicyExecutionEventsProfileTransportAws


class ProkrustPolicyExecutionEventsProfileTrigger(ControlModel):
    bucket: Annotated[str, Field(max_length=16384)]
    ready_key_prefix: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="readyKeyPrefix", serialization_alias="readyKeyPrefix"
    )
    ready_object_suffix: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="readyObjectSuffix", serialization_alias="readyObjectSuffix"
    )


class ProkrustPolicyExecutionEventsProfile(ControlModel):
    name: Annotated[str, Field(max_length=253)]
    request: ProkrustPolicyExecutionEventsProfileRequest
    transport: ProkrustPolicyExecutionEventsProfileTransport
    trigger: ProkrustPolicyExecutionEventsProfileTrigger


class ProkrustPolicyExecutionEvents(ControlModel):
    event_bus_name: Annotated[str, Field(max_length=253)] = Field(
        validation_alias="eventBusName", serialization_alias="eventBusName"
    )
    profiles: Annotated[
        list[ProkrustPolicyExecutionEventsProfile], Field(max_length=256)
    ]


class ProkrustPolicyExecutionIdentities(ControlModel):
    argo_event_source: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="argoEventSource",
        serialization_alias="argoEventSource",
    )
    argo_sensor: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None, validation_alias="argoSensor", serialization_alias="argoSensor"
    )
    artifact_store_probe: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="artifactStoreProbe", serialization_alias="artifactStoreProbe"
    )
    artifact_writer: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="artifactWriter", serialization_alias="artifactWriter"
    )
    ballista_cluster_controller: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="ballistaClusterController",
        serialization_alias="ballistaClusterController",
    )
    ballista_health_probe: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="ballistaHealthProbe",
        serialization_alias="ballistaHealthProbe",
    )
    batch_predictor: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="batchPredictor", serialization_alias="batchPredictor"
    )
    connection_probe: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="connectionProbe", serialization_alias="connectionProbe"
    )
    controller_manager: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="controllerManager", serialization_alias="controllerManager"
    )
    graph_materializer: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="graphMaterializer", serialization_alias="graphMaterializer"
    )
    kserve_runtime: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="kserveRuntime", serialization_alias="kserveRuntime"
    )
    prediction_materializer: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="predictionMaterializer",
        serialization_alias="predictionMaterializer",
    )
    table_materializer: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="tableMaterializer", serialization_alias="tableMaterializer"
    )
    table_staging: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="tableStaging", serialization_alias="tableStaging"
    )
    trainer: Annotated[str, Field(max_length=16384)]
    training_materializer: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="trainingMaterializer",
        serialization_alias="trainingMaterializer",
    )
    workflow_executor: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="workflowExecutor", serialization_alias="workflowExecutor"
    )
    _nullable = frozenset(["argo_event_source", "argo_sensor"])


class ProkrustPolicyExecutionImages(ControlModel):
    ballista_executor: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="ballistaExecutor", serialization_alias="ballistaExecutor"
    )
    ballista_scheduler: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="ballistaScheduler", serialization_alias="ballistaScheduler"
    )
    batch_predictor: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="batchPredictor", serialization_alias="batchPredictor"
    )
    batch_predictor_cuda: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="batchPredictorCuda",
        serialization_alias="batchPredictorCuda",
    )
    data_job: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="dataJob", serialization_alias="dataJob"
    )
    model_server: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="modelServer", serialization_alias="modelServer"
    )
    operator: Annotated[str, Field(max_length=16384)]
    trainer: Annotated[str, Field(max_length=16384)]
    trainer_cuda: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None, validation_alias="trainerCuda", serialization_alias="trainerCuda"
    )
    _nullable = frozenset(["batch_predictor_cuda", "trainer_cuda"])


class ProkrustPolicyExecutionPlacementDefaultsArtifactStoreProbe(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsBallistaExecutor(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsBallistaProbe(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsBallistaScheduler(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsConnectorProbe(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsConnectorRuntime(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsMaterialization(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsPredictor(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsServing(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsSnapshotGraph(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsSnapshotTable(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaultsTrainer(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class ProkrustPolicyExecutionPlacementDefaults(ControlModel):
    artifact_store_probe: (
        ProkrustPolicyExecutionPlacementDefaultsArtifactStoreProbe | None
    ) = Field(
        default=None,
        validation_alias="artifactStoreProbe",
        serialization_alias="artifactStoreProbe",
    )
    ballista_executor: (
        ProkrustPolicyExecutionPlacementDefaultsBallistaExecutor | None
    ) = Field(
        default=None,
        validation_alias="ballistaExecutor",
        serialization_alias="ballistaExecutor",
    )
    ballista_probe: ProkrustPolicyExecutionPlacementDefaultsBallistaProbe | None = (
        Field(
            default=None,
            validation_alias="ballistaProbe",
            serialization_alias="ballistaProbe",
        )
    )
    ballista_scheduler: (
        ProkrustPolicyExecutionPlacementDefaultsBallistaScheduler | None
    ) = Field(
        default=None,
        validation_alias="ballistaScheduler",
        serialization_alias="ballistaScheduler",
    )
    connector_probe: ProkrustPolicyExecutionPlacementDefaultsConnectorProbe | None = (
        Field(
            default=None,
            validation_alias="connectorProbe",
            serialization_alias="connectorProbe",
        )
    )
    connector_runtime: (
        ProkrustPolicyExecutionPlacementDefaultsConnectorRuntime | None
    ) = Field(
        default=None,
        validation_alias="connectorRuntime",
        serialization_alias="connectorRuntime",
    )
    materialization: ProkrustPolicyExecutionPlacementDefaultsMaterialization | None = (
        None
    )
    predictor: ProkrustPolicyExecutionPlacementDefaultsPredictor | None = None
    serving: ProkrustPolicyExecutionPlacementDefaultsServing | None = None
    snapshot_graph: ProkrustPolicyExecutionPlacementDefaultsSnapshotGraph | None = (
        Field(
            default=None,
            validation_alias="snapshotGraph",
            serialization_alias="snapshotGraph",
        )
    )
    snapshot_table: ProkrustPolicyExecutionPlacementDefaultsSnapshotTable | None = (
        Field(
            default=None,
            validation_alias="snapshotTable",
            serialization_alias="snapshotTable",
        )
    )
    trainer: ProkrustPolicyExecutionPlacementDefaultsTrainer | None = None


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityPreferredDuringSchedulingIgnoredDuringExecutionPreferenceMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityPreferredDuringSchedulingIgnoredDuringExecutionPreferenceMatchField(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityPreferredDuringSchedulingIgnoredDuringExecutionPreference(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityPreferredDuringSchedulingIgnoredDuringExecutionPreferenceMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_fields: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityPreferredDuringSchedulingIgnoredDuringExecutionPreferenceMatchField
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchFields", serialization_alias="matchFields"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityPreferredDuringSchedulingIgnoredDuringExecution(
    ControlModel
):
    preference: ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityPreferredDuringSchedulingIgnoredDuringExecutionPreference
    weight: Annotated[int, Field(ge=-2147483648, le=2147483647)]


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityRequiredDuringSchedulingIgnoredDuringExecutionNodeSelectorTermMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityRequiredDuringSchedulingIgnoredDuringExecutionNodeSelectorTermMatchField(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityRequiredDuringSchedulingIgnoredDuringExecutionNodeSelectorTerm(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityRequiredDuringSchedulingIgnoredDuringExecutionNodeSelectorTermMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_fields: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityRequiredDuringSchedulingIgnoredDuringExecutionNodeSelectorTermMatchField
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchFields", serialization_alias="matchFields"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityRequiredDuringSchedulingIgnoredDuringExecution(
    ControlModel
):
    node_selector_terms: Annotated[
        list[
            ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityRequiredDuringSchedulingIgnoredDuringExecutionNodeSelectorTerm
        ],
        Field(max_length=256),
    ] = Field(
        validation_alias="nodeSelectorTerms", serialization_alias="nodeSelectorTerms"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinity(ControlModel):
    preferred_during_scheduling_ignored_during_execution: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityPreferredDuringSchedulingIgnoredDuringExecution
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="preferredDuringSchedulingIgnoredDuringExecution",
        serialization_alias="preferredDuringSchedulingIgnoredDuringExecution",
    )
    required_during_scheduling_ignored_during_execution: (
        ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinityRequiredDuringSchedulingIgnoredDuringExecution
        | None
    ) = Field(
        default=None,
        validation_alias="requiredDuringSchedulingIgnoredDuringExecution",
        serialization_alias="requiredDuringSchedulingIgnoredDuringExecution",
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermLabelSelectorMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermLabelSelector(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermLabelSelectorMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_labels: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchLabels", serialization_alias="matchLabels"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermNamespaceSelectorMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermNamespaceSelector(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermNamespaceSelectorMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_labels: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchLabels", serialization_alias="matchLabels"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTerm(
    ControlModel
):
    label_selector: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermLabelSelector
        | None
    ) = Field(
        default=None,
        validation_alias="labelSelector",
        serialization_alias="labelSelector",
    )
    match_label_keys: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="matchLabelKeys",
        serialization_alias="matchLabelKeys",
    )
    mismatch_label_keys: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="mismatchLabelKeys",
        serialization_alias="mismatchLabelKeys",
    )
    namespace_selector: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermNamespaceSelector
        | None
    ) = Field(
        default=None,
        validation_alias="namespaceSelector",
        serialization_alias="namespaceSelector",
    )
    namespaces: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None
    topology_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="topologyKey", serialization_alias="topologyKey"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecution(
    ControlModel
):
    pod_affinity_term: ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTerm = Field(
        validation_alias="podAffinityTerm", serialization_alias="podAffinityTerm"
    )
    weight: Annotated[int, Field(ge=-2147483648, le=2147483647)]


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecutionLabelSelectorMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecutionLabelSelector(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecutionLabelSelectorMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_labels: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchLabels", serialization_alias="matchLabels"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecutionNamespaceSelectorMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecutionNamespaceSelector(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecutionNamespaceSelectorMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_labels: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchLabels", serialization_alias="matchLabels"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecution(
    ControlModel
):
    label_selector: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecutionLabelSelector
        | None
    ) = Field(
        default=None,
        validation_alias="labelSelector",
        serialization_alias="labelSelector",
    )
    match_label_keys: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="matchLabelKeys",
        serialization_alias="matchLabelKeys",
    )
    mismatch_label_keys: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="mismatchLabelKeys",
        serialization_alias="mismatchLabelKeys",
    )
    namespace_selector: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecutionNamespaceSelector
        | None
    ) = Field(
        default=None,
        validation_alias="namespaceSelector",
        serialization_alias="namespaceSelector",
    )
    namespaces: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None
    topology_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="topologyKey", serialization_alias="topologyKey"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinity(ControlModel):
    preferred_during_scheduling_ignored_during_execution: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityPreferredDuringSchedulingIgnoredDuringExecution
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="preferredDuringSchedulingIgnoredDuringExecution",
        serialization_alias="preferredDuringSchedulingIgnoredDuringExecution",
    )
    required_during_scheduling_ignored_during_execution: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinityRequiredDuringSchedulingIgnoredDuringExecution
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="requiredDuringSchedulingIgnoredDuringExecution",
        serialization_alias="requiredDuringSchedulingIgnoredDuringExecution",
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermLabelSelectorMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermLabelSelector(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermLabelSelectorMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_labels: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchLabels", serialization_alias="matchLabels"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermNamespaceSelectorMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermNamespaceSelector(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermNamespaceSelectorMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_labels: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchLabels", serialization_alias="matchLabels"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTerm(
    ControlModel
):
    label_selector: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermLabelSelector
        | None
    ) = Field(
        default=None,
        validation_alias="labelSelector",
        serialization_alias="labelSelector",
    )
    match_label_keys: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="matchLabelKeys",
        serialization_alias="matchLabelKeys",
    )
    mismatch_label_keys: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="mismatchLabelKeys",
        serialization_alias="mismatchLabelKeys",
    )
    namespace_selector: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTermNamespaceSelector
        | None
    ) = Field(
        default=None,
        validation_alias="namespaceSelector",
        serialization_alias="namespaceSelector",
    )
    namespaces: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None
    topology_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="topologyKey", serialization_alias="topologyKey"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecution(
    ControlModel
):
    pod_affinity_term: ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecutionPodAffinityTerm = Field(
        validation_alias="podAffinityTerm", serialization_alias="podAffinityTerm"
    )
    weight: Annotated[int, Field(ge=-2147483648, le=2147483647)]


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecutionLabelSelectorMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecutionLabelSelector(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecutionLabelSelectorMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_labels: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchLabels", serialization_alias="matchLabels"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecutionNamespaceSelectorMatchExpression(
    ControlModel
):
    key: Annotated[str, Field(max_length=16384)]
    operator: Annotated[str, Field(max_length=16384)]
    values: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecutionNamespaceSelector(
    ControlModel
):
    match_expressions: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecutionNamespaceSelectorMatchExpression
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="matchExpressions",
        serialization_alias="matchExpressions",
    )
    match_labels: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None, validation_alias="matchLabels", serialization_alias="matchLabels"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecution(
    ControlModel
):
    label_selector: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecutionLabelSelector
        | None
    ) = Field(
        default=None,
        validation_alias="labelSelector",
        serialization_alias="labelSelector",
    )
    match_label_keys: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="matchLabelKeys",
        serialization_alias="matchLabelKeys",
    )
    mismatch_label_keys: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None,
        validation_alias="mismatchLabelKeys",
        serialization_alias="mismatchLabelKeys",
    )
    namespace_selector: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecutionNamespaceSelector
        | None
    ) = Field(
        default=None,
        validation_alias="namespaceSelector",
        serialization_alias="namespaceSelector",
    )
    namespaces: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = None
    topology_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="topologyKey", serialization_alias="topologyKey"
    )


class ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinity(ControlModel):
    preferred_during_scheduling_ignored_during_execution: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityPreferredDuringSchedulingIgnoredDuringExecution
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="preferredDuringSchedulingIgnoredDuringExecution",
        serialization_alias="preferredDuringSchedulingIgnoredDuringExecution",
    )
    required_during_scheduling_ignored_during_execution: (
        Annotated[
            list[
                ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinityRequiredDuringSchedulingIgnoredDuringExecution
            ],
            Field(max_length=256),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="requiredDuringSchedulingIgnoredDuringExecution",
        serialization_alias="requiredDuringSchedulingIgnoredDuringExecution",
    )


class ProkrustPolicyExecutionPlacementTemplateAffinity(ControlModel):
    node_affinity: (
        ProkrustPolicyExecutionPlacementTemplateAffinityNodeAffinity | None
    ) = Field(
        default=None,
        validation_alias="nodeAffinity",
        serialization_alias="nodeAffinity",
    )
    pod_affinity: ProkrustPolicyExecutionPlacementTemplateAffinityPodAffinity | None = (
        Field(
            default=None,
            validation_alias="podAffinity",
            serialization_alias="podAffinity",
        )
    )
    pod_anti_affinity: (
        ProkrustPolicyExecutionPlacementTemplateAffinityPodAntiAffinity | None
    ) = Field(
        default=None,
        validation_alias="podAntiAffinity",
        serialization_alias="podAntiAffinity",
    )


class ProkrustPolicyExecutionPlacementTemplateAllowedRole(StrEnum):
    TRAINER = "trainer"
    MATERIALIZATION = "materialization"
    PREDICTOR = "predictor"
    SNAPSHOT_TABLE = "snapshotTable"
    SNAPSHOT_GRAPH = "snapshotGraph"
    SERVING = "serving"
    BALLISTA_SCHEDULER = "ballistaScheduler"
    BALLISTA_EXECUTOR = "ballistaExecutor"
    BALLISTA_PROBE = "ballistaProbe"
    ARTIFACT_STORE_PROBE = "artifactStoreProbe"
    CONNECTOR_RUNTIME = "connectorRuntime"
    CONNECTOR_PROBE = "connectorProbe"


class ProkrustPolicyExecutionPlacementTemplateToleration(ControlModel):
    effect: Annotated[str, Field(max_length=16384)] | None = None
    key: Annotated[str, Field(max_length=16384)] | None = None
    operator: Annotated[str, Field(max_length=16384)] | None = None
    toleration_seconds: (
        Annotated[int, Field(ge=-9223372036854775808, le=9223372036854775807)] | None
    ) = Field(
        default=None,
        validation_alias="tolerationSeconds",
        serialization_alias="tolerationSeconds",
    )
    value: Annotated[str, Field(max_length=16384)] | None = None


class ProkrustPolicyExecutionPlacementTemplate(ControlModel):
    affinity: ProkrustPolicyExecutionPlacementTemplateAffinity | None = None
    allowed_roles: Annotated[
        list[
            Annotated[
                ProkrustPolicyExecutionPlacementTemplateAllowedRole, Field(strict=False)
            ]
        ],
        Field(max_length=12, min_length=1),
    ] = Field(validation_alias="allowedRoles", serialization_alias="allowedRoles")
    node_selector: (
        Annotated[
            dict[str, Annotated[str, Field(max_length=16384)]], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="nodeSelector",
        serialization_alias="nodeSelector",
    )
    tolerations: (
        Annotated[
            list[ProkrustPolicyExecutionPlacementTemplateToleration],
            Field(max_length=256),
        ]
        | None
    ) = None
    _nullable = frozenset(["affinity"])


class ProkrustPolicyExecutionProgramsGraphSnapshot(ControlModel):
    program_id: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="programId", serialization_alias="programId"
    )
    version: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyExecutionProgramsPredictionRun(ControlModel):
    program_id: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="programId", serialization_alias="programId"
    )
    version: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyExecutionProgramsTableSnapshot(ControlModel):
    program_id: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="programId", serialization_alias="programId"
    )
    version: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyExecutionProgramsTrainingRun(ControlModel):
    program_id: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="programId", serialization_alias="programId"
    )
    version: Annotated[str, Field(max_length=16384)]


class ProkrustPolicyExecutionPrograms(ControlModel):
    graph_snapshot: ProkrustPolicyExecutionProgramsGraphSnapshot = Field(
        validation_alias="graphSnapshot", serialization_alias="graphSnapshot"
    )
    prediction_run: ProkrustPolicyExecutionProgramsPredictionRun = Field(
        validation_alias="predictionRun", serialization_alias="predictionRun"
    )
    table_snapshot: ProkrustPolicyExecutionProgramsTableSnapshot = Field(
        validation_alias="tableSnapshot", serialization_alias="tableSnapshot"
    )
    training_run: ProkrustPolicyExecutionProgramsTrainingRun = Field(
        validation_alias="trainingRun", serialization_alias="trainingRun"
    )


class ProkrustPolicyExecutionReleaseLock(ControlModel):
    digest: Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)]
    uri: Annotated[str, Field(max_length=2048)]


class ProkrustPolicyExecutionReleaseMode(StrEnum):
    QUALIFICATION = "Qualification"
    QUALIFIED = "Qualified"


class ProkrustPolicyExecutionReleasePromotion(ControlModel):
    digest: Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)]
    uri: Annotated[str, Field(max_length=2048)]


class ProkrustPolicyExecutionRelease(ControlModel):
    lock: ProkrustPolicyExecutionReleaseLock
    mode: Annotated[ProkrustPolicyExecutionReleaseMode, Field(strict=False)]
    promotion: ProkrustPolicyExecutionReleasePromotion | None = None
    _nullable = frozenset(["promotion"])


class ProkrustPolicyExecutionServingAutoscalerClass(StrEnum):
    HPA = "HPA"


class ProkrustPolicyExecutionServingDeploymentMode(StrEnum):
    STANDARD = "Standard"


class ProkrustPolicyExecutionServingRuntime(ControlModel):
    name: Annotated[str, Field(max_length=253)]
    spec_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(validation_alias="specDigest", serialization_alias="specDigest")


class ProkrustPolicyExecutionServing(ControlModel):
    autoscaler_class: (
        Annotated[ProkrustPolicyExecutionServingAutoscalerClass, Field(strict=False)]
        | None
    ) = Field(
        default=None,
        validation_alias="autoscalerClass",
        serialization_alias="autoscalerClass",
    )
    cluster_local: bool | None = Field(
        default=None,
        validation_alias="clusterLocal",
        serialization_alias="clusterLocal",
    )
    deployment_mode: (
        Annotated[ProkrustPolicyExecutionServingDeploymentMode, Field(strict=False)]
        | None
    ) = Field(
        default=None,
        validation_alias="deploymentMode",
        serialization_alias="deploymentMode",
    )
    runtime: ProkrustPolicyExecutionServingRuntime
    storage_helper_disabled: bool | None = Field(
        default=None,
        validation_alias="storageHelperDisabled",
        serialization_alias="storageHelperDisabled",
    )


class ProkrustPolicyExecution(ControlModel):
    ballista: ProkrustPolicyExecutionBallista
    contract_version: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="contractVersion",
        serialization_alias="contractVersion",
    )
    controller: ProkrustPolicyExecutionController
    events: ProkrustPolicyExecutionEvents | None = None
    identities: ProkrustPolicyExecutionIdentities
    images: ProkrustPolicyExecutionImages
    placement_defaults: ProkrustPolicyExecutionPlacementDefaults | None = Field(
        default=None,
        validation_alias="placementDefaults",
        serialization_alias="placementDefaults",
    )
    placement_templates: (
        Annotated[
            dict[str, ProkrustPolicyExecutionPlacementTemplate], Field(max_length=1024)
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="placementTemplates",
        serialization_alias="placementTemplates",
    )
    programs: ProkrustPolicyExecutionPrograms
    release: ProkrustPolicyExecutionRelease
    serving: ProkrustPolicyExecutionServing
    _nullable = frozenset(["events"])


class ProkrustPolicySpec(Spec):
    admission: ProkrustPolicyAdmission
    authorization: ProkrustPolicyAuthorization
    execution: ProkrustPolicyExecution


class SnapshotBuildControl(ControlModel):
    cancel_requested: bool | None = Field(
        default=None,
        validation_alias="cancelRequested",
        serialization_alias="cancelRequested",
    )


class SnapshotBuildRequestPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class SnapshotBuildRequestPreparation(ControlModel):
    command_id: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="commandId", serialization_alias="commandId"
    )
    name: Annotated[str, Field(max_length=253)]
    sequence: Annotated[int, Field(ge=0.0, le=18446744073709551615)]
    step: Annotated[str, Field(max_length=16384)]
    uid: Annotated[str, Field(max_length=128)]


class SnapshotBuildRequestSnapshotRef(ControlModel):
    kind: Annotated[str, Field(max_length=16384)]
    name: Annotated[str, Field(max_length=253)]
    uid: Annotated[str, Field(max_length=128)]


class SnapshotBuildRequest(ControlModel):
    data_request_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(
        validation_alias="dataRequestDigest", serialization_alias="dataRequestDigest"
    )
    ordinal: Annotated[int, Field(ge=1.0, le=4294967295)]
    placement_template_ref: SnapshotBuildRequestPlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    preparation: SnapshotBuildRequestPreparation | None = None
    request_id: Annotated[
        str, Field(pattern="^[a-z0-9][a-z0-9-]{7,63}$", max_length=64, min_length=8)
    ] = Field(validation_alias="requestId", serialization_alias="requestId")
    resources: ResourceRequirements | None = None
    snapshot_ref: SnapshotBuildRequestSnapshotRef = Field(
        validation_alias="snapshotRef", serialization_alias="snapshotRef"
    )
    source_resolution_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="sourceResolutionDigest",
        serialization_alias="sourceResolutionDigest",
    )
    _nullable = frozenset(
        [
            "placement_template_ref",
            "preparation",
            "resources",
            "source_resolution_digest",
        ]
    )


class SnapshotBuildSpec(Spec):
    control: SnapshotBuildControl | None = None
    request: SnapshotBuildRequest


class SnapshotPreparationControlRetryFailedBuildRef(ControlModel):
    name: Annotated[str, Field(max_length=253)]
    ordinal: Annotated[int, Field(ge=1.0, le=4294967295)]
    uid: Annotated[str, Field(max_length=128)]


class SnapshotPreparationControlRetry(ControlModel):
    command_id: Annotated[str, Field(max_length=64, min_length=8)] = Field(
        validation_alias="commandId", serialization_alias="commandId"
    )
    failed_build_refs: Annotated[
        list[SnapshotPreparationControlRetryFailedBuildRef],
        Field(max_length=65, min_length=1),
    ] = Field(validation_alias="failedBuildRefs", serialization_alias="failedBuildRefs")
    resource_overrides: (
        Annotated[dict[str, ResourceRequirements], Field(max_length=65)] | None
    ) = Field(
        default=None,
        validation_alias="resourceOverrides",
        serialization_alias="resourceOverrides",
    )
    sequence: Annotated[int, Field(ge=1.0, le=9007199254740991.0)]


class SnapshotPreparationControl(ControlModel):
    cancel_requested: bool | None = Field(
        default=None,
        validation_alias="cancelRequested",
        serialization_alias="cancelRequested",
    )
    retry: SnapshotPreparationControlRetry | None = None
    _nullable = frozenset(["retry"])


class SnapshotPreparationCoverage(ControlModel):
    complete_from: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="completeFrom",
        serialization_alias="completeFrom",
    )
    complete_through: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="completeThrough", serialization_alias="completeThrough"
    )
    _nullable = frozenset(["complete_from"])


class SnapshotPreparationExecutionGraphPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class SnapshotPreparationExecutionPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class SnapshotPreparationExecutionRetryPolicy(ControlModel):
    max_attempts: Annotated[int, Field(ge=1.0, le=32.0)] | None = Field(
        default=None, validation_alias="maxAttempts", serialization_alias="maxAttempts"
    )


class SnapshotPreparationExecution(ControlModel):
    graph_placement_template_ref: (
        SnapshotPreparationExecutionGraphPlacementTemplateRef | None
    ) = Field(
        default=None,
        validation_alias="graphPlacementTemplateRef",
        serialization_alias="graphPlacementTemplateRef",
    )
    graph_resources: ResourceRequirements | None = Field(
        default=None,
        validation_alias="graphResources",
        serialization_alias="graphResources",
    )
    max_concurrent_table_builds: Annotated[int, Field(ge=1.0, le=64.0)] | None = Field(
        default=None,
        validation_alias="maxConcurrentTableBuilds",
        serialization_alias="maxConcurrentTableBuilds",
    )
    placement_template_ref: SnapshotPreparationExecutionPlacementTemplateRef | None = (
        Field(
            default=None,
            validation_alias="placementTemplateRef",
            serialization_alias="placementTemplateRef",
        )
    )
    retry_policy: SnapshotPreparationExecutionRetryPolicy | None = Field(
        default=None, validation_alias="retryPolicy", serialization_alias="retryPolicy"
    )
    table_resources: ResourceRequirements | None = Field(
        default=None,
        validation_alias="tableResources",
        serialization_alias="tableResources",
    )
    _nullable = frozenset(
        [
            "graph_placement_template_ref",
            "graph_resources",
            "placement_template_ref",
            "table_resources",
        ]
    )


class SnapshotPreparationGraphRefExpected(ControlModel):
    semantic_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="semanticDigest",
        serialization_alias="semanticDigest",
    )
    uid: Annotated[str, Field(max_length=128, min_length=1)] | None = None
    _nullable = frozenset(["semantic_digest", "uid"])


class SnapshotPreparationGraphRef(ControlModel):
    expected: SnapshotPreparationGraphRefExpected | None = None
    name: Annotated[str, Field(max_length=253, min_length=1)]
    _nullable = frozenset(["expected"])


class SnapshotPreparationTablePlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class SnapshotPreparationTableSnapshotRefExpected(ControlModel):
    artifact_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="artifactDigest",
        serialization_alias="artifactDigest",
    )
    data_identity: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="dataIdentity",
        serialization_alias="dataIdentity",
    )
    uid: Annotated[str, Field(max_length=128, min_length=1)] | None = None
    _nullable = frozenset(["artifact_digest", "data_identity", "uid"])


class SnapshotPreparationTableSnapshotRef(ControlModel):
    expected: SnapshotPreparationTableSnapshotRefExpected | None = None
    name: Annotated[str, Field(max_length=253, min_length=1)]
    _nullable = frozenset(["expected"])


class SnapshotPreparationTableSnapshotTemplate(ControlModel):
    resources: ResourceRequirements | None = None
    _nullable = frozenset(["resources"])


class SnapshotPreparationTable(ControlModel):
    placement_template_ref: SnapshotPreparationTablePlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    snapshot_ref: SnapshotPreparationTableSnapshotRef | None = Field(
        default=None, validation_alias="snapshotRef", serialization_alias="snapshotRef"
    )
    snapshot_template: SnapshotPreparationTableSnapshotTemplate | None = Field(
        default=None,
        validation_alias="snapshotTemplate",
        serialization_alias="snapshotTemplate",
    )
    _nullable = frozenset(
        ["placement_template_ref", "snapshot_ref", "snapshot_template"]
    )


class SnapshotPreparationSpec(Spec):
    control: SnapshotPreparationControl | None = None
    coverage: SnapshotPreparationCoverage
    execution: SnapshotPreparationExecution | None = None
    graph_ref: SnapshotPreparationGraphRef = Field(
        validation_alias="graphRef", serialization_alias="graphRef"
    )
    tables: Annotated[
        dict[str, SnapshotPreparationTable], Field(max_length=64, min_length=1)
    ]


class TableSnapshotDataCoverage(ControlModel):
    complete_from: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="completeFrom",
        serialization_alias="completeFrom",
    )
    complete_through: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="completeThrough", serialization_alias="completeThrough"
    )
    _nullable = frozenset(["complete_from"])


class TableSnapshotDataSourceMode(StrEnum):
    RESOLVE_CURRENT = "ResolveCurrent"
    MANIFEST = "Manifest"


class TableSnapshotDataSource(ControlModel):
    digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = None
    etag: Annotated[str, Field(max_length=16384)] | None = None
    key: Annotated[str, Field(max_length=16384)] | None = None
    mode: Annotated[TableSnapshotDataSourceMode, Field(strict=False)]
    size_bytes: (
        Annotated[int, Field(ge=-9223372036854775808, le=9223372036854775807)] | None
    ) = Field(
        default=None, validation_alias="sizeBytes", serialization_alias="sizeBytes"
    )
    version_id: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None, validation_alias="versionId", serialization_alias="versionId"
    )
    _nullable = frozenset(["digest", "etag", "key", "size_bytes", "version_id"])


class TableSnapshotDataTableRef(ControlModel):
    generation: Annotated[int, Field(ge=-9223372036854775808, le=9223372036854775807)]
    name: Annotated[str, Field(max_length=253)]
    semantic_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(validation_alias="semanticDigest", serialization_alias="semanticDigest")
    uid: Annotated[str, Field(max_length=128)]


class TableSnapshotData(ControlModel):
    coverage: TableSnapshotDataCoverage
    expected_table_digest: Annotated[
        str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)
    ] = Field(
        validation_alias="expectedTableDigest",
        serialization_alias="expectedTableDigest",
    )
    source: TableSnapshotDataSource
    table_ref: TableSnapshotDataTableRef = Field(
        validation_alias="tableRef", serialization_alias="tableRef"
    )


class TableSnapshotSpec(Spec):
    data: TableSnapshotData


class TableColumnPhysicalType(StrEnum):
    BOOLEAN = "Boolean"
    INT64 = "Int64"
    FLOAT64 = "Float64"
    UTF8 = "Utf8"
    TIMESTAMP_NANOSECOND_UTC = "TimestampNanosecondUtc"
    LIST_BOOLEAN = "ListBoolean"
    LIST_INT64 = "ListInt64"
    LIST_UTF8 = "ListUtf8"


class TableColumnSemanticType(StrEnum):
    ID = "Id"
    TIMESTAMP = "Timestamp"
    NUMERICAL = "Numerical"
    CATEGORICAL = "Categorical"
    TEXT = "Text"
    MULTICATEGORICAL = "Multicategorical"
    IGNORED = "Ignored"


class TableColumn(ControlModel):
    feature: bool
    multicategorical_delimiter: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="multicategoricalDelimiter",
        serialization_alias="multicategoricalDelimiter",
    )
    name: Annotated[str, Field(max_length=253)]
    physical_type: Annotated[TableColumnPhysicalType, Field(strict=False)] = Field(
        validation_alias="physicalType", serialization_alias="physicalType"
    )
    semantic_type: Annotated[TableColumnSemanticType, Field(strict=False)] = Field(
        validation_alias="semanticType", serialization_alias="semanticType"
    )
    _nullable = frozenset(["multicategorical_delimiter"])


class TableFeatureTimePolicy(StrEnum):
    ROW_EVENT_TIME = "RowEventTime"
    STATIC = "Static"


class TableIngestionColumnBinaryEncoding(StrEnum):
    BASE64 = "Base64"


class TableIngestionColumnBoolean(ControlModel):
    false_values: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(validation_alias="falseValues", serialization_alias="falseValues")
    true_values: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(validation_alias="trueValues", serialization_alias="trueValues")


class TableIngestionColumnNumber(ControlModel):
    decimal_separator: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="decimalSeparator",
        serialization_alias="decimalSeparator",
    )
    grouping_separator: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="groupingSeparator",
        serialization_alias="groupingSeparator",
    )
    _nullable = frozenset(["decimal_separator", "grouping_separator"])


class TableIngestionColumnSourceCompositeBinaryEncoding(StrEnum):
    BASE64 = "Base64"


class TableIngestionColumnSourceCompositeBoolean(ControlModel):
    false_values: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(validation_alias="falseValues", serialization_alias="falseValues")
    true_values: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)
    ] = Field(validation_alias="trueValues", serialization_alias="trueValues")


class TableIngestionColumnSourceCompositeNumber(ControlModel):
    decimal_separator: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="decimalSeparator",
        serialization_alias="decimalSeparator",
    )
    grouping_separator: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="groupingSeparator",
        serialization_alias="groupingSeparator",
    )
    _nullable = frozenset(["decimal_separator", "grouping_separator"])


class TableIngestionColumnSourceCompositePhysicalType(StrEnum):
    BOOLEAN = "Boolean"
    INT64 = "Int64"
    FLOAT64 = "Float64"
    UTF8 = "Utf8"
    TIMESTAMP_NANOSECOND_UTC = "TimestampNanosecondUtc"
    LIST_BOOLEAN = "ListBoolean"
    LIST_INT64 = "ListInt64"
    LIST_UTF8 = "ListUtf8"


class TableIngestionColumnSourceCompositeTimestampEpochUnit(StrEnum):
    SECOND = "Second"
    MILLISECOND = "Millisecond"
    MICROSECOND = "Microsecond"
    NANOSECOND = "Nanosecond"


class TableIngestionColumnSourceCompositeTimestamp(ControlModel):
    epoch_unit: (
        Annotated[
            TableIngestionColumnSourceCompositeTimestampEpochUnit, Field(strict=False)
        ]
        | None
    ) = Field(
        default=None, validation_alias="epochUnit", serialization_alias="epochUnit"
    )
    format: Annotated[str, Field(max_length=16384)] | None = None
    naive_timezone: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="naiveTimezone",
        serialization_alias="naiveTimezone",
    )
    _nullable = frozenset(["epoch_unit", "format", "naive_timezone"])


class TableIngestionColumnSourceComposite(ControlModel):
    allow_float_approximation: bool | None = Field(
        default=None,
        validation_alias="allowFloatApproximation",
        serialization_alias="allowFloatApproximation",
    )
    binary_encoding: (
        Annotated[
            TableIngestionColumnSourceCompositeBinaryEncoding, Field(strict=False)
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="binaryEncoding",
        serialization_alias="binaryEncoding",
    )
    boolean: TableIngestionColumnSourceCompositeBoolean | None = None
    empty_is_null: bool | None = Field(
        default=None, validation_alias="emptyIsNull", serialization_alias="emptyIsNull"
    )
    name: Annotated[str, Field(max_length=253)] | None = None
    null_tokens: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None, validation_alias="nullTokens", serialization_alias="nullTokens"
    )
    number: TableIngestionColumnSourceCompositeNumber | None = None
    partition: Annotated[str, Field(max_length=16384)] | None = None
    physical_type: Annotated[
        TableIngestionColumnSourceCompositePhysicalType, Field(strict=False)
    ] = Field(validation_alias="physicalType", serialization_alias="physicalType")
    position: Annotated[int, Field(ge=0.0, le=4294967295)] | None = None
    timestamp: TableIngestionColumnSourceCompositeTimestamp | None = None
    _nullable = frozenset(
        [
            "binary_encoding",
            "boolean",
            "empty_is_null",
            "name",
            "number",
            "partition",
            "position",
            "timestamp",
        ]
    )


class TableIngestionColumnSource(ControlModel):
    composite: (
        Annotated[
            list[TableIngestionColumnSourceComposite],
            Field(max_length=32, min_length=1),
        ]
        | None
    ) = None
    generated_row_id: bool | None = Field(
        default=None,
        validation_alias="generatedRowId",
        serialization_alias="generatedRowId",
    )
    name: Annotated[str, Field(max_length=253)] | None = None
    partition: Annotated[str, Field(max_length=16384)] | None = None
    position: Annotated[int, Field(ge=0.0, le=4294967295)] | None = None
    _nullable = frozenset(
        ["composite", "generated_row_id", "name", "partition", "position"]
    )


class TableIngestionColumnTimestampEpochUnit(StrEnum):
    SECOND = "Second"
    MILLISECOND = "Millisecond"
    MICROSECOND = "Microsecond"
    NANOSECOND = "Nanosecond"


class TableIngestionColumnTimestamp(ControlModel):
    epoch_unit: (
        Annotated[TableIngestionColumnTimestampEpochUnit, Field(strict=False)] | None
    ) = Field(
        default=None, validation_alias="epochUnit", serialization_alias="epochUnit"
    )
    format: Annotated[str, Field(max_length=16384)] | None = None
    naive_timezone: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="naiveTimezone",
        serialization_alias="naiveTimezone",
    )
    _nullable = frozenset(["epoch_unit", "format", "naive_timezone"])


class TableIngestionColumn(ControlModel):
    allow_float_approximation: bool | None = Field(
        default=None,
        validation_alias="allowFloatApproximation",
        serialization_alias="allowFloatApproximation",
    )
    binary_encoding: (
        Annotated[TableIngestionColumnBinaryEncoding, Field(strict=False)] | None
    ) = Field(
        default=None,
        validation_alias="binaryEncoding",
        serialization_alias="binaryEncoding",
    )
    boolean: TableIngestionColumnBoolean | None = None
    empty_is_null: bool | None = Field(
        default=None, validation_alias="emptyIsNull", serialization_alias="emptyIsNull"
    )
    name: Annotated[str, Field(max_length=253)]
    null_tokens: (
        Annotated[list[Annotated[str, Field(max_length=16384)]], Field(max_length=256)]
        | None
    ) = Field(
        default=None, validation_alias="nullTokens", serialization_alias="nullTokens"
    )
    number: TableIngestionColumnNumber | None = None
    source: TableIngestionColumnSource
    timestamp: TableIngestionColumnTimestamp | None = None
    _nullable = frozenset(
        ["binary_encoding", "boolean", "empty_is_null", "number", "timestamp"]
    )


class TableIngestionLimits(ControlModel):
    batch_rows: Annotated[int, Field(ge=1.0, le=65536.0)] = Field(
        validation_alias="batchRows", serialization_alias="batchRows"
    )
    max_batch_bytes: Annotated[int, Field(ge=1.0, le=134217728.0)] = Field(
        validation_alias="maxBatchBytes", serialization_alias="maxBatchBytes"
    )
    max_columns: Annotated[int, Field(ge=1.0, le=4096.0)] = Field(
        validation_alias="maxColumns", serialization_alias="maxColumns"
    )
    max_decompressed_bytes: Annotated[int, Field(ge=1.0, le=9007199254740991.0)] = (
        Field(
            validation_alias="maxDecompressedBytes",
            serialization_alias="maxDecompressedBytes",
        )
    )
    max_field_bytes: Annotated[int, Field(ge=1.0, le=16777216.0)] = Field(
        validation_alias="maxFieldBytes", serialization_alias="maxFieldBytes"
    )
    max_parquet_footer_bytes: Annotated[int, Field(ge=1.0, le=8388608.0)] = Field(
        validation_alias="maxParquetFooterBytes",
        serialization_alias="maxParquetFooterBytes",
    )
    max_parquet_row_group_bytes: Annotated[int, Field(ge=1.0, le=268435456.0)] = Field(
        validation_alias="maxParquetRowGroupBytes",
        serialization_alias="maxParquetRowGroupBytes",
    )
    max_record_bytes: Annotated[int, Field(ge=1.0, le=67108864.0)] = Field(
        validation_alias="maxRecordBytes", serialization_alias="maxRecordBytes"
    )


class TableIngestionReadOptionsCompression(StrEnum):
    AUTO = "Auto"
    UNCOMPRESSED = "Uncompressed"
    GZIP = "Gzip"


class TableIngestionReadOptions(ControlModel):
    compression: (
        Annotated[TableIngestionReadOptionsCompression, Field(strict=False)] | None
    ) = None
    delimiter: Annotated[str, Field(max_length=16384)] | None = None
    double_quote: bool | None = Field(
        default=None, validation_alias="doubleQuote", serialization_alias="doubleQuote"
    )
    escape: Annotated[str, Field(max_length=16384)] | None = None
    header: bool | None = None
    quote: Annotated[str, Field(max_length=16384)] | None = None
    _nullable = frozenset(["delimiter", "escape"])


class TableIngestion(ControlModel):
    columns: Annotated[list[TableIngestionColumn], Field(max_length=256)] | None = None
    contract_version: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="contractVersion",
        serialization_alias="contractVersion",
    )
    limits: TableIngestionLimits | None = None
    max_parallel_workers: Annotated[int, Field(ge=0.0, le=65535.0)] | None = Field(
        default=None,
        validation_alias="maxParallelWorkers",
        serialization_alias="maxParallelWorkers",
    )
    naive_timezone: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="naiveTimezone",
        serialization_alias="naiveTimezone",
    )
    partition_root: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="partitionRoot",
        serialization_alias="partitionRoot",
    )
    percent_decode_partition_values: bool | None = Field(
        default=None,
        validation_alias="percentDecodePartitionValues",
        serialization_alias="percentDecodePartitionValues",
    )
    read_options: TableIngestionReadOptions | None = Field(
        default=None, validation_alias="readOptions", serialization_alias="readOptions"
    )
    _nullable = frozenset(["naive_timezone", "partition_root"])


class TableSourceConnectionRef(ControlModel):
    api_version: Annotated[str, Field(max_length=253, min_length=1)] = Field(
        validation_alias="apiVersion", serialization_alias="apiVersion"
    )
    kind: Annotated[str, Field(max_length=63, min_length=1)]
    name: Annotated[str, Field(max_length=253, min_length=1)]


class TableSource(ControlModel):
    connection_ref: TableSourceConnectionRef = Field(
        validation_alias="connectionRef", serialization_alias="connectionRef"
    )
    selector: SourceSelector

    @model_validator(mode="before")
    @classmethod
    def _decode_selector(cls, value):
        if isinstance(value, dict) and isinstance(value.get("selector"), dict):
            ref = value.get("connectionRef", value.get("connection_ref"))
            if isinstance(ref, dict):
                ref = TableSourceConnectionRef.model_validate(ref)
            if isinstance(ref, TableSourceConnectionRef):
                selector = value["selector"]
                config = selector.get("config")
                if isinstance(config, dict):
                    _, _, expected = _provider(ref.api_version, ref.kind)
                    return dict(
                        value,
                        selector=dict(selector, config=expected.model_validate(config)),
                    )
        return value

    @model_validator(mode="after")
    def _check_provider(self) -> Self:
        ref = self.connection_ref
        version, _, expected = _provider(ref.api_version, ref.kind)
        if (
            type(self.selector.config) is not expected
            or self.selector.schema_version != version
        ):
            raise ValueError(
                "Selector must match the table connection type and version"
            )
        return self


class TableSpec(Spec):
    candidate_end_time: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None,
        validation_alias="candidateEndTime",
        serialization_alias="candidateEndTime",
    )
    columns: Annotated[list[TableColumn], Field(max_length=256)]
    event_time: Annotated[str, Field(max_length=16384)] | None = Field(
        default=None, validation_alias="eventTime", serialization_alias="eventTime"
    )
    feature_time_policy: Annotated[TableFeatureTimePolicy, Field(strict=False)] = Field(
        validation_alias="featureTimePolicy", serialization_alias="featureTimePolicy"
    )
    ingestion: TableIngestion | None = None
    primary_key: Annotated[str, Field(max_length=16384)] = Field(
        validation_alias="primaryKey", serialization_alias="primaryKey"
    )
    source: TableSource
    _nullable = frozenset(["candidate_end_time", "event_time", "ingestion"])


class TrainingRunAnchorsEvent(ControlModel):
    entity_relation: Annotated[
        str, Field(pattern="^[a-z0-9_-]+$", max_length=63, min_length=1)
    ] = Field(validation_alias="entityRelation", serialization_alias="entityRelation")
    table: Annotated[str, Field(pattern="^[a-z0-9_-]+$", max_length=63, min_length=1)]


class TrainingRunAnchors(ControlModel):
    end: Annotated[str, Field(max_length=16384)]
    event: TrainingRunAnchorsEvent | None = None
    start: Annotated[str, Field(max_length=16384)]
    step: (
        Annotated[str, Field(pattern="^0*[1-9][0-9]*(m|h|d|mo)$", max_length=16384)]
        | None
    ) = None
    _nullable = frozenset(["event", "step"])


class TrainingRunEvaluationMode(StrEnum):
    FULL = "Full"
    VALIDATION_ONLY = "ValidationOnly"


class TrainingRunForecast(ControlModel):
    forecast_length: Annotated[int, Field(ge=0.0, le=4294967295)] | None = Field(
        default=None,
        validation_alias="forecastLength",
        serialization_alias="forecastLength",
    )
    lag_timesteps: Annotated[int, Field(ge=0.0, le=4294967295)] | None = Field(
        default=None,
        validation_alias="lagTimesteps",
        serialization_alias="lagTimesteps",
    )
    year_over_year: bool | None = Field(
        default=None,
        validation_alias="yearOverYear",
        serialization_alias="yearOverYear",
    )
    _nullable = frozenset(["forecast_length", "lag_timesteps", "year_over_year"])


class TrainingRunGraphSnapshotSourceExpectedOutput(ControlModel):
    artifact_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="artifactDigest",
        serialization_alias="artifactDigest",
    )
    data_identity: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="dataIdentity",
        serialization_alias="dataIdentity",
    )
    uid: Annotated[str, Field(max_length=128, min_length=1)] | None = None
    _nullable = frozenset(["artifact_digest", "data_identity", "uid"])


class TrainingRunGraphSnapshotSourceExpected(ControlModel):
    output: TrainingRunGraphSnapshotSourceExpectedOutput | None = None
    producer_uid: Annotated[str, Field(max_length=128, min_length=1)] | None = Field(
        default=None, validation_alias="producerUid", serialization_alias="producerUid"
    )
    _nullable = frozenset(["output", "producer_uid"])


class TrainingRunGraphSnapshotSourceKind(StrEnum):
    SNAPSHOT_PREPARATION = "SnapshotPreparation"
    GRAPH_SNAPSHOT = "GraphSnapshot"


class TrainingRunGraphSnapshotSource(ControlModel):
    expected: TrainingRunGraphSnapshotSourceExpected | None = None
    kind: Annotated[TrainingRunGraphSnapshotSourceKind, Field(strict=False)]
    name: Annotated[str, Field(max_length=253, min_length=1)]
    _nullable = frozenset(["expected"])


class TrainingRunMaterializationPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class TrainingRunModelFamily(StrEnum):
    HETERO_COUNT_TIME_V2 = "HeteroCountTimeV2"
    INDEPENDENT_TEMPORAL_V1 = "IndependentTemporalV1"


class TrainingRunModelFanoutByEdge(ControlModel):
    edge_type_id: Annotated[int, Field(ge=0.0, le=4294967295)] = Field(
        validation_alias="edgeTypeId", serialization_alias="edgeTypeId"
    )
    fanout: Annotated[
        list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
        Field(max_length=256),
    ]


class TrainingRunModelLinkTrainingExperts(ControlModel):
    context_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="contextWeight",
        serialization_alias="contextWeight",
    )
    discovery: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    discovery_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="discoveryWeight",
        serialization_alias="discoveryWeight",
    )
    peer_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None, validation_alias="peerWeight", serialization_alias="peerWeight"
    )
    recency_scale: Annotated[int, Field(ge=1.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="recencyScale",
        serialization_alias="recencyScale",
    )
    repeat: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    repeat_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="repeatWeight",
        serialization_alias="repeatWeight",
    )
    seasonality: Annotated[float, Field(ge=0.0, le=1.0)] | None = None


class TrainingRunModelLinkTrainingLoss(StrEnum):
    BINARY_CROSS_ENTROPY_WITH_LOGITS = "BinaryCrossEntropyWithLogits"
    BPR_WITH_BCE = "BprWithBce"


class TrainingRunModelLinkTrainingNegativeSampling(StrEnum):
    UNIFORM = "Uniform"
    MIXED_HARD = "MixedHard"
    UNIFORM_ELIGIBLE = "UniformEligible"
    STRATIFIED = "Stratified"


class TrainingRunModelLinkTrainingPairFeatures(StrEnum):
    HISTORY_V1 = "HistoryV1"


class TrainingRunModelLinkTraining(ControlModel):
    exclude_seen: bool | None = Field(
        default=None, validation_alias="excludeSeen", serialization_alias="excludeSeen"
    )
    experts: TrainingRunModelLinkTrainingExperts | None = None
    hard_pool_size: Annotated[int, Field(ge=2.0, le=32.0)] | None = Field(
        default=None,
        validation_alias="hardPoolSize",
        serialization_alias="hardPoolSize",
    )
    loss: Annotated[TrainingRunModelLinkTrainingLoss, Field(strict=False)] | None = None
    negative_sampling: (
        Annotated[TrainingRunModelLinkTrainingNegativeSampling, Field(strict=False)]
        | None
    ) = Field(
        default=None,
        validation_alias="negativeSampling",
        serialization_alias="negativeSampling",
    )
    pair_features: (
        Annotated[TrainingRunModelLinkTrainingPairFeatures, Field(strict=False)] | None
    ) = Field(
        default=None,
        validation_alias="pairFeatures",
        serialization_alias="pairFeatures",
    )
    _nullable = frozenset(
        ["experts", "hard_pool_size", "loss", "negative_sampling", "pair_features"]
    )


class TrainingRunModelRelationVisibilityTargetRelation(StrEnum):
    MASKED = "Masked"
    HISTORICAL_ONLY = "HistoricalOnly"


class TrainingRunModelRelationVisibility(ControlModel):
    target_relation: Annotated[
        TrainingRunModelRelationVisibilityTargetRelation, Field(strict=False)
    ] = Field(validation_alias="targetRelation", serialization_alias="targetRelation")


class TrainingRunModelTemporalStrategy(StrEnum):
    UNIFORM = "Uniform"
    LAST = "Last"


class TrainingRunModelValidationMetric(StrEnum):
    TASK_LOSS = "TaskLoss"
    MAE = "Mae"
    NDCG_AT_K = "NdcgAtK"
    RECALL_AT_K = "RecallAtK"


class TrainingRunModel(ControlModel):
    batch_size: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="batchSize", serialization_alias="batchSize"
    )
    dropout: float
    early_stopping_min_delta: Annotated[float, Field(ge=0.0)] | None = Field(
        default=None,
        validation_alias="earlyStoppingMinDelta",
        serialization_alias="earlyStoppingMinDelta",
    )
    early_stopping_patience: Annotated[int, Field(ge=-2147483648, le=2147483647)] = (
        Field(
            validation_alias="earlyStoppingPatience",
            serialization_alias="earlyStoppingPatience",
        )
    )
    family: Annotated[TrainingRunModelFamily, Field(strict=False)] | None = None
    fanout: Annotated[
        list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
        Field(max_length=256),
    ]
    fanout_by_edge: (
        Annotated[list[TrainingRunModelFanoutByEdge], Field(max_length=512)] | None
    ) = Field(
        default=None,
        validation_alias="fanoutByEdge",
        serialization_alias="fanoutByEdge",
    )
    hidden_dimension: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="hiddenDimension", serialization_alias="hiddenDimension"
    )
    layers: Annotated[int, Field(ge=-2147483648, le=2147483647)]
    learning_rate: float = Field(
        validation_alias="learningRate", serialization_alias="learningRate"
    )
    link_training: TrainingRunModelLinkTraining | None = Field(
        default=None,
        validation_alias="linkTraining",
        serialization_alias="linkTraining",
    )
    max_epochs: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxEpochs", serialization_alias="maxEpochs"
    )
    relation_visibility: TrainingRunModelRelationVisibility | None = Field(
        default=None,
        validation_alias="relationVisibility",
        serialization_alias="relationVisibility",
    )
    report_ranking_metrics: bool | None = Field(
        default=None,
        validation_alias="reportRankingMetrics",
        serialization_alias="reportRankingMetrics",
    )
    temporal_strategy: Annotated[
        TrainingRunModelTemporalStrategy, Field(strict=False)
    ] = Field(
        validation_alias="temporalStrategy", serialization_alias="temporalStrategy"
    )
    validation_interval_steps: (
        Annotated[int, Field(ge=1.0, le=18446744073709551615)] | None
    ) = Field(
        default=None,
        validation_alias="validationIntervalSteps",
        serialization_alias="validationIntervalSteps",
    )
    validation_metric: (
        Annotated[TrainingRunModelValidationMetric, Field(strict=False)] | None
    ) = Field(
        default=None,
        validation_alias="validationMetric",
        serialization_alias="validationMetric",
    )
    _nullable = frozenset(
        [
            "early_stopping_min_delta",
            "fanout_by_edge",
            "link_training",
            "relation_visibility",
            "report_ranking_metrics",
            "validation_interval_steps",
            "validation_metric",
        ]
    )


class TrainingRunPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class TrainingRunSplitType(StrEnum):
    TEMPORAL_RATIO = "TemporalRatio"
    HASH_RATIO = "HashRatio"


class TrainingRunSplit(ControlModel):
    test: float
    train: float
    type: Annotated[TrainingRunSplitType, Field(strict=False)]
    validation: float


class TrainingRunSpec(Spec):
    anchors: TrainingRunAnchors | None = None
    cpu_workers: Annotated[int, Field(ge=0.0, le=4294967295)] | None = Field(
        default=None, validation_alias="cpuWorkers", serialization_alias="cpuWorkers"
    )
    evaluation_mode: (
        Annotated[TrainingRunEvaluationMode, Field(strict=False)] | None
    ) = Field(
        default=None,
        validation_alias="evaluationMode",
        serialization_alias="evaluationMode",
    )
    forecast: TrainingRunForecast | None = None
    graph_snapshot_source: TrainingRunGraphSnapshotSource = Field(
        validation_alias="graphSnapshotSource",
        serialization_alias="graphSnapshotSource",
    )
    materialization_placement_template_ref: (
        TrainingRunMaterializationPlacementTemplateRef | None
    ) = Field(
        default=None,
        validation_alias="materializationPlacementTemplateRef",
        serialization_alias="materializationPlacementTemplateRef",
    )
    model: TrainingRunModel
    placement_template_ref: TrainingRunPlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    query_ref: ResourceRef = Field(
        validation_alias="queryRef", serialization_alias="queryRef"
    )
    resources: ResourceRequirements
    seed: Annotated[str, Field(max_length=16384)]
    split: TrainingRunSplit
    _nullable = frozenset(
        [
            "anchors",
            "cpu_workers",
            "evaluation_mode",
            "forecast",
            "materialization_placement_template_ref",
            "placement_template_ref",
        ]
    )


class TrainingStudyConstraintBaseline(StrEnum):
    PERSONAL_FREQUENCY = "PersonalFrequency"


class TrainingStudyConstraintMetric(StrEnum):
    VALIDATION_NDCG_AT_K = "ValidationNdcgAtK"
    VALIDATION_REPEAT_RECALL_AT_K = "ValidationRepeatRecallAtK"
    VALIDATION_DISCOVERY_RECALL_AT_K = "ValidationDiscoveryRecallAtK"
    VALIDATION_REPEAT_PRECISION_AT_K = "ValidationRepeatPrecisionAtK"
    VALIDATION_DISCOVERY_PRECISION_AT_K = "ValidationDiscoveryPrecisionAtK"
    VALIDATION_REPEAT_SHARE_AT_K = "ValidationRepeatShareAtK"
    VALIDATION_DISCOVERY_SHARE_AT_K = "ValidationDiscoveryShareAtK"


class TrainingStudyConstraint(ControlModel):
    baseline: Annotated[TrainingStudyConstraintBaseline, Field(strict=False)] | None = (
        None
    )
    max: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    metric: Annotated[TrainingStudyConstraintMetric, Field(strict=False)]
    min: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    min_ratio: Annotated[float, Field(ge=0.0)] | None = Field(
        default=None, validation_alias="minRatio", serialization_alias="minRatio"
    )
    _nullable = frozenset(["baseline", "max", "min", "min_ratio"])


class TrainingStudyControlDeleteChildrenChildren(ControlModel):
    name: Annotated[str, Field(max_length=253)]
    uid: Annotated[str, Field(max_length=128)]


class TrainingStudyControlDeleteChildren(ControlModel):
    children: Annotated[
        list[TrainingStudyControlDeleteChildrenChildren], Field(max_length=16)
    ]
    request_id: Annotated[str, Field(max_length=64, min_length=8)] = Field(
        validation_alias="requestId", serialization_alias="requestId"
    )
    reviewed_resource_version: Annotated[str, Field(max_length=128, min_length=1)] = (
        Field(
            validation_alias="reviewedResourceVersion",
            serialization_alias="reviewedResourceVersion",
        )
    )
    study_uid: Annotated[str, Field(max_length=128, min_length=1)] = Field(
        validation_alias="studyUid", serialization_alias="studyUid"
    )


class TrainingStudyControl(ControlModel):
    delete_children: TrainingStudyControlDeleteChildren = Field(
        validation_alias="deleteChildren", serialization_alias="deleteChildren"
    )


class TrainingStudyGridExpertPlan(ControlModel):
    context_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="contextWeight",
        serialization_alias="contextWeight",
    )
    discovery: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    discovery_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="discoveryWeight",
        serialization_alias="discoveryWeight",
    )
    peer_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None, validation_alias="peerWeight", serialization_alias="peerWeight"
    )
    recency_scale: Annotated[int, Field(ge=1.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="recencyScale",
        serialization_alias="recencyScale",
    )
    repeat: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    repeat_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="repeatWeight",
        serialization_alias="repeatWeight",
    )
    seasonality: Annotated[float, Field(ge=0.0, le=1.0)] | None = None


class TrainingStudyGridSamplingPlanFanoutByEdge(ControlModel):
    edge_type_id: Annotated[int, Field(ge=0.0, le=4294967295)] = Field(
        validation_alias="edgeTypeId", serialization_alias="edgeTypeId"
    )
    fanout: Annotated[
        list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
        Field(max_length=256),
    ]


class TrainingStudyGridSamplingPlan(ControlModel):
    fanout: Annotated[
        list[Annotated[int, Field(ge=-2147483648, le=2147483647)]], Field(max_length=3)
    ]
    fanout_by_edge: (
        Annotated[list[TrainingStudyGridSamplingPlanFanoutByEdge], Field(max_length=16)]
        | None
    ) = Field(
        default=None,
        validation_alias="fanoutByEdge",
        serialization_alias="fanoutByEdge",
    )
    layers: Annotated[int, Field(ge=-2147483648, le=2147483647)]
    _nullable = frozenset(["fanout_by_edge"])


class TrainingStudyGridTemporalStrategie(StrEnum):
    UNIFORM = "Uniform"
    LAST = "Last"


class TrainingStudyGridValidationMetric(StrEnum):
    TASK_LOSS = "TaskLoss"
    MAE = "Mae"
    NDCG_AT_K = "NdcgAtK"
    RECALL_AT_K = "RecallAtK"


class TrainingStudyGrid(ControlModel):
    batch_sizes: (
        Annotated[
            list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
            Field(max_length=16),
        ]
        | None
    ) = Field(
        default=None, validation_alias="batchSizes", serialization_alias="batchSizes"
    )
    dropouts: Annotated[list[float], Field(max_length=16)] | None = None
    early_stopping_patiences: (
        Annotated[
            list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
            Field(max_length=16),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="earlyStoppingPatiences",
        serialization_alias="earlyStoppingPatiences",
    )
    expert_plans: (
        Annotated[list[TrainingStudyGridExpertPlan], Field(max_length=16)] | None
    ) = Field(
        default=None, validation_alias="expertPlans", serialization_alias="expertPlans"
    )
    hidden_dimensions: (
        Annotated[
            list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
            Field(max_length=16),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="hiddenDimensions",
        serialization_alias="hiddenDimensions",
    )
    learning_rates: Annotated[list[float], Field(max_length=16)] | None = Field(
        default=None,
        validation_alias="learningRates",
        serialization_alias="learningRates",
    )
    max_epochs: (
        Annotated[
            list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
            Field(max_length=16),
        ]
        | None
    ) = Field(
        default=None, validation_alias="maxEpochs", serialization_alias="maxEpochs"
    )
    sampling_plans: (
        Annotated[list[TrainingStudyGridSamplingPlan], Field(max_length=16)] | None
    ) = Field(
        default=None,
        validation_alias="samplingPlans",
        serialization_alias="samplingPlans",
    )
    temporal_strategies: (
        Annotated[
            list[Annotated[TrainingStudyGridTemporalStrategie, Field(strict=False)]],
            Field(max_length=16),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="temporalStrategies",
        serialization_alias="temporalStrategies",
    )
    validation_metrics: (
        Annotated[
            list[Annotated[TrainingStudyGridValidationMetric, Field(strict=False)]],
            Field(max_length=16),
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="validationMetrics",
        serialization_alias="validationMetrics",
    )


class TrainingStudyObjective(StrEnum):
    VALIDATION_MAE = "ValidationMae"
    VALIDATION_MSE = "ValidationMse"
    VALIDATION_LOSS = "ValidationLoss"
    VALIDATION_ACCURACY = "ValidationAccuracy"
    VALIDATION_NDCG_AT_K = "ValidationNdcgAtK"
    VALIDATION_RECALL_AT_K = "ValidationRecallAtK"
    VALIDATION_REPEAT_RECALL_AT_K = "ValidationRepeatRecallAtK"
    VALIDATION_DISCOVERY_RECALL_AT_K = "ValidationDiscoveryRecallAtK"
    VALIDATION_REPEAT_PRECISION_AT_K = "ValidationRepeatPrecisionAtK"
    VALIDATION_DISCOVERY_PRECISION_AT_K = "ValidationDiscoveryPrecisionAtK"
    VALIDATION_REPEAT_SHARE_AT_K = "ValidationRepeatShareAtK"
    VALIDATION_DISCOVERY_SHARE_AT_K = "ValidationDiscoveryShareAtK"


class TrainingStudyTemplateAnchorsEvent(ControlModel):
    entity_relation: Annotated[
        str, Field(pattern="^[a-z0-9_-]+$", max_length=63, min_length=1)
    ] = Field(validation_alias="entityRelation", serialization_alias="entityRelation")
    table: Annotated[str, Field(pattern="^[a-z0-9_-]+$", max_length=63, min_length=1)]


class TrainingStudyTemplateAnchors(ControlModel):
    end: Annotated[str, Field(max_length=16384)]
    event: TrainingStudyTemplateAnchorsEvent | None = None
    start: Annotated[str, Field(max_length=16384)]
    step: (
        Annotated[str, Field(pattern="^0*[1-9][0-9]*(m|h|d|mo)$", max_length=16384)]
        | None
    ) = None
    _nullable = frozenset(["event", "step"])


class TrainingStudyTemplateForecast(ControlModel):
    forecast_length: Annotated[int, Field(ge=0.0, le=4294967295)] | None = Field(
        default=None,
        validation_alias="forecastLength",
        serialization_alias="forecastLength",
    )
    lag_timesteps: Annotated[int, Field(ge=0.0, le=4294967295)] | None = Field(
        default=None,
        validation_alias="lagTimesteps",
        serialization_alias="lagTimesteps",
    )
    year_over_year: bool | None = Field(
        default=None,
        validation_alias="yearOverYear",
        serialization_alias="yearOverYear",
    )
    _nullable = frozenset(["forecast_length", "lag_timesteps", "year_over_year"])


class TrainingStudyTemplateGraphSnapshotSourceExpectedOutput(ControlModel):
    artifact_digest: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="artifactDigest",
        serialization_alias="artifactDigest",
    )
    data_identity: (
        Annotated[str, Field(pattern="^sha256:[0-9a-f]{64}$", max_length=71)] | None
    ) = Field(
        default=None,
        validation_alias="dataIdentity",
        serialization_alias="dataIdentity",
    )
    uid: Annotated[str, Field(max_length=128, min_length=1)] | None = None
    _nullable = frozenset(["artifact_digest", "data_identity", "uid"])


class TrainingStudyTemplateGraphSnapshotSourceExpected(ControlModel):
    output: TrainingStudyTemplateGraphSnapshotSourceExpectedOutput | None = None
    producer_uid: Annotated[str, Field(max_length=128, min_length=1)] | None = Field(
        default=None, validation_alias="producerUid", serialization_alias="producerUid"
    )
    _nullable = frozenset(["output", "producer_uid"])


class TrainingStudyTemplateGraphSnapshotSourceKind(StrEnum):
    SNAPSHOT_PREPARATION = "SnapshotPreparation"
    GRAPH_SNAPSHOT = "GraphSnapshot"


class TrainingStudyTemplateGraphSnapshotSource(ControlModel):
    expected: TrainingStudyTemplateGraphSnapshotSourceExpected | None = None
    kind: Annotated[TrainingStudyTemplateGraphSnapshotSourceKind, Field(strict=False)]
    name: Annotated[str, Field(max_length=253, min_length=1)]
    _nullable = frozenset(["expected"])


class TrainingStudyTemplateMaterializationPlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class TrainingStudyTemplateModelFamily(StrEnum):
    HETERO_COUNT_TIME_V2 = "HeteroCountTimeV2"
    INDEPENDENT_TEMPORAL_V1 = "IndependentTemporalV1"


class TrainingStudyTemplateModelFanoutByEdge(ControlModel):
    edge_type_id: Annotated[int, Field(ge=0.0, le=4294967295)] = Field(
        validation_alias="edgeTypeId", serialization_alias="edgeTypeId"
    )
    fanout: Annotated[
        list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
        Field(max_length=256),
    ]


class TrainingStudyTemplateModelLinkTrainingExperts(ControlModel):
    context_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="contextWeight",
        serialization_alias="contextWeight",
    )
    discovery: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    discovery_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="discoveryWeight",
        serialization_alias="discoveryWeight",
    )
    peer_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None, validation_alias="peerWeight", serialization_alias="peerWeight"
    )
    recency_scale: Annotated[int, Field(ge=1.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="recencyScale",
        serialization_alias="recencyScale",
    )
    repeat: Annotated[float, Field(ge=0.0, le=1.0)] | None = None
    repeat_weight: Annotated[int, Field(ge=0.0, le=4000.0)] | None = Field(
        default=None,
        validation_alias="repeatWeight",
        serialization_alias="repeatWeight",
    )
    seasonality: Annotated[float, Field(ge=0.0, le=1.0)] | None = None


class TrainingStudyTemplateModelLinkTrainingLoss(StrEnum):
    BINARY_CROSS_ENTROPY_WITH_LOGITS = "BinaryCrossEntropyWithLogits"
    BPR_WITH_BCE = "BprWithBce"


class TrainingStudyTemplateModelLinkTrainingNegativeSampling(StrEnum):
    UNIFORM = "Uniform"
    MIXED_HARD = "MixedHard"
    UNIFORM_ELIGIBLE = "UniformEligible"
    STRATIFIED = "Stratified"


class TrainingStudyTemplateModelLinkTrainingPairFeatures(StrEnum):
    HISTORY_V1 = "HistoryV1"


class TrainingStudyTemplateModelLinkTraining(ControlModel):
    exclude_seen: bool | None = Field(
        default=None, validation_alias="excludeSeen", serialization_alias="excludeSeen"
    )
    experts: TrainingStudyTemplateModelLinkTrainingExperts | None = None
    hard_pool_size: Annotated[int, Field(ge=2.0, le=32.0)] | None = Field(
        default=None,
        validation_alias="hardPoolSize",
        serialization_alias="hardPoolSize",
    )
    loss: (
        Annotated[TrainingStudyTemplateModelLinkTrainingLoss, Field(strict=False)]
        | None
    ) = None
    negative_sampling: (
        Annotated[
            TrainingStudyTemplateModelLinkTrainingNegativeSampling, Field(strict=False)
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="negativeSampling",
        serialization_alias="negativeSampling",
    )
    pair_features: (
        Annotated[
            TrainingStudyTemplateModelLinkTrainingPairFeatures, Field(strict=False)
        ]
        | None
    ) = Field(
        default=None,
        validation_alias="pairFeatures",
        serialization_alias="pairFeatures",
    )
    _nullable = frozenset(
        ["experts", "hard_pool_size", "loss", "negative_sampling", "pair_features"]
    )


class TrainingStudyTemplateModelRelationVisibilityTargetRelation(StrEnum):
    MASKED = "Masked"
    HISTORICAL_ONLY = "HistoricalOnly"


class TrainingStudyTemplateModelRelationVisibility(ControlModel):
    target_relation: Annotated[
        TrainingStudyTemplateModelRelationVisibilityTargetRelation, Field(strict=False)
    ] = Field(validation_alias="targetRelation", serialization_alias="targetRelation")


class TrainingStudyTemplateModelTemporalStrategy(StrEnum):
    UNIFORM = "Uniform"
    LAST = "Last"


class TrainingStudyTemplateModelValidationMetric(StrEnum):
    TASK_LOSS = "TaskLoss"
    MAE = "Mae"
    NDCG_AT_K = "NdcgAtK"
    RECALL_AT_K = "RecallAtK"


class TrainingStudyTemplateModel(ControlModel):
    batch_size: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="batchSize", serialization_alias="batchSize"
    )
    dropout: float
    early_stopping_min_delta: Annotated[float, Field(ge=0.0)] | None = Field(
        default=None,
        validation_alias="earlyStoppingMinDelta",
        serialization_alias="earlyStoppingMinDelta",
    )
    early_stopping_patience: Annotated[int, Field(ge=-2147483648, le=2147483647)] = (
        Field(
            validation_alias="earlyStoppingPatience",
            serialization_alias="earlyStoppingPatience",
        )
    )
    family: Annotated[TrainingStudyTemplateModelFamily, Field(strict=False)] | None = (
        None
    )
    fanout: Annotated[
        list[Annotated[int, Field(ge=-2147483648, le=2147483647)]],
        Field(max_length=256),
    ]
    fanout_by_edge: (
        Annotated[list[TrainingStudyTemplateModelFanoutByEdge], Field(max_length=512)]
        | None
    ) = Field(
        default=None,
        validation_alias="fanoutByEdge",
        serialization_alias="fanoutByEdge",
    )
    hidden_dimension: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="hiddenDimension", serialization_alias="hiddenDimension"
    )
    layers: Annotated[int, Field(ge=-2147483648, le=2147483647)]
    learning_rate: float = Field(
        validation_alias="learningRate", serialization_alias="learningRate"
    )
    link_training: TrainingStudyTemplateModelLinkTraining | None = Field(
        default=None,
        validation_alias="linkTraining",
        serialization_alias="linkTraining",
    )
    max_epochs: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxEpochs", serialization_alias="maxEpochs"
    )
    relation_visibility: TrainingStudyTemplateModelRelationVisibility | None = Field(
        default=None,
        validation_alias="relationVisibility",
        serialization_alias="relationVisibility",
    )
    report_ranking_metrics: bool | None = Field(
        default=None,
        validation_alias="reportRankingMetrics",
        serialization_alias="reportRankingMetrics",
    )
    temporal_strategy: Annotated[
        TrainingStudyTemplateModelTemporalStrategy, Field(strict=False)
    ] = Field(
        validation_alias="temporalStrategy", serialization_alias="temporalStrategy"
    )
    validation_interval_steps: (
        Annotated[int, Field(ge=1.0, le=18446744073709551615)] | None
    ) = Field(
        default=None,
        validation_alias="validationIntervalSteps",
        serialization_alias="validationIntervalSteps",
    )
    validation_metric: (
        Annotated[TrainingStudyTemplateModelValidationMetric, Field(strict=False)]
        | None
    ) = Field(
        default=None,
        validation_alias="validationMetric",
        serialization_alias="validationMetric",
    )
    _nullable = frozenset(
        [
            "early_stopping_min_delta",
            "fanout_by_edge",
            "link_training",
            "relation_visibility",
            "report_ranking_metrics",
            "validation_interval_steps",
            "validation_metric",
        ]
    )


class TrainingStudyTemplatePlacementTemplateRef(ControlModel):
    name: Annotated[
        str,
        Field(pattern="^[a-z0-9]([-a-z0-9]*[a-z0-9])?$", max_length=63, min_length=1),
    ]


class TrainingStudyTemplateSplitType(StrEnum):
    TEMPORAL_RATIO = "TemporalRatio"
    HASH_RATIO = "HashRatio"


class TrainingStudyTemplateSplit(ControlModel):
    test: float
    train: float
    type: Annotated[TrainingStudyTemplateSplitType, Field(strict=False)]
    validation: float


class TrainingStudyTemplate(ControlModel):
    anchors: TrainingStudyTemplateAnchors | None = None
    cpu_workers: Annotated[int, Field(ge=0.0, le=4294967295)] | None = Field(
        default=None, validation_alias="cpuWorkers", serialization_alias="cpuWorkers"
    )
    forecast: TrainingStudyTemplateForecast | None = None
    graph_snapshot_source: TrainingStudyTemplateGraphSnapshotSource = Field(
        validation_alias="graphSnapshotSource",
        serialization_alias="graphSnapshotSource",
    )
    materialization_placement_template_ref: (
        TrainingStudyTemplateMaterializationPlacementTemplateRef | None
    ) = Field(
        default=None,
        validation_alias="materializationPlacementTemplateRef",
        serialization_alias="materializationPlacementTemplateRef",
    )
    model: TrainingStudyTemplateModel
    placement_template_ref: TrainingStudyTemplatePlacementTemplateRef | None = Field(
        default=None,
        validation_alias="placementTemplateRef",
        serialization_alias="placementTemplateRef",
    )
    query_ref: ResourceRef = Field(
        validation_alias="queryRef", serialization_alias="queryRef"
    )
    resources: ResourceRequirements
    split: TrainingStudyTemplateSplit
    _nullable = frozenset(
        [
            "anchors",
            "cpu_workers",
            "forecast",
            "materialization_placement_template_ref",
            "placement_template_ref",
        ]
    )


class TrainingStudySpec(Spec):
    constraints: (
        Annotated[list[TrainingStudyConstraint], Field(max_length=8)] | None
    ) = None
    control: TrainingStudyControl | None = None
    grid: TrainingStudyGrid
    max_concurrent_trials: (
        Annotated[int, Field(ge=-2147483648, le=2147483647)] | None
    ) = Field(
        default=None,
        validation_alias="maxConcurrentTrials",
        serialization_alias="maxConcurrentTrials",
    )
    max_trials: Annotated[int, Field(ge=-2147483648, le=2147483647)] = Field(
        validation_alias="maxTrials", serialization_alias="maxTrials"
    )
    objective: Annotated[TrainingStudyObjective, Field(strict=False)]
    seeds: Annotated[
        list[Annotated[str, Field(max_length=16384)]], Field(max_length=16)
    ]
    template: TrainingStudyTemplate
    _nullable = frozenset(["control"])
