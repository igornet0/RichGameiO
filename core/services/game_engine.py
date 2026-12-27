"""
Game Engine for RichGameiO
Consolidated from game_app/ modules
"""
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import random
import logging

logger = logging.getLogger(__name__)


class GameEngine:
    """Main game engine handling core game mechanics"""
    
    def __init__(self):
        self.world_events = []
        self.active_events = []
        self.event_history = []
    
    def create_world_event(self, event_type: str, custom_data: Optional[Dict] = None) -> Dict[str, Any]:
        """Create a world event affecting the game economy"""
        
        event_templates = {
            "cyberattack": {
                "title": "Крупная кибератака на биржи",
                "description": "Хакеры атаковали несколько криптовалютных бирж, вызвав панику на рынке",
                "effect_description": "10% игроков могут потерять часть средств при входе в казино",
                "severity": "high",
                "duration_hours": 24,
                "effects": {
                    "casino_loss_probability": 0.2,
                    "loss_percentage": 0.1
                }
            },
            "government": {
                "title": "Запрет криптовалют",
                "description": "Правительство объявило о запрете некоторых криптовалют",
                "effect_description": "Цены на запрещенные криптовалюты падают на 50%",
                "severity": "critical",
                "duration_hours": 48,
                "effects": {
                    "crypto_price_drop": 0.5,
                    "affected_coins": ["BadCoin", "ScamCoin"]
                }
            },
            "taxes": {
                "title": "Повышение налогов",
                "description": "Центральный банк объявил о повышении налогов на бизнес",
                "effect_description": "Прибыль с бизнеса уменьшается на 15%",
                "severity": "medium",
                "duration_hours": 72,
                "effects": {
                    "business_tax_increase": 0.15
                }
            },
            "newcoin": {
                "title": "Новая криптовалюта",
                "description": "Анонсирована новая перспективная криптовалюта SuperCoin",
                "effect_description": "Возможность сжечь RichCoin для получения новых монет до листинга",
                "severity": "low",
                "duration_hours": 168,  # 1 week
                "effects": {
                    "burn_ratio": 100,  # 100 RichCoin = 1 SuperCoin
                    "expected_multiplier": 1.5
                }
            },
            "market_boom": {
                "title": "Бычий рынок",
                "description": "Криптовалютный рынок показывает рекордный рост",
                "effect_description": "Прибыль от майнинга увеличивается на 25%",
                "severity": "medium",
                "duration_hours": 48,
                "effects": {
                    "mining_profit_boost": 0.25
                }
            },
            "market_crash": {
                "title": "Обвал рынка",
                "description": "Криптовалютный рынок переживает серьезный спад",
                "effect_description": "Все доходы уменьшаются на 20%",
                "severity": "high",
                "duration_hours": 36,
                "effects": {
                    "income_reduction": 0.20
                }
            }
        }
        
        if event_type not in event_templates:
            raise ValueError(f"Unknown event type: {event_type}")
        
        template = event_templates[event_type].copy()
        
        # Merge custom data if provided
        if custom_data:
            template.update(custom_data)
        
        # Create event instance
        event = {
            "id": len(self.world_events) + 1,
            "event_type": event_type,
            "start_time": datetime.utcnow(),
            "end_time": datetime.utcnow() + timedelta(hours=template["duration_hours"]),
            "is_active": True,
            "created_at": datetime.utcnow(),
            **template
        }
        
        self.world_events.append(event)
        self.active_events.append(event)
        
        logger.info(f"Created world event: {event_type} (ID: {event['id']})")
        return event
    
    def get_active_events(self) -> List[Dict[str, Any]]:
        """Get currently active world events"""
        current_time = datetime.utcnow()
        
        # Update active events
        self.active_events = [
            event for event in self.active_events
            if event["end_time"] > current_time
        ]
        
        # Mark expired events as inactive
        for event in self.world_events:
            if event["end_time"] <= current_time and event["is_active"]:
                event["is_active"] = False
                self.event_history.append(event)
                logger.info(f"Event expired: {event['event_type']} (ID: {event['id']})")
        
        return self.active_events
    
    def get_event_effects_for_user(self, user_id: int, event_id: int) -> Dict[str, Any]:
        """Calculate event effects for specific user"""
        event = next((e for e in self.world_events if e["id"] == event_id), None)
        if not event:
            raise ValueError(f"Event not found: {event_id}")
        
        effects = event["effects"].copy()
        user_effects = {
            "user_id": user_id,
            "event_id": event_id,
            "event_type": event["event_type"],
            "affected": True,
            "calculated_at": datetime.utcnow(),
        }
        
        # Calculate user-specific effects based on event type
        if event["event_type"] == "cyberattack":
            # Random chance of being affected
            affected = random.random() < effects["casino_loss_probability"]
            user_effects.update({
                "affected": affected,
                "loss_percentage": effects["loss_percentage"] if affected else 0,
                "mitigation_available": True,
                "mitigation_cost": 50
            })
        
        elif event["event_type"] == "taxes":
            # All business owners affected
            user_effects.update({
                "business_tax_increase": effects["business_tax_increase"],
                "mitigation_available": False
            })
        
        elif event["event_type"] == "newcoin":
            # Investment opportunity
            user_effects.update({
                "burn_ratio": effects["burn_ratio"],
                "expected_return": effects["expected_multiplier"],
                "participation_deadline": event["end_time"].isoformat()
            })
        
        return user_effects
    
    def calculate_item_profit(self, item_data: Dict, quantity: int, multipliers: Optional[Dict] = None) -> float:
        """Calculate profit from items considering world events"""
        base_profit = item_data["profit_per_hour"] * quantity
        
        # Apply world event multipliers
        total_multiplier = 1.0
        
        for event in self.get_active_events():
            effects = event["effects"]
            
            if event["event_type"] == "market_boom" and "mining" in item_data.get("category", ""):
                total_multiplier *= (1 + effects.get("mining_profit_boost", 0))
            
            elif event["event_type"] == "market_crash":
                total_multiplier *= (1 - effects.get("income_reduction", 0))
        
        # Apply custom multipliers
        if multipliers:
            for key, value in multipliers.items():
                total_multiplier *= value
        
        return base_profit * total_multiplier
    
    def calculate_business_profit(self, business_data: Dict, level: int = 1, base_items_profit: float = 0) -> float:
        """Calculate profit from business considering taxes and events"""
        base_profit = base_items_profit * business_data["profit_multiplier"] * level
        
        # Apply base tax rate
        tax_rate = business_data.get("tax_rate", 0)
        
        # Apply world event tax modifications
        for event in self.get_active_events():
            if event["event_type"] == "taxes":
                tax_rate += event["effects"].get("business_tax_increase", 0)
        
        # Calculate net profit
        net_profit = base_profit * (1 - tax_rate)
        
        return max(0, net_profit)  # Ensure non-negative profit
    
    def generate_random_event(self) -> Optional[Dict[str, Any]]:
        """Generate a random world event"""
        event_types = ["cyberattack", "government", "taxes", "newcoin", "market_boom", "market_crash"]
        event_probabilities = [0.10, 0.05, 0.20, 0.15, 0.25, 0.25]
        
        # Check if we should generate an event (configurable probability)
        if random.random() > 0.1:  # 10% chance per check
            return None
        
        # Select random event type
        event_type = random.choices(event_types, weights=event_probabilities)[0]
        
        # Add some randomization to effects
        custom_data = {}
        if event_type == "taxes":
            custom_data["effects"] = {
                "business_tax_increase": random.uniform(0.05, 0.25)
            }
        elif event_type == "market_boom":
            custom_data["effects"] = {
                "mining_profit_boost": random.uniform(0.15, 0.35)
            }
        
        return self.create_world_event(event_type, custom_data)
    
    def get_game_statistics(self) -> Dict[str, Any]:
        """Get overall game statistics"""
        return {
            "total_events": len(self.world_events),
            "active_events": len(self.active_events),
            "events_this_week": len([
                e for e in self.world_events 
                if e["created_at"] > datetime.utcnow() - timedelta(days=7)
            ]),
            "most_common_event": self._get_most_common_event_type(),
            "current_market_sentiment": self._calculate_market_sentiment()
        }
    
    def _get_most_common_event_type(self) -> str:
        """Get most common event type"""
        if not self.world_events:
            return "none"
        
        event_counts = {}
        for event in self.world_events:
            event_type = event["event_type"]
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        return max(event_counts, key=event_counts.get)
    
    def _calculate_market_sentiment(self) -> str:
        """Calculate current market sentiment based on active events"""
        if not self.active_events:
            return "neutral"
        
        sentiment_score = 0
        for event in self.active_events:
            if event["event_type"] in ["market_boom", "newcoin"]:
                sentiment_score += 1
            elif event["event_type"] in ["market_crash", "cyberattack", "government"]:
                sentiment_score -= 1
        
        if sentiment_score > 0:
            return "bullish"
        elif sentiment_score < 0:
            return "bearish"
        else:
            return "neutral"


# Global game engine instance
game_engine = GameEngine()

