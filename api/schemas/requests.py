from typing import Any, Literal

from pydantic import BaseModel, Field

from api.schemas.communication_types import CommunicationType


class GenerateRequest(BaseModel):
    communication_type: CommunicationType
    fields: dict[str, Any] = Field(..., description="Fields for the selected communication type")
    author: str = Field(..., min_length=1, max_length=255, description="Author of the communication")
    recipient: str | None = Field(
        None, max_length=255, description="Recipient/counterparty (auto-detected from fields if omitted)"
    )


class EnhanceRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text to enhance")
    tone: Literal["formal", "firm", "conciliatory", "neutral", "urgent"] | None = Field(
        None, description="Desired tone for the communication"
    )
    jurisdiction: str | None = Field(
        None, description="Jurisdiction for language adaptation (e.g., 'California', 'UK', 'EU/GDPR')"
    )
