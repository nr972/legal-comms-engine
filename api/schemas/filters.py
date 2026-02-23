from datetime import date

from pydantic import BaseModel, Field

from api.schemas.communication_types import CommunicationType


class SearchFilters(BaseModel):
    communication_type: CommunicationType | None = None
    status: str | None = Field(None, pattern=r"^(draft|sent|final)$")
    author: str | None = None
    date_from: date | None = None
    date_to: date | None = None
    search: str | None = Field(None, max_length=255)
    skip: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=100)
