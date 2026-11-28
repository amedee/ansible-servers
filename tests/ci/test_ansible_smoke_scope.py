"""Tests for inventory-aware smoke-test scope detection."""

from __future__ import annotations

import unittest

import ansible_smoke_scope


def plan(play_specs: list[tuple[str, list[str], list[str], list[str]]]) -> str:
    """Build representative output from Ansible's combined list commands."""
    output = ["playbook: playbooks/site.yml"]

    for index, (pattern, patterns, hosts, tasks) in enumerate(play_specs, start=1):
        output.extend(
            [
                f"  play #{index} ({pattern}): Example play\tTAGS: []",
                f"    pattern: {patterns!r}",
                f"    hosts ({len(hosts)}):",
                *[f"      {host}" for host in hosts],
                "    tasks:",
                *[f"      role : {task}\tTAGS: [role]" for task in tasks],
            ]
        )

    return "\n".join(output)


class AnsibleSmokeScopeTest(unittest.TestCase):
    """Verify scope decisions follow selected tasks and resolved hosts."""

    def test_role_tasks_in_blogs_play_only_run_web_smoke_test(self) -> None:
        """Only a host reached by a selected blogs-play task is web-affected."""
        output = plan(
            [
                ("all", ["all"], ["amedee.be"], []),
                ("mailservers", ["mailservers"], [], []),
                ("blogs", ["blogs"], ["amedee.be"], ["Install PHP"]),
                ("all", ["all"], ["amedee.be"], []),
            ]
        )

        self.assertEqual(
            ansible_smoke_scope.SmokeScope(web=True, mail=False),
            ansible_smoke_scope.determine_scope(output, "amedee.be"),
        )

    def test_tagged_tasks_without_a_resolved_host_do_not_trigger_smoke(self) -> None:
        """A task listed for another group's play does not affect this host."""
        output = plan(
            [
                ("all", ["all"], ["box.vangasse.eu"], []),
                ("mailservers", ["mailservers"], ["box.vangasse.eu"], []),
                ("blogs", ["blogs"], [], ["Install PHP"]),
                ("all", ["all"], ["box.vangasse.eu"], []),
            ]
        )

        self.assertEqual(
            ansible_smoke_scope.SmokeScope(web=False, mail=False),
            ansible_smoke_scope.determine_scope(output, "box.vangasse.eu"),
        )

    def test_all_play_tasks_intersect_each_inventory_group(self) -> None:
        """An all-host task triggers only groups containing the target host."""
        output = plan(
            [
                ("all", ["all"], ["box.vangasse.eu"], ["Install Postfix"]),
                ("mailservers", ["mailservers"], ["box.vangasse.eu"], []),
                ("blogs", ["blogs"], [], []),
                ("all", ["all"], ["box.vangasse.eu"], []),
            ]
        )

        self.assertEqual(
            ansible_smoke_scope.SmokeScope(web=False, mail=True),
            ansible_smoke_scope.determine_scope(output, "box.vangasse.eu"),
        )

    def test_full_execution_runs_smoke_for_each_affected_group(self) -> None:
        """Full plans include tasks for both groups across host deployments."""
        web_output = plan(
            [
                ("all", ["all"], ["amedee.be"], ["Base setup"]),
                ("mailservers", ["mailservers"], [], ["Mail setup"]),
                ("blogs", ["blogs"], ["amedee.be"], ["Web setup"]),
                ("all", ["all"], ["amedee.be"], ["Reboot"]),
            ]
        )
        mail_output = plan(
            [
                ("all", ["all"], ["box.vangasse.eu"], ["Base setup"]),
                ("mailservers", ["mailservers"], ["box.vangasse.eu"], ["Mail setup"]),
                ("blogs", ["blogs"], [], ["Web setup"]),
                ("all", ["all"], ["box.vangasse.eu"], ["Reboot"]),
            ]
        )

        self.assertEqual(
            ansible_smoke_scope.SmokeScope(web=True, mail=False),
            ansible_smoke_scope.determine_scope(web_output, "amedee.be"),
        )
        self.assertEqual(
            ansible_smoke_scope.SmokeScope(web=False, mail=True),
            ansible_smoke_scope.determine_scope(mail_output, "box.vangasse.eu"),
        )

    def test_task_on_a_host_in_both_groups_triggers_both_smoke_tests(self) -> None:
        """Inventory membership, not role names, determines smoke categories."""
        output = plan(
            [
                ("all", ["all"], ["shared.example"], ["Shared setup"]),
                ("mailservers", ["mailservers"], ["shared.example"], []),
                ("blogs", ["blogs"], ["shared.example"], []),
            ]
        )

        self.assertEqual(
            ansible_smoke_scope.SmokeScope(web=True, mail=True),
            ansible_smoke_scope.determine_scope(output, "shared.example"),
        )

    def test_affected_host_outside_smoke_groups_runs_neither_test(self) -> None:
        """A targeted host in neither inventory group is not smoke-tested."""
        output = plan(
            [
                ("all", ["all"], ["other.example"], ["Base setup"]),
                ("mailservers", ["mailservers"], [], []),
                ("blogs", ["blogs"], [], []),
            ]
        )

        self.assertEqual(
            ansible_smoke_scope.SmokeScope(web=False, mail=False),
            ansible_smoke_scope.determine_scope(output, "other.example"),
        )


if __name__ == "__main__":
    unittest.main()
