"""Anwesenheit je Display (ab 2.4.0, HP-118).

Ein oder mehrere Entitäten (Präsenz-/Bewegungsmelder, Personen, Schalter) und/oder ein Bereich bestimmen, ob jemand
da ist. Die Integration wertet aus und schickt dem Display {"type": "presence", ...}; das Display entscheidet selbst:
- absent: was bei Abwesenheit passiert (none | saver | off), present: was bei Rückkehr (none | saver | on)
- live: Live-Aktivitäten nur bei Anwesenheit zeigen; sie laufen im Hintergrund weiter (Automationen schicken sie
  einfach immer an alle Displays)
Anwesend sofort, abwesend erst nach „delay“ Sekunden ohne Anwesenheit (Bewegungsmelder fallen oft kurz ab).
"""

from __future__ import annotations

from typing import Any, Callable

from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.event import async_call_later

ABSENT = ("none", "saver", "off")
PRESENT = ("none", "saver", "on")
# Bereich: diese Melder zählen (binary_sensor mit passender Geräteklasse)
AREA_CLASSES = ("occupancy", "presence", "motion")
DEFAULTS: dict[str, Any] = {"enabled": False, "entities": [], "area": "", "delay": 300, "absent": "none",
                            "present": "none", "live": True}
PRESENT_STATES = ("on", "home", "occupied", "detected", "present", "true")


def config(dev: dict[str, Any]) -> dict[str, Any]:
    raw = dev.get("presence") if isinstance(dev.get("presence"), dict) else {}
    return normalize({**DEFAULTS, **raw})


def normalize(c: dict[str, Any]) -> dict[str, Any]:
    out = dict(DEFAULTS)
    out["enabled"] = bool(c.get("enabled"))
    ents = c.get("entities") if isinstance(c.get("entities"), list) else []
    out["entities"] = [str(e) for e in ents if isinstance(e, str) and "." in e][:20]
    out["area"] = str(c.get("area") or "")
    try:
        out["delay"] = max(0, min(int(c.get("delay", DEFAULTS["delay"])), 86400))
    except (TypeError, ValueError):
        pass
    out["absent"] = c.get("absent") if c.get("absent") in ABSENT else DEFAULTS["absent"]
    out["present"] = c.get("present") if c.get("present") in PRESENT else DEFAULTS["present"]
    out["live"] = bool(c.get("live", True))
    return out


def validate(changes: dict[str, Any]) -> dict[str, Any]:
    if "absent" in changes and changes["absent"] not in ABSENT:
        raise ValueError(f"absent must be one of {ABSENT}")
    if "present" in changes and changes["present"] not in PRESENT:
        raise ValueError(f"present must be one of {PRESENT}")
    if "entities" in changes and not isinstance(changes["entities"], list):
        raise ValueError("entities must be a list")
    return {k: v for k, v in changes.items() if k in DEFAULTS}


def is_present_state(entity_id: str, state: str | None) -> bool:
    """Zustand einer Entität als „jemand da“: an/zuhause/belegt; Zonen und Zähler über 0."""
    if state is None:
        return False
    s = str(state).lower()
    if s in PRESENT_STATES:
        return True
    if entity_id.split(".")[0] in ("zone", "sensor", "counter", "input_number"):
        try:
            return float(s) > 0
        except ValueError:
            return False
    return False


def area_entities(hass: HomeAssistant, area_id: str) -> list[str]:
    """Melder des Bereichs (eigener Bereich oder über das Gerät) mit Geräteklasse Belegung/Präsenz/Bewegung."""
    if not area_id:
        return []
    from homeassistant.helpers import device_registry as dr, entity_registry as er

    ereg, dreg = er.async_get(hass), dr.async_get(hass)
    out = []
    for e in ereg.entities.values():
        if e.domain != "binary_sensor" or e.disabled_by:
            continue
        area = e.area_id
        if not area and e.device_id:
            dev = dreg.async_get(e.device_id)
            area = dev.area_id if dev else None
        if area != area_id:
            continue
        st = hass.states.get(e.entity_id)
        dc = (st.attributes.get("device_class") if st else None) or e.device_class or e.original_device_class
        if dc in AREA_CLASSES:
            out.append(e.entity_id)
    return out


def watched(hass: HomeAssistant, cfg: dict[str, Any]) -> list[str]:
    return list(dict.fromkeys([*cfg["entities"], *area_entities(hass, cfg["area"])]))


def evaluate(hass: HomeAssistant, cfg: dict[str, Any]) -> bool | None:
    """Jemand da? None = nichts gewählt (keine Vorgabe)."""
    ids = watched(hass, cfg)
    if not ids:
        return None
    return any(is_present_state(i, (hass.states.get(i).state if hass.states.get(i) else None)) for i in ids)


def payload(cfg: dict[str, Any], present: bool | None) -> dict[str, Any]:
    """Auftrag ans Display (App ab 2.47); known=False hebt alles auf (Anwesenheit aus oder nichts gewählt)."""
    known = cfg["enabled"] and present is not None
    return {"type": "presence", "known": known, "present": bool(present) if known else True,
            "absent": cfg["absent"], "present_action": cfg["present"], "live": cfg["live"]}


class PresenceWatch:
    """Verfolgt die Anwesenheit je Display und schickt Wechsel ans Display (abwesend erst nach der Wartezeit)."""

    def __init__(self, hass: HomeAssistant, hub: Any) -> None:
        self.hass = hass
        self.hub = hub
        self.state: dict[str, bool | None] = {}  # gemeldeter Stand je Display
        self._raw: dict[str, bool | None] = {}
        self._timers: dict[str, Callable[[], None]] = {}
        self._ids: dict[str, set[str]] = {}
        self._unsub: Callable[[], None] | None = None

    def start(self) -> Callable[[], None]:
        self._unsub = self.hass.bus.async_listen(EVENT_STATE_CHANGED, self._on_state)
        self.refresh()
        return self.stop

    @callback
    def stop(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None
        for t in self._timers.values():
            t()
        self._timers.clear()

    @callback
    def refresh(self, *_args: Any) -> None:
        """Beobachtete Entitäten neu bestimmen (Konfiguration, Register) und alle Displays prüfen."""
        self._ids = {}
        for dev_id, dev in list(self.hub.devices.items()):
            cfg = config(dev)
            self._ids[dev_id] = set(watched(self.hass, cfg)) if cfg["enabled"] else set()
            self._check(dev_id, force=True)

    @callback
    def _on_state(self, event: Event) -> None:
        eid = event.data.get("entity_id")
        for dev_id, ids in self._ids.items():
            if eid in ids:
                self._check(dev_id)

    @callback
    def _check(self, dev_id: str, force: bool = False) -> None:
        dev = self.hub.devices.get(dev_id)
        if dev is None:
            return
        cfg = config(dev)
        now = evaluate(self.hass, cfg) if cfg["enabled"] else None
        if now is None and self.state.get(dev_id) is None and not cfg["enabled"]:
            self._raw[dev_id] = None  # nie benutzt: nichts senden
            return
        if not force and now == self._raw.get(dev_id):
            return
        self._raw[dev_id] = now
        timer = self._timers.pop(dev_id, None)
        if timer:
            timer()
        if now is False and cfg["delay"] > 0 and self.state.get(dev_id) is not False:
            @callback
            def _later(_now: Any) -> None:
                self._timers.pop(dev_id, None)
                if self._raw.get(dev_id) is False:
                    self._set(dev_id, False)
            self._timers[dev_id] = async_call_later(self.hass, cfg["delay"], _later)
            if force:
                self.push(dev_id)
            return
        self._set(dev_id, now, force)

    @callback
    def _set(self, dev_id: str, present: bool | None, force: bool = False) -> None:
        changed = self.state.get(dev_id) != present
        if not force and not changed:
            return
        self.state[dev_id] = present
        self.push(dev_id)
        if not changed:
            return
        from homeassistant.helpers.dispatcher import async_dispatcher_send

        from .const import SIGNAL_DEVICE_UPDATE

        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    def push(self, dev_id: str) -> None:
        send = self.hub.online.get(dev_id)
        dev = self.hub.devices.get(dev_id)
        if send is None or dev is None:
            return
        send(payload(config(dev), self.state.get(dev_id)))

    def status(self, dev_id: str) -> dict[str, Any]:
        """Für die Seitenleiste: Stand und beobachtete Melder."""
        dev = self.hub.devices.get(dev_id) or {}
        cfg = config(dev)
        return {"present": self.state.get(dev_id), "raw": self._raw.get(dev_id), "waiting": dev_id in self._timers,
                "watched": sorted(watched(self.hass, cfg)) if cfg["enabled"] else []}
