"""In-memory product repository."""
from app.models.products import Product


class ProductRepository:
    """Store products indexed by unique integer IDs."""

    def __init__(self) -> None:
        """Initialize an independent empty catalog."""
        self.products: dict[int, Product] = {}

    def add_product(self, product: Product) -> None:
        """Store a product without overwriting existing entries.

        Args:
            product: Product to store.

        Raises:
            TypeError: Invalid product or ID type.
            ValueError: Duplicate product ID.
        """
        if not isinstance(product, Product):
            raise TypeError("Expected a Product instance.")
        self._validate_product_id(product.id)
        if product.id in self.products:
            raise ValueError(f"Product with ID {product.id} already exists.")
        self.products[product.id] = product

    def get_product(self, product_id: int) -> Product:
        """Return the product associated with an ID.

        Args:
            product_id: Integer product identifier.

        Returns:
            The stored product instance.

        Raises:
            TypeError: Invalid ID type.
            KeyError: Product does not exist.
        """
        self._validate_product_id(product_id)
        if product_id not in self.products:
            raise KeyError(f"Product with ID {product_id} not found.")
        return self.products[product_id]

    def get_all_products(self) -> list[Product]:
        """Return a new list of stored instances in insertion order."""
        return list(self.products.values())

    def remove_product(self, product_id: int) -> None:
        """Remove a product; raise TypeError or KeyError for an invalid ID."""
        self.get_product(product_id)
        del self.products[product_id]

    @staticmethod
    def _validate_product_id(product_id: int) -> None:
        """Reject non-integer IDs and booleans."""
        if not isinstance(product_id, int) or isinstance(product_id, bool):
            raise TypeError("Product ID must be an integer, excluding bool.")
