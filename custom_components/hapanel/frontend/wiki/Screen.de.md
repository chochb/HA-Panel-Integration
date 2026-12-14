# Bildschirmsteuerung

Das Display geht von selbst von **Dashboard** zu **Schoner** zu **Aus** und wacht bei Berührung wieder auf.

![Bildschirmzustände](../images/wiki/screen-states.svg)

## Einrichten

![Seite HA Panel, Bereich Bildschirm](../images/wiki/screen-setup.jpg)

1. In der Seitenleiste **HA Panel** öffnen, Display und den Bereich **Bildschirm** wählen.
2. Unter **Zeitablauf** den Bildschirm nach einer Weile **automatisch ausschalten** (optional).
3. Unter **Aufwecken** festlegen, was Berührung, Annäherung und Mitteilungen tun.
4. Den Bereich **Bildschirmschoner** öffnen und mit dem Schalter neben dem Seitentitel einschalten.
5. **Zeit bis Schoner** einstellen, z. B. 60 s.

> [!TIP]
> Unter **System › Verlauf** siehst du, was den Bildschirm ein- oder ausgeschaltet hat und warum.


## Android-Tablets: Display wirklich aus

Ab App 3.2.1b4. Shelly-Displays und das NSPanel Pro schalten das Display selbst ab. Auf anderen Android-Tablets dunkelt HA Panel nur ab, bis du es einmal am Tablet erlaubst:

1. Am Tablet: **HA-Panel-Einstellungen › Erweitert › Display wirklich ausschalten** → Android-Dialog bestätigen (Berechtigung *Bildschirm sperren*, ohne adb oder Root).
2. **Akku-Optimierung** an gleicher Stelle → *Uneingeschränkt*, damit die Verbindung zu Home Assistant bei Display aus bleibt.

Wecken: Ein/Aus-Taste, Home Assistant (Licht *Bildschirm*, Mitteilungen, Automationen) und der Näherungssensor, falls vorhanden. Ohne PIN/Muster entfällt die Sperre. Die Kamera-Bewegungserkennung pausiert bei Display aus (Android erlaubt die Kamera dann nicht).

## Typische Fälle

| Wenn … | dann … |
|---|---|
| niemand das Display berührt | Schoner nach der eingestellten Zeit |
| der Schoner lange genug läuft | geht der Bildschirm aus (*Automatisch ausschalten*) |
| jemand vorbeigeht | Schoner oder Dashboard (*Aufwecken › Annäherung*) |
| es klingelt | Dashboard: Automation mit `light.turn_on` |
| der Raum leer ist | Bildschirm aus: Automation mit `light.turn_off` |

<!-- help:timing -->
<a id="timing"></a>

## Zeitablauf

![Zeitablauf](../images/wiki/help/timeline.de.svg)

Ohne Berührung läuft das Display diese Stufen ab. Jede Berührung, Annäherung oder Mitteilung (je nach „Aufwecken“) setzt die Zeit zurück.

Bildschirmschoner: zeigt Uhr, Fotos oder eine Dashboard-Seite. Automatisch ausschalten: danach geht der Bildschirm aus; mit Schoner zählt die Zeit ab Beginn des Schoners.

Automationen können jederzeit eingreifen: Licht „Bildschirm“ aus = Bildschirm aus, an = Dashboard; Schalter „Bildschirmschoner“ an = Schoner sofort und gehalten.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Aufwecken

![Aufwecken](../images/wiki/help/wake.de.svg)

Was ein dunkles oder schonendes Display wieder holt. Ein Tippen beim Wecken löst nichts aus; Wischen wirkt sofort.

Annäherung und Mitteilung: „Bildschirmschoner“ holt den dunklen Bildschirm in den Schoner (ein laufender Schoner bleibt), „Dashboard“ beendet auch den Schoner. Wichtige Mitteilungen wecken immer ins Dashboard, unwichtige nie.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Helligkeit

![Helligkeit](../images/wiki/help/lux.de.svg)

Automatische Helligkeit folgt dem Lichtsensor des Displays: bis „Dunkel bis“ minimale Helligkeit, ab „Hell ab“ volle, dazwischen stufenlos.

Ohne Automatik bleibt die Helligkeit fest; einstellen über das Licht „Bildschirm“ in HA oder am Display.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Bei Anwesenheit

![Bei Anwesenheit](../images/wiki/help/presencescreen.de.svg)

Ergänzt den Zeitablauf um die Anwesenheit (Anwesenheit).

Bei Abwesenheit: nichts, Schoner oder Bildschirm aus. Solange jemand da ist: „Schoner“ = der Bildschirm geht nicht aus, „Dashboard“ = weder Schoner noch aus. Berührung und Automationen wirken weiter.

<!-- /help:presence -->

<details>
<summary>Automationen: Entitäten und ein Beispiel</summary>

Jedes Display hat zwei Steuerungen. In der Seitenleiste (**HA Panel** › Display) wählst du je Steuerung, ob sie auch
eine **Entität** ist (Gerätesymbol rechts in der Zeile). Beide sind standardmäßig Entitäten.

| Entität | Zustand | Einschalten | Ausschalten |
|---|---|---|---|
| Licht *Bildschirm* (`light.<display>_screen`) | an = etwas ist sichtbar (Dashboard **oder** Schoner); Helligkeit = Dashboard-Helligkeit | von aus: Dashboard; ein laufender Schoner bleibt | Bildschirm aus |
| Schalter *Bildschirmschoner* (`switch.<display>_screensaver`), nur wenn der Schoner eingeschaltet ist | an = Schoner sichtbar | zeigt den Schoner jetzt und **hält** ihn | Dashboard |

**Halten:** solange HA den Schoner eingeschaltet hat, geht der Bildschirm nicht automatisch aus. Eine Berührung zeigt das
Dashboard, nach *Zeit bis Schoner* kommt der Schoner zurück. Das Halten endet, wenn HA den Schalter oder das Licht
ausschaltet. Ein vom lokalen Timer gestarteter Schoner hält nicht.

Attribute: `bildschirmschoner` (Licht: Schoner sichtbar), `gehalten` (Schalter: gehalten), `ausloeser` (beide: was die
letzte Änderung ausgelöst hat: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Bad: Schoner, solange jemand da ist, aus, wenn der Raum leer ist
triggers:
  - trigger: state
    entity_id: binary_sensor.bathroom_occupancy
actions:
  - if: "{{ trigger.to_state.state == 'on' }}"
    then:
      - action: switch.turn_on
        target: { entity_id: switch.bathroom_shelly_wall_display_x2i_screensaver }
    else:
      - action: light.turn_off
        target: { entity_id: light.bathroom_shelly_wall_display_x2i_screen }
```

Klingel → `light.turn_on` (Dashboard). Abwesend → `light.turn_off`.

</details>

<details>
<summary>Alle Einstellungen</summary>

*Display* und *Schoner jetzt* (die Steuerungen oben) liegen unter *Übersicht* › *Jetzt*.

| Einstellung | Bedeutung |
|---|---|
| Zeit bis Schoner | Karte *Bildschirmschoner* (rechte Spalte), mit ihrem An/Aus-Schalter im Kartenkopf |
| Automatisch ausschalten | schaltet den Bildschirm nach *Zeit bis aus* ohne Berührung aus |
| Zeit bis aus | Wartezeit; mit Schoner ab dessen Start gezählt |
| Wecken per Berührung | eine Berührung schaltet den dunklen Bildschirm ein |
| Annäherung | nichts / Schoner / Dashboard |
| Mitteilung | nichts / Schoner / Dashboard; wichtige immer Dashboard |
| Automatische Helligkeit, Dunkel bis, Hell ab | Helligkeit aus dem Lichtsensor (unabhängig von *Automatisch ausschalten*) |

Karte *Bildschirmschoner* im Bereich *Bildschirm* (An/Aus-Schalter im Kartenkopf; Einstellungen nur, wenn eingeschaltet):
Inhalt, Uhr, Wetter, Fotoquellen, Info-Entitäten und Mediaplayer; Unterseiten *Uhr*, *Wetter*, *Info-Entitäten* und *Wiedergabe*; Karten *Gesten im Schoner*, *Helligkeit im Schoner* (0 = wie Dashboard) und *Anordnung*. Mit Fotos als Inhalt: Karten *Bildwechsel*, *Lesbarkeit*, *Wetter-Darstellung* und *Ausprobieren*.

</details>

<details>
<summary>Regeln im Detail</summary>

| Ereignis | Wirkung |
|---|---|
| Keine Berührung für *Zeit bis Schoner* | Dashboard → Schoner (wenn der Schoner an ist) |
| Keine Berührung für *Zeit bis aus* | Schoner (oder Dashboard ohne Schoner) → aus, nur mit *Automatisch ausschalten*. Mit Schoner zählt die Zeit ab dessen Start |
| Berührung | Dashboard (von aus nur mit *Wecken per Berührung*). Die weckende Berührung löst kein Tippen aus; Wischen wirkt sofort |
| Annäherung / Mitteilung | weckt zum gewählten Ziel: nichts, Schoner oder Dashboard. Wecken hebt den Zustand nur an, senkt ihn nie, und startet die Timer neu |
| Wichtige Mitteilung (`importance`/`priority` high oder max) | immer zum Dashboard; low/min wecken nie |

</details>

<details>
<summary>Geändert in 0.59.0</summary>

| Vorher | Jetzt |
|---|---|
| Auswahl *Bildschirmzustand* (aus/Schoner/an) | Licht *Bildschirm* + Schalter *Bildschirmschoner* |
| Tasten *Bildschirm wecken* / *Bildschirm schlafen legen* | `light.turn_on` / `light.turn_off` |
| Schalter *Bildschirmschoner aktiv* (war eigentlich Auto-Aus) | Seitenleisten-Einstellung *Automatisch ausschalten* |
| Schalter *Bei Annäherung wecken* | Auswahl *Annäherung* |
| Annäherung *Wecken* / *Wecken und Schoner beenden* | *Schoner* / *Dashboard* |
| Mitteilung wecken *immer/wichtig/nie* (nur App) | *Mitteilung* nichts/Schoner/Dashboard (Seitenleiste und App) |

Automationen, die die entfernten Entitäten nutzten, müssen angepasst werden.

</details>
