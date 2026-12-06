"""Bank account management and transaction tracking."""
from __future__ import annotations

from copy import deepcopy
from math import isfinite

Amount = int | float
Transaction = dict[str, str | Amount]


class BankAccount:
    """Manage an independent balance and transaction history.

    Attributes:
        owner: Name of the account holder.
        balance: Read-only current balance.
    """

    def __init__(self, owner: str, initial_balance: Amount = 0) -> None:
        """Create an account with an empty transaction history.

        Args:
            owner: Non-empty account holder name.
            initial_balance: Non-negative finite starting balance.

        Raises:
            TypeError: An argument has an invalid type.
            ValueError: The owner is blank or the balance is invalid.
        """
        if not isinstance(owner, str):
            raise TypeError("Owner must be a string.")
        if not owner.strip():
            raise ValueError("Owner name cannot be empty.")
        self._validate_amount(initial_balance, allow_zero=True)
        self.owner = owner
        self.__balance = initial_balance
        self.__transaction_history: list[Transaction] = []

    @property
    def balance(self) -> Amount:
        """Return the current balance without permitting direct assignment."""
        return self.__balance

    def deposit(self, amount: Amount) -> None:
        """Add funds and record a deposit.

        Args:
            amount: Positive finite amount.

        Raises:
            TypeError: Invalid amount type.
            ValueError: Invalid amount or non-finite resulting balance.
        """
        self._validate_amount(amount)
        balance = self._checked_sum(self.__balance, amount)
        self.__balance = balance
        self._add_transaction("deposit", amount)

    def withdraw(self, amount: Amount) -> None:
        """Subtract funds and record a withdrawal.

        Args:
            amount: Positive amount not exceeding the balance.

        Raises:
            TypeError: Invalid amount type.
            ValueError: Invalid amount or insufficient funds.
        """
        self._validate_amount(amount)
        self._validate_funds(amount)
        balance = self._checked_sum(self.__balance, -amount)
        self.__balance = balance
        self._add_transaction("withdraw", amount)

    def transfer(self, other_account: BankAccount, amount: Amount) -> None:
        """Transfer funds and record one transaction on each account.

        Both resulting balances are calculated before changing either account.

        Args:
            other_account: Recipient account, distinct from this account.
            amount: Positive amount not exceeding the sender balance.

        Raises:
            TypeError: Invalid recipient or amount type.
            ValueError: Self-transfer, invalid amount, insufficient funds,
                or non-finite resulting balance.
        """
        if not isinstance(other_account, BankAccount):
            raise TypeError("Recipient must be an instance of BankAccount.")
        if self is other_account:
            raise ValueError("Cannot transfer funds to the same account.")
        self._validate_amount(amount)
        self._validate_funds(amount)
        sender_balance = self._checked_sum(self.__balance, -amount)
        recipient_balance = self._checked_sum(other_account.__balance, amount)
        self.__balance = sender_balance
        other_account.__balance = recipient_balance
        self._add_transaction("transfer_out", amount, recipient_name=other_account.owner)
        other_account._add_transaction("transfer_in", amount, sender_name=self.owner)

    def get_balance(self) -> Amount:
        """Return the current balance."""
        return self.__balance

    def get_transaction_history(self) -> list[Transaction]:
        """Return a deep copy of the history in chronological order."""
        return deepcopy(self.__transaction_history)

    @staticmethod
    def _validate_amount(amount: Amount, allow_zero: bool = False) -> None:
        """Reject invalid monetary values; optionally permit zero."""
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            raise TypeError("Amount must be an int or float, excluding bool.")
        if isinstance(amount, float) and not isfinite(amount):
            raise ValueError("Amount must be finite.")
        if amount < 0:
            raise ValueError("Amount cannot be negative.")
        if amount == 0 and not allow_zero:
            raise ValueError("Amount must be greater than zero.")

    @staticmethod
    def _checked_sum(left: Amount, right: Amount) -> Amount:
        """Calculate a balance without accepting floating-point overflow."""
        try:
            result = left + right
        except OverflowError as exc:
            raise ValueError("Resulting balance is too large.") from exc
        if isinstance(result, float) and not isfinite(result):
            raise ValueError("Resulting balance must be finite.")
        return result

    def _validate_funds(self, amount: Amount) -> None:
        """Reject operations that exceed the current balance."""
        if amount > self.__balance:
            raise ValueError("Insufficient funds.")

    def _add_transaction(self, transaction_type: str, amount: Amount, **details: str) -> None:
        """Append a transaction with optional counterparty details."""
        self.__transaction_history.append(
            {"type": transaction_type, "amount": amount, **details}
        )
