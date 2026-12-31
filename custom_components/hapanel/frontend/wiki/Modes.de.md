# Modi

Ein Modus ist ein **Satz von Einstellungen**, den du mit einem Tipp umschaltest, ähnlich wie Fokus auf dem iPhone: *Nicht stören* schaltet Mitteilungen und Tippton stumm und pausiert die Sprache, *Schlafen* macht das Display dunkel und leise. Ein Modus speichert nur, was **von Standard abweicht**; zurück zu Standard stellt alles wieder her.

![Modus und Benutzer am Display](../images/wiki/a/a-modes.webp)

1. Der Kreis zeigt den Modus (farbiger Ring mit kleinem Symbol) und den Benutzer (Bild in der Mitte), hier im Bildschirmschoner als Feld der Anordnung.
2. Antippen öffnet *Modus und Benutzer*: Modus oder Benutzer direkt wählen.

## Einrichten

![Bereich Benutzer und Modi in HA Panel](../images/wiki/modes-setup.de.jpg)

1. **HA Panel** › Display › **Benutzer und Modi** (unter *Funktionen*), Karten *Jetzt*, *Modi* und *Umschalten*. *Jetzt* steht auch in der *Übersicht*.
2. **Jetzt**: den aktiven Modus sofort wechseln, optional *Zurück zu Standard* in 1, 3 oder 8 Stunden (weitere Wege unten).
3. **Modi**: bei einem Modus **Bearbeiten** oder **＋ Neuer Modus**. Sein Fenster zeigt *Allgemein* (Name, Symbol, Farbe), *Automatisch einschalten* (Zeitplan) und *Anders als Standard*: alles, was der Modus an diesem Display anders setzt (↺ = wie Standard). Die Einstellungen sind nach Bereichen gruppiert; jede Gruppe zeigt *x von y anders als Standard* und klappt auf. Haken setzen nimmt eine Einstellung in den Modus auf, Haken entfernen nimmt sie heraus.
4. Optional: **In den Bereichen bearbeiten** zeigt alle Bereiche mit den Werten dieses Modus; ein geänderter Wert gilt **nur in diesem Modus** (● markiert eine Abweichung). **Fertig** in der Leiste verlässt ihn.

Das **Umschalt-Symbol** in der Kopfzeile (links neben dem Wiki-Buch) führt aus jedem Bereich dorthin: Modus oder Benutzer wählen, um seine Werte zu sehen und zu ändern. Es schaltet nichts ein.

Name, Symbol, Farbe und Zeitplan gelten für alle Displays; was ein Modus umstellt und das Umschalten gelten je Display. Der Kopierknopf im Fenster des Modus überträgt ihn auf andere Displays.

## Typische Fälle

| Ich möchte … | Einstellung |
|---|---|
| nachts dunkel und still | *Schlafen* mit Zeitplan, z. B. 22:00–07:00 |
| keine Banner während eines Films | *Nicht stören* für 3 Stunden (*Übersicht › Jetzt › Zurück zu Standard*) |
| das Schlafzimmer-Display dunkel, wenn ich ins Bett gehe | Automation mit `hapanel.set_mode` (Beispiel unten) |
| dass ein Timer bei *Schlafen* still bleibt | in *Schlafen*: **Klingelt auf** *Nirgends* (Karte *Timer · Klingeln*) |
| den aktiven Modus im Bildschirmschoner sehen | *Bildschirmschoner* › *Inhalte* › *Live-Aktivitäten* › **Modus-Symbol** |

## Im Detail

<details><summary>Modus umschalten</summary>
<a id="switch"></a>

- **Benutzer und Modi › Jetzt** (auch *Übersicht*): *Aktiver Modus*, optional *Zurück zu Standard* in 1, 3 oder 8 Stunden.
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

</details>

<details><summary>Benutzer</summary>
<a id="users"></a>

Ein **Benutzer** ist wie ein Modus eine Ebene über *Standard*, aber für eine Person: eigenes Dashboard, Theme, Schoner-Fotos, Wiedergabe, Kalender und To-do-Listen im Schoner, Sprach-Pipeline und Töne. **Vorrang: Standard < Benutzer < Modus**, ein Modus gewinnt also (z. B. *Schlafen* bleibt dunkel). **Kein Benutzer** ist der Standard: Dann gelten die Einstellungen des Displays. Einen Gast legst du bei Bedarf als eigenen Benutzer an.

![Karten Benutzer, Am Display und Umschalten](../images/wiki/users-setup.de.jpg)

1. **Benutzer und Modi** › Karte **Benutzer**: **Personen aus Home Assistant** übernimmt Bild und Name der Personen, **＋ Neuer Benutzer** legt einen ohne Person an. **Bearbeiten** öffnet sein Fenster wie bei einem Modus. *Allgemein › Bild*: Standard ist das Bild der Person aus Home Assistant, alternativ **Eigenes** (hochladen) oder nur **Symbol**. *Benutzer beenden*: *Nie*, *Nach dem Schoner* (der Schoner zeigt noch Fotos und Termine des Benutzers, beim Aufwachen ist kein Benutzer mehr aktiv) oder *Wenn niemand da ist* (braucht Anwesenheit in *Hardware und Anwesenheit*).
2. **Am Display** (Karte): *Zeigen als* **Kreis** (Benutzerbild mit Ring in der Farbe des Modus und kleinem Modus-Symbol) oder **Badge** (steht wie ein Live-Badge vorn in der Badge-Leiste, ohne eigene Lage). *Zeigt*: *Modus*, *Benutzer* oder *Beides*. Das Symbol erscheint nur, wenn ein Modus oder ein Benutzer gewählt ist; *Auch ohne Modus und Benutzer* zeigt es immer. *Antippen*: *Auswahl* (Liste der Modi und Benutzer) oder *Durchschalten*. Darunter je Ort eine Gruppe: **Im Dashboard** (Kreis: Position im 9er-Raster, *Auf dem Rand*/*Im Bild*, Größe), **Im Bildschirmschoner** (*Anzeigen* an/aus; Kreis: eigenes Feld der Schoner-Anordnung mit Position und Größe, überdeckt nichts) und **Im Musikschoner** (*Anzeigen* an/aus, ab Werk aus; Ansicht *„Wiedergabe läuft“*, Kreis in Badge-Größe am Ende der Live-Badges). Im Bereich Bildschirmschoner zeigen die Zeilen *Inhalte › Modus und Benutzer* und *Wiedergabe › Große Ansicht › Modus und Benutzer* nur den Stand; *Ändern* springt direkt zur passenden Gruppe hier. Braucht App 3.4.9b1 oder neuer.
3. **Umschalten** (Karte mit allen Wegen): Karte *Jetzt* › *Benutzer* (auch *Übersicht › Jetzt › Aktiver Benutzer*), Entität *Benutzer* des Displays, Aktion `hapanel.set_person` (`person`: Name oder ID, `none` = kein Benutzer), am Display über das Symbol oder eine Taste/Geste mit **Benutzer wechseln**.

Zu einem Benutzer mit **mehr Rechten** (Einstellungszugang) wechselt das Display nur mit der Einstellungs-PIN.

In einem Modus oder Benutzer zeigen die Bereiche alle Zeilen wie gewohnt; was er nicht ändern kann, ist **gesperrt** (blass, 🔒 *gilt in jedem Modus* bzw. *gilt für alle Benutzer*). Einstellungen ohne eigene Zeile stehen in der Karte *Weitere Einstellungen*. Im Fenster eines Modus ist immer nur ein Abschnitt offen. Im Bildschirmschoner zeigt die Karte *Inhalte* Uhr-Stil, Player, Kalender und To-do-Listen direkt. Änderst du in *Standard* eine Zeile, die gerade ein Modus oder Benutzer setzt, gilt die Änderung sofort und bleibt danach als Standard; ein Hinweis unter der Zeile nennt, was der aktive Modus bzw. Benutzer setzt.

</details>

<a id="more"></a>
<details>
<summary>Was die Zeilen zeigen</summary>

![Einstellungen des Modus Schlafen](../images/wiki/modes-layer.de.jpg)

1. **Leiste**: du bearbeitest gerade diesen Modus; **Fertig** verlässt ihn.
2. **●** und *Standard: …*: der Modus setzt hier einen eigenen Wert.
3. **🔒** an Bereich oder Zeile: das ändert kein Modus.

| Zeile zeigt | Bedeutung |
|---|---|
| ● und *Standard: …* | der Modus setzt einen eigenen Wert; darunter der Standardwert |
| nichts unter dem Namen | kein Modus kann das ändern; eine Änderung gilt überall |

Moduseinstellungen ohne eigene Zeile in einem Bereich (z. B. *Mitteilungen stumm* oder die Schoner-Werte, solange der Schoner bei Standard aus ist) stellst du im Fenster des Modus unter *Anders als Standard* ein (Haken setzen).

</details>

<details>
<summary>Was ein Modus ändern kann</summary>

| Bereich | Einstellungen |
|---|---|
| Dashboard und Aussehen | Dashboard, Titelleiste, Zoom, Theme, Hell/Dunkel, Zurück-Knopf, Tippfläche vergrößern |
| Bildschirm | Schoner nach, Bildschirm aus, Wecken per Berührung/Annäherung/Mitteilung, Anwesenheit, Nach dem Aufwachen, feste/automatische Helligkeit, Helligkeit, Helligkeit im Schoner |
| Bildschirmschoner | an/aus, Hintergrund, Bewegtes Wetter, Fotoquelle, Bildwechsel, Dashboard-Seite, Uhr, Wiedergabe |
| Timer | Meldung/Leuchtrand am Ende, Klingelt auf, Klingelton, Klingeldauer, Klingellautstärke, nur klingeln, wenn jemand da ist |
| Live-Aktivitäten und Badges | Live an/aus, Zeigen als, nur wenn jemand da ist, Mitteilungen stumm |
| Sprachassistent | pausiert, Aktivwort und zweites Aktivwort, Empfindlichkeit, Töne, optischer Hinweis, Ausgabe auf Lautsprecher und Lautstärke |
| Thermostat | Betrieb (Zeitplan, Komfort, Eco …), Komfort-Temperatur |
| System | Einstellungszugang |

Tasten und Gesten sind in jedem Modus gleich.

**Sprache pausiert** statt *Sprachassistent aus*: Das Display hört nicht zu, spielt keinen Ton und zeigt keinen Leuchtrand, aber Satellit und ESPHome-Gerät bleiben bestehen, beim Fortsetzen ist keine Einrichtung nötig. Ansagen und Timer laufen weiter. *Nicht stören* und *Schlafen* nutzen das.

**Timer klingeln in jedem Modus**, wie ein Wecker: Ein abgelaufener Timer klingelt und weckt das Display auch bei stummen Mitteilungen, so wie unter *Klingelt auf* eingestellt. Ab Werk ändern *Nicht stören* und *Schlafen* daran nichts. In der Karte *Timer · Klingeln* kann ein Modus **Klingelt auf** (*Nirgends*: Display und Lautsprecher still, die Meldung kommt trotzdem; *Display*: der Lautsprecher bleibt still; *Lautsprecher*; *Beide*), **Klingelton**, **Klingeldauer** und **Klingellautstärke** anders setzen, z. B. *Schlafen*: leiser und kurz. Die Zeilen sehen im Modus aus wie in *Standard*, mit ● und ↺. Endet der Modus, gilt wieder *Standard*.

</details>
