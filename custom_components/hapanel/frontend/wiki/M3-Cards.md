# M3 Cards

Since app **2.41** HA Panel draws all **65 cards and the badge** of [M3 Cards](https://github.com/j0sp0r/m3-cards)
(Material 3 Expressive cards for Home Assistant by j0sp0r) natively – the same YAML that works in the browser
works on the display, without a WebView.

![Four views with M3 cards on a Shelly Wall Display XL: home, energy, status and devices](../images/screens/m3-overview-light.jpg)

<sub>Emulator with the Shelly Wall Display XL profile, Home Assistant demo data, app 2.42.</sub>

## Setup

1. Install M3 Cards in Home Assistant as usual (HACS/Marketplace, or as a Lovelace resource). The display does not
   load the card's JavaScript, but the browser and the HA dashboard editor still need it.
2. Build your dashboard with `custom:m3-…` cards in the HA editor.
3. Assign the dashboard to the display – that's it. The dashboard check (repairs) lists M3 cards as supported.

Light and dark follow the display's theme mode; the M3 colours (`color`, `accent`, state colours) are taken from
the card config like in the browser.

## Supported cards

| Group | Cards |
|---|---|
| Basics | light, button, chip buttons, heading, cover, cover mini, climate, climate mini, **badge** (`m3-badge`) |
| Time and weather | clock (tiles, shapes, lockscreen, scallop, ring), time (presets, compact, wheel), weather |
| Room and media | room, media (full, compact, mini, volume only) |
| Status and helpers | gauge, group, progress, battery, counter, status, timer, availability, popup, search |
| Energy | power list, top consumers, power summary, tariff, cost, energy, energy flow, energy usage, solar battery, supply, multi graph |
| Security and presence | alarm, lock, openings, leak, occupancy, presence, check-in |
| Climate and light | heating, humidifier, climate overview, lights overview |
| House and devices | updates, to-do, calendar, waste collection, NAS / system monitor, router, router diagnostics, network devices, vacuum, vacuum maintenance, camera, doorbell, appliance, remote, 3D printer, vehicle, aquarium |
| Detail and navigation | detail view, navigation bar (footer, floating, segmented, sheet, header) |

## What is different on the display

- **Discovery:** cards that find their entities themselves (battery, availability, openings, leak, occupancy,
  climate overview, multi graph, top consumers …) ask Home Assistant directly, so they also find entities the
  dashboard does not use elsewhere.
- **Energy values** use the same daily statistics as the HA energy dashboard.
- **Navigation bar** docks at the screen edge like in the browser (footer, floating and sheet at the bottom,
  header at the top) and keeps room so the last card is not hidden. In a view footer or with `inline: true` it
  stays in the card flow.
- **Popup card** opens on its hash like a Bubble Card pop-up; **search card** opens the app's entity search.

## Known gaps

- Climate card: the styles `expressive` and `active_fill` are drawn like the standard style.
- Media card: the media library opens the app's media browser instead of the inline panel.
- Room card: no banner image and no peek chips yet.
- Lights overview: tapping a light opens the more-info dialog (no own pop-up, no vertical dimmer).
- Label filters (`labels`) are ignored for now.
- Search card: entity search only, no Assist.
- Navigation bar: a relative `path` counts as active on every view.

Found something that looks different from the browser? Please open an
[issue](https://github.com/chochb/HA-Panel/issues/new) with the card YAML and a screenshot of both.

## Thanks

Card design, options and behaviour: [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards). HA Panel only
re-draws them natively; please report display-specific problems to HA Panel, not to M3 Cards.
