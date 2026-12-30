#!/usr/bin/env python3
"""Native Hermes skill installer wrapper; no direct file copies or custom locks."""
import argparse
import os
import shutil
import subprocess
from pathlib import Path

IDENTIFIER = "aingyoy/hermes-profile-onboarding/hermes-profile"

def install(home, upgrade=False, runner=subprocess.run, executable=None):
    home = Path(home).expanduser().resolve(strict=True)
    if not home.is_dir() or not any((home / n).is_file() for n in ("config.yaml", "SOUL.md", "profile.yaml", ".env", "auth.json", "state.db")):
        raise ValueError("Select an existing initialized Hermes profile home.")
    exe = executable or shutil.which("hermes")
    if not exe:
        raise RuntimeError("Hermes CLI unavailable; use official installation first.")
    env = dict(os.environ, HERMES_HOME=str(home))
    def call(args, capture=False):
        return runner([exe, *args], env=env, check=True, text=True, capture_output=capture)
    call(["skills", "inspect", IDENTIFIER])
    args = ["skills", "install", IDENTIFIER]
    if upgrade:
        help_text = call(["skills", "install", "--help"], True).stdout or ""
        if "--force" not in help_text:
            raise RuntimeError("Native replacement flag unavailable; use the installed version's supported update workflow.")
        args.append("--force")
    call(args)
    call(["skills", "list"])

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--home", type=Path, required=True)
    p.add_argument("--upgrade", action="store_true", help="Explicitly request native replacement; review local changes first.")
    a = p.parse_args()
    install(a.home, a.upgrade)
