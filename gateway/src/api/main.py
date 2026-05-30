from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.admin.router import router as admin_router
from src.api.deps import get_routing_service
from src.api.v1 import chat, metrics, models


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await get_routing_service().aclose()


app = FastAPI(title="Ollama Gateway", version="0.1.0", lifespan=lifespan)

app.include_router(admin_router)
app.include_router(chat.router, prefix="/v1")
app.include_router(models.router, prefix="/v1")
app.include_router(metrics.router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
