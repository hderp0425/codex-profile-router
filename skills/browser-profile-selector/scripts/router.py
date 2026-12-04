"""Local registry and evidence checks. No browser automation transport."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys
import tempfile
import time

STATE = Path.home() / "Library/Application Support/codex-profile-router"
CHROME_ROOT = Path.home() / "Library/Application Support/Google/Chrome"
CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SERVICES = {"gmail": "mail.google.com", "drive": "drive.google.com",
            "docs": "docs.google.com", "script": "script.google.com",
            "gemini": "gemini.google.com"}
TTL = 180


class Stop(ValueError):
    pass


def expect(condition, reason):
    if not condition:
        raise Stop(reason)


def private(path, directory=False):
    info = path.lstat()
    shape = stat.S_ISDIR if directory else stat.S_ISREG
    expect(shape(info.st_mode) and info.st_uid == os.getuid()
           and info.st_mode & 0o077 == 0, "unsafe owner, type or permissions")
    if not directory:
        expect(info.st_nlink == 1, "linked private file")


def private_json(path):
    private(path.parent, True)
    private(path)
    with path.open(encoding="utf-8") as src:
        return json.load(src)


def save(path, obj, replace=False):
    private(path.parent, True)
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(obj, out, ensure_ascii=False)
            out.write("\n")
        if replace:
            os.replace(name, path)
        else:
            os.link(name, path)  # Atomic create, refuse existing config.
    finally:
        Path(name).unlink(missing_ok=True)


def registry(obj):
    expect(isinstance(obj, dict) and set(obj) == {"version", "roles"}
           and type(obj["version"]) is int and obj["version"] == 1,
           "unsupported config")
    roles = obj["roles"]
    expect(isinstance(roles, list) and len(roles) == 2, "configure exactly two roles")
    fields = ("role", "directory", "display", "account")
    for item in roles:
        expect(isinstance(item, dict) and set(item) == set(fields), "invalid role fields")
        for key in fields:
            s = item[key]
            expect(isinstance(s, str) and s and s == s.strip() and s.isprintable(),
                   "blank or unsafe field")
        expect(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,39}", item["role"]), "invalid role")
        expect(re.fullmatch(r"[\w][\w -]{0,79}", item["directory"]), "invalid directory basename")
        expect(re.fullmatch(r"[A-Za-z0-9_+.%'-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+",
                            item["account"]), "invalid account")
    for key in fields:
        expect(len({i[key].casefold() for i in roles}) == 2, "ambiguous role mapping")
    return {i["role"].casefold(): i for i in roles}


def profile_dir(item, root):
    path = root / item["directory"]
    expect(root.resolve() == root and path.is_dir() and not path.is_symlink()
           and path.stat().st_uid == os.getuid(), "missing or redirected profile")
    pref = path / "Preferences"
    expect(pref.is_file() and not pref.is_symlink(), "existing Chrome profile required")
    return path


def initialize(state, root):
    entries = []
    for number in (1, 2):
        print(f"Role {number} (enter local values in Terminal)", file=sys.stderr)
        role = input("Role label: ").strip()
        path = Path(input("Profile Path from chrome://version: ").strip()).expanduser()
        expect(path.is_absolute() and path.parent == root, "stable Chrome profile root required")
        entries.append({"role": role, "directory": path.name,
                        "display": input("Exact Chrome profile display name: ").strip(),
                        "account": input("Exact allowed Google address: ").strip()})
    obj = {"version": 1, "roles": entries}
    for item in registry(obj).values():
        profile_dir(item, root)
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    save(state / "config.json", obj)
    print("Local registry created.")


def digest(salt, value):
    return hashlib.sha256((salt + "|" + value).encode()).hexdigest()


def marker_page(state):
    page = state / "role-check.html"
    content = b"<!doctype html><meta charset=utf-8><title>Role check</title><p>Profile verification tab.</p>"
    try:
        fd = os.open(page, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        private(page)
        expect(page.read_bytes() == content, "marker page changed")
    else:
        with os.fdopen(fd, "wb") as out:
            out.write(content)
    return page


def launch(item, url, root, binary):
    profile_dir(item, root)
    expect(sys.platform == "darwin" and binary.is_file(), "stable macOS Chrome required")
    # Public Chrome launch flags only. A running primary process may handle asynchronously.
    subprocess.Popen([str(binary), "--profile-directory=" + item["directory"], "--new-window", url],
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


@contextmanager
def role_lock(state, item):
    private(state, True)
    path = state / (item["role"] + ".lock")
    fd = os.open(path, os.O_NOFOLLOW | os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def proof_path(state, item):
    return state / (item["role"] + ".proof.json")


def rotate_salt(item, proof):
    salt = secrets.token_hex(16)
    return dict(proof, salt=salt, registry=digest(salt, json.dumps(item, sort_keys=True)))


def issue(state, item, root, binary):
    with role_lock(state, item):
        url = marker_page(state).as_uri() + "#" + secrets.token_hex(24)
        proof = rotate_salt(item, {"url": url, "issued": time.time()})
        launch(item, url, root, binary)
        save(proof_path(state, item), proof, replace=True)


def check_expiry(proof):
    expect(0 <= time.time() - proof["issued"] <= TTL, "marker expired")


def reference(state, item):
    proof = private_json(proof_path(state, item))
    check_expiry(proof)
    expect(proof["registry"] == digest(proof["salt"], json.dumps(item, sort_keys=True)),
           "role configuration changed")
    return proof


def origin_ok(origin, service):
    return service in SERVICES and origin == "https://" + SERVICES[service]


def verify(item, proof, obs, service):
    """Require current scoped evidence; callers supply observations, never permissions."""
    expect(isinstance(obs, dict) and obs.get("connected") is True, "disconnected")
    required = ("selected", "discovered", "boundBrowser", "currentBrowser",
                "boundTab", "currentTab", "boundWindow", "currentWindow")
    expect(all(isinstance(obs.get(k), str) and obs[k] for k in required), "incomplete binding")
    expect(obs["boundBrowser"] == obs["currentBrowser"] == obs["selected"] == obs["discovered"]
           and obs["boundTab"] == obs["currentTab"]
           and obs["boundWindow"] == obs["currentWindow"], "binding changed")
    for key in ("profileMatches", "markerMatches"):
        expect(type(obs.get(key)) is int and obs[key] == 1, "target missing or ambiguous")
    expect(obs.get("profileDigest") == digest(proof["salt"], item["display"])
           and obs.get("marker") == proof["url"], "profile proof mismatch")
    if service:
        expect(origin_ok(obs.get("origin"), service), "wrong service origin")
        expect(obs.get("signedIn") is True and obs.get("activeAccountDigest")
               == digest(proof["salt"], item["account"]), "account not verified")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("init", "doctor", "marker", "reference", "verify", "open"))
    p.add_argument("role", nargs="?")
    p.add_argument("service", nargs="?", choices=sorted(SERVICES))
    p.add_argument("--lab", type=Path, help="use synthetic files under this disposable directory")
    args = p.parse_args()
    state, root = STATE, CHROME_ROOT
    if args.lab:
        lab = args.lab.resolve(strict=True)
        expect(lab.is_dir() and lab.stat().st_uid == os.getuid(), "invalid lab root")
        state, root = lab / ".router-state", lab / "Synthetic Chrome"
        expect(args.command not in {"marker", "open"}, "lab refuses to launch a real browser")
    if args.command == "init":
        initialize(state, root)
        return
    observation = json.load(sys.stdin) if args.command == "verify" else None
    roles = registry(private_json(state / "config.json"))
    if args.command == "doctor":
        for item in roles.values():
            profile_dir(item, root)
        expect(args.lab or (sys.platform == "darwin" and CHROME.is_file()), "Chrome unavailable")
        print("Registry and local paths OK. Browser and account checks still required.")
        return
    item = roles.get((args.role or "").casefold())
    expect(item is not None, "unknown role")
    profile_dir(item, root)
    if args.command == "open":
        expect(args.service is not None, "choose a service")
        launch(item, "https://" + SERVICES[args.service] + "/", root, CHROME)
        print("Launch requested. Verify the service account before use.")
    elif args.command == "marker":
        issue(state, item, root, CHROME)
        print("Marker requested. Ask Codex to verify this role within three minutes.")
    else:
        with role_lock(state, item):
            proof = reference(state, item)
            if args.command == "reference":
                salt = proof["salt"]
                print(json.dumps({"marker": proof["url"], "salt": salt,
                                  "profileDigest": digest(salt, item["display"]),
                                  "accountDigest": digest(salt, item["account"])}))
            else:
                verify(item, proof, observation, args.service)
                # Retire this observation before reporting success. Keep the marker's original TTL.
                save(proof_path(state, item), rotate_salt(item, proof), replace=True)
                check_expiry(proof)
                print("SERVICE_MATCH" if args.service else "PROFILE_MATCH", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, EOFError) as err:
        print("STOP:", str(err) if isinstance(err, Stop) else type(err).__name__, file=sys.stderr)
        sys.exit(2)
