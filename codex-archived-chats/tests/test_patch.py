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


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.log = self.root / "test.log"
        self.name = "openai.chatgpt-26.1218.51550-linux-x64"
        self.register("26.1218.51550")
        self.target = self.root / self.name / "webview/assets/async/example.js"
        self.target.parent.mkdir(parents=True)
        self.data = b";".join([v1.MODULE, v1.SLOT, v1.MARKER, *v1.DEPENDENCIES])
        self.target.write_bytes(self.data)

    def register(self, version):
        entry = {"identifier": {"id": "openai.chatgpt"}, "version": version,
                 "relativeLocation": self.name}
        (self.root / "extensions.json").write_text(json.dumps([entry]))

    def run_cli(self, *args):
        out = io.StringIO()
        argv = ["patch.py", "--extensions-dir", str(self.root), *args]
        with mock.object(sys, "argv", argv), mock.object(patch, "log_path", return_value=self.log):
            with redirect_stdout(out), redirect_stderr(out):
                patch.main()
        return out.getvalue()

    def test_roundtrip(self):
        self.run_cli("--dry-run")
        self.assertFalse(self.log.exists())
        self.assertFalse(list(self.root.rglob("*.bak")))
        self.assertIn("source=inventory", self.run_cli())
        self.assertEqual(self.target.read_bytes().count(v1.BUTTON), 1)
        self.assertIn("Already patched", self.run_cli())
        self.run_cli("--restore")
        self.assertEqual(self.target.read_bytes(), self.data)
        self.assertEqual(len(self.log.read_text().splitlines()), 1)

    def test_unknown(self):
        self.register("99.0.0")
        self.assertIn("source=auto", self.run_cli())
        self.assertIn("SUCCESS", self.log.read_text())

    def test_ambiguous(self):
        with self.assertRaises(ValueError):
            patch.select({"file": self.data}, {"v1": v1, "v2": v1}, None)
        self.target.with_name("another.js").write_bytes(self.data)
        with self.assertRaises(ValueError):
            self.run_cli()

    def test_unrecognized(self):
        for part in (v1.SLOT, v1.MODULE, *v1.DEPENDENCIES):
            self.assertFalse(v1.detect(self.data.replace(part, b"changed")))
        self.target.write_bytes(self.data * 2)
        with self.assertRaises(ValueError):
            self.run_cli()
        self.assertIn("FAILED", self.log.read_text())

    def test_changed_original(self):
        self.run_cli()
        self.target.write_bytes(self.target.read_bytes() + b"external")
        with self.assertRaises(ValueError):
            self.run_cli("--restore")
        self.assertTrue(self.target.read_bytes().endswith(b"external"))
