"""Unit tests for order model and order creation."""
from unittest.mock import patch
import pytest
from app.models.order import Order
from app.models.products import Product
from app.repositories.product_repository import ProductRepository
from app.services.order_service import OrderService


def test_snapshot():
    items = {1: {"name": "Laptop", "price": 1000, "quantity": 2}}
    order = Order(1, items, 2000)
    items[1]["price"] = 1
    copy = order.items
    copy[1]["price"] = 2
    assert order.items[1]["price"] == 1000
    assert order.total == 2000
    assert order.status == "pending"


def test_create_order(filled_store):
    order = filled_store.order_service.create_order()
    assert order.id == 1
    assert order.total == 2150
    assert order.status == "pending"
    assert order.items == {
        1: {"name": "Laptop", "price": 1000, "quantity": 2},
        2: {"name": "Mouse", "price": 50, "quantity": 3},
    }
    assert filled_store.order_service.get_order(1) is order
    assert filled_store.repository.get_product(1).quantity == 10
    assert filled_store.cart.get_cart() == {1: 2, 2: 3}


@pytest.mark.parametrize("id,error", [(True, TypeError), ("1", TypeError), (99, KeyError)])
def test_missing_order(store, id, error):
    with pytest.raises(error):
        store.order_service.get_order(id)


def test_empty_order(store):
    with pytest.raises(ValueError, match="Cart is empty"):
        store.order_service.create_order()
    assert store.order_service.orders == {}
    assert store.order_service.counter == 0


def test_inconsistent_repository(store):
    with pytest.raises(ValueError):
        OrderService(ProductRepository(), store.cart)


@pytest.mark.parametrize("quantity,error", [(0, ValueError), (True, TypeError)])
def test_invalid_cart_data(store, quantity, error):
    with patch.object(store.cart, "get_cart", return_value={1: quantity}):
        with pytest.raises(error):
            store.order_service.create_order()
    assert store.order_service.counter == 0


@pytest.mark.parametrize("price", [1e308, 10**400])
def test_overflow_total(store, price):
    store.repository.add_product(Product(3, "Expensive", price, 10))
    store.cart.add_to_cart(3, 2)
    if isinstance(price, int):
        store.repository.get_product(1).price = 0.5
        store.cart.add_to_cart(1, 1)
    with pytest.raises(ValueError):
        store.order_service.create_order()
    assert store.order_service.counter == 0
