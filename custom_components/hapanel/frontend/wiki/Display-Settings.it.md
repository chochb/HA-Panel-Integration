# Impostazioni del display, zoom e gesti

La maggior parte delle impostazioni sta in Home Assistant; il display ha una propria pagina di impostazioni per ciò che vuoi cambiare direttamente a parete.

## Configurazione

1. Sul display scorri a destra dalla prima vista, o tocca la **scheda ingranaggio** nella barra del titolo.
2. Scegli una sezione: *Schermo*, *Aspetto*, *Termostato*, *Notifiche*, *Gesti* o *Sistema*.
3. Le modifiche vanno subito a Home Assistant (o al prossimo accesso, se offline).

> [!TIP]
> La pagina delle impostazioni funziona senza Home Assistant e prima della configurazione, es. per inserire l’indirizzo di HA.

## Casi tipici

| Se … | allora … |
|---|---|
| il testo è troppo piccolo o grande | **Zoom** a passi del 5 % (barra laterale *Dashboard e aspetto* › *Visualizzazione*, o sul display) |
| non vuoi la barra delle schede | disattiva la **Barra del titolo**; scorri per cambiare vista |
| il display deve tornare a una vista | **Vista iniziale**: ci torna dopo 10 s di schermo spento |
| scorrere con due dita in su deve spegnere la luce | automazione sull’evento *Scorrimento* `up_2` (esempio sotto) |
| vuoi un gesto segreto | pagina impostazioni › *Gesti* › registralo e assegnalo |

<!-- help:view -->
<a id="view"></a>

## Vista ed entità

La pagina HA Panel configura ogni display separatamente: scegli il display in alto, poi la sezione (Panoramica, Dashboard e aspetto, Schermo, Salvaschermo, Badge live, Assistente vocale, Gesti e tasti, Termostato, Hardware, Presenza, Automazione batteria, Sistema). Le modifiche valgono subito; solo il termostato si salva tutto insieme. Le schede mostrate dipendono dal dispositivo.

Sistema › Vista vale per questo browser: «Mostra aiuto» mostra o nasconde icone informative, chip di aiuto e suggerimenti. «Interruttori entità» mostra accanto a ogni impostazione l’icona «anche sul dispositivo».

Anche sul dispositivo: molte impostazioni all’inizio esistono solo qui, senza entità. Un tocco sull’icona le crea come entità (categoria configurazione) sul dispositivo, ad es. per automazioni e dashboard; un altro tocco la rimuove. Il valore è sempre lo stesso, ovunque lo cambi.

«Mostra tutto sul dispositivo» le crea tutte per questo display. «Ripristina predefiniti» lascia solo Schermo e Salvaschermo come entità; i valori restano invariati.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Plancia

![Plancia](../images/wiki/help/style.it.svg)

Dashboard e pagina iniziale stabiliscono cosa mostra il display. Tema e modalità definiscono i colori, come in HA.

**Pop-up** (Dashboard › Pop-up): come HA Panel mostra una scheda come pop-up (tocco nel salvaschermo, scheda di una notifica). Posizione centrata o foglio dal basso, larghezza e altezza in % (0 = automatico), angoli, sfocatura dello sfondo (Android 12+), oscuramento, opacità, colore dalla scheda (colore della scheda o dell’entità, luci nel loro colore), dal tema o fisso, chiusura toccando fuori e chiusura automatica dopo alcuni secondi senza tocco (predefinito 60 s, 0 = mai; anche per il dettaglio aperto dal salvaschermo). Per scheda nel suo YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}`. Il dettaglio mostra sempre il contenuto di Home Assistant; i badge seguono il tema.

**Contenuti web** (Dashboard › Contenuti web): HA Panel disegna tutto in modo nativo; viste web solo dove le consenti. *Schede iframe*: Disattivato, Rete domestica (Home Assistant, `/local/…`, indirizzi della rete domestica, predefinito) o Tutti gli indirizzi. La vista web funziona solo finché la scheda è visibile (circa 60–120 MB). *Mostra le schede non supportate via web*: le schede che HA Panel non disegna in modo nativo (`custom:…`) appaiono nel vero frontend di Home Assistant invece del segnaposto „Scheda non supportata“. Ognuna carica l’intero frontend HA (circa 150–250 MB, diversi secondi, al massimo 3 alla volta), i cambi pagina diventano sensibilmente più lenti. Solo su display potenti (da 1,5 GB di RAM, Android 8, WebView 100); su display più deboli come lo Shelly Wall Display X2 l’interruttore è bloccato. Le schede web usano il tema e la modalità chiara/scura dell'app; se una vista web si interrompe (poca memoria), solo quella scheda mostra un avviso e l'app continua (dall'app 3.4.4).

**Area di tocco** (Dashboard › Comandi › Area di tocco più ampia): se tocchi appena accanto a un elemento piccolo (chip, badge, pulsante in un riquadro, barra di navigazione), HA Panel lo conta comunque come tocco su quell’elemento e non sulla scheda dietro. *Normale* (predefinito): area di tocco di almeno 48 dp, fino a 12 dp intorno all’elemento. *Grande*: almeno 64 dp, fino a 20 dp. *Disattivata*: conta solo l’area esatta. Un pulsante vicino mantiene sempre il proprio tocco; scorrimento e swipe non cambiano. Per display, anche nella pagina impostazioni del display (dall’app 3.4.6).

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gesti e tasti

I gesti si fanno sullo schermo: tocco, pressione lunga, scorrimento, dal bordo, con 1–3 dita. I tasti sono quelli sulla cornice e l'ingresso interruttore (SW). L'ingresso non commuta da solo alcun relè: assegnalo qui, ad es. *Commuta entità* con il relè 1. In HA compare anche come sensore *Ingresso 1* e come evento *Pressione ingresso 1*.

Ogni assegnazione avvia un'azione: funzione dell'app, aprire vista o dashboard, aprire o commutare un'entità, script. «Solo evento a HA» segnala il gesto all'entità «Gesto», decide un'automazione. I tasti segnalano sempre il loro evento, anche se assegnati.

Il riavvio di emergenza (5 tocchi, poi scorrere verso il basso) è preimpostato e riavvia l'app se si blocca.

<!-- /help:gestures -->

## Accesso alle impostazioni sul display

*Pagina HA Panel › Sistema › Impostazioni sul display* stabilisce quando si possono aprire le impostazioni sul display stesso (dall’integrazione 3.1.1b5 e dall’app 3.3.2b6):

| Opzione | Connesso a HA | Senza connessione |
|---|---|---|
| Sempre (predefinito) | aperte | aperte |
| Sempre, con PIN | dopo il PIN | dopo il PIN |
| Solo senza connessione | bloccate | aperte |
| Solo senza connessione, con PIN | bloccate | dopo il PIN |
| Mai | bloccate | bloccate |

Vale per ogni accesso: scorrimento dalla prima vista, ingranaggio nella barra del titolo, gesti e tasti con *Impostazioni* e quindi anche le impostazioni Android. Lo scorrimento tra le viste resta. L’opzione è salvata sul display e vale anche dopo un riavvio o un’interruzione di corrente senza Home Assistant. Le impostazioni aperte si chiudono, e si escono dalle impostazioni Android, appena l’opzione non le consente più, ad es. quando torna la connessione. La gestione dalla pagina HA Panel resta sempre possibile. Finché le impostazioni sono bloccate, lo sono anche le altre app: se un’altra app passa in primo piano (ad esempio l’app Sonoff tramite il pulsante flottante nascosto del NSPanel Pro), HA Panel torna dopo circa un secondo; l’altra app resta in esecuzione in background (app 3.3.4).

Il PIN (da 4 a 8 cifre) si imposta nella stessa scheda. Sul display è salvato solo un hash con sale. Se scegli un’opzione *con PIN* prima che esista un PIN, compare il campo del PIN e l’opzione vale appena il PIN è salvato. Eliminando il PIN, «Sempre, con PIN» diventa «Sempre» e «Solo senza connessione, con PIN» diventa «Solo senza connessione». «Sempre, con PIN» richiede l’integrazione 3.1.2 e l’app 3.3.3. Sul display il PIN si digita sul tastierino numerico della finestra PIN; la tastiera Android non si apre (app 3.3.4).

## Riavvia display

*Impostazioni › Sistema › Manutenzione e avanzate › Riavvia display* riavvia l'intero dispositivo (dall'app 3.2b6). È disponibile anche come azione *Riavvia display* per gesti e tasti.

Il riavvio viene eseguito sul display stesso tramite adb locale, quindi funziona anche senza connessione a Home Assistant. Se adb è spento, l'app lo accende brevemente e lo spegne di nuovo dopo il riavvio. Solo se non riesce si rivolge all'integrazione.

> **Primo utilizzo:** Android chiede sul display **«Consentire il debug USB?»**. Spunta una volta **«Consenti sempre da questo computer»** e tocca **Consenti**: da quel momento ogni riavvio avviene senza domande.

*Riavvia app* (stessa pagina) riavvia solo HA Panel, non il dispositivo.

<details>
<summary>Sezioni della pagina impostazioni</summary>

| Sezione | Contenuto |
|---|---|
| Schermo | luminosità, luminosità automatica, spegnimento automatico, tempo fino allo spegnimento, avvicinamento, risveglio al tocco, suono al tocco, area di tocco più ampia, animazioni |
| Aspetto | modalità chiara/scura, tema, zoom, barra del titolo |
| Termostato | preimpostazioni, programma, sensore, modalità autonoma senza HA |
| Notifiche | notifiche aperte, silenzioso, suono, posizione, direzioni di scorrimento, barra luminosa, badge live |
| Gesti | registrare e assegnare gesti |
| Sistema | connessione e indirizzo HA, aggiornamento, riavvia app, svuota cache, ripristina zoom/tema, adb, log, lingua (inglese, tedesco, francese, olandese, spagnolo, italiano, polacco, slovacco) |

Le voci poco usate stanno in sottopagine con freccia indietro.

</details>

<details>
<summary>Animazioni</summary>

Le schede possono muoversi come nel browser: `@keyframes` di card_mod con `animation` su `ha-card` (ombra, colore del bordo, sfondo, opacità, transform) e sulle icone (`ha-tile-icon`, `ha-state-icon`, `ha-icon`, `mushroom-shape-icon`), `spin`/`rotate` di button-card e immagini GIF/WebP animate. Vedi [Schede](Cards.it.md) › card_mod.

L'interruttore **Animazioni** (Dashboard e aspetto › Visualizzazione, entità `switch.…_animazioni`, attivo di default) le disattiva per display. Si fermano anche durante lo screensaver, a schermo spento, con l'app in background o con la scala animazioni di Android a 0. Disattivato risparmia risorse sui display meno potenti.

</details>

<details>
<summary>Pulsante indietro nelle sottoviste</summary>

Senza intestazione, le sottoviste e le dashboard mostrate temporaneamente hanno un pulsante indietro rotondo in alto a sinistra. Se la tua dashboard ha i propri pulsanti indietro (ad es. Bubble Card, navigazione M3), disattiva **Pulsante indietro nelle sottoviste** (attivo di default) per display. Tornare indietro con gesto o tasto continua a funzionare. Con l'intestazione resta la sua freccia indietro.

L’interruttore è il predefinito. **Sottoviste › Scegli …** elenca le sottoviste della dashboard del display (anche dashboard automatiche); spunta o togli la spunta per pagina, oppure *Tutte attivate/disattivate*. Si salvano solo le differenze; le nuove sottoviste seguono il predefinito, quelle rimosse spariscono. *Dashboard mostrate temporaneamente* vale per quelle aperte da gesto o tasto. Con la barra del titolo entrambi sono in grigio.

</details>

<details>
<summary>Zoom</summary>

Lo zoom è un fattore della densità di sistema Android a **passi del 5 %** (100 % = sistema). X2 e X2i arrivano a 170 %
(circa un layout CSS largo 240 px). Si imposta con l’entità di selezione *Zoom*, la barra laterale (*Dashboard e aspetto* ›
*Visualizzazione*) o la pagina impostazioni. Lo zoom cambia il numero di colonne delle viste a sezioni come una finestra
del browser più stretta.

</details>

<details>
<summary>Scorrere tra le viste</summary>

La pagina segue il dito; le viste vicine vengono preparate in background. Rilascia dopo il 18 % della larghezza (o con un
gesto rapido) per cambiare vista. Una tacca in alto mostra icona e titolo della vista di destinazione; l’icona prende il
colore principale quando il rilascio cambierà vista.

</details>

<details>
<summary>Eventi dei gesti e un esempio</summary>

| Entità evento | Tipi di evento |
|---|---|
| *Scorrimento* | `from_left`, `from_right`, `from_top`, `from_bottom` (un dito dal bordo), `left_2` … `down_3` (2–3 dita) |
| *Tocco* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 dita) |
| *Gesto* | i tuoi gesti registrati, per nome |
| *Pulsante n*, *Tasto di accensione*, *Ingresso n pressione* | `short`, `double`, `triple`, `long` |

> **Quali scorrimenti vengono segnalati?** Uno scorrimento con un dito che inizia al centro dello schermo *non* viene segnalato: è il normale scorrimento e l'uso dei cursori. Vengono segnalati gli scorrimenti con un dito che **iniziano dal bordo dello schermo** e gli scorrimenti con **2 o 3 dita** ovunque, in qualsiasi direzione. I pannelli il cui touchscreen rileva un solo dito (ad es. Sonoff NSPanel Pro) hanno quindi solo gli scorrimenti dal bordo.

I tuoi gesti possono anche avviare funzioni di sistema: riavvia app, apri impostazioni, vista iniziale, riconnetti.
Predefinito: **tocca 5 volte poi scorri in giù = riavvia app**.

```yaml
triggers:
  - trigger: state
    entity_id: event.kitchen_shelly_wall_display_x2_swipe
    attribute: event_type
    to: up_2
actions:
  - action: light.turn_off
    target:
      area_id: kitchen
```

</details>
