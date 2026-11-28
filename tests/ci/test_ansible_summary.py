"""Tests for the Ansible log summary generator."""

import contextlib
import io
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

import ansible_summary


class AnsibleSummaryTest(unittest.TestCase):
    """Verify CLI validation and Ansible recap rendering."""

    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.directory = pathlib.Path(self.temporary_directory.name)

    def run_main(self, *arguments: str) -> tuple[int, str]:
        """Run the summary CLI and capture its output."""
        output = io.StringIO()
        with patch.object(sys, "argv", ["ansible_summary.py", *arguments]):
            with contextlib.redirect_stdout(output):
                status = ansible_summary.main()

        return status, output.getvalue()

    def test_usage_error_returns_failure(self) -> None:
        """Require exactly one log-file argument."""
        status, output = self.run_main()

        self.assertEqual(1, status)
        self.assertIn("Usage: ansible_summary.py <ansible.log>", output)

    def test_missing_log_reports_no_log(self) -> None:
        """Treat an absent Ansible log as an empty summary, not an error."""
        status, output = self.run_main(str(self.directory / "missing.log"))

        self.assertEqual(0, status)
        self.assertIn("## 🚀 Ansible result", output)
        self.assertIn("No Ansible log found.", output)

    def test_log_without_recap_reports_no_recap(self) -> None:
        """Report when the log contains no recap rows."""
        logfile = self.directory / "ansible.log"
        logfile.write_text("Ansible started\n", encoding="utf-8")

        status, output = self.run_main(str(logfile))

        self.assertEqual(0, status)
        self.assertIn("No Ansible recap found.", output)

    def test_renders_all_recap_hosts_and_counters(self) -> None:
        """Render each host's recap counters in the Markdown table."""
        logfile = self.directory / "ansible.log"
        logfile.write_text(
            "web.example : ok=5 changed=2 unreachable=0 failed=0\n"
            "mail.example : ok=4 changed=1 unreachable=1 failed=2\n",
            encoding="utf-8",
        )

        status, output = self.run_main(str(logfile))

        self.assertEqual(0, status)
        self.assertIn("| Host | OK | Changed | Failed | Unreachable |", output)
        self.assertIn("| web.example | 5 | 2 | 0 | 0 |", output)
        self.assertIn("| mail.example | 4 | 1 | 2 | 1 |", output)


if __name__ == "__main__":
    unittest.main()
