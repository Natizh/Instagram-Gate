# Instagram Gate — mechanism and AI customization brief

[Overview](README.md) · [Italiano](README.it.md) · [Personal setup](docs/PERSONAL-SETUP.md)

**Per personalizzarlo con un modello AI:** condividi questa pagina e il repository, poi descrivi la tua routine. In fondo trovi un prompt pronto da copiare. La specifica è in inglese per facilitarne il riuso.

## Purpose and components

Add a deliberate pause before Instagram: choose a duration, commit those minutes, and restore the previous Focus when the session ends.

| Component | Responsibility |
| --- | --- |
| iPhone Shortcuts | Home action, purpose menu, duration input, Focus changes, opening the app |
| Four personal automations | Deliver app-open, app-close, timer-on, and timer-off events |
| Scriptable engine | Validate commands, persist accounting/session state, return decisions |
| Mac preparation tool | Bind local Scriptable actions and Focus entities, validate and prepare workflows for signing |

The engine returns decisions; Shortcuts performs iOS actions. Notification filters, grayscale, and sleep schedules are configured separately on the phone.

## Current defaults

Source values for version 3.4.0. This JSON is a reference, not a runtime configuration file.

```json
{
  "target_app": {"name": "Instagram", "bundle_id": "com.burbn.instagram"},
  "script_name": "IG Gate Engine",
  "timer_focus": "IG TIMER",
  "supported_starting_focus": ["DayLife", "Studio", "Sonno", ""],
  "focus_aliases": {"Sleep": "Sonno"},
  "session_minutes": {"min": 1, "max": 15, "integer_only": true},
  "reflection_threshold_minutes": 30,
  "accounting": "charge_chosen_minutes_at_grant_without_refunds",
  "day_boundary": "device_local_midnight",
  "launch_delay_seconds": 2,
  "pending_launch_window_seconds": 30,
  "focus_recovery_window_seconds": 120,
  "storage": {"backend": "Scriptable Keychain", "key": "IG_GATE_STATE_V3_2", "state_version": 34}
}
```

An empty Focus string means no active Focus. Matching trims whitespace and recognizes built-in names/aliases case-insensitively.

## Behavior

- A gated opening returns Home before asking for a duration.
- Choose an integer from 1 to 15 minutes. The deadline starts at GRANT, before the launch delay.
- If the existing daily total is at least 30 minutes, show the purpose menu first: Mindless scrolling stops; Watch stories and Reply to messages continue. Crossing 30 during a new grant affects the next gated opening. There is no daily hard cap.
- Charge all chosen minutes immediately. Choose 10 and leave after 2: count 10. Cancel before granting: count zero.
- Early exit ends the session and restores Focus without sending the other app Home.
- Expiry ends the session and returns Home. If another real Focus has taken over, keep it; otherwise restore the saved Focus. If none existed, turn IG TIMER off.
- At local midnight, reset the daily total while retaining the existing session deadline and original Focus.
- Permit one automatic reopening after launch. Later openings require a new grant.

## Events and command contract

All automations use Run Immediately and Run Shortcut without external input; each shortcut constructs its own engine command.

| Trigger | Shortcut | Engine input |
| --- | --- | --- |
| Target app opened | IG · Open | `OPEN|<currentFocus>`; then `GRANT|<minutes>|<previousFocus>` after confirmation |
| Target app closed | IG · Close | `CLOSE|<currentFocus>` |
| IG TIMER on | IG · Launch | Wait 2 seconds; `LAUNCH|<currentFocus>` |
| IG TIMER off | IG · Expire | `EXPIRE|<currentFocus>` |

| Command | Decision |
| --- | --- |
| OPEN | ALLOW only for an unexpired running session under IG TIMER with an unused automatic-open allowance; consume it. Otherwise revoke the session and return GATE, including any Focus recovery. |
| GRANT | Validate duration, starting Focus and absence of another session. Charge minutes, create pending authorization, return GRANTED. Reject with INVALID, UNSUPPORTED_FOCUS or BUSY. |
| LAUNCH | A pending, unexpired grant no older than 30 seconds under IG TIMER becomes running; return LAUNCH and allow one automatic OPEN. Clear stale pending grants. Duplicate or unsolicited events return NOOP. |
| CLOSE | Ignore a still-fresh pending grant so the pre-prompt Home event cannot cancel it. Otherwise end the session; return CLOSED_SESSION when restoring, or NOOP. |
| EXPIRE | Ignore an old off event while a newer timer is visibly on and unexpired. Otherwise revoke authorization; FORCE_HOME if previously running, RESTORE_ONLY if only recovery is needed, or NOOP. |
| STATUS | Return a snapshot without resolving overdue sessions. |
| RESET | Clear both the count and session state. |

Turning IG TIMER off by switching Focus also ends a running session and requests Home while preserving the new Focus.

Response fields: `action`, `ok` (always the string YES; inspect action for rejection), `version`, `day`, `usedMinutes`, `overThreshold` (YES/NO), `phase`, `grantUntilMs`, `restore` (YES/NO), `previousFocus`. GRANTED also includes `grantedMinutes`. Unknown commands return INVALID_COMMAND. Check restoration separately from action; a cleanup decision may carry `restore: YES`. With restoration requested, an empty previousFocus means turn IG TIMER off.

## State and recovery

```text
version: 34
day: YYYY-MM-DD
usedMinutes: nonnegative integer
session: null OR {
  phase: pending | running,
  created: Unix milliseconds,
  until: Unix milliseconds,
  previous: canonical Focus name or empty,
  allowOpen: boolean
}
recovery: null OR {
  previous: canonical Focus name or empty,
  until: Unix milliseconds
}
```

Idle means session is null. GRANT creates pending; LAUNCH makes it running; close, expiry or a new gated opening clears it. Recovery can remain afterwards.

Preserve these rules when adapting:

1. Persist authorization before opening the app; a second app-open callback must not be needed to start the session.
2. Use one automatic-open allowance. Duplicate launch/grant events must not reopen or double-charge.
3. Revoke authorization before requesting Home or Focus changes.
4. Let close, expiry and the next opening independently retry recovery for up to 120 seconds. Requesting Set Focus does not consume recovery; observing a real active Focus clears it.
5. Do not blindly ignore the next CLOSE. A late pre-prompt CLOSE delivered after launch can end the session early.
6. Check deadlines as well as phase. Callbacks can be missing, delayed or out of order; concurrent executions are not serialized.
7. For old state versions, retain today's committed total and discard old sessions. Changing the storage key requires an explicit migration decision.

## Customization map

| Change | Update together |
| --- | --- |
| Target app | Open App action in `sources/IG · Launch.plist`; app selections in both iPhone app automations |
| Minimum/maximum duration | Engine GRANT validation; Open numeric prompt and invalid-duration message; generator text |
| Reflection threshold | Engine response `overThreshold`; Open reads that flag |
| Purpose choices and refusal | Menu branches in `sources/IG · Open.plist` |
| Starting Focus names/aliases | Engine `focus()`/`supported()`; workflow matching, restoration branches and import questions; installer `canonical_focus()`; generator mappings |
| Timer Focus | Engine matching, workflow Set Focus actions/import bindings, installer mappings and both Focus automations |
| Timing | Launch workflow delay; engine `LAUNCH_WINDOW` and `RESTORE_WINDOW` |
| Refunds, daily cap or elapsed-time accounting | Design the rule, then update engine state/transitions, Open UI and tests |
| Multiple independent gates | Decide app/Foci names, shared vs separate budgets, Keychain key and migration |
| Notification/display preferences | Configure personal Focus modes and display automations on the phone |

Source map:

- [Engine](scriptable/IG%20Gate%20Engine.js): accounting and state transitions.
- [Workflows](sources/): prompts, menu branches, app/Focus actions and deadlines.
- [Installer](tools/prepare.py): local Scriptable metadata and Focus bindings.
- [Generator](tools/rebuild_sources.py): reconstructs workflows from an older source set, preserving some prompt/timer actions. Keep generator inputs and edits consistent if using it.
- [Engine tests](tools/test_engine.js) and [installer tests](tools/test_prepare.py): expected behavior and binding rules.
- [Installation](INSTALLATION.md) / [Installazione](INSTALLAZIONE.md): prepare, sign, import, permissions and automations.

Defaults are spread across these files. Editing the reference JSON alone changes no behavior.

## Checks after adaptation

Update tests for intentional behavior changes. Cover expiry, early exit, cancellation, invalid inputs, duplicates, missing/delayed events, no Focus, a different Focus taking over, midnight and migration. Then try a one-minute session on the phone.

```sh
node --check 'scriptable/IG Gate Engine.js'
node tools/test_engine.js
python3 tools/test_prepare.py
```

## Copyable prompt

```text
Help me adapt Instagram Gate to my routine.
Read AI-CONTEXT.md, then inspect the linked engine, workflows and installer.

My setup:
- Target app(s): [...]
- Existing Focus names and aliases: [...]
- Timer Focus name and notification preferences: [...]
- Session minimum/maximum: [...]
- Reflection threshold and purpose choices: [...]
- Accounting: committed minutes / another rule I will describe
- Daily cap, if wanted: [...]
- Early-exit and Focus-restoration preferences: [...]
- Device language and Mac availability: [...]

Ask only for missing decisions. Explain the resulting rules briefly,
then implement engine, workflow and binding changes together.
Preserve one-use launch authorization, bounded recovery and respect
for another active Focus unless I explicitly request a change.
Update the relevant tests, this reference and setup instructions.
Give me the files and exact installation steps for my version.
```
