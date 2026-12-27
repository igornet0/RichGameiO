"""
Redis Database Client for RichGameiO
"""
import json
from typing import Optional, Any, Dict, Union
import redis.asyncio as redis
from redis.asyncio import Redis
import logging

from .base import DatabaseClient, DatabaseConfig, ConnectionError, QueryError

logger = logging.getLogger(__name__)


class RedisConfig(DatabaseConfig):
    """Redis specific configuration"""
    port: int = 6379
    db: int = 0
    decode_responses: bool = True
    socket_timeout: int = 5
    socket_connect_timeout: int = 5
    health_check_interval: int = 30


class RedisClient(DatabaseClient):
    """Redis database client"""
    
    def __init__(self, config: RedisConfig):
        super().__init__(config)
        self.client: Optional[Redis] = None
    
    async def connect(self) -> None:
        """Establish Redis connection"""
        try:
            # Build connection URL
            if self.config.password:
                url = f"redis://:{self.config.password}@{self.config.host}:{self.config.port}/{self.config.db}"
            else:
                url = f"redis://{self.config.host}:{self.config.port}/{self.config.db}"
            
            # Create client
            self.client = redis.from_url(
                url,
                decode_responses=self.config.decode_responses,
                socket_timeout=self.config.socket_timeout,
                socket_connect_timeout=self.config.socket_connect_timeout,
                health_check_interval=self.config.health_check_interval
            )
            
            # Test connection
            await self.health_check()
            self._connected = True
            
            logger.info(f"Connected to Redis: {self.config.host}:{self.config.port}")
            
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise ConnectionError(f"Redis connection failed: {e}")
    
    async def disconnect(self) -> None:
        """Close Redis connection"""
        if self.client:
            await self.client.close()
            self._connected = False
            logger.info("Redis connection closed")
    
    async def health_check(self) -> bool:
        """Check Redis health"""
        try:
            if not self.client:
                return False
                
            pong = await self.client.ping()
            return pong is True
            
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False
    
    def get_client(self) -> Redis:
        """Get Redis client"""
        if not self.client:
            raise ConnectionError("Redis not connected")
        return self.client
    
    # Cache operations
    async def set(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        """Set key-value pair"""
        try:
            if not self.client:
                raise ConnectionError("Redis not connected")
            
            # Serialize complex objects
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            
            return await self.client.set(key, value, ex=expire)
            
        except Exception as e:
            logger.error(f"Failed to set key {key}: {e}")
            raise QueryError(f"Set operation failed: {e}")
    
    async def get(self, key: str, default: Any = None) -> Any:
        """Get value by key"""
        try:
            if not self.client:
                raise ConnectionError("Redis not connected")
            
            value = await self.client.get(key)
            
            if value is None:
                return default
            
            # Try to deserialize JSON
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
                
        except Exception as e:
            logger.error(f"Failed to get key {key}: {e}")
            return default
    
    async def delete(self, *keys: str) -> int:
        """Delete keys"""
        try:
            if not self.client:
                raise ConnectionError("Redis not connected")
            
            return await self.client.delete(*keys)
            
        except Exception as e:
            logger.error(f"Failed to delete keys: {e}")
            raise QueryError(f"Delete operation failed: {e}")
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        try:
            if not self.client:
                raise ConnectionError("Redis not connected")
            
            return bool(await self.client.exists(key))
            
        except Exception as e:
            logger.error(f"Failed to check key existence: {e}")
            return False
    
    async def expire(self, key: str, seconds: int) -> bool:
        """Set key expiration"""
        try:
            if not self.client:
                raise ConnectionError("Redis not connected")
            
            return await self.client.expire(key, seconds)
            
        except Exception as e:
            logger.error(f"Failed to set expiration for key {key}: {e}")
            return False
    
    # Session operations
    async def set_session(self, session_id: str, data: Dict, expire: int = 3600) -> bool:
        """Set session data"""
        return await self.set(f"session:{session_id}", data, expire)
    
    async def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session data"""
        return await self.get(f"session:{session_id}")
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete session"""
        result = await self.delete(f"session:{session_id}")
        return result > 0
    
    # Game-specific operations
    async def set_user_cache(self, user_id: int, data: Dict, expire: int = 300) -> bool:
        """Cache user data"""
        return await self.set(f"user:{user_id}", data, expire)
    
    async def get_user_cache(self, user_id: int) -> Optional[Dict]:
        """Get cached user data"""
        return await self.get(f"user:{user_id}")
    
    async def set_leaderboard(self, leaderboard: List[Dict], expire: int = 60) -> bool:
        """Cache leaderboard data"""
        return await self.set("leaderboard", leaderboard, expire)
    
    async def get_leaderboard(self) -> Optional[List[Dict]]:
        """Get cached leaderboard"""
        return await self.get("leaderboard")


# Global instances
_mongodb_client: Optional[MongoDBClient] = None


async def init_mongodb(config: MongoDBConfig) -> None:
    """Initialize MongoDB client"""
    global _mongodb_client
    
    _mongodb_client = MongoDBClient(config)
    await _mongodb_client.connect()


async def close_mongodb() -> None:
    """Close MongoDB connection"""
    global _mongodb_client
    
    if _mongodb_client:
        await _mongodb_client.disconnect()


async def get_mongo_db() -> AsyncIOMotorDatabase:
    """Get MongoDB database (FastAPI dependency)"""
    if not _mongodb_client:
        raise ConnectionError("MongoDB not initialized")
    return _mongodb_client.get_database()


def get_mongo_client() -> MongoDBClient:
    """Get MongoDB client"""
    if not _mongodb_client:
        raise ConnectionError("MongoDB not initialized")
    return _mongodb_client

