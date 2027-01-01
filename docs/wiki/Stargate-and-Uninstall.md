# Original app and uninstall

You can switch back to the device's original app at any time, uninstall HA Panel, or reset a Shelly display.

![Original app or HA Panel](../images/wiki/switch-back.svg)

## Switch back

![Area System in HA Panel](../images/wiki/stargate-setup.jpg)

1. Open **HA Panel** in the sidebar, pick the display, section **System**.
2. Card *Leave device*, row *Switch to …* (e.g. *Switch to Shelly Stargate*, *Switch to eWeLink*): tap **Switch**. The original app becomes the home screen; HA Panel stays installed and idles. To return, tap **Switch to HA Panel**.
3. To remove HA Panel: card *Leave device*, **Uninstall** or, Shelly only, **Factory reset** (see below).

> [!NOTE]
> Exactly one app is the home screen at any time. HA Panel and the original app never run in front side by side.

## Typical situations

| If … | then … |
|---|---|
| you want to try the original app again | **Switch to …**: reversible, settings stay |
| you no longer want HA Panel on this device | **Uninstall** (card *Leave device*): settings are kept for a later setup |
| a Shelly display should be like new | **Factory reset**: uninstall + Shelly reset, Wi-Fi is lost |
| automations use HA Panel entities while Shelly runs | repair *“<display> runs Shelly Stargate”* lists them |

## In detail

<!-- help:remote-maintenance -->
<details><summary>Remote maintenance</summary>
<a id="remote-maintenance"></a>

adb is the maintenance access over the network. HA Panel turns it on briefly for installation and updates and off again afterwards.

HA Panel stays installed and rests. You can switch back here at any time; adb stays on for that. Uninstall removes the app completely (Leave device).

</details>
<!-- /help:remote-maintenance -->

<details>
<summary>Original app per device</summary>

| Device | Original app | Factory reset |
|---|---|---|
| Shelly Wall Display | Shelly app (Stargate) | ✅ through Shelly |
| Sonoff NSPanel Pro | eWeLink (keeps running in the background for Zigbee/Matter) | – |
| Android tablets and other panels | HA Companion App if installed, otherwise the previous home screen | – |

</details>

<details>
<summary>What switching does in detail</summary>

- HA Panel starts nothing and keeps adb on so you can switch back, also after reboots.
- Shelly only: the HA Panel device in HA is disabled, the Shelly entry is enabled, entity IDs taken over during setup
  go back to the Shelly entities, and a repair lists automations etc. that use HA Panel entities without a Shelly counterpart.
- **Switch to HA Panel** reverses all of it.

</details>

<details>
<summary>Uninstall and factory reset</summary>

- **Uninstall:** like switching back, plus: the app is removed from the device and the device from HA Panel.
  Settings (thermostat, voice assistant, functions, display) are kept and come back with a new setup. You can also
  delete the device on its HA device page. On the NSPanel Pro the lock-screen right (device admin) is given back first.
- **Factory reset (Shelly only):** uninstall, then `Shelly.FactoryReset` through Stargate. The display loses Wi-Fi and
  all settings and has to be set up in the Shelly app again.

</details>
