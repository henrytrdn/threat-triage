# Entry point: create the FastAPI app and plug in the routers.
from fastapi import FastAPI
from app.api.routes_scan import router

app = FastAPI(title="Scan API")
app.include_router(router)