<p align="center"><img src="assets/banner.webp" alt="Instagram Gate — A pause before the scroll." width="100%"></p>

<p align="center"><strong>A personal Instagram friction gate, built around iOS Shortcuts, Scriptable, and my daily Focus routine.</strong></p>

<p align="center"><strong>English</strong> · <a href="README.it.md">Italiano</a> · <a href="INSTALLATION.md">Setup</a> · <a href="docs/PERSONAL-SETUP.md">My Focus routine</a> · <a href="ARCHITECTURE.md">Architecture</a></p>

## Why I built it

Instagram had become something I opened before deciding whether I actually wanted to use it. I wanted a small interruption between that reflex and the feed: a moment to choose a reason and a time limit.

This project started when I was using an **iPhone 13 mini**. I wanted something simple, practical, and integrated with the tools already on my phone. Instagram Gate combines native Shortcuts prompts and Focus automations with a small JavaScript engine running in Scriptable.

**This is a highly personal setup.** It fits my habits, my Focus modes, and my notification preferences. I am sharing the implementation and the reasoning behind it; another person's routine may need different choices and changes to the source.

## What using it feels like

1. Open Instagram. The gate returns to the Home Screen before asking for time.
2. Choose **1–15 minutes**. Once today's committed total reaches **30 minutes**, a purpose menu appears before the duration prompt.
3. The session temporarily activates **IG TIMER** and reopens Instagram through its Focus automation.
4. At expiry, the workflow requests a return to Home and restores the previous supported Focus. Leaving early also ends the session and requests restoration.

At the purpose menu, **Mindless scrolling** ends the attempt; **Watch stories** and **Reply to messages** can continue to the duration prompt. The 30-minute threshold is a reflection checkpoint, rather than a daily hard limit.

### Choose the time before spending it

The counter tracks **committed minutes**. Choose 10 minutes and leave after 2: the daily total still increases by 10. This encourages me to choose a smaller session up front. Cancelling before a grant adds nothing. The total resets at local midnight; it is separate from actual foreground usage measured by Screen Time.

## How it fits my routine

My phone already uses Focus modes to shape different parts of the day. Instagram Gate temporarily borrows that mechanism for a timed session, then tries to return me to the context I started in.

| Focus | My use | Relationship to the gate |
| --- | --- | --- |
| **Sonno / Sleep** | My overnight sleep schedule. | The two language labels map to the same supported Focus. |
| **DayLife** | Everyday use, with notifications limited. | A supported context to save and restore. |
| **Studio** | Study time: a grayscale screen, fewer visual stimuli, and notifications disabled except for my mum. | A supported context to save and restore. |
| **IG TIMER** | A temporary Focus used for Instagram sessions. | Its activation launches an authorized session; its deactivation triggers expiry. |

The grayscale appearance, notification filters, and overnight schedule belong to **my own phone configuration**. This repository does not create or export those settings. See [my setup and adaptation notes](docs/PERSONAL-SETUP.md).

## Before installing

**Version 3.4.0 is the existing personal implementation.** The author reports that opening works once first-run permissions have been completed. That report is separate from automated simulation and is not a claim of compatibility with every device or OS version.

The package includes source workflows and a Mac-based preparation/signing tool. **It is not a standalone App Store app or a one-tap universal installer.** Installation requires Scriptable on the iPhone, Shortcuts, a Mac with Python 3 and Apple's `shortcuts` CLI, Focus selections, and four personal automations.

Start with [Installation](INSTALLATION.md) ([Italiano](INSTALLAZIONE.md)). Existing users can retain their four triggers and update the workflows and engine together. A new installation must provide a local Scriptable sample action, as described in the guide.

> **First run:** complete the permission prompts before judging the opening behavior. The initial run may pause while Shortcuts and Scriptable request access. Run the one-minute device check after permissions are complete.

## Four automations

Configure these on the iPhone with **Run Immediately** and **Run Shortcut**, without external input. Disable the execution notification where that option is available.

| Trigger | Shortcut |
| --- | --- |
| Instagram is opened | `IG · Open` |
| Instagram is closed | `IG · Close` |
| IG TIMER turns on | `IG · Launch` |
| IG TIMER turns off | `IG · Expire` |

## Practical limits

This is a behavioral aid built on automation callbacks. It can be disabled, and iOS may delay or interrupt an event. Returning Home, launching Instagram, and restoring Focus depend on those events reaching the relevant actions. A different real Focus that takes over during a session is respected.

The shipped engine supports **DayLife, Studio, Sonno/Sleep, and no active Focus** as starting contexts. Other starting Focus names are rejected. Supporting another routine requires updating the engine, workflow bindings, and installer mappings together; simply choosing a different Focus at import does not change the matching rules.

The shipped engine stores its state locally in Scriptable's Keychain and has no network requests or analytics code. Shortcuts syncing and the platforms used to install it remain subject to their own settings.

## Project guide

| File or folder | Contents |
| --- | --- |
| [Installation](INSTALLATION.md) / [Installazione](INSTALLAZIONE.md) | Requirements, setup, first-run permissions, and recovery |
| [Personal setup](docs/PERSONAL-SETUP.md) | My Focus routine and what needs adaptation |
| [Architecture](ARCHITECTURE.md) | Authorization, expiry, restoration, and callback limits |
| [Testing](TESTING.md) / [Validation](VALIDATION.md) | Commands, simulation coverage, and device checks |
| [3.4.0 release notes](docs/RELEASE-3.4.0.md) | Changes in the supplied implementation |
| [Publishing](PUBLISHING.md) | Source workflows and device-specific build outputs |
| `scriptable/` | The actual `IG Gate Engine.js` engine |
| `sources/` | Four unsigned workflow build inputs |
| `tools/` | Preparation, signing, source rebuilding, and tests |

## Validation

```sh
node --check 'scriptable/IG Gate Engine.js'
node tools/test_engine.js
python3 tools/test_prepare.py
```

The supplied suites cover **26 engine scenarios and 9 installer tests**. They use mocks and synthetic fixtures; Apple signing and iPhone automation behavior require checks on the actual devices. See [Validation](VALIDATION.md).

## Note from the creator

I sometimes call Instagram “the opium of my generation.” That is how I describe its pull on my own attention, rather than a scientific claim about everyone who uses it.

I built this because I wanted opening the app to become a choice again. A few seconds of friction, a reason for being there, and a duration chosen in advance fit the way I want to use my phone.

This repository documents one person's solution to that problem. If the idea is useful to you, take the time to adapt it to your own routine.

— Francesco
