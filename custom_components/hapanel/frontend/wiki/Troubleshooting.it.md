# Risoluzione dei problemi

Cerca il tuo problema qui sotto. Ogni risposta inizia con cosa fare.

> [!TIP]
> Guarda prima **HA Panel › display › Sistema › Diagnostica › Autotest**, e in **Sistema › Cronologia** cosa ha fatto il display e perché.

> [!NOTE]
> Sensori diagnostici del display: dall’integrazione 3.2.0 con l’app 3.4 anche **Memoria libera** e **Temperatura CPU** (attributo *thermal_status* di Android).

<details>
<summary>La procedura dice che il display non risponde sulla porta 5555</summary>

Attiva adb come in [Installazione](Installation.md). Dopo un ripristino di fabbrica è di nuovo disattivato.

</details>

<details>
<summary>Un’altra app usa un’altra porta adb (ad es. Glassworks: 5556)</summary>

Inserisci la porta in **HA Panel › display › Sistema › Manutenzione remota › Porta adb** (predefinita 5555). Installazione, aggiornamenti e riavvio la usano poi. Per un nuovo display inseriscila nel passo adb della procedura. Glassworks blocca 5555; attiva adb di rete nella sua pagina di gestione (porta 8099) in *Security*, poi conferma una volta «Consentire il debug USB?» con *Consenti sempre*.

</details>

<details>
<summary>Riparazione «consenti l’accesso adb sul display»</summary>

Conferma «Consentire il debug USB?» con *Consenti sempre*. Nessuna richiesta: esegui l’azione **HA Panel: allow adb access**. Se un aggiornamento dell’app fallisce con «il debug USB non è consentito», la causa è la stessa: i display possono dimenticare il permesso, ad es. dopo un aggiornamento del firmware.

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

Shelly Stargate applica ancora le sue impostazioni dello schermo in background. Disattiva attenuazione e spegnimento
nelle impostazioni dello schermo di Stargate; *Spegni automaticamente* e il salvaschermo di HA Panel prendono il
controllo. HA Panel disattiva anche il timeout dello schermo di Android a ogni connessione del display.

</details>

<details>
<summary>Riparazione termostato «sensore non raggiungibile via Bluetooth»</summary>

Il sensore è troppo lontano o ha la batteria scarica; nel frattempo il display usa il valore di HA. Il display accende
il Bluetooth da solo e lo riavvia quando Android smette di scansionare (al massimo ogni ora).

</details>

<details>
<summary>Un’attività live è sparita dopo uno scorrimento</summary>

Continua come badge nella riga dei badge (o come barra luminosa se i badge live sono disattivati). Tieni premuto il badge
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
<summary>Segnalare un problema</summary>

Scarica la diagnostica del display e apri una segnalazione di bug: [Segnalare un problema](Reporting-Issues.md).

</details>
