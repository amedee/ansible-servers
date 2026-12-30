"""Tests for Ansible change detection."""

from __future__ import annotations

import contextlib
import pathlib
import shutil
import subprocess
import tempfile
import unittest

import ansible_changes


class AnsibleChangesTest(unittest.TestCase):
    """Verify role selection and full-run fallbacks."""

    def setUp(self) -> None:
        self.repository = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.repository)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")

    def git(self, *arguments: str) -> str:
        """Run Git in the temporary repository."""
        result = subprocess.run(
            ["git", *arguments],
            cwd=self.repository,
            check=True,
            capture_output=True,
            text=True,
        )

        return result.stdout.strip()

    def commit(self, message: str) -> str:
        """Commit staged files and return the new revision."""
        self.git("add", "--all")
        self.git("commit", "-m", message)

        return self.git("rev-parse", "HEAD")

    def write(self, path: str, contents: str) -> None:
        """Write a file in the temporary repository."""
        file_path = self.repository / path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(contents, encoding="utf-8")

    def detect_changes(self, base: str, head: str, molecule_only: bool = False) -> ansible_changes.ChangePlan:
        """Detect changes from the temporary repository."""
        with contextlib.chdir(self.repository):
            return ansible_changes.detect_changes(base, head, molecule_only=molecule_only)

    def test_selects_all_changed_roles_without_related_roles(self) -> None:
        """Select all changed role directories, without dependent roles."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write("roles/nginx/tasks/main.yml", "- name: Nginx\n")
        self.write("roles/wp/tasks/main.yml", "- name: WordPress\n")
        base = self.commit("Initial roles")

        self.write("roles/php/tasks/main.yml", "- name: Updated PHP\n")
        self.write("roles/nginx/tasks/main.yml", "- name: Updated Nginx\n")
        head = self.commit("Update PHP and Nginx")

        self.assertEqual(
            ansible_changes.ChangePlan("roles", ["nginx", "php"]),
            self.detect_changes(base, head),
        )

    def test_global_configuration_requires_full_run(self) -> None:
        """Select the full run when inventory changes."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write("inventory/production/hosts.yml", "all:\n")
        base = self.commit("Initial configuration")

        self.write("inventory/production/hosts.yml", "all:\n  hosts: {}\n")
        head = self.commit("Update inventory")

        self.assertEqual(
            ansible_changes.ChangePlan("full", []),
            self.detect_changes(base, head),
        )

    def test_molecule_requirements_change_requires_full_run(self) -> None:
        """Select the full run when Molecule dependencies change."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write("requirements-molecule.txt", "molecule==25.0.0\n")
        base = self.commit("Initial Molecule requirements")

        self.write("requirements-molecule.txt", "molecule==26.0.0\n")
        head = self.commit("Update Molecule requirements")

        self.assertEqual(
            ansible_changes.ChangePlan("full", []),
            self.detect_changes(base, head),
        )

    def test_ci_python_requirements_do_not_run_molecule(self) -> None:
        """Ignore Python requirements that Molecule does not install."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write("requirements.txt", "boto3==1.0.0\n")
        self.write("requirements-ansible-updater.txt", "requests==1.0.0\n")
        base = self.commit("Initial CI Python requirements")

        self.write("requirements.txt", "boto3==2.0.0\n")
        self.write("requirements-ansible-updater.txt", "requests==2.0.0\n")
        head = self.commit("Update CI Python requirements")

        self.assertEqual(
            ansible_changes.ChangePlan("none", []),
            self.detect_changes(base, head),
        )

    def test_deleted_or_renamed_role_requires_full_run(self) -> None:
        """Select the full run when a role is removed or renamed."""
        self.write("roles/old/tasks/main.yml", "- name: Old role\n")
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        base = self.commit("Initial roles")

        shutil.move(self.repository / "roles/old", self.repository / "roles/new")
        head = self.commit("Rename role")

        self.assertEqual(
            ansible_changes.ChangePlan("full", []),
            self.detect_changes(base, head),
        )

    def test_documentation_only_change_is_a_no_op(self) -> None:
        """Ignore documentation-only role changes."""
        self.write("roles/php/README.md", "Role documentation\n")
        base = self.commit("Initial documentation")

        self.write("roles/php/README.md", "Updated role documentation\n")
        head = self.commit("Update role documentation")

        self.assertEqual(
            ansible_changes.ChangePlan("none", []),
            self.detect_changes(base, head),
        )

    def test_molecule_only_push_selects_changed_role(self) -> None:
        """Select the changed role when a push only changes its Molecule tests."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write("roles/php/molecule/default/verify.yml", "- name: Verify\n")
        base = self.commit("Initial Molecule scenario")

        self.write("roles/php/molecule/default/verify.yml", "- name: Updated verify\n")
        head = self.commit("Update Molecule scenario")

        self.assertEqual(
            ansible_changes.ChangePlan("roles", ["php"]),
            self.detect_changes(base, head, molecule_only=True),
        )

    def test_molecule_and_production_role_changes_are_a_no_op_on_push(self) -> None:
        """Skip push runs when Molecule tests and production role files both change."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write("roles/php/molecule/default/verify.yml", "- name: Verify\n")
        base = self.commit("Initial role and scenario")

        self.write("roles/php/molecule/default/verify.yml", "- name: Updated verify\n")
        self.write("roles/php/tasks/main.yml", "- name: Updated PHP\n")
        head = self.commit("Update scenario and role")

        self.assertEqual(
            ansible_changes.ChangePlan("none", []),
            self.detect_changes(base, head, molecule_only=True),
        )

    def test_pipeline_workflow_change_is_a_no_op(self) -> None:
        """Ignore pipeline workflow changes when selecting Molecule scenarios."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write(".github/workflows/pipeline.yml", "name: Pipeline\n")
        base = self.commit("Initial pipeline")

        self.write(".github/workflows/pipeline.yml", "name: Updated pipeline\n")
        head = self.commit("Update pipeline workflow")

        self.assertEqual(
            ansible_changes.ChangePlan("none", []),
            self.detect_changes(base, head),
        )

    def test_workflow_only_change_is_a_no_op(self) -> None:
        """Ignore workflow-only changes when selecting Molecule scenarios."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write(".github/workflows/molecule.yml", "name: Molecule\n")
        base = self.commit("Initial Molecule workflow")

        self.write(".github/workflows/molecule.yml", "name: Updated Molecule\n")
        head = self.commit("Update Molecule workflow")

        self.assertEqual(
            ansible_changes.ChangePlan("none", []),
            self.detect_changes(base, head),
        )

    def test_unclassified_path_requires_full_run(self) -> None:
        """Select a full run for paths not classified as CI or Ansible inputs."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write("custom-config.yml", "setting: old\n")
        base = self.commit("Initial configuration")

        self.write("custom-config.yml", "setting: new\n")
        head = self.commit("Update custom configuration")

        self.assertEqual(
            ansible_changes.ChangePlan("full", []),
            self.detect_changes(base, head),
        )

    def test_ci_tooling_changes_without_role_changes_are_a_no_op(self) -> None:
        """Ignore CI tooling changes when no Ansible files changed."""
        self.write("roles/php/tasks/main.yml", "- name: PHP\n")
        self.write(".github/scripts/ansible_changes.py", "old detector\n")
        self.write(".github/workflows/molecule.yml", "old workflow\n")
        self.write(".github/workflows/pipeline.yml", "old pipeline\n")
        self.write("tests/ci/test_ansible_changes.py", "old test\n")
        base = self.commit("Initial CI tooling")

        self.write(".github/scripts/ansible_changes.py", "new detector\n")
        self.write(".github/workflows/molecule.yml", "new workflow\n")
        self.write(".github/workflows/pipeline.yml", "new pipeline\n")
        self.write("tests/ci/test_ansible_changes.py", "new test\n")
        head = self.commit("Update CI tooling")

        self.assertEqual(
            ansible_changes.ChangePlan("none", []),
            self.detect_changes(base, head),
        )


if __name__ == "__main__":
    unittest.main()
