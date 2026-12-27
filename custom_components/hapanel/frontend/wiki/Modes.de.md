# Modi

Ein Modus ist ein **Satz von Einstellungen**, den du mit einem Tipp umschaltest, ähnlich wie Fokus auf dem iPhone: *Nicht stören* schaltet Mitteilungen und Tippton stumm und pausiert die Sprache, *Schlafen* macht das Display dunkel und leise. Ein Modus speichert nur, was **von Standard abweicht**; zurück zu Standard stellt alles wieder her.

Vorgaben: **Nicht stören**, **Fokus** und **Schlafen**. Du kannst sie ändern, löschen und eigene anlegen. Name, Symbol, Farbe und Zeitplan gelten für alle Displays; **was ein Modus umstellt und das Umschalten gelten je Display**.

## Modus bearbeiten

![Seitentitel mit Modus-Pille](../images/wiki/modes-pills.png)

1. **HA Panel** in der Seitenleiste öffnen, Display wählen.
2. Den Bereich **Modi** öffnen und in der Liste einen Modus antippen oder **＋ Neuer Modus**. Die **Modus-Pille** neben dem Seitentitel (Symbol und Name, anfangs *Standard*) macht dasselbe aus jedem Bereich.
3. Alle Bereiche zeigen jetzt **die Einstellungen dieses Modus**. Ein Banner oben nennt den Modus.
4. Wert ändern: Er gilt **nur in diesem Modus** (● markiert eine Abweichung, ↺ setzt auf Standard zurück).
5. **Fertig** im Banner (oder *Standard* wählen) verlässt den Modus.

Einen Modus in der Pille wählen schaltet ihn **nicht** ein, es zeigt nur seine Einstellungen.

![Einstellungen des Modus Schlafen](../images/wiki/modes-layer.jpg)

| Zeile zeigt | Bedeutung |
|---|---|
| ● und ↺ | der Modus setzt einen eigenen Wert |
| *wie Standard* | der Modus lässt die Einstellung in Ruhe |
| *für alle Modi* | kein Modus kann das ändern; eine Änderung gilt überall |

Unter **Übersicht** stehen Name, Symbol, Farbe, Zeitplan, *Modus löschen* und eine Liste aller Abweichungen. Jede Abweichung gilt nur für das gewählte Display. Auf andere Displays überträgst du einen Modus mit dem Kopierknopf im Banner (ein Modus) oder in der Karte *Modi* (mehrere Modi). Neue Displays starten mit den Vorgaben des Modus.

<a id="more"></a>

Moduseinstellungen ohne eigene Zeile in diesem Bereich (z. B. *Mitteilungen stumm* oder die Schoner-Werte, solange der Schoner bei Standard aus ist) stehen in der Karte **Weitere Einstellungen des Modus**.

## Was ein Modus ändern kann

| Bereich | Einstellungen |
|---|---|
| Bildschirm | Helligkeit, automatische Helligkeit, automatisch aus und Zeit, Wecken per Berührung/Annäherung, Startseite |
| Bildschirmschoner | an/aus, Inhalt, Zeit, Helligkeit, Bildwechsel, Wetter-Effekte |
| Mitteilungen | Aktion, stumm, Live-Badges, Live-Badges im Schoner |
| Ton und Sprache | Tippton, Sprachassistent, Aktivwort, Ton beim Aktivwort, Sprache pausiert, Ton bei Timer-Ende |
| Aussehen | Hell/Dunkel, Theme, Titelleiste, Dashboard |
| Anwesenheit | was der Bildschirm tut, wenn jemand kommt oder geht |

> [!NOTE]
> **Sprache pausiert** statt *Sprachassistent aus*: Das Display hört nicht auf das Aktivwort, spielt keinen Ton und zeigt keinen Leuchtrand. Satellit, Assistenten und ESPHome-Gerät bleiben bestehen, beim Fortsetzen startet keine Einrichtung. Ansagen und Timer laufen weiter. *Nicht stören* und *Schlafen* nutzen das ab Integration 3.2.4 (App 3.4.4) von selbst.

> [!NOTE]
> **Timer klingeln in jedem Modus**, wie ein Wecker: Ab Integration 3.2.8 (App 3.4.7) klingelt ein abgelaufener Timer auch bei stummen Mitteilungen (*Nicht stören*, *Schlafen*), weckt das Display und zeigt seine Meldung – sofern am Display ein *Ton bei Timer-Ende* eingestellt ist. Soll ein Modus still bleiben, stell in diesem Modus **Ton bei Timer-Ende** auf *Aus* (Bereich *Timer & Live-Aktivitäten*, Karte *Timer*). Ist der Ton für das Display aus, ändert sich nichts: Ein stummes Display bleibt still.

Tasten und Gesten sind in jedem Modus gleich.

## Modus umschalten

- **Übersicht › Jetzt**: Auswahl *Modus*, optional *Für eine Zeit* (1, 3 oder 8 Stunden, danach zurück zu Standard).
- **Am Display**: Einstellungen › Bildschirm › Modus oder eine Taste/Geste mit *Modus*.
- **Entität**: Auswahl *Modus* des Displays, z. B. im Dashboard.
- **Automation**: Aktion `hapanel.set_mode` (Displays oder Bereiche, optional Dauer oder Ende).
- **Zeitplan**: dem Modus einen Zeitplan-Helfer geben (Einstellungen › Geräte & Dienste › Helfer › Zeitplan) und Displays wählen. Beginnt ein Block, schaltet der Modus ein; endet er, geht es zurück zu Standard.

```yaml
action: hapanel.set_mode
data:
  area_id: schlafzimmer
  mode: Schlafen       # Name oder ID des Modus, "Standard" schaltet zurück
  duration: "08:00:00" # optional; oder until: "2026-12-14 07:00:00"
```

> [!TIP]
> Unter **Live-Badges › Im Bildschirmschoner** kann das Symbol des aktiven Modus links in der Badge-Leiste des Schoners stehen (*Modus-Symbol*, standardmäßig aus).
