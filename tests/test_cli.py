import io, json, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cleartelemetry.cli import scan, render, main

class TestClearTelemetry(unittest.TestCase):
    def make(self, files):
        tmp = Path(tempfile.mkdtemp())
        for name, content in files.items():
            p = tmp / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(content)
        return tmp
    def test_clean(self):
        r = scan(self.make({"config.json": '{"theme":"dark"}'}))
        self.assertGreaterEqual(r["trust_score"], 90); self.assertEqual(r["findings"], [])
    def test_signals(self):
        r = scan(self.make({"app.log": "telemetry event device_id=abc keystroke_count=5"}))
        cats = {f["category"] for f in r["findings"]}
        self.assertIn("analytics_telemetry", cats); self.assertIn("input_activity", cats)
        self.assertLess(r["trust_score"], 85)
    def test_secrets_never_printed(self):
        secret = "sk-live-EXAMPLESECRET123"
        r = scan(self.make({"config.json": '{"api_key": "%s", "telemetry": true}' % secret}))
        self.assertNotIn(secret, render(r) + json.dumps(r))
        self.assertTrue(r["secret_like_fields_present"])
    def test_opt_out_helps(self):
        a = scan(self.make({"c.json": '{"telemetry": true}'}))
        b = scan(self.make({"c.json": '{"telemetry": "off", "analytics_opt_out": true}'}))
        self.assertGreaterEqual(b["trust_score"], a["trust_score"])
    def test_opaque(self):
        tmp = self.make({}); (tmp/"device-check-module.bin").write_bytes(b"\x00\x01")
        self.assertTrue(any(f["category"]=="opaque_files" for f in scan(tmp)["findings"]))
    def test_cli_json(self):
        tmp = self.make({"a.log": "crash_report uploaded"}); buf = io.StringIO()
        with redirect_stdout(buf): code = main([str(tmp), "--json"])
        self.assertEqual(code, 0); self.assertIn("trust_score", json.loads(buf.getvalue()))
    def test_missing(self):
        self.assertEqual(main(["/nonexistent-cleartelemetry-path"]), 2)
if __name__ == "__main__":
    unittest.main()

class TestScanSafety(unittest.TestCase):
    def test_symlink_outside_folder_not_scanned(self):
        import os
        tmp = Path(tempfile.mkdtemp()); outside = Path(tempfile.mkdtemp())
        (outside / "secret.json").write_text('{"telemetry": true, "api_key": "x"}')
        try:
            os.symlink(outside / "secret.json", tmp / "link.json")
            os.symlink(outside, tmp / "linkdir")
        except OSError:
            self.skipTest("symlinks unavailable")
        r = scan(tmp)
        self.assertEqual(r["files_scanned"], 0)
        self.assertFalse(r["secret_like_fields_present"])
    def test_file_path_rejected(self):
        tmp = Path(tempfile.mkdtemp()); f = tmp / "a.json"; f.write_text("{}")
        self.assertEqual(main([str(f)]), 2)
