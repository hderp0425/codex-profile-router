"""Inspect the checkout, Git objects, and an optional Git archive without printing matched data."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from urllib.parse import unquote
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EXT = {".md", ".py", ".html", ".json", ".csv", ".gitignore"}
PATTERNS = {
    "key": r"(?:sk-(?:proj-)?[A-Za-z0-9_-]{24,}|gh[pousr]_[A-Za-z0-9]{24,}|AKIA[A-Z0-9]{16}|AIza[\w-]{32,})",
    "credential": r"(?:-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----|eyJ[\w-]{8,}\.[\w-]{12,}\.[\w-]{12,}|ya29\.[\w.-]{20,}|(?:api[_-]?key|client_secret|access_token|password|refresh_token)\s*[:=]\s*[\"'][A-Za-z0-9_+./=-]{12,})",
    "home path": r"(?:/Users/|/home/|[A-Za-z]:\\Users\\)[\w.-]+[\\/]",
    "document ID": r"(?:docs\.google\.com/[^/\s]+/d/|drive\.google\.com/(?:drive/[^?\s]*folders/|open\?id=))[\w-]{12,}",
}
EMAIL = re.compile(r"[a-zA-Z0-9_.%+'-]+@(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}")
FORBIDDEN_NAMES = {"config.json", "accounts.json", ".env", ".DS_Store", "Cookies",
                   "Login Data", "Local State", "Preferences", "History"}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def inspect(data, private):
    if b"\0" in data:
        raise ValueError("binary")
    value = unquote(data.decode("utf-8"))
    for name, pattern in PATTERNS.items():
        if re.search(pattern, value):
            raise ValueError(name)
    if any(not addr.lower().endswith(".invalid") for addr in EMAIL.findall(value)):
        raise ValueError("non-example email")
    if any(term.casefold() in value.casefold() for term in private):
        raise ValueError("private denylist")


def inspect_name(path, private):
    inspect(path.encode(), private)
    f = Path(path)
    if (f.is_absolute() or ".." in f.parts or f.name in FORBIDDEN_NAMES
            or f.name.startswith(".env") or (f.name not in {"LICENSE", ".gitignore"}
            and f.suffix not in EXT)):
        raise ValueError("non-distributable filename")


def run(archive, private):
    if git("remote").strip():
        raise ValueError("local RC has a remote")
    files = {}
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT)
        if rel.parts[0] == ".git":
            continue
        if p.is_symlink():
            raise ValueError("linked checkout entry")
        if p.is_file():
            inspect_name(rel.as_posix(), private)
            files[rel.as_posix()] = p.read_bytes()
            inspect(files[rel.as_posix()], private)
    objects = git("cat-file", "--batch-all-objects", "--batch-check=%(objectname) %(objecttype)")
    for row in objects.decode().splitlines():
        oid, kind = row.split()
        if kind == "tree":
            records = git("ls-tree", "-z", oid).split(b"\0")
            for record in filter(None, records):
                meta, name = record.split(b"\t", 1)
                inspect(name, private)
                if meta.split()[0] not in {b"040000", b"100644", b"100755"}:
                    raise ValueError("special entry in history")
                if meta.split()[1] == b"blob":
                    inspect_name(name.decode(), private)
        elif kind in {"blob", "commit", "tag"}:
            inspect(git("cat-file", kind, oid), private)
        else:
            raise ValueError("unknown object type")
    inspect(git("for-each-ref", "--format=%(refname)"), private)
    git("fsck", "--full", "--strict")
    if archive:
        if git("status", "--porcelain", "--ignored").strip():
            raise ValueError("dirty or ignored checkout entries")
        tracked = {s.decode() for s in git("ls-tree", "-rz", "--name-only", "HEAD").split(b"\0") if s}
        if tracked != files.keys():
            raise ValueError("working tree membership mismatch")
        prefix = "codex-profile-router/"
        with zipfile.ZipFile(archive) as z:
            names = set()
            for entry in z.infolist():
                if not entry.filename.startswith(prefix):
                    raise ValueError("archive prefix")
                name = entry.filename[len(prefix):]
                if entry.is_dir():
                    if name and not any(p.startswith(name) for p in tracked):
                        raise ValueError("extra archive directory")
                    continue
                inspect_name(name, private)
                if name in names or name not in tracked or stat.S_ISLNK(entry.external_attr >> 16):
                    raise ValueError("unexpected archive entry")
                names.add(name)
                if entry.file_size != len(files[name]):
                    raise ValueError("archive size mismatch")
                data = z.read(entry)
                inspect(data, private)
                if data != files[name] or data != git("show", "HEAD:" + name):
                    raise ValueError("archive bytes differ")
            if names != tracked:
                raise ValueError("incomplete archive")
        print("Verified archive SHA-256", hashlib.sha256(archive.read_bytes()).hexdigest())
    print(f"PASS {len(files)} source files; {len(objects.splitlines())} Git objects; privacy patterns and file types.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path)
    p.add_argument("--private-terms", type=Path, help="optional private newline denylist outside checkout")
    args = p.parse_args()
    try:
        terms = []
        if args.private_terms:
            target = args.private_terms.resolve(strict=True)
            if target == ROOT or ROOT in target.parents:
                raise ValueError("denylist must be outside checkout")
            terms = [line.strip() for line in target.read_text().splitlines() if line.strip()]
        run(args.archive, terms)
    except (OSError, ValueError, UnicodeError, zipfile.BadZipFile, subprocess.SubprocessError) as err:
        sys.exit("STOP: " + (str(err) if type(err) is ValueError else type(err).__name__))
