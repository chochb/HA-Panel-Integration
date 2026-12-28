# Bildschirmsteuerung

Das Display geht von selbst vom **Dashboard** zum **Bildschirmschoner** und dann auf **Aus** und wacht bei Berührung, Annäherung oder Mitteilungen wieder auf.

![Bildschirmzustände](../images/wiki/screen-states.de.svg)

## Einrichten

![Bereich Bildschirm in HA Panel](../images/wiki/screen-setup.de.jpg)

1. **HA Panel** in der HA-Seitenleiste › Display wählen › Bereich **Bildschirm**.
2. **Zeitablauf**: Bildschirm nach einer Weile **automatisch ausschalten** (optional).
3. **Aufwecken**: festlegen, was Berührung, Annäherung und Mitteilungen bewirken.
4. **Bei Anwesenheit** (optional): auf Personen im Raum reagieren, siehe [Anwesenheit](Presence.md).
5. **Helligkeit**: fest oder nach dem Lichtsensor.

Der Bildschirmschoner hat einen eigenen Bereich, siehe [Bildschirmschoner](Screensaver.md). **System › Verlauf** zeigt, was den Bildschirm ein- oder ausgeschaltet hat und warum.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| dass der Bildschirm dunkel wird, wenn ihn niemand nutzt | *Zeitablauf* › **Automatisch ausschalten** |
| den Schoner, wenn jemand vorbeigeht | *Aufwecken* › **Annäherung** = Bildschirmschoner |
| das Dashboard, wenn es klingelt | Automation: `light.turn_on` auf `light.<display>_screen` |
| Bildschirm aus, wenn der Raum leer ist | *Bei Anwesenheit* oder Automation `light.turn_off` |
| nachts keinen dunklen Bildschirm, nur den Schoner | *Automatisch ausschalten* aus, Schoner an |

<!-- help:timing -->
<a id="timing"></a>

## Zeitablauf

![Zeitablauf](../images/wiki/help/timeline.de.svg)

Ohne Bedienung durchläuft das Display diese Stufen. Berührung, Annäherung oder Mitteilungen starten die Zeit je nach *Aufwecken* neu.

*Automatisch ausschalten* schaltet den Bildschirm nach *Zeit bis Aus* ab; mit Schoner zählt die Zeit ab dessen Beginn. Automationen können jederzeit eingreifen: Licht *Bildschirm* aus = Bildschirm aus, an = Dashboard; Schalter *Bildschirmschoner* an = Schoner starten und halten.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Aufwecken

![Aufwecken](../images/wiki/help/wake.de.svg)

Was einen dunklen Bildschirm weckt oder den Schoner beendet. Das weckende Tippen löst nichts aus; Wischen wirkt sofort.

*Annäherung* und *Mitteilung*: **Bildschirmschoner** weckt einen dunklen Bildschirm zum Schoner und lässt einen laufenden Schoner stehen, **Dashboard** beendet auch den Schoner. Wichtige Mitteilungen zeigen immer das Dashboard, unwichtige wecken nie.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Helligkeit

![Helligkeit](../images/wiki/help/lux.de.svg)

Automatische Helligkeit folgt dem Lichtsensor: unter der Dunkel-Schwelle das Minimum, über der Hell-Schwelle volle Helligkeit, dazwischen fließend. Ohne Automatik bleibt die Helligkeit fest; ändern über das Licht *Bildschirm* in Home Assistant oder am Display.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Bei Anwesenheit

![Anwesenheit](../images/wiki/help/presencescreen.de.svg)

Wenn niemand da ist: nichts, Schoner oder Bildschirm aus. Solange jemand da ist: *Bildschirmschoner* = der Bildschirm geht nicht aus, *Dashboard* = weder Schoner noch aus. Berührung und Automationen wirken weiter.

<!-- /help:presence -->

## Im Detail

<details>
<summary>Entitäten für Automationen</summary>

| Entität | Zustand | Einschalten | Ausschalten |
|---|---|---|---|
| Licht *Bildschirm* (`light.<display>_screen`) | an = Dashboard oder Schoner sichtbar; Helligkeit = Dashboard-Helligkeit | aus Aus: Dashboard; ein laufender Schoner bleibt | Bildschirm aus |
| Schalter *Bildschirmschoner* (`switch.<display>_screensaver`) | an = Schoner sichtbar | zeigt den Schoner sofort und **hält** ihn | Dashboard |

**Halten**: Solange HA den Schoner eingeschaltet hat, geht der Bildschirm nicht von selbst aus. Eine Berührung zeigt das Dashboard, nach *Zeit bis Schoner* kommt der Schoner zurück. Das Halten endet, wenn HA den Schalter oder das Licht ausschaltet.

Attribute: `bildschirmschoner` (Licht: Schoner sichtbar), `gehalten` (Schalter: gehalten), `ausloeser` (was zuletzt geschaltet hat: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Bad: Schoner, solange jemand da ist, aus, wenn der Raum leer ist
triggers:
  - trigger: state
    entity_id: binary_sensor.bad_belegung
actions:
  - if: "{{ trigger.to_state.state == 'on' }}"
    then:
      - action: switch.turn_on
        target: { entity_id: switch.bad_shelly_wall_display_x2i_screensaver }
    else:
      - action: light.turn_off
        target: { entity_id: light.bad_shelly_wall_display_x2i_screen }
```

</details>

<details>
<summary>Regeln</summary>

| Ereignis | Wirkung |
|---|---|
| keine Berührung für *Zeit bis Schoner* | Dashboard → Schoner (wenn an) |
| keine Berührung für *Zeit bis Aus* | → aus (nur mit *Automatisch ausschalten*) |
| Berührung | Dashboard (aus Aus nur mit *Berührung* an) |
| Annäherung / Mitteilung | weckt zum gewählten Ziel; hebt den Zustand nur an, senkt ihn nie |
| wichtige Mitteilung (`importance`/`priority` high oder max) | immer Dashboard; low/min wecken nie |

</details>

<details>
<summary>Android-Tablets: Display wirklich aus</summary>

Shelly-Displays und das NSPanel Pro schalten das Display selbst aus. Andere Tablets dunkeln nur ab, bis du es einmal am Tablet erlaubst:

1. **HA-Panel-Einstellungen › System › Wartung und Erweitert › Display wirklich ausschalten** → Android-Dialog bestätigen (*Bildschirm sperren*, kein adb oder Root).
2. **Akku-Optimierung** dort → *Uneingeschränkt*, damit die Verbindung bei dunklem Display bleibt.

Aufwecken dann per Ein/Aus-Taste, Home Assistant und Näherungssensor, falls vorhanden. Die Kamera-Bewegungserkennung pausiert, solange das Display aus ist.

</details>
