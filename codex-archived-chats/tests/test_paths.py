import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch as mock

import patch


class PathTests(unittest.TestCase):
    def test_linux_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            with mock.object(Path, "home", return_value=home), mock.object(sys, "platform", "linux"):
                default = home / ".vscode/extensions"
                self.assertEqual(patch.extensions_dir(), default)
                snap = home / "snap/code/common/.vscode/extensions"
                for directory in (snap, default):
                    directory.mkdir(parents=True)
                    (directory / "extensions.json").touch()
                    self.assertEqual(patch.extensions_dir(), directory)
                with mock.dict(os.environ, XDG_STATE_HOME=str(home / "state")):
                    self.assertEqual(patch.log_path().parent, home / "state/vscode-scripts")
