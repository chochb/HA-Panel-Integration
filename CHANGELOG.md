# Changelog – HA Panel integration

App changes: [HA-Panel › CHANGELOG](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md).

## 0.59.0b6 (2026-12-01, beta)

- Sidebar: the live badge page list opens inline instead of floating, so it is no longer covered by the next row.

## 0.59.0b5 (2026-12-01, beta)

- Sidebar: live badge page selection is a compact dropdown with a floating checkbox list.
- Sidebar: info tooltips no longer jump to the top-left corner after the page refreshes.

## 0.59.0b4 (2026-12-01, beta)

- Sidebar: the live badge card no longer replaces the status row at the top (it showed up huge in the first column).

## 0.59.0b3 (2026-12-01, beta)

- Beta channel: the newest pre-release is found even when GitHub lists the latest stable release first.

## 0.59.0b2 (2026-12-01, beta)

- Sidebar: dynamic badge settings per display (on/off, all views or start page, position); needs app 2.28b2.

## 0.59.0b1 (2026-12-01, beta)

New screen logic, needs app **2.28b1**. See [Screen control](docs/wiki/Screen.md).

### Breaking
- Removed: select *Screen state*, buttons *Wake screen* / *Put screen to sleep*, switches *Screen saver enabled*
  and *Wake on proximity*. Automations using them must switch to the light *Screen* and the switch
  *Screensaver*.

### Screen
- Light *Screen* = display: on while dashboard or screensaver is visible; on from off shows the dashboard, off
  turns the screen off.
- New switch *Screensaver* (only when the screensaver is enabled): on shows and holds it (no auto-off, comes
  back after a touch), off shows the dashboard.
- Both controls are entities by default; the sidebar can turn the entity off per display.
- Sidebar: *Turn off automatically* (was *Screen saver enabled*), *Time until off*, *Proximity* and new
  *Notification*: nothing / screensaver / dashboard. Help texts for every setting.
- Attributes `ausloeser` (cause of the last change), `gehalten`, `bildschirmschoner`.

## 0.58.0 (2026-12-01)

Changes since 0.57.1, including the betas 0.58.0b1–b5. The new display settings need app **2.27**.

### Sidebar page HA Panel
- **Proximity** select (*nothing* / *wake* / *wake and end screensaver*) replaces the *wake on proximity*
  switch; also available as the select entity *Proximity* of the display (b1).
- **Wait dialog:** commands sent to a display (restart app, reboot …) show *sending …* and a success or error
  message (b1).
- **Entity search:** sensors, weather, info entities and media players are picked with Home Assistant's own
  entity picker (search, icons, areas) instead of a long list (b1).
- **Screensaver:** weather image style (photos, photos with moving weather, animated), photo change (after a
  time, on weather or time-of-day change, off), transition (fade, Ken Burns, cut) and its duration (b1, b5).

### Device names and repairs
- Devices still named after the Android codename (Pegasus, Jenna, Blake) are renamed to the Shelly model
  name (b2).
- Repairs and notifications name the display by device name **and area**, e.g. *Living room Shelly Wall
  Display XL*; the thermostat Bluetooth repair uses the HA device name (b1, b3).

### Updates
- Update entities compare beta versions themselves, so 2.27b4 is offered as newer than 2.27b1 (b4).

### Docs
- README: *Add to Home Assistant* buttons (Marketplace/HACS and config flow).
- README and wiki updated for app 2.27 / integration 0.58.0: dynamic badges, weather images, proximity
  action, Bluetooth, cards.

## 0.57.1 (2026-11-30)

- HACS validation without ignored checks; brand images in `custom_components/hapanel/brand/`; weekly run.

## 0.57.0 (2026-11-30)

- Beta channel: **Update channel** (Stable/Beta) per display; app pre-releases found automatically.
