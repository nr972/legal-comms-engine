from datetime import datetime

from pydantic import BaseModel

from api.schemas.communication_types import CommunicationType


class TemplateInfo(BaseModel):
    type_key: CommunicationType
    display_name: str
    description: str


class TemplateSchema(BaseModel):
    type_key: CommunicationType
    display_name: str
    json_schema: dict


class GenerateResponse(BaseModel):
    id: str
    communication_type: CommunicationType
    filename: str
    recipient: str | None
    author: str
    status: str
    created_at: datetime
    download_url: str


class LogEntry(BaseModel):
    id: str
    communication_type: CommunicationType
    recipient: str | None
    author: str
    status: str
    created_at: datetime
    updated_at: datetime
    filename: str
    summary: str | None
    claude_enhanced: bool

    model_config = {"from_attributes": True}


class LogListResponse(BaseModel):
    total: int
    items: list[LogEntry]


class EnhanceResponse(BaseModel):
    enhanced_text: str
