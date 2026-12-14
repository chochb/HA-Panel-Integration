# HOMEii Music Flow

HA Panel zeichnet die Karte [HOMEii Music Flow](https://github.com/r11a/homeii-music-flow) (`custom:homeii-music-flow`, `custom:homeii-music-mobile`) nativ, ohne WebView. Sie spricht wie das Original über die **HOMEii Flow Engine** mit Music Assistant.

## Einrichten

1. Karte und die Integration **HOMEii Flow Engine** wie gewohnt in Home Assistant installieren (HACS/Marketplace). Das Display braucht die Engine.
2. Die Karte im HA-Editor ins Dashboard einfügen.
3. Das Dashboard dem Display zuweisen. Fertig.

## Was nativ geht

| Bereich | Nativ |
|---|---|
| Player | Cover, Titel, Fortschritt, Zurück/Play/Weiter, Lautstärke, Stumm, ±-Tasten (`mobile_volume_step_buttons`) |
| Aktionen-Fächer | Zufall, Wiederholen, Favorit, Warteschlange, Player, Gruppe, Übertragen |
| Warteschlange | abspielen, als Nächstes, hoch/runter, entfernen, leeren |
| Player | Player wählen, Lautstärke, Stumm, Warteschlange hierher verschieben, Gruppen bilden/verlassen/auflösen |
| Bibliothek | Playlists, Künstler, Alben, Titel, Radio, Podcasts, Favoriten-Filter (`mobile_library_tabs`); Album, Playlist, Künstler öffnen |
| Suche | Treffer nach Typ gruppiert |
| Jeder Eintrag | jetzt abspielen, als Nächstes, hinten anfügen, Warteschlange ersetzen, Radio starten, Favorit |

## (Noch) nicht nativ

Ist eines dieser Extras in der Karte **eingeschaltet**, zeigt das Display einen Befund *teilweise unterstützt* unter **Einstellungen › Reparaturen**. Jeder Befund lässt sich einzeln ignorieren.

| Option | Extra |
|---|---|
| `screensaver_enabled` | eigener Bildschirmschoner der Karte ([HA-Panel-Schoner](Screensaver.de.md) nutzen) |
| `lrclib_lyrics_enabled` | Liedtexte |
| `ambient_light_enabled` | Ambient-Licht nach Cover-Farbe |
| `voice_assistant_enabled` | Sprachassistent und Diktat in der Karte |
| `radio_shortcuts_enabled` | Radio-Schnellwahl (Radio-Reiter der Bibliothek nutzen) |
| `mobile_studio_shortcut` | Studio-Abkürzung (Karteneditor) |
| `show_theme_toggle` | Hell/Dunkel-Schalter (Design folgt HA Panel) |
| `volume_wheel` | Lautstärkerad (Schieberegler statt Rad) |
| `power_button_enabled`, `aux_button_2…4_enabled` | Ein/Aus- und Zusatztasten |
| `hotel_mode`, `night_mode` | Hotelmodus, Nachtmodus |
| `mobile_home_shortcut`, `mobile_show_up_next`, `mobile_cover_flow` | Home-Abkürzung, „Als Nächstes“-Vorschau, Cover Flow |
| `mobile_quick_actions` | Schnellaktionen außer *like* und *queue* (Timer, Liedtexte, Queue Flow, Radio, Verlauf) |

Nicht geplant: Durchsagen (TTS) und Sendspin (Browser als Player). Alle übrigen Optionen des Originals wirken oder haben auf einem Wanddisplay keine Wirkung; die vollständige Liste steht unter [Unterstützte Karten](Cards.de.md).

<details>
<summary>Dank</summary>

Kartendesign, Optionen und Engine: [r11a/homeii-music-flow](https://github.com/r11a/homeii-music-flow). HA Panel zeichnet sie nur nativ nach; displayspezifische Probleme bitte an HA Panel melden, nicht an HOMEii.

</details>
