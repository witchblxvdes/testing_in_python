"""Deterministic simulated payment processing."""
from math import isfinite


class PaymentError(Exception):
    """Represent a payment gateway technical failure."""


class PaymentService:
    """Simulate payment without external services or randomness."""

    def process_payment(self, amount: int | float) -> bool:
        """Validate and execute a simulated payment.

        Args:
            amount: Positive finite amount to pay.

        Returns:
            True on success, False on rejection.

        Raises:
            TypeError: Invalid amount type.
            ValueError: Invalid amount value.
            PaymentError: Gateway communication failure.
        """
        self._validate_amount(amount)
        try:
            return self._execute_payment(amount)
        except (ConnectionError, TimeoutError) as exc:
            raise PaymentError("Payment gateway unavailable.") from exc

    @staticmethod
    def _execute_payment(amount: int | float) -> bool:
        """Simulate a successful response; replace in tests to simulate failures."""
        return amount > 0

    @staticmethod
    def _validate_amount(amount: int | float) -> None:
        """Reject invalid types, non-finite values and non-positive amounts."""
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            raise TypeError("Payment amount must be an int or float, excluding bool.")
        if isinstance(amount, float) and not isfinite(amount):
            raise ValueError("Payment amount must be finite.")
        if amount <= 0:
            raise ValueError("Payment amount must be greater than zero.")
