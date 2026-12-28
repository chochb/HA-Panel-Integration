# Controllo dello schermo

Il display passa da solo da **Plancia** a **Salvaschermo** a **Spento** e si riattiva al tocco, all’avvicinamento o con le notifiche.

![Stati dello schermo](../images/wiki/screen-states.it.svg)

## Configurazione

![Area Schermo in HA Panel](../images/wiki/screen-setup.it.jpg)

1. **HA Panel** nella barra laterale di HA › scegliere il display › area **Schermo**.
2. **Tempistiche**: **spegnere automaticamente** lo schermo dopo un po’ (facoltativo).
3. **Riattivazione**: scegliere cosa fanno tocco, avvicinamento e notifiche.
4. **Presenza** (facoltativo): reagire alle persone nella stanza, vedi [Presenza](Presence.md).
5. **Luminosità**: fissa o secondo il sensore di luce.

Il salvaschermo ha una sua area, vedi [Salvaschermo](Screensaver.md). **Sistema › Cronologia** mostra cosa ha acceso o spento lo schermo e perché.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| che lo schermo si scurisca quando nessuno lo usa | *Tempistiche* › **Spegni automaticamente** |
| il salvaschermo quando qualcuno passa | *Riattivazione* › **Avvicinamento** = Salvaschermo |
| la plancia quando suona il campanello | automazione: `light.turn_on` su `light.<display>_screen` |
| lo schermo spento quando la stanza è vuota | *Presenza* o automazione `light.turn_off` |
| di notte niente schermo nero, solo il salvaschermo | *Spegni automaticamente* disattivo, salvaschermo attivo |

<!-- help:timing -->
<a id="timing"></a>

## Tempistiche

![Tempistiche](../images/wiki/help/timeline.it.svg)

A riposo il display attraversa queste fasi. Tocco, avvicinamento o notifiche fanno ripartire il tempo secondo *Riattivazione*.

*Spegni automaticamente* spegne lo schermo dopo il *Tempo fino allo spegnimento*; con il salvaschermo il tempo conta dal suo avvio. Le automazioni possono intervenire sempre: luce *Schermo* spenta = schermo spento, accesa = plancia; interruttore *Salvaschermo* acceso = avviare e mantenere il salvaschermo.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Riattivazione

![Riattivazione](../images/wiki/help/wake.it.svg)

Cosa riattiva uno schermo spento o termina il salvaschermo. Il tocco che riattiva non attiva nulla; gli scorrimenti funzionano subito.

*Avvicinamento* e *Notifica*: **Salvaschermo** riattiva uno schermo spento sul salvaschermo e lascia stare un salvaschermo in corso, **Plancia** termina anche il salvaschermo. Le notifiche importanti mostrano sempre la plancia, quelle a bassa priorità non riattivano mai il display.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Luminosità

![Luminosità](../images/wiki/help/lux.it.svg)

La luminosità automatica segue il sensore di luce: minimo sotto la soglia di buio, massimo sopra la soglia di luce, graduale in mezzo. Senza, la luminosità resta fissa; si cambia con la luce *Schermo* in Home Assistant o sul display.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Presenza

![Presenza](../images/wiki/help/presencescreen.it.svg)

Quando non c’è nessuno: niente, salvaschermo o schermo spento. Mentre c’è qualcuno: *Salvaschermo* = lo schermo non si spegne, *Plancia* = né salvaschermo né spegnimento. Tocco e automazioni continuano a funzionare.

<!-- /help:presence -->

## Nel dettaglio

<details>
<summary>Entità per le automazioni</summary>

| Entità | Stato | Accendi | Spegni |
|---|---|---|---|
| Luce *Schermo* (`light.<display>_screen`) | accesa = plancia o salvaschermo visibile; luminosità = luminosità della plancia | da spento: plancia; un salvaschermo in corso resta | schermo spento |
| Interruttore *Salvaschermo* (`switch.<display>_screensaver`) | acceso = salvaschermo visibile | mostra subito il salvaschermo e lo **mantiene** | plancia |

**Mantenere**: finché HA ha acceso il salvaschermo, lo schermo non si spegne da solo. Un tocco mostra la plancia, dopo il *Tempo fino al salvaschermo* il salvaschermo ritorna. Il mantenimento finisce quando HA spegne l’interruttore o la luce.

Attributi: `bildschirmschoner` (luce: salvaschermo visibile), `gehalten` (interruttore: mantenuto), `ausloeser` (causa dell’ultimo cambio: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Bagno: salvaschermo finché c’è qualcuno, spento quando la stanza è vuota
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

</details>

<details>
<summary>Regole</summary>

| Evento | Effetto |
|---|---|
| nessun tocco per il *Tempo fino al salvaschermo* | plancia → salvaschermo (se attivo) |
| nessun tocco per il *Tempo fino allo spegnimento* | → spento (solo con *Spegni automaticamente*) |
| tocco | plancia (da spento solo con *Tocco* attivo) |
| avvicinamento / notifica | riattiva verso la destinazione scelta; alza solo lo stato, non lo abbassa mai |
| notifica importante (`importance`/`priority` high o max) | sempre la plancia; low/min non riattivano mai |

</details>

<details>
<summary>Tablet Android: spegnere davvero il display</summary>

I display Shelly e il NSPanel Pro spengono lo schermo da soli. Gli altri tablet lo scuriscono soltanto, finché non lo si consente una volta sul tablet:

1. **Impostazioni HA Panel › Sistema › Manutenzione e avanzate › Spegni davvero il display** → conferma la finestra di Android (*Blocca lo schermo*, senza adb né root).
2. **Ottimizzazione batteria** nello stesso punto → *Senza restrizioni*, così la connessione resta attiva a display spento.

La riattivazione funziona poi con il tasto di accensione, Home Assistant e il sensore di prossimità se presente. Il rilevamento di movimento con la fotocamera è in pausa a display spento.

</details>
