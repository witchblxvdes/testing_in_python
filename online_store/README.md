## Installation and Usage

Open a terminal in this task directory. Python 3.12 or higher is required.

```bash
python -m pip install -r requirements.txt
python -m pytest -v
python -m pytest --cov=app --cov-report=term-missing
python -m pytest --cov=app --cov-report=html
```

HTML report: open `htmlcov/index.html` in your browser.
Text report: `coverage.txt`.

The tests use independent fixtures with the default function scope and parametrization. No database or external services are required.

## Online Store — Unit & Integration Testing

- Product — a model with price and stock validation.
- ProductRepository — CRUD operations for the product catalog.
- CartService — adding and removing products, updating quantities, and calculating the cart total.
- OrderService — creating order snapshots, validating stock, processing payments, and updating inventory.
- PaymentService — deterministic payment simulation.
- OnlineStore — integrates the components; checkout() creates and pays for an order.

Example from the task root:

```python
from app.online_store import OnlineStore
from app.models.products import Product

store = OnlineStore()
store.repository.add_product(Product(1, "Laptop", 1000, 10))
store.cart.add_to_cart(1, 2)
store.repository.add_product(Product(2, "Mouse", 50, 25))
store.cart.add_to_cart(2, 3)
assert store.cart.calculate_total() == 2150
order = store.checkout()
assert order.status == "paid"
assert store.repository.get_product(1).quantity == 8
```

Payments succeed by default; unittest.mock.patch.object simulates payment failures and technical errors. Stock remains unchanged until payment succeeds. Only one pending order per cart is allowed; repeated payment for paid or failed orders is prohibited. A new order may be created after a failed order. Prices are fixed at order creation; zero prices are prohibited. If the cart changes before payment, the previous order is marked failed and a new order may be created.

### Identified and Fixed Defects

| Identified Defect or Potential Risk | Implemented Solution |
|---|---|
| Duplicate IDs could overwrite products. | Validate ID uniqueness. |
| Repeated additions could exceed available stock. | Validate cumulative quantity. |
| update_cart could add products missing from the cart. | Validate presence and replace the quantity directly. |
| Catalog changes could affect existing order data. | Use deepcopy for snapshots and fix order totals. |
| Stock could change after order creation. | Revalidate stock before payment. |
| Failed payments could modify inventory. | Update inventory only after successful payment. |
| Duplicate checkout or payment could deduct stock twice. | Validate pending orders and order status. |
| Invalid prices could enter calculations. | Validate prices in the property setter. |

Limitations: a single-threaded, in-memory simulation without real payments, concurrent transactions, delivery, or a database.

Result: 84 passed, 100% statement coverage.
