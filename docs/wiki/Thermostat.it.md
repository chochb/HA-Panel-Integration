# Termostato

Il display regola il riscaldamento da solo: misura con un sensore e commuta il suo relè, anche senza Home Assistant.

## Configurazione

1. Apri **HA Panel** nella barra laterale, scegli il display, sezione **Termostato**, e attivalo.
2. Scegli il **sensore** (Bluetooth o quello del display) e il **relè** del riscaldamento.
3. Imposta **temperature** e **programma**.

<!-- help:thermostat -->
<a id="thermostat"></a>

## Termostato

![Termostato](../images/wiki/help/thermo.it.svg)

Il display regola il riscaldamento localmente, anche senza HA, usando il sensore e il relè di riscaldamento selezionati.

La soglia di commutazione evita accensioni troppo frequenti: un valore più alto significa meno commutazioni ma maggiore variazione di temperatura. Il riscaldamento si accende al massimo una volta al minuto e si spegne immediatamente.

Fuori casa mantiene la temperatura di assenza finché non viene annullato. La modalità autonoma mostra solo il termostato dopo un minuto senza HA.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Programma

![Programma](../images/wiki/help/day.it.svg)

Il programma contiene periodi per ogni giorno della settimana (Comfort, Eco, Notte). Al di fuori di questi periodi si applica la preimpostazione predefinita selezionata. Imposta le temperature delle preimpostazioni in Temperature.

Tocca un giorno o una barra per modificarli. In alternativa, usa un aiutante di programma di HA con dati aggiuntivi “preset: comfort, eco o sleep”.

<!-- /help:schedule -->
