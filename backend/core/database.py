"""
Database configuration and initialization for RichGameiO
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as redis
from typing import AsyncGenerator

from backend.core.config import settings

# SQLAlchemy setup for PostgreSQL
engine = create_async_engine(
    settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
    echo=settings.DEBUG,
    future=True
)

AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

Base = declarative_base()

# MongoDB setup
mongo_client = AsyncIOMotorClient(settings.MONGODB_URL)
mongo_db = mongo_client[settings.MONGODB_DATABASE]

# Redis setup
redis_client = redis.from_url(settings.REDIS_URL)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

async def get_mongo_db():
    """Get MongoDB database"""
    return mongo_db

async def get_redis():
    """Get Redis client"""
    return redis_client

async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        # Import models to ensure they're registered
        from backend.models.game import Base as GameBase
        
        # Create all tables
        await conn.run_sync(GameBase.metadata.create_all)
    
    print("✅ Database initialized")

async def close_db():
    """Close database connections"""
    await engine.dispose()
    mongo_client.close()
    await redis_client.close()
    print("✅ Database connections closed")

