# Automatic dashboards

Some dashboards contain no cards at all, only a *strategy*: a piece of frontend code that builds the views from your
areas, devices and entities every time the dashboard opens. The Home Assistant **Overview** works this way, and so do
community dashboards such as simon42 or Grafit.

From integration **2.0** and app **2.35**, HA Panel shows these dashboards too, without a browser:

- The integration runs the dashboard's **own strategy code** in an embedded JavaScript engine
  ([QuickJS](https://pypi.org/project/quickjs-ng/), or V8 via [mini-racer](https://pypi.org/project/mini-racer/) where
  it loads) with the rights of the display's HA user, and sends the
  finished views to the panel. Nothing is rebuilt or guessed: the result is the same as in your browser.
- The result is kept. After changes to devices, areas, floors, labels, entities or dashboards (and every 15 minutes)
  it is computed again in the background; a panel only reloads when the result really changed. Opening the dashboard
  on the panel has no extra delay, states stay live as usual.
- Custom cards of a strategy are drawn natively where HA Panel knows them. The integration takes what such a card
  would show (which entities, its tiles, headings and texts in your language) from the card's own code; the app
  applies the live states.

Pick the dashboard of a display as usual (device page › *Dashboard*, or the sidebar). **Overview** is in the list.

## On the panel

- **Overview links:** area tiles open the area pages; the summary tiles open the HA pages *Lights*, *Climate*,
  *Security*, *Maintenance* and *Energy*. The panel shows such a page temporarily; the back arrow or a swipe returns
  to its own dashboard, which stays built meanwhile (instant return).
- **Back:** in any sub page, swipe right or tap the round back button (also without a title bar).
- **Preloaded pages:** sub pages linked from the current view are built ahead after 10 s without touch and then open
  instantly. Sidebar › *Dashboard* › *Advanced* › *Preloaded pages*: *Automatic* (2, 4 or 6 by device memory) or
  0–16. A page costs about 5 MB of app memory; the app stops pre-building when its memory is 60 % full.
- **Check:** automatic dashboards are checked like others, but cannot be edited, so they raise no repairs; links to
  HA settings pages and HA-internal buttons are not counted (the panel stays where it is when tapped).

## Compatibility

| Dashboard | Strategy | Status | Notes |
|---|---|---|---|
| Overview (HA 2026.x home page) | `home` | ✅ supported | also the default dashboard `lovelace` without own config |
| Areas | `areas` | ✅ supported | |
| Map | `map` | ✅ supported | |
| Unused entities / original states | `original-states` | ✅ supported | |
| [simon42 Dashboard Strategy](https://github.com/TheRealSimon42/simon42-dashboard-strategy) | `custom:simon42-dashboard` | ✅ supported | summary, lights, covers and climate group cards drawn natively |
| [Grafit](https://github.com/dnlbbrg/grafit-cards) | `custom:grafit` | ✅ supported | room, glance, home, columns, media and key cards drawn natively with live updates; arranging keys, sheets and the wall mode are not available |
| Automatic sections | `common-controls`, `device`, `entities` | ✅ supported | section strategies (and view strategies) inside normal dashboards |
| Other custom strategies | `custom:…` | 🟡 usually | works when the strategy is loaded as a classic script resource; ES module resources are not supported yet |

A strategy that cannot run shows its error on the panel and in the HA log (`custom_components.hapanel.strategy`).
Please [report](https://github.com/chochb/HA-Panel-Integration/issues/new) strategies that do not work.

## Requirements

- Integration 2.0 or newer, app 2.35 or newer.
- The engines (`quickjs-ng`, `mini-racer`) are requirements of the integration; Home Assistant installs them
  (x86-64 and ARM64). Nothing is downloaded at runtime. On Home Assistant OS / container (musl) QuickJS runs, V8 only
  loads on glibc systems. First computation of a large dashboard takes a few seconds with QuickJS, later ones come
  from the cache.
