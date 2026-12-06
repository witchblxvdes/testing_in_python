"""Run the two independent test suites in their own working directories."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main() -> int:
    """Execute both suites and return a nonzero code if either fails."""
    failed = False
    for task in ("bank_account", "online_store"):
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-v", "--cov=app",
             "--cov-report=term-missing", "--cov-report=html"],
            cwd=ROOT / task, check=False,
        )
        failed |= result.returncode != 0
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
