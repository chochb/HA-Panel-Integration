# Notifiche, attività live e badge live

Invia messaggi, barre di avanzamento, conti alla rovescia e schede a un display, come all'app Companion di Home Assistant.

![Un'attività live scivola via e resta come badge pulsante nella riga dei badge della vista](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

## Configurazione

1. Ogni display ha l'azione `notify.hapanel_<display>` (formato dell'app Companion). Per più display o aree usa `hapanel.notify`.
2. Invia un primo messaggio:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Porta d'ingresso
     message: Hanno suonato il campanello
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Per un'**attività live** aggiungi `live_update: true` e `progress` (o un conto alla rovescia); reinvia con lo stesso `tag` per aggiornarla.
4. Niente YAML? Crea uno script dal blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** ([Blueprint](Notifications.md#blueprint)).

> [!TIP]
> Le automazioni scritte per `notify.mobile_app_*` funzionano con poche o nessuna modifica.

<a id="blueprint"></a>
## Blueprint: notifiche senza YAML

L’integrazione installa da sola il blueprint di script **HA Panel – Mitteilung, Live-Aktivität oder Karte**. Si trova in *Impostazioni › Automazioni e scene › Blueprint*.

1. Apri i blueprint: [Apri in Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Scegli il blueprint e tocca **Crea script**.
3. Seleziona display o aree, poi titolo, testo, icona e colore. Facoltativo: attività live (avanzamento da un sensore in % o conto alla rovescia verso un orario), un’entità o una scheda come pop-up.
4. Salva ed esegui lo script. Eseguirlo di nuovo aggiorna la notifica; con *Beenden* attivo scompare.

Usa lo script nelle automazioni come qualsiasi altra azione. I campi di testo accettano modelli, ad es. `{{ states('sensor.lavatrice_residuo') }}`.

> [!TIP]
> Blueprint mancante (ad es. eliminato)? Riavvia Home Assistant o [importalo qui](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

## Blueprint: campanello e domanda ai display

Dall’integrazione 3.2.0 sono inclusi due blueprint di automazione (stesso posto, *Crea automazione*):

- **HA Panel – Türklingel auf den Displays** (campanello): quando suonano, i display scelti si accendono, suonano e mostrano la telecamera della porta come pop-up con **Öffnen** (apri, avvia uno script) e **Fertig** (fatto). Una risposta su un display lo chiude su tutti.
- **HA Panel – Frage an die Displays** (domanda): con qualsiasi attivatore, una domanda con fino a tre risposte; ogni risposta avvia il suo script. La prima risposta la chiude su tutti i display.

## Casi tipici

| Se … | allora … |
|---|---|
| la lavatrice è in funzione | attività live con `progress` dal suo sensore, `entity_id` per il tocco |
| suona il campanello | `popup: true` + `card` (telecamera) apre subito un pop-up |
| l'attività non deve coprire il pannello | `badge: true`: compare come badge live |
| ha finito | `message: clear_notification` con lo stesso `tag` |
| nella stanza non c'è nessuno | le attività attendono invisibili ([Presenza](Presence.md)) |
| scorri via un'attività live | resta come badge; tocca il badge per rivederla |
| vuoi tranquillità | tieni premuta una notifica › silenzia (questa, tutte o per un po') |

<!-- help:live-badges -->
<a id="live-badges"></a>

## Badge live

![Badge live](../images/wiki/help/badges.it.svg)

Le attività live, come il bucato o la riproduzione, appaiono come barre luminose sul bordo. Scorrendole via diventano badge nella riga dei badge della vista.

Il posizionamento stabilisce dove appaiono i badge live tra quelli esistenti: prima, al centro o dopo. Scegli tutte le viste o solo quelle selezionate. Se attivo, viene creata una riga di badge nelle viste che non ne hanno, nascosta quando non c'è attività live.

<!-- /help:live-badges -->

<details>
<summary>Tutti i campi <code>data</code></summary>

| Campo | Effetto |
|---|---|
| `tag` | sostituisce una notifica con lo stesso tag; necessario per `clear_notification` e aggiornamenti live |
| `notification_icon`, `color` | icona e colore del banner |
| `image` | immagine nel banner (percorso HA o URL) |
| `actions` | pulsanti (`action`, `title`, `uri`); premere genera `mobile_app_notification_action` come l'app Companion |
| `sticky`, `timeout` | resta finché non viene chiusa / sparisce dopo _n_ secondi |
| `importance` / `priority` | le notifiche `high` suonano anche con il suono su *solo importanti* |
| `sound` | `true` / `false` per notifica |
| `live_update`, `progress`, `progress_max` | attività live con barra di avanzamento |
| `chronometer`, `when`, `when_relative` | attività live con conto alla rovescia |
| `badge_text` | testo del badge live accanto all’icona: `auto` = solo il valore (tempo residuo del conto alla rovescia, es. `42 min` / `1:05 h`, altrimenti avanzamento in %), vuoto (`""`) = solo icona, qualsiasi altro testo così com’è (es. `180 °C`); assente = titolo e avanzamento (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.lavatrice, state: [off, idle]}` termina da sola l’attività live appena l’entità raggiunge uno di questi stati o non esiste più – anche dopo un riavvio di Home Assistant, se l’automazione che doveva inviare `clear_notification` è stata interrotta (integrazione 3.1.4+). Senza `timeout` né `end_when`, un’attività live termina 8 ore dopo l’ultimo aggiornamento |
| `tap_action`, `hold_action` | come nella plancia: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; oppure `clickAction` / `longClickAction` come testo (percorso, `entityId:<id>`, `#pop-up`) |
| `entity_id` (o `clickAction: entityId:<id>`) | il tocco apre la vista con l'entità e la sua finestra di dettaglio |
| `card` | una configurazione di scheda come nella plancia, o una lista: il tocco sulla notifica la mostra come pop-up |
| `card_size` | dimensione del pop-up: `normal` (predefinito), `wide`, `fullscreen` |
| `popup` | `true` apre il pop-up della scheda appena arriva la notifica – con `timeout` si chiude insieme alla notifica (app 3.3.2b2+) |

Messaggi speciali: `clear_notification` (con `data.tag`), `command_screen_on`, `command_screen_off`.
Scorrere via una notifica genera `mobile_app_notification_cleared`.

Se un display è offline, le notifiche restano in HA e vengono consegnate alla riconnessione.

</details>

<details>
<summary>Esempi di attività live</summary>

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
```

Reinviare con lo stesso `tag` la aggiorna; `message: clear_notification` la termina.

Aggiungi `entity_id` (ad es. `switch.washing_machine`) perché il tocco sul badge live apra quell'entità.

Attività live che compare **direttamente come badge** (senza barra), qualunque sia l'impostazione del display:

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    badge: true          # true = badge right away, false = always as bar; omit = display setting
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
```

Per tutti i display: `hapanel.notify` con tutti i display o aree; ogni display decide come mostrarla (modalità
badge, salvaschermo, [presenza](Presence.md)).

</details>

<details>
<summary>Esempio di pop-up scheda</summary>

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Front door
  message: Someone is at the door
  data:
    tag: door
    importance: high
    popup: true
    card:
      type: picture-entity
      entity: camera.front_door
```

</details>

<details>
<summary>Azione <code>hapanel.notify</code> e blueprint</summary>

`hapanel.notify` accetta display (`device_id`) o aree (`area_id`) come destinazione e gli stessi `message`, `title` e `data`
di `notify.hapanel_*`: comodo per più display insieme.

L'integrazione mette anche il blueprint di script **HA Panel – Mitteilung, Live-Aktivität oder Karte** in *Impostazioni ›
Automazioni e scene › Blueprint*. Crea uno script da esso, scegli i display e compila titolo, testo,
icona, colore, attività live (avanzamento da un sensore in %, conto alla rovescia fino a un sensore timestamp),
entità e scheda. Eseguire di nuovo lo script aggiorna la notifica; con il campo *Beenden* viene rimossa. I campi
di testo accettano template.

</details>

<details>
<summary>Badge live</summary>

Un'attività live scorsa via non sparisce: resta come **badge live** nella riga dei badge in alto nella
vista, accanto ai tuoi badge normali:

- **Scorri in alto, a destra o tutto a sinistra** per trasformarla in badge. (Mezzo scorrimento a sinistra mostra
  ancora *silenzia* ed *elimina*.)
- Il badge mostra icona, titolo e avanzamento in %; il bordo pulsa piano nel `color` della notifica. Con `data.badge_text` mostra solo il valore (`auto`), solo l’icona (`""`) o un testo tuo. Se la notifica contiene `data.card`, tenere premuto il badge (o toccarlo, con *tocco = entità*) apre quella scheda invece di Altre info.
- Se la vista non ha badge, la riga compare solo per i badge live e sparisce alla fine.
- **Tocco:** mostra di nuovo l'attività. **Pressione prolungata**, o tocco sull'attività stessa, apre la finestra di dettaglio
  di `data.entity_id` come pop-up. In HA (*Badge live* › *Tocco su un badge*) puoi invertirlo: tocco = entità,
  pressione = attività.
- **Riproduzione e meteo** (app 3.3.6 / integrazione 3.1.5): se `data.entity_id` è un lettore o un’entità meteo, `data.card` (con `popup`) o `clickAction` nella notifica decidono cosa apre il tocco; senza, si apre Altre info. *Tocco sulla riproduzione* e *Tocco sul meteo* (*Salvaschermo* › *Riproduzione* / *Meteo*: scheda pop-up, pagina o Altre info) valgono solo nel salvaschermo.
- Gli aggiornamenti con lo stesso `tag` aggiornano il badge; `clear_notification` lo rimuove.

Sul display (pagina impostazioni › *Notifiche*):

| Impostazione | Opzioni |
|---|---|
| Badge live | attivi (predefinito) / disattivi – disattivi: le attività nascoste sono mostrate dalla barra luminosa come prima |
| Mostra in | tutte le viste (predefinito) / solo vista iniziale |
| Posizione | centro (predefinito) / a sinistra del primo badge / a destra dell'ultimo |

Per display in Home Assistant (barra laterale *HA Panel* › display › **Badge live**):

| Impostazione | Opzioni |
|---|---|
| Mostra attività live | **Come barra** (predefinito: compare grande in alto, scorrere la trasforma in badge) / **Come badge** (compare subito come badge e sparisce alla fine; il tocco la apre in grande) |
| Nel salvaschermo | disattivo (predefinito) / attivo – le attività in corso compaiono come badge in alto nel salvaschermo |
| Tocco nel salvaschermo | **Resta attivo** (dettagli sopra il salvaschermo) / **Termina** (come ogni tocco, poi dettagli nel pannello) |

`data.badge` in una notifica sostituisce *Mostra attività live* per quell'attività. Con la
[presenza](Presence.md) un display può nascondere attività e badge mentre non c'è nessuno.

</details>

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

<details>
<summary>Impostazioni</summary>

Sul display: pagina impostazioni › **Notifiche** (posizione alto/centro/basso, distanza dal bordo, direzioni di
scorrimento, suono spento/importanti/sempre, all'arrivo di una notifica (niente/salvaschermo/pannello, quelle importanti
riattivano sempre), tempo a schermo, stile della barra luminosa, suono di prova, badge live sì/no, tutte
le viste o vista iniziale, posizione).
In HA: interruttore *Silenzia notifiche*, sensore *Notifiche* (numero di notifiche aperte).

</details>
