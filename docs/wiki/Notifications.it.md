# Notifiche, attività live e badge live

Invia messaggi, barre di avanzamento, conti alla rovescia e schede a un display, come all'app Companion di Home Assistant.

![Un'attività live scivola via e resta come badge pulsante nella riga dei badge della vista](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

**In questa pagina:** [Avvio rapido](#quick-start) · [Blueprint](#blueprint) · [Tocco e pressione](#tap-and-hold) ·
[Attività live](#live-activities) · [Badge live](#live-badges) · [Schede](#cards) · [Tutti i campi](#all-fields) ·
[Sul display](#on-the-display) · [Impostazioni](#settings)

<a id="quick-start"></a>
## Avvio rapido

1. Ogni display ha l’azione `notify.hapanel_<display>` (formato Companion App). Per più display o aree usa `hapanel.notify`.
2. Inviare un primo messaggio:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Porta d’ingresso
     message: Hanno suonato
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Inviarla di nuovo con lo stesso `tag` la aggiorna; `message: clear_notification` (con il `tag`) la rimuove.
4. Senza YAML: crea uno script dal [blueprint](#blueprint).

> [!TIP]
> Le automazioni per `notify.mobile_app_*` funzionano con poche o nessuna modifica.

### Casi tipici

| Se … | allora … |
|---|---|
| la lavatrice è in funzione | attività live con `progress` dal suo sensore, `badge_text: auto` mostra il tempo rimanente nel badge |
| suonano | `popup: true` + `card` (telecamera) apre subito un pop-up |
| il tocco deve mostrare un termostato invece di Altre info | `entity_id: climate.soggiorno` + `card: thermostat` |
| l’attività non deve coprire la dashboard | `badge: true`: appare come badge live |
| è finita | `end_when` la termina da sola, oppure `message: clear_notification` con lo stesso `tag` |
| nessuno è nella stanza | le attività live aspettano invisibili ([Presenza](Presence.md)) |
| vuoi silenzio | tieni premuta una notifica › silenzia (questa, tutte o per un po’) |

<a id="blueprint"></a>
## Blueprint: notifiche senza YAML

L’integrazione installa da sola il blueprint di script **HA Panel – Mitteilung, Live-Aktivität oder Karte**
(*Impostazioni › Automazioni e scenari › Blueprint*). Crea uno script: eseguirlo invia, rieseguirlo aggiorna,
con *Beenden* attivo la notifica sparisce. I campi di testo accettano modelli, es. `{{ states('sensor.lavatrice_resto') }}`.

1. Aprire i blueprint: [Apri in Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Scegli il blueprint e tocca **Crea script**.

| Sezione | Campi | Diventa |
|---|---|---|
| Ziel (destinazione) | display o aree, *Kennung* | destinazione, `tag` |
| Inhalt (contenuto) | titolo, testo, icona, colore, importanza, resta, sparisce dopo, immagine, suono | `title`, `message`, `notification_icon`, `color`, `importance`, `sticky`, `timeout`, `image`, `sound` |
| Live-Aktivität | come attività live, avanzamento da entità, conto alla rovescia fino a, visualizzazione (barra/badge), termina da sola allo stato, testo nel badge | `live_update`, `progress`, `chronometer`/`when`, `badge`, `end_when`, `badge_text` |
| Tippen und Halten (tocco e pressione) | entità, tipo di scheda, scheda, dimensione, mostra subito la scheda, azione al tocco, azione alla pressione | `entity_id`, `card`, `card_size`, `popup`, `tap_action`, `hold_action` |

La sezione *Tasten und Hervorhebung* (pulsanti ed evidenziazione) aggiunge pulsanti timer per un nome di timer, `actions` proprie, il bordo luminoso e un suono ripetuto.

> [!TIP]
> Blueprint mancante (es. eliminato)? Riavvia Home Assistant o [importalo qui](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

**Campanello e domanda:** arrivano due blueprint di automazione (stesso posto, *Crea automazione*):
**HA Panel – Türklingel auf den Displays** sveglia i display e mostra la telecamera della porta con *Öffnen* (esegue il
tuo script) e *Fertig*; **HA Panel – Frage an die Displays** fa una domanda con fino a tre risposte, ognuna esegue il
proprio script. La prima risposta su un display la chiude ovunque.

<a id="tap-and-hold"></a>
## Cosa aprono tocco e pressione

Una regola per banner, attività live e badge live: **prima `tap_action` / `hold_action`, poi la `card`, poi
l’`entity_id`** (Altre info).

| Dove | Tocco | Pressione |
|---|---|---|
| Banner | `tap_action`, altrimenti `card`, altrimenti la vista con `entity_id` | `hold_action`, altrimenti il menu silenzia |
| Attività live (grande) | `tap_action`, altrimenti `card`, altrimenti Altre info di `entity_id` | `hold_action`, altrimenti il menu silenzia |
| Badge live (*Tocco su un badge: attività*, predefinito) | espande l’attività | `card`, altrimenti Altre info di `entity_id` |
| Badge live (*Tocco su un badge: entità*) | `card`, altrimenti Altre info di `entity_id` | espande l’attività |
| Badge live nello screensaver | come il badge; *Tocco nello screensaver* decide se resta | – |

Una scheda senza `entity_id` funziona anche (app 3.4.5+); prima, tenere premuto un badge apriva solo Altre info.
Lettori multimediali ed entità meteo: vedi *Tocco su media/meteo* in [Badge live](#live-badges).

<a id="live-activities"></a>
## Attività live

```yaml
action: notify.hapanel_kitchen
data:
  title: Lavatrice
  message: ancora 40 min
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
    end_when: {entity_id: sensor.washer_state, state: [off, idle]}
```

- **Avanzamento:** `progress` / `progress_max`. **Conto alla rovescia:** `chronometer: true` + `when` (timestamp, o secondi con `when_relative: true`).
- **Aggiornare:** inviare di nuovo con lo stesso `tag`. **Terminare:** `end_when` la termina da sola appena l’entità raggiunge
  uno degli stati o non esiste più – anche dopo un riavvio di Home Assistant (integrazione 3.1.4+); altrimenti
  `message: clear_notification`. Senza `timeout` né `end_when`, un’attività termina 8 ore dopo l’ultimo aggiornamento.
- **Barra o badge:** `badge: true` la mostra subito come badge (senza barra), `badge: false` sempre come barra;
  omesso = impostazione del display *Mostra attività live*.
- A tutti i display: `hapanel.notify` con tutti i display o aree; ogni display decide come mostrarla
  (modalità badge, screensaver, [presenza](Presence.md)).

<a id="voice-timers"></a>

### Timer vocali e timer da automazioni

- I **timer vocali** (*«Imposta un timer pizza di 5 minuti»*, app 3.4.6+) appaiono da soli come attività live sul display a cui hai parlato – senza automazione. Pausa, tempo in più e annullamento arrivano direttamente. Seguono le stesse impostazioni (barra o badge, screensaver, presenza).
- **Alla fine di un timer vocale** l’integrazione invia una notifica live al display su cui è stato impostato – solo informazione, senza pulsanti: un timer scaduto è finito (si prolunga mentre è in corso). Toccarla o scorrerla la conferma; sparisce allora su tutti i display e `mobile_app_notification_cleared` arriva una volta con `tag: timer_<ultimi 8 caratteri dell’ID>` – ad es. per fermare uno script che suona su HomePod o TV. Impostazioni: *Timer e attività live › Timer › Notifica a fine timer* (attiva), *Suono a fine timer*, *Squillo* e *Bordo luminoso a fine timer* (spento). Se una tua automazione segnala anche i timer scaduti, escludi lì il display del timer, altrimenti compare due volte.
- **Modificare un timer vocale in corso** (app 3.4.6+, integrazione 3.2.7+): tocca la sua attività live (barra, badge aperto o salvaschermo) per *+5 min*, *Tempo rimanente …* (cursore, imposta il tempo rimanente), *Pausa*/*Riprendi* e *Ferma*. Questi pulsanti modificano il timer stesso; l’evento `mobile_app_notification_action` arriva come sempre con `tag: voice_timer:<id>`. *Pausa*/*Riprendi* dall’app 3.4.7, integrazione 3.2.8 (anche per i timer replicati da altri display).
- **Suono a fine timer:** *Timer e attività live › Timer › Suono a fine timer* – *Spento*, *Suono di sistema*, *Sveglia* o uno dei suoni della parola di attivazione – tre volte o fino alla conferma. Con l’icona occhio anche come entità di selezione del dispositivo, ad es. per spegnerlo con un’automazione quando non c’è nessuno. I timer suonano anche con le notifiche silenziate (*Do not disturb*, *Sleep*); per zittirli in una modalità imposta il suono su *Spento* in quella modalità (integrazione 3.2.8, app 3.4.7, vedi [Modalità](Modes.it.md)).
- Gli **helper timer** (`timer.*`) avviati da automazioni o script non appaiono da soli. Per loro invia un’attività live con un tuo `tag` (conto alla rovescia con `chronometer: true` + `when`), a uno o più display.
- Non inviare in più un’attività live per un timer vocale – apparirebbe due volte.
- Un timer vocale impostato su un altro satellite (es. un altoparlante in un’altra stanza) non appare sul pannello.

<a id="timers"></a>

### Timer senza voce, su altri display e da automazioni

Integrazione 3.2.7+, app 3.4.6+. Tutte le impostazioni dei timer sono nell'area *Timer e attività live*, scheda *Timer* (prima: *Voce › Visualizzazione*).

- **Una lista timer per display (integrazione 3.2.8b3+, app 3.4.7b5+, Home Assistant 2026.12+):** ogni display ha una lista timer (`timer_list.<display>_timer`; in modalità ESPHome quella del dispositivo ESPHome). È il punto centrale per tutti i timer: voce, automazioni e script (`timer_list.create_timer` con la lista del display, oppure `hapanel.start_timer`), gesto, tasto e pagina impostazioni creano lì i loro timer, e HA Panel li mostra secondo le impostazioni di questa scheda. Così i timer avviati sul display compaiono anche nelle schede timer e sul telefono. Come i timer ESPHome restano nella memoria di Home Assistant (persi al riavvio). Solo senza lista o senza connessione l'app avvia un timer locale.
- **Tocco sul timer** (per display): *Mostra pulsanti* (predefinito: *+5 min*, *Tempo rimanente …*, *Pausa*/*Riprendi*, *Stop*), *Scheda come pop-up* (`timer-list`, `custom:m3-timer-card` o un'altra scheda della dashboard con una lista timer – impostazioni dalla prima scheda di questo tipo), *Apri pagina* o *Più info* (la lista timer).
- **Avviare senza voce:** funzione gesto o tasto *Avvia timer* (*Gesti e tasti*), oppure *Avvia timer* nella pagina impostazioni del display. Un cursore sceglie la durata.
- **I timer locali funzionano nell'app:** anche senza connessione a Home Assistant, sopravvivono a un riavvio dell'app e appaiono esattamente come i timer vocali: attività live con *+5 min*, *Tempo rimanente …*, *Pausa*/*Riprendi* e *Stop*. L'avviso di fine segue le impostazioni timer del display (avviso, suono, squillo, bordo luminoso).
- **Mostra i timer degli altri display:** con questa opzione un display mostra anche i timer attivi su altri display: stessa attività live, stessi pulsanti e sotto il nome del display. I pulsanti modificano il timer dove è attivo. Alla fine ogni display mostra l'avviso con le proprie impostazioni; confermarlo su un display lo rimuove ovunque.
- **Da automazioni e script:** l'azione `hapanel.start_timer` (*Avvia timer*) con display o aree, `duration` e `name` facoltativo avvia lo stesso timer locale. Dall'integrazione 3.2.8b3 finisce nella lista timer del display (vedi sopra).
- **Evento `hapanel_timer_finished`:** scatta quando finisce un timer di un display (locale o vocale) con `device_id`, `display`, `timer_name`, `duration` (s), `source` (`local` o `voice`), `timer_id` e `tag` (tag dell'avviso di fine, per `clear_notification`).
- **Blueprint *HA Panel – Timer*:** entrambe le parti sono facoltative. *Avvia timer*: un trigger qualsiasi (pulsante, telecomando Zigbee, orario) avvia un timer sui display scelti. *Timer terminato*: le tue azioni (ad es. suono sugli altoparlanti), facoltativamente solo per certi display o tipi di timer, poi rimozione dell'avviso di fine dopo alcuni secondi.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Badge live

![Badge live](../images/wiki/help/badges.it.svg)

Le attività live, come il bucato o la riproduzione, appaiono come barre luminose sul bordo. Scorrendole via diventano badge nella riga dei badge della vista.

Il posizionamento stabilisce dove appaiono i badge live tra quelli esistenti: prima, al centro o dopo. Scegli tutte le viste o solo quelle selezionate. Se attivo, viene creata una riga di badge nelle viste che non ne hanno, nascosta quando non c'è attività live.

<!-- /help:live-badges -->

- **Scorrere in su, a destra o del tutto a sinistra** trasforma un’attività in badge (mezzo scorrimento a sinistra mostra
  ancora *silenzia* ed *elimina*). Se la vista non ha badge, appare una fila solo per i badge live.
- Il bordo pulsa piano nel `color` della notifica. Gli aggiornamenti con lo stesso `tag` cambiano il badge;
  `clear_notification` lo rimuove.
- **Testo nel badge** (`badge_text`, app 3.4.5+):

  | `badge_text` | Il badge mostra | Esempio |
  |---|---|---|
  | non impostato | icona, titolo e avanzamento | icona, «Lavatrice · 60 %» |
  | `auto` | solo il valore: tempo rimanente, altrimenti avanzamento, altrimenti solo l’icona | icona, «42 min» / «1:05 h» / «60 %» |
  | `""` (vuoto) | solo l’icona | icona |
  | qualsiasi testo | quel testo | icona, «180 °C» |

- **Media e meteo:** se `entity_id` è un lettore o un’entità meteo, `card` (con `popup`) o `clickAction` decidono cosa
  apre il tocco; senza, Altre info. *Tocco su media* e *Tocco su meteo* (*Screensaver* › *Riproduzione* / *Meteo*:
  scheda come pop-up, pagina o Altre info) valgono solo nello screensaver.

Per display in Home Assistant (barra laterale *HA Panel* › display › **Badge live**):

| Impostazione | Opzioni |
|---|---|
| Mostra attività live | **come barra** (predefinito: grande in alto, lo scorrimento la trasforma in badge) / **come badge** (subito come badge, sparisce a fine attività) |
| Nello screensaver | attivo (predefinito) / disattivo – le attività in corso appaiono come badge in alto nello screensaver |
| Tocco nello screensaver | **lo screensaver resta** (dettagli sopra) / **chiudi screensaver** (poi dettagli sulla dashboard) |
| Una riga (screensaver) | disattivo (predefinito) / attivo – tutti i badge su una riga; se non ci stanno col testo, solo icone (app 3.4.5+) |
| Icona modalità | icona della modalità attiva (es. Non disturbare) a sinistra nella fila badge dello screensaver |
| Fila badge | viste, fila su viste senza badge, posizione (sinistra / centro / destra) |
| Tocco su un badge | **attività** (predefinito: tocco espande, pressione apre scheda/entità) / **entità** (invertito) |

In *Screensaver › Riproduzione › Vista «In riproduzione»* scegli dove stanno i badge live mentre suona musica:
**bordo superiore** (predefinito), **bordo inferiore** o **sotto orologio e meteo**; orologio, meteo e copertina fanno spazio (app 3.4.5+).
Con la [presenza](Presence.md) un display può nascondere attività e badge finché non c’è nessuno.

<a id="cards"></a>
## Schede nelle notifiche

`card` accetta una scheda come nella dashboard, un elenco di schede (in pila) o – app 3.4.5+ – **solo il tipo di
scheda**. Una scheda senza `entity` riceve l’`entity_id` della notifica; così l’entità si apre come scheda
termostato invece di Altre info:

```yaml
data:
  tag: heating
  entity_id: climate.living_room
  card: thermostat          # oppure custom:mushroom-climate-card, tile, …
```

Scheda completa con telecamera che si apre subito:

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Porta d’ingresso
  message: C’è qualcuno alla porta
  data:
    tag: door
    importance: high
    popup: true             # si apre all’arrivo; con timeout si chiude insieme alla notifica
    card_size: wide         # normal (predefinito), wide, fullscreen
    card:
      type: picture-entity
      entity: camera.front_door
```

<a id="all-fields"></a>
<details>
<summary>Tutti i campi <code>data</code></summary>

| Campo | Effetto |
|---|---|
| `tag` | sostituisce una notifica con lo stesso tag; serve per `clear_notification` e gli aggiornamenti live |
| `notification_icon`, `color` | icona e colore del banner |
| `image` | immagine nel banner (percorso HA o URL) |
| `actions` | pulsanti (`action`, `title`, `uri`); premere lancia `mobile_app_notification_action` come la Companion App |
| `actions` → `behavior: duration` | il pulsante apre prima una piccola scheda con un cursore della durata; l’evento contiene poi anche `duration` (secondi) (app 3.4.6+) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | pulsanti timer: nuovo timer chiamato `timer_name` sul `timer_list` del display (durata da `duration` del pulsante o dal cursore) / solo conferma; la notifica scompare su tutti i display con lo stesso `tag`, l’evento arriva come sempre. `timer_entity` opzionale sceglie il `timer_list` (integrazione 3.2.7+) |
| `actions_visible` | `true` mostra subito i pulsanti invece che tenendo premuto |
| `edge_glow` | `true` o un colore: il bordo dello schermo pulsa finché la notifica è aperta (non richiusa) |
| `sound_repeat` | suona _n_ volte (ogni 3 s) finché la notifica è aperta |
| `sticky`, `timeout` | resta finché non scorri via / sparisce dopo _n_ secondi |
| `importance` / `priority` | `high` suona anche con suono su *solo importanti* |
| `sound` | `true` / `false` per notifica |
| `sound` | anche un nome: `alarm` (sveglia, circa 3 s) o `blip` / `chime` / `computer` / `robot` / `click` (suoni della parola di attivazione; app 3.4.6+) |
| `live_update`, `progress`, `progress_max` | attività live con barra di avanzamento |
| `chronometer`, `when`, `when_relative` | attività live con conto alla rovescia |
| `badge` | `true` = subito come badge, `false` = sempre come barra; omesso = impostazione del display |
| `badge_text` | testo nel badge: `auto` = solo il valore (tempo rimanente, altrimenti %), `""` = solo icona, altrimenti questo testo; omesso = titolo e avanzamento (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.lavatrice, state: [off, idle]}` termina l’attività a uno di questi stati o se l’entità manca, anche dopo un riavvio (integrazione 3.1.4+) |
| `tap_action`, `hold_action` | come nella dashboard: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; oppure `clickAction` / `longClickAction` come testo (percorso, `entityId:<id>`, `#pop-up`) |
| `entity_id` (o `clickAction: entityId:<id>`) | entità per tocco/pressione: Altre info, o inserita nella `card` |
| `card` | scheda, elenco di schede o solo il tipo di scheda (app 3.4.5+); vedi [Schede](#cards) |
| `card_size` | dimensione del pop-up: `normal` (predefinito), `wide`, `fullscreen` |
| `popup` | `true` apre il pop-up della scheda all’arrivo della notifica – con `timeout` si chiude insieme ad essa (app 3.3.2b2+) |

Messaggi speciali: `clear_notification` (con `data.tag`), `command_screen_on`, `command_screen_off`.
Scorrere via una notifica lancia `mobile_app_notification_cleared`.
Finché un display è offline, HA conserva le notifiche e le consegna alla riconnessione.

`hapanel.notify` accetta display (`device_id`) o aree (`area_id`) e gli stessi `message`, `title` e `data` di
`notify.hapanel_*`.

</details>

<a id="on-the-display"></a>
<details>
<summary>Sul display: pila, scorrere, silenziare</summary>

- I banner compaiono in alto con il tuo tema. Più notifiche aperte **si impilano come su iOS**; tocca la pila per aprirla
  (numero, *meno*, *cancella tutto*).
- Le attività nascoste diventano badge live. Con i badge disattivi si accende una **barra luminosa**
  sul bordo superiore (impulso, bagliore, linea o niente); toccala o scorri in basso per rivederle.
- **Mezzo scorrimento a sinistra** per *silenzia* ed *elimina*. Notifiche normali: tutto a sinistra
  elimina, su/giù/destra nasconde soltanto. Attività live: su, destra o tutto a sinistra le
  riducono a badge.
- **Tieni premuta** una notifica (senza `hold_action`) per silenziare: questa, tutte le attive, o tutte per 15 min,
  1 h, 4 h o fino alle 7. Silenziato = niente banner, niente suono, niente riattivazione.

</details>

<a id="settings"></a>
<details>
<summary>Impostazioni</summary>

Sul display: pagina impostazioni › **Notifiche** (posizione alto/centro/basso, distanza dal bordo, direzioni di
scorrimento, suono spento/importanti/sempre, all'arrivo di una notifica (niente/salvaschermo/pannello, quelle importanti
riattivano sempre), tempo a schermo, stile della barra luminosa, suono di prova, badge live sì/no, tutte
le viste o vista iniziale, posizione).
In HA: interruttore *Silenzia notifiche*, sensore *Notifiche* (numero di notifiche aperte).

</details>
