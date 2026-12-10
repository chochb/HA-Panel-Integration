# Akkuautomatik (Tablets)

Hält einen Tablet-Akku zwischen **20 % und 80 %**, damit er durch Dauerladen nicht altert.

![Akkubereich](../images/wiki/battery-range.svg)

## Einrichten

1. In der Seitenleiste **HA Panel** öffnen, Tablet wählen, Bereich **Funktionen › Akkuautomatik** und einschalten.
2. Grenzen nach Wunsch anpassen (Laden an bei ≤ 20 %, aus bei ≥ 80 %).
3. **Laden steuern über** wählen: *Automatisch*, *Gerät* oder *Steckdose*.
4. Bei *Steckdose*: die Steckdose wählen, in der das Netzteil steckt.

> [!NOTE]
> Die Karte erscheint nur für Displays, die einen Akku melden. Shelly-Displays haben keinen.

## Typische Fälle

| Wenn … | dann … |
|---|---|
| das Tablet gerootet ist | *Gerät*: HA Panel stoppt das Laden von Android selbst, keine Zusatzhardware |
| es nicht gerootet ist | *Steckdose*: HA schaltet einen Zwischenstecker |
| der Akku unter 10 % fällt (Gerät) | schaltet die App das Laden ein, auch ohne Home Assistant |
| das Display 10 min getrennt ist (Steckdose) | wird die Steckdose eingeschaltet (Akku leer?) |
| du die Automatik ausschaltest | wird das Laden wieder eingeschaltet |

<details>
<summary>Steuerung über das Gerät: Voraussetzungen</summary>

Android hat **keine öffentliche Schnittstelle**, um das Laden zu stoppen. HA Panel nutzt einen Kernel-Ladeschalter unter
`/sys/class/power_supply` (z. B. `battery/charging_enabled`, `battery/input_suspend`, `battery/store_mode`), wie
*Advanced Charging Controller*. Schreiben braucht auf fast allen Geräten **root** (Abfrage über `su`). Ohne root zeigt
die Karte *nein (kein root)*: Steckdose nutzen oder die Ladegrenze des Herstellers (z. B. Samsung *Akku schützen* 85 %,
Pixel *Ladeoptimierung* 80 %).

</details>

<details>
<summary>Optionen und Entitäten</summary>

| Option | Wie |
|---|---|
| **Automatisch** (Standard) | Gerät, wenn möglich, sonst Steckdose |
| **Gerät** | Androids eigenes Laden wird gestoppt und gestartet |
| **Steckdose** | `switch`, `input_boolean`, `light` oder `fan` |

Entitäten für eigene Automationen: `sensor.<display>_battery`, `binary_sensor.<display>_charging`.
Seit App 2.47 / Integration 2.4.0.

</details>
