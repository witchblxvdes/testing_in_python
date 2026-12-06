"""Integration tests of catalog, cart, orders and mocked payments."""
from unittest.mock import patch
import pytest
from app.models.products import Product
from app.online_store import OnlineStore
from app.services.payment_service import PaymentError, PaymentService


def snapshot(store):
    """Capture cart and stock before an operation."""
    return store.cart.get_cart(), {p.id: p.quantity for p in store.repository.get_all_products()}


def test_complete_checkout(filled_store):
    store = filled_store
    assert store.cart.calculate_total() == 2150
    order = store.order_service.create_order()
    assert order.status == "pending"
    order = store.order_service.pay_order(order.id)
    assert order.status == "paid"
    assert order.total == 2150
    assert snapshot(store) == ({}, {1: 8, 2: 22})


def test_checkout_facade_and_new_order(filled_store):
    first = filled_store.checkout()
    filled_store.cart.add_to_cart(2, 1)
    second = filled_store.checkout()
    assert (first.id, second.id) == (1, 2)
    assert second.status == "paid"
    assert snapshot(filled_store) == ({}, {1: 8, 2: 21})


@pytest.mark.parametrize("failure", [False, PaymentError("Offline"), ConnectionError("Offline"),
                                     TimeoutError("Offline")])
def test_failed_payment_preserves_stock(filled_store, failure):
    store = filled_store
    before = snapshot(store)
    order = store.order_service.create_order()
    behavior = {"return_value": False} if failure is False else {"side_effect": failure}
    with patch.object(store.payment_service, "process_payment", **behavior) as payment:
        assert store.order_service.pay_order(order.id).status == "failed"
        payment.assert_called_once_with(2150)
    assert snapshot(store) == before
    assert store.checkout().status == "paid"


def test_gateway_failure_integration(filled_store):
    before = snapshot(filled_store)
    with patch.object(filled_store.payment_service, "_execute_payment", side_effect=ConnectionError):
        assert filled_store.checkout().status == "failed"
    assert snapshot(filled_store) == before


def test_no_double_payment(filled_store):
    order = filled_store.checkout()
    before = snapshot(filled_store)
    with patch.object(filled_store.payment_service, "process_payment") as payment:
        with pytest.raises(ValueError, match="already been processed"):
            filled_store.order_service.pay_order(order.id)
        payment.assert_not_called()
    assert snapshot(filled_store) == before


def test_no_duplicate_pending_order(filled_store):
    first = filled_store.order_service.create_order()
    with pytest.raises(ValueError, match="pending order"):
        filled_store.order_service.create_order()
    assert filled_store.order_service.orders == {1: first}
    assert filled_store.order_service.counter == 1


def test_failed_order_cannot_be_repaid(filled_store):
    with patch.object(filled_store.payment_service, "process_payment", return_value=False):
        order = filled_store.checkout()
    with pytest.raises(ValueError):
        filled_store.order_service.pay_order(order.id)


@pytest.mark.parametrize("when", ["before_creation", "before_payment"])
@pytest.mark.parametrize("problem", ["missing", "stock"])
def test_recheck_availability(filled_store, when, problem):
    store = filled_store
    if when == "before_payment":
        order = store.order_service.create_order()
    if problem == "missing":
        store.repository.remove_product(2)
        error = KeyError
    else:
        store.repository.get_product(2).quantity = 1
        error = ValueError
    before = snapshot(store)
    with patch.object(store.payment_service, "process_payment") as payment:
        with pytest.raises(error):
            if when == "before_creation":
                store.order_service.create_order()
            else:
                store.order_service.pay_order(order.id)
        payment.assert_not_called()
    assert snapshot(store) == before
    if when == "before_payment":
        assert order.status == "failed"
    else:
        assert store.order_service.orders == {}


def test_cart_changed_before_payment(filled_store):
    order = filled_store.order_service.create_order()
    filled_store.cart.update_cart(1, 3)
    before = snapshot(filled_store)
    with patch.object(filled_store.payment_service, "process_payment") as payment:
        with pytest.raises(ValueError, match="Cart changed"):
            filled_store.order_service.pay_order(order.id)
        payment.assert_not_called()
    assert order.status == "failed"
    assert snapshot(filled_store) == before


def test_prices_fixed_at_creation(filled_store):
    order = filled_store.order_service.create_order()
    filled_store.repository.get_product(1).price = 1500
    with patch.object(filled_store.payment_service, "process_payment", return_value=True) as payment:
        assert filled_store.order_service.pay_order(order.id).status == "paid"
        payment.assert_called_once_with(2150)
    assert order.items[1]["price"] == 1000


def test_dependency_injection_and_independence():
    payment = PaymentService()
    store = OnlineStore(payment)
    other = OnlineStore()
    store.repository.add_product(Product(1, "Laptop", 1000, 10))
    assert store.order_service.payment_service is payment
    assert other.repository.get_all_products() == []
