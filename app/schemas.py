from pydantic import BaseModel, Field

class EventCreate(BaseModel):
    event_type: str = Field(min_length=3, max_length=150)
    version: int = Field(default=1, ge=1)
    aggregate_id: str = Field(min_length=1, max_length=255)
    payload: dict = {}
