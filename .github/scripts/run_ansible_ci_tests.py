#!/usr/bin/env python3
"""Run Ansible CI helper tests with readable descriptions."""

import unittest


class HumanReadableTestResult(unittest.TextTestResult):
    """Display test descriptions instead of long test identifiers."""

    def getDescription(self, test: unittest.case.TestCase) -> str:
        """Return a test's short description, falling back to its identifier."""
        return test.shortDescription() or test.id()


def main() -> int:
    """Discover and run all Ansible CI helper tests."""
    suite = unittest.defaultTestLoader.discover("tests/ci", pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2, resultclass=HumanReadableTestResult).run(suite)

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
