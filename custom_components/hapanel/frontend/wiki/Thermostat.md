# Thermostat

The display regulates the heating itself: it measures with a sensor and switches its relay, even without Home Assistant.

## Set it up

![Area Thermostat in HA Panel](../images/wiki/thermostat-setup.jpg)

1. **HA Panel** › display › area **Thermostat**: switch it on.
2. Pick the **sensor** (Bluetooth sensor or the display's own) and the **Heating relay**.
3. Set the **Temperatures** (Comfort, Eco, Night, Away).
4. Set the **Schedule**, then save.

## Typical setups

| I want … | Setting |
|---|---|
| fewer relay clicks | larger **Switching threshold** |
| the built-in sensor reads too warm | **Temperature correction** under *Hardware › Sensors* |
| to heat less while on holiday | **Away** until cancelled |
| heating to keep working when HA is down | **Standalone without HA** |
| the same plan on several displays | copy icon of the card |

<!-- help:thermostat -->
<a id="thermostat"></a>

## Thermostat

![Thermostat](../images/wiki/help/thermo.svg)

The display regulates heating locally, even without HA, using the selected sensor and heating relay.

The switching threshold prevents frequent toggling: a larger value means fewer switches but wider temperature variation. Heating switches on at most once a minute and switches off immediately.

Away keeps the away temperature until cancelled. Standalone mode shows only the thermostat after one minute without HA.

**Temperature correction** (−10 to +10 °C) applies to the selected sensor and only within the thermostat. For the built-in sensor, prefer the [temperature correction under Hardware › Sensors](Features.md#hardware): it also applies to the sensor in HA. Both together add up.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Schedule

![Schedule](../images/wiki/help/day.svg)

The schedule contains periods for each weekday (Comfort, Eco, Night). Outside these periods the selected default preset applies. Set preset temperatures under Temperatures.

Tap a day or bar to edit. Alternatively, use a HA schedule helper with extra data “preset: comfort, eco or sleep”.

<!-- /help:schedule -->

The copy icon of each card copies schedule, temperatures and control to other displays (saved state); relay, sensor and temperature correction stay with the device.
