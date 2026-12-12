from datetime import datetime
from typing import Any

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class DataChangeLogCreate(BaseModel):
    source_service: str
    source_event_id: str
    entity_type: str
    entity_id: str
    operation: str
    changed_fields: list[str]
    delta_payload: dict[str, Any]
    occurred_at: AwareDatetime


class DataChangeLog(DataChangeLogCreate):
    model_config = ConfigDict(from_attributes=True)

    change_id: int
    recorded_at: datetime

    