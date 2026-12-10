# Installation

## Requirements

- Home Assistant 2025.1 or newer (Marketplace from 2026.11, before that HACS)
- Shelly Wall Display X2, X2i or XL (X1/X1i should work but are not tested yet) in the same network as Home Assistant
- A computer with `adb` (Android platform tools) and a USB cable – only once per display

## 1. Integration

1. Home Assistant 2026.11+: Settings › **Marketplace** › add a repository by link › `https://github.com/chochb/HA-Panel-Integration`.
   Older versions: HACS › ⋮ › **Custom repositories** › same URL, category **Integration**.
2. Install **HA Panel**, restart Home Assistant.
3. Settings › Devices & services › **Add integration** › *HA Panel*. Only one entry is allowed; it serves all displays.

The integration adds the sidebar page **HA Panel** (admins only) with all display settings: one tab per display, then the
sections *Overview*, *Screen* (incl. screensaver), *Thermostat*, *Functions* and *System*. Rarely used settings sit under
*Advanced* at the bottom of each card. A section can be linked directly, e.g. `/hapanel#screen`.
Status pills above each section show connection, versions and load; *Open device* leads to the HA device page. *?* in the
header explains the page and lets you hide help icons or entity switches; a card's info icon opens detailed help with diagrams.
The *⋮* menu of a card resets it to defaults or copies its settings to other displays.

## 2. App source

Integration › **Configure** › **Source for app updates**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

Every 15 minutes the integration reads `hapanel.json` (version, SHA-256, notes) from that URL and downloads
`hapanel.apk` when it is new. The previous version is kept (`hapanel-prev.apk`) so you can roll back from the
update entity. If `hapanel.json` lists per-architecture APKs (`abis`), the smaller `hapanel-<abi>.apk` is
installed on matching displays, otherwise the universal `hapanel.apk`. Leave the field empty to place `hapanel.apk` and `hapanel.json` in `/config/hapanel/` yourself.

## 3. adb on the display

The integration installs via adb over Wi-Fi on port 5555. This has to be switched on once:

1. Display: Settings › General › About device. Tap the rows **Firmware (F)** and **Hardware (H)**:
   - X2 with firmware 2.8.4 or newer: `H F H H F F F F`
   - older firmware and other models: `F H F F H F H H`
2. The Shelly developer options open. At the bottom tap **Open Android settings** › Developer options ›
   **USB debugging** on.
3. Connect the computer by USB:
   ```
   adb devices        # confirm the prompt on the display
   adb tcpip 5555
   ```
   Unplug the cable. Port 5555 stays open after reboots.

   From firmware 2.8.5 (X2i and others) you can skip the computer: turn on **Enable ADB over WiFi** in the developer options.

## 4. Set up a display

Two ways, same wizard:

- **Repair “Set up HA Panel”** – shown for every wall display of the Shelly integration without HA Panel.
- Integration › **Configure** › **Set up display** › IP address (and optional name).

Steps of the wizard:

1. checks port 5555 (shows the adb guide again if closed),
2. connects with the integration's own adb key – confirm **“Allow USB debugging?”** with
   **Always allow from this computer** on the display (wait up to 60 s),
3. asks for the dashboard (suggestion: area name of the display),
4. installs the app, makes it the home screen, sets up HA user, token and key,
5. offers to disable the display's Shelly entry.

After the app has signed in, the repair **“Finish switch from Shelly”** lists automations, scripts, scenes,
groups and helpers that use the Shelly entities and can hand over the entity IDs: Shelly entities get the
suffix `_shelly`, the HA Panel entities take their previous IDs. Nothing else needs to change.

## Updates

New app versions appear as `update.<display>_app`. Installing an update keeps access, key and settings.
Integration updates come through the Marketplace (or HACS) as usual.
