# Termostato

Il display regola il riscaldamento da solo: misura con un sensore e commuta il suo relè, anche senza Home Assistant.

## Configurazione

![Area Termostato in HA Panel](../images/wiki/thermostat-setup.it.jpg)

1. **HA Panel** › display › area **Termostato**: attivarlo.
2. **Riscaldamento e sensore**: scegliere il **relè** del riscaldamento e il **sensore** (sensore Bluetooth o quello del display).
3. **Programma e temperature**: impostare Comfort, Eco, Notte e Fuori casa, poi il piano settimanale. Le modifiche valgono subito; solo la prima attivazione viene salvata.

## Sensori Bluetooth
<a id="sensors"></a>

Il display legge da sé un sensore di temperatura Bluetooth, senza abbinamento e senza proxy. Il sensore deve essere aggiunto a Home Assistant e trasmettere uno di questi formati:

- **BTHome v2, non crittografato** (integrazione HA *BTHome*)
- **Termometri SwitchBot** (integrazione HA *SwitchBot*)

Testato con **Shelly BLU H&T** e **SwitchBot Meter**. Anche altri sensori Bluetooth con questi formati sono compatibili, ad esempio termometri con firmware BTHome. I sensori BTHome crittografati (con chiave) e altri formati non sono leggibili dal display, quindi l’elenco non li mostra. Fino alla prima lettura radio il display usa il valore di HA.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| meno scatti del relè | **Soglia di commutazione** più alta |
| il sensore integrato segna troppo caldo | **Correzione temperatura** in *Hardware e presenza › Sensori e fotocamera* |
| riscaldare meno in vacanza | **Fuori casa** fino ad annullamento |
| che il riscaldamento funzioni anche senza HA | *Hardware e presenza › Controlli locali › Se HA non risponde* (il riscaldamento continua comunque) |
| lo stesso programma su più display | icona copia della scheda |

## Nel dettaglio

<!-- help:thermostat -->
<details><summary>Termostato</summary>
<a id="thermostat"></a>

![Termostato](../images/wiki/help/thermo.it.svg)

Il display regola il riscaldamento localmente, anche senza HA, usando il sensore e il relè di riscaldamento selezionati.

La soglia di commutazione evita accensioni troppo frequenti: un valore più alto significa meno commutazioni ma maggiore variazione di temperatura. Il riscaldamento si accende al massimo una volta al minuto e si spegne immediatamente.

**Funzionamento** (card *Ora*): Programma segue il piano settimanale; Comfort, Eco, Notte e Fuori casa mantengono la loro temperatura finché non si torna a Programma. *Tutti assenti* e *Tutti su programma* valgono per tutti i display con termostato. Se il display apre i [controlli locali](Display-Settings.it.md#local-controls) quando HA non risponde si imposta in *Hardware e presenza › Controlli locali › Se HA non risponde*, non più nel termostato.

La **correzione temperatura** (da −10 a +10 °C) vale per il sensore scelto e solo nel termostato. Per il sensore integrato è meglio usare la [correzione temperatura in Hardware e presenza › Sensori e fotocamera](Features.md#hardware): vale anche per il sensore in HA. Le due si sommano.

</details>
<!-- /help:thermostat -->

<!-- help:schedule -->
<details><summary>Programma</summary>
<a id="schedule"></a>

![Programma](../images/wiki/help/day.it.svg)

Il programma contiene periodi per ogni giorno della settimana (Comfort, Eco, Notte). Al di fuori di questi periodi si applica la preimpostazione predefinita selezionata. Imposta le temperature delle preimpostazioni in Temperature.

Tocca un giorno o una barra per modificarli. In alternativa, usa un aiutante di programma di HA con dati aggiuntivi “preset: comfort, eco o sleep”.

L’icona di copia di ogni card copia programma, temperature e regolazione su altri display (stato salvato); relè, sensore e correzione della temperatura restano sul dispositivo.

</details>
<!-- /help:schedule -->
