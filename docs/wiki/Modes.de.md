# Modi

Ein Modus ist ein **Satz von Einstellungen**, den du mit einem Tipp umschaltest, ähnlich wie Fokus auf dem iPhone: *Nicht stören* schaltet Mitteilungen und Tippton stumm und pausiert die Sprache, *Schlafen* macht das Display dunkel und leise. Ein Modus speichert nur, was **von Standard abweicht**; zurück zu Standard stellt alles wieder her.

![Seitentitel mit Modus-Pille](../images/wiki/modes-pills.de.jpg)

## Einrichten

![Bereich Modi in HA Panel](../images/wiki/modes-setup.de.jpg)

1. **HA Panel** › Display › Bereich **Modi**.
2. **Aktiver Modus**: einen Modus sofort einschalten (weitere Wege unten).
3. **Modi**: einen Modus antippen oder **＋ Neuer Modus**, um ihn zu bearbeiten. Alle Bereiche zeigen dann die Einstellungen dieses Modus; ein geänderter Wert gilt **nur in diesem Modus** (● markiert eine Abweichung, ↺ setzt auf Standard zurück). **Fertig** im Banner verlässt ihn.
4. Optional: dem Modus einen **Zeitplan** geben (seine Übersicht), dann schaltet er von selbst.

Die **Modus-Pille** neben dem Seitentitel öffnet die Einstellungen eines Modus aus jedem Bereich; sie schaltet ihn nicht ein.

Name, Symbol, Farbe und Zeitplan gelten für alle Displays; was ein Modus umstellt und das Umschalten gelten je Display. Der Kopierknopf im Banner überträgt einen Modus auf andere Displays.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| nachts dunkel und still | *Schlafen* mit Zeitplan, z. B. 22:00–07:00 |
| keine Banner während eines Films | *Nicht stören* für 3 Stunden (*Übersicht › Jetzt › Für eine Zeit*) |
| das Schlafzimmer-Display dunkel, wenn ich ins Bett gehe | Automation mit `hapanel.set_mode` (Beispiel unten) |
| dass ein Timer bei *Schlafen* still bleibt | in *Schlafen*: **Klingelt auf** *Nirgends* (Karte *Timer · Klingeln*) |
| den aktiven Modus im Bildschirmschoner sehen | *Timer & Live-Aktivitäten* › *Im Bildschirmschoner* › **Modus-Symbol** |

## Modus umschalten

- **Übersicht › Jetzt**: *Modus*, optional *Für eine Zeit* (1, 3 oder 8 Stunden, danach zurück zu Standard).
- **Am Display**: Einstellungsseite › Bildschirm › Modus, oder eine Taste/Geste mit *Modus*.
- **Entität**: Auswahl *Modus* des Displays, z. B. im Dashboard.
- **Zeitplan**: ein Zeitplan-Helfer am Modus; beginnt ein Block, schaltet der Modus ein, an seinem Ende zurück zu Standard.
- **Automation**:

```yaml
action: hapanel.set_mode
data:
  area_id: schlafzimmer
  mode: Schlafen       # Name oder ID des Modus, "Standard" schaltet zurück
  duration: "08:00:00" # optional; oder until: "2026-12-14 07:00:00"
```

## Im Detail

<a id="more"></a>
<details>
<summary>Was die Zeilen zeigen, „Weitere Einstellungen des Modus“</summary>

![Einstellungen des Modus Schlafen](../images/wiki/modes-layer.de.jpg)

| Zeile zeigt | Bedeutung |
|---|---|
| ● und ↺ | der Modus setzt einen eigenen Wert |
| *Standard: …* ohne ● | der Modus kann die Einstellung ändern, nutzt aber den angezeigten Standardwert |
| nichts unter dem Namen | kein Modus kann das ändern; eine Änderung gilt überall |

Die **Übersicht** des Modus enthält Name, Symbol, Farbe, Zeitplan, *Modus löschen* und eine Liste aller Abweichungen. Moduseinstellungen ohne eigene Zeile in einem Bereich (z. B. *Mitteilungen stumm* oder die Schoner-Werte, solange der Schoner bei Standard aus ist) stehen in der Karte **Weitere Einstellungen des Modus**.

</details>

<details>
<summary>Was ein Modus ändern kann</summary>

| Bereich | Einstellungen |
|---|---|
| Bildschirm | Helligkeit, automatische Helligkeit, automatisch aus und Zeit, Wecken per Berührung/Annäherung, Startseite |
| Bildschirmschoner | an/aus, Inhalt, Zeit, Helligkeit, Bildwechsel, Wetter-Effekte |
| Mitteilungen | Aktion, stumm, Live-Badges, Live-Badges im Schoner |
| Ton und Sprache | Tippton, Sprachassistent, Aktivwort, Ton beim Aktivwort, Ton nach dem Sprechen, Sprache pausiert, Klingelt auf, Klingelton, Klingeldauer, Klingellautstärke (Timer) |
| Aussehen | Hell/Dunkel, Theme, Titelleiste, Dashboard |
| Anwesenheit | was der Bildschirm tut, wenn jemand kommt oder geht |

Tasten und Gesten sind in jedem Modus gleich.

**Sprache pausiert** statt *Sprachassistent aus*: Das Display hört nicht zu, spielt keinen Ton und zeigt keinen Leuchtrand, aber Satellit und ESPHome-Gerät bleiben bestehen, beim Fortsetzen ist keine Einrichtung nötig. Ansagen und Timer laufen weiter. *Nicht stören* und *Schlafen* nutzen das.

**Timer klingeln in jedem Modus**, wie ein Wecker: Ein abgelaufener Timer klingelt und weckt das Display auch bei stummen Mitteilungen, so wie unter *Klingelt auf* eingestellt. Ab Werk ändern *Nicht stören* und *Schlafen* daran nichts. In der Karte *Timer · Klingeln* kann ein Modus **Klingelt auf** (*Nirgends*: Display und Lautsprecher still, die Meldung kommt trotzdem; *Display*: der Lautsprecher bleibt still; *Lautsprecher*; *Beide*), **Klingelton**, **Klingeldauer** und **Klingellautstärke** anders setzen, z. B. *Schlafen*: leiser und kurz. Die Zeilen sehen im Modus aus wie in *Standard*, mit ● und ↺. Endet der Modus, gilt wieder *Standard*.

</details>
