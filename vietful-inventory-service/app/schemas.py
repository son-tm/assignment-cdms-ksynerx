from typing import Any, Literal
from pydantic import BaseModel, ConfigDict

OutboundType = Literal["NotDefined", "FIFO", "LIFO", "FEFO", "LEFO"]
ChangeEventStatus = Literal["PENDING", "PROCESSING", "PROCESSED", "FAILED"]


class ProductModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    product_name: str
    sku: str
    outbound_type: OutboundType | None = None
    num_days_export_before_exp_date: int | None = None
    packing_note: str | None = None
    avatar_url: str | None = None
    is_physical: bool
    partner_sku: str | None = None
    color: str | None = None
    size: str | None = None
    description: str | None = None
    is_active: bool
    units: list[Any] | None = None
    country_of_origin: str | None = None


class ProductCreateModel(BaseModel):
    product_name: str
    sku: str
    outbound_type: OutboundType | None = "NotDefined"
    num_days_export_before_exp_date: int | None = None
    packing_note: str | None = None
    avatar_url: str | None = None
    is_physical: bool = True
    partner_sku: str | None = None
    color: str | None = None
    size: str | None = None
    description: str | None = None
    units: list[Any] | None = None
    country_of_origin: str | None = None


class ProductUpdateModel(BaseModel):
    product_name: str | None = None
    sku: str | None = None
    outbound_type: OutboundType | None = None
    num_days_export_before_exp_date: int | None = None
    packing_note: str | None = None
    avatar_url: str | None = None
    is_physical: bool | None = None
    partner_sku: str | None = None
    color: str | None = None
    size: str | None = None
    description: str | None = None
    units: list[Any] | None = None
    country_of_origin: str | None = None

class MarkAsProcessedBody(BaseModel):
    event_ids: list[str]