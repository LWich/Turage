from fastapi import APIRouter

from ws.bosses import router as bosses_router


router = APIRouter(
    prefix='/ws'
)


router.include_router(bosses_router)
