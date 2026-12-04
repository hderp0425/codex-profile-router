"""Check sanitized measurements, the local fixture and publication scan boundaries."""
from collections import Counter
import csv
import http.client
from pathlib import Path
import threading
import unittest
from unittest.mock import patch
from test_release import EXAMPLE, ROOT, module, router

audit = module("audit", "scripts/audit_release.py")
form = module("form", "examples/form_server.py")


class Evidence(unittest.TestCase):
    def test_historical_counts(self):
        with (ROOT / "docs/form-run.csv").open() as src:
            rows = list(csv.DictReader(src))
        self.assertEqual(len(rows), 110)
        aliases = [row["receipt_alias"] for row in rows]
        self.assertEqual(len(set(aliases)), 110)
        self.assertEqual(aliases, sorted(aliases))
        self.assertEqual(Counter((r["phase"], r["expected_role"]) for r in rows),
                         {("single", "Personal"): 30, ("single", "Work"): 30,
                          ("alternating", "Personal"): 25, ("alternating", "Work"): 25})
        self.assertEqual(set(rows[0]), {"receipt_alias", "phase", "expected_role",
                                        "personal_readback", "work_readback"})
        readback = {"Personal": set(), "Work": set()}
        for row in rows:
            self.assertRegex(row["receipt_alias"], r"^[0-9a-f]{24}$")
            for role, seen in readback.items():
                flag = row[role.lower() + "_readback"]
                self.assertIn(flag, ("0", "1"))
                if flag == "1":
                    seen.add(row["receipt_alias"])
        for role, seen in readback.items():
            self.assertEqual(len(seen), 55)
            self.assertEqual(seen, {r["receipt_alias"] for r in rows if r["expected_role"] == role})
        self.assertFalse(readback["Personal"] & readback["Work"])

    def test_fixture_endpoint(self):
        with form.HTTPServer(("127.0.0.1", 0), form.Form) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=3)
                for path, host, status in [("/", f"127.0.0.1:{server.server_port}", 200),
                                           ("/other", f"127.0.0.1:{server.server_port}", 404),
                                           ("/", "unrelated.invalid", 404)]:
                    conn.request("GET", path, headers={"Host": host})
                    response = conn.getresponse()
                    self.assertEqual(response.status, status)
                    data = response.read()
                    if status == 200:
                        self.assertIn(b"Submit test receipt", data)
                conn.close()
            finally:
                server.shutdown()
                thread.join()

    def test_scan_rejects_synthetic_unsafe_material(self):
        for payload in [b"\x00binary", b"demo@" + b"outside.example",
                        b"/Use" + b"rs/synthetic/private", b"ghp_" + b"x" * 34,
                        b"restricted" + b"_fixture"]:
            with self.subTest(kind=payload[:2]), self.assertRaises(ValueError):
                audit.inspect(payload, ["restricted_fixture"])
        audit.inspect(b"editor@example.invalid", [])

    def test_launcher_uses_distinct_arguments(self):
        item = EXAMPLE["roles"][1]
        url = "https://drive.google.com/"
        with patch.object(router, "profile_dir"), patch.object(router.sys, "platform", "darwin"), \
                patch.object(router.subprocess, "Popen") as spawn:
            binary = Path(__file__).resolve()
            router.launch(item, url, Path("synthetic"), binary)
            self.assertEqual(spawn.call_args.args[0],
                             [str(binary), "--profile-directory=" + item["directory"], "--new-window", url])
