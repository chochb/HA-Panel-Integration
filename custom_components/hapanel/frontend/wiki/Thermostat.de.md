# Thermostat

Das Display regelt die Heizung selbst: Es misst mit einem Sensor und schaltet sein Relais, auch ohne Home Assistant.

## Einrichten

![Bereich Thermostat in HA Panel](../images/wiki/thermostat-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Thermostat**: einschalten.
2. **Sensor** wählen (Bluetooth-Sensor oder der des Displays) und das **Relais (Heizung)**.
3. **Temperaturen** einstellen (Komfort, Eco, Nacht, Abwesend).
4. **Zeitplan** einstellen, dann speichern.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| seltener Relais-Klicken | größere **Schaltschwelle** |
| der eingebaute Sensor misst zu warm | **Temperaturkorrektur** unter *Hardware › Sensoren* |
| im Urlaub weniger heizen | **Abwesend** bis zum Aufheben |
| dass die Heizung ohne HA weiterläuft | **Ohne HA eigenständig** |
| denselben Plan auf mehreren Displays | Kopiersymbol der Karte |

<!-- help:thermostat -->
<a id="thermostat"></a>

## Thermostat

![Thermostat](../images/wiki/help/thermo.de.svg)

Das Display regelt selbst, auch ohne HA: Es misst mit dem gewählten Sensor und schaltet das Relais der Heizung.

Die Schaltschwelle verhindert ständiges Schalten: Größer = seltener, aber größere Schwankung. Eingeschaltet wird höchstens einmal pro Minute, ausgeschaltet sofort.

Abwesend hält die Abwesend-Temperatur, bis es aufgehoben wird. „Ohne HA eigenständig“ zeigt nach 1 Minute ohne HA nur noch das Thermostat.

**Temperatur-Korrektur** (−10 bis +10 °C) gilt für den gewählten Sensor und nur im Thermostat. Für den eingebauten Sensor besser die [Temperaturkorrektur unter Hardware › Sensoren](Features.md#hardware) nutzen: sie gilt auch für den Sensor in HA. Beide zusammen addieren sich.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Zeitplan

![Zeitplan](../images/wiki/help/day.de.svg)

Der Zeitplan besteht aus Blöcken je Wochentag (Komfort, Eco, Nacht). Außerhalb der Blöcke gilt die gewählte Voreinstellung. Die Temperaturen der Voreinstellungen stehen unter „Temperaturen“.

Tag oder Balken antippen zum Bearbeiten. Alternativ liest das Display einen Zeitplan-Helfer aus HA (Zusatzdaten „preset: comfort|eco|sleep“).

<!-- /help:schedule -->

Zeitplan, Temperaturen und Regelung überträgt das Kopiersymbol der jeweiligen Karte auf andere Displays (gespeicherter Stand); Relais, Sensor und Temperatur-Korrektur bleiben am Gerät.
