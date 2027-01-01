"""Diagnose-Download (ab 1.1.0 Hardware-Bericht; ab 3.0.1b6 Debug-Strategie Stufe 1: vollständiges Diagnose-Paket).

Gerät › ⋮ › „Diagnose herunterladen“ liefert alles, was für eine Fehlermeldung nötig ist, in einer Datei:
- Versionen (Integration, HA, App, Android, Profil, Update-Kanal) und Einstellungen des Displays,
- Selbsttest, Verlauf (wer hat Bildschirm/Schoner/Thermostat ausgelöst), Dashboard-Befunde,
- von der App (ab 3.1b6): App-Log, Absturzberichte mit Stacktrace, Zustand von Bildschirm und Hardware,
- den Hardware-Bericht (Sensoren, sysfs) für neue Geräteprofile.
Alles läuft durch redact.py (keine IP-/MAC-Adressen, E-Mail, Hostnamen, Schlüssel, Tokens, Gerätenamen), damit die
Datei an ein öffentliches GitHub-Issue gehängt werden kann. Ist das Display offline, steht der zuletzt geholte
App-Bericht drin.
"""

from __future__ import annotations

import time
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntry
from homeassistant.loader import async_get_integration

from . import redact
from .const import DOMAIN
from .devices import DeviceError, get_hub
from .update import app_version_key

DIAG_APP = "3.1b6"  # erste App mit „diag_report“
TIMEOUT = 15
MAX_FINDINGS = 50
# Einträge des gespeicherten Displays, die nichts zur Fehlersuche beitragen oder persönlich sind
# ab 3.2.2: esp_name (ESPHome-Name aus dem Displaynamen, seit 3.2.2b1)
_SKIP = frozenset({"name", "esp_name", "network", "user_id", "original_home"})
# letzter App-Bericht je Display (für offline)
_CACHE: dict[str, dict[str, Any]] = {}


async def _versions(hass: HomeAssistant) -> dict[str, Any]:
    integration = await async_get_integration(hass, DOMAIN)
    return {"integration": str(integration.version), "home_assistant": HA_VERSION}


async def _request(hub: Any, dev_id: str, kind: str) -> dict[str, Any]:
    try:
        res = await hub.async_request(dev_id, {"type": kind}, timeout=TIMEOUT)
    except (DeviceError, LookupError, TimeoutError):
        return {"error": "app did not answer"}
    rep = res.get("report") if isinstance(res, dict) else None
    return rep if isinstance(rep, dict) else {"error": "empty answer"}


def _findings(hass: HomeAssistant, dev_id: str) -> dict[str, Any]:
    from .checker import get_checker
    from .issues import problem_entries

    checker = get_checker(hass)
    res = checker.results.get(dev_id) or {}
    if res.get("error") or "analysis" not in res:
        return {"error": res.get("error") or "no check yet"}
    entries = problem_entries(res["analysis"], checker.ignored.get(res.get("dashboard")))
    return {
        "dashboard": res.get("dashboard"),
        "count": len(entries),
        "entries": [
            {"node": {k: v for k, v in e["node"].items() if k not in ("children", "findings")}, "findings": e["findings"]}
            for e in entries[:MAX_FINDINGS]
        ],
    }


async def _display(hass: HomeAssistant, hub: Any, dev_id: str) -> dict[str, Any]:
    from . import selfcheck, trace

    dev = hub.devices.get(dev_id) or {}
    online = dev_id in hub.online
    out: dict[str, Any] = {
        "versions": await _versions(hass) | {"app": dev.get("app_version"), "update_channel": dev.get("update_channel")},
        "online": online,
        "last_seen": dev.get("last_seen"),
        "settings": {k: v for k, v in dev.items() if k not in _SKIP},
        "screen": hub.screen.get(dev_id),
        "hw": hub.hw.get(dev_id),
        "self_check": await selfcheck.async_run(hass, dev_id),
        "history": trace.get(hass).entries(dev_id),
        "dashboard_findings": _findings(hass, dev_id),
        # ab 3.1.3b6 (Int#56): letzte Meldung zu Absturz/sicherem Modus/Kartenfehlern – bleibt auch offline erhalten
        "health": hub.health.get(dev_id),
        # ab 3.3.3: Verbindungsabbrüche der letzten 7 Tage mit vermuteter Ursache
        "connections": _connections(hass, dev_id),
    }
    if not online:
        out["app_report"] = _CACHE.get(dev_id) or {"error": "display not connected"}
        out["hardware_report"] = {"error": "display not connected"}
        return out
    if app_version_key(dev.get("app_version")) >= app_version_key(DIAG_APP):
        rep = await _request(hub, dev_id, "diag_report")
        if "error" not in rep:
            rep["fetched_at"] = int(time.time())
            _CACHE[dev_id] = rep
        out["app_report"] = rep
    else:
        out["app_report"] = {"error": f"app too old for the app report (needs {DIAG_APP})"}
    out["hardware_report"] = await _request(hub, dev_id, "hw_report")
    return out


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    hub = get_hub(hass)
    await hub.async_load()
    displays = [
        {"model": d.get("model"), "app_version": d.get("app_version"), "online": i in hub.online, "update_channel": d.get("update_channel")}
        for i, d in hub.devices.items()
    ]
    return redact.data({"versions": await _versions(hass), "options": dict(entry.options), "displays": displays})


async def async_get_device_diagnostics(hass: HomeAssistant, entry: ConfigEntry, device: DeviceEntry) -> dict[str, Any]:
    hub = get_hub(hass)
    await hub.async_load()
    dev_id = next((i[1] for i in device.identifiers if i[0] == DOMAIN), None)
    if dev_id is None or dev_id not in hub.devices:
        return {"error": "not a HA Panel display"}
    return redact.data(await _display(hass, hub, dev_id))


def _connections(hass: HomeAssistant, dev_id: str) -> dict[str, Any] | None:
    from . import connwatch  # noqa: PLC0415

    watch = connwatch.get(hass)
    return watch.diagnostics(dev_id) if watch is not None else None
