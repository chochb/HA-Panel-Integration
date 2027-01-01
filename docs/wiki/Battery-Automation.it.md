# Automazione batteria (tablet)

Tiene la batteria di un tablet tra **20 % e 80 %**, così non invecchia per la ricarica continua.

![Intervallo batteria](../images/wiki/battery-range.it.svg)

## Configurazione

1. **HA Panel** › tablet › area **Batteria**, card *Automazione batteria*: attivala.
2. Regola i limiti se vuoi (ricarica attiva a ≤ 20 %, spenta a ≥ 80 %).
3. Scegli **Controlla la ricarica tramite**: *Automatico*, *Dispositivo* o *Presa*.
4. Con *Presa*: scegli la presa a cui è collegato l’alimentatore.

> [!NOTE]
> La card compare solo per i display che segnalano una batteria. I display Shelly non ne hanno.

## Casi tipici

| Se … | allora … |
|---|---|
| il tablet ha il root | *Dispositivo*: HA Panel ferma da solo la ricarica di Android, senza hardware extra |
| non ha il root | *Presa*: HA comanda una presa smart |
| la batteria scende sotto il 10 % (Dispositivo) | l’app attiva la ricarica, anche senza Home Assistant |
| il display è scollegato per 10 min (Presa) | la presa viene accesa (batteria scarica?) |
| disattivi l’automazione | la ricarica viene riattivata |

## Nel dettaglio

<!-- help:limits -->
<details><summary>Automazione batteria</summary>
<a id="limits"></a>

![Automazione batteria](../images/wiki/help/battery.it.svg)

Per display con batteria in uso continuo (tablet). La batteria oscilla tra due limiti invece di restare sempre al 100 %. Sotto il 10 % il display carica sempre. La card *Batteria* mostra il livello, i limiti come barra e l’ultima commutazione.

Dispositivo: HA Panel spegne la ricarica nel dispositivo stesso. Android lo consente solo con root (accesso completo al sistema); la maggior parte dei tablet non ce l'ha. Presa: una presa comandabile stacca l'alimentatore. Automatico: dispositivo se possibile, altrimenti presa.

Se il display non risponde: se il display non risponde più (batteria scarica?), HA accende la presa dopo l'attesa. Disattivando l'automazione la ricarica viene riattivata.

</details>
<!-- /help:limits -->

<details>
<summary>Controllo dal dispositivo: requisiti</summary>

Android **non ha API pubbliche** per fermare la ricarica. HA Panel usa un interruttore di ricarica del kernel in
`/sys/class/power_supply` (es. `battery/charging_enabled`, `battery/input_suspend`, `battery/store_mode`), come
*Advanced Charging Controller*. Scriverlo richiede **root** su quasi tutti i dispositivi (richiesto via `su`). Senza root
la card mostra *no (niente root)*: usa una presa o il limite di ricarica del produttore (es. Samsung *Proteggi batteria*
85 %, Pixel *Ottimizzazione ricarica* 80 %).

</details>

<details>
<summary>Opzioni ed entità</summary>

| Opzione | Come |
|---|---|
| **Automatico** (predefinito) | dispositivo se possibile, altrimenti la presa |
| **Dispositivo** | la ricarica di Android viene fermata e riavviata |
| **Presa** | `switch`, `input_boolean`, `light` o `fan` |

Entità per le tue automazioni: `sensor.<display>_battery`, `binary_sensor.<display>_charging`.

</details>
