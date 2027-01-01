# Installazione

Installa l’integrazione una volta; poi ogni display si configura con una procedura guidata in Home Assistant.

![Procedura guidata](../images/wiki/install-wizard.it.svg)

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
| l’autotest mostra punti rossi | correggili e clicca **Controlla di nuovo** (anche dopo in *Sistema › Controlla e segnala errori › Autotest*) |

## Nel dettaglio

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

![Pagina HA Panel, area Panoramica](../images/wiki/overview-setup.it.jpg)

1. **Display**: schede nell’intestazione (sul telefono: la pillola); trascinare una scheda cambia l’ordine, il resto è in *Altro*.
2. **Panoramica** del display: connessione, versioni, rilievi e *Apri dispositivo*.
3. **Avvisi**: impostazioni bloccate da un’altra impostazione, con *Modifica*.
4. **Attuale**: display acceso/spento, modalità e utente attivi, salvaschermo ora, riavvii.

- **Aree** a sinistra nei gruppi *Visualizzazione*, *Funzionalità* e *Dispositivo*, ognuna con uno stato breve; l’area scelta a destra.
- **Sostieni HA Panel** in fondo alla panoramica: *Buy me a coffee* e *Sponsor* (GitHub Sponsors), facoltativo.
- **Intestazione della scheda**: l’icona copia subito dopo il titolo copia le impostazioni della scheda su altri display: solo ciò che la scheda mostra ora, con i nomi della scheda (impostazioni delle sue finestre raggruppate per finestra); ciò che lì romperebbe qualcosa viene escluso, *Annulla* per 10 minuti. *Guida* sta sul bordo destro, spiega la scheda e porta al wiki.
- **Titolo di pagina**: nelle sottopagine l’icona copia dopo il titolo; a destra ↺ (ripristina le schede di quest’area) e *Guida*. Modalità e utente si cambiano con l’icona nell’intestazione.
- **Ricerca** nell’intestazione: trova ogni impostazione con la sua area. Un’area si può collegare direttamente, p. es. `/hapanel#screen`.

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
