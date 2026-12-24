# Maintaining Codex chat limit

Work from this directory. Keep the tool dependency-free and compatible with Python 3.9+. Do not commit extension bundles, local backups, logs, personal paths or chat data.

## Check a new Codex release

1. Read the registered `openai.chatgpt` entry in the target extension directory’s `extensions.json`. Confirm its exact version against the extension’s `package.json`. Old versions can coexist on disk.
2. Create a temporary extensions directory. Copy the registered extension’s `webview/assets` tree under its original relative directory and write a minimal `extensions.json` array with just its `identifier.id`, `version` and `relativeLocation`. Use pristine files for the baseline. Keep test logs in a temporary location by mocking `patch.log_path`.
3. Run `python3 patch.py --extensions-dir "$TEMP_EXTENSIONS" --dry-run` against that copy. Inspect all recent chat list implementations and check that every intended bundle was found. Verify the count controls the preview and preserves the extension’s priority logic.
4. If one existing patch works, validate it on the copy, then add only the exact version mapping to `inventory.json`. Do not infer compatibility from adjacent releases. If several modules match, investigate the overlap before choosing a verified mapping. If the UI has a native setting, document it before considering a new patch.

## Add a patch for a changed implementation

1. Create the next numbered module, such as `patches/v2.py`. The engine discovers these modules automatically. Keep older implementations working. Avoid version-specific logic in `patch.py`.
2. Define a distinctive bytes constant `MARKER` for identifying candidate bundles. All modules contribute to this scan, so check that the new marker does not pick up unrelated files in older releases. Avoid hashed filenames and minified variable names.
3. Implement the same interface as `patches/v1.py`. Use `detect(content)` to recognize a single unambiguous target in both original and patched bytes. Return false for malformed or duplicate matches. Use `current(content)` to read the count, `apply(content, limit)` to replace only that count and `original(content)` to reconstruct the exact stock bytes for backup verification. Keep file operations in the engine.
4. Add a minimal synthetic fixture under `tests/fixtures/` and tests in `tests/test_patch.py`. Include unrelated lookalikes, duplicate matches, mixed bundles, changed backups and overlap with earlier detectors. Verify unknown versions fail safely for zero or multiple matches.
5. On a disposable copy, test the default, a repeat run, a different limit and restore. Compare every restored bundle byte for byte with the baseline. Check that only intended counts changed and that previews, repeats and restores append no log entries.
6. Add the exact version to `inventory.json` after verification. Repeat the dry run and confirm `source=inventory` and the expected patch ID. Run `python3 -m unittest discover -s tests -v` and document any untested platforms or UI behavior. Keep the default at 20 and preserve existing backup and log paths.
