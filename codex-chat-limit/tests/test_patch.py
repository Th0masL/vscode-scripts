import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import patch as mock

import patch
from patches import v1


class PatchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.log = self.root / "test.log"
        self.data = (Path(__file__).parent / "fixtures/v1.js").read_bytes()
        self.register("26.1218.51550")
        assets = self.root / "openai.chatgpt-test/webview/assets"
        assets.mkdir(parents=True)
        self.files = [assets / name for name in ("a.js", "b.js")]
        for path in self.files:
            path.write_bytes(self.data)
        (assets / "other.js").write_bytes(b"unrelated")

    def register(self, version):
        entry = {"identifier": {"id": "openai.chatgpt"}, "version": version,
                 "relativeLocation": "openai.chatgpt-test"}
        (self.root / "extensions.json").write_text(json.dumps([entry]))

    def run_cli(self, *args):
        out = io.StringIO()
        argv = ["patch.py", "--extensions-dir", str(self.root), *args]
        with mock.object(sys, "argv", argv), mock.object(patch, "log_path", return_value=self.log):
            with redirect_stdout(out), redirect_stderr(out):
                patch.main()
        return out.getvalue()

    def test_round_trip(self):
        self.run_cli("--dry-run")
        self.assertFalse(self.log.exists())
        self.assertFalse(list(self.root.rglob("*.bak")))
        self.assertIn("source=inventory", self.run_cli())
        first = self.log.read_text()
        self.assertIn("SUCCESS vscode=", first)
        self.assertIn("codex=26.1218.51550 patch=v1 source=inventory limit=20", first)
        for path in self.files:
            self.assertEqual(path.read_bytes(), self.data.replace(b"max(3,", b"max(20,"))
        self.run_cli()
        self.assertEqual(first, self.log.read_text())
        self.run_cli("--limit", "50")
        self.assertEqual(v1.current(self.files[0].read_bytes()), 50)
        self.run_cli("--restore")
        self.assertEqual(len(self.log.read_text().splitlines()), 2)
        for path in self.files:
            self.assertEqual(path.read_bytes(), self.data)

    def test_unlisted(self):
        self.register("99.0.0")
        self.assertIn("Warning", self.run_cli())
        self.assertIn("patch=v1 source=auto", self.log.read_text())

    def test_ambiguous(self):
        modules = {"v1": v1, "v2": v1}
        targets = {"a": self.data}
        with self.assertRaises(ValueError):
            patch.select(targets, modules, None)
        self.assertEqual(patch.select(targets, modules, "v2"), "v2")
        with self.assertRaises(ValueError):
            patch.select(targets, modules, "v3")

    def test_mixed_bundles(self):
        self.files[1].write_bytes(self.data.replace(b"hasUnreadTurn", b"changed"))
        with self.assertRaises(ValueError):
            self.run_cli()
        self.assertIn("FAILED", self.log.read_text())
        self.assertEqual(self.files[0].read_bytes(), self.data)
        self.assertFalse(list(self.root.rglob("*.bak")))

    def test_unsafe_matches(self):
        for data in [b"other", self.data * 2, self.data.replace(b"3,", b"0,"),
                     self.data.replace(b"unique", b"rows.slice(0,Math.max(3,x.length)),unique")]:
            self.assertFalse(v1.detect(data))

    def test_modified_backup(self):
        self.run_cli()
        Path(str(self.files[1]) + patch.BACKUP).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.run_cli("--restore")
        self.assertEqual(v1.current(self.files[0].read_bytes()), 20)

    def test_missing_backup(self):
        self.files[0].write_bytes(v1.apply(self.data, 20))
        with self.assertRaises(ValueError):
            self.run_cli()

    def test_rollback(self):
        replace = patch.replace_file

        def fail_second(path, data):
            if path == self.files[1]:
                raise OSError("write failed")
            replace(path, data)

        with mock.object(patch, "replace_file", fail_second), self.assertRaises(OSError):
            self.run_cli()
        self.assertEqual(self.files[0].read_bytes(), self.data)
        self.assertIn("FAILED", self.log.read_text())


if __name__ == "__main__":
    unittest.main()
