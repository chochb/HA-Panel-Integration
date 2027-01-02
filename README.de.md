<div align="center">

<img src="docs/images/readme/hero.webp" alt="HA Panel auf einem Shelly Wall Display XL und hochkant auf einem X2i" width="760">

# HA Panel

**Dein Home-Assistant-Dashboard, nativ auf dem Wanddisplay.**<br>
Schnell auch auf kleinen Panels, mit Bildschirmschoner, Live-Aktivitäten, Sprache, Benutzern und Modi.

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors)](https://github.com/sponsors/chochb)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/chochb)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5?logo=homeassistant)
![License](https://img.shields.io/badge/license-MIT-blue)

[English](README.md) · [Wiki](docs/wiki/Home.de.md) · [Android-App](https://github.com/chochb/HA-Panel)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=chochb&repository=HA-Panel-Integration&category=integration)

</div>

HA Panel ist eine Android-App, die dein Lovelace-Dashboard **nativ** zeichnet: kein WebView (nur für einzelne Karten, wenn du es einschaltest), kein Browser, keine
Kiosk-App. Sie startet schnell, scrollt flüssig auch auf kleinen Panels und nutzt die Hardware des Geräts (Relais,
Tasten, Licht-, Annäherungs- und Temperatursensor, Akku). Dieses Repository enthält die Home-Assistant-Integration,
die die App installiert, einrichtet und aktualisiert; die App selbst liegt in
[chochb/HA-Panel](https://github.com/chochb/HA-Panel).

## Was HA Panel kann

<table>
<tr>
<td width="33%" valign="top">
<a href="docs/wiki/Cards.de.md"><img src="docs/images/readme/f-dash.webp" alt="M3-Cards-Dashboards, nativ gezeichnet"></a>
<p><b>Dein Dashboard, nativ</b><br>
Die gleichen Karten wie in HA, gezeichnet von der App: Mushroom, Bubble Card, alle 65 M3 Cards und viele mehr.<br>
<a href="docs/wiki/Cards.de.md">Alle Karten</a></p>
</td>
<td width="33%" valign="top">
<a href="docs/wiki/Screensaver.de.md"><img src="docs/images/readme/f-saver.webp" alt="Bildschirmschoner mit Gewitter hinter Glas"></a>
<p><b>Bildschirmschoner</b><br>
Uhr, Wetter hinter Glas, Fotos, Termine und To-dos, Musik.<br>
<a href="docs/wiki/Screensaver.de.md">Bildschirmschoner</a></p>
</td>
<td width="33%" valign="top">
<a href="docs/wiki/Notifications.de.md"><img src="docs/images/readme/f-live.webp" alt="Live-Aktivitäten mit Fortschritt oben im Dashboard"></a>
<p><b>Live-Aktivitäten und Timer</b><br>
Restzeit, Fortschritt, Countdown. Weggewischt laufen sie als Badge weiter.<br>
<a href="docs/wiki/Notifications.de.md">Mitteilungen</a></p>
</td>
</tr>
<tr>
<td width="33%" valign="top">
<a href="docs/wiki/Display-Settings.de.md"><img src="docs/images/readme/f-popups.webp" alt="Mehr-Infos-Dialog eines Lichts"></a>
<p><b>Pop-ups und Mehr-Infos</b><br>
Wie in HA, als Fenster oder als Blatt von unten.<br>
<a href="docs/wiki/Display-Settings.de.md">Dashboard und Aussehen</a></p>
</td>
<td width="33%" valign="top">
<a href="docs/wiki/Display-Settings.de.md"><img src="docs/images/readme/f-themes.webp" alt="Themes Graphite und Liquid Glass, hell und dunkel"></a>
<p><b>Deine Themes</b><br>
Hell, dunkel oder nach Sonnenstand, mit deinen HA-Themes.<br>
<a href="docs/wiki/Display-Settings.de.md">Dashboard und Aussehen</a></p>
</td>
<td width="33%" valign="top">
<a href="docs/wiki/Modes.de.md"><img src="docs/images/readme/f-modes.webp" alt="Modus und Benutzer als Kreis im Bildschirmschoner"></a>
<p><b>Benutzer und Modi</b><br>
Schlafen, Nicht stören oder eigene Modi; jeder Benutzer mit seinem Schoner, seinen Terminen und To-dos.<br>
<a href="docs/wiki/Modes.de.md">Modi</a></p>
</td>
</tr>
</table>

Außerdem: Einrichtungs-Assistenten, Verbindungsanalyse, Sprachassistent mit Aktivwort, Gesten und Tasten, Anwesenheit, Thermostat ohne HA, Akkuautomatik, Bluetooth-Proxy, Musik-Player (Sendspin) · [alle Funktionen](#alle-funktionen)

## So sieht es aus

![Diashow: natives Dashboard, Themes, Live-Aktivitäten, Pop-ups, Bildschirmschoner, M3 Cards, Einstellungen in Home Assistant und am Display](docs/images/gallery-de.webp)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/performance/performance-de-dark.svg">
  <img alt="Richtwerte auf einfachen Android-Geräten: WebView-Lösungen gegenüber HA Panel" src="docs/images/performance/performance-de-light.svg" width="100%">
</picture>

## Läuft auf

<table>
<tr>
<td align="center" width="25%"><img src="docs/images/readme/dev-portrait.svg" height="80" alt=""><br><b>Shelly X2, X2i</b><br>getestet</td>
<td align="center" width="25%"><img src="docs/images/readme/dev-landscape.svg" height="80" alt=""><br><b>Shelly XL, X1, X1i</b><br>getestet</td>
<td align="center" width="25%"><img src="docs/images/readme/dev-square.svg" height="80" alt=""><br><b>Sonoff NSPanel Pro</b><br>getestet</td>
<td align="center" width="25%"><img src="docs/images/readme/dev-tablet.svg" height="80" alt=""><br><b>Android-Tablets</b><br>ab Android 7.0</td>
</tr>
</table>

Jedes Gerät mit **Android 7.0 oder neuer**. Die Integration erkennt das Gerät und bietet nur an, was es hat.

<details>
<summary>Hardware, die HA Panel je Gerät nutzt</summary>

| Gerät | Stand | Hardware, die HA Panel nutzt |
|---|---|---|
| Jedes Android-Gerät ab 7.0 (Tablet, Panel, …) | ✅ | Dashboard, Schoner, Mitteilungen, Sprache (mit Mikrofon), Akku falls vorhanden |
| Android-Tablets (z. B. Teclast T65) | ✅ | Akku und Laden, [Akkuautomatik](docs/wiki/Battery-Automation.de.md), Kamera als Bewegungsmelder (optional) |
| Sonoff NSPanel Pro 86/120 (Gen1), 86 Gen2 | ✅ | Licht- und Annäherungssensor; Gen2: 2 Relais (experimentell) · [Details](docs/wiki/NSPanel-Pro.de.md) |
| Shelly Wall Display X2, X2i, XL, X1i | ✅ | Relais, Tasten, Temperatur, Feuchte, Licht- und Annäherungssensor |
| Shelly Wall Display X1 | ✅ | Relais, Eingang, Temperatur, Feuchte, Lichtsensor (das X1 hat keinen Annäherungssensor) |

</details>

Die Original-App (eWeLink, Shelly, Companion App oder Launcher) bleibt installiert; du kannst jederzeit
[zurückwechseln](docs/wiki/Stargate-and-Uninstall.de.md).

## In drei Schritten

<table>
<tr>
<td width="33%" valign="top"><b>1 · Integration installieren</b><br>
Einstellungen › <b>Marketplace</b> (HA 2026.11+) oder <b>HACS</b> › <code>https://github.com/chochb/HA-Panel-Integration</code> hinzufügen, <b>HA Panel</b> installieren, Home Assistant neu starten.</td>
<td width="33%" valign="top"><b>2 · Display hinzufügen</b><br>
Am Gerät einmal <b>adb über WLAN</b> einschalten (<a href="docs/wiki/Installation.de.md">so geht's, je Gerät</a>). Das Display erscheint unter <b>Entdeckt</b>; der Assistent installiert die App, macht einen Selbsttest und führt Schritt für Schritt durch die Grundeinstellungen.</td>
<td width="33%" valign="top"><b>3 · Dashboard wählen</b><br>
Alles Weitere auf der Seitenleisten-Seite <b>HA Panel</b>, in 8 Sprachen, mit dem Wiki hinter <b>Hilfe</b>.</td>
</tr>
</table>

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=hapanel)

Details, App-Quelle und manuelle Installation: [Wiki › Installation](docs/wiki/Installation.de.md).

## Alle Funktionen

| | |
|---|---|
| **Natives Dashboard** | Abschnitte, Masonry, Badges, Bedingungen, Detaildialoge, Live-Kamera (auf Wunsch je Display über WebRTC), Energie, Karten; dein Theme hell oder dunkel; Wischen zwischen Ansichten |
| **Automatische Dashboards** | Übersicht, Bereiche, [simon42](https://github.com/TheRealSimon42/simon42-dashboard-strategy), [Grafit](https://github.com/dnlbbrg/grafit-cards) und andere Strategien, in HA berechnet · [Wiki](docs/wiki/Automatic-Dashboards.de.md) |
| **Custom Cards** | Mushroom, Bubble Card, button-card, alle 65 [M3 Cards](docs/wiki/M3-Cards.de.md), card_mod, UIX Forge und mehr; iframe-Karten und optional nicht unterstützte Karten im Web · [alle Karten](docs/wiki/Cards.de.md) |
| **Bildschirm und Schoner** | aus / Schoner / Dashboard als Entitäten; Uhr, Fotos, Wetter hinter Glas, Termine & To-dos · [Bildschirm](docs/wiki/Screen.de.md) · [Schoner](docs/wiki/Screensaver.de.md) |
| **Benutzer und Modi** | Benutzer mit eigenem Dashboard, Schoner, Kalendern und To-dos, Sprache und Rechten; Modi wie Schlafen oder Nicht stören; am Display als Kreis oder Badge · [Wiki](docs/wiki/Modes.de.md) |
| **Einrichtungs-Assistenten** | acht bebilderte Assistenten Schritt für Schritt, von den Grundeinstellungen bis zur Anwesenheit · [Wiki](docs/wiki/Setup-Wizards.de.md) |
| **Mitteilungen** | Companion-App-Format, Live-Aktivitäten mit Fortschritt, Live-Badges, Karten-Pop-ups, [Blueprint](docs/wiki/Notifications.de.md#blueprint) für Mitteilungen ohne YAML · [Wiki](docs/wiki/Notifications.de.md) |
| **Anwesenheit** | Live-Aktivitäten nur zeigen, wenn jemand im Raum ist · [Wiki](docs/wiki/Presence.de.md) |
| **Thermostat** | das Display schaltet sein Relais nach Zeitplan, auch ohne HA oder WLAN |
| **Sprache** | Wake-Word am Display, Assist-Satellit, Diktieren auf der Tastatur; pausiert in Nicht stören oder Schlafen · [Modi](docs/wiki/Modes.de.md) |
| **Gesten und Tasten** | Wischen, Tippen, eigene Gesten und Hardware-Tasten als Ereignis-Entitäten · [Wiki](docs/wiki/Display-Settings.de.md) |
| **Dashboard-Prüfung** | nicht unterstützte Karten oder Optionen erscheinen als Befund, mit Lösung |
| **Verbindungsanalyse** | Verbindungsabbrüche je Display mit vermuteter Ursache; bei Häufung eine Reparatur mit Empfehlungen · [Wiki](docs/wiki/Connection-Drops.de.md) |
| **Updates und Verlauf** | App-Updates aus HA mit Beta-Kanal, Verlauf, was das Display tat und warum · [Beta](docs/wiki/Beta-Channel.de.md) |
| **Bluetooth-Proxy** | jedes Display kann Bluetooth für HA erweitern |
| **Musik-Player (Sendspin)** | das Display spielt Musik aus Music Assistant, synchron mit deinen anderen Sendspin-Playern · [Wiki](docs/wiki/Features.de.md) |

Alle Einstellungen liegen auf der Seitenleisten-Seite **HA Panel** in Home Assistant, in 8 Sprachen (EN, DE, FR, NL, ES, IT, PL, SK), mit einem Wiki
hinter *Hilfe*. Eine Einstellungsseite am Display funktioniert auch ohne HA.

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
