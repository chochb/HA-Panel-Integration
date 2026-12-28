"""Anwesenheit je Display (ab 2.4.0, HP-118).

Ein Ziel wie in Automationen (ab 2.4.0b4: target = entity_id/device_id/area_id/floor_id/label_id, HA-eigene Auswahl)
bestimmt, ob jemand da ist. Entitäten zählen direkt; Geräte, Bereiche, Etagen und Labels über ihre Präsenz-,
Belegungs- und Bewegungsmelder. Alt (bis 2.4.0b3): entities + area, wird beim Lesen ins Ziel übernommen. Die Integration wertet aus und schickt dem Display {"type": "presence", ...}; das Display entscheidet selbst:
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
from .ha_compat import device_area_id

ABSENT = ("none", "saver", "off")
PRESENT = ("none", "saver", "on")
# Bereich: diese Melder zählen (binary_sensor mit passender Geräteklasse)
AREA_CLASSES = ("occupancy", "presence", "motion")
TARGET_KEYS = ("entity_id", "device_id", "area_id", "floor_id", "label_id")
DEFAULTS: dict[str, Any] = {"enabled": False, "target": {}, "delay": 300, "absent": "none",
                            "present": "none", "live": True}
PRESENT_STATES = ("on", "home", "occupied", "detected", "present", "true")


def config(dev: dict[str, Any]) -> dict[str, Any]:
    raw = dev.get("presence") if isinstance(dev.get("presence"), dict) else {}
    return normalize({**DEFAULTS, **raw})


def normalize(c: dict[str, Any]) -> dict[str, Any]:
    out = dict(DEFAULTS)
    out["enabled"] = bool(c.get("enabled"))
    out["target"] = norm_target(c.get("target"))
    if not out["target"]:  # alt: entities + area
        ents = c.get("entities") if isinstance(c.get("entities"), list) else []
        out["target"] = norm_target({"entity_id": ents, "area_id": c.get("area") or []})
    try:
        out["delay"] = max(0, min(int(c.get("delay", DEFAULTS["delay"])), 86400))
    except (TypeError, ValueError):
        pass
    out["absent"] = c.get("absent") if c.get("absent") in ABSENT else DEFAULTS["absent"]
    out["present"] = c.get("present") if c.get("present") in PRESENT else DEFAULTS["present"]
    out["live"] = bool(c.get("live", True))
    return out


def norm_target(t: Any, nested: bool = False) -> dict[str, Any]:
    """Ziel wie im Target-Selector; Einzelwerte werden Listen, Leeres fällt weg. exclude (HA 2026.12) wie ein Ziel."""
    if not isinstance(t, dict):
        return {}
    out: dict[str, Any] = {}
    for k in TARGET_KEYS:
        v = t.get(k)
        vals = [v] if isinstance(v, str) else v if isinstance(v, list) else []
        vals = [x for x in dict.fromkeys(str(x) for x in vals if isinstance(x, str) and x)][:50]
        if k == "entity_id":
            vals = [x for x in vals if "." in x]
        if vals:
            out[k] = vals
    if not nested and out:
        ex = norm_target(t.get("exclude"), nested=True)
        if ex:
            out["exclude"] = ex
    return out


def validate(changes: dict[str, Any]) -> dict[str, Any]:
    if "absent" in changes and changes["absent"] not in ABSENT:
        raise ValueError(f"absent must be one of {ABSENT}")
    if "present" in changes and changes["present"] not in PRESENT:
        raise ValueError(f"present must be one of {PRESENT}")
    if "target" in changes and not isinstance(changes["target"], dict):
        raise ValueError("target must be an object")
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


# Auswahl in der Seitenleiste (ha-selector target) und Auflösung von Geräten/Bereichen/Etagen/Labels: dieselben Entitäten
# ab 2.4.0b6: keine device_tracker/input_boolean über Bereiche (Router-Tracker im Bereich sind immer „home“)
PICK_DOMAINS = ("person",)


def _matches(hass: HomeAssistant, e: Any) -> bool:
    if e.disabled_by:
        return False
    if e.domain in PICK_DOMAINS:
        return True
    if e.domain != "binary_sensor":
        return False
    st = hass.states.get(e.entity_id)
    dc = (st.attributes.get("device_class") if st else None) or e.device_class or e.original_device_class
    return dc in AREA_CLASSES


def _expand(hass: HomeAssistant, target: dict[str, Any]) -> list[str]:
    from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er

    ids = list(target.get("entity_id", []))
    devs, areas, floors, labels = (set(target.get(k, [])) for k in ("device_id", "area_id", "floor_id", "label_id"))
    if not (devs or areas or floors or labels):
        return ids
    ereg, dreg, areg = er.async_get(hass), dr.async_get(hass), ar.async_get(hass)
    if floors or labels:
        for a in areg.async_list_areas():
            if (floors and a.floor_id in floors) or (labels and labels & set(a.labels or ())):
                areas.add(a.id)
    if labels:
        devs |= {d.id for d in dreg.devices.values() if labels & set(d.labels or ())}
    for e in ereg.entities.values():
        if not _matches(hass, e):
            continue
        if labels and labels & set(e.labels or ()):
            ids.append(e.entity_id)
            continue
        dev = dreg.async_get(e.device_id) if e.device_id else None
        area = e.area_id or device_area_id(hass, dev)
        if (e.device_id and e.device_id in devs) or (area and area in areas):
            ids.append(e.entity_id)
    return list(dict.fromkeys(ids))


def resolve(hass: HomeAssistant, target: dict[str, Any]) -> list[str]:
    """Beobachtete Entitäten: Entitäten direkt, Geräte/Bereiche/Etagen/Labels über ihre Melder, minus exclude."""
    ids = _expand(hass, target)
    ex = target.get("exclude")
    if isinstance(ex, dict) and ex:
        drop = set(_expand(hass, ex))
        ids = [i for i in ids if i not in drop]
    return ids


def watched(hass: HomeAssistant, cfg: dict[str, Any]) -> list[str]:
    return resolve(hass, cfg["target"])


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
        self._ctx: dict[str, Any] = {}  # letzter Melder-Kontext je Display (ab 3.0.0rc6)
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
                self._ctx[dev_id] = event.context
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
        if changed:
            # ab 3.0.0rc6: Melder-Änderung als Ursache für Bildschirm/Schoner („Was ist passiert“)
            from . import trace  # noqa: PLC0415

            trace.get(self.hass).note_cause(dev_id, "presence", self._ctx.get(dev_id))
        self.push(dev_id)
        if not changed:
            return
        if present:
            # ab 3.2.8rc2: klingelt gerade ein Timer eines anderen Displays, der hier still kam – jetzt mitklingeln
            from .timer_mirror import get_mirror  # noqa: PLC0415

            get_mirror(self.hass).arrived(dev_id)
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
