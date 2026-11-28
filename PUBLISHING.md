# Publishing

The distributed source plists are unsigned build inputs. The installer migrates actual local Scriptable action metadata and signs the resulting four workflows on macOS using `shortcuts sign --mode anyone`. Do not distribute generated shortcuts with device-specific Focus or script entity identifiers without reviewing them. Never distribute the Shortcuts SQLite database.

## Repository presentation

Suggested repository name: `Instagram-Gate`.

Description: `A personal Instagram friction gate built with iOS Shortcuts, Scriptable and Focus modes. Timed sessions, intentional use, and Focus restoration.`

Suggested topics: `ios`, `shortcuts`, `scriptable`, `focus`, `digital-wellbeing`, `personal-project`.

The English README is the landing page; README.it.md contains the Italian presentation. The package's runtime version remains 3.4.0 because this presentation update does not change the engine, source workflows, or installer.
