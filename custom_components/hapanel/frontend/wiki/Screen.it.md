# Controllo dello schermo

Lo schermo passa da solo da **Pannello** a **Salvaschermo** a **Spento** e si riattiva al tocco.

![Stati dello schermo](../images/wiki/screen-states.svg)

## Configurazione

![Pagina HA Panel, sezione Schermo](../images/wiki/screen-setup.jpg)

1. Apri **HA Panel** nella barra laterale, scegli il display e la sezione **Schermo**.
2. In **Tempistiche** spegni lo schermo **automaticamente** dopo un po' (facoltativo).
3. In **Riattivazione** scegli cosa fanno tocco, avvicinamento e notifiche.
4. Apri la sezione **Salvaschermo** e attivala con l'interruttore accanto al titolo della pagina.
5. Imposta **Tempo fino al salvaschermo**, ad es. 60 s.

> [!TIP]
> In **Sistema › Cronologia** vedi cosa ha acceso o spento lo schermo e perché.


## Tablet Android: spegnere davvero il display

Dall’app 3.2.1b4. I display Shelly e il NSPanel Pro spengono il display da soli. Sugli altri tablet Android HA Panel lo oscura soltanto, finché non lo consenti una volta sul tablet:

1. Sul tablet: **Impostazioni HA Panel › Avanzate › Spegni davvero il display** → conferma la finestra di Android (autorizzazione *Blocca lo schermo*, senza adb né root).
2. **Ottimizzazione batteria** nello stesso punto → *Senza restrizioni*, così la connessione a Home Assistant resta attiva a display spento.

Risveglio: tasto di accensione, Home Assistant (luce *Schermo*, notifiche, automazioni) e il sensore di prossimità se presente. Senza PIN/sequenza la schermata di blocco viene saltata. Il rilevamento del movimento con la fotocamera si sospende a display spento (Android non consente la fotocamera).

## Casi tipici

| Se … | allora … |
|---|---|
| nessuno tocca lo schermo | salvaschermo dopo il tempo impostato |
| il salvaschermo è attivo da un po' | schermo spento (*Spegni automaticamente*) |
| qualcuno passa vicino | salvaschermo o pannello (*Riattivazione › Avvicinamento*) |
| suona il campanello | pannello: automazione con `light.turn_on` |
| la stanza è vuota | schermo spento: automazione con `light.turn_off` |

<!-- help:timing -->
<a id="timing"></a>

## Tempistiche

![Tempistiche](../images/wiki/help/timeline.it.svg)

In inattività, il display passa attraverso queste fasi. Tocco, avvicinamento o notifiche azzerano il timer in base alle impostazioni di riattivazione.

Screensaver: mostra un orologio, foto o una pagina della dashboard. Spegnimento automatico: spegne lo schermo dopo il ritardo; con uno screensaver, il ritardo parte all'avvio dello screensaver.

Le automazioni possono intervenire in qualsiasi momento: spegni la luce Schermo per spegnere lo schermo o accendila per mostrare la dashboard; attiva l'interruttore Screensaver per avviare e mantenere lo screensaver.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Riattivazione

![Riattivazione](../images/wiki/help/wake.it.svg)

Cosa riattiva uno schermo spento o esce dallo screensaver. Un tocco usato per riattivare lo schermo non attiva alcuna azione; gli scorrimenti funzionano subito.

Avvicinamento e notifiche: Salvaschermo riattiva lo schermo scuro sul salvaschermo e lascia attivo un salvaschermo in corso. Plancia chiude anche il salvaschermo. Le notifiche importanti mostrano sempre la plancia; quelle a bassa priorità non riattivano mai il display.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Luminosità

![Luminosità](../images/wiki/help/lux.it.svg)

La luminosità automatica segue il sensore di luminosità: minima sotto la soglia di buio, massima sopra la soglia di luce e regolazione graduale tra le due.

Senza controllo automatico, la luminosità resta fissa. Regolala con la luce Schermo in Home Assistant o sul display.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Presenza

![Presenza](../images/wiki/help/presencescreen.it.svg)

Aggiunge la presenza alla sequenza (Presenza).

In assenza: niente, salvaschermo o schermo spento. Finché c'è qualcuno: «Salvaschermo» = lo schermo non si spegne, «Dashboard» = né salvaschermo né spento. Tocco e automazioni continuano a funzionare.

<!-- /help:presence -->

<details>
<summary>Automazioni: entità e un esempio</summary>

Ogni display ha due controlli. Nella barra laterale (**HA Panel** › display) scegli per ciascuno se è anche
un'**entità** (icona dispositivo a destra della riga). Di default sono entrambi entità.

| Entità | Stato | Accendi | Spegni |
|---|---|---|---|
| Luce *Schermo* (`light.<display>_screen`) | accesa = si vede qualcosa (pannello **o** salvaschermo); luminosità = luminosità del pannello | da spento: pannello; un salvaschermo attivo resta | schermo spento |
| Interruttore *Salvaschermo* (`switch.<display>_screensaver`), solo con salvaschermo attivato | acceso = salvaschermo visibile | mostra subito il salvaschermo e lo **trattiene** | pannello |

**Trattenere:** finché HA tiene acceso il salvaschermo, lo schermo non si spegne da solo. Un tocco mostra il pannello e dopo
*Tempo fino al salvaschermo* torna il salvaschermo. Il trattenimento finisce quando HA spegne l'interruttore o la luce. Un
salvaschermo avviato dal timer locale non viene trattenuto.

Attributi: `bildschirmschoner` (luce: salvaschermo visibile), `gehalten` (interruttore: trattenuto), `ausloeser` (entrambi:
causa dell'ultimo cambio: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Bathroom: screensaver while someone is there, off when the room is empty
triggers:
  - trigger: state
    entity_id: binary_sensor.bathroom_occupancy
actions:
  - if: "{{ trigger.to_state.state == 'on' }}"
    then:
      - action: switch.turn_on
        target: { entity_id: switch.bathroom_shelly_wall_display_x2i_screensaver }
    else:
      - action: light.turn_off
        target: { entity_id: light.bathroom_shelly_wall_display_x2i_screen }
```

Campanello → `light.turn_on` (pannello). Assente → `light.turn_off`.

</details>

<details>
<summary>Tutte le impostazioni</summary>

*Schermo* e *Salvaschermo ora* (i controlli sopra) sono in *Panoramica* › *Attuale*.

| Impostazione | Significato |
|---|---|
| Tempo fino al salvaschermo | scheda *Salvaschermo* (colonna destra), con il suo interruttore nell'intestazione |
| Spegni automaticamente | spegne lo schermo dopo *Tempo fino allo spegnimento* senza tocchi |
| Tempo fino allo spegnimento | attesa; con salvaschermo contata dal suo avvio |
| Riattiva al tocco | un tocco accende lo schermo scuro |
| Avvicinamento | niente / salvaschermo / pannello |
| Notifica | niente / salvaschermo / pannello; quelle importanti sempre pannello |
| Luminosità automatica, Scuro fino a, Chiaro da | luminosità secondo il sensore di luce (indipendente da *Spegni automaticamente*) |

Scheda *Salvaschermo* nella sezione *Schermo* (interruttore nell'intestazione; impostazioni solo se attivo): contenuto,
orologio, meteo, fonti foto, entità informative e lettori; sottopagine *Orologio*, *Meteo*, *Entità informative* e *Riproduzione*; card *Gesti nel salvaschermo*, *Luminosità dello screensaver* (0 = come il pannello) e *Disposizione*. Con le foto come contenuto: card *Cambio immagine*, *Leggibilità*, *Visualizzazione meteo* e *Prova*.

</details>

<details>
<summary>Regole in dettaglio</summary>

| Evento | Effetto |
|---|---|
| Nessun tocco per *Tempo fino al salvaschermo* | pannello → salvaschermo (se attivo) |
| Nessun tocco per *Tempo fino allo spegnimento* | salvaschermo (o pannello senza) → spento, solo con *Spegni automaticamente*. Con salvaschermo il tempo parte dal suo avvio |
| Tocco | pannello (da spento solo con *Riattiva al tocco*). Il tocco di risveglio non conta come pressione; lo scorrimento funziona subito |
| Avvicinamento / notifica | riattiva verso la destinazione scelta: niente, salvaschermo o pannello. La riattivazione alza solo lo stato, non lo abbassa mai, e riavvia i timer |
| Notifica importante (`importance`/`priority` high o max) | sempre pannello; low/min non riattivano mai |

</details>

<details>
<summary>Cambiato in 0.59.0</summary>

| Prima | Ora |
|---|---|
| Selettore *Stato schermo* (spento/salvaschermo/acceso) | luce *Schermo* + interruttore *Salvaschermo* |
| Pulsanti *Riattiva schermo* / *Sospendi schermo* | `light.turn_on` / `light.turn_off` |
| Interruttore *Salvaschermo attivo* (in realtà spegnimento auto) | impostazione *Spegni automaticamente* nella barra laterale |
| Interruttore *Riattiva all'avvicinamento* | selettore *Avvicinamento* |
| Avvicinamento *Riattiva* / *Riattiva e chiudi salvaschermo* | *Salvaschermo* / *Pannello* |
| Riattivazione da notifica *sempre/importante/mai* (solo app) | *Notifica* niente/salvaschermo/pannello (barra laterale e app) |

Le automazioni che usavano le entità rimosse vanno adattate.

</details>
