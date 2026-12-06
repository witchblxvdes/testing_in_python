"""Fresh test data for every store scenario."""
import pytest
from app.models.products import Product
from app.online_store import OnlineStore


@pytest.fixture
def store():
    """Create an isolated store with two products."""
    store = OnlineStore()
    store.repository.add_product(Product(1, "Laptop", 1000, 10))
    store.repository.add_product(Product(2, "Mouse", 50, 25))
    return store


@pytest.fixture
def filled_store(store):
    """Prepare a cart containing two laptops and three mice."""
    store.cart.add_to_cart(1, 2)
    store.cart.add_to_cart(2, 3)
    return store
