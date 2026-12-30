# Bildschirmsteuerung

Das Display geht von selbst vom **Dashboard** zum **Bildschirmschoner** und dann auf **Aus** und wacht bei Berührung, Annäherung oder Mitteilungen wieder auf.

![Bildschirmzustände](../images/wiki/screen-states.de.svg)

## Einrichten

![Bereich Bildschirm in HA Panel](../images/wiki/screen-setup.de.jpg)

1. **HA Panel** in der HA-Seitenleiste › Display wählen › Bereich **Bildschirm**.
2. **Ohne Berührung**: *Schoner nach* und optional *Bildschirm automatisch aus*.
3. **Aufwecken und wach halten**: was Berührung, Annäherung, Mitteilungen und Anwesenheit bewirken, siehe [Anwesenheit](Presence.md).
4. **Helligkeit**: automatisch nach dem Lichtsensor oder fest.

Der Bildschirmschoner hat einen eigenen Bereich, siehe [Bildschirmschoner](Screensaver.md). **System › Verlauf** zeigt, was den Bildschirm ein- oder ausgeschaltet hat und warum.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| dass der Bildschirm dunkel wird, wenn ihn niemand nutzt | *Ohne Berührung* › **Bildschirm automatisch aus** |
| den Schoner, wenn jemand vorbeigeht | *Aufwecken und wach halten* › **Annäherung** = Bildschirmschoner |
| das Dashboard, wenn es klingelt | Automation: `light.turn_on` auf `light.<display>_screen` |
| Bildschirm aus, wenn der Raum leer ist | *Aufwecken und wach halten* oder Automation `light.turn_off` |
| nachts keinen dunklen Bildschirm, nur den Schoner | *Bildschirm automatisch aus* aus, Schoner an |

## Im Detail

<!-- help:timing -->
<details><summary>Ohne Berührung</summary>
<a id="timing"></a>

![Ohne Berührung](../images/wiki/help/timeline.de.svg)

Ohne Bedienung geht das Display vom Dashboard zum Schoner und dann aus. Die Zeitleiste oben in der Karte zeigt die eingestellten Zeiten.

*Schoner nach*: Wartezeit bis zum Schoner (nur wenn der Schoner an ist). *Bildschirm automatisch aus* schaltet danach ab; *Aus nach* zählt ab dem Beginn des Schoners, ohne Schoner ab der letzten Berührung.

Automationen können jederzeit eingreifen: Licht *Bildschirm* aus = Bildschirm aus, an = Dashboard; Schalter *Bildschirmschoner* an = Schoner starten und halten.

</details>
<!-- /help:timing -->

<!-- help:wake -->
<details><summary>Aufwecken und wach halten</summary>
<a id="wake"></a>
<a id="presence"></a>

![Aufwecken und wach halten](../images/wiki/help/wake.de.svg)

![Aufwecken und wach halten](../images/wiki/help/presencescreen.de.svg)

Was einen dunklen Bildschirm weckt oder den Schoner beendet. Das weckende Tippen löst nichts aus; Wischen wirkt sofort.

*Annäherung* und *Mitteilung*: **Schoner** weckt einen dunklen Bildschirm zum Schoner und lässt einen laufenden Schoner stehen, **Dashboard** beendet auch den Schoner. Wichtige Mitteilungen zeigen immer das Dashboard, unwichtige wecken nie.

Mit Anwesenheit (Bereich **Hardware und Anwesenheit**): *Solange jemand da ist* = nichts, Schoner (der Bildschirm geht nicht aus) oder Dashboard (weder Schoner noch aus). *Wenn niemand da ist* = nichts, Schoner oder Bildschirm aus.

*Nach dem Aufwachen*: War der Bildschirm länger als 10 s aus, zeigt das Dashboard diese Seite.

</details>
<!-- /help:wake -->

<!-- help:brightness -->
<details><summary>Helligkeit</summary>
<a id="brightness"></a>

![Helligkeit](../images/wiki/help/lux.de.svg)

*Automatische Helligkeit* folgt dem Lichtsensor: bis *Minimal bis* minimale, ab *Voll ab* volle Helligkeit, dazwischen stufenlos.

Ohne Automatik gilt der Regler *Helligkeit* (1–100 %); er stellt das Licht *Bildschirm* direkt ein.

*Im Schoner*: eigene Helligkeit, solange der Schoner läuft; 0 = wie im Dashboard.

</details>
<!-- /help:brightness -->

<details>
<summary>Entitäten für Automationen</summary>

| Entität | Zustand | Einschalten | Ausschalten |
|---|---|---|---|
| Licht *Bildschirm* (`light.<display>_screen`) | an = Dashboard oder Schoner sichtbar; Helligkeit = Dashboard-Helligkeit | aus Aus: Dashboard; ein laufender Schoner bleibt | Bildschirm aus |
| Schalter *Bildschirmschoner* (`switch.<display>_screensaver`) | an = Schoner sichtbar | zeigt den Schoner sofort und **hält** ihn | Dashboard |

**Halten**: Solange HA den Schoner eingeschaltet hat, geht der Bildschirm nicht von selbst aus. Eine Berührung zeigt das Dashboard, nach *Schoner nach* kommt der Schoner zurück. Das Halten endet, wenn HA den Schalter oder das Licht ausschaltet.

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
| keine Berührung für *Schoner nach* | Dashboard → Schoner (wenn an) |
| keine Berührung für *Aus nach* | → aus (nur mit *Bildschirm automatisch aus*) |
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
