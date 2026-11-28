# Tests

Run `node --check 'scriptable/IG Gate Engine.js'`, `node tools/test_engine.js`, and `python3 tools/test_prepare.py`. Node is only needed for development tests; installation requires Python 3 and Apple Shortcuts CLI on macOS.

On-device smoke test: start with IG TIMER off and a known Focus active. Open Instagram, choose 1 minute, stay until expiry, verify Home and the original Focus, reopen and verify the prompt. Optional check: choose 2 minutes and exit early to another app; the other app stays visible, Focus restores, and the committed count increases by two. Cancel before granting does not increase the count.
