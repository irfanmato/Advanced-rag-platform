
from fastapi import FastAPI

from app.api.v1.documents import router as documents_router
from app.api.v1.health import router as health_router
from app.api.v1.search import router as search_router

app = FastAPI(
    title="Enterprise Knowledge Intelligence Platform",
    description="An Advanced RAG Platform",
    version="1.0.0",
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "message": "Welcome to Enterprise Knowledge Intelligence Platform",
        "status": "running",
    }

