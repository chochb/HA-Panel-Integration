# HA Panel

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/chochb)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5?logo=homeassistant)
![License](https://img.shields.io/badge/license-MIT-blue)

**Mach jedes Android-Gerät zum nativen Home-Assistant-Wandpanel – Tablet oder fertiges Panel.**

[English](README.md) · [Wiki](docs/wiki/Home.de.md) · [Android-App](https://github.com/chochb/HA-Panel)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chochb&repository=HA-Panel-Integration&category=integration)

![Diashow: natives Dashboard, Themes, Live-Aktivitäten, Pop-ups, Bildschirmschoner, M3 Cards, Einstellungen in Home Assistant und am Display](docs/images/gallery-de.webp)

HA Panel ist eine Android-App, die dein Lovelace-Dashboard **nativ** zeichnet: kein WebView (nur für einzelne Karten, wenn du es einschaltest), kein Browser, keine
Kiosk-App. Sie startet schnell, scrollt flüssig auch auf kleinen Panels und nutzt die Hardware des Geräts (Relais,
Tasten, Licht-, Annäherungs- und Temperatursensor, Akku). Dieses Repository enthält die Home-Assistant-Integration,
die die App installiert, einrichtet und aktualisiert; die App selbst liegt in
[chochb/HA-Panel](https://github.com/chochb/HA-Panel).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/performance/performance-de-dark.svg">
  <img alt="Richtwerte auf einfachen Android-Geräten: WebView-Lösungen gegenüber HA Panel" src="docs/images/performance/performance-de-light.svg" width="100%">
</picture>

## Geräte

Jedes Gerät mit **Android 7.0 oder neuer**. Die Integration erkennt das Gerät und bietet nur an, was es hat.

| Gerät | Stand | Hardware, die HA Panel nutzt |
|---|---|---|
| Jedes Android-Gerät ab 7.0 (Tablet, Panel, …) | ✅ | Dashboard, Schoner, Mitteilungen, Sprache (mit Mikrofon), Akku falls vorhanden |
| Android-Tablets (z. B. Teclast T65) | ✅ | Akku und Laden, [Akkuautomatik](docs/wiki/Battery-Automation.de.md), Kamera als Bewegungsmelder (optional) |
| Sonoff NSPanel Pro 86/120 (Gen1), 86 Gen2 | ✅ | Licht- und Annäherungssensor; Gen2: 2 Relais (experimentell) · [Details](docs/wiki/NSPanel-Pro.de.md) |
| Shelly Wall Display X2, X2i, XL, X1i | ✅ | Relais, Tasten, Temperatur, Feuchte, Licht- und Annäherungssensor |
| Shelly Wall Display X1 | ✅ | Relais, Eingang, Temperatur, Feuchte, Lichtsensor (das X1 hat keinen Annäherungssensor) |

Die Original-App (eWeLink, Shelly, Companion App oder Launcher) bleibt installiert; du kannst jederzeit
[zurückwechseln](docs/wiki/Stargate-and-Uninstall.de.md).

## Funktionen

| | |
|---|---|
| **Natives Dashboard** | Abschnitte, Masonry, Badges, Bedingungen, Detaildialoge, Live-Kamera, Energie, Karten; dein Theme hell oder dunkel; Wischen zwischen Ansichten |
| **Automatische Dashboards** | Übersicht, Bereiche, [simon42](https://github.com/TheRealSimon42/simon42-dashboard-strategy), [Grafit](https://github.com/dnlbbrg/grafit-cards) und andere Strategien, in HA berechnet · [Wiki](docs/wiki/Automatic-Dashboards.de.md) |
| **Custom Cards** | Mushroom, Bubble Card, button-card, alle 65 [M3 Cards](docs/wiki/M3-Cards.de.md), card_mod, UIX Forge und mehr; iframe-Karten und optional nicht unterstützte Karten im Web · [alle Karten](docs/wiki/Cards.de.md) |
| **Bildschirm und Schoner** | aus / Schoner / Dashboard als Entitäten; Uhr, Fotos, Wetter hinter Glas, Termine & To-dos · [Bildschirm](docs/wiki/Screen.de.md) · [Schoner](docs/wiki/Screensaver.de.md) |
| **Mitteilungen** | Companion-App-Format, Live-Aktivitäten mit Fortschritt, Live-Badges, Karten-Pop-ups, [Blueprint](docs/wiki/Notifications.de.md#blueprint) für Mitteilungen ohne YAML · [Wiki](docs/wiki/Notifications.de.md) |
| **Anwesenheit** | Live-Aktivitäten nur zeigen, wenn jemand im Raum ist · [Wiki](docs/wiki/Presence.de.md) |
| **Thermostat** | das Display schaltet sein Relais nach Zeitplan, auch ohne HA oder WLAN |
| **Sprache** | Wake-Word am Display, Assist-Satellit, Diktieren auf der Tastatur; pausiert in Nicht stören oder Schlafen · [Modi](docs/wiki/Modes.de.md) |
| **Gesten und Tasten** | Wischen, Tippen, eigene Gesten und Hardware-Tasten als Ereignis-Entitäten · [Wiki](docs/wiki/Display-Settings.de.md) |
| **Dashboard-Prüfung** | nicht unterstützte Karten oder Optionen erscheinen als Befund, mit Lösung |
| **Updates und Verlauf** | App-Updates aus HA mit Beta-Kanal, Verlauf, was das Display tat und warum · [Beta](docs/wiki/Beta-Channel.de.md) |
| **Bluetooth-Proxy** | jedes Display kann Bluetooth für HA erweitern |

Alle Einstellungen liegen auf der Seitenleisten-Seite **HA Panel** in Home Assistant, in 8 Sprachen (EN, DE, FR, NL, ES, IT, PL, SK), mit einem Wiki
hinter dem Buch-Knopf. Eine Einstellungsseite am Display funktioniert auch ohne HA.

## Installation

1. Einstellungen › **Marketplace** (HA 2026.11+) oder **HACS** › `https://github.com/chochb/HA-Panel-Integration`
   hinzufügen, **HA Panel** installieren, Home Assistant neu starten.
2. Einstellungen › Geräte & Dienste › **Integration hinzufügen** › *HA Panel*.
3. Am Gerät einmal **adb über WLAN** einschalten ([so geht's, je Gerät](docs/wiki/Installation.de.md)).
4. Das Gerät erscheint unter **Entdeckt** (oder *Gerät hinzufügen* › IP-Adresse). Der Assistent installiert die App,
   wählt ein Dashboard und macht einen Selbsttest.

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=hapanel)

Details, App-Quelle und manuelle Installation: [Wiki › Installation](docs/wiki/Installation.de.md).

## Sicherheit

Ein eingeschränkter lokaler HA-Benutzer, ein Token und ein Schlüssel je Display, neue Displays brauchen eine Freigabe,
adb nur solange nötig, APKs per SHA-256 geprüft. Mehr: [Wiki › Sicherheit](docs/wiki/Security.de.md).

## Hilfe und Mitmachen

- [Fehlerbehebung](docs/wiki/Troubleshooting.de.md) · [Issues](https://github.com/chochb/HA-Panel-Integration/issues)
- Neue Karten: [Karten beitragen](docs/wiki/Contributing-Cards.de.md) und
  [CONTRIBUTING](https://github.com/chochb/HA-Panel/blob/main/CONTRIBUTING.md) der App.
- Übersetzungen: eine Datei je Sprache in `custom_components/hapanel/frontend/i18n/<code>.json`; das Wiki in
  `docs/wiki/<Seite>.<code>.md`.
- Tests: `pytest` (braucht `pytest-homeassistant-custom-component`), `node --test tests/frontend-i18n.test.mjs`.

## Unterstützung

Wenn dir HA Panel hilft: [GitHub Sponsors](https://github.com/sponsors/chochb) oder
[Buy Me a Coffee](https://buymeacoffee.com/chochb).

## Lizenz

MIT, siehe [LICENSE](LICENSE). Icons: [Material Design Icons](https://pictogrammers.com/library/mdi/) (Apache-2.0).
Screenshots stammen von unseren eigenen Displays. Wetterfotos CC0 / gemeinfrei
([Credits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)); Himmelsfarben des bewegten Wetters aus
[Nimbus Weather Card](https://github.com/maxfok/nimbus-weather-card) (MIT).

HA Panel steht in keiner Verbindung zu Home Assistant, Shelly oder Sonoff. Alle Marken gehören ihren Inhabern.
