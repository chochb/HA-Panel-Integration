# HA Panel

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/chochb)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5?logo=homeassistant)
![Version](https://img.shields.io/badge/Version-2.0-brightgreen)
![Lizenz](https://img.shields.io/badge/Lizenz-MIT-blue)

**Dein Home-Assistant-Dashboard, nativ auf deinem Wanddisplay oder Tablet.**
Für Android-Wanddisplays und -Tablets: Shelly Wall Display X1/X2/XL, Sonoff NSPanel Pro, Android-Tablets und andere
Android-Wandpanels.

[English](README.md) · [Wiki](docs/wiki/Home.md) · [Android-App](https://github.com/chochb/HA-Panel)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chochb&repository=HA-Panel-Integration&category=integration)

![HA Panel auf einem Shelly Wall Display XL: natives Dashboard mit Kacheln, Wettervorhersage, Chips und Medien](docs/images/screens/hero-xl.jpg)
<sub>Screenshot von einem Shelly Wall Display XL (Theme visionOS, dunkel). Die Screenshots sind englisch.</sub>

HA Panel ist eine Android-App, die dein Lovelace-Dashboard **nativ** zeichnet: kein WebView, kein Browser, keine
Kiosk-Tricks. Sie startet schnell, scrollt auch auf kleinen, langsamen Panels flüssig und läuft wochenlang durch. Auf
einem Wanddisplay tritt sie an die Stelle der Hersteller-App (Shelly, Sonoff eWeLink), auf einem Tablet an die Stelle
eines Kiosk-Browsers oder der HA Companion App; die Original-App bleibt installiert, zurückwechseln geht jederzeit.
Dabei nutzt sie die Hardware des Geräts: Relais, Tasten, Licht-, Annäherungs- und Temperatursensor, Akku. Dieses
Repository enthält die
Home-Assistant-Integration (`hapanel`), die die App installiert, einrichtet und verbindet; die App selbst liegt
in [chochb/HA-Panel](https://github.com/chochb/HA-Panel).

> **Stand: stabil.** HA Panel läuft täglich auf Shelly Wall Displays (X2, X2i, XL); Nutzer setzen es auf dem
> Sonoff NSPanel Pro (Gen1 und Gen2), dem X1i und Android-Tablets ein. Neue Funktionen kommen zuerst im optionalen
> [Beta-Kanal](#beta-versionen-optional). Der Weg zurück zur Original-App ist jederzeit möglich, siehe
> [Zurück zur Original-App](#-zurück-zur-original-app).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/performance/performance-de-dark.svg">
  <img alt="Richtwerte-Vergleich auf Low-/Mid-End-Wanddisplays: WebView-Lösungen vs. HA Panel (Seitenwechsel, Detailansichten, Charts, Bilder, dynamische Inhalte, Speicher, Ruckler)" src="docs/images/performance/performance-de-light.svg" width="100%">
</picture>

## Inhalt

[Geräte](#unterstützte-geräte) · [Screenshots](#screenshots) · [Funktionen](#funktionen) ·
[Installation](#installation) · [Sicherheit](#-sicherheitsmodell) · [Zurück zur Original-App](#-zurück-zur-original-app) ·
[Fehlersuche](#fehlersuche) · [Mitmachen](#mitmachen) · [Unterstützen](#unterstützen)

## Unterstützte Geräte

HA Panel läuft ab **Android 7.0** und nutzt die Hardware jedes Geräts direkt. Die Integration erkennt den Gerätetyp
und bietet nur an, was er hat: Relais und Tasten an Wanddisplays, Akku und Kamera an Tablets, den Wechsel zurück zur
Hersteller-App, wo es eine gibt.

| Gerät | Stand | Android | Genutzte Hardware |
|---|---|---|---|
| Shelly Wall Display **X2** | ✅ getestet, täglich im Einsatz | 8.1 (32 Bit) | Relais, Temperatur-, Feuchte-, Licht- und Näherungssensor |
| Shelly Wall Display **X2i** | ✅ getestet, täglich im Einsatz | 11 | Relais (keine Ein/Aus-Taste) |
| Shelly Wall Display **XL** | ✅ getestet, täglich im Einsatz | 11 | Relais, Licht- und Näherungssensor |
| Shelly Wall Display **X1** | 🟡 erste Nutzer-Rückmeldung ([#15](https://github.com/chochb/HA-Panel-Integration/issues/15)), läuft | – | voraussichtlich wie X2 |
| Shelly Wall Display **X1i** | ✅ Nutzer-Rückmeldung ([#16](https://github.com/chochb/HA-Panel-Integration/issues/16)) | 11 | Relais, Licht- und Näherungssensor (nur Touch, keine Tasten) |
| Sonoff **NSPanel Pro** 86 und 120 (Gen1) | ✅ unterstützt (von Nutzern getestet, [#15](https://github.com/chochb/HA-Panel/issues/15)) | 8.1 | Licht- und Näherungssensor, keine Relais; Android-Bildschirmruhe beim Einrichten aus, sofort aus und Wecken per Touch ([Details](docs/wiki/NSPanel-Pro.md)) |
| Sonoff **NSPanel Pro** 86 **Gen2** | ✅ unterstützt (von Nutzern getestet, [#15](https://github.com/chochb/HA-Panel/issues/15)) | 11 | 2 Relais (experimentell, unter *Funktionen* abwählbar), Licht- und Näherungssensor; eWeLink bleibt nutzbar ([Details](docs/wiki/NSPanel-Pro.md)) |
| Android-Tablets, z. B. **Teclast T65** | ✅ laut Nutzern funktionsfähig | ab 7.0 | Akkustand und Lade-Sensor (nur bei Geräten mit Akku), [Akkuautomatik](#-android-tablets-akkuautomatik); Kamera als Bewegungsmelder (experimentell, opt-in) |
| Weitere Android-Wandpanels | 🟡 sollte laufen – bitte melden | ab 7.0 | – |

> **Du hast ein X1 oder X1i? Hilf mit!** Installiere HA Panel, nutze es ein paar Tage und erzähl uns, wie es
> lief – was geht, was nicht, gern mit Screenshot. Lege dazu ein
> [Issue](https://github.com/chochb/HA-Panel-Integration/issues/new) mit dem Titel *„Device report: X1“* (bzw.
> *X1i*) an. Jede Rückmeldung bringt ein Gerät von 🟡 auf ✅. Berichte zu anderen Android-Wandpanels sind
> ebenfalls willkommen.

Du brauchst Home Assistant **2025.1** oder neuer, das Display im selben Netz und einmalig **adb über WLAN**
([so geht's](#3-adb-am-gerät-einschalten-einmalig)).

## Screenshots

Alle Screenshots stammen von unseren eigenen Displays (Shelly Wall Display XL und X2i) mit einer neutralen
Testansicht.

**Dein Theme, hell oder dunkel** – HA-Themes werden nativ umgesetzt, hell/dunkel von Hand, nach Sonne oder Uhrzeit:

![Dasselbe Dashboard in den Themes visionOS, Graphite und Liquid Glass, jeweils hell und dunkel](docs/images/screens/themes.jpg)

**Live-Aktivitäten und Live-Badges** – Fortschritt und Countdown in einer Leiste mit leuchtendem Rand;
weggewischt laufen sie als pulsierendes Badge in der Badge-Leiste weiter:

![Links: zwei Live-Aktivitäten mit Fortschritt und Countdown; rechts: dieselben Aktivitäten als Live-Badges](docs/images/screens/live-activities.jpg)

**Pop-ups und Dialoge** – Bubble-Card-Pop-ups und die Mehr-Info-Dialoge von Home Assistant, nativ gezeichnet:

![Links: Bubble-Card-Pop-up mit Licht-Kacheln; rechts: Mehr-Info-Dialog einer Lampe](docs/images/screens/popups.jpg)

**Bildschirmschoner** – Uhr, Wetterfotos und **Wetter hinter Glas**: Regen, Schnee, Hagel, Blitze, Nebel, Wind, Sonne
und Sterne bewegen sich zwischen Foto und einer klaren Glasscheibe mit Tropfen, passend zum echten Wetter und zur
Tageszeit ([alle Wetterlagen](docs/wiki/Screensaver.md#weather-behind-glass)):

![Schoner-Animation: Regen hinter Glas, Tropfen auf der Scheibe brechen das Foto](docs/images/weather/rainy.webp)

![Übersicht aller Wetterlagen](docs/images/weather/overview.jpg)

**Einstellungen am Display** – vom ersten Reiter nach rechts wischen; geht auch ohne HA:

![Einstellungsseite am Display: Bildschirm, Darstellung, Thermostat, Mitteilungen, Gesten, System](docs/images/screens/settings-display.jpg)

**Einstellungen in Home Assistant** – die Seitenleisten-Seite *HA Panel* bündelt alles je Display:

| Übersicht | Bildschirm und Schoner | Funktionen |
|---|---|---|
| ![Seitenleiste HA Panel: Übersicht eines Displays](docs/images/screens/sidebar-overview.jpg) | ![Seitenleiste HA Panel: Bildschirm und Schoner](docs/images/screens/sidebar-screen.jpg) | ![Seitenleiste HA Panel: Live-Badges, Sprachassistent, Gesten, Hardware](docs/images/screens/sidebar-features.jpg) |

**M3 Cards** – alle 65 Material-3-Karten von [M3 Cards](https://github.com/j0sp0r/m3-cards), nativ gezeichnet
(Start, Energie, Status und Geräte; HA-Demodaten):

![Vier Ansichten mit M3-Karten: Uhr, Wetter, Raum, Licht, Klima, Rollo und Medien; Stromübersicht, Balkonspeicher, Zähler und Tacho; Alarm, Schlösser, offene Fenster, Fortschritt, Status und Updates; Saugroboter, 3D-Drucker und E-Auto](docs/images/screens/m3-overview-light.jpg)

**Karten, die HA Panel nativ zeichnet:**

![Übersicht der unterstützten Karten in farbigen Gruppen: Layout, Bedienung, Kachel-Funktionen, Medien, Information, Energie, Mushroom, Bubble Card und weitere Custom Cards](docs/images/screens/cards-overview.png)

## So funktioniert es

![Aufbau: Integration in Home Assistant und App auf dem Display, verbunden per WebSocket; adb nur für Installation](docs/images/architecture.svg)

Die **Integration** ist die Zentrale: Sie legt je Display ein Gerät an, prüft das Dashboard, hält alle
Einstellungen und liefert App-Updates. Die **App** ist der Startbildschirm des Displays: Sie meldet sich mit
einem eigenen, eingeschränkten HA-Benutzer an, zeichnet das Dashboard und meldet die Hardware des Displays als
Entitäten zurück. adb dient nur zum Installieren und Aktualisieren und ist sonst aus.

## Funktionen

### <img src="docs/images/icons/dashboard.svg" width="28" align="top" alt=""> Natives Dashboard

- Abschnitts- und Masonry-Ansichten, Unteransichten, Badges, Überschriften, bedingte Karten und Sichtbarkeitsregeln.
- Eingebaute Karten: Kachel (mit Features), Entitäten, Schaltfläche, Glance, Anzeige, Sensor, Licht, Thermostat,
  Luftbefeuchter, Wettervorhersage, Kalender, To-do, Karte, Logbuch, Mediensteuerung, Bildkarten,
  Bildelemente, **Kamera live** (HLS), Statistik und Verlaufsgrafiken, Alarmanlage, Pflanzenstatus, Bereich,
  Zuhause-Übersicht und die Energie-Karten (Verteilung, Sankey im Layout von Home Assistant, Grafiken, Anzeigen;
  Tag / Woche / Monat / Jahr mit *Vergleich mit Vorperiode* und der Datumsauswahl-Karte).
- **Kamera im Vollbild:** Tippen auf eine Kamera öffnet das Livebild im Vollbild, mit Ton und optionalen
  Aktionstasten.
- **Karte:** Verlaufspfade, Marker-Gruppen, Maßstab, Zonenradius und Übersichtsliste.
- **Badges:** Optionen für Zustand und Beschriftung, Entitätsbilder, Mushroom-Chips; dazu
  [Dynamic Badges](#-mitteilungen-live-aktivitäten-und-dynamic-badges) für laufende Live-Aktivitäten.
- Tippen, Halten und Doppeltippen wie in HA, samt Detaildialogen (Unterblatt, auf dem XL quer als mittiger
  Dialog; nach unten ziehen schließt).
- **Wischen zwischen Ansichten:** Die Seite folgt dem Finger, die Nachbarseite liegt schon bereit, und oben
  zeigt eine Notch Symbol und Titel der Zielseite.
- Dein HA-Theme mit Schriften und Farben; Hell/Dunkel von Hand, nach Sonnenstand oder Uhrzeit.
- Eigene Symbolsätze (`ios:`, `phu:` …) löst Home Assistant auf und gibt sie an die App.

### <img src="docs/images/icons/zoom.svg" width="28" align="top" alt=""> Zoom, Titelleiste und Startseite

- **Zoom** in 5-%-Stufen bezogen auf die Systemdichte, damit dasselbe Dashboard auf das kleine X2 und das XL
  passt (X2/X2i bis 170 %). Einstellbar in HA (`select.…_zoom`) oder am Display.
- Titelleiste mit den Ansichts-Reitern ein oder aus.
- **Startseite:** War der Bildschirm 10 s aus, springt das Display auf eine gewählte Ansicht zurück und schließt
  offene Dialoge; es wacht also immer auf derselben Seite auf.

### Automatische Dashboards

Die **Übersicht** von Home Assistant, Bereiche, Karte und Community-Dashboards wie **simon42** oder **Grafit** bestehen
nur aus einer Strategie, die die Ansichten erst beim Öffnen erzeugt. Ab Integration 2.0 führt die Integration den
Original-Code der Strategie selbst aus (eingebettete JavaScript-Engine, ohne Browser) und schickt die fertigen Ansichten ans Display;
bei Änderungen an Geräten, Bereichen oder Dashboards wird im Hintergrund neu berechnet, gesendet wird nur bei echten
Änderungen.

- Die **Übersicht** ist als Dashboard eines Displays wählbar. Ihre Bereichs-Kacheln öffnen die Bereichsseiten, die
  Zusammenfassungen die HA-Seiten *Beleuchtung*, *Raumklima*, *Sicherheit*, *Wartung* und *Energie* – das Display
  zeigt sie vorübergehend und kehrt mit dem Zurück-Pfeil oder per Wischen zum eigenen Dashboard zurück.
- **simon42** und **Grafit**: Ihre eigenen Karten (Zusammenfassungen, Licht- und Rollladengruppen, Grafit-Räume,
  Medien- und Tastenraster) zeichnet die App nativ, mit Live-Werten.
- **Automatische Abschnitte:** Normale Dashboards mit Ansichts- oder Abschnitts-Strategie werden ebenfalls aufgelöst.
- **Schnelle Unterseiten:** In jeder Unterseite geht Wischen nach rechts zurück. Verlinkte Unterseiten baut das
  Display im Leerlauf vor, sie öffnen sofort; wie viele, ist je Display einstellbar (*Dashboard › Erweitert ›
  Vorgeladene Seiten*, automatisch oder 0–16; bei knappem App-Speicher hört die App früher auf).
- Läuft auch unter Home Assistant OS (dort mit QuickJS, sonst V8; beide installiert Home Assistant aus den
  Abhängigkeiten, zur Laufzeit wird nichts nachgeladen).

Kompatibilitätsliste: [Automatische Dashboards](docs/wiki/Automatic-Dashboards.md).

### <img src="docs/images/icons/cards.svg" width="28" align="top" alt=""> Beliebte Custom Cards

Mushroom (alle Karten und Chips), Bubble Card (Pop-ups, Schaltflächen, Medien, Kalender), button-card,
clock-weather-card (mit animierten Symbolen), vacuum-card und berlin-transport-card sind nativ nachgebaut.
Seit App 2.49: hourly-weather, atomic-calendar-revive, week-planner-card und advanced-camera-card/frigate-card
(nur Live-Bild).

**M3 Cards** (ab App 2.41): alle 65 Karten und das Badge von [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards)
– Material 3 Expressive für Licht, Klima, Wetter, Räume, Medien, Energie, Sicherheit, Anwesenheit, Saugroboter,
Fernbedienung, 3D-Drucker, Auto, Navigationsleiste und mehr – zeichnet die App nativ aus demselben YAML. M3 Cards
bleibt für den Browser in HA installiert; das Display braucht dessen JavaScript nicht. Details und bekannte Lücken:
[M3 Cards](docs/wiki/M3-Cards.md) (Wiki, Englisch).
button-card kann `custom_fields`, Sperre, PIN-Schutz, Tooltips, Spinner und Livebild als Hintergrund.
Alle unterstützten Kartentypen mit ihren Optionen: [Supported cards](docs/wiki/Cards.md) (Wiki, Englisch).

**Kartenpakete** (ab App 2.27): Eine Karte, die die App nicht kennt, lässt sich **ohne App-Update** als kleines
JSON-Paket ergänzen, das sie aus unterstützten Karten (Kachel, Entitäten, Raster …) zusammensetzt.

- **Katalog:** Pakete im App-Repository lädt jedes Display automatisch, z. B. die Home-Connect-Gerätekarten.
  Liste und Format: [Kartenpakete](https://github.com/chochb/HA-Panel/blob/main/cards/README.md).
- **Eigene:** Datei nach `/config/www/hapanel/cards/` legen und dort in `index.json` eintragen; die Displays laden
  sie bei der nächsten Verbindung. Ein lokales Paket ersetzt ein Katalogpaket für denselben Kartentyp.
- **Von einer KI schreiben lassen:** [PROMPT.md](https://github.com/chochb/HA-Panel/blob/main/cards/PROMPT.md); gute Pakete per Pull Request teilen.

Stattdessen native Unterstützung für eine Karte: [Contributing cards](docs/wiki/Contributing-Cards.md).

### <img src="docs/images/icons/repair.svg" width="28" align="top" alt=""> Dashboard-Prüfung mit Reparaturen

Jedes zugewiesene Dashboard wird gegen das geprüft, was die App zeichnen kann: beim Start, nach jeder Änderung
am Dashboard und wenn sich eine neue App-Version meldet. Nicht unterstützte Karten oder Optionen erscheinen unter
**Einstellungen › Reparaturen**; dort lassen sie sich durch eine Kachel ersetzen, entfernen oder ignorieren.
Automatische Dashboards werden ebenfalls geprüft, lassen sich aber nicht bearbeiten – ihre Befunde stehen nur in der
Seitenleiste, nicht als Reparatur.

### <img src="docs/images/icons/device.svg" width="28" align="top" alt=""> Das Display als Home-Assistant-Gerät

- **Bildschirm:** drei Zustände Aus < Schoner < Dashboard. Für Automationen: Licht *Bildschirm* (an = Dashboard
  oder Schoner, Helligkeit) und Schalter *Bildschirmschoner* (zeigt und hält ihn); jeweils optional als Entität.
  Automatisch ausschalten, Wecken per Berührung, automatische Helligkeit mit Lux-Schwellen. Siehe
  [Screen control](docs/wiki/Screen.md).
- **Bei Annäherung / Mitteilung:** wecken nach *nichts*, *Bildschirmschoner* oder *Dashboard*; wichtige
  Mitteilungen immer ins Dashboard.
- **Darstellung:** Dashboard, Theme, Hell/Dunkel, Zoom, Titelleiste, Startseite.
- **Wartung:** App-Update, App neu starten, Display neu starten, offene Befunde der Dashboard-Prüfung.
- **Sensoren:** Licht, Annäherung, Temperatur, Feuchte, Eingänge, Relais, RAM, CPU, Systemlast, Verbindung,
  Anzahl offener Mitteilungen.
- **Nicht benötigte Funktionen abwählbar** je Display (Relais, Eingänge, Tasten, Sensoren); ihre Entitäten
  verschwinden, das Display liest sie nicht mehr.
- **Entitäts-IDs nach Shelly-Schema** (`<raum>_shelly_wall_display_<modell>_<attribut>`); die Reparatur
  *Wechsel von Shelly abschließen* übernimmt die bisherigen IDs, deine Automationen laufen weiter.

### <img src="docs/images/icons/settings.svg" width="28" align="top" alt=""> Einstellungen am Display

Von der ersten Ansicht nach rechts wischen (oder auf den Zahnrad-Reiter tippen) öffnet die
**Einstellungsseite am Display**, im Theme deines Dashboards:

- **Bildschirm:** Helligkeit, Automatik, Bildschirmschoner, Wecken.
- **Darstellung:** Modus, Theme, Zoom, Titelleiste.
- **Thermostat:** Voreinstellungen, Zeitplan, Sensor.
- **Mitteilungen:** Liste offener Mitteilungen, Stumm, Ton, Position und Wischrichtungen, Leuchtbalken,
  Dynamic Badges (an/aus, alle Seiten oder nur Startseite, Einsortierung).
- **Gesten:** eigene Gesten aufnehmen und belegen.
- **System:** Verbindung und HA-Adresse, Update, App-Neustart, Zwischenspeicher leeren, Zoom/Theme zurücksetzen,
  adb, Protokoll.

Sie funktioniert auch ohne HA und vor der Einrichtung; Änderungen ohne Verbindung gehen bei der nächsten
Anmeldung an die Integration.

### <img src="docs/images/icons/gesture.svg" width="28" align="top" alt=""> Tasten, Wischen und Gesten

- Hardware-Tasten, Wischen vom Rand, Tippen (doppelt, dreifach, lang) und Wischen mit 2–3 Fingern kommen als
  **Ereignis-Entitäten** an, bereit für Automationen (z. B. mit zwei Fingern nach oben wischen = alle Lichter aus).
- **Eigene Gesten** am Display aufnehmen (Tippen, Halten, Wischen, auch mit mehreren Fingern) und mit einer
  Systemfunktion belegen (App-Neustart, Einstellungen, Startseite, neu verbinden) oder als Ereignis an HA
  schicken. Werkseinstellung: 5 × tippen, dann nach unten wischen = App-Neustart. Mehr: [Wiki › Display settings](docs/wiki/Display-Settings.md).

### <img src="docs/images/icons/screensaver.svg" width="28" align="top" alt=""> Bildschirmschoner

![Drei Schoner-Arten: Uhr mit Wetter, Fotos mit Uhr, eine Dashboard-Seite](docs/images/screensaver.svg)

Startet nach einer Zeit ohne Berührung und kann den Bildschirm danach ausschalten. Drei Arten:
**Uhr** (digital oder analog, mit Datum, Wetter, Kalender, To-dos, Sensorwerten und laufender Wiedergabe),
**Fotos** aus einer Quelle: Wetterfotos, Pixabay-Fotos zu einem Motiv, HA-Medienordner oder Bild-/Kamera-
Entitäten (im Wechsel oder als Raster), immer mit Uhr,
oder **eine Seite deines Dashboards**. Mediaplayer erscheinen nur, solange etwas läuft (Titel, Künstler,
optional Cover). Tippen auf Wetter oder Wiedergabe öffnet die Details. Die Auswahl-Entität `screen_state`
(`off` / `saver` / `on`) steuert ihn aus Automationen.

- **Wetterbilder:** freie Fotos (oder Pixabay) je Wetterlage, wahlweise mit **bewegtem Wetter** (Regen, Schnee,
  Blitze, Nebel, Sterne). Sie folgen der Tageszeit (Morgendämmerung, Tag, Abenddämmerung, Nacht nach Sonnenstand).
- **Bildwechsel:** nach Zeit, bei Wetter- oder Tageszeitwechsel oder gar nicht; **Übergang** Überblenden,
  Überblenden mit langsamem Zoom (Ken Burns) oder harter Schnitt, mit einstellbarer Dauer.

### <img src="docs/images/icons/thermostat.svg" width="28" align="top" alt=""> Thermostat im Display

![Thermostat: Das Display liest einen Bluetooth-Sensor und schaltet sein Relais selbst; Home Assistant konfiguriert](docs/images/thermostat.svg)

Das Display liest einen **Bluetooth-Sensor** (BTHome oder SwitchBot) oder seinen eigenen Temperatursensor (X2)
und schaltet sein Relais nach **Zeitplan und Voreinstellungen** (Komfort, Eco, Nacht, Abwesend) mit Hysterese.
Home Assistant stellt ein und zeigt es als `climate`-Entität, das Display regelt aber weiter, wenn HA oder WLAN
ausfallen: nach einer Minute ohne HA auf Wunsch im **eigenständigen Modus** nur mit Thermostat-Ansicht und
Einstellungen. Der Bluetooth-Sensor bleibt **direkt mit dem Display** verbunden (Werte, die der Bluetooth-Proxy
empfängt, zählen mit); HA ist nur Rückfall. Bluetooth wird bei Bedarf selbst eingeschaltet und neu gestartet,
wenn Android keine Suche mehr annimmt. Reparaturen warnen, wenn der Sensor schweigt oder in einem anderen Raum liegt.

### <img src="docs/images/icons/voice.svg" width="28" align="top" alt=""> Sprachassistent

Aktivwort im Display selbst (Okay Nabu, Hey Jarvis, Alexa, Hey Mycroft; Empfindlichkeit einstellbar). Danach
streamt das Display an deine **Assist-Pipeline** und spielt die Antwort ab. Es ist ein normaler
`assist_satellite`, Ansagen und *Gespräch starten* gehen also auch.

**Spracheingabe über die Tastatur:** HA Panel trägt sich als Spracheingabe des Displays ein. Die Mikrofon-Taste
der Bildschirmtastatur diktiert in jedes Textfeld – Einkaufsliste, Suche, Nachricht – mit der
Android-Spracherkennung, wo vorhanden, sonst mit der Sprache-zu-Text-Funktion deiner Assist-Pipeline.

### <img src="docs/images/icons/notify.svg" width="28" align="top" alt=""> Mitteilungen, Live-Aktivitäten und Dynamic Badges

`notify.hapanel_<display>` versteht das **Format der Companion App**: Titel, Text, Symbol, Farbe, Bild,
Aktionen, dauerhaft, Wichtigkeit, `clear_notification` und `command_screen_on/off`. Ist ein Display offline,
werden Mitteilungen gesammelt und nachgeliefert.

- **Banner** oben im Theme; mehrere offene stapeln sich wie bei iOS, Tippen klappt die Liste auf.
- **Live-Aktivitäten** (`live_update`) als Leiste mit **Fortschritt und Countdown**.
- **Dynamic Badges (Live-Badges):** Eine Live-Aktivität nach oben, rechts oder ganz nach links wischen, und sie
  läuft als kleines, sanft pulsierendes **Badge in der Badge-Leiste der Ansicht** weiter: Symbol, Titel und
  Fortschritt in %. Hat die Ansicht keine Badges, wird die Leiste nur dafür eingeblendet. Tippen zeigt die
  Details der zugehörigen Entität (`entity_id`), Halten holt die Aktivität wieder hervor. Am Display
  einstellbar: an/aus, alle Seiten oder nur Startseite, Einsortierung mittig / links / rechts.
- **Gleich als Badge**: je Display erscheint eine neue Live-Aktivität direkt als Badge (keine Leiste zum
  Wegwischen) und verschwindet mit ihrem Ende; `data: badge: true/false` entscheidet je Mitteilung. Auf Wunsch
  stehen Live-Badges auch **im Bildschirmschoner** – Tippen lässt den Schoner stehen oder beendet ihn, wie
  eingestellt.
- **Anwesenheit**: Präsenz-/Bewegungsmelder, Personen oder ein Bereich sagen jedem Display, ob jemand da
  ist – nur dann zeigt es Live-Aktivitäten und Badges (Automationen schicken einfach an alle Displays). Optional
  geht der Bildschirm bei Abwesenheit in den Schoner oder aus. [Wiki › Presence](docs/wiki/Presence.md)
- Sind Dynamic Badges aus, erinnert ein **Leuchtbalken** am oberen Rand an ausgeblendete Aktivitäten
  (Pulsieren, Leuchten, Linie oder aus).
- Halb nach links wischen zeigt **Stumm / Löschen**. Halten schaltet **stumm**: diese, alle laufenden oder
  alle für 15 Min, 1 Std, 4 Std oder bis 7 Uhr.
- **Tipp- und Halte-Aktionen** wie im Dashboard (Navigieren, Details, Umschalten, Aktion, URL); eine Mitteilung
  mit `entity_id` öffnet die Ansicht, auf der die Entität steht.
- Ton aus / nur wichtige / immer; Position oben / Mitte / unten; Wecken und Anzeigedauer.

![Eine Live-Aktivität wird weggewischt und läuft als pulsierendes Badge in der Badge-Leiste der Ansicht weiter](docs/images/live-badges.svg)

Mehr: [Wiki › Notifications](docs/wiki/Notifications.md).

### <img src="docs/images/icons/energy.svg" width="28" align="top" alt=""> Android-Tablets: Akkuautomatik

Tablets, die rund um die Uhr am Netzteil hängen, verschleißen ihren Akku. Die **Akkuautomatik** hält ihn
zwischen zwei Grenzen – Laden ein bei ≤ 20 %, aus bei ≥ 80 % (einstellbar):

- **Am Gerät:** HA Panel stoppt und startet das **Android-eigene Laden** – ohne Zusatzhardware. Android hat dafür
  keine öffentliche Schnittstelle; es geht, wo der Kernel einen Lade-Schalter hat und die App ihn schreiben darf
  (meist **root**). Unter 10 % lädt die App immer wieder, auch ohne Home Assistant.
- **Steckdose (optional):** für Tablets ohne root schaltet HA die Steckdose des Netzteils; ist das Tablet
  10 Min offline, wird sie eingeschaltet.
- *Automatisch* nimmt das Gerät, wenn möglich, sonst die Steckdose. Akkustand und Laden gibt es zusätzlich als
  Sensoren für eigene Automationen.

Mehr: [Wiki › Battery automation](docs/wiki/Battery-Automation.md).

### <img src="docs/images/icons/bluetooth.svg" width="28" align="top" alt=""> Bluetooth-Proxy

Jedes Display kann als Bluetooth-Proxy für Home Assistant dienen (es erscheint als ESPHome-Gerät): mehr
Reichweite für BLE-Sensoren in jedem Raum.

### <img src="docs/images/icons/update.svg" width="28" align="top" alt=""> Updates aus Home Assistant

Neue App-Versionen erscheinen als **Update-Entitäten** mit Änderungen und **Fortschritt in %**. Die Integration
prüft die SHA-256, wählt die kleinere APK für den Prozessor des Displays, behält die Vorversion für den Rückweg
und braucht keinen Rechner. Auch die Einstellungsseite am Display zeigt die angebotene Version und ihre Änderungen.
**Beta-Kanal:** **Update-Kanal** (Seitenleiste HA Panel › Wartung) auf *Beta* stellen, dann kommen Vorabversionen dort zuerst an
([Wiki](https://github.com/chochb/HA-Panel-Integration/wiki/Beta-Channel)).

### <img src="docs/images/icons/check.svg" width="28" align="top" alt=""> Selbstheilung

Wächter, Neustart nach Absturz ohne Android-Dialog, Speicherpflege bei langer Laufzeit, automatisches
Neuverbinden und adb nach 30 Minuten ohne HA wieder aus.

### <img src="docs/images/icons/help.svg" width="28" align="top" alt=""> Alles an einem Ort

Die Seitenleisten-Seite **HA Panel** enthält alle Einstellungen je Display: Anzeige, Bildschirm, Schoner,
Wartung, Thermostat, Sprache, Funktionen und den Bereich *Erweitert*. Die Reiter der Displays lassen sich per
Ziehen sortieren. Entitäten (Sensoren, Wetter, Info-Entitäten, Mediaplayer) wählst du mit der **Entitätssuche**
von Home Assistant. Befehle an ein Display (Neustart, Display neu starten …) zeigen einen **Warte-Dialog**, bis
das Display bestätigt. Reparaturen und Mitteilungen nennen ein Display mit **Gerätename und Bereich** (z. B.
*Wohnzimmer Shelly Wall Display XL*), nie mit dem Android-Codenamen. Das **?** oben rechts öffnet diese Doku.

## Installation

![Einrichtung: adb einschalten, Debugging zulassen, Dashboard wählen, fertig](docs/images/setup.svg)

### 1. Integration installieren

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chochb&repository=HA-Panel-Integration&category=integration)

**Home Assistant 2026.11 oder neuer (Marketplace):** Einstellungen › **Marketplace** › **Über Link hinzufügen** ›
`https://github.com/chochb/HA-Panel-Integration`. **HA Panel** installieren, Home Assistant neu starten.

**Ältere Versionen (HACS):** HACS › ⋮ › **Benutzerdefinierte Repositories** ›
`https://github.com/chochb/HA-Panel-Integration`, Kategorie **Integration**. **HA Panel** installieren, neu starten.

Dann: Einstellungen › Geräte & Dienste › **Integration hinzufügen** › *HA Panel*, oder direkt:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=hapanel)

Von Hand: `custom_components/hapanel` nach `config/custom_components/` kopieren und neu starten.

### 2. Quelle für die App

Integration › **Konfigurieren** › **Quelle für App-Updates**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

### Beta-Versionen (optional)

Neue Versionen erscheinen zuerst als **Beta** und werden nach dem Test stabil. App und Integration haben
getrennte Schalter:

| | Beta einschalten | Zurück auf stabil |
|---|---|---|
| **Integration** | HACS/Marketplace › HA Panel › ⋮ › *Erneut herunterladen* › **Beta-Versionen anzeigen** einschalten, `b`-Version wählen (z. B. `0.57.0b1`) | Schalter aus, neueste stabile Version installieren |
| **App** (je Display) | Seitenleiste HA Panel › Wartung › **Update-Kanal** = *Beta* | Kanal auf *Stabil*, stabile Version über den Update-Eintrag installieren |

Die App-Beta braucht die GitHub-Quelle aus Schritt 2 und wird automatisch gefunden. Betas können Fehler
enthalten – nur auf einem Display nutzen, an das man gut herankommt. Details:
[Wiki](https://github.com/chochb/HA-Panel-Integration/wiki/Beta-Channel).

### 3. adb am Gerät einschalten (einmalig)

Die Integration installiert und pflegt die App über adb (WLAN, Port 5555). Einmal einschalten:

**Shelly Wall Display**

1. Am Display: Einstellungen › Allgemein › Über das Gerät. Die Zeilen **Firmware (F)** und **Hardware (H)** tippen:
   - X2 ab Firmware 2.8.4: `H F H H F F F F`
   - ältere Firmware und andere Modelle: `F H F F H F H H`

   Die Shelly-Entwickleroptionen öffnen sich; unten **Android-Einstellungen öffnen** tippen.
2. Entwickleroptionen: **USB-Debugging** einschalten.
3. Rechner per USB anschließen, `adb devices`, am Display bestätigen, dann `adb tcpip 5555`.
   Ab Firmware 2.8.5 (X2i u. a.) reicht stattdessen **ADB über WLAN aktivieren** in den Entwickleroptionen – ohne Rechner ([#28](https://github.com/chochb/HA-Panel-Integration/issues/28)).

**Sonoff NSPanel Pro:** Entwicklermodus und ADB in der eWeLink-App bzw. am Panel einschalten – siehe
[Wiki › NSPanel Pro](docs/wiki/NSPanel-Pro.md).

**Android-Tablets und andere Panels:** Android-Einstellungen › Über das Tablet › **Build-Nummer** 7-mal tippen, dann
Entwickleroptionen › **USB-Debugging** (und **Kabelloses Debugging** bzw. einmal per USB `adb tcpip 5555`). Manche
Panels haben adb auf Port 5555 schon an.

### 4. Gerät einrichten

Integration › **Konfigurieren** › **Display einrichten** › IP-Adresse – derselbe Assistent für jeden Gerätetyp.
Displays aus der **Shelly-Integration** bekommen zusätzlich die Reparatur **„HA Panel einrichten“**. Der Assistent
prüft adb, bittet um **„USB-Debugging zulassen? – Immer zulassen“** am Gerät (das NSPanel Pro fragt nicht), fragt
das Dashboard ab und installiert die App als Startbildschirm. Er erkennt den Gerätetyp und richtet ein, was nötig
ist, z. B. Androids eigene Bildschirmruhe aus beim NSPanel Pro. Details: [Wiki › Installation](docs/wiki/Installation.md).

**Shelly:** Danach kann die Reparatur **„Wechsel von Shelly abschließen“** den Shelly-Eintrag deaktivieren und die
Entitäts-IDs übergeben. In den Display-Einstellungen von Shelly Stargate Abdunkeln und Bildschirm aus abschalten.
Stargate läuft im Hintergrund weiter und würde den Bildschirm sonst neben HA Panel abdunkeln oder ausschalten
([#32](https://github.com/chochb/HA-Panel-Integration/issues/32)).

**Tablets:** Die APK lässt sich auch selbst installieren und in der App anmelden (Home-Assistant-Adresse); das Gerät
erscheint dann in Home Assistant als neues Display zur Freigabe.

## <img src="docs/images/icons/security.svg" width="28" align="top" alt=""> Sicherheitsmodell

![Sicherheit: ein lokaler HA-Benutzer, Token und Schlüssel je Display, neue Displays brauchen Freigabe](docs/images/security.svg)

- **Ein lokaler HA-Benutzer „HA Panel“ ohne Adminrechte**, von der Integration angelegt und verwaltet.
- Jedes Display hat einen **eigenen Refresh-Token**; Widerruf trennt nur dieses Display.
- **Neue Displays müssen freigegeben werden.** Das Display erhält dann einen zufälligen Schlüssel; HA speichert
  nur dessen SHA-256. Eine Anmeldung mit bekannter Kennung, aber ohne passenden Schlüssel, wird zurückgehalten
  und gemeldet.
- adb nutzt einen eigenen Schlüssel der Integration, einmal am Display bestätigt, und ist **im Betrieb aus**.
- APKs werden nur installiert, wenn die SHA-256 passt.

Mehr: [Wiki › Sicherheit](docs/wiki/Security.md).

## <img src="docs/images/icons/switch.svg" width="28" align="top" alt=""> Zurück zur Original-App

![Wechsel zwischen HA Panel und der Original-App, Deinstallation und Werkseinstellung](docs/images/switchover.svg)

Seitenleiste **HA Panel** › Display › **Erweitert**:

- **Zur Original-App wechseln:** Die App, mit der das Gerät kam, wird wieder Startbildschirm – Shelly Stargate auf
  Shelly Wall Displays, eWeLink auf dem Sonoff NSPanel Pro, die HA Companion App bzw. der bisherige Startbildschirm
  auf Tablets. HA Panel bleibt installiert und ruht. Auf Shelly-Displays wird der Shelly-Eintrag wieder aktiviert
  und die Entitäts-IDs gehen an Shelly zurück. **Zu HA Panel wechseln** macht es rückgängig.
- **HA Panel deinstallieren:** entfernt App und Display; Einstellungen bleiben für später gesichert.
- **Werkseinstellungen** (nur Shelly): deinstallieren, dann Display über Shelly zurücksetzen (WLAN und Einstellungen weg).

## Fehlersuche

Siehe [Wiki › Fehlersuche](docs/wiki/Troubleshooting.md). Fehler und Ideen:
[Issues](https://github.com/chochb/HA-Panel-Integration/issues).

## Mitmachen

Karten-Unterstützung steckt in der App, siehe [CONTRIBUTING](https://github.com/chochb/HA-Panel/blob/main/CONTRIBUTING.md)
und [Wiki › Contributing cards](docs/wiki/Contributing-Cards.md). Tests der Integration: `pytest`
(Analyzer-Tests ohne Home Assistant; der Rest braucht `pytest-homeassistant-custom-component`).

Übersetzungen: Seitenleiste in `custom_components/hapanel/frontend/i18n/<code>.json` (eine Datei je Sprache,
`{"deutscher Text": "Übersetzung"}`), neue Sprache zusätzlich in `LANGUAGES` in `hapanel-i18n.js` eintragen; App in
`values-<code>/settings.xml` und `strings.xml` im HA-Panel-Repository. Fehlende Einträge fallen auf Englisch zurück.

## Unterstützen

Wenn dir HA Panel hilft, kannst du die Entwicklung über [GitHub Sponsors](https://github.com/sponsors/chochb) oder [Buy Me a Coffee](https://buymeacoffee.com/chochb) unterstützen.

## Lizenz

MIT, siehe [LICENSE](LICENSE). Symbole: [Material Design Icons](https://pictogrammers.com/library/mdi/)
(Apache-2.0). Die Illustrationen in `docs/images` sind gezeichnet; die Screenshots in `docs/images/screens` stammen von unseren eigenen Displays. Die Wetterfotos des Schoners sind
CC0 / gemeinfrei ([Nachweise](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)); Himmelsfarben
der Wetter-Animation aus der [Nimbus Weather Card](https://github.com/maxfok/nimbus-weather-card) (MIT).

## Hinweis

HA Panel steht in keiner Verbindung zu Shelly / Allterco Robotics oder Home Assistant. Shelly und Wall Display
sind Marken ihrer jeweiligen Inhaber.
