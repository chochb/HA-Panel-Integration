# Battery automation (tablets)

Keeps a tablet battery between **20 % and 80 %**, so it does not age from charging around the clock.

![Battery range](../images/wiki/battery-range.svg)

## Set it up

1. **HA Panel** › tablet › area **Battery**, card *Battery automation*: switch it on.
2. Adjust the limits if you like (charging on at ≤ 20 %, off at ≥ 80 %).
3. Choose **Control charging via**: *Automatic*, *Device* or *Power plug*.
4. With *Power plug*: pick the plug the power supply is plugged into.

> [!NOTE]
> The card appears only for displays that report a battery. Shelly displays have none.

## Typical setups

| If … | then … |
|---|---|
| the tablet is rooted | *Device*: HA Panel stops Android's charging itself, no extra hardware |
| it is not rooted | *Power plug*: HA switches a smart plug |
| the battery drops below 10 % (Device) | the app turns charging on, even without Home Assistant |
| the display is disconnected for 10 min (Power plug) | the power plug is turned on (battery empty?) |
| you turn the automation off | charging is turned back on |

## In detail

<!-- help:limits -->
<details><summary>Battery automation</summary>
<a id="limits"></a>

![Battery automation](../images/wiki/help/battery.svg)

For displays with a battery in continuous use (tablets). The battery moves between two limits instead of sitting at 100 % all the time. Below 10 % the display always charges. The *Battery* card shows the charge level, the limits as a bar and the last switching.

Device: HA Panel turns charging off in the device itself. Android only allows this with root (full system access); most tablets do not have it. Plug: a switchable plug cuts the power supply. Automatic: device if possible, otherwise plug.

If the display stops reporting: if the display stops reporting (battery empty?), HA turns the plug on after the delay. Turning the automation off turns charging back on.

</details>
<!-- /help:limits -->

<details>
<summary>Device control: requirements</summary>

Android has **no public API** to stop charging. HA Panel uses a kernel charging switch under
`/sys/class/power_supply` (e.g. `battery/charging_enabled`, `battery/input_suspend`, `battery/store_mode`), like
*Advanced Charging Controller*. Writing it needs **root** on almost all devices (asked via `su`). Without root the card
shows *no (no root)*: use a power plug or the maker's own charge limit (e.g. Samsung *Protect battery* 85 %, Pixel
*Charging optimization* 80 %).

</details>

<details>
<summary>Options and entities</summary>

| Option | How |
|---|---|
| **Automatic** (default) | device if possible, otherwise the power plug |
| **Device** | Android's own charging is stopped and started |
| **Power plug** | `switch`, `input_boolean`, `light` or `fan` |

Entities for your own automations: `sensor.<display>_battery`, `binary_sensor.<display>_charging`.

</details>
