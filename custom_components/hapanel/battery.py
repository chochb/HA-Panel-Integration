"""Akkuautomatik je Display (ab 2.4.0, HP-117).

Laden an bei höchstens „start“ %, aus ab „stop“ %, dazwischen bleibt es, wie es ist (Hysterese).

Weg (method): „device“ = die App stoppt/startet das Android-eigene Laden (ab App 2.47b2, Befehl set_charging; geht
nur, wenn das Gerät einen Kernel-Schalter hat und die App ihn schreiben darf, meist root → hw charge_ctl).
„switch“ = eine Entität schalten (z. B. Steckdose am Netzteil). „auto“ = Gerät, wenn es kann, sonst Entität.
Schutz Entität: ist das Display länger als „offline_min“ Minuten getrennt (Akku leer?), wird eingeschaltet.
Schutz Gerät: die App lädt unter 10 % selbst wieder; Automatik aus → Laden wieder an.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.util import dt as dt_util

DOMAINS = ("switch", "input_boolean", "light", "fan")
METHODS = ("auto", "device", "switch")
DEFAULTS: dict[str, Any] = {"enabled": False, "method": "auto", "switch": "", "start": 20, "stop": 80,
                            "offline_on": True, "offline_min": 10}
INTERVAL = timedelta(minutes=1)


def config(dev: dict[str, Any]) -> dict[str, Any]:
    raw = dev.get("battery_auto") if isinstance(dev.get("battery_auto"), dict) else {}
    return normalize({**DEFAULTS, **raw})


def normalize(c: dict[str, Any]) -> dict[str, Any]:
    out = dict(DEFAULTS)
    out["enabled"] = bool(c.get("enabled"))
    out["method"] = c.get("method") if c.get("method") in METHODS else "auto"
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
    if "method" in changes and changes["method"] not in METHODS:
        raise ValueError(f"method must be one of {METHODS}")
    return {k: v for k, v in changes.items() if k in DEFAULTS}


def method(cfg: dict[str, Any], hw: dict[str, Any]) -> str | None:
    """Wirksamer Weg: "device", "switch" oder None (nichts möglich)."""
    can = bool(hw.get("charge_ctl"))
    if cfg["method"] == "device":
        return "device" if can else None
    if cfg["method"] == "switch":
        return "switch" if cfg["switch"] else None
    return "device" if can else ("switch" if cfg["switch"] else None)


def decide(cfg: dict[str, Any], level: int | None, online: bool, offline_since: datetime | None,
           switch_on: bool | None, now: datetime | None = None, via: str = "switch") -> bool | None:
    """Soll geladen werden (True) oder nicht (False)? None = nichts tun. via: "switch" oder "device"."""
    if not cfg["enabled"] or (via == "switch" and not cfg["switch"]):
        return None
    if not online:
        if via == "switch" and cfg["offline_on"] and offline_since is not None and switch_on is False:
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
            hw = self.hub.hw.get(dev_id) or {}
            online = dev_id in self.hub.online
            via = method(cfg, hw) if cfg["enabled"] else None
            if via != "device" and online and hw.get("charge_ctl") and hw.get("charge_on") is False:
                self._device(dev_id, True, hw.get("battery"))   # Automatik aus/anderer Weg: Laden nicht gestoppt lassen
                continue
            if via is None:
                continue
            if via == "device":
                on = hw.get("charge_on")
                on = on if isinstance(on, bool) else None
            else:
                st = self.hass.states.get(cfg["switch"])
                on = None if st is None or st.state in ("unavailable", "unknown") else st.state == "on"
            level = hw.get("battery")
            want = decide(cfg, int(level) if isinstance(level, (int, float)) else None, online,
                          self._offline_since(dev_id), on, via=via)
            if want is None:
                continue
            if via == "device":
                self._device(dev_id, want, level)
                continue
            self.last[dev_id] = {"action": "on" if want else "off", "at": dt_util.utcnow().isoformat(),
                                 "level": level, "offline": not online, "via": "switch"}
            self.hass.async_create_task(self.hass.services.async_call(
                "homeassistant", "turn_on" if want else "turn_off", {"entity_id": cfg["switch"]}, blocking=False))

    def _device(self, dev_id: str, on: bool, level: Any) -> None:
        prev = self.last.get(dev_id) or {}
        if prev.get("via") == "device" and prev.get("action") == ("on" if on else "off") and prev.get("pending"):
            return   # Befehl läuft noch
        self.last[dev_id] = {"action": "on" if on else "off", "at": dt_util.utcnow().isoformat(), "level": level,
                             "offline": False, "via": "device", "pending": True}

        async def run() -> None:
            ok = False
            try:
                res = await self.hub.async_request(dev_id, {"type": "set_charging", "enabled": on}, timeout=15)
                ok = bool((res or {}).get("ok", True)) if isinstance(res, dict) else bool(res)
            except Exception:  # noqa: BLE001 – Display weg/zu alt: beim nächsten Lauf erneut
                ok = False
            entry = self.last.get(dev_id) or {}
            entry["pending"] = False
            entry["ok"] = ok

        self.hass.async_create_task(run())

    def status(self, dev_id: str) -> dict[str, Any]:
        hw = self.hub.hw.get(dev_id) or {}
        cfg = config(self.hub.devices.get(dev_id) or {})
        return {"level": hw.get("battery"), "charging": hw.get("charging"), "last": self.last.get(dev_id),
                "charge_ctl": bool(hw.get("charge_ctl")), "charge_on": hw.get("charge_on"), "via": method(cfg, hw)}
