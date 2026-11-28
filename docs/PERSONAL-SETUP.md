# My Focus routine / La mia routine

[English overview](../README.md) · [Presentazione italiana](../README.it.md)

## English

The three everyday contexts below come from my own routine. They explain why restoring the previous Focus matters to this project.

| Context | Personal configuration | What this repository supplies |
| --- | --- | --- |
| Sonno / Sleep | Overnight hours for sleeping. | Recognition of both language labels and a restoration path to the selected system Sleep Focus. |
| DayLife | Normal daily use, with notifications limited through a Focus mode. | Recognition and restoration of DayLife. |
| Studio | A grayscale screen with few stimuli; notifications disabled except for my mum. | Recognition and restoration of Studio. |
| IG TIMER | Temporary context during a timed Instagram session. | Workflows that activate it until the chosen deadline and respond to its activation/deactivation. |

My notification choices, contacts, screen configuration, and overnight schedule are configured separately on my phone. No contact list or personal schedule is bundled. In particular, the repository does not supply an automation that enables grayscale.

A timed Instagram session temporarily replaces the active Focus. Your own IG TIMER notification settings therefore matter during that interval. If a different real Focus takes over, the engine respects it rather than automatically restoring an older one.

### Adapting the implementation

The matching rules are part of the current implementation, rather than a general-purpose configuration system. Keep these locations consistent when adding or renaming a supported starting Focus:

| Location | What depends on the names |
| --- | --- |
| `scriptable/IG Gate Engine.js` | Focus normalization and allowed starting contexts |
| `sources/*.plist` | Matching branches, import questions, and restoration actions |
| `tools/prepare.py` | Canonical labels and reuse of installed Focus bindings |
| `tools/rebuild_sources.py` | Focus restoration branches and generated import questions, if rebuilding the sources |
| `tools/test_engine.js`, `tools/test_prepare.py` | Expected authorization and binding behavior |

Selecting a different Focus entity during import does not rewrite those name checks. Simply copying the four automation triggers also does not reproduce the personal notification or display setup.

I originally used an iPhone 13 mini. That is project history, not a certification of the current package on all iOS versions or a claim that the design requires that model.

## Italiano

Uso **Sonno/Sleep** negli orari notturni, **DayLife** per l'uso quotidiano con notifiche limitate e **Studio** per studiare con schermo in scala di grigi, pochi stimoli e notifiche disattivate, tranne quelle della mamma. **IG TIMER** è invece il contesto temporaneo della sessione Instagram.

Queste preferenze spiegano perché il ripristino della Full immersion è parte del progetto: uscire da Instagram dovrebbe riportarmi al contesto in cui ero prima. Se nel frattempo subentra un'altra Full immersion reale, il motore la rispetta.

Filtri, contatti, configurazione dello schermo e orari sono impostati separatamente sul mio telefono. Non sono inclusi elenchi di contatti, orari personali o un'automazione per attivare la scala di grigi. Durante la sessione, IG TIMER sostituisce temporaneamente la modalità precedente: contano quindi anche le notifiche consentite nella propria configurazione di IG TIMER.

I nomi supportati sono presenti nel motore, nei quattro plist e nell'installatore. Adattarli richiede di mantenere coerenti i punti elencati nella tabella sopra, comprese le verifiche. Scegliere una modalità diversa durante l'importazione non riscrive queste regole; copiare i quattro trigger non ricrea automaticamente il resto della mia routine.

L'iPhone 13 mini è il punto di partenza personale del progetto, non una garanzia di compatibilità della versione attuale con ogni versione di iOS.
