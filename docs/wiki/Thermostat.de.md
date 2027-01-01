# Thermostat

Das Display regelt die Heizung selbst: Es misst mit einem Sensor und schaltet sein Relais, auch ohne Home Assistant.

## Einrichten

![Bereich Thermostat in HA Panel](../images/wiki/thermostat-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Thermostat**: einschalten.
2. **Heizung und Sensor**: das **Relais** für die Heizung und den **Sensor** wählen (Bluetooth-Sensor oder der des Displays).
3. **Zeitplan und Temperaturen**: Komfort, Eco, Nacht und Abwesend einstellen, dann den Wochenplan. Änderungen gelten sofort, nur das erste Einschalten wird gespeichert.

## Bluetooth-Sensoren
<a id="sensors"></a>

Das Display liest einen Bluetooth-Temperatursensor selbst mit, ohne Kopplung und ohne Proxy. Der Sensor muss in Home Assistant eingebunden sein und eines dieser Funkformate senden:

- **BTHome v2, unverschlüsselt** (HA-Integration *BTHome*)
- **SwitchBot-Thermometer** (HA-Integration *SwitchBot*)

Getestet mit **Shelly BLU H&T** und **SwitchBot Meter**. Andere Bluetooth-Sensoren in diesen Formaten sind ebenso kompatibel, zum Beispiel Thermometer mit BTHome-Firmware. Verschlüsselte BTHome-Sensoren (mit Schlüssel) und andere Formate kann das Display nicht lesen; die Auswahl zeigt sie deshalb nicht an. Bis zum ersten Funkwert nimmt das Display den Wert aus HA.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| seltener Relais-Klicken | größere **Schaltschwelle** |
| der eingebaute Sensor misst zu warm | **Temperaturkorrektur** unter *Hardware und Anwesenheit › Sensoren und Kamera* |
| im Urlaub weniger heizen | **Abwesend** bis zum Aufheben |
| dass die Heizung ohne HA weiterläuft | *Hardware und Anwesenheit › Lokale Steuerung › Bei HA-Ausfall* (die Heizung regelt ohnehin weiter) |
| denselben Plan auf mehreren Displays | Kopiersymbol der Karte |

## Im Detail

<!-- help:thermostat -->
<details><summary>Thermostat</summary>
<a id="thermostat"></a>

![Thermostat](../images/wiki/help/thermo.de.svg)

Das Display regelt selbst, auch ohne HA: Es misst mit dem gewählten Sensor und schaltet das Relais der Heizung.

Die Schaltschwelle verhindert ständiges Schalten: Größer = seltener, aber größere Schwankung. Eingeschaltet wird höchstens einmal pro Minute, ausgeschaltet sofort.

**Betrieb** (Karte *Jetzt*): Zeitplan folgt dem Wochenplan; Komfort, Eco, Nacht und Abwesend halten ihre Temperatur, bis wieder Zeitplan gewählt wird. *Alle abwesend* und *Alle auf Zeitplan* gelten für alle Displays mit Thermostat. Ob das Display bei HA-Ausfall die [Lokale Steuerung](Display-Settings.de.md#local-controls) öffnet, steht unter *Hardware und Anwesenheit › Lokale Steuerung › Bei HA-Ausfall*, nicht mehr beim Thermostat.

**Temperatur-Korrektur** (−10 bis +10 °C) gilt für den gewählten Sensor und nur im Thermostat. Für den eingebauten Sensor besser die [Temperaturkorrektur unter Hardware und Anwesenheit › Sensoren und Kamera](Features.md#hardware) nutzen: sie gilt auch für den Sensor in HA. Beide zusammen addieren sich.

</details>
<!-- /help:thermostat -->

<!-- help:schedule -->
<details><summary>Zeitplan</summary>
<a id="schedule"></a>

![Zeitplan](../images/wiki/help/day.de.svg)

Der Zeitplan besteht aus Blöcken je Wochentag (Komfort, Eco, Nacht). Außerhalb der Blöcke gilt die gewählte Voreinstellung. Die Temperaturen der Voreinstellungen stehen unter „Temperaturen“.

Tag oder Balken antippen zum Bearbeiten. Alternativ liest das Display einen Zeitplan-Helfer aus HA (Zusatzdaten „preset: comfort|eco|sleep“).

Zeitplan, Temperaturen und Regelung überträgt das Kopiersymbol der jeweiligen Karte auf andere Displays (gespeicherter Stand); Relais, Sensor und Temperatur-Korrektur bleiben am Gerät.

</details>
<!-- /help:schedule -->
