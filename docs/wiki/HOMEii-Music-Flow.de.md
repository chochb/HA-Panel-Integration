# HOMEii Music Flow

HA Panel zeichnet die Karte [HOMEii Music Flow](https://github.com/r11a/homeii-music-flow) (`custom:homeii-music-flow`, `custom:homeii-music-mobile`) nativ, ohne WebView. Sie spricht wie das Original über die **HOMEii Flow Engine** mit Music Assistant.

## Einrichten

1. Karte und die Integration **HOMEii Flow Engine** wie gewohnt in Home Assistant installieren (HACS/Marketplace). Das Display braucht die Engine.
2. Die Karte im HA-Editor ins Dashboard einfügen.
3. Das Dashboard dem Display zuweisen. Fertig.

## Was nativ geht

| Bereich | Nativ |
|---|---|
| Player | Cover, Titel, Fortschritt, Zurück/Play/Weiter, Lautstärke, Stumm, ±-Tasten (`mobile_volume_step_buttons`), Lautstärkerad (Prozentzahl antippen, `volume_wheel`) |
| Radio-Schnellwahl | bis zu 5 Radio-Favoriten aus Music Assistant über der unteren Leiste (`radio_shortcuts_enabled`, Standard an); jedes Display hat eigene angeheftete Sender (Schnellwahl lange drücken oder Menü eines Radiosenders, bis zu 5) – die Karte selbst speichert ihre angehefteten Sender im Browser, den ein Wanddisplay nicht lesen kann. Mit `shortcut_scope: user` oder `global` (Karte 6.3.1, Engine 1.3.1) nutzt das Display dieselbe angeheftete Liste wie die Karte im Browser; gemeinsame Sender brauchen ein Administratorkonto. |
| Aktionen-Fächer | Zufall, Wiederholen, Favorit, Warteschlange, Player, Gruppe, Übertragen; mit `mobile_quick_actions` auch Schlaf-Timer, Liedtext (Music Assistant, mit `lrclib_lyrics_enabled` auch lrclib.net), Queue Flow (Cover der Warteschlange, Antippen springt hin), Track-Radio, Verlauf |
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
| `ambient_light_enabled` | Ambient-Licht nach Cover-Farbe |
| `voice_assistant_enabled` | Sprachassistent und Diktat in der Karte |
| `power_button_enabled`, `aux_button_2…4_enabled` | Ein/Aus- und Zusatztasten |
| `hotel_mode`, `night_mode` | Hotelmodus, Nachtmodus |
| `mobile_home_shortcut`, `mobile_show_up_next`, `mobile_cover_flow` | Home-Abkürzung, „Als Nächstes“-Vorschau, Cover Flow |

Nicht geplant: Durchsagen (TTS) und Sendspin (Browser als Player). Alle übrigen Optionen des Originals wirken oder haben auf einem Wanddisplay keine Wirkung; die vollständige Liste steht unter [Unterstützte Karten](Cards.de.md).

<details>
<summary>Dank</summary>

Kartendesign, Optionen und Engine: [r11a/homeii-music-flow](https://github.com/r11a/homeii-music-flow). HA Panel zeichnet sie nur nativ nach; displayspezifische Probleme bitte an HA Panel melden, nicht an HOMEii.

</details>
