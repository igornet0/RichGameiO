"""
MongoDB Database Client for RichGameiO
Consolidated from backend/core/database.py and db_mongodb/client.py
"""
from typing import Optional, Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection
from pymongo.errors import ConnectionFailure, OperationFailure
import logging

from .base import DatabaseClient, DatabaseConfig, ConnectionError, QueryError

logger = logging.getLogger(__name__)


class MongoDBConfig(DatabaseConfig):
    """MongoDB specific configuration"""
    port: int = 27017
    auth_source: str = "admin"
    replica_set: Optional[str] = None
    read_preference: str = "primary"
    write_concern: int = 1


class MongoDBClient(DatabaseClient):
    """MongoDB database client using Motor"""
    
    def __init__(self, config: MongoDBConfig):
        super().__init__(config)
        self.client: Optional[AsyncIOMotorClient] = None
        self.database: Optional[AsyncIOMotorDatabase] = None
    
    async def connect(self) -> None:
        """Establish MongoDB connection"""
        try:
            # Build connection URL
            if self.config.username and self.config.password:
                url = f"mongodb://{self.config.username}:{self.config.password}@{self.config.host}:{self.config.port}/{self.config.database}?authSource={self.config.auth_source}"
            else:
                url = f"mongodb://{self.config.host}:{self.config.port}/{self.config.database}"
            
            # Create client
            self.client = AsyncIOMotorClient(
                url,
                maxPoolSize=self.config.pool_size,
                minPoolSize=1,
                maxIdleTimeMS=30000,
                serverSelectionTimeoutMS=5000
            )
            
            # Get database
            self.database = self.client[self.config.database]
            
            # Test connection
            await self.health_check()
            self._connected = True
            
            logger.info(f"Connected to MongoDB: {self.config.host}:{self.config.port}")
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise ConnectionError(f"MongoDB connection failed: {e}")
    
    async def disconnect(self) -> None:
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            self._connected = False
            logger.info("MongoDB connection closed")
    
    async def health_check(self) -> bool:
        """Check MongoDB health"""
        try:
            if not self.client:
                return False
                
            # Ping the database
            await self.client.admin.command('ping')
            return True
            
        except Exception as e:
            logger.error(f"MongoDB health check failed: {e}")
            return False
    
    def get_client(self) -> AsyncIOMotorClient:
        """Get MongoDB client"""
        if not self.client:
            raise ConnectionError("MongoDB not connected")
        return self.client
    
    def get_database(self) -> AsyncIOMotorDatabase:
        """Get MongoDB database"""
        if not self.database:
            raise ConnectionError("MongoDB not connected")
        return self.database
    
    def get_collection(self, collection_name: str) -> AsyncIOMotorCollection:
        """Get MongoDB collection"""
        if not self.database:
            raise ConnectionError("MongoDB not connected")
        return self.database[collection_name]
    
    async def create_collection(self, collection_name: str, **kwargs) -> AsyncIOMotorCollection:
        """Create MongoDB collection"""
        try:
            if not self.database:
                raise ConnectionError("MongoDB not connected")
                
            collection = await self.database.create_collection(collection_name, **kwargs)
            logger.info(f"Created collection: {collection_name}")
            return collection
            
        except Exception as e:
            logger.error(f"Failed to create collection {collection_name}: {e}")
            raise QueryError(f"Collection creation failed: {e}")
    
    async def drop_collection(self, collection_name: str) -> bool:
        """Drop MongoDB collection"""
        try:
            if not self.database:
                raise ConnectionError("MongoDB not connected")
                
            await self.database.drop_collection(collection_name)
            logger.info(f"Dropped collection: {collection_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to drop collection {collection_name}: {e}")
            return False
    
    async def insert_one(self, collection_name: str, document: Dict) -> Any:
        """Insert single document"""
        try:
            collection = self.get_collection(collection_name)
            result = await collection.insert_one(document)
            return result.inserted_id
        except Exception as e:
            logger.error(f"Failed to insert document: {e}")
            raise QueryError(f"Insert failed: {e}")
    
    async def insert_many(self, collection_name: str, documents: List[Dict]) -> List[Any]:
        """Insert multiple documents"""
        try:
            collection = self.get_collection(collection_name)
            result = await collection.insert_many(documents)
            return result.inserted_ids
        except Exception as e:
            logger.error(f"Failed to insert documents: {e}")
            raise QueryError(f"Insert many failed: {e}")
    
    async def find_one(self, collection_name: str, filter_dict: Dict, **kwargs) -> Optional[Dict]:
        """Find single document"""
        try:
            collection = self.get_collection(collection_name)
            return await collection.find_one(filter_dict, **kwargs)
        except Exception as e:
            logger.error(f"Failed to find document: {e}")
            raise QueryError(f"Find one failed: {e}")
    
    async def find_many(self, collection_name: str, filter_dict: Dict, limit: int = 100, **kwargs) -> List[Dict]:
        """Find multiple documents"""
        try:
            collection = self.get_collection(collection_name)
            cursor = collection.find(filter_dict, **kwargs).limit(limit)
            return await cursor.to_list(length=limit)
        except Exception as e:
            logger.error(f"Failed to find documents: {e}")
            raise QueryError(f"Find many failed: {e}")
    
    async def update_one(self, collection_name: str, filter_dict: Dict, update_dict: Dict) -> bool:
        """Update single document"""
        try:
            collection = self.get_collection(collection_name)
            result = await collection.update_one(filter_dict, {"$set": update_dict})
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Failed to update document: {e}")
            raise QueryError(f"Update failed: {e}")
    
    async def delete_one(self, collection_name: str, filter_dict: Dict) -> bool:
        """Delete single document"""
        try:
            collection = self.get_collection(collection_name)
            result = await collection.delete_one(filter_dict)
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Failed to delete document: {e}")
            raise QueryError(f"Delete failed: {e}")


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

