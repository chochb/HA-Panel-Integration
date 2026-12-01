# Changelog – HA Panel integration

App changes: [HA-Panel › CHANGELOG](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md).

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
