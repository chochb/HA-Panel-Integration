# Controllo dello schermo

Il display passa da solo da **Plancia** a **Salvaschermo** a **Spento** e si riattiva al tocco, all’avvicinamento o con le notifiche.

![Stati dello schermo](../images/wiki/screen-states.it.svg)

## Configurazione

![Area Schermo in HA Panel](../images/wiki/screen-setup.it.jpg)

1. **HA Panel** nella barra laterale di HA › scegliere il display › area **Schermo**.
2. **Senza tocco**: *Salvaschermo dopo* e, se serve, *Schermo spento automaticamente*.
3. **Risvegliare e tenere acceso**: cosa fanno tocco, avvicinamento, notifiche e presenza, vedi [Presenza](Presence.md).
4. **Luminosità**: automatica dal sensore di luce o fissa.

Il salvaschermo ha una sua area, vedi [Salvaschermo](Screensaver.md). **Sistema › Cronologia** mostra cosa ha acceso o spento lo schermo e perché.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| che lo schermo si scurisca quando nessuno lo usa | *Senza tocco* › **Schermo spento automaticamente** |
| il salvaschermo quando qualcuno passa | *Risvegliare e tenere acceso* › **Avvicinamento** = Salvaschermo |
| la plancia quando suona il campanello | automazione: `light.turn_on` su `light.<display>_screen` |
| lo schermo spento quando la stanza è vuota | *Risvegliare e tenere acceso* o automazione `light.turn_off` |
| di notte niente schermo nero, solo il salvaschermo | *Schermo spento automaticamente* disattivo, salvaschermo attivo |

## Nel dettaglio

<!-- help:timing -->
<details><summary>Senza tocco</summary>
<a id="timing"></a>

![Senza tocco](../images/wiki/help/timeline.it.svg)

Senza uso, il display passa dalla plancia al salvaschermo e poi si spegne. La linea temporale in cima alla scheda mostra i tempi impostati.

*Salvaschermo dopo*: attesa fino al salvaschermo (solo se attivo). *Schermo spento automaticamente* spegne poi lo schermo; *Spento dopo* conta dall'inizio del salvaschermo, senza salvaschermo dall'ultimo tocco.

Le automazioni possono intervenire in qualsiasi momento: luce *Schermo* spenta = schermo spento, accesa = plancia; interruttore *Salvaschermo* acceso = avviare e mantenere il salvaschermo.

</details>
<!-- /help:timing -->

<!-- help:wake -->
<details><summary>Risvegliare e tenere acceso</summary>
<a id="wake"></a>
<a id="presence"></a>

![Risvegliare e tenere acceso](../images/wiki/help/wake.it.svg)

![Risvegliare e tenere acceso](../images/wiki/help/presencescreen.it.svg)

Cosa risveglia uno schermo spento o termina il salvaschermo. Il tocco di risveglio non attiva nulla; gli scorrimenti agiscono subito.

*Avvicinamento* e *Notifica*: **Salvaschermo** risveglia uno schermo spento sul salvaschermo e lascia attivo quello in corso, **Plancia** termina anche il salvaschermo. Le notifiche importanti mostrano sempre la plancia, quelle secondarie non risvegliano mai.

Con la presenza (area **Hardware e presenza**): *Finché c'è qualcuno* = niente, salvaschermo (lo schermo non si spegne) o plancia (né salvaschermo né spegnimento). *Quando non c'è nessuno* = niente, salvaschermo o schermo spento.

*Dopo il risveglio*: se lo schermo è rimasto spento più di 10 s, la plancia mostra questa vista.

</details>
<!-- /help:wake -->

<!-- help:brightness -->
<details><summary>Luminosità</summary>
<a id="brightness"></a>

![Luminosità](../images/wiki/help/lux.it.svg)

*Luminosità automatica* segue il sensore di luce: minima fino a *Minimo sotto*, piena da *Massimo sopra*, graduale nel mezzo.

Senza automatico vale il cursore *Luminosità* (1–100 %); imposta direttamente la luce *Schermo*.

*Nello screensaver*: luminosità propria mentre il salvaschermo è attivo; 0 = come la plancia.

</details>
<!-- /help:brightness -->

<details>
<summary>Entità per le automazioni</summary>

| Entità | Stato | Accendi | Spegni |
|---|---|---|---|
| Luce *Schermo* (`light.<display>_screen`) | accesa = plancia o salvaschermo visibile; luminosità = luminosità della plancia | da spento: plancia; un salvaschermo in corso resta | schermo spento |
| Interruttore *Salvaschermo* (`switch.<display>_screensaver`) | acceso = salvaschermo visibile | mostra subito il salvaschermo e lo **mantiene** | plancia |

**Mantenere**: finché HA ha acceso il salvaschermo, lo schermo non si spegne da solo. Un tocco mostra la plancia, dopo il *Salvaschermo dopo* il salvaschermo ritorna. Il mantenimento finisce quando HA spegne l’interruttore o la luce.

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
| nessun tocco per il *Salvaschermo dopo* | plancia → salvaschermo (se attivo) |
| nessun tocco per il *Spento dopo* | → spento (solo con *Schermo spento automaticamente*) |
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
