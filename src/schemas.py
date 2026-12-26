from typing import List, Optional
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="Employee IT question or support request")
    asset_id: Optional[str] = Field(None, description="Optional device Asset ID for hardware issues")


class AskResponse(BaseModel):
    answer: str
    source_references: List[str] = []
    ticket_draft_id: Optional[str] = None


class TicketActionResponse(BaseModel):
    ticket_id: str
    status: str
    message: str
