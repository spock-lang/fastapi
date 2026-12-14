from datetime import datetime
from decimal import Decimal
from enum import Enum

from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel


class Status(Enum):
    ACTIVE = "ACTIVE"


class Inner(BaseModel):
    created_at: datetime
    amount: Decimal


class Outer(BaseModel):
    ts: datetime
    nested: Inner
    mapping: dict[str, datetime]
    status: Status


def test_jsonable_encoder_applies_custom_encoder_to_basemodel_fields():
    dt = datetime(2025, 3, 14, 9, 26, 53)
    model = Outer(
        ts=dt,
        nested=Inner(created_at=dt, amount=Decimal("12.30")),
        mapping={"a": dt},
        status=Status.ACTIVE,
    )
    encoded = jsonable_encoder(
        model,
        custom_encoder={
            datetime: lambda d: d.strftime("%Y/%m/%d"),
            Decimal: lambda v: f"DEC:{v}",
            Status: lambda s: s.value.lower(),
        },
    )
    assert encoded == {
        "ts": "2025/03/14",
        "nested": {"created_at": "2025/03/14", "amount": "DEC:12.30"},
        "mapping": {"a": "2025/03/14"},
        "status": "active",
    }


def test_jsonable_encoder_applies_custom_encoder_to_arbitrary_type_in_basemodel():
    class CustomToken:
        def __init__(self, raw: str) -> None:
            self.raw = raw

    class Holder(BaseModel):
        model_config = {"arbitrary_types_allowed": True}
        token: CustomToken

    encoded = jsonable_encoder(
        Holder(token=CustomToken("abc")),
        custom_encoder={CustomToken: lambda t: f"tok:{t.raw}"},
    )
    assert encoded == {"token": "tok:abc"}
