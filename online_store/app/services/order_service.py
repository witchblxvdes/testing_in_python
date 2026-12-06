"""Order creation and checkout orchestration."""
from math import isfinite

from app.models.order import Order, OrderItem
from app.models.products import Product
from app.repositories.product_repository import ProductRepository
from app.services.cart_service import CartService
from app.services.payment_service import PaymentError, PaymentService


class OrderService:
    """Create and pay orders using a shared catalog and cart.

    Only one pending order is permitted per cart. A failed payment
    retains the cart and stock; a new order may subsequently be created.
    """

    def __init__(
        self, repository: ProductRepository, cart: CartService,
        payment_service: PaymentService | None = None,
    ) -> None:
        """Initialize independent order storage and shared dependencies.

        Args:
            repository: Catalog used by the cart.
            cart: Customer shopping cart.
            payment_service: Optional injectable payment simulator.

        Raises:
            ValueError: Cart uses a different repository.
        """
        if cart.repository is not repository:
            raise ValueError("Cart and order service must share a repository.")
        self.repository = repository
        self.cart = cart
        self.payment_service = payment_service if payment_service is not None else PaymentService()
        self.orders: dict[int, Order] = {}
        self.counter = 0

    def create_order(self) -> Order:
        """Create a pending order from the current cart without changing stock.

        Returns:
            Newly created order containing fixed prices and quantities.

        Raises:
            KeyError: A catalog product is missing.
            ValueError: Empty cart, pending order already exists, invalid
                quantity, insufficient stock, or invalid total.
            TypeError: Invalid quantity or ID type.
        """
        products = self.cart.get_cart()
        if not products:
            raise ValueError("Cart is empty.")
        if any(order.status == "pending" for order in self.orders.values()):
            raise ValueError("A pending order already exists.")
        items: dict[int, OrderItem] = {}
        total: int | float = 0
        for product_id, quantity in products.items():
            product = self.repository.get_product(product_id)
            self._validate_available(product, quantity)
            items[product_id] = {
                "name": product.name, "price": product.price, "quantity": quantity,
            }
            try:
                total += product.price * quantity
            except OverflowError as exc:
                raise ValueError("Order total is too large.") from exc
        if isinstance(total, float) and not isfinite(total):
            raise ValueError("Order total must be finite.")
        order = Order(self.counter + 1, items, total)
        self.counter += 1
        self.orders[order.id] = order
        return order

    def get_order(self, order_id: int) -> Order:
        """Return an existing order by ID.

        Raises:
            TypeError: Invalid ID type.
            KeyError: Unknown order ID.
        """
        if not isinstance(order_id, int) or isinstance(order_id, bool):
            raise TypeError("Order ID must be an integer, excluding bool.")
        if order_id not in self.orders:
            raise KeyError(f"Order with ID {order_id} not found.")
        return self.orders[order_id]

    def pay_order(self, order_id: int) -> Order:
        """Pay a pending order and commit inventory changes only on success.

        Args:
            order_id: Identifier of a pending order.

        Returns:
            Order with status paid or failed.

        Raises:
            TypeError: Invalid order ID.
            KeyError: Unknown order or missing product.
            ValueError: Order already processed, cart changed, or stock
                is insufficient. No payment is attempted in these cases.

        Notes:
            PaymentError and gateway connection/time-out errors mark
            the order failed without clearing the cart or changing stock.
            This is a synchronous, single-process educational simulation.
        """
        order = self.get_order(order_id)
        if order.status != "pending":
            raise ValueError("Order has already been processed.")
        items = order.items
        if self.cart.get_cart() != {key: item["quantity"] for key, item in items.items()}:
            order.status = "failed"
            raise ValueError("Cart changed after order creation.")
        stock_changes: list[tuple[Product, int]] = []
        try:
            for product_id, item in items.items():
                product = self.repository.get_product(product_id)
                self._validate_available(product, item["quantity"])
                stock_changes.append((product, product.quantity - item["quantity"]))
        except (KeyError, TypeError, ValueError):
            order.status = "failed"
            raise
        try:
            success = self.payment_service.process_payment(order.total)
        except (PaymentError, ConnectionError, TimeoutError):
            success = False
        if not success:
            order.status = "failed"
            return order
        for product, new_quantity in stock_changes:
            product.quantity = new_quantity
        self.cart.clear_cart()
        order.status = "paid"
        return order

    @staticmethod
    def _validate_available(product: Product, quantity: int) -> None:
        """Ensure a valid requested quantity is available in stock."""
        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise TypeError("Quantity must be an integer, excluding bool.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
        if quantity > product.quantity:
            raise ValueError("Insufficient stock.")
