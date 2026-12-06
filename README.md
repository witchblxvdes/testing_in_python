# Testing in Python — Task 17

Two tasks have been completed: Bank Account (Unit Testing) and Online Store (Unit + Integration Testing). Tasks 3 and 4 are not included.

## Running from the Repository Root

Python 3.12 or higher is required. Install the dependencies and run both test suites:

```bash
python -m pip install -r bank_account/requirements.txt
python run_tests.py
```

On Windows, you can use `py` instead of `python`. Both tasks share the same dependencies.

Each task can be run independently. Refer to the README in the corresponding directory. Run the test suites separately because both applications use a package named `app`.

## Local Testing Results

| Task | Passed Tests | Statement Coverage |
|---|---:|---:|
| Bank Account | 67 | 100% |
| Online Store | 84 | 100% |

Reports: `coverage.txt` and `htmlcov/index.html` in each directory. Statement coverage does not guarantee the absence of defects.

## Continuous Integration

The GitHub Actions workflow `.github/workflows/tests.yml` runs both test suites on push and pull request events once the repository is pushed to GitHub. CI is configured but has not yet been run remotely.
