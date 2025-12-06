import logging
from typing import Optional
import redis.asyncio as aioredis
from core.config import settings


logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Manages single database connection for the application
    """
    
    def __init__(self):
        self.redis_client: Optional[aioredis.Redis] = None
    
    async def initialize(self) -> None:
        """
        Initialize Redis database connection
        """
        try:
            self.redis_client = aioredis.Redis(
                host=settings.redis_host,
                port=settings.redis_port,
                db=settings.redis_db,
                decode_responses=True,  # Automatically decode responses to strings
                encoding="utf-8"
            )
            
            # Test the connection
            await self.redis_client.ping()
            logger.info(
                f"Redis connection established successfully "
                f"(host={settings.redis_host}, port={settings.redis_port}, db={settings.redis_db})"
            )
        except Exception as e:
            logger.error(f"Failed to initialize Redis connection: {e}")
            raise
    
    async def close_connections(self) -> None:
        """
        Close Redis database connection
        """
        try:
            if self.redis_client:
                await self.redis_client.aclose()
                self.redis_client = None
                logger.info("Redis connection closed successfully")
        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")
    
    def get_client(self) -> Optional[aioredis.Redis]:
        """
        Get the Redis client instance
        """
        return self.redis_client


# Global database manager instance
db_manager = DatabaseManager()