# HA Panel

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)

**Natives Home-Assistant-Dashboard für Shelly Wall Displays.**

[English](README.md) · [Wiki](docs/wiki/Home.md) · [Android-App](https://github.com/chochb/hapanel)

HA Panel ersetzt auf einem Shelly Wall Display die Shelly-App durch eine Android-App, die dein
Lovelace-Dashboard **nativ** darstellt (kein WebView, kein Browser). Dieses Repository enthält die
Home-Assistant-Integration (`hapanel`), die die App installiert, einrichtet und verbindet. Die App selbst:
[chochb/hapanel](https://github.com/chochb/hapanel).

> Stand: frühes öffentliches Release. Getestet auf vier Displays (X2, X2i, XL). Nutzung auf eigenes Risiko;
> der Weg zurück zur Shelly-App ist jederzeit möglich (siehe [Zurück zur Shelly-App](#zurück-zur-shelly-app)).

## Unterstützte Geräte

| Gerät | Android | Hinweise |
|---|---|---|
| Shelly Wall Display **X2** | 8.1 (32 Bit) | Relais, Temperatur/Feuchte, Licht- und Näherungssensor |
| Shelly Wall Display **X2i** | 11 | keine Ein/Aus-Taste |
| Shelly Wall Display **XL** | 11 | Relais, kein Temperatur-/Feuchtesensor |

Voraussetzungen: Home Assistant **2025.1** oder neuer, Display im selben Netz, **adb über WLAN** einmalig am
Display eingeschaltet (siehe [Installation](#installation)).

## Funktionen

**Dashboard**
- Stellt ein Lovelace-Dashboard nativ dar: Kacheln, Entitäten, Schaltflächen, Überschriften, Badges, Bereiche,
  Raster und Stapel, Thermostat, Wetter, Kalender, To-do, Karte, Logbuch, Mediensteuerung, Kamera (live, HLS),
  Energie-Karten und viele Kachel-Features.
- Verbreitete Custom Cards: Mushroom, Bubble Card, button-card, clock-weather-card, vacuum-card u. a.
- Jedes zugewiesene Dashboard wird gegen die Fähigkeiten der App geprüft. Nicht unterstützte Elemente erscheinen
  als **Reparaturen** und lassen sich dort durch eine Kachel ersetzen oder entfernen.
- HA-Theme, Hell/Dunkel (von Hand, nach Sonnenstand oder Uhrzeit) und eigene Symbolsätze (`ios:`, `phu:` …).

**Display als Home-Assistant-Gerät**
- Entitäts-IDs nach Shelly-Schema (`<raum>_shelly_wall_display_<modell>_<attribut>`), bestehende
  Automationen laufen weiter.
- Bildschirm: an/aus, Helligkeit, automatische Helligkeit, Wecken per Annäherung/Berührung, Ruhezeit,
  App neu starten, Neustart.
- Sensoren: Licht, Annäherung, Temperatur, Feuchte, Eingänge, Relais, RAM/CPU, Verbindung.
- Ereignisse: Tasten, Wischen, Tippen, Gesten.
- Mitteilungen: `notify.hapanel_<display>` im Datenformat der Companion App (Titel, Bild, Aktionen, dauerhaft,
  Live-Aktivitäten mit Fortschritt).

**Eingebaute Funktionen (alle optional, je Display abschaltbar)**
- **Bildschirmschoner**: Uhr (digital/analog) mit Datum, Wetter und Info-Entitäten, Fotos (Medienordner,
  Bild-URLs, Wetterfotos) oder eine Dashboard-Seite; danach optional Bildschirm aus.
- **Thermostat** im Display: liest einen Bluetooth-Sensor (BTHome oder SwitchBot) direkt und schaltet ein Relais
  nach Zeitplan und Voreinstellungen. Regelt auch ohne Home Assistant weiter.
- **Sprachassistent**: Aktivwort im Display (Okay Nabu, Hey Jarvis, Alexa, Hey Mycroft), Assist-Pipeline in HA,
  als `assist_satellite`.
- **Bluetooth-Proxy** für Home Assistant.
- **App-Updates** als normale Update-Entitäten in HA.

Alle Einstellungen je Display auf der Seitenleisten-Seite **HA Panel** in Home Assistant.

## Installation

### 1. Integration installieren (HACS)

1. HACS › drei Punkte › **Benutzerdefinierte Repositories** › `https://github.com/chochb/hapanel-integration`,
   Kategorie **Integration**.
2. **HA Panel** installieren, Home Assistant neu starten.
3. Einstellungen › Geräte & Dienste › **Integration hinzufügen** › *HA Panel*.

Ohne HACS: `custom_components/hapanel` nach `config/custom_components/` kopieren, neu starten.

### 2. Quelle für die App

Optionen der Integration › **Quelle für App-Updates**:
`https://github.com/chochb/hapanel/releases/latest/download`.
Die Integration lädt `hapanel.json` und `hapanel.apk`, prüft die SHA-256 und bietet neue Versionen als
Update-Entität an. Ohne Quelle beide Dateien selbst nach `/config/hapanel/` legen.

### 3. adb am Display einschalten (einmalig)

HA Panel installiert über adb per WLAN (Port 5555).

1. Am Display: Einstellungen › Allgemein › Über das Gerät. Die Zeilen **Firmware (F)** und **Hardware (H)** tippen:
   - X2 ab Firmware 2.8.4: `H F H H F F F F`
   - ältere Firmware und andere Modelle: `F H F F H F H H`

   Die Shelly-Entwickleroptionen öffnen sich; unten **Android-Einstellungen öffnen** tippen.
2. Entwickleroptionen: **USB-Debugging** einschalten.
3. Rechner per USB anschließen, `adb devices`, am Display bestätigen, dann `adb tcpip 5555`.

### 4. Display einrichten

- Displays aus der **Shelly-Integration** bekommen die Reparatur **„HA Panel einrichten“**, oder
- Optionen der Integration › **Display einrichten** › IP-Adresse.

Der Assistent prüft adb, bittet um **„USB-Debugging zulassen? – Immer zulassen“** am Display, fragt das
Dashboard ab und installiert die App. HA Panel wird Startbildschirm; adb ist im Betrieb aus. Danach kann die
Reparatur **„Wechsel von Shelly abschließen“** den Shelly-Eintrag deaktivieren und die bisherigen Entitäts-IDs an
HA Panel übergeben.

Details: [Wiki › Installation](docs/wiki/Installation.md).

## Sicherheitsmodell

- Die Integration legt **einen lokalen HA-Benutzer „HA Panel“ ohne Adminrechte** an. Jedes Display bekommt einen
  eigenen Refresh-Token (`HA Panel: <Display>`); Widerruf trennt nur dieses Display.
- **Neue Displays müssen freigegeben werden** (Reparatur „… möchte sich verbinden“). Bei Freigabe erhält das
  Display einen zufälligen **Schlüssel**; HA speichert nur dessen SHA-256. Eine Anmeldung mit bekannter
  Display-Kennung, aber ohne passenden Schlüssel, wird zurückgehalten und gemeldet.
- adb nutzt einen eigenen Schlüssel der Integration (`/config/.storage/hapanel_adbkey`), einmal am Display
  bestätigt. Die App schaltet adb im Betrieb **aus** und nur für Installation und Updates ein.
- APKs werden nur installiert, wenn die SHA-256 aus `hapanel.json` passt.

Mehr: [Wiki › Sicherheit](docs/wiki/Security.md).

## Zurück zur Shelly-App

Seitenleiste **HA Panel** › Display › **Erweitert**:

- **Zu Shelly Stargate wechseln**: Die Shelly-App wird wieder Startbildschirm, HA Panel bleibt installiert und
  ruht, sein HA-Gerät wird deaktiviert, der Shelly-Eintrag aktiviert, die Entitäts-IDs gehen an Shelly zurück.
  **Zu HA Panel wechseln** macht es rückgängig.
- **HA Panel deinstallieren**: entfernt die App und das Display aus HA Panel. Einstellungen bleiben für eine
  spätere Neuinstallation gesichert.
- **Werkseinstellungen**: deinstallieren, dann Display über Shelly zurücksetzen (WLAN und Einstellungen weg).

Siehe [Wiki › Stargate, Deinstallation, Werkseinstellung](docs/wiki/Stargate-and-Uninstall.md).

## Fehlersuche

Siehe [Wiki › Fehlersuche](docs/wiki/Troubleshooting.md). Fehler und Ideen:
[Issues](https://github.com/chochb/hapanel-integration/issues).

## Entwicklung

- Tests: `pytest` (Analyzer-Tests ohne Home Assistant; Integrationstests brauchen
  `pytest-homeassistant-custom-component`). `tests/capabilities.json` enthält Beispiel-Fähigkeiten der App.

## Unterstützen

Wenn dir HA Panel hilft, kannst du die Entwicklung über [GitHub Sponsors](https://github.com/sponsors/chochb) unterstützen.

## Lizenz

MIT, siehe [LICENSE](LICENSE).

## Hinweis

HA Panel steht in keiner Verbindung zu Shelly / Allterco Robotics oder Home Assistant. Shelly und Wall Display
sind Marken ihrer jeweiligen Inhaber.
