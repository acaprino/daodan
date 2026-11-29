def add(a, b):
    return a + b


def double(x):
    return add(x, x)


def total(values):
    return sum(double(value) for value in values)


class Account:
    def __init__(self, start):
        self.balance = start

    def deposit(self, amount):
        self.balance = add(self.balance, amount)
        return self.balance
