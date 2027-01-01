# Thermostaat

Het scherm regelt de verwarming zelf: het meet met een sensor en schakelt zijn relais, ook zonder Home Assistant.

## Instellen

![Gebied Thermostaat in HA Panel](../images/wiki/thermostat-setup.nl.jpg)

1. **HA Panel** › display › gebied **Thermostaat**: aanzetten.
2. **Verwarming en sensor**: kies het **relais** voor de verwarming en de **sensor** (Bluetooth-sensor of die van het display).
3. **Schema en temperaturen**: Comfort, Eco, Nacht en Afwezig instellen, daarna het weekplan. Wijzigingen gelden meteen; alleen het eerste inschakelen wordt opgeslagen.

## Bluetooth-sensoren
<a id="sensors"></a>

Het display leest een Bluetooth-temperatuursensor zelf mee, zonder koppelen en zonder proxy. De sensor moet in Home Assistant zijn toegevoegd en een van deze formaten uitzenden:

- **BTHome v2, onversleuteld** (HA-integratie *BTHome*)
- **SwitchBot-thermometers** (HA-integratie *SwitchBot*)

Getest met **Shelly BLU H&T** en **SwitchBot Meter**. Andere Bluetooth-sensoren in deze formaten zijn ook compatibel, bijvoorbeeld thermometers met BTHome-firmware. Versleutelde BTHome-sensoren (met sleutel) en andere formaten kan het display niet lezen; de lijst toont ze daarom niet. Tot de eerste radiometing gebruikt het display de waarde uit HA.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| minder relaisklikken | grotere **Schakeldrempel** |
| de ingebouwde sensor meet te warm | **Temperatuurcorrectie** onder *Hardware en aanwezigheid › Sensoren en camera* |
| minder verwarmen tijdens vakantie | **Afwezig** tot opheffen |
| dat verwarmen doorgaat als HA uit is | *Hardware en aanwezigheid › Lokale bediening › Als HA uitvalt* (de verwarming regelt sowieso door) |
| hetzelfde schema op meerdere displays | kopieerpictogram van de kaart |

## In detail

<!-- help:thermostat -->
<details><summary>Thermostaat</summary>
<a id="thermostat"></a>

![Thermostaat](../images/wiki/help/thermo.nl.svg)

Het display regelt de verwarming lokaal, ook zonder HA, met de gekozen sensor en het verwarmingsrelais.

De schakeldrempel voorkomt voortdurend schakelen: een grotere waarde betekent minder schakelen maar grotere temperatuurschommelingen. De verwarming schakelt hooguit één keer per minuut in en direct uit.

**Werking** (kaart *Nu*): Schema volgt het weekplan; Comfort, Eco, Nacht en Afwezig houden hun temperatuur tot weer Schema wordt gekozen. *Allemaal afwezig* en *Allemaal op schema* gelden voor alle displays met thermostaat. Of het display bij uitval van HA de [lokale bediening](Display-Settings.nl.md#local-controls) opent, stel je in onder *Hardware en aanwezigheid › Lokale bediening › Als HA uitvalt*, niet meer bij de thermostaat.

De **temperatuurcorrectie** (−10 tot +10 °C) geldt voor de gekozen sensor en alleen in de thermostaat. Gebruik voor de ingebouwde sensor liever de [temperatuurcorrectie onder Hardware en aanwezigheid › Sensoren en camera](Features.md#hardware): die geldt ook voor de sensor in HA. Beide tellen op.

</details>
<!-- /help:thermostat -->

<!-- help:schedule -->
<details><summary>Schema</summary>
<a id="schedule"></a>

![Schema](../images/wiki/help/day.nl.svg)

Het schema bevat periodes per weekdag (Comfort, Eco, Nacht). Buiten deze periodes geldt de gekozen standaardpreset. Stel presettemperaturen in onder Temperaturen.

Tik op een dag of balk om te bewerken. Je kunt ook een HA-schemahelper gebruiken met extra gegevens “preset: comfort|eco|sleep”.

Het kopieersymbool van elke kaart kopieert schema, temperaturen en regeling naar andere displays (opgeslagen stand); relais, sensor en temperatuurcorrectie blijven bij het apparaat.

</details>
<!-- /help:schedule -->
