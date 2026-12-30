#!/usr/bin/env python3
"""Install or upgrade the skill in one explicitly selected Hermes home."""
import argparse
import shutil
import tempfile
from pathlib import Path
from uuid import uuid4

def install(home, upgrade=False):
    home = Path(home).expanduser().resolve(strict=True)
    if not home.is_dir() or not any((home / n).is_file() for n in ("config.yaml", "SOUL.md", "profile.yaml")):
        raise ValueError("Use an existing initialized Hermes profile home.")
    source = Path(__file__).resolve().parent / "hermes-profile"
    if not (source / "SKILL.md").is_file() or any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Invalid skill source or unexpected symlink.")
    skills = home / "skills"
    if skills.is_symlink():
        raise ValueError("Refusing symlinked skills directory.")
    skills.mkdir(mode=0o700, exist_ok=True)
    lock = skills / ".hermes-profile.install.lock"
    lock.mkdir(mode=0o700)
    target = skills / "hermes-profile"
    backup = None
    try:
        if target.is_symlink():
            raise ValueError("Refusing symlinked target.")
        if target.exists() and (not target.is_dir() or not upgrade):
            raise FileExistsError("Skill already installed; review and use --upgrade explicitly.")
        with tempfile.TemporaryDirectory(prefix=".hermes-profile-", dir=skills) as td:
            staged = Path(td) / "skill"
            shutil.copytree(source, staged, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            if target.exists():
                backups = home / ".skill-backups"
                if backups.is_symlink():
                    raise ValueError("Refusing symlinked backup directory.")
                backups.mkdir(mode=0o700, exist_ok=True)
                backup = backups / ("hermes-profile-" + uuid4().hex)
                target.rename(backup)
            try:
                staged.rename(target)
            except Exception:
                if backup is not None and not target.exists():
                    backup.rename(target)
                raise
    finally:
        lock.rmdir()
    return target, backup

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--home", type=Path, required=True)
    p.add_argument("--upgrade", action="store_true")
    a = p.parse_args()
    target, backup = install(a.home, a.upgrade)
    print("Installed:", target)
    if backup:
        print("Previous version retained:", backup)
