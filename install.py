#!/usr/bin/env python3
"""Install the checked-out Hermes skill through Skills Hub. Never force replacement."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

NAME = "hermes-profile"
REPOSITORY = "aingyoy/hermes-profile-skill"
IDENTIFIER = f"{REPOSITORY}/skills/{NAME}"
SOURCE = Path(__file__).resolve().parent / "skills" / NAME


def installed_path(home):
    """Read the native lock without modifying it or following paths out of this home."""
    skills = home / "skills"
    lock = skills / ".hub" / "lock.json"
    if lock.resolve() != lock:
        raise ValueError("Unexpected link in the Skills Hub path.")
    if not lock.exists():
        return None
    record = json.loads(lock.read_text(encoding="utf-8"))["installed"].get(NAME)
    if record is None:
        return None
    if record.get("source") != "github" or record.get("identifier") not in (
        IDENTIFIER, f"{REPOSITORY}/{NAME}"
    ):
        raise ValueError("Different or legacy Hub source. Review local changes and follow README migration instructions.")
    path = skills / record["install_path"]
    if path.name != NAME or skills not in path.resolve().parents or path.resolve() != path:
        raise ValueError("Unexpected Hub install path.")
    return path


def install(home, upgrade=False, runner=subprocess.run, executable=None):
    home = Path(home).expanduser().resolve(strict=True)
    if not home.is_dir() or not any((home / n).is_file() for n in ("config.yaml", "SOUL.md", "profile.yaml", ".env", "auth.json", "state.db")):
        raise ValueError("Select an existing initialized Hermes profile home.")
    exe = executable or shutil.which("hermes")
    if not exe:
        raise RuntimeError("Hermes CLI unavailable. Install Hermes first.")
    # HERMES_HOME alone can still follow the sticky active_profile for the root.
    profile = home.name if home.parent.name == "profiles" else "default"
    if home.parent.name == "profiles":
        rules = json.loads((SOURCE / "templates/choice-catalog.json").read_text(encoding="utf-8"))["profile_ids"]
        if profile in rules["existing_only"] + rules["reserved"] or not re.fullmatch(rules["pattern"], profile):
            raise ValueError("Invalid named profile home.")
    env = dict(os.environ, HERMES_HOME=str(home), NO_COLOR="1", COLUMNS="160")

    def call(*args, capture=False):
        return runner([exe, "-p", profile, "skills", *args], env=env, check=True,
                      text=True, capture_output=capture)

    current = installed_path(home)
    if upgrade and current is None:
        raise ValueError("No tracked installation in this home. Inspect and install first.")
    if current is not None and not upgrade:
        raise ValueError("Already installed. Review local changes before using --upgrade.")
    files = [p.relative_to(SOURCE) for p in SOURCE.rglob("*") if p.is_file()
             and "__pycache__" not in p.parts and not p.name.startswith(".") and p.suffix != ".pyc"]
    if Path("SKILL.md") not in files:
        raise ValueError("Run from a complete checkout.")
    # Hermes 1.1.2 can return 0 even when inspect found nothing.
    result = call("inspect", IDENTIFIER, capture=True)
    preview = result.stdout or ""
    print(preview, end="", flush=True)
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    listed = {line.strip() for line in preview.splitlines()}
    if not (f"Identifier: {IDENTIFIER}" in preview and f"Name: {NAME}" in preview
            and "Source: github" in preview and "SKILL.md" in preview
            and all(str(p) in listed for p in files if p != Path("SKILL.md"))):
        raise RuntimeError("Could not verify the complete GitHub bundle. Nothing installed.")
    if upgrade:
        call("update", NAME)
    else:
        call("install", IDENTIFIER)
    path = installed_path(home)
    if path is None:
        raise RuntimeError("No matching Hub record in the selected profile. Check the CLI output.")
    for relative in files:
        dest = path / relative
        if dest.resolve() != dest or not dest.is_file() or dest.read_bytes() != (SOURCE / relative).read_bytes():
            raise RuntimeError(f"Installed file differs from checkout or is missing: {relative}. Review versions and local edits.")
    call("list", "--source", "hub")
    print(f"Verified {len(files)} files in {path}. Check skill_view in a new session.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--home", type=Path, required=True)
    p.add_argument("--upgrade", action="store_true", help="Update a tracked skill via Skills Hub, preserving local edits.")
    a = p.parse_args()
    try:
        install(a.home, a.upgrade)
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, AttributeError, subprocess.CalledProcessError) as exc:
        p.exit(1, f"Installation check failed: {exc}\n")
