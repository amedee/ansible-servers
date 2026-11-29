#!/usr/bin/env python3
"""Run Ansible CI helper tests with readable descriptions."""

import unittest
from typing import Any


class HumanReadableTestResult(unittest.TextTestResult):
    """Display test descriptions instead of long test identifiers."""

    def getDescription(self, test: unittest.case.TestCase) -> str:
        """Return a test's short description, falling back to its identifier."""
        return test.shortDescription() or test.id()


def human_readable_test_result(
    stream: Any, descriptions: bool, verbosity: int, *, durations: int | None = None
) -> HumanReadableTestResult:
    """Create a human-readable test result for TextTestRunner."""
    return HumanReadableTestResult(stream, descriptions, verbosity, durations=durations)


def main() -> int:
    """Discover and run all Ansible CI helper tests."""
    suite = unittest.defaultTestLoader.discover("tests/ci", pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2, resultclass=human_readable_test_result).run(suite)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
