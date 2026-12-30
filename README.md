# VS Code scripts

Small, independent tools for customizing VS Code. These scripts adjust the chat interface in [OpenAI’s Codex extension](https://marketplace.visualstudio.com/items?itemName=openai.chatgpt).

| Tool | What changes |
| --- | --- |
| [Codex chat limit](codex-chat-limit/) | Show **20 recent chats** instead of 3, or choose your own count. |
| [Codex archived chats](codex-archived-chats/) | Add an **archive button** beside Settings. Click a title to restore the chat without opening it. |
| [Codex message timestamps](codex-message-timestamps/) | Show local times with seconds below prompts and replies. |

> [!IMPORTANT]
> These unofficial patches edit the installed extension’s JavaScript. They save backups before editing. A Codex update can replace the patched files or change how the extension works.

## Quick start

Use **Python 3.9+** and desktop VS Code with Codex installed. No third-party Python packages are needed. Run the scripts as your normal user on the machine that displays VS Code.

```sh
git clone https://github.com/Th0masL/vscode-scripts.git
cd vscode-scripts
```

**1. Preview** the changes. Each tool reports the detected Codex version and the files it would change.

```sh
python3 codex-chat-limit/patch.py --dry-run
python3 codex-archived-chats/patch.py --dry-run
python3 codex-message-timestamps/patch.py --dry-run
```

**2. Apply** the patches you want. To choose a different chat count, add `--limit 10` to the first command.

```sh
python3 codex-chat-limit/patch.py
python3 codex-archived-chats/patch.py
python3 codex-message-timestamps/patch.py
```

**3. Reload** VS Code. Open the Command Palette with **Cmd+Shift+P** on macOS or **Ctrl+Shift+P** on Ubuntu and run **Developer: Reload Window**.

## Update or undo

After a Codex update, repeat the preview and apply steps. Running the same patch twice leaves an already patched installation unchanged.

To remove a patch, run its command below and reload the window. Each tool restores its own files. Removing the archive button leaves any chats you restored active.

```sh
python3 codex-chat-limit/patch.py --restore
python3 codex-archived-chats/patch.py --restore
python3 codex-message-timestamps/patch.py --restore
```

## Compatibility

All three tools have been checked against macOS extension files for Codex `26.1218.42203`, `26.1218.51550`, and `26.1218.102019`. Tests cover Ubuntu directory layouts and simulate the archive interface. Live VS Code behavior on macOS and Ubuntu, including restoring a real chat, remains unverified for `26.1218.102019`.

For an unlisted release, each tool warns and proceeds only when exactly one patch matches its target files. A recognized version with unexpected code stops. If a check fails, see [troubleshooting](#troubleshooting).

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Codex installation missing | Pass `--extensions-dir /path/to/extensions` to point to the folder containing `extensions.json`. The default is `~/.vscode/extensions`. Ubuntu also checks `~/snap/code/{common,current}/.vscode/extensions` if the default registry is missing. |
| No visible change | Reload the window and run the preview again. An extension update may have installed a new version. |
| Unexpected files or backup mismatch | Keep the backup. Check for other local edits. Reinstalling the official extension can recover clean files. |
| No compatible patch | [Report the version and redacted error](CONTRIBUTING.md#report-a-problem) so the change can be investigated. |

## Development

See [Contributing](CONTRIBUTING.md) for test commands and instructions for adding a Codex release.

## License

The scripts in this repository are available under the [MIT License](LICENSE). The Codex extension is distributed separately under its own terms.
