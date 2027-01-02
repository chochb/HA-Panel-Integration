# Notifiche, timer e attività live

Inviare messaggi, barre di avanzamento, conti alla rovescia e schede a un display, come all’app Companion di Home Assistant. I timer da voce, gesto o automazione compaiono allo stesso modo.

![Attività live sul display](../images/wiki/a/a-live.webp)

1. **Attività live** con avanzamento, p. es. la lavatrice; lo stesso `tag` la aggiorna.
2. **Notifica** con l’ora; scorrendo la si scarta.
3. **Bordo luminoso** in alto, p. es. quando finisce un timer.

![Un’attività live viene scorsa via e continua come badge pulsante](../images/wiki/live-badges.it.svg)

<a id="quick-start"></a>

## Configurazione

![Area Attività live e badge in HA Panel](../images/wiki/badges-setup.it.jpg)

1. **HA Panel** › display › area **Attività live e badge**.
2. **Attività live**: barra o badge, tocco, solo con presenza.
3. **Badge nella plancia**: su quali viste e dove nella barra.
4. **Notifiche da Home Assistant**: modelli pronti per notifica, campanello e domanda, senza YAML ([blueprint](#blueprint)).

Il primo messaggio in YAML usa l’azione `notify.hapanel_<display>` (più display o aree: `hapanel.notify`):

```yaml
action: notify.hapanel_cucina
data:
  title: Porta d’ingresso
  message: Hanno suonato
  data:
    tag: campanello
    notification_icon: mdi:doorbell
```

Inviare di nuovo con lo stesso `tag` = aggiornare; `message: clear_notification` (con il `tag`) la rimuove. I timer hanno un’area propria, vedi [Timer](#timers).

Le automazioni scritte per `notify.mobile_app_*` funzionano con poche o nessuna modifica.

## Casi tipici

| Voglio … | Come |
|---|---|
| il tempo residuo della lavatrice | attività live con `progress`, `badge_text: auto` |
| subito la telecamera della porta quando suonano | `popup: true` + `card` (telecamera), o blueprint *Türklingel* |
| una scheda termostato al tocco invece di Più informazioni | `entity_id: climate.soggiorno` + `card: thermostat` |
| che l’attività non copra la plancia | `badge: true` (badge live) |
| che finisca da sola | `end_when` con gli stati finali |
| un timer da cucina senza voce | gesto/tasto *Avvia timer*, o `hapanel.start_timer` |
| una vista o la telecamera della porta quando suonano | `hapanel.navigate` o `hapanel.show_camera`, vedi [sotto](#navigate-camera) |
| silenzio per un po’ | tenere premuta una notifica › silenzia, o una [modalità](Modes.md) |

## Nel dettaglio

<details><summary>Mostrare una vista o una telecamera da un’automazione</summary>
<a id="navigate-camera"></a>

Due azioni (integrazione 3.2.9, app 3.4.8) per display o aree. Entrambe accendono lo schermo.

```yaml
# apri una vista, dopo 2 minuti torna dove era il display
action: hapanel.navigate
data:
  device_id: <display>
  path: /dashboard-home/sicurezza   # o solo "sicurezza" per una vista della dashboard del display
  return_after: "00:02:00"

# telecamera dal vivo a schermo intero sopra la vista attuale
action: hapanel.show_camera
data:
  area_id: ingresso
  entity_id: camera.campanello
  duration: "00:02:00"   # facoltativo, senza l’immagine resta fino al tocco
  tag: porta              # facoltativo
```

`show_camera` lascia la dashboard com’è sotto. Toccare l’immagine la chiude. Una nuova chiamata sostituisce l’immagine; `notify` con messaggio `clear_notification` e lo stesso `tag` la chiude, ad es. quando la porta è stata aperta. L’immagine arriva via HLS come nelle schede telecamera, quindi qualche secondo dietro il live.

</details>

<details><summary>Blueprint: senza YAML</summary>
<a id="blueprint"></a>

L’integrazione installa da sé questi blueprint (*Impostazioni › Automazioni e scene › Blueprint*, [apri](https://my.home-assistant.io/redirect/blueprints/)):

| Blueprint | Crea | Fa |
|---|---|---|
| **HA Panel – Mitteilung, Live-Aktivität oder Karte** | script | messaggio, attività live o scheda; rieseguire = aggiornare, con *Beenden* = rimuovere |
| **HA Panel – Türklingel auf den Displays** | automazione | riattiva i display, mostra la telecamera della porta con *Öffnen* e *Fertig* |
| **HA Panel – Frage an die Displays** | automazione | domanda con fino a tre risposte, ognuna esegue uno script |
| **HA Panel – Timer** | automazione | avvia timer (pulsante, telecomando, orario) e/o reagisce ai timer scaduti |

In **HA Panel** ogni modello compare anche dove serve: area **Attività live e badge**, scheda **Notifiche da Home Assistant** (notifica, campanello, domanda), e area **Timer**, scheda *Avviare timer* (riga *Da automazioni*). La riga indica se è già in uso; *Apri* porta ai blueprint in Home Assistant, *Mostra* elenca le automazioni o gli script che lo usano già.

I campi di testo accettano template, p. es. `{{ states('sensor.lavatrice_residuo') }}`. Manca il blueprint? Riavviare Home Assistant o [importarlo](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

</details>

<details><summary>Attività live</summary>
<a id="live-activities"></a>

```yaml
action: notify.hapanel_cucina
data:
  title: Lavatrice
  message: ancora 40 min
  data:
    tag: lavatrice
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.lavatrice
    end_when: {entity_id: sensor.lavatrice_stato, state: [off, idle]}
```

| Campo | Effetto |
|---|---|
| `progress` / `progress_max` | barra di avanzamento |
| `chronometer: true` + `when` | conto alla rovescia (istante, o secondi con `when_relative: true`) |
| `end_when` | finisce da sola a uno degli stati o quando l’entità sparisce, anche dopo un riavvio |
| `badge` | `true` = subito badge live, `false` = sempre barra, omesso = impostazione del display |
| `badge_text` | `auto` = solo il valore (tempo residuo, altrimenti %), `""` = solo icona, altrimenti il testo |

Senza `timeout` né `end_when`, un’attività live finisce 8 ore dopo l’ultimo aggiornamento. Inviata a più display, ognuno decide come mostrarla (badge, salvaschermo, [presenza](Presence.md)).

</details>

<details><summary>Timer</summary>
<a id="voice-timers"></a>
<a id="timers"></a>

Ogni display ha una lista di timer (`timer_list.<display>_timers`, Home Assistant 2026.12+). Tutti i timer finiscono lì: voce (*«Imposta un timer pizza di 5 minuti»*), gesto o tasto *Avvia timer*, la pagina impostazioni del display, `timer_list.create_timer` e `hapanel.start_timer`. Compaiono anche nelle schede timer e sui telefoni. Senza lista o connessione, l’app esegue un timer locale.

![Area Timer in HA Panel](../images/wiki/timer-setup.it.jpg)

1. **HA Panel** › display › area **Timer**.
2. **Avviare timer**: con la voce, un gesto, un tasto o da automazioni.
3. **Quali timer**: timer di altri display e servizi, come compaiono, tocco sul timer.
4. **Alla fine**: messaggio e bordo luminoso, suoneria, durata e volume, suonare solo con presenza.

Le impostazioni nel dettaglio:

| Impostazione | Effetto |
|---|---|
| Tocco sul timer | *Mostra pulsanti* (+5 min, tempo residuo, pausa/riprendi, stop), *Scheda come pop-up*, *Apri pagina* o *Più informazioni* |
| Timer di altri display | stessa attività live con il nome del display; i pulsanti agiscono dove gira il timer |
| Timer di altri servizi | timer che non provengono da HA Panel, ad es. aiutanti timer, timer Google Home o Alexa, fine programma di elettrodomestici; vedi [sotto](#timers-of-other-services) |
| Messaggio sul display | messaggio di fine sul display; confermarlo lo rimuove ovunque; Bordo luminoso: il bordo dello schermo pulsa |
| Suona su | *Da nessuna parte* (solo il messaggio, ad es. se un'automazione gestisce il suono), *Display*, *Altoparlante* (il display resta muto; se l'altoparlante non è raggiungibile suona il display) o *Entrambi*. Con *Altoparlante* ed *Entrambi* segue sotto l'**altoparlante** (proposto dallo screensaver musica). Impostabile per [modalità](Modes.md) (ad es. *Sonno*: *Da nessuna parte*); di serie i timer suonano in ogni modalità |
| Suoneria | un solo suono per display e altoparlante: suono di sistema, sveglia, i suoni dell'assistente vocale, le suonerie **Oxygen … Argon** (Android) e **Voice PE** o un **file audio personale** (`/local/…`, `/media/…`). Le suonerie suonano uguali ovunque; per le altre l'altoparlante riproduce un gong. *Ascolta* la riproduce |
| Durata della suoneria | breve (3×), 30 s, 1, 2 o 5 min, o fino a conferma (max 10 min); display e altoparlante |
| Annunci | *Nome*: l'altoparlante suona e dice anche «Il timer … è scaduto»; la suoneria si abbassa durante l'annuncio. Nessun gong di Music Assistant prima della suoneria · *Nome + stanza*: per i timer di altri display: l'altoparlante di questo display dice anche dove era attivo («Il timer Pizza della stanza Cucina è terminato»); stanza = area del display, altrimenti il suo nome |
| Suona solo se c’è qualcuno | *Altri*: per i timer di altri display: suona qui (e sull'altoparlante di questo display) solo se la presenza del display rileva qualcuno; altrimenti il messaggio arriva in silenzio e inizia a suonare se qualcuno entra mentre sta ancora suonando. Senza presenza: come impostato. Il display su cui girava il timer suona sempre · *Tutte*: per i timer avviati su questo display: se la presenza non rileva nessuno qui, display e altoparlante restano in silenzio, ma solo se almeno un altro display suona perché lì c’è qualcuno; altrimenti suona qui come sempre (ripiego). Se qualcuno arriva mentre suona ancora, suona anche qui. I timer avviati dall’app senza Home Assistant suonano sempre qui. Disattivato di fabbrica |
| Volume della suoneria | volume dell'altoparlante mentre suona (20–100 %). Poi HA Panel ripristina il volume precedente, anche dopo lo stop sul display, a voce o con Siri; la musica riprende al volume di prima. Predefinito: come il lettore |

**Fermare la suoneria:** tocca o scorri via il messaggio di fine su un display, di’ la parola di attivazione o **«Stop»** mentre suona (senza parola di attivazione, come sul Voice PE), oppure ferma l’altoparlante – es. *«Ehi Siri, stop»* su un HomePod. Poi è tutto silenzioso su ogni display e altoparlante.

Per le automazioni: eventi `hapanel_timer_finished` (`device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id`, `tag`), `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source`: `display`, `voice` o `speaker`), azione `hapanel.start_timer` (display o aree, `duration`, `name`). Non inviare un’altra attività live per un timer vocale, comparirebbe due volte. Aiutanti timer (`timer.*`) e timer di altri servizi: vedi sotto.

<a id="timers-of-other-services"></a>

### Timer di altri servizi

In **Timer di altri servizi** scegli entità timer per ogni display (aiutanti timer, elenchi di timer, sensori con elenco di timer). I loro timer appaiono e si comportano come quelli di HA Panel (attività live, badge, messaggio di fine, suoneria secondo le impostazioni di questo display, *Suona solo con presenza*, *Annuncia la stanza*). HA Panel riconosce da solo il tipo di entità:

| Entità | Esempi | Pulsanti |
|---|---|---|
| Aiutante `timer.*` | aiutanti, automazioni | pausa/riprendi, +5 min, tempo residuo, stop |
| Elenco `timer_list.*` | Voice PE, satelliti ESPHome, altre integrazioni (HA 2026.12+) | ciò che l’elenco supporta |
| Elenco in un attributo | Google Home `sensor.<stanza>_timers` (`timers`), Alexa Media `sensor.<echo>_next_timer` (`sorted_active`), HOMEii (`timers`) | nessuno; Google: stop |
| Ora di fine o tempo residuo | sensori timestamp (fine programma lavastoviglie, forno), sensori di durata, entità con `end_time`, `finishes_at`, `start_time` + `duration`, `remaining` | nessuno; azione di stop propria opzionale. Solo con *Cerca timer degli apparecchi* |

**Cerca timer degli apparecchi** raccoglie queste entità dalle tue dashboard, con le impostazioni della [timer-bar-card](https://github.com/rianadon/timer-bar-card) (`active_state`, `pause_state`, `start_time`, `end_time`, `duration`, `remain_time`). Un timer è finito quando scompare all’ora di fine o il servizio segnala che suona; se scompare prima, è stato annullato. Gli elenchi dei display HA Panel non sono proposti qui, arrivano tramite *Mostra i timer degli altri display*.

</details>

<!-- help:live-badges -->
<details><summary>Badge live</summary>
<a id="live-badges"></a>

![Badge live](../images/wiki/help/badges.it.svg)

![Attività live come badge](../images/wiki/a/a-live-badges.webp)

1. **Come badge**: la stessa attività sta nella barra dei badge (percentuale o tempo rimanente).
2. I **badge della plancia** restano accanto; *Badge nella plancia* stabilisce dove si inseriscono i badge live.

Le attività live, come il bucato o la riproduzione, appaiono come barre luminose sul bordo. Scorrendole via diventano badge nella barra dei badge della vista.

*Posizionamento* decide dove stanno i badge live tra quelli esistenti: prima, al centro o dopo. Tutte le viste o alcune. Sulle viste senza badge si crea una barra che sparisce senza attività live.

| Impostazione | Possibilità |
|---|---|
| Mostra come | **Come barra** (grande in alto, scorrere la rende badge) o **Come badge** |
| Mostra solo se c’è qualcuno | nascondere finché nessuno è nella stanza ([Presenza](Presence.md)) |
| Nello screensaver | attività live come badge sul salvaschermo; *Icona della modalità* mostra la modalità attiva |
| Badge nella plancia | viste, mostra la barra, posizionamento |
| Tocco su un badge | **Apri attività** (tenere premuto apre scheda/entità) o **Apri entità** (al contrario) |

</details>
<!-- /help:live-badges -->

<details><summary>Tocco, pressione prolungata e schede</summary>
<a id="tap-and-hold"></a>
<a id="cards"></a>

Una regola per banner, attività e badge live: **prima `tap_action` / `hold_action`, poi `card`, poi `entity_id`** (Più informazioni). Tenere premuto un banner senza `hold_action` apre il menu silenzia.

`card` accetta una configurazione di scheda, un elenco di schede (in pila) o solo il tipo; una scheda senza `entity` riceve l’`entity_id` della notifica:

```yaml
data:
  tag: porta
  importance: high
  popup: true          # si apre all’arrivo; con timeout si chiude con la notifica
  card_size: wide      # normal, wide, fullscreen
  card:
    type: picture-entity
    entity: camera.porta_ingresso
```

</details>

<a id="all-fields"></a>
<details>
<summary>Tutti i campi <code>data</code></summary>

| Campo | Effetto |
|---|---|
| `tag` | sostituisce una notifica con lo stesso tag; necessario per `clear_notification` e aggiornamenti live |
| `notification_icon`, `color`, `image` | icona, colore, immagine (percorso HA o URL) |
| `actions` | pulsanti (`action`, `title`, `uri`); attivano `mobile_app_notification_action` come l’app Companion |
| `actions` → `behavior: duration` | il pulsante apre prima un cursore di durata; l’evento porta anche `duration` (s) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | avviare un timer `timer_name` (durata dal pulsante o dal cursore; `timer_entity` sceglie la lista) / solo confermare |
| `actions_visible` | `true` mostra subito i pulsanti invece che alla pressione prolungata |
| `edge_glow` | `true` o un colore: il bordo dello schermo pulsa finché la notifica è aperta |
| `sound` | `true` / `false` o un nome: `alarm`, `blip`, `chime`, `computer`, `robot`, `click` |
| `sound_repeat` | suonare _n_ volte (ogni 3 s) finché è aperta |
| `sticky`, `timeout` | resta finché non la si scorre via / sparisce dopo _n_ secondi |
| `importance` / `priority` | `high` suona anche con suono su *solo importanti*, riattiva sempre la plancia |
| `live_update`, `progress`, `progress_max`, `chronometer`, `when`, `when_relative`, `badge`, `badge_text`, `end_when` | vedi [Attività live](#live-activities) |
| `tap_action`, `hold_action` | come nella plancia; o `clickAction` / `longClickAction` come testo (percorso, `entityId:<id>`, `#pop-up`) |
| `entity_id` | entità per tocco/pressione: Più informazioni, o inserita in `card` |
| `card`, `card_size`, `popup` | vedi [Schede](#cards) |

Messaggi speciali: `clear_notification` (con `data.tag`), `command_screen_on`, `command_screen_off`. Scorrere via attiva `mobile_app_notification_cleared`. Se un display è offline, le notifiche aspettano in HA. `hapanel.notify` accetta display (`device_id`) o aree (`area_id`) e gli stessi campi.

</details>

<a id="on-the-display"></a>
<details>
<summary>Sul display: pila, scorrimento, silenzia</summary>

- Più banner aperti **si impilano come su iOS**; toccare la pila la apre.
- **Scorrere a metà verso sinistra** mostra *silenzia* ed *elimina*. Attività live: in alto, a destra o tutto a sinistra la trasforma in badge.
- **Tenere premuto** silenzia: questa, tutte quelle in corso, o tutte per 15 min, 1 h, 4 h o fino alle 7. Silenziato = niente banner, niente suono, niente riattivazione.
- Con i badge live disattivati, una barra luminosa sul bordo superiore riporta le attività nascoste.

</details>

<a id="settings"></a>
<details>
<summary>Impostazioni sul display ed entità</summary>

Sul display: pagina impostazioni › **Notifiche** (posizione, distanza dal bordo, direzioni di scorrimento, suono, durata, stile della barra luminosa). In HA: interruttore *Notifiche silenziate*, sensore *Notifiche* (numero di quelle aperte).

</details>
