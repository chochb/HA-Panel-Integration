"""Akkuautomatik je Display (ab 2.4.0, HP-117).

Android lässt Apps das Laden nicht abschalten; deshalb schaltet die Integration eine Entität (z. B. eine Steckdose,
an der das Netzteil des Tablets hängt): ein bei höchstens „start“ %, aus ab „stop“ %. Dazwischen bleibt sie, wie sie
ist (Hysterese). Schutz: ist das Display länger als „offline_min“ Minuten getrennt (Akku leer?), wird eingeschaltet.
Geschaltet wird mit homeassistant.turn_on/turn_off (switch, input_boolean, light …).
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

DOMAINS = ("switch", "input_boolean", "light", "fan")
DEFAULTS: dict[str, Any] = {"enabled": False, "switch": "", "start": 20, "stop": 80, "offline_on": True, "offline_min": 10}
INTERVAL = timedelta(minutes=1)


def config(dev: dict[str, Any]) -> dict[str, Any]:
    raw = dev.get("battery_auto") if isinstance(dev.get("battery_auto"), dict) else {}
    return normalize({**DEFAULTS, **raw})


def normalize(c: dict[str, Any]) -> dict[str, Any]:
    out = dict(DEFAULTS)
    out["enabled"] = bool(c.get("enabled"))
    sw = str(c.get("switch") or "")
    out["switch"] = sw if sw.split(".")[0] in DOMAINS else ""
    try:
        out["start"] = max(5, min(int(c.get("start", 20)), 95))
        out["stop"] = max(out["start"] + 5, min(int(c.get("stop", 80)), 100))
        out["offline_min"] = max(1, min(int(c.get("offline_min", 10)), 1440))
    except (TypeError, ValueError):
        pass
    out["offline_on"] = bool(c.get("offline_on", True))
    return out


def validate(changes: dict[str, Any]) -> dict[str, Any]:
    if "switch" in changes and changes["switch"] and str(changes["switch"]).split(".")[0] not in DOMAINS:
        raise ValueError(f"switch must be one of the domains {DOMAINS}")
    return {k: v for k, v in changes.items() if k in DEFAULTS}


def decide(cfg: dict[str, Any], level: int | None, online: bool, offline_since: datetime | None,
           switch_on: bool | None, now: datetime | None = None) -> bool | None:
    """Soll die Entität an (True) oder aus (False) sein? None = nichts tun."""
    if not cfg["enabled"] or not cfg["switch"]:
        return None
    if not online:
        if cfg["offline_on"] and offline_since is not None and switch_on is False:
            if (now or dt_util.utcnow()) - offline_since >= timedelta(minutes=cfg["offline_min"]):
                return True
        return None
    if level is None:
        return None
    if level <= cfg["start"] and switch_on is not True:
        return True
    if level >= cfg["stop"] and switch_on is not False:
        return False
    return None


class BatteryAuto:
    """Prüft bei jeder Akkumeldung und jede Minute (Offline-Schutz) alle Displays mit Akkuautomatik."""

    def __init__(self, hass: HomeAssistant, hub: Any) -> None:
        self.hass = hass
        self.hub = hub
        self.last: dict[str, dict[str, Any]] = {}  # dev_id -> {action, at, level}

    def _offline_since(self, dev_id: str) -> datetime | None:
        if dev_id in self.hub.online:
            return None
        seen = (self.hub.devices.get(dev_id) or {}).get("last_seen")
        return dt_util.parse_datetime(seen) if seen else None

    @callback
    def async_check(self, *args: Any) -> None:
        only = args[0] if args and isinstance(args[0], str) else None
        for dev_id, dev in list(self.hub.devices.items()):
            if only and dev_id != only:
                continue
            cfg = config(dev)
            if not cfg["enabled"] or not cfg["switch"]:
                continue
            st = self.hass.states.get(cfg["switch"])
            sw = None if st is None or st.state in ("unavailable", "unknown") else st.state == "on"
            hw = self.hub.hw.get(dev_id) or {}
            level = hw.get("battery")
            want = decide(cfg, int(level) if isinstance(level, (int, float)) else None, dev_id in self.hub.online,
                          self._offline_since(dev_id), sw)
            if want is None:
                continue
            self.last[dev_id] = {"action": "on" if want else "off", "at": dt_util.utcnow().isoformat(),
                                 "level": level, "offline": dev_id not in self.hub.online}
            self.hass.async_create_task(self.hass.services.async_call(
                "homeassistant", "turn_on" if want else "turn_off", {"entity_id": cfg["switch"]}, blocking=False))

    def status(self, dev_id: str) -> dict[str, Any]:
        hw = self.hub.hw.get(dev_id) or {}
        return {"level": hw.get("battery"), "charging": hw.get("charging"), "last": self.last.get(dev_id)}
