"""
Game API routes for RichGameiO
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
import asyncio
from datetime import datetime

from backend.models.game import UserResponse, ItemResponse, BusinessResponse
from backend.core.config import settings

router = APIRouter()

# Mock data for development - replace with database calls
MOCK_ITEMS = [
    {"id": 1, "name": "phone", "price": 100, "profit_per_hour": 10, "category": "electronics", "description": "Smartphone for basic mining", "image_url": "/static/items/phone.png"},
    {"id": 2, "name": "mining station", "price": 2500, "profit_per_hour": 20, "category": "mining", "description": "Professional mining rig", "image_url": "/static/items/mining_station.png"},
    {"id": 3, "name": "car", "price": 5000, "profit_per_hour": 40, "category": "transport", "description": "Vehicle for taxi business", "image_url": "/static/items/car.png"},
    {"id": 4, "name": "flat", "price": 15000, "profit_per_hour": 100, "category": "real_estate", "description": "Apartment for rental income", "image_url": "/static/items/flat.png"},
]

MOCK_BUSINESSES = [
    {"id": 1, "name": "miningfarm phone", "profit_multiplier": 1.2, "tax_rate": 0.0, "base_price": 50, "required_items": {"phone": 100}, "description": "Mobile mining operation"},
    {"id": 2, "name": "miningfarm", "profit_multiplier": 1.5, "tax_rate": 0.05, "base_price": 500, "required_items": {"mining station": 100}, "description": "Professional mining farm"},
    {"id": 3, "name": "taxi", "profit_multiplier": 1.8, "tax_rate": 0.10, "base_price": 1500, "required_items": {"car": 100}, "description": "Taxi service business"},
    {"id": 4, "name": "restaurant", "profit_multiplier": 2.5, "tax_rate": 0.15, "base_price": 5000, "required_items": {"room": 10}, "description": "Restaurant chain"},
]

@router.get("/")
async def game_status():
    """Get current game status"""
    return {
        "status": "active",
        "version": "1.0.0",
        "players_online": 42,  # Mock data
        "server_time": datetime.utcnow().isoformat()
    }

@router.get("/items", response_model=List[ItemResponse])
async def get_items():
    """Get all available items"""
    return MOCK_ITEMS

@router.get("/items/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int):
    """Get specific item by ID"""
    item = next((item for item in MOCK_ITEMS if item["id"] == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.get("/businesses", response_model=List[BusinessResponse])
async def get_businesses():
    """Get all available businesses"""
    return MOCK_BUSINESSES

@router.get("/businesses/{business_id}", response_model=BusinessResponse)
async def get_business(business_id: int):
    """Get specific business by ID"""
    business = next((biz for biz in MOCK_BUSINESSES if biz["id"] == business_id), None)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    return business

@router.post("/items/{item_id}/buy")
async def buy_item(item_id: int, quantity: int = 1):
    """Buy an item"""
    item = next((item for item in MOCK_ITEMS if item["id"] == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    total_cost = item["price"] * quantity
    
    # TODO: Implement user balance check and deduction
    # TODO: Add item to user's inventory
    
    return {
        "success": True,
        "message": f"Successfully bought {quantity}x {item['name']}",
        "total_cost": total_cost,
        "item": item
    }

@router.post("/businesses/{business_id}/invest")
async def invest_in_business(business_id: int):
    """Invest in a business"""
    business = next((biz for biz in MOCK_BUSINESSES if biz["id"] == business_id), None)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    
    # TODO: Check if user has required items
    # TODO: Deduct investment cost
    # TODO: Add business to user's portfolio
    
    return {
        "success": True,
        "message": f"Successfully invested in {business['name']}",
        "business": business
    }

@router.get("/world-events")
async def get_world_events():
    """Get current world events"""
    # Mock world events
    events = [
        {
            "id": 1,
            "type": "cyberattack",
            "title": "Кибератака на биржи",
            "description": "Хакеры атаковали несколько крупных криптобирж",
            "effect": "Потеря 10% средств для некоторых игроков",
            "start_time": datetime.utcnow().isoformat(),
            "is_active": True
        }
    ]
    return {"events": events}

@router.get("/leaderboard")
async def get_leaderboard():
    """Get top players leaderboard"""
    # Mock leaderboard data
    leaderboard = [
        {"rank": 1, "username": "CryptoKing", "balance": 1000000, "businesses": 15},
        {"rank": 2, "username": "MiningMaster", "balance": 750000, "businesses": 12},
        {"rank": 3, "username": "BusinessTycoon", "balance": 500000, "businesses": 10},
    ]
    return {"leaderboard": leaderboard}

