# Reporting issues

Something does not work? One file tells us almost everything. Please attach it to every bug report.

## 1. Download the diagnostics

Settings › Devices & services › HA Panel › your display › ⋮ › **Download diagnostics**.

Shortcut: HA Panel sidebar › display › System › Self-check › **Download diagnostics** or **Report a problem** (opens the form with your versions filled in).

The file contains versions, the display settings, the self-check, the history (what switched the screen and why), dashboard findings, the app log (last 500 lines), crash reports with stack trace (app 3.1 or newer), screen and hardware state and the hardware report.

It contains **no** IP or MAC addresses, e-mail addresses, host names, keys, tokens or the display name. Have a quick look anyway before you upload it.

Display offline? The file still contains the last app report Home Assistant received.

## App crashes, safe mode, error cards

From app 3.3.4 with integration 3.1.3, problems on the display show up under *Settings › Repairs*:

- **HA Panel crashed** – the app closed unexpectedly. The repair names the error and the code line.
- **HA Panel in safe mode** – the app crashed three times within five minutes while showing the dashboard and now starts without it, so the display stays connected. As soon as you change the dashboard in Home Assistant or choose another one for the display, it is loaded again; *Load dashboard again* on the display does the same.
- **Card(s) could not be shown** – one card failed; it shows an error card, the rest of the dashboard works.

For all three: attach the diagnostics and the **YAML of the dashboard** (dashboard › ⋮ › Edit › ⋮ › Raw configuration editor; remove anything private) – with it we can reproduce the crash on our test displays.

## Memory keeps growing

From app 3.4.5b6 the display watches its own memory. If the memory left after a cleanup reaches three times the value after start (and at least 48 MB more), it counts on the display which kinds of objects fill the memory and keeps a **memory report**: class names with counts and sizes plus a few internal counters. No texts, entities or dashboard content; the snapshot used for counting is deleted right away. A comparison report is taken 15 minutes after start. Taking a report pauses the app for 1–3 seconds, at most every 6 hours.

The reports are in the diagnostics (`memory_reports`) and in the app log (lines starting with *Speicherbericht*). If your display slows down or restarts after hours, attach the diagnostics from **before** you restart the app.

## 2. Optional: debug log

Only if we ask for it, or for problems with installing or on the Home Assistant side: Settings › Devices & services › HA Panel › ⋮ › **Enable debug logging**, reproduce the problem, then **Disable debug logging**. Home Assistant downloads the log file. With integration 3.0.1b8 and app 3.1b7 the displays switch to verbose logging at the same time: their log, sensor values and brightness changes end up in the same file.

> [!WARNING]
> This log comes from Home Assistant and is **not** anonymised by HA Panel. Search it for IP addresses and names before you upload it.

## 3. Open the issue

[New bug report](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): what you did, what you expected, what happened, then drop the files in.

## Tips

- Note the time it happened: history and log have timestamps.
- For display problems a photo or screenshot helps a lot.
