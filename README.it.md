<p align="center"><img src="assets/banner.webp" alt="Instagram Gate — Una pausa prima dello scroll." width="100%"></p>

<p align="center"><strong>Un progetto personale per mettere attrito all'apertura di Instagram, usando Comandi Rapidi, Scriptable e le Full immersion della mia routine.</strong></p>

<p align="center"><a href="README.md">English</a> · <strong>Italiano</strong> · <a href="INSTALLAZIONE.md">Installazione</a> · <a href="docs/PERSONAL-SETUP.md">La mia routine</a> · <a href="ARCHITECTURE.md">Architettura</a></p>

## Perché l'ho creato

Instagram era diventato qualcosa che aprivo prima ancora di decidere se volessi davvero usarlo. Volevo inserire una piccola interruzione tra quel gesto automatico e il feed: il tempo di scegliere un motivo e una durata.

Il progetto è nato quando usavo un **iPhone 13 mini**. Cercavo una soluzione semplice, concreta e integrata con gli strumenti del telefono. Instagram Gate unisce le finestre native di Comandi Rapidi e le automazioni delle Full immersion a un piccolo motore JavaScript eseguito in Scriptable.

**È una soluzione fortemente personalizzata.** Funziona nel contesto delle mie abitudini, delle mie Full immersion e delle mie preferenze sulle notifiche. Condivido l'implementazione e le ragioni delle scelte; per un'altra persona potrebbero servire impostazioni diverse e modifiche al codice.

## Come si usa

1. Apri Instagram. Il comando torna alla schermata Home prima di chiederti quanto tempo vuoi dedicarle.
2. Scegli **da 1 a 15 minuti**. Quando il totale giornaliero già impegnato raggiunge **30 minuti**, prima della durata compare una domanda sul motivo dell'apertura.
3. La sessione attiva temporaneamente **IG TIMER** e la relativa automazione riapre Instagram.
4. Alla scadenza, il flusso richiede il ritorno alla Home e il ripristino della Full immersion precedente supportata. Anche l'uscita anticipata termina la sessione e richiede il ripristino.

Nel menu del motivo, **Mindless scrolling** interrompe il tentativo; **Watch stories** e **Reply to messages** permettono di proseguire alla scelta della durata. I 30 minuti sono una soglia di riflessione, non un limite giornaliero invalicabile.

### Scegliere il tempo prima di spenderlo

Il contatore misura i **minuti impegnati**. Se scegli 10 minuti ed esci dopo 2, il totale aumenta comunque di 10. È una scelta intenzionale: mi incoraggia a chiedere sessioni brevi fin dall'inizio. Annullare prima dell'autorizzazione non aggiunge minuti. Il totale si azzera alla mezzanotte locale e non coincide con il tempo effettivo misurato da Tempo di utilizzo.

## Le Full immersion della mia routine

Uso già le Full immersion per organizzare il modo in cui il telefono si comporta durante la giornata. Instagram Gate usa temporaneamente questo meccanismo per la sessione, poi prova a riportarmi al contesto di partenza.

| Full immersion | Come la uso | Rapporto con Instagram Gate |
| --- | --- | --- |
| **Sonno / Sleep** | Gli orari notturni dedicati al sonno. | Le due etichette linguistiche corrispondono alla stessa modalità supportata. |
| **DayLife** | Uso quotidiano, con notifiche limitate. | È un contesto che il sistema può salvare e ripristinare. |
| **Studio** | Schermo in scala di grigi, pochi stimoli e notifiche disattivate, tranne quelle della mamma. | È un contesto che il sistema può salvare e ripristinare. |
| **IG TIMER** | Modalità temporanea dedicata alle sessioni Instagram. | L'attivazione avvia una sessione autorizzata; la disattivazione ne gestisce la scadenza. |

La scala di grigi, i filtri delle notifiche e gli orari notturni fanno parte della **mia configurazione personale del telefono**. Questo progetto non crea né esporta tali impostazioni. I dettagli e i punti da adattare sono descritti nella [guida alla mia configurazione](docs/PERSONAL-SETUP.md).

## Prima dell'installazione

La **3.4.0 è l'implementazione personale già esistente**. Ho confermato che l'apertura funziona dopo aver completato i permessi del primo avvio. Questa conferma è distinta dai test automatici e non dimostra la compatibilità con ogni dispositivo o versione del sistema operativo.

Il pacchetto contiene i sorgenti dei comandi e uno strumento Mac per prepararli e firmarli. **Non è un'app autonoma da App Store né un'installazione universale con un solo tocco.** Servono Scriptable su iPhone, Comandi Rapidi, un Mac con Python 3 e il comando Apple `shortcuts`, le Full immersion e quattro automazioni personali.

Parti da [Installazione](INSTALLAZIONE.md). Chi aggiorna può conservare i quattro trigger e aggiornare insieme comandi e motore. Una nuova installazione richiede un'azione Scriptable campione locale, descritta nella guida.

> **Primo avvio:** completa le richieste di autorizzazione prima di valutare il comportamento dell'apertura. Inizialmente il flusso può fermarsi mentre Comandi Rapidi e Scriptable chiedono i permessi. Dopo, esegui la prova da un minuto sul telefono.

## Quattro automazioni

Su iPhone imposta **Esegui immediatamente** e **Esegui comando rapido**, senza input esterno. Disattiva l'avviso di esecuzione dove disponibile.

| Evento | Comando |
| --- | --- |
| Apertura di Instagram | `IG · Open` |
| Chiusura di Instagram | `IG · Close` |
| Attivazione di IG TIMER | `IG · Launch` |
| Disattivazione di IG TIMER | `IG · Expire` |

## Limiti pratici

È un aiuto comportamentale basato sulle automazioni: si può disattivare e iOS può ritardare o interrompere gli eventi. Ritorno alla Home, apertura di Instagram e ripristino della Full immersion dipendono dall'esecuzione delle azioni corrispondenti. Se nel frattempo subentra un'altra Full immersion reale, viene rispettata.

Il motore distribuito accetta **DayLife, Studio, Sonno/Sleep oppure nessuna Full immersion attiva** come contesto iniziale. Altri nomi iniziali vengono rifiutati. Per una routine diversa occorre aggiornare insieme motore, associazioni nei comandi e mappature dell'installatore: selezionare un'altra modalità durante l'importazione non cambia da solo queste regole.

Il motore salva lo stato localmente nel Keychain di Scriptable e non contiene richieste di rete o codice di analisi dell'utilizzo. Sincronizzazione dei comandi e piattaforme di installazione seguono le rispettive impostazioni.

## Documentazione e sorgenti

| File o cartella | Contenuto |
| --- | --- |
| [Installazione](INSTALLAZIONE.md) / [Installation](INSTALLATION.md) | Requisiti, configurazione, permessi iniziali e recupero |
| [Configurazione personale](docs/PERSONAL-SETUP.md) | Routine e parti da adattare |
| [Architettura](ARCHITECTURE.md) | Autorizzazione, scadenza, ripristino e limiti degli eventi |
| [Test](TESTING.md) / [Validazione](VALIDATION.md) | Comandi, copertura delle simulazioni e prove sui dispositivi |
| [Note della 3.4.0](docs/RELEASE-3.4.0.md) | Modifiche dell'implementazione fornita |
| [Pubblicazione](PUBLISHING.md) | Sorgenti e file generati specifici del dispositivo |
| `scriptable/` | Motore `IG Gate Engine.js` |
| `sources/` | Quattro sorgenti non firmati dei comandi |
| `tools/` | Preparazione, firma, rigenerazione dei sorgenti e test |

## Validazione

```sh
node --check 'scriptable/IG Gate Engine.js'
node tools/test_engine.js
python3 tools/test_prepare.py
```

Le suite fornite coprono **26 scenari del motore e 9 test dell'installatore**, usando simulazioni e dati sintetici. Firma Apple e comportamento delle automazioni richiedono verifiche su Mac e iPhone reali. Vedi [Validazione](VALIDATION.md).

## Note from the creator

A volte chiamo Instagram «l'oppio della mia generazione». È il mio modo di descrivere la presa che ha sulla mia attenzione, non un'affermazione scientifica su chiunque lo usi.

Ho creato questo progetto perché volevo tornare a scegliere quando aprire l'app. Qualche secondo di attrito, un motivo per entrarci e una durata decisa prima si adattano al rapporto che voglio avere con il telefono.

Questo repository racconta la soluzione di una persona a quel problema. Se l'idea ti è utile, prenditi il tempo di adattarla alla tua routine.

— Francesco
