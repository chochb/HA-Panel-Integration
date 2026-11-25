# HA Panel – Home Assistant integration

Companion integration for **HA Panel**, a native Android dashboard app for wall displays
(Shelly Wall Display). The app renders a Lovelace dashboard natively instead of in a WebView.
HA Panel runs stand-alone: no ShellyElevate, no Shelly Stargate integration (since 0.38.0).

## What it does

- Every display is a Home Assistant device: dashboard and mode (light/dark/automatic) selection,
  dark-mode and screen controls, connection and performance sensors.
- The assigned dashboard is checked against the capabilities the app reports. Findings appear
  as repairs; fixable ones can be replaced or removed there (a backup is stored first).
- New displays are approved through a repair; each display gets its own key.
- Sensors (light, proximity, temperature, humidity), relays, buttons and input of the display
  come from the app itself.
- Service `hapanel.install` installs or updates the app on a display via its own adb access
  (IP address), APK from `/config/hapanel/hapanel.apk`.
- New displays: repair “Set up HA Panel” for wall displays of the Shelly integration, or
  *Configure › Set up display* (IP address, adb guide, approval on the display, dashboard, install).
- Icons from custom icon sets (`ios:`, `phu:` …) are resolved by a small script in an admin's
  browser and served to the app.

The comparison and development tools (former sidebar page) live in a separate development
environment since 0.19.0.

## Installation

Copy `custom_components/hapanel` into your Home Assistant `config/custom_components`,
restart Home Assistant and add the integration *HA Panel*.

## Development

- Tests: `pytest` (analyzer tests run without Home Assistant; integration tests need
  `pytest-homeassistant-custom-component`). `tests/capabilities.json` holds sample app capabilities.
