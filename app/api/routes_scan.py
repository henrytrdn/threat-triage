# The /scan endpoint (an APIRouter with route functions).
from fastapi import APIRouter, status, Depends
from app.schemas.scan import ScanRequest, ScanResponse
import uuid
from app.api.deps import require_api_key

router = APIRouter()

@router.post("/scan", dependencies=[Depends(require_api_key)], status_code=status.HTTP_202_ACCEPTED, response_model=ScanResponse)
def create_job(request: ScanRequest) -> ScanResponse:
    # checks if ScanRequest fits Pydantic model before proceeding
    return ScanResponse(job_id=uuid.uuid4(), status="queued")
