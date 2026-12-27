"""
Game models for RichGameiO
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel

Base = declarative_base()

class User(Base):
    """User model for game players"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    wallet_address = Column(String, unique=True, nullable=True)
    balance_rcoin = Column(Integer, default=1000, nullable=False)
    telegram_id = Column(Integer, unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    items = relationship("UserItem", back_populates="user")
    businesses = relationship("UserBusiness", back_populates="user")
    portfolio = relationship("Portfolio", back_populates="user", uselist=False)

class Item(Base):
    """Game items model"""
    __tablename__ = "items"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    price = Column(Integer, nullable=False)
    profit_per_hour = Column(Integer, nullable=False)
    category = Column(String, nullable=False)  # phone, mining, transport, real_estate
    description = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

class Business(Base):
    """Business types model"""
    __tablename__ = "businesses"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    profit_multiplier = Column(Float, nullable=False)
    tax_rate = Column(Float, default=0.0)
    base_price = Column(Integer, nullable=False)
    required_items = Column(JSON, nullable=True)  # {"phone": 100, "car": 10}
    description = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

class UserItem(Base):
    """User's owned items"""
    __tablename__ = "user_items"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    purchased_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="items")
    item = relationship("Item")

class UserBusiness(Base):
    """User's owned businesses"""
    __tablename__ = "user_businesses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    level = Column(Integer, default=1, nullable=False)
    purchased_at = Column(DateTime, default=datetime.utcnow)
    last_profit_collected = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="businesses")
    business = relationship("Business")

class Portfolio(Base):
    """User's cryptocurrency portfolio"""
    __tablename__ = "portfolios"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assets = Column(JSON, default={})  # {"BTC": 0.5, "ETH": 2.0}
    total_value_rcoin = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="portfolio")

class WorldEvent(Base):
    """Global game events"""
    __tablename__ = "world_events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String, nullable=False)  # cyberattack, newcoin, government, taxes
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    effect_data = Column(JSON, nullable=False)  # Event-specific data
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)

# Pydantic models for API
class UserCreate(BaseModel):
    username: str
    wallet_address: Optional[str] = None
    telegram_id: Optional[int] = None

class UserResponse(BaseModel):
    id: int
    username: str
    balance_rcoin: int
    wallet_address: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class ItemResponse(BaseModel):
    id: int
    name: str
    price: int
    profit_per_hour: int
    category: str
    description: Optional[str]
    image_url: Optional[str]
    
    class Config:
        from_attributes = True

class BusinessResponse(BaseModel):
    id: int
    name: str
    profit_multiplier: float
    tax_rate: float
    base_price: int
    required_items: Optional[Dict]
    description: Optional[str]
    
    class Config:
        from_attributes = True


