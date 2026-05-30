from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from src.api.deps import get_routing_service, require_api_key
from src.application.routing.service import RoutingService
from src.infrastructure.ollama.adapter import ollama_tags_to_openai

router = APIRouter()


@router.get("/models")
async def list_models(
    _key: str = Depends(require_api_key),
    routing: RoutingService = Depends(get_routing_service),
) -> JSONResponse:
    response = await routing.list_models()
    return JSONResponse(content=ollama_tags_to_openai(response.json()))
