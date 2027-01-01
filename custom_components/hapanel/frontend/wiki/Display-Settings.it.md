# Impostazioni del display, zoom e gesti

Cosa mostra il display e come reagisce al tocco: plancia, tema, zoom, pop-up, gesti e tasti. Tutto si imposta in Home Assistant; il display ha inoltre una propria pagina impostazioni per le modifiche direttamente a parete.

![Plancia sul display](../images/wiki/a/a-dash.webp)

1. **Badge** in alto, come in HA; le attività live si inseriscono qui.
2. Le **schede** le disegna HA Panel: un tocco commuta, una pressione lunga apre i dettagli.
3. Le **schede grandi** di HACS (qui media) girano anch’esse in modo nativo.
4. **Scorrere** a sinistra o a destra cambia vista.

## Configurazione

![Area Dashboard e aspetto in HA Panel](../images/wiki/dash-setup.it.jpg)

1. **HA Panel** › display › area **Dashboard e aspetto**.
2. **Plancia**: plancia, barra del titolo, pulsante indietro (per sottovista se serve), zoom e pagine precaricate.
3. **Aspetto**: tema, chiaro/scuro (con *Automatico* in base al sole o all’ora) e animazioni.

Seguono le schede **Pop-up**, **Interazione** e **Contenuti web**: aspetto e chiusura dei pop-up, suono al tocco e area di tocco, schede iframe e web. La vista iniziale al risveglio è in **Schermo** › *Risvegliare e tenere acceso*, gesti e tasti della cornice nell’area **Gesti e tasti**.

Sul display: dalla prima vista scorrere a destra o toccare l’**ingranaggio** nella barra del titolo. Quella pagina funziona anche senza Home Assistant, p. es. per inserire l’indirizzo di HA.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| testo più grande o più piccolo | **Zoom** a passi del 5 % |
| niente barra delle schede | **Barra del titolo** disattiva; cambiare vista scorrendo |
| tornare a una vista dopo lo spegnimento | **Dopo il risveglio** (Schermo › *Risvegliare e tenere acceso*) |
| spegnere la luce scorrendo in alto con due dita | automazione sull’evento *Scorrimento* `up_2` (esempio sotto) |
| un gesto segreto | pagina impostazioni del display › *Gesti* › registrare e assegnare |
| colpire più facilmente i tasti piccoli | **Area di tocco più ampia** *Normale* o *Grande* |
| che nessuno cambi le impostazioni a parete | *Sistema* › *Accesso ed entità* › **Impostazioni sul display** (vedi sotto) |

## Nel dettaglio

<!-- help:view -->
<details><summary>Vista ed entità</summary>
<a id="view"></a>

Ogni display si imposta separatamente: in alto si sceglie il display, poi l’area. Le modifiche valgono subito; solo il termostato si salva in blocco. Le aree visibili dipendono dal dispositivo.

**Sistema › Pagina HA Panel** vale per questo browser: *Mostra aiuto* mostra o nasconde icone informative e chip di aiuto. *Controlli entità* mostra un’icona accanto a ogni impostazione: toccarla la rende un’entità del dispositivo (per automazioni e plance), toccarla di nuovo la rimuove. Il valore è lo stesso ovunque lo si cambi. *Proponi di applicare altrove* chiede dopo una modifica se deve valere anche per i display che avevano lo stesso valore. *Lingua* imposta la lingua di questa pagina (predefinita: come Home Assistant). La *Chiave API Pixabay* vale per tutti i display e fornisce le foto del salvaschermo da Pixabay. *Sostieni HA Panel* rimanda a GitHub Sponsors e Buy Me a Coffee (facoltativo).

</details>
<!-- /help:view -->

<!-- help:dashboard -->
<details><summary>Plancia</summary>
<a id="dashboard"></a>

![Plancia](../images/wiki/help/style.it.svg)

Plancia e vista iniziale definiscono cosa mostra il display; tema e chiaro/scuro definiscono i colori, come in HA.

| Impostazione | Effetto |
|---|---|
| **Pop-up** | come si aprono le schede in pop-up: centrato o foglio dal basso, dimensione, angoli, sfocatura, oscuramento, colore (scheda, tema o fisso), *Dietro* oscurato e sfocato, *Chiudi* toccando fuori e dopo un tempo (predefinito 60 s). Per scheda in YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Pagine precaricate** | quante viste vengono preparate in background (*Automatico* si adatta alla memoria del dispositivo) |
| **Suono al tocco** | clic a ogni tocco |
| **Area di tocco più ampia** | un tocco appena accanto a un elemento piccolo (chip, badge, pulsante) lo colpisce comunque: *Normale* 48 dp, *Grande* 64 dp, *Spento* |
| **Schede iframe** | *Spento*, *Rete domestica* (predefinito) o *Tutti gli indirizzi*; una vista web gira solo finché la scheda è visibile |
| **Mostra le schede non supportate via web** | le schede `custom:` che HA Panel non sa disegnare compaiono nel vero frontend di HA; costa memoria e tempo, solo su display potenti |

</details>
<!-- /help:dashboard -->

<!-- help:gestures -->
<details><summary>Gesti e tasti</summary>
<a id="gestures"></a>

![Area Gesti e tasti](../images/wiki/gestures-setup.it.jpg)

I gesti si fanno sullo schermo: tocco, pressione lunga, scorrimento, dal bordo, con 1–3 dita. I tasti sono quelli della cornice e l’ingresso di commutazione (SW). L’ingresso non commuta da sé un relè: assegnarlo qui, p. es. *Commuta entità* con il relè 1.

**Un elenco per dashboard e salvaschermo:** ogni gesto ha *Vale in* Dashboard, Salvaschermo o Entrambi e può avviare ovunque le stesse azioni. Nella dashboard un dito è l’uso normale; lì i gesti richiedono 2 o 3 dita, il bordo o una sequenza. Nel salvaschermo il tocco singolo lo termina; lì i gesti sono uno scorrimento singolo (da 1 a 3 dita) e il doppio tocco, più le azioni *Foto successiva/precedente*, *Pausa/riprendi presentazione* e *Alla dashboard*. L’interruttore *Gesti nel salvaschermo* li disattiva tutti. Tasti: una riga per tasto, **Modifica** assegna pressione breve, doppia, tripla e lunga. I gesti del salvaschermo richiedono l’app 3.4.8 o successiva.

Ogni assegnazione avvia un’azione: funzione dell’app (salvaschermo, schermo spento, modalità, utente, avvia timer, impostazioni …), aprire vista o plancia, aprire o commutare entità, script. *Solo evento a HA (automazione)* segnala soltanto, decide un’automazione. I tasti segnalano sempre il loro evento, anche se assegnati.

Il riavvio di emergenza (toccare 5×, poi scorrere in basso) è preimpostato e riavvia l’app se si blocca.

</details>
<!-- /help:gestures -->

<a id="local-settings-access"></a>
<details>
<summary>Impostazioni sul display (blocco, PIN)</summary>

*Sistema › Accesso ed entità › Impostazioni sul display* decide quando le impostazioni si possono aprire a parete:

| Opzione | Connesso a HA | Senza connessione |
|---|---|---|
| Sempre (predefinito) | aperto | aperto |
| Sempre, con PIN | dopo il PIN | dopo il PIN |
| Solo senza connessione | bloccato | aperto |
| Solo senza connessione, con PIN | bloccato | dopo il PIN |
| Mai | bloccato | bloccato |

Vale per ogni accesso (scorrimento, ingranaggio, gesti, tasti) e per le impostazioni di Android. L’opzione è salvata sul display e vale anche senza Home Assistant. Finché è bloccato, le altre app che passano in primo piano vengono richiuse. Il PIN (da 4 a 8 cifre) si imposta nella stessa scheda; il display salva solo un hash con sale.

</details>

<details>
<summary>Riavviare il display</summary>

Pagina impostazioni del display › *Sistema › Manutenzione e avanzate › Riavvia display*, o l’azione di gesto/tasto *Riavvia display*. Passa per adb locale sul display, quindi anche senza connessione a Home Assistant. **La prima volta:** Android chiede *«Consentire il debug USB?»*: spunta *Consenti sempre da questo computer* e tocca *Consenti* una volta. *Riavvia app* riavvia solo HA Panel.

</details>

<details>
<summary>Zoom, scorrimento, pulsante indietro, animazioni</summary>

- **Zoom** è un fattore sulla densità di sistema di Android (100 % = sistema). Cambia il numero di colonne delle viste a sezioni come una finestra del browser più stretta. X2 e X2i arrivano al 170 %.
- **Scorrere tra le viste**: la pagina segue il dito; rilasciare dopo il 18 % della larghezza o con un gesto rapido. Una tacca in alto mostra la vista di destinazione.
- **Pulsante indietro nelle sottoviste**: senza barra del titolo le sottoviste hanno un pulsante indietro rotondo. Disattivarlo se la plancia ha i propri (Bubble Card, navigazione M3); **Per sottovista › Modifica** lo imposta per pagina.
- **Animazioni**: `@keyframes` di card_mod, `spin` di button-card, GIF/WebP animati. Disattivate risparmiano energia sui display deboli; durante il salvaschermo e a schermo spento sono comunque in pausa.

</details>

<details>
<summary>Sezioni della pagina impostazioni sul display</summary>

| Sezione | Contenuto |
|---|---|
| Controlli locali (in alto) | vista propria: termostato, commutare relè, timer locali – funziona senza HA |
| Dashboard e aspetto | *Aspetto*: chiaro/scuro, tema, modalità notte, zoom, barra del titolo · *Utilizzo*: suono al tocco, volume, area di tocco, animazioni, pulsante indietro |
| Schermo | *Senza tocco*: spegnimento automatico, spento dopo · *Risveglio e mantenere attivo*: tocco, prossimità · *Luminosità* |
| Salvaschermo | mostra il salvaschermo ora |
| Utenti e modalità | scegliere modalità e utente (se configurati) |
| Attività live e badge | notifiche aperte, silenzia, suono, posizione, direzioni di scorrimento, barra luminosa, badge live |
| Gesti e tasti | registrare e assegnare gesti, assegnazione tasti |
| Sistema | connessione e info, aggiornamento, lingua, manutenzione (riconnetti, riavvii, cache), avanzate (Android, adb, registro) |

Stesse sezioni e nomi di HA Panel in Home Assistant. I display larghi mostrano l’elenco a sinistra e la sezione a destra, quelli piccoli prima l’elenco.

</details>

<a id="local-controls"></a>
<details>
<summary>Controlli locali (termostato, relè, timer)</summary>

Vista propria per tutto ciò che funziona sul display senza Home Assistant: **termostato** (se attivato in HA), **relè** liberi da commutare (nome e icona dall’interruttore in HA; nascondere in *Hardware e presenza › Relè e ingressi › Nei controlli locali*; il relè del termostato appare come *Riscaldamento*) e **timer** locali (+1 min, Stop, avvio rapido 1–30 min). Si apre dalla prima riga delle impostazioni, con l’azione gesto/tasto *Apri controlli locali*, con il percorso `/<dashboard>/__local` o da sola dopo circa 2 minuti senza HA se *Hardware e presenza › Controlli locali › Se HA non risponde* è su *Mostra controlli locali* (con o senza termostato; *Accendi lo schermo*, spento di default, lo accende subito). È anche un passo dell’assistente *Impostazioni di base del display*. L’ingranaggio e *Programma* seguono il blocco di *Impostazioni sul display*.

</details>

<a id="camera-live-view-webrtc"></a>
<details>
<summary>Immagine live della telecamera (WebRTC)</summary>

Per impostazione predefinita le telecamere usano HLS: funziona su ogni display e rete, ma l'immagine è in ritardo di 2–3 secondi. Con **WebRTC** è praticamente live (app 3.4.12b3 e successive).

- Si attiva per display in *Hardware e presenza › Immagine live della telecamera (WebRTC)*, nell'app in *Impostazioni › Hardware*, con l'entità interruttore *Immagine live della telecamera (WebRTC)* o nell'assistente *Impostazioni di base del display* (passo *Telecamere*). Disattivato di fabbrica.
- All'attivazione il display scarica una volta un modulo verificato dalla release GitHub (7–12 MB, controllato con il checksum integrato nell'app). *Scarica ora* lo prende subito, altrimenti arriva al primo utilizzo.
- Poi apri una telecamera a schermo intero, tocca la pillola di connessione in alto a sinistra e scegli *WebRTC* (o *modalità compatibilità WebRTC* se l'immagine è distorta). La scelta vale per telecamera e display. HLS resta il predefinito e, se WebRTC non funziona, si torna a HLS.
- Disattivarlo elimina il modulo; *Elimina* libera lo spazio senza disattivare WebRTC (si riscarica quando serve). Entrambi hanno pieno effetto dopo il prossimo riavvio dell'app.
- Le telecamere che offrono solo WebRTC (ad es. alcuni campanelli) ne hanno bisogno. Usa circa 50–100 MB di memoria in più mentre è attiva un'immagine WebRTC; niente citofono.

</details>

<details>
<summary>Eventi dei gesti e un esempio</summary>

| Entità evento | Tipi di evento |
|---|---|
| *Scorrimento* | `from_left`, `from_right`, `from_top`, `from_bottom` (un dito dal bordo), `left_2` … `down_3` (2–3 dita) |
| *Tocco* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 dita) |
| *Gesto* | gesti propri registrati, per nome |
| *Tasto n*, *Tasto di accensione*, *Ingresso n pressione* | `short`, `double`, `triple`, `long` |

Uno scorrimento a un dito che parte dal centro dello schermo è un normale scroll e non viene segnalato. I pannelli il cui touchscreen riconosce un solo dito (p. es. NSPanel Pro) hanno solo gli scorrimenti dal bordo.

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
