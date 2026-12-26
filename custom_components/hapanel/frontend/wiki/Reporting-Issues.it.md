# Segnalare un problema

Qualcosa non funziona? Un solo file ci dice quasi tutto. Allegalo a ogni segnalazione di bug.

## 1. Scaricare la diagnostica

Impostazioni › Dispositivi e servizi › HA Panel › il tuo display › ⋮ › **Scarica diagnostica**.

Scorciatoia: barra laterale di HA Panel › display › Sistema › Autotest › **Scarica diagnostica** o **Segnala un problema** (apre il modulo con le tue versioni).

Il file contiene le versioni, le impostazioni del display, l'autotest, la cronologia (cosa ha acceso o spento lo schermo e perché), i rilievi della dashboard, il log dell'app (ultime 500 righe), i rapporti di crash con stack trace (app 3.1 o successiva), lo stato di schermo e hardware e il rapporto hardware.

**Non** contiene indirizzi IP o MAC, indirizzi e-mail, nomi host, chiavi, token né il nome del display. Dagli comunque un'occhiata prima di caricarlo.

Display offline? Il file contiene comunque l'ultimo rapporto dell'app ricevuto da Home Assistant.

## Chiusure dell’app, modalità provvisoria, schede di errore

Dall’app 3.3.4 con l’integrazione 3.1.3 i problemi del display compaiono in *Impostazioni › Riparazioni*:

- **HA Panel si è chiuso** – l’app si è chiusa inaspettatamente. La riparazione indica l’errore e la riga di codice.
- **HA Panel in modalità provvisoria** – l’app si è chiusa tre volte in cinque minuti mostrando la dashboard e ora si avvia senza, così il display resta connesso. Appena modifichi la dashboard in Home Assistant o ne scegli un’altra per il display, viene ricaricata; *Ricarica la dashboard* sul display fa lo stesso.
- **Scheda/e non visualizzabile/i** – una scheda non è riuscita; mostra una scheda di errore, il resto della dashboard funziona.

Per tutti e tre: allega la diagnostica e lo **YAML della dashboard** (dashboard › ⋮ › Modifica › ⋮ › Editor di configurazione grezza; togli i dati privati): così possiamo riprodurre la chiusura sui nostri display di prova.

## La memoria continua a crescere

Dall'app 3.4.5b6 il display controlla la propria memoria. Se la memoria dopo una pulizia arriva al triplo del valore dopo l'avvio (e almeno 48 MB in più), conta sul display quali tipi di oggetti la riempiono e salva un **report memoria**: nomi di classe con numero e dimensione più alcuni contatori interni. Nessun testo, entità o contenuto della dashboard; l'istantanea usata per il conteggio viene cancellata subito. 15 minuti dopo l'avvio viene creato un report di confronto. Un report ferma l'app per 1–3 secondi, al massimo ogni 6 ore.

I report si trovano nella diagnostica (`memory_reports`) e nel log dell'app (righe con *Speicherbericht*). Se il display rallenta o si riavvia dopo ore, scarica la diagnostica **prima** di riavviare l'app.

## 2. Facoltativo: log di debug

Solo se te lo chiediamo, o per problemi di installazione o lato Home Assistant: Impostazioni › Dispositivi e servizi › HA Panel › ⋮ › **Abilita il log di debug**, riproduci il problema, poi **Disabilita il log di debug**. Home Assistant scarica il file di log. Con l'integrazione 3.0.1b8 e l'app 3.1b7 i display passano contemporaneamente al log dettagliato: il loro log, i valori dei sensori e le variazioni di luminosità finiscono nello stesso file.

> [!WARNING]
> Questo log viene da Home Assistant e **non** è anonimizzato da HA Panel. Cerca indirizzi IP e nomi prima di caricarlo.

## 3. Aprire la segnalazione

[Nuova segnalazione di bug](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): cosa hai fatto, cosa ti aspettavi, cosa è successo, poi trascina i file.

## Suggerimenti

- Annota l'ora: cronologia e log hanno l'orario.
- Per problemi di visualizzazione una foto o uno screenshot aiuta molto.
