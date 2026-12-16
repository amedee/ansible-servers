"""Detect Ansible roles affected by a Git change."""

from __future__ import annotations

import argparse
import dataclasses
import json
import pathlib
import subprocess

GLOBAL_PATHS = {
    "ansible.cfg",
    "requirements-molecule.txt",
    "requirements.yml",
    "requirements.txt",
}
GLOBAL_DIRECTORIES = {"group_vars", "host_vars", "inventory", "playbooks"}
IGNORED_DIRECTORIES = {".github", "tests"}


@dataclasses.dataclass(frozen=True)
class ChangePlan:
    """Describe whether a change needs a full run or only selected roles."""

    mode: str
    roles: list[str]


def git_output(*arguments: str) -> str:
    """Run Git and return its UTF-8 output."""
    result = subprocess.run(
        ["git", *arguments],
        check=True,
        capture_output=True,
        text=True,
    )

    return result.stdout


def role_directories(revision: str) -> set[str]:
    """Return the role directories present at a Git revision."""
    try:
        output = git_output("ls-tree", "-d", "--name-only", f"{revision}:roles")
    except subprocess.CalledProcessError:
        return set()

    return set(output.splitlines())


def detect_changes(base: str, head: str, force_full: bool = False) -> ChangePlan:
    """Classify changed paths as full, role-specific, or no-op."""
    full_run = force_full or not base or not head or set(base) == {"0"}
    changed_paths = []
    base_roles = set()
    head_roles = set()

    if not full_run:
        try:
            changed_paths = git_output(
                "diff",
                "--no-renames",
                "--name-only",
                "-z",
                f"{base}...{head}",
            ).split("\0")
            base_roles = role_directories(base)
            head_roles = role_directories(head)
        except subprocess.CalledProcessError:
            full_run = True

    if base_roles - head_roles:
        full_run = True

    changed_roles = set()

    if not full_run:
        for path in changed_paths:
            parts = pathlib.PurePosixPath(path).parts

            if not path or path.endswith(".md") or (parts and parts[0] in IGNORED_DIRECTORIES):
                continue

            if path in GLOBAL_PATHS or (parts and parts[0] in GLOBAL_DIRECTORIES):
                full_run = True
                break

            if parts and parts[0] == "roles":
                if len(parts) < 3 or parts[1] not in head_roles:
                    full_run = True
                    break

                changed_roles.add(parts[1])
            else:
                full_run = True
                break

    if full_run:
        return ChangePlan("full", [])

    if changed_roles:
        return ChangePlan("roles", sorted(changed_roles))

    return ChangePlan("none", [])


def main() -> None:
    """Run the command-line interface."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="")
    parser.add_argument("--head", default="")
    parser.add_argument("--force-full", action="store_true")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    plan = detect_changes(args.base, args.head, args.force_full)
    with pathlib.Path(args.output).open("a", encoding="utf-8") as output:
        output.write(f"mode={plan.mode}\n")
        output.write(f"roles={json.dumps(plan.roles, separators=(',', ':'))}\n")


if __name__ == "__main__":
    main()
