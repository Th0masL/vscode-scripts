# Codex message timestamps

Show the local time below prompts and replies in a 24-hour format such as **14:35:42**. Hover over the time for the full date and time. The labels stay visible without hovering over the message controls.

The patch reads the timestamps Codex supplies. A reply’s time can reflect when the final answer started. Some older messages and intermediate updates lack timing data, so they may have no label. The patch leaves conversation storage unchanged.

## Usage

Use Python 3.9+ from this directory. Keep the inventory and patch modules alongside the script. See the [installation guide](../README.md#quick-start) for setup.

```sh
python3 patch.py --dry-run
python3 patch.py
```

Run **Developer: Reload Window** after a change. Reapply after a Codex extension update.

## Undo

```sh
python3 patch.py --restore
```

Reload the window to return to the original message controls. The patch keeps a backup beside each modified file with the suffix `.codex-timestamps.bak`. It can be removed independently of the chat limit and archive patches.

## Compatibility and logs

The [inventory](inventory.json) lists checked Codex versions. See [troubleshooting](../README.md#troubleshooting) for custom installation paths and recovery.

Successful patches and failed attempts log version information and errors. Local paths may appear in errors. Previews, unchanged runs and restores skip logging.

| Platform | Default log file |
| --- | --- |
| macOS | `~/Library/Logs/vscode-scripts/patch_codex_timestamps.log` |
| Ubuntu | `~/.local/state/vscode-scripts/patch_codex_timestamps.log` or under `$XDG_STATE_HOME` |

See the [maintenance guide](AGENTS.md) to add a release.
