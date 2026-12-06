"""Unit tests for the simulated payment gateway."""
from unittest.mock import patch
import pytest
from app.services.payment_service import PaymentError, PaymentService


@pytest.mark.parametrize("amount", [1, 0.5, 2150])
def test_payment_success(amount):
    assert PaymentService().process_payment(amount) is True


@pytest.mark.parametrize("amount,error", [(0, ValueError), (-1, ValueError), (True, TypeError),
    ("50", TypeError), (float("nan"), ValueError), (float("inf"), ValueError)])
def test_invalid_payment(amount, error):
    with pytest.raises(error):
        PaymentService().process_payment(amount)


def test_declined_payment():
    payment = PaymentService()
    with patch.object(payment, "_execute_payment", return_value=False) as gateway:
        assert payment.process_payment(2150) is False
        gateway.assert_called_once_with(2150)


@pytest.mark.parametrize("error", [ConnectionError, TimeoutError])
def test_gateway_error(error):
    payment = PaymentService()
    with patch.object(payment, "_execute_payment", side_effect=error("Offline")):
        with pytest.raises(PaymentError):
            payment.process_payment(2150)
