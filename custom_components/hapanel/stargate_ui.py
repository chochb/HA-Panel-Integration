"""Shelly Stargate: own display automation off while HA Panel runs (ab 3.0.1b5).

Stargate (cloud.shelly.stargate) is a protected system app: it keeps running in the background even when HA Panel is
the home screen (am force-stop restarts it, pm disable-user is refused). Its own brightness automation (by lux,
auto-dim after 5 s, radar motion wakes the screen) then keeps setting Android's brightness – Android writes its
minimum (1) to the backlight: "off" showed the dashboard faintly, "on" turned nearly black (XL, 11.12.).

While HA Panel runs, these Stargate settings are switched off via Shelly RPC (Ui/Motion.SetConfig). The previous
values are kept in the device entry (``stargate_ui``) and restored when switching back to Stargate or uninstalling.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

_LOGGER = logging.getLogger(__name__)

KEY = "stargate_ui"
TIMEOUT = 5


async def _rpc(hass: HomeAssistant, host: str, method: str, params: dict[str, Any] | None = None) -> Any:
    session = async_get_clientsession(hass)
    body: dict[str, Any] = {"id": 1, "method": method}
    if params:
        body["params"] = params
    async with session.post(f"http://{host}/rpc", json=body, timeout=TIMEOUT) as resp:
        data = await resp.json(content_type=None)
    if not isinstance(data, dict) or "error" in data:
        raise RuntimeError(f"{method}: {(data or {}).get('error') if isinstance(data, dict) else data}")
    return data.get("result")


async def _read(hass: HomeAssistant, host: str) -> dict[str, Any]:
    """Current Stargate values (wake_screen None = no radar on this model)."""
    ui = await _rpc(hass, host, "Ui.GetConfig") or {}
    bright = ui.get("brightness") or {}
    dim = bright.get("auto_dim") or {}
    try:
        motion = await _rpc(hass, host, "Motion.GetConfig", {"id": 0}) or {}
        wake = motion.get("wake_screen")
    except Exception:  # noqa: BLE001 – X2/X2i have no radar
        wake = None
    return {"auto": bright.get("auto"), "auto_dim": dim.get("enable"), "auto_dim_timeout": dim.get("timeout"),
            "wake_screen": wake}


async def _write(hass: HomeAssistant, host: str, vals: dict[str, Any]) -> None:
    dim: dict[str, Any] = {"enable": bool(vals.get("auto_dim"))}
    if vals.get("auto_dim") and vals.get("auto_dim_timeout"):
        dim["timeout"] = vals["auto_dim_timeout"]
    await _rpc(hass, host, "Ui.SetConfig", {"config": {"brightness": {"auto": bool(vals.get("auto")), "auto_dim": dim}}})
    if vals.get("wake_screen") is not None:
        await _rpc(hass, host, "Motion.SetConfig", {"id": 0, "config": {"wake_screen": bool(vals["wake_screen"])}})


async def async_quiet(hass: HomeAssistant, host: str, dev: dict[str, Any]) -> bool:
    """Stargate's automation off. Returns True if something changed (caller saves the device entry)."""
    cur = await _read(hass, host)
    if not cur.get("auto") and not cur.get("auto_dim") and not cur.get("wake_screen"):
        return False
    if not dev.get(KEY):
        dev[KEY] = cur
    await _write(hass, host, {"auto": False, "auto_dim": False, "wake_screen": False if cur.get("wake_screen") is not None else None})
    _LOGGER.info("Shelly Stargate display automation off on %s (was %s)", host, cur)
    return True


async def async_restore(hass: HomeAssistant, host: str, dev: dict[str, Any]) -> bool:
    """Previous Stargate values back (before Stargate becomes the home screen again)."""
    saved = dev.get(KEY)
    if not saved:
        return False
    try:
        await _write(hass, host, saved)
    except Exception as err:  # noqa: BLE001 – Stargate may still be starting; the values stay saved
        _LOGGER.warning("Shelly Stargate display settings of %s not restored: %s", host, err)
        return False
    dev.pop(KEY, None)
    return True
