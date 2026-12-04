"""Install a reviewed, immutable skill snapshot. With no --apply, only plan."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

NAME = "browser-profile-selector"
SOURCE = Path(__file__).resolve().parents[1] / "skills" / NAME
FILES = ("SKILL.md", "scripts/router.py")
STATE = Path.home() / "Library/Application Support/codex-profile-router"


class Conflict(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Conflict(message)


def direct(path):
    require(path.is_absolute() and path == path.resolve(), "redirected path refused")


def bundle_id(path):
    direct(path)
    entries = {f.relative_to(path).as_posix() for f in path.rglob("*")}
    require(entries == {*FILES, "scripts"}, "unexpected or missing skill files")
    digest = hashlib.sha256()
    for name in FILES:
        file = path / name
        direct(file)
        require(file.is_file(), "non-file skill entry")
        digest.update(name.encode() + b"\0" + hashlib.sha256(file.read_bytes()).digest())
    return digest.hexdigest()


def existing(link, versions):
    if not os.path.lexists(link):
        return None
    require(link.is_symlink(), "existing skill belongs to the user")
    target = Path(os.readlink(link))
    require(target.parent == versions and re.fullmatch("[a-f0-9]{64}", target.name),
            "foreign skill link")
    require(bundle_id(target) == target.name, "installed skill was edited")
    return target


@contextmanager
def lock(state):
    state.mkdir(mode=0o700, exist_ok=True, parents=True)
    require(state.stat().st_uid == os.getuid() and state.stat().st_mode & 0o077 == 0,
            "state directory must be private")
    fd = os.open(state / "install.lock", os.O_NOFOLLOW | os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def manage(action, apply, state, skill_root, source=SOURCE, revision=None):
    versions = state / "versions"
    link = skill_root / NAME
    for path in (state, versions, skill_root):
        direct(path)
    current = existing(link, versions)
    if action == "health":
        require(current is not None, "skill absent")
        return "OK: installed skill bytes match their revision; run router.py doctor separately."
    if action == "uninstall" and current is None:
        return "Already absent."
    if action in {"update", "rollback"}:
        require(current is not None, "no managed skill installed")
    if action == "rollback":
        require(re.fullmatch("[a-f0-9]{64}", revision or ""), "choose a saved revision")
        selected = versions / revision
        require(bundle_id(selected) == revision, "invalid rollback snapshot")
    else:
        selected = versions / bundle_id(source) if action != "uninstall" else None
    if action == "install" and current:
        require(selected == current, "use update for an existing managed installation")
    if selected and selected.exists():
        require(bundle_id(selected) == selected.name, "snapshot modified")
    if not apply:
        return f"Dry run: {action}. No changes."
    with lock(state):
        require(existing(link, versions) == current, "installation changed; retry")
        if action == "uninstall":
            link.unlink()
            return "Removed managed link. Private config and rollback snapshots retained."
        versions.mkdir(mode=0o700, exist_ok=True)
        skill_root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not selected.exists():
            with tempfile.TemporaryDirectory(dir=versions) as scratch:
                stage = Path(scratch) / "stage"
                stage.joinpath("scripts").mkdir(parents=True)
                for name in FILES:
                    shutil.copyfile(source / name, stage / name)
                require(bundle_id(stage) == selected.name, "source changed during copy")
                stage.rename(selected)
        require(bundle_id(selected) == selected.name, "snapshot mismatch")
        if current is None:
            link.symlink_to(selected, target_is_directory=True)  # atomic no-clobber
        elif current != selected:
            with tempfile.TemporaryDirectory(dir=skill_root) as scratch:
                staged_link = Path(scratch) / "link"
                staged_link.symlink_to(selected, target_is_directory=True)
                os.replace(staged_link, link)
    return "Selected revision " + selected.name


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("install", "update", "rollback", "uninstall", "health"))
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--dry-run", action="store_true")
    modes.add_argument("--apply", action="store_true")
    p.add_argument("--revision", help="an earlier full snapshot hash for rollback")
    p.add_argument("--lab", type=Path, help="redirect both destinations into a disposable directory")
    args = p.parse_args()
    state, skills = STATE, Path.home() / ".agents/skills"
    if args.lab:
        lab = args.lab.resolve(strict=True)
        require(lab.is_dir() and lab.stat().st_uid == os.getuid(), "invalid lab root")
        state, skills = lab / ".router-state", lab / ".agents/skills"
    print(manage(args.action, args.apply, state, skills, revision=args.revision))


if __name__ == "__main__":
    try:
        main()
    except (Conflict, OSError, RuntimeError) as err:
        print("STOP:", str(err) if isinstance(err, Conflict) else type(err).__name__, file=sys.stderr)
        sys.exit(2)
