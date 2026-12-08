COINS = [10, 5, 2, 1]


def make_change(amount: int) -> dict[int, int]:
    if amount < 0:
        raise ValueError("amount must be >= 0")
    remaining = amount
    result: dict[int, int] = {}
    for coin in COINS:
        count, remaining = divmod(remaining, coin)
        result[coin] = count
    return result


def coins_count(amount: int) -> int:
    return sum(make_change(amount).values())
