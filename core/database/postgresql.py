"""
PostgreSQL Database Client for RichGameiO
Consolidated from backend/core/database.py and db_sql/clientSQL.py
"""
import asyncio
from typing import AsyncGenerator, Optional, Any, Dict, List
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import text
import asyncpg
import logging

from .base import DatabaseClient, DatabaseConfig, ConnectionError, QueryError

logger = logging.getLogger(__name__)

# SQLAlchemy Base
Base = declarative_base()


class PostgreSQLConfig(DatabaseConfig):
    """PostgreSQL specific configuration"""
    port: int = 5432
    echo: bool = False
    pool_pre_ping: bool = True
    pool_recycle: int = 3600


class PostgreSQLClient(DatabaseClient):
    """PostgreSQL database client using SQLAlchemy"""
    
    def __init__(self, config: PostgreSQLConfig):
        super().__init__(config)
        self.engine = None
        self.session_factory = None
        
    async def connect(self) -> None:
        """Establish PostgreSQL connection"""
        try:
            # Build connection URL
            if self.config.username and self.config.password:
                url = f"postgresql+asyncpg://{self.config.username}:{self.config.password}@{self.config.host}:{self.config.port}/{self.config.database}"
            else:
                url = f"postgresql+asyncpg://{self.config.host}:{self.config.port}/{self.config.database}"
            
            # Create engine
            self.engine = create_async_engine(
                url,
                echo=self.config.echo,
                pool_size=self.config.pool_size,
                max_overflow=self.config.max_overflow,
                pool_pre_ping=self.config.pool_pre_ping,
                pool_recycle=self.config.pool_recycle,
            )
            
            # Create session factory
            self.session_factory = async_sessionmaker(
                self.engine,
                class_=AsyncSession,
                expire_on_commit=False
            )
            
            # Test connection
            await self.health_check()
            self._connected = True
            
            logger.info(f"Connected to PostgreSQL: {self.config.host}:{self.config.port}")
            
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise ConnectionError(f"PostgreSQL connection failed: {e}")
    
    async def disconnect(self) -> None:
        """Close PostgreSQL connection"""
        if self.engine:
            await self.engine.dispose()
            self._connected = False
            logger.info("PostgreSQL connection closed")
    
    async def health_check(self) -> bool:
        """Check PostgreSQL health"""
        try:
            if not self.engine:
                return False
                
            async with self.engine.begin() as conn:
                result = await conn.execute(text("SELECT 1"))
                return result.scalar() == 1
                
        except Exception as e:
            logger.error(f"PostgreSQL health check failed: {e}")
            return False
    
    def get_client(self) -> Any:
        """Get SQLAlchemy engine"""
        return self.engine
    
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get database session"""
        if not self.session_factory:
            raise ConnectionError("Database not connected")
            
        async with self.session_factory() as session:
            try:
                yield session
            except Exception as e:
                await session.rollback()
                raise QueryError(f"Database session error: {e}")
            finally:
                await session.close()
    
    async def execute_query(self, query: str, params: Optional[Dict] = None) -> Any:
        """Execute raw SQL query"""
        try:
            async with self.engine.begin() as conn:
                result = await conn.execute(text(query), params or {})
                return result
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise QueryError(f"Query failed: {e}")
    
    async def create_tables(self) -> None:
        """Create all tables"""
        try:
            async with self.engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise QueryError(f"Table creation failed: {e}")


class AsyncPGClient:
    """Direct asyncpg client for high-performance operations"""
    
    def __init__(self, config: PostgreSQLConfig):
        self.config = config
        self.pool = None
    
    async def connect(self) -> None:
        """Create connection pool"""
        try:
            self.pool = await asyncpg.create_pool(
                host=self.config.host,
                port=self.config.port,
                user=self.config.username,
                password=self.config.password,
                database=self.config.database,
                min_size=1,
                max_size=self.config.pool_size
            )
            logger.info("AsyncPG connection pool created")
        except Exception as e:
            logger.error(f"Failed to create AsyncPG pool: {e}")
            raise ConnectionError(f"AsyncPG connection failed: {e}")
    
    async def disconnect(self) -> None:
        """Close connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("AsyncPG connection pool closed")
    
    async def fetch(self, query: str, *args) -> List[Dict]:
        """Fetch multiple rows"""
        if not self.pool:
            raise ConnectionError("Database not connected")
            
        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(query, *args)
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Fetch query failed: {e}")
            raise QueryError(f"Fetch failed: {e}")
    
    async def fetchrow(self, query: str, *args) -> Optional[Dict]:
        """Fetch single row"""
        if not self.pool:
            raise ConnectionError("Database not connected")
            
        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(query, *args)
                return dict(row) if row else None
        except Exception as e:
            logger.error(f"Fetchrow query failed: {e}")
            raise QueryError(f"Fetchrow failed: {e}")
    
    async def execute(self, query: str, *args) -> str:
        """Execute query"""
        if not self.pool:
            raise ConnectionError("Database not connected")
            
        try:
            async with self.pool.acquire() as conn:
                return await conn.execute(query, *args)
        except Exception as e:
            logger.error(f"Execute query failed: {e}")
            raise QueryError(f"Execute failed: {e}")


# Global instances (to be initialized from config)
_postgresql_client: Optional[PostgreSQLClient] = None
_asyncpg_client: Optional[AsyncPGClient] = None


async def init_postgresql(config: PostgreSQLConfig) -> None:
    """Initialize PostgreSQL clients"""
    global _postgresql_client, _asyncpg_client
    
    _postgresql_client = PostgreSQLClient(config)
    await _postgresql_client.connect()
    
    _asyncpg_client = AsyncPGClient(config)
    await _asyncpg_client.connect()


async def close_postgresql() -> None:
    """Close PostgreSQL connections"""
    global _postgresql_client, _asyncpg_client
    
    if _postgresql_client:
        await _postgresql_client.disconnect()
    
    if _asyncpg_client:
        await _asyncpg_client.disconnect()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session (FastAPI dependency)"""
    if not _postgresql_client:
        raise ConnectionError("PostgreSQL not initialized")
    
    async for session in _postgresql_client.get_session():
        yield session


def get_asyncpg() -> AsyncPGClient:
    """Get AsyncPG client for high-performance operations"""
    if not _asyncpg_client:
        raise ConnectionError("AsyncPG not initialized")
    return _asyncpg_client

