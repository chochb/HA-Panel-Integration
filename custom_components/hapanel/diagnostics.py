"""Diagnostics (ab 1.1.0): hardware report of a display for new device profiles (e.g. Sonoff NSPanel Pro).

The device download asks the app (2.32+) for its hardware report: build data, sensors, sysfs and input nodes, home
apps. Only fields without addresses, keys or tokens are included, so the file can be attached to a GitHub issue.
"""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntry

from .const import DOMAIN
from .devices import get_hub

# Fields of the stored device that are safe to share
_SAFE = ("model", "app_version", "width", "height", "density", "hardware", "providers")


def _device(hub: Any, dev_id: str) -> dict[str, Any]:
    dev = hub.devices.get(dev_id) or {}
    return {k: dev.get(k) for k in _SAFE if k in dev} | {"online": dev_id in hub.online, "hw": hub.hw.get(dev_id)}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: ConfigEntry) -> dict[str, Any]:
    hub = get_hub(hass)
    await hub.async_load()
    return {"displays": [_device(hub, dev_id) for dev_id in hub.devices]}


async def async_get_device_diagnostics(hass: HomeAssistant, entry: ConfigEntry, device: DeviceEntry) -> dict[str, Any]:
    hub = get_hub(hass)
    await hub.async_load()
    dev_id = next((i[1] for i in device.identifiers if i[0] == DOMAIN), None)
    if dev_id is None:
        return {"error": "not a HA Panel display"}
    out: dict[str, Any] = {"display": _device(hub, dev_id)}
    if dev_id not in hub.online:
        out["report"] = {"error": "display not connected"}
        return out
    try:
        res = await hub.async_request(dev_id, {"type": "hw_report"}, timeout=15)
        out["report"] = res.get("report") or {"error": "app does not support the hardware report (needs 2.32)"}
    except (LookupError, TimeoutError):
        out["report"] = {"error": "app did not answer (needs 2.32)"}
    return out
