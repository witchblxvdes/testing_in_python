"""Independent unit tests for bank account operations."""
import pytest
from app.bank_account import BankAccount


@pytest.fixture
def account():
    """Return a fresh sender."""
    return BankAccount("Alex", 100)


@pytest.fixture
def recipient():
    """Return a fresh recipient."""
    return BankAccount("Max", 200)


@pytest.mark.parametrize("balance", [0, 1, 100, 100.5])
def test_creation(balance):
    account = BankAccount("Alex", balance)
    assert account.owner == "Alex"
    assert account.get_balance() == balance
    assert account.balance == balance
    assert account.get_transaction_history() == []


def test_default_balance():
    assert BankAccount("Alex").get_balance() == 0


@pytest.mark.parametrize("owner", ["", " ", "\t"])
def test_empty_owner(owner):
    with pytest.raises(ValueError):
        BankAccount(owner)


@pytest.mark.parametrize("owner", [123, None, True, []])
def test_invalid_owner(owner):
    with pytest.raises(TypeError):
        BankAccount(owner)


@pytest.mark.parametrize("amount", [True, False, "100", None])
def test_invalid_initial_type(amount):
    with pytest.raises(TypeError):
        BankAccount("Alex", amount)


@pytest.mark.parametrize("amount", [-1, -100, float("nan"), float("inf"), -float("inf")])
def test_invalid_initial_value(amount):
    with pytest.raises(ValueError):
        BankAccount("Alex", amount)


@pytest.mark.parametrize("amount", [1, 50, 100, 0.5])
def test_deposit(account, amount):
    account.deposit(amount)
    assert account.get_balance() == 100 + amount
    assert account.get_transaction_history() == [{"type": "deposit", "amount": amount}]


@pytest.mark.parametrize("amount", [1, 99, 100, 0.5])
def test_withdraw(account, amount):
    account.withdraw(amount)
    assert account.get_balance() == 100 - amount
    assert account.get_transaction_history() == [{"type": "withdraw", "amount": amount}]


@pytest.mark.parametrize("amount", [1, 50, 99, 100, 0.5])
def test_successful_transfer(account, recipient, amount):
    account.transfer(recipient, amount)
    assert account.get_balance() == 100 - amount
    assert recipient.get_balance() == 200 + amount
    assert account.get_transaction_history() == [
        {"type": "transfer_out", "amount": amount, "recipient_name": "Max"}
    ]
    assert recipient.get_transaction_history() == [
        {"type": "transfer_in", "amount": amount, "sender_name": "Alex"}
    ]


@pytest.mark.parametrize("operation", ["deposit", "withdraw", "transfer"])
@pytest.mark.parametrize("amount,error", [
    (-1, ValueError), (0, ValueError), (True, TypeError),
    ("50", TypeError), (None, TypeError), (float("nan"), ValueError),
    (float("inf"), ValueError),
])
def test_invalid_operation_preserves_state(account, recipient, operation, amount, error):
    account.deposit(20)
    recipient.deposit(10)
    before = [(a.get_balance(), a.get_transaction_history()) for a in (account, recipient)]
    with pytest.raises(error):
        if operation == "transfer":
            account.transfer(recipient, amount)
        else:
            getattr(account, operation)(amount)
    assert [(a.get_balance(), a.get_transaction_history()) for a in (account, recipient)] == before


@pytest.mark.parametrize("amount", [101, 500])
def test_insufficient_withdrawal(account, amount):
    with pytest.raises(ValueError, match="Insufficient funds"):
        account.withdraw(amount)
    assert account.get_balance() == 100
    assert account.get_transaction_history() == []


def test_failed_transfer_preserves_state(account, recipient):
    account.deposit(50)
    recipient.withdraw(20)
    before = [(a.get_balance(), a.get_transaction_history()) for a in (account, recipient)]
    with pytest.raises(ValueError, match="Insufficient funds"):
        account.transfer(recipient, 500)
    assert [(a.get_balance(), a.get_transaction_history()) for a in (account, recipient)] == before


def test_self_transfer(account):
    with pytest.raises(ValueError):
        account.transfer(account, 1)
    assert account.get_balance() == 100
    assert account.get_transaction_history() == []


@pytest.mark.parametrize("invalid", [None, "Max", 123])
def test_invalid_recipient(account, invalid):
    with pytest.raises(TypeError):
        account.transfer(invalid, 1)
    assert account.get_balance() == 100


def test_history_order_and_independence(account, recipient):
    account.deposit(50)
    account.withdraw(20)
    account.deposit(100)
    assert account.get_balance() == 230
    assert account.get_transaction_history() == [
        {"type": "deposit", "amount": 50},
        {"type": "withdraw", "amount": 20},
        {"type": "deposit", "amount": 100},
    ]
    assert recipient.get_transaction_history() == []


def test_transaction_history_deepcopy(account):
    account.deposit(50)
    history = account.get_transaction_history()
    history[0]["amount"] = 9999
    history.clear()
    assert account.get_transaction_history() == [{"type": "deposit", "amount": 50}]


def test_overflow_preserves_deposit():
    account = BankAccount("Alex", 1e308)
    with pytest.raises(ValueError):
        account.deposit(1e308)
    assert account.balance == 1e308
    assert account.get_transaction_history() == []


def test_transfer_overflow_is_atomic():
    sender = BankAccount("Alex", 1e308)
    recipient = BankAccount("Max", 1e308)
    with pytest.raises(ValueError):
        sender.transfer(recipient, 1e308)
    assert sender.balance == recipient.balance == 1e308
    assert sender.get_transaction_history() == recipient.get_transaction_history() == []


def test_mixed_numeric_overflow():
    account = BankAccount("Alex", 10**400)
    with pytest.raises(ValueError):
        account.deposit(1.5)
    assert account.balance == 10**400
