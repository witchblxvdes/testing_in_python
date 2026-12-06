"""Shopping cart service."""
from app.models.products import Product
from app.repositories.product_repository import ProductRepository


class CartService:
    """Maintain chosen quantities independently of warehouse stock."""

    def __init__(self, repository: ProductRepository) -> None:
        """Initialize an empty cart using an existing catalog.

        Args:
            repository: Shared product repository.

        Raises:
            TypeError: Invalid repository type.
        """
        if not isinstance(repository, ProductRepository):
            raise TypeError("Expected a ProductRepository instance.")
        self.repository = repository
        self.cart: dict[int, int] = {}

    def add_to_cart(self, product_id: int, quantity: int) -> None:
        """Add units, accumulating quantities for repeated additions.

        Args:
            product_id: Catalog product ID.
            quantity: Positive number of units to add.

        Raises:
            TypeError: Invalid ID or quantity type.
            KeyError: Unknown product.
            ValueError: Invalid quantity or insufficient stock.
        """
        self._validate_quantity(quantity)
        product = self.repository.get_product(product_id)
        new_quantity = self.cart.get(product_id, 0) + quantity
        self._validate_stock(product, new_quantity)
        self.cart[product_id] = new_quantity

    def remove_from_cart(self, product_id: int) -> None:
        """Remove the entire cart position, even if absent from the catalog.

        Args:
            product_id: Cart product ID.

        Raises:
            TypeError: Invalid ID type.
            KeyError: Product is not in the cart.
        """
        self._validate_cart_product(product_id)
        del self.cart[product_id]

    def update_cart(self, product_id: int, quantity: int) -> None:
        """Replace the quantity of an existing cart position.

        Args:
            product_id: Existing cart product ID.
            quantity: New positive quantity.

        Raises:
            TypeError: Invalid ID or quantity type.
            KeyError: Missing cart or catalog product.
            ValueError: Invalid quantity or insufficient stock.
        """
        self._validate_quantity(quantity)
        self._validate_cart_product(product_id)
        product = self.repository.get_product(product_id)
        self._validate_stock(product, quantity)
        self.cart[product_id] = quantity

    def calculate_total(self) -> int | float:
        """Return the sum of current prices times selected quantities.

        Returns:
            Cart value, or zero for an empty cart.

        Raises:
            KeyError: Product no longer exists in the catalog.
        """
        total = 0
        for product_id, quantity in self.cart.items():
            product = self.repository.get_product(product_id)
            total += product.price * quantity
        return total

    def get_cart(self) -> dict[int, int]:
        """Return an independent copy of the cart ID-to-quantity mapping."""
        return self.cart.copy()

    def clear_cart(self) -> None:
        """Empty the cart without changing warehouse stock."""
        self.cart.clear()

    @staticmethod
    def _validate_quantity(quantity: int) -> None:
        """Reject non-integer, boolean and non-positive quantities."""
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("Quantity must be an integer, excluding bool.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

    @staticmethod
    def _validate_stock(product: Product, quantity: int) -> None:
        """Raise ValueError when requested quantity exceeds stock."""
        if quantity > product.quantity:
            raise ValueError("Insufficient stock.")

    def _validate_cart_product(self, product_id: int) -> None:
        """Validate ID type and membership without consulting the catalog."""
        if not isinstance(product_id, int) or isinstance(product_id, bool):
            raise TypeError("Product ID must be an integer, excluding bool.")
        if product_id not in self.cart:
            raise KeyError(f"Product with ID {product_id} not found in the cart.")
