# Termostato

Il display regola il riscaldamento da solo: misura con un sensore e commuta il suo relè, anche senza Home Assistant.

## Configurazione

![Area Termostato in HA Panel](../images/wiki/thermostat-setup.it.jpg)

1. **HA Panel** › display › area **Termostato**: attivarlo.
2. Scegliere il **sensore** (sensore Bluetooth o quello del display) e il **Relè riscaldamento**.
3. Impostare le **Temperature** (Comfort, Eco, Notte, Fuori casa).
4. Impostare il **Programma**, poi salvare.

## Casi tipici

| Voglio … | Impostazione |
|---|---|
| meno scatti del relè | **Soglia di commutazione** più alta |
| il sensore integrato segna troppo caldo | **Correzione temperatura** in *Hardware › Sensori* |
| riscaldare meno in vacanza | **Fuori casa** fino ad annullamento |
| che il riscaldamento funzioni anche senza HA | **Autonomo senza HA** |
| lo stesso programma su più display | icona copia della scheda |

<!-- help:thermostat -->
<a id="thermostat"></a>

## Termostato

![Termostato](../images/wiki/help/thermo.it.svg)

Il display regola il riscaldamento localmente, anche senza HA, usando il sensore e il relè di riscaldamento selezionati.

La soglia di commutazione evita accensioni troppo frequenti: un valore più alto significa meno commutazioni ma maggiore variazione di temperatura. Il riscaldamento si accende al massimo una volta al minuto e si spegne immediatamente.

Fuori casa mantiene la temperatura di assenza finché non viene annullato. La modalità autonoma mostra solo il termostato dopo un minuto senza HA.

La **correzione temperatura** (da −10 a +10 °C) vale per il sensore scelto e solo nel termostato. Per il sensore integrato è meglio usare la [correzione temperatura in Hardware › Sensori](Features.md#hardware): vale anche per il sensore in HA. Le due si sommano.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Programma

![Programma](../images/wiki/help/day.it.svg)

Il programma contiene periodi per ogni giorno della settimana (Comfort, Eco, Notte). Al di fuori di questi periodi si applica la preimpostazione predefinita selezionata. Imposta le temperature delle preimpostazioni in Temperature.

Tocca un giorno o una barra per modificarli. In alternativa, usa un aiutante di programma di HA con dati aggiuntivi “preset: comfort, eco o sleep”.

<!-- /help:schedule -->

L’icona di copia di ogni card copia programma, temperature e regolazione su altri display (stato salvato); relè, sensore e correzione della temperatura restano sul dispositivo.
