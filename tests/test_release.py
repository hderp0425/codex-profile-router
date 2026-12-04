"""Offline tests. Use made-up roles, metadata and directories only."""
from concurrent.futures import ThreadPoolExecutor
import contextlib
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


router = module("router", "skills/browser-profile-selector/scripts/router.py")
manager = module("manage", "scripts/manage.py")
EXAMPLE = json.loads((ROOT / "config/config.example.json").read_text())


class CleanLab(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.lab = Path(scratch.name).resolve()
        self.root = self.lab / "Synthetic Chrome"
        self.state = self.lab / ".router-state"
        self.skills = self.lab / ".agents/skills"
        self.a, self.b = EXAMPLE["roles"]
        for item in (self.a, self.b):
            folder = self.root / item["directory"]
            folder.mkdir(parents=True)
            (folder / "Preferences").touch()

    def init(self):
        answers = [v for item in (self.a, self.b) for v in
                   (item["role"], str(self.root / item["directory"]), item["display"], item["account"])]
        with patch("builtins.input", side_effect=answers), contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            router.initialize(self.state, self.root)

    def marker(self, item):
        with patch.object(router, "launch") as launch:
            router.issue(self.state, item, self.root, Path("unused"))
            proof = router.reference(self.state, item)
            self.assertEqual(launch.call_args.args[:2], (item, proof["url"]))
        return proof

    def obs(self, item, proof):
        return dict(connected=True, boundBrowser="live-a", currentBrowser="live-a", selected="live-a", discovered="live-a", boundTab="tab-a",
                    currentTab="tab-a", boundWindow="win-a", currentWindow="win-a",
                    profileMatches=1, markerMatches=1, marker=proof["url"],
                    profileDigest=router.digest(proof["salt"], item["display"]),
                    origin="https://drive.google.com", signedIn=True,
                    activeAccountDigest=router.digest(proof["salt"], item["account"]))

    def test_initialize_doctor_and_refuse_overwrite(self):
        self.init()
        self.assertEqual(router.private_json(self.state / "config.json"), EXAMPLE)
        result = subprocess.run([sys.executable, "-B", router.__file__, "doctor", "--lab", self.lab],
                                capture_output=True, check=True, text=True)
        self.assertNotIn(self.a["account"], result.stdout)
        with self.assertRaises(FileExistsError):
            self.init()

    def test_registry_rejects_ambiguity_and_path_traversal(self):
        for field in self.a:
            with self.subTest(field=field), self.assertRaises(router.Stop):
                value = copy.deepcopy(EXAMPLE)
                value["roles"][1][field] = self.a[field]
                router.registry(value)
        for name in ("../Elsewhere", "--flag", "a/b", "", "."):
            with self.subTest(name=name), self.assertRaises(router.Stop):
                value = copy.deepcopy(EXAMPLE)
                value["roles"][0]["directory"] = name
                router.registry(value)

    def test_profile_must_exist_without_redirect(self):
        with self.assertRaises(router.Stop):
            router.profile_dir(dict(self.a, directory="Missing"), self.root)
        (self.root / "Alias").symlink_to(self.root / self.a["directory"])
        with self.assertRaises(router.Stop):
            router.profile_dir(dict(self.a, directory="Alias"), self.root)

    def test_config_privacy(self):
        self.init()
        cfg = self.state / "config.json"
        self.assertEqual(cfg.stat().st_mode & 0o777, 0o600)
        cfg.chmod(0o644)
        with self.assertRaises(router.Stop):
            router.private_json(cfg)
        cfg.rename(self.state / "original")
        cfg.symlink_to(self.state / "original")
        with self.assertRaises(router.Stop):
            router.private_json(cfg)

    def test_gate_stops_on_each_broken_observation(self):
        self.init()
        proof = self.marker(self.a)
        valid = self.obs(self.a, proof)
        router.verify(self.a, proof, valid, "drive")
        for field, value in {
                "connected": False, "selected": "other", "currentBrowser": "different", "currentTab": "closed",
                "currentWindow": "replacement", "profileMatches": 2, "markerMatches": 0,
                "marker": "wrong", "profileDigest": "wrong", "signedIn": False,
                "origin": "https://drive.google.com.example.invalid",
                "activeAccountDigest": router.digest(proof["salt"], self.b["account"])}.items():
            with self.subTest(field=field), self.assertRaises(router.Stop):
                router.verify(self.a, proof, dict(valid, **{field: value}), "drive")

    def test_reissue_expiry_and_config_change(self):
        self.init()
        old = self.marker(self.a)
        new = self.marker(self.a)
        with self.assertRaises(router.Stop):
            router.verify(self.a, new, self.obs(self.a, old), "drive")
        with patch.object(router.time, "time", return_value=new["issued"] + router.TTL + 1):
            with self.assertRaises(router.Stop):
                router.reference(self.state, self.a)
        with self.assertRaises(router.Stop):
            router.reference(self.state, dict(self.a, account=self.b["account"]))

    def test_real_browser_disabled_in_lab(self):
        self.init()
        r = subprocess.run([sys.executable, "-B", router.__file__, "marker", self.a["role"],
                            "--lab", self.lab], capture_output=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn(b"lab refuses", r.stderr)

    def verify_from_stdin(self, item, read_observation, output=None):
        args = [router.__file__, "verify", item["role"], "drive", "--lab", str(self.lab)]
        if output is None:
            output = io.StringIO()
        with patch.object(sys, "argv", args), patch.object(sys, "stdin", read_observation), \
                contextlib.redirect_stdout(output):
            router.main()
        return output.getvalue().strip()

    def test_gate_rejects_marker_expiring_during_stdin(self):
        self.init()
        proof = self.marker(self.a)
        observation = self.obs(self.a, proof)
        with patch.object(router.time, "time", return_value=proof["issued"]) as clock:
            def read():
                clock.return_value += router.TTL + 1
                return json.dumps(observation)

            with self.assertRaisesRegex(router.Stop, "marker expired"):
                self.verify_from_stdin(self.a, Mock(read=read))

    def test_gate_rejects_marker_replaced_during_stdin(self):
        self.init()
        proof = self.marker(self.a)
        observation = self.obs(self.a, proof)

        def read():
            self.marker(self.a)
            return json.dumps(observation)

        with self.assertRaisesRegex(router.Stop, "profile proof mismatch"):
            self.verify_from_stdin(self.a, Mock(read=read))

    def test_success_consumes_observation_without_extending_marker(self):
        self.init()
        first = self.marker(self.a)
        observation = self.obs(self.a, first)
        self.assertEqual(self.verify_from_stdin(self.a, io.StringIO(json.dumps(observation))),
                         "SERVICE_MATCH")
        current = router.reference(self.state, self.a)
        self.assertEqual(current["url"], first["url"])
        self.assertEqual(current["issued"], first["issued"])
        self.assertNotEqual(current["salt"], first["salt"])
        with self.assertRaisesRegex(router.Stop, "profile proof mismatch"):
            self.verify_from_stdin(self.a, io.StringIO(json.dumps(observation)))
        fresh = self.obs(self.a, current)
        self.assertEqual(self.verify_from_stdin(self.a, io.StringIO(json.dumps(fresh))),
                         "SERVICE_MATCH")

    def test_gate_expiring_before_result_emits_no_match(self):
        self.init()
        proof = self.marker(self.a)
        observation = self.obs(self.a, proof)
        output = io.StringIO()
        save = router.save
        with patch.object(router.time, "time", return_value=proof["issued"]) as clock:
            def save_and_expire(*args, **kwargs):
                save(*args, **kwargs)
                clock.return_value += router.TTL + 1

            with patch.object(router, "save", side_effect=save_and_expire):
                with self.assertRaisesRegex(router.Stop, "marker expired"):
                    self.verify_from_stdin(self.a, io.StringIO(json.dumps(observation)), output)
        self.assertEqual(output.getvalue(), "")
        saved = router.private_json(router.proof_path(self.state, self.a))
        self.assertNotEqual(saved["salt"], proof["salt"])

    def test_concurrent_verifiers_cannot_both_consume_same_observation(self):
        self.init()
        proof = self.marker(self.a)
        observation = json.dumps(self.obs(self.a, proof))
        args = [sys.executable, "-B", router.__file__, "verify", self.a["role"], "drive",
                "--lab", str(self.lab)]

        def submit():
            return subprocess.run(args, input=observation, capture_output=True, text=True, timeout=5)

        with ThreadPoolExecutor(max_workers=2) as pool:
            requests = [pool.submit(submit) for _ in range(2)]
            results = [request.result() for request in requests]
        self.assertCountEqual([r.returncode for r in results], [0, 2])
        self.assertCountEqual([r.stdout.strip() for r in results], ["SERVICE_MATCH", ""])

    def test_gate_cli(self):
        self.init()
        proof = self.marker(self.b)
        obs = self.obs(self.b, proof)
        args = [sys.executable, "-B", router.__file__, "verify", self.b["role"], "drive",
                "--lab", str(self.lab)]
        for connected, expected in [(True, 0), (False, 2)]:
            result = subprocess.run(args, input=json.dumps(dict(obs, connected=connected)),
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, expected)

    def test_install_health_update_rollback_uninstall(self):
        instructions = self.lab / "AGENTS.md"
        instructions.write_bytes(b"Existing user instructions.\n")
        def run(action, apply=True, **kwargs):
            return manager.manage(action, apply, self.state, self.skills, **kwargs)
        run("install", False)
        self.assertFalse(self.state.exists())
        self.assertFalse(self.skills.exists())
        run("install")
        run("health")
        link = self.skills / manager.NAME
        first = link.resolve().name
        second = self.lab / "reviewed-update"
        shutil.copytree(manager.SOURCE, second)
        with (second / "SKILL.md").open("a") as stream:
            stream.write("\nExample revision.\n")
        run("update", source=second)
        self.assertNotEqual(link.resolve().name, first)
        run("rollback", revision=first)
        self.assertEqual(link.resolve().name, first)
        run("uninstall")
        run("uninstall")
        self.assertFalse(os.path.lexists(link))
        self.assertEqual(instructions.read_bytes(), b"Existing user instructions.\n")

    def test_foreign_install_and_local_edits_survive(self):
        link = self.skills / manager.NAME
        link.mkdir(parents=True)
        (link / "SKILL.md").write_text("Existing skill")
        for action in ("install", "uninstall"):
            with self.assertRaises(manager.Conflict):
                manager.manage(action, True, self.state, self.skills)
        self.assertEqual((link / "SKILL.md").read_text(), "Existing skill")
        shutil.rmtree(link)
        manager.manage("install", True, self.state, self.skills)
        (link / "SKILL.md").write_text("My changes")
        with self.assertRaises(manager.Conflict):
            manager.manage("uninstall", True, self.state, self.skills)
        self.assertEqual((link / "SKILL.md").read_text(), "My changes")

    def test_reject_foreign_link_and_symlinked_root(self):
        self.skills.mkdir(parents=True)
        link = self.skills / manager.NAME
        link.symlink_to(self.lab / "absent")
        with self.assertRaises(manager.Conflict):
            manager.manage("install", True, self.state, self.skills)
        other = self.lab / "elsewhere"
        other.symlink_to(self.skills)
        with self.assertRaises(manager.Conflict):
            manager.manage("install", True, self.state, other)


if __name__ == "__main__":
    unittest.main()
