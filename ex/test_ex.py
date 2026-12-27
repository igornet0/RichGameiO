from Ex import User, Coin, Exchange
import time
from random import randint

def creat_user(count_user):
    users: list[User] = []
    for i in range(count_user):
        users.append(User(i))
        users[-1].cof += randint(10, 1000) / 10000
        users[-1].add_balance(randint(1000, 10000))
    
    return users

def main():
    users = creat_user(100)
    coins = [
        Coin("BTC"),
        Coin("ETH"),
        Coin("XMR")
    ]

    ex = Exchange()
    [(coin.update_price(randint(1000, 10000)), ex.add_coin(coin)) for coin in coins]

    for user in users:
        for coin in coins:
            type = "buy" if randint(0, 1) else "sell"
            price = user.cof * coin.get_price_now()
            amount = randint(1, 50)
            ex.open_order(type, user, coin, price, amount)

        # print(user)
    
    for coin, tb_coin in ex.coins.items():
        print(coin.name)
        orders = tb_coin.get_orders()
        orders_buy = orders["buy"].get()
        orders_sell = orders["sell"].get()
        print(*orders_buy[:5], sep="\n")
        print("-" * 30)
        print(*orders_sell[:5], sep="\n")
        break


if __name__ == "__main__":
    main()