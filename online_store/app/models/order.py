"""Order model with independent purchase snapshots."""
from copy import deepcopy
from typing import TypedDict


class OrderItem(TypedDict):
    """Describe a product at the time of order creation."""

    name: str
    price: int | float
    quantity: int


class Order:
    """Represent an order and its lifecycle.

    Attributes:
        id: Unique order identifier.
        items: Independent snapshot of ordered products.
        total: Fixed purchase total.
        status: Pending, paid or failed.
    """

    def __init__(self, id: int, items: dict[int, OrderItem], total: int | float) -> None:
        """Create a pending order.

        Args:
            id: Order identifier.
            items: Mapping from product IDs to purchase details.
            total: Total purchase amount.
        """
        self.id = id
        self._items = deepcopy(items)
        self._total = total
        self.status = "pending"

    @property
    def items(self) -> dict[int, OrderItem]:
        """Return a deep copy of the purchase snapshot."""
        return deepcopy(self._items)

    @property
    def total(self) -> int | float:
        """Return the fixed total captured at creation."""
        return self._total
