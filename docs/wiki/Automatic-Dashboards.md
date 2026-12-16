# Automatic dashboards

Dashboards that build themselves (the HA **Overview**, Areas, simon42, Grafit and other strategies) work on the display too, without a browser.

![How automatic dashboards are built](../images/wiki/strategy-flow.svg)

## Set it up

1. Install the strategy dashboard in Home Assistant as usual (e.g. simon42 via HACS).
2. Open **HA Panel** › display › **Dashboard and appearance** › card **Dashboard** and pick it. **Overview** is in the list.
3. Done. The integration computes the views and sends them to the display.

> [!TIP]
> Sub pages linked from the current view are built ahead and open instantly. Adjust under *Dashboard and appearance › Performance*.

## Typical situations

| If … | then … |
|---|---|
| you add a device, area or entity | the dashboard is computed again in the background |
| nothing really changed | the display does not reload |
| you tap an area or summary tile | the page opens temporarily; swipe right or tap back to return |
| a strategy cannot run | its error shows on the display and in the HA log (`custom_components.hapanel.strategy`) |
| a strategy card has options the app does not draw | it is listed as an issue, but no repair (automatic dashboards cannot be edited) |

<details>
<summary>Compatibility</summary>

| Dashboard | Strategy | Status | Notes |
|---|---|---|---|
| Overview (HA 2026.x home page) | `home` | ✅ | also the default dashboard `lovelace` without own config |
| Areas | `areas` | ✅ | |
| Map | `map` | ✅ | |
| Unused entities / original states | `original-states` | ✅ | |
| [simon42 Dashboard Strategy](https://github.com/TheRealSimon42/simon42-dashboard-strategy) | `custom:simon42-dashboard` | ✅ | summary, lights, covers and climate group cards drawn natively |
| [Grafit](https://github.com/dnlbbrg/grafit-cards) | `custom:grafit` | ✅ | room, glance, home, columns, media and key cards native with live updates; arranging keys, sheets and the wall mode are not available |
| Automatic sections | `common-controls`, `device`, `entities` | ✅ | section and view strategies inside normal dashboards |
| Other custom strategies | `custom:…` | 🟡 usually | works when loaded as a classic script resource; ES module resources not yet |

Please [report](https://github.com/chochb/HA-Panel-Integration/issues/new) strategies that do not work.

</details>

<details>
<summary>How it works</summary>

- The integration runs the dashboard's **own strategy code** in an embedded JavaScript engine
  ([QuickJS](https://pypi.org/project/quickjs-ng/), or V8 via [mini-racer](https://pypi.org/project/mini-racer/) on
  glibc systems) with the rights of the display's HA user. Nothing is rebuilt or guessed: the result is the same as in
  your browser.
- The result is cached and recomputed after registry or dashboard changes and every 15 minutes.
- Custom cards of a strategy are drawn natively where HA Panel knows them; the integration takes their entities,
  tiles, headings and texts from the card's own code, the app applies the live states.
- Grafit cards placed by hand in a normal dashboard (room, home, glance, media, key, cameras) are computed the same way
  (integration 3.1.3b2 and app 3.3.4b3 or later); the rest of such a dashboard stays as stored.
- Preloaded pages: *Automatic* (2, 4 or 6 by device memory) or 0–16. A page costs about 5 MB; pre-building stops at 60 % app memory.

</details>

<details>
<summary>Requirements</summary>

- Integration 2.0 / app 2.35 or newer.
- `quickjs-ng` and `mini-racer` are requirements of the integration; Home Assistant installs them (x86-64, ARM64).
  Nothing is downloaded at runtime. The first computation of a large dashboard takes a few seconds, later ones come from the cache.

</details>
