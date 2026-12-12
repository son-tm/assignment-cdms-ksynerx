from fastapi import APIRouter
from app.api.v1.change_logs import router as change_logs_router


api_router = APIRouter()
api_router.include_router(change_logs_router)

