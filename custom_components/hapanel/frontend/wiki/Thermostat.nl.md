# Thermostaat

Het scherm regelt de verwarming zelf: het meet met een sensor en schakelt zijn relais, ook zonder Home Assistant.

## Instellen

![Gebied Thermostaat in HA Panel](../images/wiki/thermostat-setup.nl.jpg)

1. **HA Panel** › display › gebied **Thermostaat**: aanzetten.
2. Kies de **sensor** (Bluetooth-sensor of die van het display) en het **Verwarmingsrelais**.
3. Stel de **Temperaturen** in (Comfort, Eco, Nacht, Afwezig).
4. Stel het **Schema** in en sla op.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| minder relaisklikken | grotere **Schakeldrempel** |
| de ingebouwde sensor meet te warm | **Temperatuurcorrectie** onder *Hardware › Sensoren* |
| minder verwarmen tijdens vakantie | **Afwezig** tot opheffen |
| dat verwarmen doorgaat als HA uit is | **Zelfstandig zonder HA** |
| hetzelfde schema op meerdere displays | kopieerpictogram van de kaart |

<!-- help:thermostat -->
<a id="thermostat"></a>

## Thermostaat

![Thermostaat](../images/wiki/help/thermo.nl.svg)

Het display regelt de verwarming lokaal, ook zonder HA, met de gekozen sensor en het verwarmingsrelais.

De schakeldrempel voorkomt voortdurend schakelen: een grotere waarde betekent minder schakelen maar grotere temperatuurschommelingen. De verwarming schakelt hooguit één keer per minuut in en direct uit.

Afwezig houdt de afwezigheidstemperatuur aan tot dit wordt opgeheven. Zelfstandige modus toont na één minuut zonder HA alleen nog de thermostaat.

De **temperatuurcorrectie** (−10 tot +10 °C) geldt voor de gekozen sensor en alleen in de thermostaat. Gebruik voor de ingebouwde sensor liever de [temperatuurcorrectie onder Hardware › Sensoren](Features.md#hardware): die geldt ook voor de sensor in HA. Beide tellen op.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Schema

![Schema](../images/wiki/help/day.nl.svg)

Het schema bevat periodes per weekdag (Comfort, Eco, Nacht). Buiten deze periodes geldt de gekozen standaardpreset. Stel presettemperaturen in onder Temperaturen.

Tik op een dag of balk om te bewerken. Je kunt ook een HA-schemahelper gebruiken met extra gegevens “preset: comfort|eco|sleep”.

<!-- /help:schedule -->

Het kopieersymbool van elke kaart kopieert schema, temperaturen en regeling naar andere displays (opgeslagen stand); relais, sensor en temperatuurcorrectie blijven bij het apparaat.
