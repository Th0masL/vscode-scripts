import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import patch as installer
from patches import v1


class TimestampTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.paths = {}
        self.originals = {}
        for role, marker in v1.MARKERS.items():
            path = self.root / (role + ".js")
            self.paths[role] = path
            anchors = [before for before, _ in v1.EDITS[role]]
            self.originals[path] = b";".join([marker, *v1.GUARDS[role], *anchors])
            path.write_bytes(self.originals[path])

    def change(self, restore=False):
        modules = {"v1": v1}
        files = installer.locate(self.root, modules)
        _, paths = installer.select(files, modules, None)
        changes = installer.plan(files, paths, v1, restore)
        installer.write_changes(changes)
        return len(changes)

    def test_roundtrip(self):
        self.assertEqual(self.change(), 2)
        self.assertEqual(self.change(), 0)
        for path in self.originals:
            self.assertIn(b'date.toISOString()', path.read_bytes())
        self.assertEqual(self.change(True), 2)
        self.assertEqual(self.change(True), 0)
        for path, data in self.originals.items():
            self.assertEqual(path.read_bytes(), data)

    def test_other_edit(self):
        self.change()
        path = self.paths["assistant"]
        path.write_bytes(path.read_bytes() + b"other")
        with self.assertRaises(ValueError):
            self.change()
        self.assertTrue(path.read_bytes().endswith(b"other"))

    def test_missing_backup(self):
        self.change()
        Path(str(self.paths["user"]) + installer.BACKUP).unlink()
        with self.assertRaises(ValueError):
            self.change()

    def test_duplicate(self):
        (self.root / "other.js").write_bytes(self.paths["assistant"].read_bytes())
        with self.assertRaises(ValueError):
            self.change()

    def test_unknown_code(self):
        self.paths["user"].write_bytes(v1.MARKERS["user"])
        with self.assertRaises(ValueError):
            self.change()
        self.assertFalse(list(self.root.glob("*.bak")))

    def test_rollback(self):
        original = installer.replace_file

        def fail_second(path, data):
            if path == self.paths["assistant"]:
                raise OSError("write failed")
            original(path, data)

        with patch.object(installer, "replace_file", fail_second), self.assertRaises(OSError):
            self.change()
        for path, data in self.originals.items():
            self.assertEqual(path.read_bytes(), data)

    def test_ubuntu(self):
        snap = self.root / "snap/code/common/.vscode/extensions"
        snap.mkdir(parents=True)
        (snap / "extensions.json").touch()
        with patch.object(Path, "home", return_value=self.root), patch.object(sys, "platform", "linux"):
            self.assertEqual(installer.extensions_dir(), snap)
            with patch.dict(os.environ, XDG_STATE_HOME=str(self.root)):
                self.assertEqual(installer.log_path().parent, self.root / "vscode-scripts")
