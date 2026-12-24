# Maintaining the archive button

Keep the tool standalone and compatible with Python 3.9+, macOS and Ubuntu. Do not commit proprietary bundles, backups, logs or chat data.

1. Locate the registered openai.chatgpt entry in extensions.json and verify its version against the extension manifest. Work on a disposable directory containing a minimal extensions.json and a copy of the corresponding webview/assets. Use --extensions-dir and a temporary HOME for tests.
2. Run a dry run. Verify the header actually renders the settings component with empty props. Trace the local host, manager, list options, ID conversion and unarchive method in that release. Confirm the settings bundle remains separate from the chat limit patch.
3. Reuse an existing module if its signatures and runtime calls still match. Otherwise add the next numbered patches/vN.py and patches/vN.js. Keep prior versions supported. Define MARKER, detect(data), original(data) and apply(clean). Reject incomplete or duplicate matches. Preserve backups and allow an exact round trip.
4. Keep titles as text. Never show message previews, open chats on restore, delete threads or write to storage directly. Require an explicit title click and wait for Codex to confirm before removing the row. Preserve pagination and error feedback.
5. Update synthetic tests. Run python3 -m unittest discover -s tests -v and node tests/test_ui.cjs. For v1, pass a patched settings bundle copied to a temporary .mjs file as the optional Node argument to test the real wrapper with a fake manager. Adapt the harness if module IDs change.
6. Verify repeat application, undo in both orders with codex-chat-limit, byte-for-byte recovery and unknown-version rejection on incompatible inputs. Add only tested exact versions to inventory.json and repeat the dry run. Document any untested platforms and live UI behavior. Use a disposable chat for authorized live testing.
