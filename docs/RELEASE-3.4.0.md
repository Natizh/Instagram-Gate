# Instagram Gate 3.4.0

Instagram friction gate using iOS Shortcuts and Scriptable. Chosen minutes are charged immediately; no refund on early exit. At 30 daily committed minutes, a purpose question precedes the session. The day resets at local midnight.

**Installation: [INSTALLAZIONE.md](../INSTALLAZIONE.md).**

## Changes from 3.3

- Bounded pending authorization and explicit Launch transition. An automatic open is allowed once; duplicate launch events cannot reopen Instagram.
- No indefinitely expiring session and no blindly ignored next CLOSE event.
- Expiry revokes the grant before attempting Home and Focus restoration. CLOSE can independently retry restoration, and the next opening can recover if the callback was missed.
- Sleep and Sonno map to the same internal Focus name. Reuses existing device-specific Focus selections when they are unambiguous.
- Preserves today's committed total while discarding old active/stuck session state on first execution of the new engine.
- Same four automation triggers and Shortcut names; rebuilds from the actual Scriptable action already present in the user's Shortcuts library.

## Validation

`node tools/test_engine.js` executes the shipped engine with mocked Scriptable APIs and clock (26 scenarios). `python3 tools/test_prepare.py` runs 9 installer tests. These are not on-device iOS tests. See [VALIDATION.md](../VALIDATION.md) for limitations.
