"""Product model and validation."""
from math import isfinite


class Product:
    """Represent a catalog item with a validated price and stock quantity.

    Attributes:
        id: Read-only integer identifier.
        name: Product name.
        price: Positive finite unit price.
        quantity: Non-negative stock quantity.
    """

    def __init__(self, id: int, name: str, price: int | float, quantity: int) -> None:
        """Initialize a product.

        Args:
            id: Unique catalog identifier.
            name: Non-empty name.
            price: Positive finite unit price.
            quantity: Non-negative stock count.

        Raises:
            TypeError: An argument has an invalid type.
            ValueError: Name, price or quantity is invalid.
        """
        if not isinstance(id, int) or isinstance(id, bool):
            raise TypeError("Product ID must be an integer, excluding bool.")
        if not isinstance(name, str):
            raise TypeError("Product name must be a string.")
        if not name.strip():
            raise ValueError("Product name cannot be empty.")
        self._id = id
        self.name = name
        self.price = price
        self.quantity = quantity

    @property
    def id(self) -> int:
        """Return the immutable catalog identifier."""
        return self._id

    @property
    def price(self) -> int | float:
        """Return the current unit price."""
        return self._price

    @price.setter
    def price(self, price: int | float) -> None:
        """Validate and set the unit price; reject invalid types and values."""
        if not isinstance(price, (int, float)) or isinstance(price, bool):
            raise TypeError("Price must be an int or float, excluding bool.")
        if isinstance(price, float) and not isfinite(price):
            raise ValueError("Price must be finite.")
        if price <= 0:
            raise ValueError("Price must be greater than zero.")
        self._price = price

    @property
    def quantity(self) -> int:
        """Return the number of units in stock."""
        return self._quantity

    @quantity.setter
    def quantity(self, quantity: int) -> None:
        """Set stock to a non-negative integer, rejecting invalid values."""
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("Quantity must be an integer, excluding bool.")
        if quantity < 0:
            raise ValueError("Stock quantity cannot be negative.")
        self._quantity = quantity
