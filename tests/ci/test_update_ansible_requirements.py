"""Tests for Ansible Galaxy version lookup and requirements updates."""

from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import requests
import update_ansible_requirements
from ruamel.yaml import YAML

SCRIPTS_DIRECTORY = pathlib.Path(__file__).resolve().parents[2] / ".github/scripts"


class UpdateAnsibleRequirementsTest(unittest.TestCase):
    """Verify version selection, request handling, and file updates."""

    def get_version(self, item_type: str, response_data: dict[str, object]) -> str | None:
        """Return a version from a mocked Galaxy API response."""
        response = Mock()
        response.json.return_value = response_data
        with patch.object(requests, "get", return_value=response):
            return update_ansible_requirements.get_latest_galaxy_version("acme", "worker", item_type)

    def test_role_latest_version_uses_first_result_version(self) -> None:
        """Return the first version listed for a Galaxy role."""
        self.assertEqual(
            "2.0.0",
            self.get_version("role", {"results": [{"summary_fields": {"versions": [{"name": "2.0.0"}]}}]}),
        )

    def test_missing_role_versions_return_none(self) -> None:
        """Return no version when Galaxy has no role results or versions."""
        self.assertIsNone(self.get_version("role", {}))
        self.assertIsNone(self.get_version("role", {"results": [{"summary_fields": {"versions": []}}]}))

    def test_collection_version_prefers_highest_or_sorts_available_versions(self) -> None:
        """Use Galaxy's highest-version field, otherwise semantic ordering."""
        self.assertEqual(
            "3.0.0",
            self.get_version(
                "collection",
                {"highest_version": {"version": "3.0.0"}, "data": [{"version": "1.0.0"}]},
            ),
        )
        self.assertEqual(
            "1.10.0",
            self.get_version("collection", {"data": [{"version": "1.9.0"}, {"version": "1.10.0"}]}),
        )

    def test_collection_without_versions_returns_none(self) -> None:
        """Handle empty version data and malformed version strings."""
        self.assertIsNone(self.get_version("collection", {}))
        self.assertIsNone(self.get_version("collection", {"data": [{"version": "not-a-version"}]}))

    def test_galaxy_request_uses_endpoint_and_handles_http_errors(self) -> None:
        """Request a role version and safely return none for network failures."""
        response = Mock()
        response.json.return_value = {"results": [{"summary_fields": {"versions": [{"name": "2.1.0"}]}}]}
        with patch.object(requests, "get", return_value=response) as get:
            version = update_ansible_requirements.get_latest_galaxy_version("acme", "worker", "role")

        self.assertEqual("2.1.0", version)
        get.assert_called_once_with(
            "https://galaxy.ansible.com/api/v1/roles/?namespace=acme&name=worker",
            timeout=10.0,
            headers={"Accept": "application/json"},
        )
        with patch.object(requests, "get", side_effect=requests.RequestException("offline")):
            self.assertIsNone(update_ansible_requirements.get_latest_galaxy_version("acme", "worker", "role"))

        collection_response = Mock()
        collection_response.json.return_value = {
            "highest_version": {"version": "4.0.0"},
            "data": [{"version": "3.0.0"}],
        }
        with patch.object(requests, "get", return_value=collection_response) as get:
            version = update_ansible_requirements.get_latest_galaxy_version("community", "general", "collection")

        self.assertEqual("4.0.0", version)
        get.assert_called_once_with(
            "https://galaxy.ansible.com/api/v3/plugin/ansible/content/published"
            "/collections/index/community/general/versions/",
            timeout=10.0,
            headers={"Accept": "application/json"},
        )

    def test_updates_roles_and_collections_without_network(self) -> None:
        """Update valid dependency entries while ignoring malformed role names."""
        with tempfile.TemporaryDirectory() as temporary_directory:
            requirements_path = pathlib.Path(temporary_directory) / "requirements.yml"
            requirements_path.write_text(
                "---\n"
                "roles:\n"
                "  - name: acme.worker\n"
                '    version: "1.0.0"\n'
                "  - name: malformed\n"
                '    version: "1.0.0"\n'
                "collections:\n"
                "  - name: community.general\n"
                '    version: "1.0.0"\n',
                encoding="utf-8",
            )

            with patch.object(
                update_ansible_requirements,
                "get_latest_galaxy_version",
                side_effect=["2.0.0", "3.0.0"],
            ) as get_latest:
                update_ansible_requirements.update_requirements(str(requirements_path))

            data = YAML(typ="safe").load(requirements_path.read_text(encoding="utf-8"))
            self.assertEqual("2.0.0", data["roles"][0]["version"])
            self.assertEqual("1.0.0", data["roles"][1]["version"])
            self.assertEqual("3.0.0", data["collections"][0]["version"])
            self.assertEqual(2, get_latest.call_count)

    def test_import_does_not_read_requirements_or_make_requests(self) -> None:
        """Keep importing the helper safe outside the repository directory."""
        with tempfile.TemporaryDirectory() as working_directory:
            environment = os.environ.copy()
            environment["PYTHONPATH"] = str(SCRIPTS_DIRECTORY)
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import update_ansible_requirements",
                ],
                cwd=working_directory,
                env=environment,
                check=False,
                capture_output=True,
                text=True,
            )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
