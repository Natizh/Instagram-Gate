# Installation

[Overview](README.md) · [Italiano](INSTALLAZIONE.md)

This is the existing personal 3.4.0 implementation. Setup includes local preparation and Apple signing on a Mac, plus configuration on an iPhone. The unsigned plists in `sources/` are build inputs: do not import them directly.

## Requirements

- iPhone with Instagram, Shortcuts, and Scriptable.
- A Mac with Shortcuts, Apple's `shortcuts` CLI, and Python 3 (standard library only).
- Shortcuts synchronized between the Mac and iPhone for this installation path.
- The Focus contexts referenced by the workflows: DayLife, Studio, system Sleep/Sonno, and a custom IG TIMER. See [Personal setup](docs/PERSONAL-SETUP.md) before adapting the names.

Node is needed only for development tests. The repository does not declare a verified minimum iOS or macOS version.

## 1. Prepare the local Scriptable action

For an upgrade, keep the existing IG shortcuts until preparation and signing succeed: the installer can use their actual Scriptable action metadata and existing Focus bindings.

For a new installation, or if the existing action cannot be recognized, create a temporary shortcut on the iPhone named **IG · Scriptable Sample**, containing one Scriptable **Run Script** action:

| Setting | Value |
| --- | --- |
| Saved script | `IG Gate Engine` |
| Input Type | Text |
| Input | Literal `IG_GATE_SAMPLE_INPUT` |
| Open/show during execution | Off |
| Allow Long Running | Off |

Create the named script in Scriptable first. Do not execute the sample. Let it sync to the Mac. Alternatively, the preparation tool accepts an unsigned sample plist named `IG Scriptable Sample.plist` in the project root. The sample/bootstrap route has automated fixture coverage; a fresh end-to-end installation remains a device check.

## 2. Prepare and sign

Turn IG TIMER off, select the normal Focus you want, and temporarily disable existing IG automations. Extract/download the project onto the Mac and run `tools/Sign and Import.command` (or invoke it with `zsh` from Terminal).

The tool reads only the named IG shortcuts and the optional sample from the local Shortcuts database, in read-only mode. It rebuilds the four workflows using actual local Scriptable metadata and signs all four before offering import. It does not create the personal automations.

If database access is denied, follow the scoped access guidance in [Installazione](INSTALLAZIONE.md). Keep the old shortcuts until signing succeeds.

## 3. Import and select Focus modes

Once all four files are signed, press Enter to open them for import. Choose Replace when available. If Replace is unavailable, retain the old shortcuts until signing has succeeded, then import the new ones, relink the automations, and remove old duplicates as needed.

The installer reuses installed Focus bindings when they are unambiguous. Otherwise, answer the import questions with DayLife, Studio, IG TIMER, and the system Sleep Focus. An English Mac may show **Sleep** while an Italian iPhone shows **Sonno**. Do not rename the system Focus to work around this: both labels are recognized.

## 4. Install the engine

In Scriptable, replace the entire contents of **IG Gate Engine** with `scriptable/IG Gate Engine.js`. Keep that exact script name. Update the engine and four workflows together; do not create a second engine script. The first event migrates old state while retaining today's committed total.

## 5. Connect the four iPhone automations

| Event | Run Shortcut |
| --- | --- |
| Instagram is opened | `IG · Open` |
| Instagram is closed | `IG · Close` |
| IG TIMER turns on | `IG · Launch` |
| IG TIMER turns off | `IG · Expire` |

Use Run Immediately, no external input, and disable execution notifications where available. Wait for the new shortcuts to sync and verify each automation points to the intended shortcut before enabling them.

## 6. Complete first-run permissions

Run the opening flow interactively and complete the permission prompts shown by Shortcuts and Scriptable. The first execution can pause for authorization and behave differently from later runs. The author initially mistook this for an opening failure and subsequently confirmed that opening works after permissions are completed.

Do not assume setup is complete while an authorization prompt is still waiting. Check the selected Focus entities and automation targets again if the flow stops after permissions are complete.

## 7. Check on the iPhone

With IG TIMER off and DayLife or Studio active, open Instagram and choose one minute. Stay until expiry. Verify that the workflow returns Home, restores the original Focus, and asks for a new duration when Instagram is opened again.

Also check early exit and cancellation using [Testing](TESTING.md). iOS callbacks may be delayed or interrupted, so the desktop test suite does not replace this check.
