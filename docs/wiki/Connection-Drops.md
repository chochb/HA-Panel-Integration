# Connection drops

HA Panel watches the connection of every display to Home Assistant in the background. If a display drops the connection again and again, a **repair** appears under *Settings › System › Repairs* – with the probable cause and what you can do. No notification, at most one repair per display.

## When does the repair appear?

- From **5 drops within 24 hours** on one display.
- It disappears by itself once there are fewer than 3 drops in 24 hours.
- **Home Assistant restarts do not count** (all displays reconnect then, that is normal), and neither do installs or updates of the app.
- The repair lists the pattern and the latest drops with time, duration, cause and reason.

## Probable causes

HA Panel guesses the cause from the pattern of the drops. It cannot look inside your Wi-Fi – the result is a hint, not a proof.

| Pattern | Probable cause | Recommendation |
|---|---|---|
| Shortly after "screen on" (within 60 s) | Wi-Fi power saving of the display while the screen is off (e.g. Shelly Wall Display X2i) | Keep the app up to date (from 3.4.2 HA Panel checks the connection right after waking up and reconnects within seconds); check the access point near the display |
| App older than 3.4.2 | Known problem after waking up | Install the app update |
| Several displays at the same time | Network (router, access point, switch) or a busy Home Assistant | Router/access point log at these times, backups/updates in HA, power supply of the network devices |
| Different access point after the drop (app 3.4.11 or newer) | Roaming between two access points | Check Wi-Fi at the display, lower the transmit power of the farther access point, fast roaming/band steering off as a test |
| Weak Wi-Fi signal (below −75 dBm) | Wi-Fi reception at the display | Access point closer or an additional one, 2.4 GHz reaches further |
| App crashed or was restarted | Crash | Download the diagnostics and [report the problem](Reporting-Issues.md) |
| App or display restarted (HA lost the connection, the app reported no drop afterwards) | Crash, restart by hand, reinstall, power cut | Restarted it yourself? Ignore the repair. Otherwise diagnostics + [report](Reporting-Issues.md) |
| No pattern | unknown | Check Wi-Fi signal and power supply; diagnostics + report if it continues |

## Where to see the drops

- **Diagnostics of the display** (*Settings › Devices & services › HA Panel › display › Download diagnostics*): section *connections* lists every drop of the last 7 days with time, reason, duration, seconds after "screen on", Wi-Fi signal and the probable cause.
- Sensor **Connected** of the display: attributes *disconnects_24h* and *disconnect_cause*, plus *last_disconnect*, *last_disconnect_reason* and *last_disconnect_offline_s*. Use them in your own automations.

> [!NOTE]
> Seconds after "screen on" and the Wi-Fi signal come from the app (from 3.4.10). With older apps HA Panel recognises drops after waking up less reliably.
