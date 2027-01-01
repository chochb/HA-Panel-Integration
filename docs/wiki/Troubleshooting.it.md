# Risoluzione dei problemi

Cerca il tuo problema qui sotto. Ogni risposta inizia con cosa fare.

> [!TIP]
> Guarda prima **HA Panel › display › Sistema › Controlla e segnala errori › Autotest**, e in **Sistema › Controlla e segnala errori › Cronologia** cosa ha fatto il display e perché.

> [!NOTE]
> Sensori di diagnostica del display (pagina del dispositivo › Diagnostica): carico di sistema, memoria, CPU/RAM dell’app e **Memoria libera** e **Temperatura CPU** (attributo *thermal_status*: none, light, moderate, severe … da Android). Una memoria piena o una CPU calda spiegano molti display lenti o che si bloccano.

<details>
<summary>Il display perde la connessione di continuo</summary>

Guarda in *Impostazioni › Sistema › Riparazioni*: da 5 interruzioni in 24 ore HA Panel indica la causa probabile e cosa fare. Dettagli in [Interruzioni di connessione](Connection-Drops.md).

</details>

<details>
<summary>La procedura dice che il display non risponde sulla porta 5555</summary>

Attiva adb come in [Installazione](Installation.md). Dopo un ripristino di fabbrica è di nuovo disattivato.

</details>

<details>
<summary>Un’altra app usa un’altra porta adb (ad es. Glassworks: 5556)</summary>

Inserisci la porta in **HA Panel › display › Sistema › Manutenzione remota › Porta adb** (predefinita 5555). Installazione, aggiornamenti e riavvio la usano poi. Per un nuovo display inseriscila nel passo adb della procedura. Glassworks blocca 5555; attiva adb di rete nella sua pagina di gestione (porta 8099) in *Security*, poi conferma una volta «Consentire il debug USB?» con *Consenti sempre*.

</details>

<details>
<summary>Il dispositivo ESPHome del display non compare in Home Assistant</summary>

Attiva l’assistente vocale o il proxy Bluetooth del display: la connessione ESPHome (porta 6053) funziona solo finché uno dei due è attivo. Home Assistant mostra allora il display in *Impostazioni › Dispositivi e servizi › Rilevati*. Se non succede (ad es. mDNS bloccato tra reti), aggiungilo a mano: *Aggiungi integrazione › ESPHome*, host = indirizzo IP del display, porta 6053.

</details>

<details>
<summary>Il dispositivo ESPHome resta offline: un’altra app usa la porta 6053 (ad es. Glassworks)</summary>

Solo un’app può servire la porta 6053. Rimuovi l’altra app o disattivane la parte ESPHome (Glassworks: annullalo completamente con il suo installer). HA Panel riprova da solo dopo 10 s e poi fino a ogni 60 s; quando la porta è libera non serve riavviare l’app.

</details>

<details>
<summary>Il satellite vocale non è disponibile dopo un riavvio di Home Assistant</summary>

ESPHome rinuncia se il display risponde troppo lentamente mentre Home Assistant si avvia. Ricarica la voce ESPHome del display (*Impostazioni › Dispositivi e servizi › ESPHome › ⋮ › Ricarica*).

</details>

<details>
<summary>Dopo il passaggio a ESPHome gli ID entità finiscono con _2/_3 o la parola di attivazione 2 è vuota</summary>

Aggiorna l’integrazione: dalla 3.2.2b2 i vecchi ID entità tornano al successivo avvio di Home Assistant; dalla 3.2.2b3 restano entrambe le parole di attivazione impostate in HA Panel e le altre entità ESPHome ricevono il prefisso di HA Panel. Se la parola 2 è ancora vuota, sceglila di nuovo sul dispositivo ESPHome. Gli ID già occupati non vengono toccati; rinominali nelle impostazioni dell’entità.

</details>

<details>
<summary>Log: “…-assist_satellite already exists - ignoring”</summary>

Fino all’integrazione 3.2.2 può significare un satellite morto: dopo il passaggio a ESPHome, il riavvio successivo dell’app (ad esempio un aggiornamento) lascia una vecchia copia del satellite. Il display sente la parola di attivazione, ma Home Assistant non avvia nulla e gli annunci non arrivano. Rimedio: riavviare Home Assistant una volta. Dalla 3.2.2.1 l’integrazione rinomina le entità solo con la voce ESPHome scaricata, e questo non succede più.

</details>

<details>
<summary>Tornare alla voce tramite HA Panel (o prima di installare un’integrazione precedente alla 3.2.2)</summary>

Disattiva la voce ESPHome del display (*Impostazioni › Dispositivi e servizi › ESPHome › ⋮ › Disattiva*). HA Panel riprende le entità satellite e assistente con i vecchi ID. Riattiva la voce per tornare a ESPHome.

</details>

<details>
<summary>Riparazione «consenti l’accesso adb sul display»</summary>

Conferma «Consentire il debug USB?» con *Consenti sempre*. Nessuna richiesta: esegui l’azione **HA Panel: Consenti accesso adb**. Se un aggiornamento dell’app fallisce con «il debug USB non è consentito», la causa è la stessa: i display possono dimenticare il permesso, ad es. dopo un aggiornamento del firmware. Durante un aggiornamento dell’app o un cambio, HA Panel attende fino a 60 s che tocchi *Consenti* e mostra la riparazione corrispondente.

</details>

<details>
<summary>«&lt;display&gt; vuole connettersi» dopo aver reinstallato l’app</summary>

Normale: la nuova installazione ha una nuova chiave. Approvala.

</details>

<details>
<summary>Riparazione «Plancia … non supportata»</summary>

La plancia usa card o opzioni che l’app non disegna. Sostituiscile (es. con riquadri), rimuovile o ignora il problema.
Vedi [Card supportate](Cards.md) e [Contribuire card](Contributing-Cards.md).

</details>

<details>
<summary>Dopo un riavvio il display mostra l’app Shelly</summary>

Barra laterale › Sistema: controlla se è impostato su Stargate, poi *Passa a HA Panel*.

</details>

<details>
<summary>Un display Shelly si attenua dopo pochi secondi o diventa nero da solo</summary>

Shelly Stargate è un’app di sistema protetta che continua a girare in background e applica le proprie impostazioni dello schermo.
HA Panel disattiva a ogni connessione la luminosità automatica, l’attenuazione automatica e il risveglio via radar di
Stargate (Shelly RPC) e li ripristina quando torni a Stargate. Il timeout dello schermo di Android lo disattiva una sola
volta dopo l’installazione o il passaggio a HA Panel (i valori precedenti restano salvati e tornano al ritorno a
Stargate o alla disinstallazione). *Schermo spento automaticamente* e il salvaschermo di HA Panel prendono il controllo.

</details>

<details>
<summary>Riparazione termostato «sensore non raggiungibile via Bluetooth»</summary>

Il sensore è troppo lontano o ha la batteria scarica; nel frattempo il display usa il valore di HA. Il display accende
il Bluetooth da solo e lo riavvia quando Android smette di scansionare (al massimo ogni ora).

</details>

<details>
<summary>Un’attività live è sparita dopo uno scorrimento</summary>

Continua come badge nella riga dei badge (o come barra luminosa se i badge live sono disattivati). Tocca il badge
per mostrarla di nuovo. Vedi [Notifiche](Notifications.md).

</details>

<details>
<summary>Un aggiornamento dell’app fallisce o non viene proposto</summary>

Controlla che adb si possa attivare (barra laterale › Sistema) e l’URL sorgente dell’app nelle opzioni dell’integrazione.
Le beta arrivano solo con il canale *Beta* ([Canale beta](Beta-Channel.md)).

</details>

<details>
<summary>Il display si chiama «Pegasus», «Jenna» o «Blake»</summary>

Sono nomi in codice Android. HA Panel rinomina questi dispositivi con il nome del modello; aggiorna l’integrazione.

</details>

<details>
<summary>Il display mostra Stargate (o un'altra app) invece di HA Panel</summary>

Alcune app arrestano HA Panel dall'esterno: Shelly Stargate lo ha fatto su un Wall Display XL dopo un aggiornamento dal cloud Shelly. Android poi non riavvia HA Panel da solo. HA Panel se ne accorge: se un display resta disconnesso e l'app non è più in esecuzione, la riavvia tramite adb di rete (dopo 2, 7 e 22 minuti) e mostra la riparazione *HA Panel riavviato*. Se adb non è raggiungibile compare la riparazione *HA Panel non è in esecuzione*: avvia HA Panel sul display e lascia attivo l'adb di rete. Avvia inoltre l'app dopo ogni aggiornamento dell'app e porta HA Panel in primo piano se l'app è in esecuzione solo in background mentre un'altra app (ad es. le impostazioni di Android o Stargate) è davanti. L'adb di rete resta inoltre attivo finché l'app non dimostra di avviarsi da sola all'accensione del display (alcuni display, come l'X2, lo bloccano); altrimenti nulla potrebbe riportare HA Panel dopo un'interruzione di corrente. Dall'integrazione 3.2.8, a ogni connessione del display (al massimo ogni 6 ore), imposta inoltre di nuovo HA Panel come schermata iniziale e lo reinserisce nell'elenco di avvio automatico del produttore; lo stato trovato compare nel file di diagnostica sotto start_check.

</details>

<details>
<summary>Segnalare un problema</summary>

Scarica la diagnostica del display e apri una segnalazione di bug: [Segnalare un problema](Reporting-Issues.md).

</details>
