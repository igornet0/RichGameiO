"""
Core Database Module for RichGameiO
Unified database access layer
"""

from .postgresql import PostgreSQLClient, get_db
from .mongodb import MongoDBClient, get_mongo_db
from .redis import RedisClient, get_redis
from .base import DatabaseConfig

__all__ = [
    "PostgreSQLClient",
    "MongoDBClient", 
    "RedisClient",
    "DatabaseConfig",
    "get_db",
    "get_mongo_db",
    "get_redis"
]

