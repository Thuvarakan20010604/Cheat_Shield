from pydantic import BaseModel, Field
from typing import List, Optional

class ExamPolicy(BaseModel):
    policyId: str = Field(..., min_length=1)
    version: int = Field(..., ge=1)

    startTime: int = Field(..., ge=0)
    endTime: int = Field(..., ge=0)

    allowedIPs: List[str] = Field(default_factory=list)
    serverIP: Optional[str] = None
    dnsIPs: List[str] = Field(default_factory=list)

    blockAllElse: bool = True
