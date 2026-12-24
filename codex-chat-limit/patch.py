#!/usr/bin/env python3
"""Change the number of recent chats shown by Codex in VS Code."""
import argparse
import importlib
import json
import os
import pkgutil
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import patches

HERE = Path(__file__).resolve().parent
BACKUP = ".codex-chats.bak"


def load_patches():
    return {
        name: importlib.import_module(f"patches.{name}")
        for _, name, _ in pkgutil.iter_modules(patches.__path__)
        if re.fullmatch(r"v[1-9][0-9]*", name)
    }


def discover(root, extension):
    entries = json.loads((root / "extensions.json").read_text(encoding="utf-8"))
    matches = [e for e in entries if e["identifier"]["id"].lower() == extension]
    if len(matches) != 1:
        raise ValueError(f"Expected one registered {extension} extension in {root}")
    entry = matches[0]
    name = entry["relativeLocation"]
    if not name.startswith(extension + "-") or Path(name).name != name or "\\" in name:
        raise ValueError("Unexpected extension directory")
    return entry["version"], root / name / "webview/assets"


def bundles(assets, modules):
    markers = {module.MARKER for module in modules.values()}
    targets = {}
    for path in sorted(assets.rglob("*.js")):
        data = path.read_bytes()
        if any(marker in data for marker in markers):
            targets[path] = data
    if not targets:
        raise ValueError(f"No chat list found under {assets}")
    return targets


def select(targets, modules, known):
    if known is not None and known not in modules:
        raise ValueError(f"Missing patch {known}")
    compatible = [
        name for name, module in modules.items()
        if (known is None or name == known)
        and all(module.detect(data) for data in targets.values())
    ]
    if len(compatible) != 1:
        raise ValueError(f"Expected one compatible patch, found {compatible}")
    return compatible[0]


def replace_file(path, data):
    tmp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    staged = Path(tmp.name)
    try:
        with tmp:
            tmp.write(data)
        shutil.copymode(path, staged)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def patch(targets, module, args):
    changes = []
    for path, data in targets.items():
        backup = path.with_name(path.name + BACKUP)
        original = module.original(data)
        if (backup.read_bytes() if backup.exists() else data) != original:
            raise ValueError(f"Unexpected original or backup for {path}")
        updated = original if args.restore else module.apply(data, args.limit)
        print(f"{path.name}  {module.current(data)} -> {module.current(updated)}")
        if updated != data:
            changes.append((path, backup, data, updated))
    if args.dry_run or not changes:
        print("No files written.")
        return False

    written = []
    try:
        for path, backup, data, updated in changes:
            if path.read_bytes() != data:
                raise ValueError(f"File changed during patching: {path}")
            if not backup.exists():
                with backup.open("xb") as stream:
                    stream.write(data)
            replace_file(path, updated)
            written.append((path, data))
    except Exception:
        for path, data in reversed(written):
            replace_file(path, data)
        raise
    print("Run Developer: Reload Window in VS Code.")
    return True


def log_path():
    if sys.platform == "darwin":
        base = Path.home() / "Library/Logs"
    elif os.name == "nt":
        base = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData/Local"))
    else:
        base = Path(os.getenv("XDG_STATE_HOME", Path.home() / ".local/state"))
    return base / "vscode-scripts/patch_codex_chats.log"


def extensions_dir():
    home = Path.home()
    default = home / ".vscode/extensions"
    if sys.platform.startswith("linux") and not (default / "extensions.json").is_file():
        for base in (home / "snap/code/common", home / "snap/code/current"):
            candidate = base / ".vscode/extensions"
            if (candidate / "extensions.json").is_file():
                return candidate
    return default


def vscode_version():
    binary = shutil.which("code")
    candidates = []
    if binary:
        folder = Path(binary).resolve().parent.parent
        candidates.extend([folder, folder / "resources/app"])
    candidates.extend([
        Path("/Applications/Visual Studio Code.app/Contents/Resources/app"),
        Path.home() / "Applications/Visual Studio Code.app/Contents/Resources/app",
        Path("/usr/share/code/resources/app"),
        Path("/snap/code/current/usr/share/code/resources/app"),
        Path("/snap/code/current/resources/app"),
        Path(os.getenv("LOCALAPPDATA", "")) / "Programs/Microsoft VS Code/resources/app",
    ])
    for folder in candidates:
        try:
            package = json.loads((folder / "package.json").read_text(encoding="utf-8"))
            if package.get("name") in ("Code", "code", "code-oss"):
                return package["version"]
        except (OSError, ValueError, KeyError):
            continue
    return "unknown"


def record(status, version, name, source, limit, error=None):
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    line = (f"{timestamp} {status} vscode={vscode_version()} codex={version} "
            f"patch={name} source={source} limit={limit}")
    if error:
        line += f" error={json.dumps(error)}"
    print(line)
    log = log_path()
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as stream:
            print(line, file=stream)
    except OSError as exc:
        print(f"Could not append to {log}: {exc}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="%(prog)s 1.0.0")
    parser.add_argument("--extensions-dir", type=Path, default=extensions_dir())
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--limit", type=int, default=20, help="chat count (default 20)")
    mode.add_argument("--restore", action="store_true", help="restore original files")
    parser.add_argument("--dry-run", action="store_true", help="preview without writing")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("Use a positive chat count.")

    version, name, source = "unknown", "none", "none"
    log_patch = not (args.dry_run or args.restore)
    try:
        inventory = json.loads((HERE / "inventory.json").read_text(encoding="utf-8"))
        version, assets = discover(args.extensions_dir, inventory["extension"])
        known = inventory["versions"].get(version)
        source = "inventory" if known is not None else "auto"
        name = known or "none"
        modules = load_patches()
        targets = bundles(assets, modules)
        name = select(targets, modules, known)
        if known is None:
            print(f"Warning: unlisted Codex {version}, detected {name}", file=sys.stderr)
        print(f"Codex {version}  patch={name} source={source}")
        changed = patch(targets, modules[name], args)
    except Exception as exc:
        if log_patch:
            record("FAILED", version, name, source, args.limit, str(exc))
        raise
    if changed and log_patch:
        record("SUCCESS", version, name, source, args.limit)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ImportError) as exc:
        raise SystemExit(str(exc))
