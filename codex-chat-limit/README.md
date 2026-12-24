# Codex chat limit

Show **20 recent chats** in the Codex sidebar by default. Choose a different count with `--limit`. Codex can show additional rows for chats that need attention. Older chats remain accessible under **View all**.

## Usage

Use Python 3.9+ from this directory. Keep the inventory and patch modules alongside the script. See the [installation guide](../README.md#quick-start) for setup.

```sh
python3 patch.py --dry-run
python3 patch.py
```

Run **Developer: Reload Window** after a change. To show 10 recent chats instead, run the following command and reload.

```sh
python3 patch.py --limit 10
```

## Undo

```sh
python3 patch.py --restore
```

Reload the window to return to the original count. The first edit saves a `.codex-chats.bak` file beside each modified file. Restoration checks that only the chat count changed and keeps the backup.

## Compatibility and logs

The [inventory](inventory.json) lists checked Codex versions. See [troubleshooting](../README.md#troubleshooting) for custom installation paths and recovery.

Successful changes and failed patch attempts record the time, VS Code version when available, Codex version, patch ID, selection method and requested count. Errors can include local paths. Previews, restores and unchanged runs skip logging.

| Platform | Default log file |
| --- | --- |
| macOS | `~/Library/Logs/vscode-scripts/patch_codex_chats.log` |
| Ubuntu | `~/.local/state/vscode-scripts/patch_codex_chats.log` or under `$XDG_STATE_HOME` |
| Windows (untested) | `%LOCALAPPDATA%\vscode-scripts\patch_codex_chats.log` |

See the [maintenance guide](AGENTS.md) to add a release.
