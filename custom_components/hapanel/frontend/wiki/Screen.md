# Screen control

The display goes from **Dashboard** to **Screensaver** to **Off** by itself and wakes up on touch, approach or notifications.

![Screen states](../images/wiki/screen-states.svg)

## Set it up

![Area Screen in HA Panel](../images/wiki/screen-setup.jpg)

1. **HA Panel** in the HA sidebar › pick the display › area **Screen**.
2. **Timing**: turn the screen **off automatically** after a while (optional).
3. **Wake-up**: choose what touch, approach and notifications do.
4. **Presence** (optional): react to people in the room, see [Presence](Presence.md).
5. **Brightness**: fixed or following the light sensor.

The screensaver itself has its own area, see [Screensaver](Screensaver.md). **System › History** shows what turned the screen on or off and why.

## Typical setups

| I want … | Setting |
|---|---|
| the screen to go dark when nobody uses it | *Timing* › **Turn off automatically** |
| the screensaver when someone walks past | *Wake-up* › **Approach** = Screensaver |
| the dashboard when the doorbell rings | automation: `light.turn_on` on `light.<display>_screen` |
| the screen off when the room is empty | *Presence* or automation `light.turn_off` |
| no dark screen at night, only the screensaver | *Turn off automatically* off, screensaver on |

<!-- help:timing -->
<a id="timing"></a>

## Timing

![Timing](../images/wiki/help/timeline.svg)

When idle, the display goes through these stages. Touch, approach or notifications restart the timer according to *Wake-up*.

*Turn off automatically* turns the screen off after *Time until screen turns off*; with a screensaver the time counts from its start. Automations can step in at any time: *Screen* light off = screen off, on = dashboard; *Screensaver* switch on = start and hold the screensaver.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Wake-up

![Wake-up](../images/wiki/help/wake.svg)

What wakes a dark screen or ends the screensaver. The waking tap does not trigger anything; swipes work right away.

*Approach* and *Notification*: **Screensaver** wakes a dark screen to the screensaver and leaves a running screensaver alone, **Dashboard** also ends the screensaver. Important notifications always show the dashboard, low-priority ones never wake the display.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Brightness

![Brightness](../images/wiki/help/lux.svg)

Automatic brightness follows the light sensor: minimum below the dark threshold, full above the bright threshold, smooth in between. Without it the brightness stays fixed; change it with the *Screen* light in Home Assistant or on the display.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Presence

![Presence](../images/wiki/help/presencescreen.svg)

When nobody is there: nothing, screensaver or screen off. While someone is there: *Screensaver* = the screen does not turn off, *Dashboard* = neither screensaver nor off. Touch and automations keep working.

<!-- /help:presence -->

## In detail

<details>
<summary>Entities for automations</summary>

| Entity | State | Turn on | Turn off |
|---|---|---|---|
| Light *Screen* (`light.<display>_screen`) | on = dashboard or screensaver visible; brightness = dashboard brightness | from off: dashboard; a running screensaver stays | screen off |
| Switch *Screensaver* (`switch.<display>_screensaver`) | on = screensaver visible | shows the screensaver now and **holds** it | dashboard |

**Hold**: while HA has turned the screensaver on, the screen does not turn off by itself. A touch shows the dashboard, after *Time until screensaver* the screensaver comes back. Holding ends when HA turns the switch or the light off.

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
| no touch for *Time until screensaver* | dashboard → screensaver (if on) |
| no touch for *Time until screen turns off* | → off (only with *Turn off automatically*) |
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
