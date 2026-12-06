"""Unit tests of products and catalog storage."""
import pytest
from app.models.products import Product
from app.repositories.product_repository import ProductRepository


@pytest.mark.parametrize("price,error", [
    (0, ValueError), (-1, ValueError), (True, TypeError), ("50", TypeError),
    (float("nan"), ValueError), (float("inf"), ValueError),
])
def test_invalid_price(price, error):
    with pytest.raises(error):
        Product(1, "Laptop", price, 10)


@pytest.mark.parametrize("quantity,error", [(-1, ValueError), (1.5, TypeError), (True, TypeError)])
def test_invalid_stock(quantity, error):
    with pytest.raises(error):
        Product(1, "Laptop", 50, quantity)


@pytest.mark.parametrize("id,name,error", [(True, "Laptop", TypeError), ("1", "Laptop", TypeError),
                                         (1, None, TypeError), (1, " ", ValueError)])
def test_invalid_product_fields(id, name, error):
    with pytest.raises(error):
        Product(id, name, 50, 1)


def test_valid_product_and_price_update():
    product = Product(1, "Laptop", 1000, 0)
    assert (product.id, product.name, product.price, product.quantity) == (1, "Laptop", 1000, 0)
    product.price = 900
    with pytest.raises(ValueError):
        product.price = -1
    assert product.price == 900


def test_repository_crud():
    repo = ProductRepository()
    product = Product(1, "Laptop", 1000, 10)
    assert repo.get_all_products() == []
    repo.add_product(product)
    assert repo.get_product(1) is product
    listing = repo.get_all_products()
    listing.clear()
    assert repo.get_all_products() == [product]
    repo.remove_product(1)
    assert repo.get_all_products() == []


def test_duplicate_preserves_original():
    repo = ProductRepository()
    product = Product(1, "Laptop", 1000, 10)
    repo.add_product(product)
    with pytest.raises(ValueError):
        repo.add_product(Product(1, "Mouse", 50, 25))
    assert repo.get_product(1) is product


@pytest.mark.parametrize("id,error", [(99, KeyError), (True, TypeError), ("1", TypeError)])
def test_repository_invalid_lookup(store, id, error):
    with pytest.raises(error):
        store.repository.get_product(id)
    with pytest.raises(error):
        store.repository.remove_product(id)
    assert len(store.repository.get_all_products()) == 2


def test_invalid_repository_object():
    with pytest.raises(TypeError):
        ProductRepository().add_product("Laptop")


def test_repository_independence(store):
    assert ProductRepository().get_all_products() == []
    assert len(store.repository.get_all_products()) == 2
