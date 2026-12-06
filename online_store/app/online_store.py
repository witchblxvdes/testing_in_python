"""Composition root for the online store."""
from app.models.order import Order
from app.repositories.product_repository import ProductRepository
from app.services.cart_service import CartService
from app.services.order_service import OrderService
from app.services.payment_service import PaymentService


class OnlineStore:
    """Connect the catalog, cart, orders and simulated payment service."""

    def __init__(self, payment_service: PaymentService | None = None) -> None:
        """Create one shared catalog and cart for this store instance.

        Args:
            payment_service: Optional payment simulator for testing.
        """
        self.repository = ProductRepository()
        self.cart = CartService(self.repository)
        self.payment_service = payment_service if payment_service is not None else PaymentService()
        self.order_service = OrderService(self.repository, self.cart, self.payment_service)

    def checkout(self) -> Order:
        """Create and pay an order; return the resulting order status."""
        order = self.order_service.create_order()
        return self.order_service.pay_order(order.id)
