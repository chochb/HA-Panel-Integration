# Screen control

*Since app 2.28 / integration 0.59.0.*

## What it does

The display switches between three states on its own: **Dashboard**, **Screensaver** and **Off**. The app keeps
the timers itself, so this also works when Home Assistant is not reachable. Home Assistant can switch the state
at any time and sees every change (including *why* it happened in the logbook and in *Activity › What happened*).

![Screen states](../images/wiki/screen-states.svg)

## When do I need what?

| You want … | Set this (sidebar › **HA Panel** › display › *Screen*) |
|---|---|
| a clock/photo frame when nobody uses the display | *Screensaver* on, *Time until screensaver* e.g. 30 s |
| the display dark at night or in an empty room | *Turn off automatically* on, *Time until off* e.g. 10 min |
| the display to light up when you walk past | *Proximity* → *Screensaver* or *Dashboard* |
| it to wake for the doorbell or an alarm | send a notification with `importance: high`, or call `light.turn_on` |
| HA (presence, time of day) to decide | automations with `light.<…>_screen` and `switch.<…>_screensaver` (see examples) |

## How to set it up

1. Open **HA Panel** in the sidebar and choose the display tab.
2. Section *Screen*: switch on the card *Screensaver* and pick its time.
3. Optional: *Turn off automatically* and *Time until off*.
4. Choose what *Touch*, *Proximity* and *Notification* do.
5. Watch the result in the card *History* (section *System*): each change shows what caused it.

## Examples: if … then …

| If … | then … | How |
|---|---|---|
| nobody touches the display for 30 s | screensaver with clock and photos | *Time until screensaver* 30 s |
| the screensaver runs for 10 min | the display turns off | *Turn off automatically*, *Time until off* 10 min |
| someone enters the bathroom | screensaver stays on (no turning off) | automation: `switch.turn_on` on the screensaver switch |
| the bathroom is empty | display off | automation: `light.turn_off` on the screen light |
| the doorbell rings | dashboard with the camera | automation: `light.turn_on`, then navigate or show a pop-up |
| everybody leaves the house | all displays off | automation: `light.turn_off` on all screen lights |

```yaml
# Bathroom: screensaver while someone is there, off when the room is empty
triggers:
  - trigger: state
    entity_id: binary_sensor.bathroom_occupancy
actions:
  - if: "{{ trigger.to_state.state == 'on' }}"
    then:
      - action: switch.turn_on
        target: { entity_id: switch.bathroom_shelly_wall_display_x2i_screensaver }
    else:
      - action: light.turn_off
        target: { entity_id: light.bathroom_shelly_wall_display_x2i_screen }
```

# Details

## Rules

| Event | Effect |
|---|---|
| No touch for *Time until screensaver* | Dashboard → screensaver (if the screensaver is on) |
| No touch for *Time until off* | screensaver (or dashboard without screensaver) → off, only with *Turn off automatically*. With screensaver the time counts from its start |
| Touch | dashboard (from off only with *Wake on touch*). The waking touch does not trigger a tap; a swipe works right away |
| Proximity / notification | wakes to the chosen target: nothing, screensaver or dashboard. Waking only raises the state, never lowers it, and restarts the timers |
| Important notification (`importance`/`priority` high or max) | always to the dashboard; low/min never wake |

## Control from HA

Each display has two controls. In the sidebar (**HA Panel** › display) you choose per control whether it is
also an **entity** (device icon on the right of the row). Both are entities by default.

| Entity | State | Turn on | Turn off |
|---|---|---|---|
| Light *Screen* (`light.<room>_shelly_wall_display_<model>_screen`) | on = something is visible (dashboard **or** screensaver); brightness = dashboard brightness | from off: dashboard; a running screensaver stays | screen off |
| Switch *Screensaver* (`switch.<room>_shelly_wall_display_<model>_screensaver`), only when the screensaver is enabled | on = screensaver visible | shows the screensaver now and **holds** it | dashboard |

**Hold:** while HA has turned the screensaver on, the screen does not turn off automatically. A touch shows
the dashboard, and after *Time until screensaver* the screensaver comes back. Holding ends when HA turns the
switch off or the light off. A screensaver started by the local timer does not hold.

Attributes: `bildschirmschoner` (light: screensaver visible), `gehalten` (switch: held), `ausloeser` (both:
what caused the last change: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

## Settings (sidebar › *Screen*)

*Display* and *Screensaver now* (the controls above) are under *Overview* › *Now*.

| Setting | Meaning |
|---|---|
| Time until screensaver | card *Screensaver* (right column), together with its on/off switch in the card header |
| Turn off automatically | turns the screen off after *Time until off* without touch |
| Time until off | waiting time; with screensaver counted from its start |
| Wake on touch | a touch turns the dark screen on |
| Proximity | nothing / screensaver / dashboard |
| Notification | nothing / screensaver / dashboard; important ones always dashboard |
| Automatic brightness, Dark up to, Bright from | brightness from the light sensor (independent of *Turn off automatically*) |

Card *Screensaver* in section *Screen* (on/off switch in the card header; settings only when enabled): content, clock, weather, photo sources, info entities and media
players; transitions, seconds, date, cover and *Brightness in screensaver* (0 = as dashboard) under *Advanced*.

## Changed in 0.59.0

| Before | Now |
|---|---|
| Select *Screen state* (off/saver/on) | light *Screen* + switch *Screensaver* |
| Buttons *Wake screen* / *Put screen to sleep* | `light.turn_on` / `light.turn_off` |
| Switch *Screen saver enabled* (was really auto-off) | sidebar setting *Turn off automatically* |
| Switch *Wake on proximity* | select *Proximity* |
| Proximity *Wake* / *Wake and end screensaver* | *Screensaver* / *Dashboard* |
| Notification wake *always/important/never* (app only) | *Notification* nothing/screensaver/dashboard (sidebar and app) |

Automations that used the removed entities must be changed.
