from contextlib import asynccontextmanager
from typing import Dict, Optional
import time
import logging

from fastapi import FastAPI
from core.config import settings
from core.database_manager import db_manager
from api.api_v1.routers import router


# Configure logging
logging.basicConfig(level=getattr(logging, settings.log_level.upper()))
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        # Log application startup
        logger.info("Starting FastAPI application")
        logger.info(f"Project: {settings.api_title}")

        # Initialize database manager
        logger.info("Initializing database manager...")
        await db_manager.initialize()

        logger.info("Database manager initialized successfully")
        logger.info("FastAPI application started successfully")

        yield

        # Shutdown
        logger.info("Shutting down application")
        await db_manager.close_connections()
        logger.info("Database connections closed")


    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        raise

app = FastAPI(
    title=settings.api_title,
    openapi_url=f"{settings.openapi_url}/openapi.json",
    description=settings.api_description,
    version=settings.api_version,
    lifespan=lifespan
)


@router.get("/health")
async def health_check() -> dict:
    """
    Health check endpoint with database connectivity check.

    Returns:
        Health status with database connectivity information
    """


    health_status = {
        "status": "healthy",
        "service": settings.api_title,
        "timestamp": time.time()
    }

    # Check database connectivity
    try:
        redis_client = db_manager.get_client()
        if redis_client:
            # Simple ping to check Redis database is responsive
            await redis_client.ping()
            health_status["database"] = "connected"
        else:
            health_status["status"] = "unhealthy"
            health_status["database"] = "not_initialized"
    except Exception as e:
        logger.error(f"Health check database error: {e}")
        health_status["status"] = "unhealthy"
        health_status["database"] = "disconnected"
        health_status["error"] = str(e)

    return health_status


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": settings.api_title,
        "version": settings.api_version,
        "status": "running"
    }


app.include_router(router)