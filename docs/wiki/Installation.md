# Installation

Install the integration once; every display is then set up by a wizard in Home Assistant.

![Setup wizard](../images/wiki/install-wizard.svg)

## Set it up

1. Settings › **Marketplace** (HA 2026.11+) or **HACS** › add the repository `https://github.com/chochb/HA-Panel-Integration`, install **HA Panel**, restart Home Assistant.
2. Settings › Devices & services › **Add integration** › *HA Panel*. This adds the **HA Panel** page to the sidebar.
3. Switch on **adb over Wi-Fi** on the display once (see below).
4. The display appears under Settings › Devices & services › **Discovered**. Click **Add** (or *Add device* › IP address).
5. Follow the wizard: what HA Panel replaces → adb → dashboard → functions → Shelly entities → self-check.

> [!TIP]
> Shelly Wall Displays that are already in the Shelly integration are discovered by themselves. Choose **Take over** in the wizard and your automations keep working with the same entity IDs.

## Typical setups

| If … | then … |
|---|---|
| it is a Shelly Wall Display in the Shelly integration | it shows up under *Discovered* |
| it is an NSPanel Pro or a tablet | *Add device* › IP address, or install the app yourself |
| you installed the app yourself and entered the HA address | the display waits under *Discovered* for approval |
| port 5555 does not answer | the wizard shows the adb guide for this model |
| the display asks “Allow USB debugging?” | tick **Always allow from this computer** and tap **Allow** |
| the self-check shows red items | fix them and click **Check again** (also later under *System › Diagnostics*) |

<details>
<summary>Requirements</summary>

- Home Assistant 2025.1 or newer (Marketplace from 2026.11, before that HACS)
- Any Android device with Android 7.0 or newer in the same network, e.g. a tablet or a wall panel. Extra hardware
  support for Shelly Wall Display (X1, X1i, X2, X2i, XL) and Sonoff NSPanel Pro (Gen1, Gen2)
- adb over Wi-Fi switched on once; on some devices this needs a computer with `adb` and a USB cable

</details>

<details>
<summary>adb on a Shelly Wall Display</summary>

1. Display: **Settings › General › About Device**. Tap the rows **FW Version** (F) and **Hardware Revision** (H):
   - from firmware 2.8.4, all models (also 2.8.7): `H F H H F F F F`, at most 2 s between taps. If debug mode is already on, the same sequence switches it off again.
   - firmware up to 2.8.3: `F H F F H F H H`
2. The Shelly **Developer Options** open (English only); later they are also under **Settings › Developer Options**. Tap **Open Android settings** › **Developer options** › **USB debugging** on.
3. From firmware 2.8.5: turn on **Enable ADB** in the Shelly Developer Options (adb over Wi-Fi, port 5555). Older firmware: connect a computer by USB, run
   `adb devices` (confirm on the display) and `adb tcpip 5555`, unplug. Port 5555 stays open after reboots.
   Labels as shown by firmware 2.8.7; the Shelly menus follow the display language, the Shelly Developer Options are always in English.

**Firmware 2.8.6:** users reported that the tap sequence did not open the developer options there ([ShellyElevate #125](https://github.com/RapierXbox/ShellyElevate/issues/125)). In 2.8.7 the unlock is unchanged from 2.8.5: update to 2.8.7 and tap the sequence above.

</details>

<details>
<summary>Firmware 2.8.6, 2.8.7 and adb</summary>

- From firmware 2.8.4 up to 2.8.7 the unlock above works on all models; 2.8.7 contains the same sequence as 2.8.5.
- For **2.8.6** a non-working sequence was reported. On 2.8.6: update to 2.8.7.
- adb stayed on through updates up to 2.8.5 (not yet confirmed for later ones). The setup wizard reads the firmware and only gives a hint on 2.8.6; as long
  as HA Panel is not installed, a repair notice warns when the Shelly integration offers 2.8.6.

</details>

<details>
<summary>adb on an NSPanel Pro, tablet or other panel</summary>

- **NSPanel Pro:** see [NSPanel Pro](NSPanel-Pro.md). It accepts adb without a prompt.
- **Tablets:** Android settings › About › tap **Build number** 7 times › Developer options › **USB debugging** on.
  Android 11+: **Wireless debugging** on; older: USB once, `adb devices`, confirm, `adb tcpip 5555`.
  Some panels ship with adb on port 5555 already.
- **Without adb:** install `hapanel.apk` yourself and enter the Home Assistant address in the app. The display then waits
  under *Discovered* for approval. Updates and remote maintenance still need adb.

</details>

<details>
<summary>What the wizard does, step by step</summary>

1. **Model card:** what HA Panel replaces on this model, what stays, the way back.
2. **adb:** checks port 5555 and connects with the integration's own adb key (confirm on the display, up to 60 s).
3. **Dashboard:** suggestion = area name of the display.
4. **Install:** the app becomes the home screen; HA user, token and key are set up (no extra approval).
5. **Functions:** factory settings for the model type (proximity, screensaver, battery automation, local thermostat).
   Everything can be changed later in the sidebar.
6. **Shelly entities** (Shelly only): **Take over** (recommended: HA Panel entities get the previous IDs, Shelly
   entities get `_shelly`, the Shelly entry is disabled), **Parallel** or **Only disable**.
7. **Self-check:** connection, app version, access, adb, home screen, dashboard, screen, clock, temperature, relays and presence. Red items say what to do.

The device type decides what is offered: relays, buttons and Stargate on Shelly, Android sleep off and lock-screen
right on the NSPanel Pro, battery and camera on tablets.

</details>

<details>
<summary>The HA Panel page in the sidebar</summary>

Pick the display at the top. On the left is the list of sections in the groups *Display*, *Features* and *Device*, each with a short status; the chosen section is on the right. On a phone the list comes first, then the section with a back arrow. Locked settings show their reason and lead to the cause with *Change*; the *Overview* collects them under *Notices*; the number next to *Overview* counts them. *Ignore* stops counting a notice you accept on purpose (the setting stays), *Show again* brings ignored notices back. Each section is one column of cards (e.g. *Timing*, *Wake-up*); only large groups open as a subpage from a list, and the path line above leads back. The search field in the header (on a phone above the section list) finds every setting together with its section. On desktop and tablet the displays are tabs in the header; whatever no longer fits moves, from the right, into the *More* menu. Change the order by dragging a tab (drag with the mouse, long-press on a tablet) or with the arrows under *Change order …* in *More*. On a phone the display is chosen from the pill in the header; the arrows in that list change the order. Connection, versions and findings are in the status card of the *Overview*. The page title carries the help link, the mode picker and, on the right, the reset icon ↺; the main switch is the first row of the first card. Before a change that stops something else from working, the page asks for confirmation. The section *Modes* lists all modes. A section can be linked directly, e.g. `/hapanel#screen`.
Status pills show connection, versions and load. *?* explains the page; the book icon opens this wiki; a card's
info icon opens detailed help. ↺ in the page title opens a window where you pick the cards of the section to reset. The copy icon in the header of every section (also on tiles and sub-pages; the first section of an area is called *General*) copies settings to other displays (in the window, first pick the settings, then the target displays): what you changed in that section during this session is preselected and can be deselected, all other settings of the section can be added. Before copying, each target display is checked: settings that would break something there (nothing wakes the display any more, a view of a different dashboard) are never copied; settings that would have no effect or belong to the room are listed with a tick box. *Undo* restores the previous state for 10 minutes. After a change by hand, a bar offers to apply it to displays that had the same value (displays as pills, tap to deselect or select); *System › View › Offer to apply elsewhere* turns that off.

</details>

<details>
<summary>App source and updates</summary>

Integration › **Configure** › **Source for app updates**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

Every 15 minutes the integration reads `hapanel.json` (version, SHA-256, notes) and downloads `hapanel.apk` when it
is new. The previous version is kept (`hapanel-prev.apk`) for a rollback. Per-architecture APKs (`abis`) are used
where they match. Leave the field empty to place `hapanel.apk` and `hapanel.json` in `/config/hapanel/` yourself.

New app versions appear as `update.<display>_app`; installing keeps access, key and settings. Integration updates
come through the Marketplace (or HACS). See also [Beta channel](Beta-Channel.md).

</details>
