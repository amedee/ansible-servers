"""Tests for the human-readable Ansible CI test runner."""

from __future__ import annotations

import pathlib
import subprocess
import sys
import tempfile
import unittest


SCRIPT = pathlib.Path(__file__).resolve().parents[2] / ".github/scripts/run_ansible_ci_tests.py"


class RunAnsibleCiTestsTest(unittest.TestCase):
    """Verify test discovery output and process status in isolation."""

    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.directory = pathlib.Path(self.temporary_directory.name)
        test_directory = self.directory / "tests" / "ci"
        test_directory.mkdir(parents=True)
        self.test_file = test_directory / "test_sample.py"

    def run_runner(self, test_source: str) -> subprocess.CompletedProcess[str]:
        """Run the script against a temporary test suite."""
        self.test_file.write_text(test_source, encoding="utf-8")

        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=self.directory,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_prints_short_description_and_returns_success(self) -> None:
        """Display readable test descriptions and return zero on success."""
        result = self.run_runner(
            "import unittest\n"
            "class SampleTest(unittest.TestCase):\n"
            "    def test_example(self):\n"
            "        'A readable test description.'\n"
            "        self.assertTrue(True)\n"
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("A readable test description. ... ok", result.stderr)

    def test_failed_test_returns_nonzero(self) -> None:
        """Keep failed test suites as failing process executions."""
        result = self.run_runner(
            "import unittest\n"
            "class SampleTest(unittest.TestCase):\n"
            "    def test_failure(self):\n"
            "        'A failing test.'\n"
            "        self.fail('expected failure')\n"
        )

        self.assertEqual(1, result.returncode)
        self.assertIn("A failing test. ... FAIL", result.stderr)


if __name__ == "__main__":
    unittest.main()
