# HA Panel

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5?logo=homeassistant)
![Lizenz](https://img.shields.io/badge/Lizenz-MIT-blue)

**Dein Home-Assistant-Dashboard, nativ auf dem Shelly Wall Display.**

[English](README.md) · [Wiki](docs/wiki/Home.md) · [Android-App](https://github.com/chochb/HA-Panel)

![HA Panel auf einem Wall Display: natives Dashboard mit Kacheln, Wetter und Medien](docs/images/hero.svg)
<sub>Gezeichnete Illustration, kein Screenshot. Die Bilder sind englisch beschriftet.</sub>

HA Panel ersetzt auf einem Shelly Wall Display die Shelly-App durch eine Android-App, die dein
Lovelace-Dashboard **nativ** zeichnet: kein WebView, kein Browser, keine Kiosk-Tricks. Sie startet schnell,
scrollt auch auf dem kleinen X2 flüssig und läuft wochenlang durch. Dieses Repository enthält die
Home-Assistant-Integration (`hapanel`), die die App installiert, einrichtet und verbindet; die App selbst liegt
in [chochb/HA-Panel](https://github.com/chochb/HA-Panel).

> **Stand:** frühes öffentliches Release, täglich im Einsatz auf vier Displays (X2, X2i, XL). Der Weg zurück
> zur Shelly-App ist jederzeit möglich, siehe [Zurück zur Shelly-App](#-zurück-zur-shelly-app).

## Inhalt

[Geräte](#unterstützte-geräte) · [Funktionen](#funktionen) · [Installation](#installation) ·
[Sicherheit](#-sicherheitsmodell) · [Zurück zur Shelly-App](#-zurück-zur-shelly-app) ·
[Fehlersuche](#fehlersuche) · [Mitmachen](#mitmachen) · [Unterstützen](#unterstützen)

## Unterstützte Geräte

| Gerät | Android | Genutzte Hardware |
|---|---|---|
| Shelly Wall Display **X2** | 8.1 (32 Bit) | Relais, Temperatur, Feuchte, Licht- und Näherungssensor |
| Shelly Wall Display **X2i** | 11 | Relais (keine Ein/Aus-Taste) |
| Shelly Wall Display **XL** | 11 | Relais, Licht- und Näherungssensor |

Nötig sind Home Assistant **2025.1** oder neuer, das Display im selben Netz und einmalig **adb über WLAN**
([so geht's](#3-adb-am-display-einschalten-einmalig)).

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
  Bildelemente, Statistik und Verlaufsgrafiken, Alarmanlage, Pflanzenstatus, Bereich, Zuhause-Übersicht und die
  Energie-Karten (Verteilung, Sankey, Grafiken, Anzeigen).
- Tippen, Halten und Doppeltippen wie in HA, samt Detaildialogen.
- Dein HA-Theme mit Schriften und Farben; Hell/Dunkel von Hand, nach Sonnenstand oder Uhrzeit.
- Eigene Symbolsätze (`ios:`, `phu:` …) löst Home Assistant auf und gibt sie an die App.

### <img src="docs/images/icons/cards.svg" width="28" align="top" alt=""> Beliebte Custom Cards

Mushroom (alle Karten und Chips), Bubble Card (Pop-ups, Schaltflächen, Medien, Kalender), button-card,
clock-weather-card, vacuum-card und berlin-transport-card sind nativ nachgebaut. Dir fehlt eine Karte? Siehe
[Contributing cards](docs/wiki/Contributing-Cards.md), mit fertigem Prompt für KI-Assistenten.

### <img src="docs/images/icons/repair.svg" width="28" align="top" alt=""> Dashboard-Prüfung mit Reparaturen

Jedes zugewiesene Dashboard wird gegen das geprüft, was die App zeichnen kann: beim Start, nach jeder Änderung
am Dashboard und wenn sich eine neue App-Version meldet. Nicht unterstützte Karten oder Optionen erscheinen unter
**Einstellungen › Reparaturen**; dort lassen sie sich durch eine Kachel ersetzen, entfernen oder ignorieren.

### <img src="docs/images/icons/device.svg" width="28" align="top" alt=""> Das Display als Home-Assistant-Gerät

- **Bildschirm:** an/aus, Helligkeit, automatische Helligkeit mit Lux-Schwellen, Wecken per Annäherung oder
  Berührung, Ruhezeit, Zoom/Dichte, Titelleiste, App neu starten, Neustart.
- **Sensoren:** Licht, Annäherung, Temperatur, Feuchte, Eingänge, Relais, RAM, CPU, Verbindung.
- **Entitäts-IDs nach Shelly-Schema** (`<raum>_shelly_wall_display_<modell>_<attribut>`); die Reparatur
  *Wechsel von Shelly abschließen* übernimmt die bisherigen IDs, deine Automationen laufen weiter.

### <img src="docs/images/icons/gesture.svg" width="28" align="top" alt=""> Tasten, Wischen und Gesten

Hardware-Tasten, Wischen vom Rand, Tippen und Mehrfinger-Gesten kommen als **Ereignis-Entitäten** an, bereit für
Automationen (z. B. nach oben wischen = alle Lichter aus).

### <img src="docs/images/icons/screensaver.svg" width="28" align="top" alt=""> Bildschirmschoner

![Drei Schoner-Arten: Uhr mit Wetter, Fotos mit Uhr, eine Dashboard-Seite](docs/images/screensaver.svg)

Startet nach einer Zeit ohne Berührung und kann den Bildschirm danach ausschalten. Drei Arten:
**Uhr** (digital oder analog, mit Datum, Wetter, Kalender, To-dos, Sensorwerten und laufender Wiedergabe),
**Fotos** (HA-Medienordner, Bild-URLs, Kameras, Zufalls- oder Wetterfotos mit Überblenden, immer mit Uhr)
oder **eine Seite deines Dashboards**. Tippen auf Wetter oder Wiedergabe öffnet die Details. Die Auswahl-Entität
`screen_state` (`off` / `saver` / `on`) steuert ihn aus Automationen.

### <img src="docs/images/icons/thermostat.svg" width="28" align="top" alt=""> Thermostat im Display

![Thermostat: Das Display liest einen Bluetooth-Sensor und schaltet sein Relais selbst; Home Assistant konfiguriert](docs/images/thermostat.svg)

Das Display liest einen **Bluetooth-Sensor** (BTHome oder SwitchBot) direkt und schaltet sein Relais nach
**Zeitplan und Voreinstellungen** (Komfort, Eco, Nacht, Abwesend) mit Hysterese. Home Assistant stellt ein und
zeigt es als `climate`-Entität, das Display regelt aber weiter, wenn HA oder WLAN ausfallen. Reparaturen warnen,
wenn der Sensor schweigt oder in einem anderen Raum liegt.

### <img src="docs/images/icons/voice.svg" width="28" align="top" alt=""> Sprachassistent

Aktivwort im Display selbst (Okay Nabu, Hey Jarvis, Alexa, Hey Mycroft; Empfindlichkeit einstellbar). Danach
streamt das Display an deine **Assist-Pipeline** und spielt die Antwort ab. Es ist ein normaler
`assist_satellite`, Ansagen und *Gespräch starten* gehen also auch.

### <img src="docs/images/icons/notify.svg" width="28" align="top" alt=""> Mitteilungen

`notify.hapanel_<display>` versteht das **Format der Companion App**: Titel, Text, Bild, Aktionen, dauerhaft,
Wichtigkeit, Farbe, Live-Aktivitäten mit Fortschritt und Stoppuhr, `clear_notification` und
`command_screen_on/off`. Ist ein Display offline, werden Mitteilungen gesammelt und nachgeliefert.

### <img src="docs/images/icons/bluetooth.svg" width="28" align="top" alt=""> Bluetooth-Proxy

Jedes Display kann als Bluetooth-Proxy für Home Assistant dienen: mehr Reichweite für BLE-Sensoren in jedem Raum.

### <img src="docs/images/icons/update.svg" width="28" align="top" alt=""> Updates aus Home Assistant

Neue App-Versionen erscheinen als **Update-Entitäten** mit Änderungen und Fortschritt. Die Integration prüft die
SHA-256, wählt die kleinere APK für den Prozessor des Displays, behält die Vorversion für den Rückweg und braucht
keinen Rechner.

### <img src="docs/images/icons/check.svg" width="28" align="top" alt=""> Selbstheilung

Wächter, Neustart nach Absturz ohne Android-Dialog, Speicherpflege bei langer Laufzeit, automatisches
Neuverbinden und adb nach 30 Minuten ohne HA wieder aus.

### <img src="docs/images/icons/help.svg" width="28" align="top" alt=""> Alles an einem Ort

Die Seitenleisten-Seite **HA Panel** enthält alle Einstellungen je Display: Anzeige, Bildschirm, Schoner,
Wartung, Thermostat, Sprache, Funktionen und den Bereich *Erweitert*. Das **?** oben rechts öffnet diese Doku.

## Installation

![Einrichtung: adb einschalten, Debugging zulassen, Dashboard wählen, fertig](docs/images/setup.svg)

### 1. Integration installieren

**Home Assistant 2026.11 oder neuer (Marketplace):** Einstellungen › **Marketplace** › **Über Link hinzufügen** ›
`https://github.com/chochb/HA-Panel-Integration`. **HA Panel** installieren, Home Assistant neu starten.

**Ältere Versionen (HACS):** HACS › ⋮ › **Benutzerdefinierte Repositories** ›
`https://github.com/chochb/HA-Panel-Integration`, Kategorie **Integration**. **HA Panel** installieren, neu starten.

Dann: Einstellungen › Geräte & Dienste › **Integration hinzufügen** › *HA Panel*.
Von Hand: `custom_components/hapanel` nach `config/custom_components/` kopieren und neu starten.

### 2. Quelle für die App

Integration › **Konfigurieren** › **Quelle für App-Updates**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

### 3. adb am Display einschalten (einmalig)

1. Am Display: Einstellungen › Allgemein › Über das Gerät. Die Zeilen **Firmware (F)** und **Hardware (H)** tippen:
   - X2 ab Firmware 2.8.4: `H F H H F F F F`
   - ältere Firmware und andere Modelle: `F H F F H F H H`

   Die Shelly-Entwickleroptionen öffnen sich; unten **Android-Einstellungen öffnen** tippen.
2. Entwickleroptionen: **USB-Debugging** einschalten.
3. Rechner per USB anschließen, `adb devices`, am Display bestätigen, dann `adb tcpip 5555`.

### 4. Display einrichten

Displays aus der **Shelly-Integration** bekommen die Reparatur **„HA Panel einrichten“**; jedes andere Display:
Integration › **Konfigurieren** › **Display einrichten** › IP-Adresse. Der Assistent prüft adb, bittet um
**„USB-Debugging zulassen? – Immer zulassen“** am Display, fragt das Dashboard ab und installiert die App.
Danach kann die Reparatur **„Wechsel von Shelly abschließen“** den Shelly-Eintrag deaktivieren und die
Entitäts-IDs übergeben. Details: [Wiki › Installation](docs/wiki/Installation.md).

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

## <img src="docs/images/icons/switch.svg" width="28" align="top" alt=""> Zurück zur Shelly-App

![Wechsel zwischen HA Panel und der Shelly-App, Deinstallation und Werkseinstellung](docs/images/switchover.svg)

Seitenleiste **HA Panel** › Display › **Erweitert**:

- **Zu Shelly Stargate wechseln:** Die Shelly-App wird wieder Startbildschirm, HA Panel bleibt installiert und
  ruht, der Shelly-Eintrag wird aktiviert, die Entitäts-IDs gehen an Shelly zurück. **Zu HA Panel wechseln**
  macht es rückgängig.
- **HA Panel deinstallieren:** entfernt App und Display; Einstellungen bleiben für später gesichert.
- **Werkseinstellungen:** deinstallieren, dann Display über Shelly zurücksetzen (WLAN und Einstellungen weg).

## Fehlersuche

Siehe [Wiki › Fehlersuche](docs/wiki/Troubleshooting.md). Fehler und Ideen:
[Issues](https://github.com/chochb/HA-Panel-Integration/issues).

## Mitmachen

Karten-Unterstützung steckt in der App, siehe [CONTRIBUTING](https://github.com/chochb/HA-Panel/blob/main/CONTRIBUTING.md)
und [Wiki › Contributing cards](docs/wiki/Contributing-Cards.md). Tests der Integration: `pytest`
(Analyzer-Tests ohne Home Assistant; der Rest braucht `pytest-homeassistant-custom-component`).

## Unterstützen

Wenn dir HA Panel hilft, kannst du die Entwicklung über [GitHub Sponsors](https://github.com/sponsors/chochb) unterstützen.

## Lizenz

MIT, siehe [LICENSE](LICENSE). Symbole: [Material Design Icons](https://pictogrammers.com/library/mdi/)
(Apache-2.0). Die Bilder in `docs/images` sind gezeichnet, keine Screenshots.

## Hinweis

HA Panel steht in keiner Verbindung zu Shelly / Allterco Robotics oder Home Assistant. Shelly und Wall Display
sind Marken ihrer jeweiligen Inhaber.
