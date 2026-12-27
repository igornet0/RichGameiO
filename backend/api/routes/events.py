"""
World Events API routes for RichGameiO
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import random

from backend.api.routes.auth import verify_token

router = APIRouter()

class EventResponse(BaseModel):
    id: int
    event_type: str
    title: str
    description: str
    effect_description: str
    start_time: datetime
    end_time: Optional[datetime]
    is_active: bool
    severity: str  # low, medium, high, critical

# Mock world events data
WORLD_EVENTS = [
    {
        "id": 1,
        "event_type": "cyberattack",
        "title": "Крупная кибератака на биржи",
        "description": "Хакеры атаковали несколько криптовалютных бирж, вызвав панику на рынке",
        "effect_description": "10% игроков могут потерять часть средств при входе в казино",
        "severity": "high",
        "effects": {
            "casino_loss_probability": 0.2,
            "loss_percentage": 0.1
        }
    },
    {
        "id": 2,
        "event_type": "government",
        "title": "Запрет криптовалют",
        "description": "Правительство объявило о запрете некоторых криптовалют",
        "effect_description": "Цены на запрещенные криптовалюты падают на 50%",
        "severity": "critical",
        "effects": {
            "crypto_price_drop": 0.5,
            "affected_coins": ["BadCoin", "ScamCoin"]
        }
    },
    {
        "id": 3,
        "event_type": "taxes",
        "title": "Повышение налогов",
        "description": "Центральный банк объявил о повышении налогов на бизнес",
        "effect_description": "Прибыль с бизнеса уменьшается на 15%",
        "severity": "medium",
        "effects": {
            "business_tax_increase": 0.15
        }
    },
    {
        "id": 4,
        "event_type": "newcoin",
        "title": "Новая криптовалюта",
        "description": "Анонсирована новая перспективная криптовалюта SuperCoin",
        "effect_description": "Возможность сжечь RichCoin для получения новых монет до листинга",
        "severity": "low",
        "effects": {
            "burn_ratio": 100,  # 100 RichCoin = 1 SuperCoin
            "expected_multiplier": 1.5
        }
    }
]

@router.get("/current", response_model=List[EventResponse])
async def get_current_events():
    """Get all currently active world events"""
    current_time = datetime.utcnow()
    
    # Simulate active events
    active_events = []
    for event_data in WORLD_EVENTS[:2]:  # First 2 events are active
        event = {
            **event_data,
            "start_time": current_time - timedelta(hours=2),
            "end_time": current_time + timedelta(hours=22),
            "is_active": True
        }
        active_events.append(event)
    
    return active_events

@router.get("/history")
async def get_event_history(
    limit: int = 10,
    offset: int = 0,
    current_user: str = Depends(verify_token)
):
    """Get historical world events"""
    # Mock historical events
    history = []
    for i, event_data in enumerate(WORLD_EVENTS):
        event = {
            **event_data,
            "start_time": datetime.utcnow() - timedelta(days=i+1),
            "end_time": datetime.utcnow() - timedelta(days=i, hours=12),
            "is_active": False
        }
        history.append(event)
    
    return {
        "events": history[offset:offset+limit],
        "total": len(history),
        "limit": limit,
        "offset": offset
    }

@router.get("/upcoming")
async def get_upcoming_events():
    """Get upcoming scheduled events"""
    current_time = datetime.utcnow()
    
    # Mock upcoming events
    upcoming = [
        {
            "id": 5,
            "event_type": "market_boom",
            "title": "Бычий рынок",
            "description": "Ожидается рост криптовалютного рынка",
            "effect_description": "Прибыль от майнинга увеличится на 25%",
            "start_time": current_time + timedelta(hours=6),
            "end_time": current_time + timedelta(days=1),
            "is_active": False,
            "severity": "medium"
        }
    ]
    
    return {"upcoming_events": upcoming}

@router.get("/effects/{event_id}")
async def get_event_effects(
    event_id: int,
    current_user: str = Depends(verify_token)
):
    """Get detailed effects of a specific event on user"""
    event = next((e for e in WORLD_EVENTS if e["id"] == event_id), None)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Mock user-specific effects
    user_effects = {
        "event_id": event_id,
        "event_type": event["event_type"],
        "affected": True,
        "impact_description": "Ваш бизнес пострадал от этого события",
        "financial_impact": -150,  # Lost RichCoin
        "mitigation_available": True,
        "mitigation_cost": 50
    }
    
    return user_effects

@router.post("/mitigate/{event_id}")
async def mitigate_event_impact(
    event_id: int,
    current_user: str = Depends(verify_token)
):
    """Mitigate the impact of a world event (if possible)"""
    event = next((e for e in WORLD_EVENTS if e["id"] == event_id), None)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # TODO: Check if user has enough balance
    # TODO: Apply mitigation effects
    # TODO: Deduct mitigation cost
    
    return {
        "success": True,
        "message": "Event impact successfully mitigated",
        "event_id": event_id,
        "mitigation_cost": 50,
        "impact_reduced_by": "75%"
    }

@router.get("/statistics")
async def get_event_statistics():
    """Get global statistics about world events"""
    stats = {
        "total_events_this_month": 12,
        "active_events": 2,
        "most_common_event_type": "taxes",
        "average_event_duration": "18 hours",
        "players_affected_this_week": 156,
        "total_losses_this_week": 50000,  # RichCoin
        "event_frequency": {
            "cyberattack": 0.15,
            "government": 0.10,
            "taxes": 0.25,
            "newcoin": 0.20,
            "market_boom": 0.20,
            "other": 0.10
        }
    }
    
    return stats

