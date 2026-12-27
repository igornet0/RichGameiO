"""
Configuration settings for RichGameiO backend
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # App settings
    APP_NAME: str = "RichGameiO"
    DEBUG: bool = True
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",  # React dev server
        "http://localhost:5173",  # Vite dev server
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]
    
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost/richgameio"
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DATABASE: str = "richgameio"
    
    # Redis for sessions and caching
    REDIS_URL: str = "redis://localhost:6379"
    
    # TON Blockchain
    TON_NETWORK: str = "testnet"  # mainnet or testnet
    MANIFEST_URL: str = ""
    
    # Game settings
    STARTING_BALANCE: int = 1000
    WORLD_EVENT_INTERVAL: int = 3600  # seconds
    
    # Bot settings (optional for web version)
    TOKEN_BOT_GAME: Optional[str] = None
    LINK_BOT_GAME: Optional[str] = None
    TOKEN_BOT_EXCHANGE: Optional[str] = None
    LINK_BOT_EXCHANGE: Optional[str] = None
    TOKEN_BOT_CASINO: Optional[str] = None
    LINK_BOT_CASINO: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignore extra fields from .env

# Create settings instance
settings = Settings()

