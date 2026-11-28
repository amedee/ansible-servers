"""Determine which inventory-group smoke tests cover an Ansible run."""

from __future__ import annotations

import argparse
import ast
import dataclasses
import pathlib
import re
import subprocess


@dataclasses.dataclass
class PlayPlan:
    """Describe the selected tasks and resolved hosts for one play."""

    patterns: list[str] = dataclasses.field(default_factory=list)
    hosts: set[str] = dataclasses.field(default_factory=set)
    has_tasks: bool = False
    section: str = ""


@dataclasses.dataclass(frozen=True)
class SmokeScope:
    """Identify the smoke tests relevant to the selected deployment."""

    web: bool
    mail: bool


PLAY_HEADER = re.compile(r"^\s+play #\d+ \(.*\):")
HOST_SECTION = re.compile(r"^hosts \(\d+\):$")
GROUP_PATTERNS = {"blogs": "web", "mailservers": "mail"}


def parse_plan(output: str) -> list[PlayPlan]:
    """Parse Ansible's combined ``--list-tasks --list-hosts`` output."""
    plays: list[PlayPlan] = []
    current: PlayPlan | None = None

    for line in output.splitlines():
        if PLAY_HEADER.match(line):
            current = PlayPlan()
            plays.append(current)
            continue

        if current is None:
            continue

        stripped = line.strip()

        if stripped.startswith("pattern:"):
            current.patterns = ast.literal_eval(stripped.partition(":")[2].strip())
        elif HOST_SECTION.match(stripped):
            current.section = "hosts"
        elif stripped == "tasks:":
            current.section = "tasks"
        elif stripped and current.section == "hosts":
            current.hosts.add(stripped)
        elif stripped and current.section == "tasks":
            current.has_tasks = True

    if not plays or any(not play.patterns for play in plays):
        raise ValueError("Could not parse Ansible play host and task plan")

    return plays


def pattern_includes_group(pattern: str, group: str) -> bool:
    """Return whether an Ansible host pattern includes an inventory group."""
    terms = re.split(r"[:,&]", pattern)
    return group in terms


def determine_scope(output: str, host: str) -> SmokeScope:
    """Intersect selected task hosts with the inventory's smoke-test groups."""
    plays = parse_plan(output)
    affected_hosts = {play_host for play in plays if play.has_tasks for play_host in play.hosts}
    group_hosts = {
        smoke_test: {
            play_host
            for play in plays
            if any(pattern_includes_group(pattern, group) for pattern in play.patterns)
            for play_host in play.hosts
        }
        for group, smoke_test in GROUP_PATTERNS.items()
    }

    return SmokeScope(
        web=host in affected_hosts and host in group_hosts["web"],
        mail=host in affected_hosts and host in group_hosts["mail"],
    )


def list_plan(playbook: str, inventory: str, host: str, tags: str) -> str:
    """Ask Ansible for selected tasks and resolved target hosts."""
    command = [
        "ansible-playbook",
        playbook,
        "--inventory",
        inventory,
        "--limit",
        host,
        "--list-tasks",
        "--list-hosts",
    ]
    if tags:
        command.extend(("--tags", tags))

    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return result.stdout


def write_scope(output: pathlib.Path, scope: SmokeScope) -> None:
    """Write smoke-test flags using GitHub Actions output syntax."""
    with output.open("a", encoding="utf-8") as output_file:
        output_file.write(f"smoke_web={str(scope.web).lower()}\n")
        output_file.write(f"smoke_mail={str(scope.mail).lower()}\n")


def main() -> None:
    """Run the Ansible plan query and publish the relevant smoke tests."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--playbook", default="playbooks/site.yml")
    parser.add_argument("--inventory", default="inventory/production")
    parser.add_argument("--host", required=True)
    parser.add_argument("--tags", default="")
    parser.add_argument("--output", type=pathlib.Path, required=True)
    args = parser.parse_args()

    plan = list_plan(args.playbook, args.inventory, args.host, args.tags)
    write_scope(args.output, determine_scope(plan, args.host))


if __name__ == "__main__":
    main()
