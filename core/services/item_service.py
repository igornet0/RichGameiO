"""
Item Service for RichGameiO
Consolidated from game_app/items.py and backend logic
"""
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class Item:
    """Enhanced Item class with full game mechanics"""

    def __init__(self, name: str, price: int, profit_per_hour: int, category: str,
                 description: Optional[str] = None, image_url: Optional[str] = None,
                 rarity: str = "common", durability: int = 100):
        self.name = name
        self.price = price
        self.profit_per_hour = profit_per_hour
        self.category = category
        self.description = description
        self.image_url = image_url
        self.rarity = rarity
        self.durability = durability

    def get_price(self, market_modifier: float = 1.0) -> int:
        """Get current item price with market modifiers"""
        return int(self.price * market_modifier)
    
    def get_profit_per_hour(self, condition_modifier: float = 1.0, world_event_modifier: float = 1.0) -> float:
        """Calculate profit per hour considering item condition and world events"""
        return self.profit_per_hour * condition_modifier * world_event_modifier
    
    def calculate_roi_days(self, market_modifier: float = 1.0) -> float:
        """Calculate return on investment in days"""
        current_price = self.get_price(market_modifier)
        if self.profit_per_hour <= 0:
            return float('inf')
        
        daily_profit = self.profit_per_hour * 24
        return current_price / daily_profit
    
    def get_rarity_multiplier(self) -> float:
        """Get profit multiplier based on rarity"""
        rarity_multipliers = {
            "common": 1.0,
            "uncommon": 1.1,
            "rare": 1.25,
            "epic": 1.5,
            "legendary": 2.0
        }
        return rarity_multipliers.get(self.rarity, 1.0)

    def __str__(self):
        return f'{self.name} - {self.price} RCOIN (Profit: {self.profit_per_hour} RCOIN/h)'


class ItemService:
    """Service for managing game items"""
    
    def __init__(self):
        self.items = self._initialize_items()
        self.market_modifiers = {}
        self.price_history = {}
    
    def _initialize_items(self) -> Dict[str, Item]:
        """Initialize default items from game config"""
        item_configs = {
            "phone": {
                "name": "Smartphone",
                "price": 100,
                "profit_per_hour": 10,
                "category": "electronics",
                "description": "Basic smartphone for mobile mining",
                "rarity": "common"
            },
            "mining_station": {
                "name": "Mining Station",
                "price": 2500,
                "profit_per_hour": 20,
                "category": "mining",
                "description": "Professional cryptocurrency mining rig",
                "rarity": "uncommon"
            },
            "car": {
                "name": "Car",
                "price": 5000,
                "profit_per_hour": 40,
                "category": "transport",
                "description": "Vehicle for taxi and delivery services",
                "rarity": "common"
            },
            "parking": {
                "name": "Parking Space",
                "price": 3000,
                "profit_per_hour": 50,
                "category": "real_estate",
                "description": "Urban parking space for rental income",
                "rarity": "common"
            },
            "garage": {
                "name": "Garage",
                "price": 5000,
                "profit_per_hour": 60,
                "category": "real_estate",
                "description": "Private garage for vehicle storage and services",
                "rarity": "uncommon"
            },
            "room": {
                "name": "Room",
                "price": 10000,
                "profit_per_hour": 80,
                "category": "real_estate",
                "description": "Single room for rental income",
                "rarity": "common"
            },
            "flat": {
                "name": "Apartment",
                "price": 15000,
                "profit_per_hour": 100,
                "category": "real_estate",
                "description": "Full apartment for rental business",
                "rarity": "uncommon"
            },
            "house": {
                "name": "House",
                "price": 20000,
                "profit_per_hour": 150,
                "category": "real_estate",
                "description": "Residential house for maximum rental income",
                "rarity": "rare"
            },
            "friends": {
                "name": "Network Connections",
                "price": 0,
                "profit_per_hour": 0,
                "category": "social",
                "description": "Professional network and social connections",
                "rarity": "special"
            }
        }
        
        items = {}
        for key, config in item_configs.items():
            items[key] = Item(**config)
        
        return items
    
    def get_item(self, item_name: str) -> Optional[Item]:
        """Get item by name"""
        return self.items.get(item_name)
    
    def get_all_items(self) -> List[Item]:
        """Get all available items"""
        return list(self.items.values())
    
    def get_items_by_category(self, category: str) -> List[Item]:
        """Get items by category"""
        return [item for item in self.items.values() if item.category == category]
    
    def calculate_purchase_cost(self, item_name: str, quantity: int, 
                              bulk_discount: bool = True) -> Dict[str, Any]:
        """Calculate total cost for purchasing items"""
        item = self.get_item(item_name)
        if not item:
            raise ValueError(f"Item not found: {item_name}")
        
        base_cost = item.get_price() * quantity
        
        # Apply bulk discount
        discount = 0
        if bulk_discount and quantity >= 10:
            if quantity >= 100:
                discount = 0.15  # 15% discount for 100+
            elif quantity >= 50:
                discount = 0.10  # 10% discount for 50+
            elif quantity >= 10:
                discount = 0.05  # 5% discount for 10+
        
        discount_amount = base_cost * discount
        final_cost = base_cost - discount_amount
        
        return {
            "item_name": item_name,
            "quantity": quantity,
            "unit_price": item.get_price(),
            "base_cost": base_cost,
            "discount_percentage": discount * 100,
            "discount_amount": int(discount_amount),
            "final_cost": int(final_cost),
            "savings": int(discount_amount)
        }
    
    def get_upgrade_recommendations(self, user_balance: int, user_items: Dict[str, int]) -> List[Dict[str, Any]]:
        """Get item upgrade recommendations"""
        recommendations = []
        
        for item in self.get_all_items():
            if user_balance < item.price:
                continue
            
            current_quantity = user_items.get(item.name, 0)
            
            # Calculate potential profit increase
            profit_increase = item.profit_per_hour
            roi_days = item.calculate_roi_days()
            
            recommendations.append({
                "item": item.name,
                "current_quantity": current_quantity,
                "purchase_cost": item.price,
                "profit_increase": profit_increase,
                "roi_days": roi_days,
                "category": item.category,
                "priority": "high" if roi_days < 10 else "medium" if roi_days < 20 else "low"
            })
        
        # Sort by ROI
        recommendations.sort(key=lambda x: x["roi_days"])
        return recommendations[:10]  # Top 10 recommendations
    
    def update_market_prices(self, price_changes: Dict[str, float]) -> None:
        """Update market price modifiers"""
        for item_name, modifier in price_changes.items():
            if item_name in self.items:
                self.market_modifiers[item_name] = modifier
                
                # Store price history
                if item_name not in self.price_history:
                    self.price_history[item_name] = []
                
                self.price_history[item_name].append({
                    "timestamp": datetime.utcnow(),
                    "modifier": modifier,
                    "price": self.items[item_name].get_price(modifier)
                })
                
                # Keep only last 100 price points
                if len(self.price_history[item_name]) > 100:
                    self.price_history[item_name] = self.price_history[item_name][-100:]
    
    def get_market_trends(self) -> Dict[str, Any]:
        """Get market trends for all items"""
        trends = {}
        
        for item_name, history in self.price_history.items():
            if len(history) < 2:
                trends[item_name] = {"trend": "stable", "change": 0}
                continue
            
            recent_price = history[-1]["price"]
            old_price = history[-min(10, len(history))]["price"]
            
            change_percent = ((recent_price - old_price) / old_price) * 100
            
            if change_percent > 5:
                trend = "rising"
            elif change_percent < -5:
                trend = "falling"
            else:
                trend = "stable"
            
            trends[item_name] = {
                "trend": trend,
                "change": round(change_percent, 2),
                "current_price": recent_price,
                "volume": len(history)
            }
        
        return trends


# Global item service instance
item_service = ItemService()

