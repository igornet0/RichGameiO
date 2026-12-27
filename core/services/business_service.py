"""
Business Service for RichGameiO
Consolidated from game_app/business.py and backend logic
"""
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class Business:
    """
    Enhanced Business class with full game mechanics
    """

    def __init__(self, name: str, profit_multiplier: float, tax_rate: float, base_price: int, 
                 required_items: Optional[Dict[str, int]] = None, description: Optional[str] = None):
        self.name = name
        self.profit_multiplier = profit_multiplier
        self.tax_rate = tax_rate
        self.base_price = base_price
        self.required_items = required_items or {}
        self.description = description

    def get_clear_profit(self, base_profit: float, world_event_tax_modifier: float = 0) -> float:
        """Calculate clear profit after taxes and world events"""
        total_tax_rate = self.tax_rate + world_event_tax_modifier
        total_tax_rate = min(total_tax_rate, 0.95)  # Max 95% tax
        
        return base_profit * self.profit_multiplier * (1 - total_tax_rate)

    def get_upgrade_cost(self, current_level: int) -> int:
        """Calculate cost to upgrade business to next level"""
        return int(self.base_price * (1.5 ** current_level))
    
    def get_profit_at_level(self, level: int, base_profit: float) -> float:
        """Calculate profit at specific business level"""
        level_multiplier = 1 + (level - 1) * 0.2  # 20% increase per level
        return base_profit * self.profit_multiplier * level_multiplier
    
    def can_afford_upgrade(self, user_balance: int, current_level: int) -> bool:
        """Check if user can afford business upgrade"""
        upgrade_cost = self.get_upgrade_cost(current_level)
        return user_balance >= upgrade_cost
    
    def check_requirements(self, user_items: Dict[str, int]) -> Dict[str, Any]:
        """Check if user meets business requirements"""
        missing_items = {}
        has_all_requirements = True
        
        for item_name, required_quantity in self.required_items.items():
            user_quantity = user_items.get(item_name, 0)
            if user_quantity < required_quantity:
                missing_items[item_name] = required_quantity - user_quantity
                has_all_requirements = False
        
        return {
            "has_all_requirements": has_all_requirements,
            "missing_items": missing_items,
            "total_missing": sum(missing_items.values())
        }

    def __str__(self):
        return f'{self.name} (×{self.profit_multiplier}, tax: {self.tax_rate*100}%, price: {self.base_price})'


class BusinessService:
    """Service for managing business operations"""
    
    def __init__(self):
        self.businesses = self._initialize_businesses()
    
    def _initialize_businesses(self) -> Dict[str, Business]:
        """Initialize default businesses from game config"""
        business_configs = {
            "miningfarm_phone": {
                "name": "Mining Farm Phone",
                "profit_multiplier": 1.2,
                "tax_rate": 0.0,
                "base_price": 50,
                "required_items": {"phone": 100},
                "description": "Mobile mining operation using smartphones"
            },
            "miningfarm": {
                "name": "Professional Mining Farm",
                "profit_multiplier": 1.5,
                "tax_rate": 0.05,
                "base_price": 500,
                "required_items": {"mining_station": 100},
                "description": "Industrial-scale cryptocurrency mining operation"
            },
            "taxi": {
                "name": "Taxi Service",
                "profit_multiplier": 1.8,
                "tax_rate": 0.10,
                "base_price": 1500,
                "required_items": {"car": 100},
                "description": "Urban transportation service business"
            },
            "office": {
                "name": "Office Space",
                "profit_multiplier": 2.0,
                "tax_rate": 0.15,
                "base_price": 3000,
                "required_items": {"flat": 10},
                "description": "Commercial office space rental business"
            },
            "restaurant": {
                "name": "Restaurant Chain",
                "profit_multiplier": 2.5,
                "tax_rate": 0.15,
                "base_price": 5000,
                "required_items": {"room": 10},
                "description": "Food service and hospitality business"
            },
            "bank": {
                "name": "Banking Institution",
                "profit_multiplier": 2.0,
                "tax_rate": 0.10,
                "base_price": 10000,
                "required_items": {"house": 2},
                "description": "Financial services and lending institution"
            },
            "crypto_exchange": {
                "name": "Cryptocurrency Exchange",
                "profit_multiplier": 1.0,
                "tax_rate": 0.0,
                "base_price": 0,
                "required_items": {"friends": 10},
                "description": "Digital asset trading platform"
            }
        }
        
        businesses = {}
        for key, config in business_configs.items():
            businesses[key] = Business(**config)
        
        return businesses
    
    def get_business(self, business_name: str) -> Optional[Business]:
        """Get business by name"""
        return self.businesses.get(business_name)
    
    def get_all_businesses(self) -> List[Business]:
        """Get all available businesses"""
        return list(self.businesses.values())
    
    def calculate_total_business_profit(self, user_businesses: Dict[str, Dict], 
                                     user_items: Dict[str, int],
                                     world_event_modifiers: Optional[Dict] = None) -> Dict[str, Any]:
        """Calculate total profit from all user businesses"""
        total_profit = 0
        total_tax = 0
        business_details = []
        
        world_tax_modifier = 0
        if world_event_modifiers:
            world_tax_modifier = world_event_modifiers.get("business_tax_increase", 0)
        
        for business_name, business_info in user_businesses.items():
            business = self.get_business(business_name)
            if not business:
                continue
            
            level = business_info.get("level", 1)
            
            # Calculate base profit from required items
            base_profit = 0
            for item_name, required_quantity in business.required_items.items():
                user_quantity = user_items.get(item_name, 0)
                # Use minimum of required and owned
                effective_quantity = min(required_quantity * level, user_quantity)
                # Assume each item contributes 1 RCOIN/hour base profit
                base_profit += effective_quantity
            
            # Calculate business profit
            gross_profit = business.get_profit_at_level(level, base_profit)
            tax_amount = gross_profit * (business.tax_rate + world_tax_modifier)
            net_profit = gross_profit - tax_amount
            
            total_profit += net_profit
            total_tax += tax_amount
            
            business_details.append({
                "name": business.name,
                "level": level,
                "base_profit": base_profit,
                "gross_profit": gross_profit,
                "tax_amount": tax_amount,
                "net_profit": net_profit,
                "efficiency": net_profit / business.base_price if business.base_price > 0 else 0
            })
        
        return {
            "total_net_profit": total_profit,
            "total_tax": total_tax,
            "total_gross_profit": total_profit + total_tax,
            "businesses": business_details,
            "average_efficiency": sum(b["efficiency"] for b in business_details) / len(business_details) if business_details else 0
        }
    
    def get_investment_recommendations(self, user_balance: int, user_items: Dict[str, int]) -> List[Dict[str, Any]]:
        """Get business investment recommendations for user"""
        recommendations = []
        
        for business in self.get_all_businesses():
            if user_balance < business.base_price:
                continue
            
            requirements_check = business.check_requirements(user_items)
            
            if requirements_check["has_all_requirements"]:
                # Calculate ROI
                estimated_daily_profit = self.calculate_total_business_profit(
                    {business.name: {"level": 1}}, 
                    user_items
                )["total_net_profit"] * 24
                
                roi_days = business.base_price / estimated_daily_profit if estimated_daily_profit > 0 else float('inf')
                
                recommendations.append({
                    "business": business.name,
                    "investment_cost": business.base_price,
                    "estimated_daily_profit": estimated_daily_profit,
                    "roi_days": roi_days,
                    "priority": "high" if roi_days < 30 else "medium" if roi_days < 60 else "low"
                })
        
        # Sort by ROI
        recommendations.sort(key=lambda x: x["roi_days"])
        return recommendations[:5]  # Top 5 recommendations


# Global business service instance
business_service = BusinessService()

