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
}
IGNORED_FILES = {"requirements.txt", "requirements-ansible-updater.txt"}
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


def has_non_molecule_role_changes(changed_paths: list[str]) -> bool:
    """Return whether any changed role path is outside a Molecule directory."""
    for path in changed_paths:
        parts = pathlib.PurePosixPath(path).parts
        if parts and parts[0] == "roles" and (len(parts) < 3 or parts[2] != "molecule"):
            return True

    return False


def classify_path(path: str, head_roles: set[str]) -> tuple[bool, str | None]:
    """Return whether a path requires a full run and its changed role, if any."""
    parts = pathlib.PurePosixPath(path).parts

    if (
        not path
        or path in IGNORED_FILES
        or path.endswith(".md")
        or (parts and parts[0] in IGNORED_DIRECTORIES)
    ):
        return False, None

    if path in GLOBAL_PATHS or (parts and parts[0] in GLOBAL_DIRECTORIES):
        return True, None

    if parts and parts[0] == "roles":
        if len(parts) < 3 or parts[1] not in head_roles:
            return True, None
        return False, parts[1]

    return True, None


def classify_paths(
    changed_paths: list[str],
    base_roles: set[str],
    head_roles: set[str],
    molecule_only: bool,
) -> ChangePlan:
    """Classify changed paths into a full run, role-specific run, or no-op."""
    if molecule_only and has_non_molecule_role_changes(changed_paths):
        return ChangePlan("none", [])

    if base_roles - head_roles:
        return ChangePlan("full", [])

    changed_roles = set()
    for path in changed_paths:
        full_run, role = classify_path(path, head_roles)
        if full_run:
            return ChangePlan("full", [])
        if role:
            changed_roles.add(role)

    if changed_roles:
        return ChangePlan("roles", sorted(changed_roles))

    return ChangePlan("none", [])


def detect_changes(
    base: str,
    head: str,
    force_full: bool = False,
    molecule_only: bool = False,
) -> ChangePlan:
    """Classify changed paths as full, role-specific, or no-op."""
    if force_full or not base or not head or set(base) == {"0"}:
        return ChangePlan("full", [])

    try:
        changed_paths = git_output(
            "diff",
            "--no-renames",
            "--name-only",
            "-z",
            f"{base}...{head}",
        ).split("\0")
    except subprocess.CalledProcessError:
        return ChangePlan("full", [])

    return classify_paths(
        changed_paths,
        role_directories(base),
        role_directories(head),
        molecule_only,
    )


def main() -> None:
    """Run the command-line interface."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="")
    parser.add_argument("--head", default="")
    parser.add_argument("--force-full", action="store_true")
    parser.add_argument(
        "--molecule-only",
        action="store_true",
        help="skip role changes outside Molecule tests",
    )
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    plan = detect_changes(
        args.base,
        args.head,
        force_full=args.force_full,
        molecule_only=args.molecule_only,
    )
    with pathlib.Path(args.output).open("a", encoding="utf-8") as output:
        output.write(f"mode={plan.mode}\n")
        output.write(f"roles={json.dumps(plan.roles, separators=(',', ':'))}\n")


if __name__ == "__main__":
    main()
