from daodan.core.app.calc import Account, double, total


def test_double():
    assert double(2) == 4


def test_total():
    assert total([1, 2]) == 6


def test_account():
    account = Account(1)
    assert account.deposit(2) == 3
