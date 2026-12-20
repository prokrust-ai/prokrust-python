"""Validation shared by generated control models and both clients."""

from typing import ClassVar, Self

from google.protobuf.json_format import MessageToDict
from pydantic import BaseModel, ConfigDict, ValidationInfo, field_validator

from ._common import check_value
from .api.v1alpha1.service_pb2 import Resource


class ControlModel(BaseModel):
    """Fields accept Python names and exact wire aliases. Omission differs from null."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        allow_inf_nan=False,
        validate_assignment=True,
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
        hide_input_in_errors=True,
    )
    _nullable: ClassVar[frozenset[str]] = frozenset()

    @field_validator("*", mode="before")
    @classmethod
    def _check_null(cls, value, info: ValidationInfo):
        if value is None and info.field_name not in cls._nullable:
            raise ValueError("Omit this field instead of setting it to null")
        return value


def _normalize(value):
    # Struct stores integers as doubles. Reject lossy values before converting.
    if isinstance(value, list):
        return [_normalize(v) for v in value]
    if isinstance(value, dict):
        return {k: _normalize(v) for k, v in value.items()}
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


class Spec(ControlModel):
    """A full resource specification, without metadata or status."""

    @classmethod
    def from_resource(cls, resource: Resource) -> Self:
        """Decode a returned spec, checking every field before use."""
        if not resource.HasField("spec"):
            raise ValueError("Missing resource spec")
        data = MessageToDict(resource.spec)
        check_value(data)
        return cls.model_validate(_normalize(data))


def checked_fields(value: ControlModel, expected: type[ControlModel]) -> dict:
    """Recheck mutable containers and model copies at the request boundary."""
    if type(value) is not expected:
        raise TypeError(f"Expected {expected.__name__}")
    data = value.model_dump(
        mode="json", exclude_unset=True, by_alias=True, warnings="error"
    )
    # Recheck provider identity too. Two connector types can have identical JSON.
    if expected.model_validate(data) != value:
        raise ValueError("Spec does not match its wire representation")
    return data
