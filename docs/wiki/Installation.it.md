# Installazione

Installa l’integrazione una volta; poi ogni display si configura con una procedura guidata in Home Assistant.

![Procedura guidata](../images/wiki/install-wizard.svg)

## Configurazione

1. Impostazioni › **Marketplace** (HA 2026.11+) o **HACS** › aggiungi il repository `https://github.com/chochb/HA-Panel-Integration`, installa **HA Panel**, riavvia Home Assistant.
2. Impostazioni › Dispositivi e servizi › **Aggiungi integrazione** › *HA Panel*. Nella barra laterale compare la pagina **HA Panel**.
3. Attiva una volta **adb via Wi-Fi** sul display (vedi sotto).
4. Il display compare in Impostazioni › Dispositivi e servizi › **Rilevati**. Clicca **Aggiungi** (o *Aggiungi dispositivo* › indirizzo IP).
5. Segui la procedura: cosa sostituisce HA Panel → adb → plancia → funzioni → entità Shelly → autotest.

> [!TIP]
> Gli Shelly Wall Display già presenti nell’integrazione Shelly vengono rilevati da soli. Scegli **Adotta** nella procedura e le tue automazioni continuano con gli stessi ID entità.

## Casi tipici

| Se … | allora … |
|---|---|
| è uno Shelly Wall Display dell’integrazione Shelly | compare in *Rilevati* |
| è un NSPanel Pro o un tablet | *Aggiungi dispositivo* › indirizzo IP, o installa l’app da te |
| hai installato l’app e inserito l’indirizzo di HA | il display attende l’approvazione in *Rilevati* |
| la porta 5555 non risponde | la procedura mostra la guida adb per quel modello |
| il display chiede «Consentire il debug USB?» | spunta **Consenti sempre da questo computer** e tocca **Consenti** |
| l’autotest mostra punti rossi | correggili e clicca **Controlla di nuovo** (anche dopo in *Sistema › Diagnostica*) |

<details>
<summary>Requisiti</summary>

- Home Assistant 2025.1 o successivo (Marketplace da 2026.11, prima HACS)
- Qualsiasi dispositivo con Android 7.0 o successivo nella stessa rete, ad es. un tablet o un pannello a parete.
  Supporto hardware aggiuntivo per Shelly Wall Display (X1, X1i, X2, X2i, XL) e Sonoff NSPanel Pro (Gen1, Gen2)
- adb via Wi-Fi attivato una volta; su alcuni dispositivi servono un computer con `adb` e un cavo USB

</details>

<details>
<summary>adb su uno Shelly Wall Display</summary>

1. Display: **Impostazioni › Generale › Informazioni sul dispositivo**. Tocca le righe **Versione firmware** (F) e **Revisione hardware** (H):
   - dal firmware 2.8.4, tutti i modelli (anche 2.8.7): `H F H H F F F F`, max 2 s tra i tocchi. Se il debug è già attivo, la stessa sequenza lo disattiva.
   - firmware fino a 2.8.3: `F H F F H F H H`
2. Si aprono le **Developer Options** di Shelly (solo in inglese), poi anche in **Impostazioni › Developer Options**. Tocca **Open Android settings** › **Opzioni sviluppatore** › **Debug USB** attivo.
3. Dal firmware 2.8.5: attiva **Enable ADB** nelle Developer Options di Shelly (adb via Wi-Fi, porta 5555). Firmware precedente: collega un computer via USB, esegui
   `adb devices` (conferma sul display) e `adb tcpip 5555`, scollega. La porta 5555 resta aperta dopo i riavvii.
   Diciture come nel firmware 2.8.7; i menu Shelly seguono la lingua del display, le Developer Options di Shelly sono sempre in inglese.

**Firmware 2.8.6:** è stato segnalato che la sequenza non apriva le opzioni sviluppatore ([ShellyElevate #125](https://github.com/RapierXbox/ShellyElevate/issues/125)). Nella 2.8.7 lo sblocco è uguale alla 2.8.5: aggiorna alla 2.8.7 e tocca la sequenza sopra.

</details>

<details>
<summary>Firmware 2.8.6, 2.8.7 e adb</summary>

- Dal firmware 2.8.4 alla 2.8.7 lo sblocco sopra funziona su tutti i modelli; la 2.8.7 contiene la stessa sequenza della 2.8.5.
- Per la **2.8.6** è stata segnalata una sequenza che non funziona. Sulla 2.8.6: aggiorna alla 2.8.7.
- adb è rimasto attivo con gli aggiornamenti fino alla 2.8.5 (non ancora confermato per i successivi). La procedura guidata legge il firmware e avvisa solo sulla 2.8.6;
  finché HA Panel non è installato, un avviso di riparazione segnala quando l’integrazione Shelly offre la 2.8.6.

</details>

<details>
<summary>adb su NSPanel Pro, tablet o altro pannello</summary>

- **NSPanel Pro:** vedi [NSPanel Pro](NSPanel-Pro.md). Accetta adb senza richiesta.
- **Tablet:** Impostazioni Android › Info › tocca 7 volte **Numero build** › Opzioni sviluppatore › **Debug USB** attivo.
  Android 11+: **Debug wireless** attivo; più vecchi: una volta via USB, `adb devices`, conferma, `adb tcpip 5555`.
  Alcuni pannelli hanno già adb sulla porta 5555.
- **Senza adb:** installa `hapanel.apk` da te e inserisci l’indirizzo di Home Assistant nell’app. Il display attende poi
  l’approvazione in *Rilevati*. Aggiornamenti e manutenzione remota richiedono comunque adb.

</details>

<details>
<summary>Cosa fa la procedura, passo per passo</summary>

1. **Scheda modello:** cosa sostituisce HA Panel su questo modello, cosa resta, come tornare indietro.
2. **adb:** controlla la porta 5555 e si collega con la chiave adb propria dell’integrazione (conferma sul display, fino a 60 s).
3. **Plancia:** proposta = nome dell’area del display.
4. **Installazione:** l’app diventa la schermata iniziale; utente HA, token e chiave vengono creati (nessuna approvazione extra).
5. **Funzioni:** impostazioni di fabbrica per il tipo di modello (avvicinamento, salvaschermo, automazione batteria,
   termostato locale). Tutto si cambia poi nella barra laterale.
6. **Entità Shelly** (solo Shelly): **Adotta** (consigliato: le entità HA Panel prendono gli ID precedenti, quelle Shelly
   `_shelly`, la voce Shelly viene disattivata), **In parallelo** o **Solo disattiva**.
7. **Autotest:** connessione, versione app, accesso, adb, schermata iniziale, plancia, schermo, orologio, temperatura,
   relè e presenza. I punti rossi dicono cosa fare.

Il tipo di dispositivo decide cosa viene offerto: relè, pulsanti e Stargate su Shelly, sospensione Android disattivata e
diritto di blocco sull’NSPanel Pro, batteria e fotocamera sui tablet.

</details>

<details>
<summary>La pagina HA Panel nella barra laterale</summary>

Scegli il display in alto. A sinistra c’è l’elenco delle sezioni nei gruppi *Visualizzazione*, *Funzionalità* e *Dispositivo*, ognuna con uno stato breve; a destra la sezione scelta. Sul telefono compare prima l’elenco, poi la sezione con una freccia indietro. Le impostazioni bloccate mostrano il motivo e portano alla causa con *Modifica*; la *Panoramica* le raccoglie in *Avvisi*; il numero accanto a *Panoramica* li conta. *Ignora* non conta più un avviso accettato di proposito (l’impostazione resta), *Mostra di nuovo* ripristina gli avvisi ignorati. Ogni sezione è una colonna di card (es. *Tempi*, *Risveglio*); solo i gruppi grandi si aprono come sottopagina da un elenco, la riga del percorso in alto riporta indietro. Il campo di ricerca nell’intestazione (su telefono sopra l’elenco delle sezioni) trova ogni impostazione con la sua sezione. Su desktop e tablet i display sono schede nell’intestazione; ciò che non ci sta più passa, da destra, nel menu *Altri*. L’ordine si cambia trascinando una scheda (con il mouse, o pressione lunga sul tablet) oppure con le frecce di *Cambia ordine …* in *Altri*. Sul telefono il display si sceglie con la pillola nell’intestazione; le frecce in quell’elenco cambiano l’ordine. Connessione, versioni e rilievi sono nella card di stato della *Panoramica*. Il titolo della pagina porta l’aiuto, la scelta della modalità e, a destra, l’icona ↺ per ripristinare; l’interruttore principale è la prima riga della prima card. Prima di una modifica che rende inefficace qualcos’altro, la pagina chiede conferma. La sezione *Modalità* elenca tutte le modalità. Una sezione si può collegare
direttamente, es. `/hapanel#screen`. I chip di stato mostrano connessione, versioni e carico. *?* spiega la pagina;
l’icona del libro apre questa wiki; l’icona info di una card apre l’aiuto dettagliato. ↺ nel titolo apre una finestra in cui scegli le card dell’area da ripristinare. L’icona di copia nell’intestazione di ogni sezione (anche su riquadri e sottopagine; la prima sezione di un’area si chiama *Generale*) copia le impostazioni su altri display (nella finestra prima le impostazioni, poi i display di destinazione): ciò che hai modificato in quella sezione durante questa sessione è preselezionato e si può deselezionare, tutte le altre impostazioni della sezione si possono aggiungere. Prima della copia ogni display viene verificato: ciò che romperebbe qualcosa (nulla riattiva il display, vista di un’altra dashboard) non viene mai copiato; ciò che non avrebbe effetto o appartiene alla stanza è proposto con una casella. *Annulla* ripristina lo stato precedente per 10 minuti. Dopo una modifica manuale, una barra propone di applicarla ai display con lo stesso valore (display come pillole, tocca per togliere o aggiungere); *Sistema › Vista › Proponi di applicare altrove* la disattiva.

</details>

<details>
<summary>Sorgente dell’app e aggiornamenti</summary>

Integrazione › **Configura** › **Sorgente aggiornamenti app**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

Ogni 15 minuti l’integrazione legge `hapanel.json` (versione, SHA-256, note) e scarica `hapanel.apk` se è nuovo. La
versione precedente resta (`hapanel-prev.apk`) per tornare indietro. Gli APK per architettura (`abis`) vengono usati se
corrispondono. Lascia il campo vuoto per mettere tu `hapanel.apk` e `hapanel.json` in `/config/hapanel/`.

Le nuove versioni dell’app compaiono come `update.<display>_app`; l’installazione mantiene accesso, chiave e
impostazioni. Gli aggiornamenti dell’integrazione arrivano dal Marketplace (o HACS). Vedi anche [Canale beta](Beta-Channel.md).

</details>
