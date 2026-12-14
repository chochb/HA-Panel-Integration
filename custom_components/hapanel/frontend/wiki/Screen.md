# Screen control

The display goes from **Dashboard** to **Screensaver** to **Off** by itself, and wakes up again on touch.

![Screen states](../images/wiki/screen-states.svg)

## Set it up

![HA Panel page, section Screen](../images/wiki/screen-setup.jpg)

1. Open **HA Panel** in the sidebar, pick the display and the section **Screen**.
2. Under **Timing**, turn the screen **off automatically** after a while (optional).
3. Under **Wake-up**, choose what touch, proximity and notifications do.
4. Open the section **Screensaver** and switch it on with the switch next to the page title.
5. Set **Time until screensaver**, e.g. 60 s.

> [!TIP]
> Under **System › History** you can see what turned the screen on or off and why.


## Android tablets: turn the display off

Since app 3.2.1b4. Shelly displays and the NSPanel Pro switch the display off by themselves. On other Android tablets HA Panel only darkens the screen, until you allow it once on the tablet:

1. On the tablet: **HA Panel settings › Advanced › Turn the display off** → confirm Android's dialog (permission *Lock the screen*, no adb or root).
2. **Battery optimisation** in the same place → *Unrestricted*, so the connection to Home Assistant stays while the display is off.

Wake-up: power button, Home Assistant (*Screen* light, notifications, automations) and the proximity sensor if the tablet has one. Without PIN/pattern the lock screen is skipped. Camera motion detection pauses while the display is off (Android doesn't allow the camera then).

## Typical setups

| If … | then … |
|---|---|
| nobody touches the display | screensaver after the set time |
| the screensaver runs long enough | the screen turns off (*Turn off automatically*) |
| someone walks past | screensaver or dashboard (*Wake-up › Approach*) |
| the doorbell rings | dashboard: automation with `light.turn_on` |
| the room is empty | screen off: automation with `light.turn_off` |

<!-- help:timing -->
<a id="timing"></a>

## Timing

![Timing](../images/wiki/help/timeline.svg)

When idle, the display progresses through these stages. Touch, approach or notifications reset the timer according to the wake-up settings.

Screensaver: shows a clock, photos or a dashboard page. Automatic power-off: turns the screen off afterwards; with a screensaver, the delay starts when the screensaver begins.

Automations can intervene at any time: turn the Screen light off to switch off the screen, or on to show the dashboard; turn the Screensaver switch on to start and hold the screensaver.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Wake-up

![Wake-up](../images/wiki/help/wake.svg)

What wakes a dark screen or exits the screensaver. A tap used to wake the screen does not trigger an action; swipes work immediately.

Approach and notifications: Screensaver wakes a dark screen to the screensaver and leaves an active screensaver running. Dashboard also dismisses the screensaver. Important notifications always show the dashboard; low-priority notifications never wake the display.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Brightness

![Brightness](../images/wiki/help/lux.svg)

Automatic brightness follows the light sensor: minimum brightness below the dark threshold, full brightness above the bright threshold and gradual adjustment between them.

Without automatic control, brightness stays fixed. Adjust it using the Screen light in Home Assistant or on the display.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Presence

![Presence](../images/wiki/help/presencescreen.svg)

Adds presence to the timing (Presence).

When absent: nothing, screensaver or screen off. While someone is present: “Screensaver” = the screen does not turn off, “Dashboard” = neither screensaver nor off. Touch and automations keep working.

<!-- /help:presence -->

<details>
<summary>Automations: entities and an example</summary>

Each display has two controls. In the sidebar (**HA Panel** › display) you choose per control whether it is
also an **entity** (device icon on the right of the row). Both are entities by default.

| Entity | State | Turn on | Turn off |
|---|---|---|---|
| Light *Screen* (`light.<display>_screen`) | on = something is visible (dashboard **or** screensaver); brightness = dashboard brightness | from off: dashboard; a running screensaver stays | screen off |
| Switch *Screensaver* (`switch.<display>_screensaver`), only when the screensaver is enabled | on = screensaver visible | shows the screensaver now and **holds** it | dashboard |

**Hold:** while HA has turned the screensaver on, the screen does not turn off automatically. A touch shows
the dashboard, and after *Time until screensaver* the screensaver comes back. Holding ends when HA turns the
switch off or the light off. A screensaver started by the local timer does not hold.

Attributes: `bildschirmschoner` (light: screensaver visible), `gehalten` (switch: held), `ausloeser` (both:
what caused the last change: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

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

Doorbell → `light.turn_on` (dashboard). Away → `light.turn_off`.

</details>

<details>
<summary>All settings</summary>

*Display* and *Screensaver now* (the controls above) are under *Overview* › *Current*.

| Setting | Meaning |
|---|---|
| Time until screensaver | card *Screensaver* (right column), together with its on/off switch in the card header |
| Turn off automatically | turns the screen off after *Time until off* without touch |
| Time until off | waiting time; with screensaver counted from its start |
| Wake on touch | a touch turns the dark screen on |
| Approach | nothing / screensaver / dashboard |
| Notification | nothing / screensaver / dashboard; important ones always dashboard |
| Automatic brightness, Dark up to, Bright from | brightness from the light sensor (independent of *Turn off automatically*) |

Card *Screensaver* in section *Screen* (on/off switch in the card header; settings only when enabled): content, clock, weather, photo sources, info entities and media
players; subpages *Clock*, *Weather*, *Information entities* and *Playback*; cards *Gestures in screensaver*, *Screensaver brightness* (0 = as dashboard) and *Layout*. With photos as content: cards *Image rotation*, *Readability*, *Weather display* and *Try it*.

</details>

<details>
<summary>Rules in detail</summary>

| Event | Effect |
|---|---|
| No touch for *Time until screensaver* | Dashboard → screensaver (if the screensaver is on) |
| No touch for *Time until off* | screensaver (or dashboard without screensaver) → off, only with *Turn off automatically*. With screensaver the time counts from its start |
| Touch | dashboard (from off only with *Wake on touch*). The waking touch does not trigger a tap; a swipe works right away |
| Approach / notification | wakes to the chosen target: nothing, screensaver or dashboard. Waking only raises the state, never lowers it, and restarts the timers |
| Important notification (`importance`/`priority` high or max) | always to the dashboard; low/min never wake |

</details>

<details>
<summary>Changed in 0.59.0</summary>

| Before | Now |
|---|---|
| Select *Screen state* (off/saver/on) | light *Screen* + switch *Screensaver* |
| Buttons *Wake screen* / *Put screen to sleep* | `light.turn_on` / `light.turn_off` |
| Switch *Screen saver enabled* (was really auto-off) | sidebar setting *Turn off automatically* |
| Switch *Wake on proximity* | select *Approach* |
| Proximity *Wake* / *Wake and end screensaver* | *Screensaver* / *Dashboard* |
| Notification wake *always/important/never* (app only) | *Notification* nothing/screensaver/dashboard (sidebar and app) |

Automations that used the removed entities must be changed.

</details>
