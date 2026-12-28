# HOMEii Music Flow

HA Panel draws the [HOMEii Music Flow](https://github.com/r11a/homeii-music-flow) card (`custom:homeii-music-flow`, `custom:homeii-music-mobile`) natively, without a WebView. It talks to Music Assistant through the **HOMEii Flow Engine**, like the original.

## Set it up

1. Install the card and the **HOMEii Flow Engine** integration in Home Assistant as usual (HACS/Marketplace). The display needs the engine.
2. Add the card to your dashboard in the HA editor.
3. Assign the dashboard to the display. Done.

## What works natively

| Area | Native |
|---|---|
| Player | cover, title, progress, previous/play/next, volume, mute, ± buttons (`mobile_volume_step_buttons`), volume wheel (tap the percentage, `volume_wheel`) |
| Radio shortcuts | up to 5 radio favourites from Music Assistant above the bottom bar (`radio_shortcuts_enabled`, on by default); each display keeps its own pins (long-press a shortcut or the menu of a radio station, up to 5) – the card itself keeps them in the browser, which a wall display cannot read. With `shortcut_scope: user` or `global` (card 6.3.1, Engine 1.3.1) the display uses the same pinned list as the card in the browser; shared pins need an administrator account. |
| Actions fan | shuffle, repeat, favourite, queue, players, group, transfer; with `mobile_quick_actions` also sleep timer, lyrics (Music Assistant, with `lrclib_lyrics_enabled` also lrclib.net), Queue Flow (queue covers, tap to jump), track radio, history |
| Queue | play, play next, move up/down, remove, clear |
| Players | choose player, volume, mute, move queue here, join/leave/dissolve groups |
| Library | playlists, artists, albums, tracks, radio, podcasts, favourites filter (`mobile_library_tabs`); open album, playlist, artist |
| Search | results grouped by type |
| Every item | play now, play next, add to queue, replace queue, start radio, favourite |

## Not native (yet)

If one of these extras is **switched on** in the card, the display shows a *partly supported* issue in **Settings › Repairs**. You can ignore each issue on its own.

| Option | Extra |
|---|---|
| `screensaver_enabled` | the card's own screensaver (use the [HA Panel screensaver](Screensaver.md)) |
| `ambient_light_enabled` | ambient light from cover colours |
| `voice_assistant_enabled` | voice assistant and dictation in the card |
| `power_button_enabled`, `aux_button_2…4_enabled` | power and extra buttons |
| `hotel_mode`, `night_mode` | hotel mode, night mode |
| `mobile_home_shortcut`, `mobile_show_up_next`, `mobile_cover_flow` | home shortcut, up-next preview, cover flow |

Not planned: announcements (TTS) and Sendspin (browser as player). All other options of the original either work or have no effect on a wall display; the full list is in [Supported cards](Cards.md).

<details>
<summary>Credits</summary>

Card design, options and engine: [r11a/homeii-music-flow](https://github.com/r11a/homeii-music-flow). HA Panel only redraws it natively; please report display-specific problems to HA Panel, not to HOMEii.

</details>
