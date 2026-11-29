# Instagram Gate

<p align="center"><strong>A personal Instagram friction gate, built around iOS Shortcuts, Scriptable, and my daily Focus routine.</strong></p>

<p align="center"><strong>English</strong> · <a href="README.it.md">Italiano</a> · <a href="INSTALLATION.md">Setup</a> · <a href="docs/PERSONAL-SETUP.md">My Focus routine</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="AI-CONTEXT.md">Customize with AI</a></p>

## Why I built it

I started this project when I was using an **iPhone 13 mini** and wanted a simple way to limit my time on Instagram, using Shortcuts, Scriptable, and the Focus modes I already had set up. It is built around my routine and preferences, so using it elsewhere may take some adaptation.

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

The package includes the workflows and a Mac tool to prepare and sign them. You need Scriptable and Shortcuts on the iPhone, a Mac with Python 3 and Apple's `shortcuts` CLI, and the four Focus automations below.

Start with [Installation](INSTALLATION.md) ([Italiano](INSTALLAZIONE.md)). Existing users can retain their four triggers and update the workflows and engine together. A new installation must provide a local Scriptable sample action, as described in the guide.

> **First run:** complete the Shortcuts and Scriptable permission prompts, then try a one-minute session.

## Four automations

Configure these on the iPhone with **Run Immediately** and **Run Shortcut**, without external input. Disable the execution notification where that option is available.

| Trigger | Shortcut |
| --- | --- |
| Instagram is opened | `IG · Open` |
| Instagram is closed | `IG · Close` |
| IG TIMER turns on | `IG · Launch` |
| IG TIMER turns off | `IG · Expire` |

## Practical limits

The workflow uses iOS automations. If a different Focus takes over during a session, it is kept.

The shipped engine supports **DayLife, Studio, Sonno/Sleep, and no active Focus** as starting contexts. Other starting Focus names are rejected. Supporting another routine requires updating the engine, workflow bindings, and installer mappings together; simply choosing a different Focus at import does not change the matching rules.

The shipped engine stores its state locally in Scriptable's Keychain and has no network requests or analytics code.

## Customize with AI

[AI-CONTEXT.md](AI-CONTEXT.md) collects the rules, states, events and customization points, with a ready-to-copy prompt. Share it and the repository with your AI model, then describe your routine to build your own version.

## Project guide

| File or folder | Contents |
| --- | --- |
| [Installation](INSTALLATION.md) / [Installazione](INSTALLAZIONE.md) | Requirements, setup, first-run permissions, and recovery |
| [AI customization brief](AI-CONTEXT.md) | Mechanism specification, edit map and prompt |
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

The suites cover **26 engine scenarios and 9 installer tests**. See [Validation](VALIDATION.md) for coverage and [Testing](TESTING.md) for the one-minute phone check.

## Note from the creator

A lightweight solution to the opium of my generation. It is not perfect or universal, but for me it is a simple way to put a little friction between a tap and the scroll.

This repository documents one person's solution to that problem. If the idea is useful to you, take the time to adapt it to your own routine.

— Francesco
