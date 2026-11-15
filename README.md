# HA Panel – Home Assistant integration

Companion integration for **HA Panel**, a native Android dashboard app for wall displays
(Shelly Wall Display). The app renders a Lovelace dashboard natively instead of in a WebView.

## Step 1: Panel Builder

Adds a *Panel-Builder* entry to the sidebar (admins only):

- pick a storage-mode dashboard,
- see for every view, section, card, badge and option whether HA Panel can render it
  (*geht* / *teilweise* / *überflüssig* / *geht nicht*),
- remove what the panel cannot use – in place (a backup is stored first and can be restored)
  or as a new dashboard.

The list of supported features lives in `custom_components/hapanel/capabilities.json`
and follows the app version.

## Installation

Copy `custom_components/hapanel` into your Home Assistant `config/custom_components`,
restart Home Assistant and add the integration *HA Panel*.

## Development

- Frontend: `cd frontend && npm install && npm run build` (writes `custom_components/hapanel/frontend/hapanel-builder.js`)
- Tests: `pytest` (analyzer tests run without Home Assistant; integration tests need
  `pytest-homeassistant-custom-component`)
