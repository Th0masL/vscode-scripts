# Codex archived chats

Add an **archive icon beside Settings** in the Codex header. Use it to restore local chats without opening them.

## Usage

Use Python 3.9+ from this directory. Keep the inventory and patch modules alongside the script. See the [installation guide](../README.md#quick-start) for setup.

```sh
python3 patch.py --dry-run
python3 patch.py
```

Run **Developer: Reload Window** after a change.

1. Click **Archived chats** beside Settings to list archived chats on this machine.
2. **Click a title to restore it immediately.** The dialog stays open. Chats without a saved title show a short identifier. Message previews stay hidden.
3. Choose **Load more** for older results or press **Escape** to close the dialog.

Search archived titles and messages by typing in the search field. Titles filter immediately. After a short pause, Codex searches archived messages too. Older pages load automatically. A chat appears once even if both its title and messages match. Only titles and durations are shown. Clear the field to see all loaded chats.

Each chat with a known modification time shows how long ago it changed. Hover over the duration for the exact local date and time. Durations use the time you opened the dialog, including for chats loaded with **Load more**. Reopen the dialog to refresh them.

The button uses Codex’s own restore operation. Older restored chats may appear under **View all**, depending on recency and workspace filters.

## Undo

```sh
python3 patch.py --restore
```

Reload the window to remove the button. Any chats you restored remain active. The original settings file is saved beside the modified file with the suffix `.codex-archived-chats.bak`.

## Compatibility and logs

The [inventory](inventory.json) lists checked Codex versions. See [troubleshooting](../README.md#troubleshooting) for custom installation paths and recovery.

Successful changes and failed patch attempts log version information and errors. Errors can include local paths. The patcher does not log chat data. Previews, restores and unchanged runs skip logging.

| Platform | Default log file |
| --- | --- |
| macOS | `~/Library/Logs/vscode-scripts/patch_codex_archived_chats.log` |
| Ubuntu | `~/.local/state/vscode-scripts/patch_codex_archived_chats.log` or under `$XDG_STATE_HOME` |

See the [maintenance guide](AGENTS.md) to add a release.
