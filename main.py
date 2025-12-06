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
        await logger.info("Starting FastAPI application")
        await logger.info(f"Project: {settings.PROJECT_NAME}")

        # Initialize database manager
        await logger.info("Initializing database manager...")
        await db_manager.initialize()

        await logger.info("Database manager initialized successfully")
        await logger.info("FastAPI application started successfully")

        yield

        # Shutdown
        await logger.info("Shutting down application")
        await db_manager.close_connections()
        await logger.info("Database connections closed")


    except Exception as e:
        await logger.error(f"Failed to start application: {e}")
        raise

app = FastAPI(
    title=settings.api_title,
    openapi_url=f"{settings.openapi_url}/openapi.json",
    description=settings.api_description,
    version=settings.api_version,
    lifespan=lifespan
)


app.include_router(router)