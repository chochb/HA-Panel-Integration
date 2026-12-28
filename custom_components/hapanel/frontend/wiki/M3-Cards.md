# M3 Cards

HA Panel draws all **67 cards and the badge** of [M3 Cards](https://github.com/j0sp0r/m3-cards) natively: the same YAML as in the browser, without a WebView.

![Four views with M3 cards on a Shelly Wall Display XL: home, energy, status and devices](../images/screens/m3-overview-light.jpg)

## Set it up

1. Install M3 Cards in Home Assistant as usual (HACS/Marketplace). The browser and the dashboard editor still need it.
2. Build your dashboard with `custom:m3-…` cards in the HA editor.
3. Assign the dashboard to the display. Done.

> [!TIP]
> Light and dark follow the display's theme mode; `color`, `accent` and state colours come from the card config like in the browser.

## What is different on the display

| If … | then … |
|---|---|
| a card finds its entities itself (battery, openings, leak …) | it asks Home Assistant directly, also for entities not used elsewhere |
| a card shows energy | it uses the same daily statistics as the HA energy dashboard |
| you use the navigation bar | it docks at the screen edge and keeps room for the last card |
| you tap a popup card's hash | it opens like a Bubble Card pop-up |
| you tap the search card | the app's entity search opens |

<details>
<summary>Supported cards</summary>

| Group | Cards |
|---|---|
| Basics | light, button, chip buttons, heading, cover, cover mini, climate, climate mini, **badge** (`m3-badge`) |
| Time and weather | clock (tiles, shapes, lockscreen, scallop, ring), time (presets, compact, wheel), weather |
| Room and media | room, media (full, compact, mini, volume only) |
| Status and helpers | gauge, group, progress, battery, counter, status, timer, availability, popup, search |
| Energy | power list, top consumers, power summary, tariff, dynamic tariff, cost, energy, energy flow, energy usage, solar battery, supply, multi graph |
| Security and presence | alarm, lock, openings, leak, occupancy, presence, check-in |
| Climate and light | heating, humidifier, climate overview, lights overview |
| House and devices | updates, to-do, calendar, waste collection, NAS / system monitor, router, router diagnostics, network devices, vacuum, vacuum maintenance, camera, doorbell, appliance, remote, 3D printer, vehicle, aquarium, plants, pet, public transport departures |
| Detail and navigation | detail view, navigation bar (footer, floating, segmented, sheet, header) |

</details>

<details>
<summary>Known gaps</summary>

- Climate card: the styles `expressive` and `active_fill` are drawn like the standard style.
- Media card: the media library opens the app's media browser instead of the inline panel.
- Room card: no banner image and no peek chips yet.
- Lights overview: tapping a light opens the more-info dialog.
- Label filters (`labels`) are ignored for now.
- Search card: entity search only, no Assist.
- Navigation bar: a relative `path` counts as active on every view.

Something looks different from the browser? Open an [issue](https://github.com/chochb/HA-Panel/issues/new) with the
card YAML and a screenshot of both.

</details>

<details>
<summary>Thanks</summary>

Card design, options and behaviour: [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards). HA Panel only re-draws
them natively; please report display-specific problems to HA Panel, not to M3 Cards.

</details>
