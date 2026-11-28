"""Tests for Molecule discovery and coverage reporting."""

from __future__ import annotations

import contextlib
import json
import os
import pathlib
import tempfile
import unittest
from argparse import Namespace
from unittest.mock import patch

import molecule_coverage


class MoleculeCoverageTest(unittest.TestCase):
    """Verify discovery, coverage rendering, and generated artifacts."""

    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.directory = pathlib.Path(self.temporary_directory.name)

    def make_role(self, role: str, description: str = "Example role") -> None:
        """Create role metadata and an optional default scenario."""
        role_directory = self.directory / "roles" / role
        metadata_path = role_directory / "meta" / "main.yml"
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        metadata_path.write_text(
            f"galaxy_info:\n  description: >-\n    {description}\n",
            encoding="utf-8",
        )

    def test_discovery_lists_roles_and_filters_scenarios(self) -> None:
        """List roles alphabetically and filter scenarios by role."""
        for role in ("beta", "alpha"):
            scenario = self.directory / "roles" / role / "molecule" / "default"
            scenario.mkdir(parents=True)
            (scenario / "molecule.yml").touch()
        (self.directory / "roles" / "without-scenario").mkdir(parents=True)

        with contextlib.chdir(self.directory):
            self.assertEqual(
                ["alpha", "beta", "without-scenario"],
                molecule_coverage.discover_roles(),
            )
            self.assertEqual(
                [
                    {
                        "role": "alpha",
                        "scenario": "default",
                        "path": "roles/alpha/molecule/default",
                    }
                ],
                molecule_coverage.discover_scenarios({"alpha"}),
            )

    def test_descriptions_are_normalized_and_pipes_escaped(self) -> None:
        """Flatten metadata whitespace and escape Markdown table separators."""
        self.make_role("mail", "Mail role | processes messages")

        with contextlib.chdir(self.directory):
            descriptions = molecule_coverage.discover_descriptions(["mail"])

        self.assertEqual({"mail": "Mail role \\| processes messages"}, descriptions)

    def test_discovery_command_appends_json_outputs_and_summary(self) -> None:
        """Write role/scenario outputs and repository links to workflow files."""
        scenario = self.directory / "roles" / "alpha" / "molecule" / "default"
        scenario.mkdir(parents=True)
        (scenario / "molecule.yml").touch()
        (self.directory / "roles" / "beta").mkdir(parents=True)
        outputs = self.directory / "output.txt"
        summary = self.directory / "summary.md"
        outputs.write_text("existing\n", encoding="utf-8")
        summary.write_text("existing\n", encoding="utf-8")
        args = Namespace(
            roles_output=str(outputs),
            summary_output=str(summary),
            selected_roles='["alpha"]',
        )

        with contextlib.chdir(self.directory):
            with patch.dict(
                os.environ,
                {
                    "GITHUB_REPOSITORY": "owner/repo",
                    "GITHUB_SHA": "abc123",
                    "GITHUB_SERVER_URL": "https://github.com",
                },
            ):
                molecule_coverage.discover_command(args)

        lines = outputs.read_text(encoding="utf-8").splitlines()
        self.assertEqual("existing", lines[0])
        self.assertEqual(["alpha", "beta"], json.loads(lines[1].split("=", 1)[1]))
        scenarios = json.loads(lines[2].split("=", 1)[1])
        self.assertEqual(["alpha"], [scenario["role"] for scenario in scenarios])
        summary_text = summary.read_text(encoding="utf-8")
        self.assertIn("https://github.com/owner/repo/tree/abc123/roles/alpha", summary_text)

    def test_calculates_coverage_and_color_thresholds(self) -> None:
        """Count distinct covered roles and apply the configured color bands."""
        scenarios = [
            {"role": "alpha", "scenario": "default", "path": "roles/alpha"},
            {"role": "alpha", "scenario": "other", "path": "roles/alpha"},
            {"role": "beta", "scenario": "default", "path": "roles/beta"},
        ]

        self.assertEqual(
            (2, 4, 50),
            molecule_coverage.calculate_coverage(["alpha", "beta", "gamma", "delta"], scenarios),
        )
        self.assertEqual((0, 0, 0), molecule_coverage.calculate_coverage([], []))
        for percentage, color in (
            (90, "brightgreen"),
            (75, "green"),
            (50, "yellow"),
            (25, "orange"),
            (24, "red"),
        ):
            with self.subTest(percentage=percentage):
                self.assertEqual(color, molecule_coverage.coverage_color(percentage))

    def test_render_coverage_marks_tested_roles_and_escapes_descriptions(self) -> None:
        """Render role links, metadata descriptions, and scenario indicators."""
        self.make_role("alpha", "First | role")
        self.make_role("beta", "Second role")
        scenarios = [{"role": "alpha", "scenario": "default", "path": "roles/alpha"}]

        with contextlib.chdir(self.directory):
            with patch.object(molecule_coverage, "repository", return_value="owner/repo"):
                coverage = molecule_coverage.render_coverage(["alpha", "beta"], scenarios)

        self.assertIn("[`alpha`](https://github.com/owner/repo/tree/main/roles/alpha)", coverage)
        self.assertIn("First \\| role | ✅", coverage)
        self.assertIn("Second role | ❌", coverage)

    def test_repository_normalizes_https_and_ssh_remotes(self) -> None:
        """Return owner/repository for supported GitHub remote formats."""
        for remote, expected in (
            ("https://github.com/owner/repo.git\n", "owner/repo"),
            ("git@github.com:owner/repo.git\n", "owner/repo"),
        ):
            with self.subTest(remote=remote):
                with patch.object(
                    molecule_coverage.subprocess,
                    "run",
                    return_value=Namespace(stdout=remote),
                ):
                    self.assertEqual(expected, molecule_coverage.repository())

    def test_update_readme_replaces_or_appends_coverage(self) -> None:
        """Replace a marked section, or append one when markers are absent."""
        replacement = f"{molecule_coverage.COVERAGE_START}\nNew table\n{molecule_coverage.COVERAGE_END}"
        readme = self.directory / "README.md"
        readme.write_text(
            f"Intro\n\n{molecule_coverage.COVERAGE_START}\nOld table\n{molecule_coverage.COVERAGE_END}\n\nTail\n",
            encoding="utf-8",
        )

        molecule_coverage.update_readme(str(readme), replacement)

        self.assertEqual("Intro\n\n" + replacement + "\n\nTail\n", readme.read_text())
        readme.write_text("Intro\n", encoding="utf-8")
        molecule_coverage.update_readme(str(readme), replacement)
        self.assertEqual("Intro\n\n" + replacement + "\n", readme.read_text())

    def test_writes_badge_and_summary(self) -> None:
        """Create the JSON badge and append coverage Markdown to the summary."""
        badge_directory = self.directory / "nested" / "badge"
        summary = self.directory / "summary.md"
        summary.write_text("prior\n", encoding="utf-8")

        molecule_coverage.write_badge(str(badge_directory), 2, 4, 50)
        molecule_coverage.write_coverage_summary(str(summary), "Coverage table")

        badge = json.loads((badge_directory / "molecule-coverage.json").read_text())
        self.assertEqual(
            {
                "schemaVersion": 1,
                "label": "Molecule",
                "message": "2/4 roles (50%)",
                "color": "yellow",
            },
            badge,
        )
        self.assertEqual("prior\nCoverage table\n", summary.read_text())

    def test_coverage_command_updates_readme_badge_and_summary(self) -> None:
        """Generate all coverage artifacts from the workflow command inputs."""
        self.make_role("alpha", "Tested role")
        self.make_role("beta", "Untested role")
        readme = self.directory / "README.md"
        readme.write_text("Project documentation\n", encoding="utf-8")
        summary = self.directory / "summary.md"
        summary.write_text("", encoding="utf-8")
        args = Namespace(
            roles='["alpha", "beta"]',
            scenarios='[{"role": "alpha", "scenario": "default", "path": "roles/alpha/molecule/default"}]',
            readme=str(readme),
            badge_directory=str(self.directory / "badge"),
            summary_output=str(summary),
        )

        with contextlib.chdir(self.directory):
            with patch.object(molecule_coverage, "repository", return_value="owner/repo"):
                molecule_coverage.coverage_command(args)

        readme_text = readme.read_text(encoding="utf-8")
        self.assertIn(molecule_coverage.COVERAGE_START, readme_text)
        self.assertIn("Tested role | ✅", readme_text)
        self.assertIn("Untested role | ❌", readme_text)
        badge = json.loads((self.directory / "badge" / "molecule-coverage.json").read_text(encoding="utf-8"))
        self.assertEqual("1/2 roles (50%)", badge["message"])
        self.assertEqual("yellow", badge["color"])
        expected_summary = readme_text[readme_text.index(molecule_coverage.COVERAGE_START) :].rstrip() + "\n"
        self.assertEqual(
            expected_summary,
            summary.read_text(encoding="utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
