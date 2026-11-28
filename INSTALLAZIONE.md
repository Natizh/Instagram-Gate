# Installazione 3.4.0

Aggiornamento dalla 3.3.0: conserva i quattro trigger esistenti. Non importare direttamente i plist in `sources`.

1. Spegni IG TIMER, attiva il Focus normale desiderato e disattiva temporaneamente le quattro automazioni IG. Non eliminare i comandi già presenti: servono come modello del nuovo Run Script e delle Full immersion configurate.
2. Sul Mac decomprimi lo ZIP ed esegui `tools/Sign and Import.command`. L'installatore legge in sola lettura i soli comandi IG nominati e cerca la nuova azione Scriptable, poi ricostruisce e firma quattro comandi. Python 3 e il comando Apple `shortcuts` devono essere disponibili.
3. Quando sono tutti firmati, premi Invio e importa. Scegli Sostituisci, se disponibile. I nomi dei comandi sono gli stessi. Se iOS/macOS non offre Sostituisci, conserva i vecchi comandi fino a firma riuscita; importa i nuovi e ricollega solo le azioni Esegui comando rapido delle automazioni ai nuovi comandi, poi elimina eventuali duplicati vecchi.
4. Il programma riutilizza le selezioni Focus dal database se i nomi e gli identificatori sono univoci. Altrimenti mostra domande di importazione. Scegli DayLife, Studio, IG TIMER e il Focus di sistema Sleep (Mac inglese) / Sonno (iPhone italiano) secondo il testo della domanda. Non rinominare Sonno. Verifica che ogni selezione sia corretta prima della prova.
5. In Scriptable apri `IG Gate Engine` e sostituisci TUTTO il codice con `scriptable/IG Gate Engine.js`. Non creare un secondo script. L'engine e i comandi devono essere aggiornati insieme. Non serve avviare lo script manualmente; il primo evento migra lo stato 3.2 mantenendo i minuti di oggi.
6. Sul telefono aspetta che i comandi nuovi siano sincronizzati; verifica i collegamenti, poi riattiva le automazioni. Tutte devono usare Esegui comando rapido, senza input esterno, in esecuzione immediata, con avviso disattivato se disponibile.

| Trigger | Comando |
|---|---|
| Instagram aperta | IG · Open |
| Instagram chiusa | IG · Close |
| IG TIMER attivata | IG · Launch |
| IG TIMER disattivata | IG · Expire |

## Se il programma non riesce a leggere il modello

Non cancellare i vecchi Shortcut. Se il database non è accessibile, puoi concedere temporaneamente Accesso completo al disco a Terminale, chiuderlo e riaprirlo e riprovare; revoca il permesso dopo l'installazione. Il database non viene modificato. Se la nuova azione non è riconoscibile, usa il comando temporaneo `IG · Scriptable Sample` come già fatto con la 3.3: su iPhone una sola azione Run Script, saved script `IG Gate Engine`, Input Type Text, input letterale `IG_GATE_SAMPLE_INPUT`, apertura/mostra durante l'esecuzione disattivate, Allow Long Running off. Non eseguirlo; sincronizzalo sul Mac. In alternativa il programma accetta un plist non firmato `IG Scriptable Sample.plist` nella cartella principale.

## Collaudo minimo sul dispositivo

Con DayLife (o Studio) attivo e IG TIMER spento, apri Instagram, scegli 1 minuto, aspetta la scadenza. Verifica Home, ripristino del Focus, e riapertura con nuova domanda. Non è necessario ripetere la suite di simulazione. I trigger e le azioni iOS possono essere ritardati, interrotti o non consegnati: non è un blocco di sistema Screen Time.

## Primo avvio e permessi

Completa le richieste di autorizzazione mostrate da Comandi Rapidi e Scriptable durante la prima esecuzione. In questa fase il flusso può fermarsi in attesa di una risposta e comportarsi diversamente dalle aperture successive. L'autore aveva inizialmente interpretato questo comportamento come un problema di apertura, poi ha confermato che l'apertura funziona dopo il completamento dei permessi.

Esegui la prova da un minuto soltanto dopo aver completato le autorizzazioni. Se il flusso si interrompe ancora, controlla le selezioni delle Full immersion e i collegamenti delle quattro automazioni.

## Nuova installazione

Questo pacchetto nasce come aggiornamento di una configurazione personale. Se non hai i vecchi comandi IG, crea prima in Scriptable lo script `IG Gate Engine` e prepara il comando temporaneo `IG · Scriptable Sample` descritto sopra. L'azione campione fornisce i metadati locali di Scriptable necessari alla preparazione. La procedura campione ha test automatici con dati sintetici; una nuova installazione completa va verificata sui dispositivi.

Servono Scriptable e Comandi Rapidi su iPhone, un Mac con Python 3 e il comando Apple `shortcuts`, sincronizzazione dei comandi e le Full immersion previste. Il progetto non dichiara una versione minima di iOS/macOS verificata. Node serve solo per i test di sviluppo.

Le impostazioni personali di DayLife, Studio e Sonno non sono incluse: vedi [la mia routine](docs/PERSONAL-SETUP.md). Per cambiare i nomi supportati non basta selezionare una modalità diversa durante l'importazione: occorre adattare anche motore, mappature e ripristino.
