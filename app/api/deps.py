# Shared FastAPI dependencies (e.g. API-key check) that routes can require.
from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
import hashlib, hmac
from app.config import settings

# Reads X-API-Key field from the HTTP header
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def require_api_key(api_key: str | None = Depends(api_key_header)) -> None:
    if api_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key",
        )
    
    hashed_api_key = hashlib.sha256(api_key.encode()).hexdigest()
    if not hmac.compare_digest(hashed_api_key, settings.api_key_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
