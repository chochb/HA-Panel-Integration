# Thermostat

The display regulates the heating itself: it measures with a sensor and switches its relay, even without Home Assistant.

## Set it up

![Area Thermostat in HA Panel](../images/wiki/thermostat-setup.jpg)

1. **HA Panel** › display › area **Thermostat**: switch it on.
2. **Heating and sensor**: pick the **relay** for the heating and the **sensor** (Bluetooth sensor or the display's own).
3. **Schedule and temperatures**: set Comfort, Eco, Night and Away, then the weekly plan. Changes apply at once; only the first switch-on is saved.

## Bluetooth sensors
<a id="sensors"></a>

The display reads a Bluetooth temperature sensor itself, without pairing and without a proxy. The sensor must be added to Home Assistant and send one of these formats:

- **BTHome v2, unencrypted** (HA integration *BTHome*)
- **SwitchBot thermometers** (HA integration *SwitchBot*)

Tested with **Shelly BLU H&T** and **SwitchBot Meter**. Other Bluetooth sensors using these formats are compatible as well, for example thermometers running BTHome firmware. Encrypted BTHome sensors (with a key) and other formats can't be read by the display, so the list doesn't show them. Until the first radio reading arrives, the display uses the value from HA.

## Typical setups

| I want … | Setting |
|---|---|
| fewer relay clicks | larger **Switching threshold** |
| the built-in sensor reads too warm | **Temperature correction** under *Hardware and presence › Sensors and camera* |
| to heat less while on holiday | **Away** until cancelled |
| heating to keep working when HA is down | *Hardware and presence › Local controls › When HA is down* (the heating itself keeps working anyway) |
| the same plan on several displays | copy icon of the card |

## In detail

<!-- help:thermostat -->
<details><summary>Thermostat</summary>
<a id="thermostat"></a>

![Thermostat](../images/wiki/help/thermo.svg)

The display regulates heating locally, even without HA, using the selected sensor and heating relay.

The switching threshold prevents frequent toggling: a larger value means fewer switches but wider temperature variation. Heating switches on at most once a minute and switches off immediately.

**Mode** (card *Now*): Schedule follows the weekly plan; Comfort, Eco, Night and Away hold their temperature until Schedule is chosen again. *All away* and *All on schedule* apply to every display with a thermostat. Whether the display opens the [local controls](Display-Settings.md#local-controls) when HA is down is set under *Hardware and presence › Local controls › When HA is down*, no longer on the thermostat.

**Temperature correction** (−10 to +10 °C) applies to the selected sensor and only within the thermostat. For the built-in sensor, prefer the [temperature correction under Hardware and presence › Sensors and camera](Features.md#hardware): it also applies to the sensor in HA. Both together add up.

</details>
<!-- /help:thermostat -->

<!-- help:schedule -->
<details><summary>Schedule</summary>
<a id="schedule"></a>

![Schedule](../images/wiki/help/day.svg)

The schedule contains periods for each weekday (Comfort, Eco, Night). Outside these periods the selected default preset applies. Set preset temperatures under Temperatures.

Tap a day or bar to edit. Alternatively, use a HA schedule helper with extra data “preset: comfort, eco or sleep”.

The copy icon of each card copies schedule, temperatures and control to other displays (saved state); relay, sensor and temperature correction stay with the device.

</details>
<!-- /help:schedule -->
