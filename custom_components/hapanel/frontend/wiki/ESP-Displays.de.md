# ESP-Displays (experimentell)

HA Panel läuft auch auf ESP32-Touch-Displays. Sie bekommen die Firmware **HA Panel ESP** (ESPHome + LVGL); die Integration übersetzt ein bestehendes Dashboard in Kacheln und schickt es ans Display. Einen eigenen Dashboard-Baukasten gibt es nicht.

> [!WARNING]
> Frühe Entwicklung: bisher nur am virtuellen Display getestet. Geplantes Board: Guition ESP32-S3-4848S040 (480 × 480).

## Einrichten

1. HA-Panel-ESP-Firmware flashen und das Display in Home Assistant hinzufügen (ESPHome).
2. ESPHome-Gerät › **Konfigurieren** › **Dem Gerät erlauben, Home-Assistant-Aktionen auszuführen** einschalten (fürs Tippen nötig).
3. Seitenleiste **HA Panel** › **ESP-Displays** › **Dashboard** und **Ansicht** wählen (*Alle Ansichten* = jede Ansicht wird zu Seiten zum Wischen).

## Was übertragen wird

| Dashboard | Am Display |
|---|---|
| Kachel-, Entität-, Taste-, Licht-, Sensor-Karten … und Custom Cards mit `entity` | eine Kachel |
| Entitäten- und Glance-Karten | je Zeile eine Kachel, der Titel als Überschrift |
| Überschrift-Karte | Überschrift über die ganze Breite |
| Raster, vertikaler/horizontaler Stapel, bedingte Karte | ihre Karten |
| Alles andere (Markdown, Verläufe, Bilder …) | steht unter **Nicht übertragen** |

Lichter und Schalter schalten per Tippen; dimmbare Lichter bekommen einen Schieber (zwei Spalten). Szenen und Skripte laufen per Tippen. Andere Entitäten zeigen ihren Zustand. Änderungen am Dashboard kommen von selbst aufs Display.

## Nur fürs ESP-Display anpassen

Unter **Kacheln anpassen** je Entität: **Breite**, **Name** oder **Ausblenden**. Das Dashboard selbst bleibt unverändert. Ausgeblendetes steht unter **Ausgeblendet** (**Wieder zeigen**). Antippen einer Kachel in der **Vorschau** springt zu ihrer Zeile.
