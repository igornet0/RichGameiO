from datetime import datetime
from typing import Literal, Optional
from user import User
from dataclasses import dataclass

class Coin:

    def __init__(self, name: str):
        self.name = name
        self.price = 0

    def update_price(self, new_price: float):
        self.price = new_price

    def get_price_now(self):
        return self.price

class Order:

    def __init__(self, type, coin, price, amount, user):
        self.date: datetime = datetime.now()
        self.type: Literal["buy", "sell"] = type
        self.coin: Coin = coin
        self.price: float = price
        self.amount: float = amount
        self.user: User = user

    def __str__(self):
        return f"""
    Order date: {self.date.strftime("%Y-%M-%D %H:%m")}
    type: {self.type}
    coin: {self.coin.name}
    price: {self.price:.2f}
    amount: {self.amount}
    value: {(self.amount * self.price):.2f}
    user: {self.user.name}-{self.user.id}
"""

class Transaction:
    date: datetime = datetime.now()
    type: Literal["buy", "sell"] 
    coin: Coin 
    price: float
    amount: float
    user_buy: User
    user_sell: User


class OrderPool:

    def __init__(self):
        self.pool: list[Order] = []

    def add_order(self, order: Order):
        self.pool.append(order)

    def get(self):
        return sorted(self.pool,
                      key=lambda order: (order.price, order.date))

class TradeBlotter:

    def __init__(self):
        self.orders = {
            "buy": OrderPool(),
            "sell": OrderPool()
        }

    def add_order(self, order: Order):
        pool = self.orders.get(order.type)
        if not pool:
            return None
        pool.add_order(order)

    def get_orders(self):
        return self.orders

class Exchange:

    def __init__(self):
        
        self.coins = {}

    def add_coin(self, coin: Coin):
        self.coins.setdefault(coin, TradeBlotter())

    def open_order(self, type, user, coin, price, amount):
        tb = self.coins.get(coin)
        if not tb:
            return None
        
        tb.add_order(Order(type=type,
            coin=coin,
            price=price,
            amount=amount,
            user=user
        ))

    