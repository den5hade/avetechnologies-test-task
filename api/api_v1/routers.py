from fastapi import APIRouter
from api.api_v1.handlers.users import user_router

# Create main router
router = APIRouter(prefix="/api/v1")

# Include all routers without authentication middleware
router.include_router(user_router, prefix="/users", tags=["Users"])
