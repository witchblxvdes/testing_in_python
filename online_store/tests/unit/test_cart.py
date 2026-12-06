"""Unit tests of cart operations."""
import pytest
from app.services.cart_service import CartService


def test_invalid_repository():
    with pytest.raises(TypeError):
        CartService(None)


def test_add_and_total(store):
    store.cart.add_to_cart(1, 2)
    store.cart.add_to_cart(1, 1)
    store.cart.add_to_cart(2, 3)
    assert store.cart.get_cart() == {1: 3, 2: 3}
    assert store.cart.calculate_total() == 3150
    assert store.repository.get_product(1).quantity == 10


@pytest.mark.parametrize("quantity,error", [(0, ValueError), (-1, ValueError),
                                            (True, TypeError), (1.5, TypeError), (11, ValueError)])
def test_invalid_add(store, quantity, error):
    with pytest.raises(error):
        store.cart.add_to_cart(1, quantity)
    assert store.cart.get_cart() == {}


def test_cumulative_stock_limit(store):
    store.cart.add_to_cart(1, 7)
    with pytest.raises(ValueError, match="Insufficient stock"):
        store.cart.add_to_cart(1, 5)
    assert store.cart.get_cart() == {1: 7}


def test_unknown_product(store):
    with pytest.raises(KeyError):
        store.cart.add_to_cart(999, 1)


@pytest.mark.parametrize("quantity", [1, 7, 10])
def test_update(filled_store, quantity):
    filled_store.cart.update_cart(1, quantity)
    assert filled_store.cart.get_cart() == {1: quantity, 2: 3}


@pytest.mark.parametrize("quantity,error", [(0, ValueError), (-1, ValueError),
                                            (True, TypeError), (11, ValueError)])
def test_invalid_update(filled_store, quantity, error):
    with pytest.raises(error):
        filled_store.cart.update_cart(1, quantity)
    assert filled_store.cart.get_cart() == {1: 2, 2: 3}


def test_update_missing_cart_product(store):
    with pytest.raises(KeyError):
        store.cart.update_cart(1, 1)


def test_remove_deleted_catalog_product(filled_store):
    filled_store.repository.remove_product(1)
    filled_store.cart.remove_from_cart(1)
    assert filled_store.cart.get_cart() == {2: 3}


@pytest.mark.parametrize("id,error", [(99, KeyError), (True, TypeError), ("1", TypeError)])
def test_invalid_remove(filled_store, id, error):
    with pytest.raises(error):
        filled_store.cart.remove_from_cart(id)
    assert filled_store.cart.get_cart() == {1: 2, 2: 3}


def test_empty_and_copy(filled_store):
    copied = filled_store.cart.get_cart()
    copied.clear()
    assert filled_store.cart.get_cart() == {1: 2, 2: 3}
    filled_store.cart.clear_cart()
    assert filled_store.cart.calculate_total() == 0
    assert filled_store.repository.get_product(1).quantity == 10


def test_deleted_product_total(filled_store):
    filled_store.repository.remove_product(1)
    with pytest.raises(KeyError):
        filled_store.cart.calculate_total()
