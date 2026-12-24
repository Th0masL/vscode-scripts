# Contributing

## Report a problem

Include the operating system, VS Code version, Codex extension version, command you ran and what happened. For a compatibility issue, include the output of `--dry-run` after removing personal paths, account details and workspace names.

Please keep chat titles, messages, credentials, full logs, backups and extension bundles out of public issues and pull requests.

## Run the tests

Use Python 3.9+ and Node.js 22 or newer from the repository root. Node is needed for the JavaScript tests. No package installation or Codex account is required.

```sh
(cd codex-chat-limit && python3 -m unittest discover -s tests -v)
(cd codex-archived-chats && python3 -m unittest discover -s tests -v)
node codex-archived-chats/tests/test_ui.cjs
(cd codex-message-timestamps && python3 -m unittest discover -s tests -v)
node codex-message-timestamps/tests/test_format.cjs
```

The Python tests work in temporary directories. The component tests simulate Codex and use synthetic chat data. If you also test the live UI, use a disposable conversation and report which platform and extension version you tried.

## Support a new Codex release

Start with the relevant maintenance guide for [chat limit](codex-chat-limit/AGENTS.md), [archived chats](codex-archived-chats/AGENTS.md) or [message timestamps](codex-message-timestamps/AGENTS.md). Check the existing module against a disposable copy before adding a new one.

- Preserve existing version mappings and include a synthetic regression test for new behavior.
- Verify that applying twice is safe, undo restores the exact original bytes and the other patches still work.
- Describe the compatibility checks you ran and any live behavior you could not verify.

## Add a tool

Give each script its own directory, README and tests. List it in the [root README](README.md) and include its tests in the workflow. Document prerequisites, side effects and how to undo changes.
