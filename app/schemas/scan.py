# Request/response shapes (Pydantic models) for the /scan endpoint.
from pydantic import BaseModel, ConfigDict, HttpUrl
from uuid import UUID
from typing import Literal

job_status = Literal["queued", "running", "done", "failed"]

class ScanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    url: HttpUrl

class ScanResponse(BaseModel):
    job_id: UUID 
    status: job_status