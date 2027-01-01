# Screen control

The display goes from **Dashboard** to **Screensaver** to **Off** by itself and wakes up on touch, approach or notifications.

![Screen states](../images/wiki/screen-states.svg)

## Set it up

![Area Screen in HA Panel](../images/wiki/screen-setup.jpg)

1. **HA Panel** in the HA sidebar › pick the display › area **Screen**.
2. **Without touch**: *Screensaver after* and optionally *Screen off automatically*.
3. **Wake and keep awake**: what touch, approach, notifications and presence do, see [Presence](Presence.md).
4. **Brightness**: automatic from the light sensor or fixed.

The screensaver itself has its own area, see [Screensaver](Screensaver.md). **System › History** shows what turned the screen on or off and why.

## Typical setups

| I want … | Setting |
|---|---|
| the screen to go dark when nobody uses it | *Without touch* › **Screen off automatically** |
| the screensaver when someone walks past | *Wake and keep awake* › **Approach** = Screensaver |
| the dashboard when the doorbell rings | automation: `light.turn_on` on `light.<display>_screen` |
| the screen off when the room is empty | *Wake and keep awake* or automation `light.turn_off` |
| no dark screen at night, only the screensaver | *Screen off automatically* off, screensaver on |

## In detail

<!-- help:timing -->
<details><summary>Without touch</summary>
<a id="timing"></a>

![Without touch](../images/wiki/help/timeline.svg)

When nobody uses it, the display goes from the dashboard to the screensaver and then off. The timeline at the top of the card shows the configured times.

*Screensaver after*: delay until the screensaver (only when the screensaver is on). *Screen off automatically* turns the screen off afterwards; *Off after* counts from the start of the screensaver, without a screensaver from the last touch.

Automations can step in at any time: *Screen* light off = screen off, on = dashboard; *Screensaver* switch on = start and hold the screensaver.

</details>
<!-- /help:timing -->

<!-- help:wake -->
<details><summary>Wake and keep awake</summary>
<a id="wake"></a>
<a id="presence"></a>

![Wake and keep awake](../images/wiki/help/wake.svg)

![Wake and keep awake](../images/wiki/help/presencescreen.svg)

What wakes a dark screen or ends the screensaver. The waking tap does not trigger anything; swipes work immediately.

*Approach* and *Notification*: **Screensaver** wakes a dark screen to the screensaver and leaves a running screensaver alone, **Dashboard** also ends the screensaver. Important notifications always show the dashboard, low-priority ones never wake.

With presence (area **Hardware and presence**): *While someone is there* = nothing, screensaver (the screen does not turn off) or dashboard (neither screensaver nor off). *When nobody is there* = nothing, screensaver or screen off.

*After waking*: if the screen was off for more than 10 s, the dashboard shows this view.

</details>
<!-- /help:wake -->

<!-- help:brightness -->
<details><summary>Brightness</summary>
<a id="brightness"></a>

![Brightness](../images/wiki/help/lux.svg)

*Automatic brightness* follows the light sensor: minimum up to *Minimum below*, full from *Full above*, smooth in between.

Without automatic brightness, the *Brightness* slider (1–100 %) applies; it sets the *Screen* light directly.

*In the screensaver*: own brightness while the screensaver runs; 0 = same as the dashboard.

</details>
<!-- /help:brightness -->

<details>
<summary>Entities for automations</summary>

| Entity | State | Turn on | Turn off |
|---|---|---|---|
| Light *Screen* (`light.<display>_screen`) | on = dashboard or screensaver visible; brightness = dashboard brightness | from off: dashboard; a running screensaver stays | screen off |
| Switch *Screensaver* (`switch.<display>_screensaver`) | on = screensaver visible | shows the screensaver now and **holds** it | dashboard |

**Hold**: while HA has turned the screensaver on, the screen does not turn off by itself. A touch shows the dashboard, after *Screensaver after* the screensaver comes back. Holding ends when HA turns the switch or the light off.

Attributes: `bildschirmschoner` (light: screensaver visible), `gehalten` (switch: held), `ausloeser` (what caused the last change: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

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

</details>

<details>
<summary>Rules</summary>

| Event | Effect |
|---|---|
| no touch for *Screensaver after* | dashboard → screensaver (if on) |
| no touch for *Off after* | → off (only with *Screen off automatically*) |
| touch | dashboard (from off only with *Touch* on) |
| approach / notification | wakes to the chosen target; only raises the state, never lowers it |
| important notification (`importance`/`priority` high or max) | always dashboard; low/min never wake |

</details>

<details>
<summary>Android tablets: turn the display off</summary>

Shelly displays and the NSPanel Pro switch the display off by themselves. Other tablets only darken the screen until you allow it once on the tablet:

1. **HA Panel settings › System › Maintenance and advanced › Turn the display off** → confirm Android's dialog (*Lock the screen*, no adb or root).
2. **Battery optimisation** there → *Unrestricted*, so the connection stays while the display is off.

Wake-up then works with the power button, Home Assistant and the proximity sensor if there is one. Camera motion detection pauses while the display is off.

</details>
