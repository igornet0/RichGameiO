"""
Base database configuration and utilities
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pydantic import BaseModel


class DatabaseConfig(BaseModel):
    """Base database configuration"""
    host: str = "localhost"
    port: int
    username: Optional[str] = None
    password: Optional[str] = None
    database: str
    ssl: bool = False
    pool_size: int = 10
    max_overflow: int = 20


class DatabaseClient(ABC):
    """Abstract base class for database clients"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self._client = None
        self._connected = False
    
    @abstractmethod
    async def connect(self) -> None:
        """Establish database connection"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Close database connection"""
        pass
    
    @abstractmethod
    async def health_check(self) -> bool:
        """Check if database is healthy"""
        pass
    
    @property
    def is_connected(self) -> bool:
        """Check if client is connected"""
        return self._connected
    
    @abstractmethod
    def get_client(self) -> Any:
        """Get the underlying database client"""
        pass


class DatabaseError(Exception):
    """Base exception for database operations"""
    pass


class ConnectionError(DatabaseError):
    """Database connection error"""
    pass


class QueryError(DatabaseError):
    """Database query error"""
    pass


class ValidationError(DatabaseError):
    """Database validation error"""
    pass

