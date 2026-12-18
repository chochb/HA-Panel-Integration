# Thermostat

Das Display regelt die Heizung selbst: Es misst mit einem Sensor und schaltet sein Relais, auch ohne Home Assistant.

## Einrichten

1. Öffne **HA Panel** in der Seitenleiste, wähle das Display, Bereich **Thermostat**, und schalte es ein.
2. Wähle den **Sensor** (Bluetooth-Sensor oder den des Displays) und das **Relais** der Heizung.
3. Stelle **Temperaturen** und **Zeitplan** ein.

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
