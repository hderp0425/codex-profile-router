"""Discover a Skill in a fresh chat. No model turn or Chrome launch."""
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]


def main():
    guest = sys.argv[1:] == ["--disposable-user"]
    if guest:
        home = Path.home()
        if (sys.platform != "linux" or os.getuid() == 0
                or not (home / ".cpr-disposable").is_file()
                or (home / ".agents").exists() or (home / ".codex").exists()
                or (home / "Library/Application Support/codex-profile-router").exists()):
            raise RuntimeError("dedicated fresh guest user required")
    elif sys.argv[1:] or sys.platform != "darwin" or not shutil.which("sandbox-exec") or not shutil.which("codex"):
        raise RuntimeError("macOS, sandbox-exec and Codex CLI are required")
    with tempfile.TemporaryDirectory(prefix="router-project-") as tmp:
        lab = Path(tmp).resolve()
        subprocess.run(["git", "init", "-q", str(lab)], check=True)
        options = [] if guest else ["--lab", lab]
        subprocess.run([sys.executable, "-B", ROOT / "scripts/manage.py", "install",
                        "--apply", *options], check=True, stdout=subprocess.DEVNULL)
        skill = (Path.home() if guest else lab) / ".agents/skills/browser-profile-selector/SKILL.md"
        # The app-server can write only to this temporary project and its own temp space.
        # Block all outbound networking, including any configured remote MCP servers.
        policy = ('(version 1)(allow default)(deny network-outbound)(deny file-write*)'
                  '(allow file-write* (subpath ' + json.dumps(str(lab)) + ')'
                  '(literal "/dev/null"))')
        env = {k: os.environ[k] for k in ("PATH", "HOME", "LANG") if k in os.environ}
        env["TMPDIR"] = str(lab)
        env["CODEX_SQLITE_HOME"] = str(lab)
        command = ["sandbox-exec", "-p", policy, "codex", "app-server", "--listen", "stdio://",
                   "-c", "sqlite_home=" + json.dumps(str(lab)),
                   "-c", "log_dir=" + json.dumps(str(lab))]
        if guest:
            command = ["codex", "app-server", "--listen", "stdio://"]
        scope = "user" if guest else "repo"
        proc = subprocess.Popen(command, cwd=lab, env=env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        replies = queue.Queue()
        def drain():
            for line in proc.stdout:
                try:
                    replies.put(json.loads(line))
                except ValueError:
                    continue
            replies.put(None)
        reader = threading.Thread(target=drain, daemon=True)
        reader.start()
        def send(msg):
            proc.stdin.write(json.dumps(msg) + "\n")
            proc.stdin.flush()
        def rpc(i, method, params):
            send({"id": i, "method": method, "params": params})
            while True:
                item = replies.get(timeout=20)
                if item is None:
                    raise RuntimeError(method + ": app-server exited under isolation")
                if item.get("id") == i:
                    if "error" in item:
                        raise RuntimeError(method + ": unavailable under isolation")
                    return item["result"]
        try:
            rpc(1, "initialize", {"clientInfo": {"name": "router-release-check", "version": "1"},
                                  "capabilities": {}})
            send({"method": "initialized"})
            result = rpc(2, "skills/list", {"cwds": [str(lab)], "forceReload": True})
            found = [s for group in result["data"] for s in group["skills"]
                     if s["name"] == "browser-profile-selector" and s.get("enabled", True)
                     and s.get("scope") == scope and Path(s["path"]).resolve() == skill.resolve()]
            if len(found) != 1:
                raise RuntimeError("disposable project skill not uniquely discovered")
            print("PASS fresh " + scope + "-scope skill discovery", flush=True)
            thread = rpc(3, "thread/start", {"cwd": str(lab), "ephemeral": True})
            if not thread.get("thread", {}).get("id"):
                raise RuntimeError("ephemeral chat not confirmed")
            again = rpc(4, "skills/list", {"cwds": [str(lab)]})
            if not any(Path(s["path"]).resolve() == skill.resolve() and s.get("enabled", True)
                       for g in again["data"] for s in g["skills"]):
                raise RuntimeError("skill missing after chat start")
            print("PASS fresh ephemeral chat and scoped skill inventory; model invocation untested")
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, queue.Empty, KeyError, subprocess.SubprocessError) as err:
        sys.exit("BLOCKED: " + (str(err) if isinstance(err, RuntimeError) else type(err).__name__))
