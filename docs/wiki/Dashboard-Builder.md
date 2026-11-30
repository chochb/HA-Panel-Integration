# Dashboard builder (beta)

The dashboard builder generates a complete Lovelace dashboard from your floors, areas and devices. It is meant as a
starting point for a wall display (and works the same in the browser and the Companion app). Since 0.60.0, beta.

Open it in the sidebar: **HA Panel › Dashboard builder**.

## What you get

- **Home**: status badges (people, lights on, open doors and windows, maintenance), notices, weather, public
  transport departures, scenes without an area, and every room by floor.
- **One page per room** (or a **Bubble Card pop-up** per room): room climate (temperature, humidity, CO₂) at the top,
  then climate, lights, switches, shades, media, security, devices and scenes.
- **Security**: open doors and windows, locks and alarm, smoke/water/gas detectors, cameras.

Rooms without a floor are grouped as "Rooms"; outdoor areas (garden, terrace, balcony …) as "Outdoor".
Diagnostic and configuration entities, hidden and disabled entities are left out.

## Cards

| Setting | Uses |
| --- | --- |
| Standard cards | tile, heading, area, weather-forecast, entity-filter, picture-entity (no custom cards needed) |
| Mushroom | Mushroom cards and chips (must be installed) |
| Bubble Card | Bubble buttons, cover, climate, media player; with "pop-up per room" the rooms open as pop-ups |

Every generated dashboard is checked against what the HA Panel app can render; the result is shown under "Preview".

## Notices and counters

With **Notices and counters** on, the builder creates these entities after the first build:

| Entity | On when |
| --- | --- |
| `binary_sensor.hapanel_<area>_window_heating` | a window in the room is open while its heating runs |
| `binary_sensor.hapanel_<area>_ventilate` | CO₂ ≥ 1400 ppm or humidity ≥ 70 % and no window open |
| `sensor.hapanel_lights_on` | number of lights on (attribute `entities`) |
| `sensor.hapanel_open` | number of open doors and windows |
| `sensor.hapanel_maintenance` | low batteries (≤ 20 %) and unavailable devices |

They are only created for rooms that have the needed sensors, and can be used in your own automations.

## Public transport

Departure sensors of `berlin_transport` (VBB/BVG) are shown with the berlin-transport-card when it is installed,
otherwise as an entities card. Sensors of other transport integrations (hafas, db_infoscreen, …) appear as an
entities card.

## Hiding things

Floors and areas can be switched off; integrations, words (in entity id or name) and single entities can be left
out. Changes apply at the next build.

## Safety

- The builder only overwrites the dashboard it created itself (or an empty one). For any other dashboard it asks first.
- The previous version is kept (last 3) and can be restored with **Previous version**.
- Action `hapanel.build_dashboard` rebuilds the dashboard with the saved settings, for example from an automation.

## Credits

The layout rules (rooms by floor, order of the groups, the notices for "window open, heating on" and "time to air")
follow the ideas of [HausPanel](https://github.com/alpacalabs-de/hauspanel) by Alpaca Labs (MIT license). No code
was copied.
