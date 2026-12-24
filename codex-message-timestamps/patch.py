#!/usr/bin/env python3
"""Show local message timestamps in Codex for VS Code."""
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
BACKUP = ".codex-timestamps.bak"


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


def locate(assets, modules):
    markers = {key for module in modules.values() for key in module.MARKERS.values()}
    result = {}
    for path in assets.rglob("*.js"):
        data = path.read_bytes()
        if not any(marker in data for marker in markers):
            continue
        backup = path.with_name(path.name + BACKUP)
        if path.is_symlink() or backup.is_symlink():
            raise ValueError(f"Unexpected symlink for {path.name}")
        clean = backup.read_bytes() if backup.exists() else data
        result[path] = (clean, data)
    return result


def select(files, modules, known):
    compatible = []
    for name, module in modules.items():
        if known is not None and name != known:
            continue
        paths = {}
        for role, marker in module.MARKERS.items():
            hits = [path for path, (clean, _) in files.items() if marker in clean]
            if len(hits) != 1:
                break
            paths[role] = hits[0]
        if len(set(paths.values())) != len(module.MARKERS):
            continue
        if module.detect({role: files[path][0] for role, path in paths.items()}):
            compatible.append((name, paths))
    if len(compatible) != 1:
        raise ValueError("Expected one compatible timestamp patch. No files changed.")
    return compatible[0]


def plan(files, paths, module, restore):
    changes = []
    for role, path in paths.items():
        clean, current = files[path]
        patched = module.apply(role, clean)
        if current not in (clean, patched):
            raise ValueError(f"Unexpected edits or backup mismatch for {path.name}")
        updated = clean if restore else patched
        if updated != current:
            changes.append((path, current, updated))
    return changes


def write_changes(changes):
    written = []
    try:
        for path, data, updated in changes:
            if path.read_bytes() != data:
                raise ValueError(f"File changed while patching: {path}")
            backup = path.with_name(path.name + BACKUP)
            if not backup.exists():
                with backup.open("xb") as stream:
                    stream.write(data)
            replace_file(path, updated)
            written.append((path, data))
    except Exception:
        for path, data in reversed(written):
            replace_file(path, data)
        raise


def patch(assets, version, inventory, args, info):
    known = inventory["versions"].get(version)
    info["source"] = "inventory" if known else "auto"
    modules = load_patches()
    files = locate(assets, modules)
    name, paths = select(files, modules, known)
    info["patch"] = name
    if known is None:
        print(f"Warning: unlisted Codex {version}, detected {name}", file=sys.stderr)
    print(f"Codex {version}  patch={name}")
    changes = plan(files, paths, modules[name], args.restore)
    if not changes:
        print("Already restored." if args.restore else "Already patched.")
        return False
    for path, _, _ in changes:
        print(f"{path.name}  {'remove' if args.restore else 'add'} timestamps")
    if args.dry_run:
        print("No files written.")
        return False
    write_changes(changes)
    print("Run Developer: Reload Window in VS Code.")
    return True


def log_path():
    if sys.platform == "darwin":
        base = Path.home() / "Library/Logs"
    elif os.name == "nt":
        base = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData/Local"))
    else:
        base = Path(os.getenv("XDG_STATE_HOME", Path.home() / ".local/state"))
    return base / "vscode-scripts/patch_codex_timestamps.log"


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


def record(status, info, error=None):
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    line = f"{timestamp} {status} vscode={vscode_version()} " + " ".join(
        f"{key}={value}" for key, value in info.items())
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
    parser.add_argument("--restore", action="store_true", help="remove only this feature")
    parser.add_argument("--dry-run", action="store_true", help="preview without writing")
    args = parser.parse_args()

    info = dict(codex="unknown", patch="none", source="none")
    log_patch = not (args.dry_run or args.restore)
    try:
        inventory = json.loads((HERE / "inventory.json").read_text(encoding="utf-8"))
        version, assets = discover(args.extensions_dir, inventory["extension"])
        info["codex"] = version
        changed = patch(assets, version, inventory, args, info)
    except Exception as exc:
        if log_patch:
            record("FAILED", info, str(exc))
        raise
    if changed and log_patch:
        record("SUCCESS", info)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, ImportError) as exc:
        raise SystemExit(str(exc))
