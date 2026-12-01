#!/usr/bin/env python3
"""Render the public project matrix from governance desired-state.

By default, read governance/desired-state.json from ReSerendipity/.github@main
with gh and check README.md without modifying it. Use --source for generation
from a local governance checkout and --write to update the marked README section.

Exit codes: 0 = current or written successfully; 1 = README drift or size
contract violation; 2 = input, marker, validation, or GitHub API failure.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import re
import subprocess
import sys
from pathlib import Path

OWNER = "ReSerendipity"
GOVERNANCE_REPO = f"{OWNER}/.github"
DESIRED_STATE_PATH = "governance/desired-state.json"
START_MARKER = "<!-- project-matrix:start -->"
END_MARKER = "<!-- project-matrix:end -->"
LIFECYCLE_ORDER = ("active", "maintenance", "archived")
MAX_LINES = 80
MAX_BYTES = 8000
NAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")


class InputError(Exception):
    """The matrix cannot be decided from the available inputs."""


def run_gh(args: list[str]) -> str:
    command = ["gh", "api", *args]
    try:
        proc = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError as exc:
        raise InputError("gh CLI not found; install and authenticate gh before running this check") from exc
    except OSError as exc:
        raise InputError(f"cannot execute gh: {exc}") from exc
    if proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip()
        if len(detail) > 600:
            detail = detail[:600] + "..."
        raise InputError(f"gh api failed (exit {proc.returncode}): {detail}")
    return proc.stdout


def load_desired_state(source: str | None) -> dict:
    if source:
        path = Path(source)
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise InputError(f"cannot read --source {path}: {exc}") from exc
    else:
        encoded = run_gh(
            [
                f"repos/{GOVERNANCE_REPO}/contents/{DESIRED_STATE_PATH}?ref=main",
                "--jq",
                ".content",
            ]
        )
        try:
            raw = base64.b64decode("".join(encoded.split()), validate=True)
        except (binascii.Error, ValueError) as exc:
            raise InputError("gh returned invalid base64 for governance/desired-state.json") from exc
    try:
        data = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InputError(f"cannot parse governance desired-state JSON: {exc}") from exc
    validate_desired_state(data)
    return data


def validate_desired_state(data: object) -> None:
    if not isinstance(data, dict):
        raise InputError("desired-state.json top level must be an object")
    if data.get("owner") != OWNER:
        raise InputError(f"desired-state.json owner must be {OWNER!r}")
    rules = data.get("rules")
    if not isinstance(rules, dict):
        raise InputError("desired-state.json rules must be an object")
    deliveries = rules.get("delivery")
    lifecycles = rules.get("lifecycle")
    if not isinstance(deliveries, dict) or not deliveries:
        raise InputError("desired-state.json rules.delivery must be a non-empty object")
    if not isinstance(lifecycles, dict) or not lifecycles:
        raise InputError("desired-state.json rules.lifecycle must be a non-empty object")
    if set(lifecycles) != set(LIFECYCLE_ORDER):
        raise InputError(
            "desired-state.json rules.lifecycle must define exactly: "
            + ", ".join(LIFECYCLE_ORDER)
        )
    for rule_kind, rule_map in (("delivery", deliveries), ("lifecycle", lifecycles)):
        for key, value in rule_map.items():
            if not isinstance(key, str) or not key or key != key.strip():
                raise InputError(f"desired-state.json rules.{rule_kind} has an invalid key")
            if not isinstance(value, dict):
                raise InputError(f"desired-state.json rules.{rule_kind}.{key} must be an object")

    repos = data.get("repos")
    if not isinstance(repos, list) or not repos:
        raise InputError("desired-state.json repos must be a non-empty array")
    seen: dict[str, int] = {}
    for index, repo in enumerate(repos):
        if not isinstance(repo, dict):
            raise InputError(f"desired-state.json repos[{index}] must be an object")
        name = repo.get("name")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name):
            raise InputError(f"desired-state.json repos[{index}].name is invalid")
        if name in seen:
            raise InputError(
                f"desired-state.json repository names must be unique "
                f"(entries {seen[name]} and {index})"
            )
        seen[name] = index
        visibility = repo.get("visibility")
        if visibility not in {"public", "private"}:
            raise InputError(
                f"desired-state.json repos[{index}].visibility must be public or private"
            )
        if repo.get("delivery") not in deliveries:
            raise InputError(f"desired-state.json repos[{index}].delivery has an unknown enum")
        if repo.get("lifecycle") not in lifecycles:
            raise InputError(f"desired-state.json repos[{index}].lifecycle has an unknown enum")


def list_public_repo_names() -> set[str]:
    output = run_gh(
        [
            f"users/{OWNER}/repos?per_page=100",
            "--paginate",
            "--jq",
            ".[] | [.name, .private] | @tsv",
        ]
    )
    names: set[str] = set()
    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) != 2:
            raise InputError("gh returned an unreadable public repository listing")
        name, private = parts
        if private == "false":
            if not NAME_RE.fullmatch(name):
                raise InputError("gh returned an invalid public repository name")
            names.add(name)
    if not names:
        raise InputError("gh returned no public repositories; refusing to treat that as a clean result")
    return names


def render_matrix(data: dict) -> str:
    public_repos = [repo for repo in data["repos"] if repo["visibility"] == "public"]
    delivery_order = list(data["rules"]["delivery"])
    rows: list[tuple[str, str, list[str]]] = []
    for delivery in delivery_order:
        for lifecycle in LIFECYCLE_ORDER:
            names = sorted(
                (
                    repo["name"]
                    for repo in public_repos
                    if repo["delivery"] == delivery and repo["lifecycle"] == lifecycle
                ),
                key=str.casefold,
            )
            if names:
                rows.append((delivery, lifecycle, names))

    lines = [
        "| delivery | lifecycle | 公开项目 |",
        "|---|---|---|",
    ]
    for delivery, lifecycle, names in rows:
        projects = "<br>".join(f"[{name}](https://github.com/{OWNER}/{name})" for name in names)
        lines.append(f"| {delivery} | {lifecycle} | {projects} |")
    return "\n".join(lines)


def marked_section(readme: str) -> tuple[int, int]:
    if readme.count(START_MARKER) != 1 or readme.count(END_MARKER) != 1:
        raise InputError(
            f"README must contain exactly one {START_MARKER} and one {END_MARKER}"
        )
    start = readme.index(START_MARKER)
    end = readme.index(END_MARKER)
    if end <= start + len(START_MARKER):
        raise InputError("README project-matrix end marker must follow its start marker")
    return start, end + len(END_MARKER)


def replace_marked_section(readme: str, matrix: str) -> str:
    start, end = marked_section(readme)
    newline = "\r\n" if "\r\n" in readme else "\n"
    replacement = newline.join((START_MARKER, matrix, END_MARKER))
    return readme[:start] + replacement + readme[end:]


def check_size(raw: bytes) -> None:
    line_count = len(raw.decode("utf-8").splitlines())
    if line_count > MAX_LINES:
        raise ValueError(f"README.md would be {line_count} lines; limit is {MAX_LINES}")
    if len(raw) > MAX_BYTES:
        raise ValueError(f"README.md would be {len(raw)} bytes; limit is {MAX_BYTES}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", help="local governance desired-state.json instead of gh remote source")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="update the marked README section")
    mode.add_argument("--check", action="store_true", help="compare only (default)")
    parser.add_argument("--readme", default="README.md", help="README path (default: README.md)")
    args = parser.parse_args(argv)

    try:
        data = load_desired_state(args.source)
        public_names = {repo["name"] for repo in data["repos"] if repo["visibility"] == "public"}
        remote_names = list_public_repo_names()
        missing = sorted(public_names - remote_names, key=str.casefold)
        if missing:
            print("public governance repositories missing from the GitHub public repo list:", file=sys.stderr)
            for name in missing:
                print(f"  {name}: https://github.com/{OWNER}/{name}", file=sys.stderr)
            print(
                "update governance/desired-state.json after verifying each rename, archive, or deletion; "
                "entries are never silently filtered",
                file=sys.stderr,
            )
            return 2

        matrix = render_matrix(data)
        readme_path = Path(args.readme)
        try:
            current = readme_path.read_bytes()
            readme = current.decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise InputError(f"cannot read UTF-8 README {readme_path}: {exc}") from exc
        updated = replace_marked_section(readme, matrix).encode("utf-8")
        try:
            check_size(updated)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 1

        if args.write:
            if updated != current:
                try:
                    readme_path.write_bytes(updated)
                except OSError as exc:
                    raise InputError(f"cannot write README {readme_path}: {exc}") from exc
                action = "updated"
            else:
                action = "already current"
        else:
            if updated != current:
                print("project matrix drift detected", file=sys.stderr)
                print(
                    f"run: python .github/scripts/render_project_matrix.py"
                    f"{' --source ' + args.source if args.source else ''} --write",
                    file=sys.stderr,
                )
                return 1
            action = "current"

        row_count = len(matrix.splitlines()) - 2
        print(
            f"project matrix {action}: {len(public_names)} public repositories, "
            f"{row_count} rows, {len(updated.decode('utf-8').splitlines())} lines, "
            f"{len(updated)} bytes"
        )
        return 0
    except InputError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
