"""Hell/Dunkel automatisch (ab 0.51.0, HP-042).

Bei Modus „Automatisch“ entscheidet der Schalter „Dunkelmodus“. Wer ihn setzt, wählt man je Display
(devices[id]["auto_mode"]):
- switch: niemand (Schalter von Hand oder per eigener HA-Automation, wie bisher)
- sun: Sonnenstand (sun.sun unter dem Horizont = dunkel)
- times: feste Uhrzeiten (dunkel ab „dark“, hell ab „light“, über Mitternacht)
Geschaltet wird nur beim Wechsel (und beim Einstellen); ein Umschalten von Hand gilt bis zum nächsten Wechsel.
"""

from __future__ import annotations

from datetime import datetime, time
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

SOURCES = ("switch", "sun", "times")
DEFAULT = {"source": "switch", "dark": "21:00", "light": "07:00"}


def _hhmm(v: Any, fallback: str) -> str:
    try:
        h, m = str(v).split(":")[:2]
        return time(int(h), int(m)).strftime("%H:%M")
    except (TypeError, ValueError):
        return fallback


def config(dev: dict[str, Any]) -> dict[str, str]:
    raw = dev.get("auto_mode") if isinstance(dev.get("auto_mode"), dict) else {}
    src = raw.get("source") if raw.get("source") in SOURCES else DEFAULT["source"]
    return {"source": src, "dark": _hhmm(raw.get("dark"), DEFAULT["dark"]), "light": _hhmm(raw.get("light"), DEFAULT["light"])}


def validate(changes: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    if "source" in changes:
        if changes["source"] not in SOURCES:
            raise ValueError(f"source must be one of {SOURCES}")
        out["source"] = changes["source"]
    for k in ("dark", "light"):
        if k in changes:
            v = _hhmm(changes[k], "")
            if not v:
                raise ValueError(f"{k} must be HH:MM")
            out[k] = v
    return out


def desired(hass: HomeAssistant, cfg: dict[str, str], now: datetime | None = None) -> bool | None:
    """Dunkel laut Quelle; None = keine Vorgabe (Schalter von Hand, kein Sonnenstand)."""
    if cfg["source"] == "sun":
        st = hass.states.get("sun.sun")
        return None if st is None or st.state not in ("above_horizon", "below_horizon") else st.state == "below_horizon"
    if cfg["source"] == "times":
        t = (now or dt_util.now()).strftime("%H:%M")
        dark, light = cfg["dark"], cfg["light"]
        if dark == light:
            return None
        return (dark <= t < light) if dark < light else (t >= dark or t < light)
    return None


class DayNight:
    """Setzt „Dunkelmodus“ der Displays mit Modus „Automatisch“ beim Wechsel der Quelle."""

    def __init__(self, hass: HomeAssistant, hub: Any) -> None:
        self.hass = hass
        self.hub = hub
        self._last: dict[str, bool | None] = {}

    def reset(self, dev_id: str) -> None:
        self._last.pop(dev_id, None)

    @callback
    def async_check(self, *_args: Any) -> None:
        for dev_id, dev in list(self.hub.devices.items()):
            want = desired(self.hass, config(dev)) if dev.get("mode") == "auto" else None
            if want is None:
                self._last.pop(dev_id, None)
                continue
            if self._last.get(dev_id) == want:
                continue
            self._last[dev_id] = want
            if bool(dev.get("night", False)) != want:
                self.hass.async_create_task(self.hub.async_set_night(dev_id, want))
