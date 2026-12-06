# Task 17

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

## Bank Account — Unit Testing

Methods: `deposit`, `withdraw`, `transfer`, `get_balance`, and `get_transaction_history`.

Tests cover valid and invalid arguments, boundary values (0, 1, -1, the balance, and the balance + 1), transaction history, account independence, and unchanged state when errors occur.

### Identified and Fixed Defects

| Identified Defect or Potential Risk | Implemented Solution |
|---|---|
| Invalid balances could pass through independent if statements. | Guard clauses with exceptions. |
| Boolean values were accepted as integers. | Explicit exclusion of bool. |
| withdraw(0) was allowed. | Require a strictly positive amount. |
| Transaction history could reference internal nested dictionaries. | Use deepcopy. |
| One balance could change before an error occurred in the other. | Calculate both new balances before assigning them. |
| NaN, infinity, and floating-point overflow. | Validate the finiteness of arguments and results. |

Limitations: int and float are used for this educational project. Real financial systems require exact decimal arithmetic and transactional storage.

Result: 67 passed, 100% statement coverage.
