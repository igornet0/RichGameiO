

class User:

    def __init__(self, id: int = 0, name: str = "User"):
        self.id = id
        self.name = name

        self.balance = 0
        self.coins = {}
        self.cof = 1.2

    def add_balance(self, amount):
        self.balance += amount

    def __str__(self):
        return f"""
    User id={self.id}
    name: {self.name}
    balance: {self.balance:.2f}
"""