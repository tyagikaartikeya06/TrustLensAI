
from fastapi import APIRouter

from app.api.routes import health, messages, urls

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(
    health.router,
    tags=["System"]
)

api_router.include_router(
    messages.router,
    tags=["Message Analysis"]
)

api_router.include_router(
    urls.router,
    tags=["URL Analysis"]
)
