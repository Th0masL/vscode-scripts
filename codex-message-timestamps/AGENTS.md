# Maintaining message timestamps

Keep the installer standalone and dependency-free on Python 3.9+. Do not commit extension files, logs, backups or user messages.

1. Read the registered extension version from `extensions.json`. Use a disposable copy with a temporary home and `--extensions-dir` to test the user and assistant renderers. Confirm their files remain independent of other patches.
2. Check both message components, the recorded time fields and their units. Use Codex’s own times. Omit missing timestamps and keep labels out of copied Markdown. Confirm that React updates the labels when message metadata arrives.
3. Reuse an existing patch when its anchors match. For different code, add the next numbered `patches/vN.py` module with `MARKERS`, `detect(files)` and `apply(role, clean)`. Match each target once. Keep support for older versions.
4. Run `python3 -m unittest discover -s tests -v` and `node tests/test_format.cjs`. Check the patched JavaScript syntax, repeat application, rollback and byte-for-byte restoration on the disposable files. Include synthetic regression tests for new structures.
5. Add the exact verified version to `inventory.json` and repeat the dry run. Report which platforms and live UI behavior were tested.
