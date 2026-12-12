from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel

Severity = Literal["low", "moderate", "high", "critical"]
ReportStatus = Literal["unverified", "confirmed", "cleared"]

class ReportOut(BaseModel):
    id: int
    latitude: float
    longitude: float
    severity: Severity
    description: str
    image_url: Optional[str] = None
    status: ReportStatus
    created_at: datetime
