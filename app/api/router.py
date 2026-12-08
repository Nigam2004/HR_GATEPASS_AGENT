from fastapi import APIRouter

from app.api.workflow import router as workflow_router
from app.api.auth import router as user_router
api_router = APIRouter()
api_router.include_router(workflow_router, tags=["Gate-pass workflow"])
api_router.include_router(user_router,tags=["user login & signup"])