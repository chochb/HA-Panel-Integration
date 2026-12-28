"""Timer anderer Dienste am Display (ab 3.2.8rc4, App ab 3.4.7rc3).

Je Display lassen sich in der Karte Timer beliebige Entitäten als Timer-Quelle wählen (voice cfg ``timer_sources``:
Liste von ``{"entity": …}`` plus optionale Zuordnungen wie bei der timer-bar-card). Ihre Timer erscheinen wie die
Timer anderer Displays (Live-Aktivität, Badge, Ablaufmeldung und Klingeln nach den Timer-Einstellungen des Displays).
Kein Sonderweg je Dienst; HA Panel erkennt die Form der Entität:

- ``timer.*`` (Timer-Helfer): voll steuerbar (Pause/Fortsetzen, ±, Restzeit, Stopp).
- ``timer_list.*`` (Voice PE, ESPHome-Satelliten, andere Integrationen, HA ab 2026.12): voll steuerbar über die
  Dienste von ``timer_list``, soweit die Entität sie anbietet (``supported_features``).
- Entität mit einer Timer-Liste im Attribut, z. B. Google Home ``sensor.<raum>_timers`` (``timers``), Alexa Media
  ``sensor.<echo>_next_timer`` (``sorted_active``/``sorted_paused``), HOMEii (``timers``): Anzeige und Klingeln;
  Stopp nur, wo der Dienst es anbietet (``google_home.delete_timer``).
- Einzelne Endzeit: Zeitstempel-Sensor (Programmende, nächster Timer), Restzeit-Sensor (``device_class: duration``)
  oder Attribute ``end_time``/``finishes_at``/``start_time`` + ``duration``/``remaining`` – dieselben Zuordnungen wie
  die timer-bar-card (``active_state``, ``pause_state``, ``start_time``, ``end_time``, ``duration``, ``remain_time``).
  Anzeige und Klingeln; optional eine eigene Stopp-Aktion (``stop``: button/script/switch/…).

Ein Timer gilt als abgelaufen, wenn er verschwindet bzw. inaktiv wird und seine Endzeit erreicht ist (oder der Dienst
„klingelt“ meldet); verschwindet er vorher, war er abgebrochen.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
import hashlib
import json
import logging
import re
from typing import Any, Callable

from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.helpers.event import async_track_point_in_utc_time, async_track_state_change_event
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

DATA = "hapanel_timer_sources"
ID_PREFIX = "ext-"
MAX_SOURCES = 20
# Tasten, die eine Quelle kann (App blendet nur diese ein; ohne Liste = alle, wie bei eigenen Timern)
C_ADD, C_SET, C_PAUSE, C_CANCEL = "add", "set", "pause", "cancel"
ALL_CONTROLS = (C_ADD, C_SET, C_PAUSE, C_CANCEL)
# Tasten der Live-Aktivität (voice_timer_end.RUNNING_ACTIONS) → Aktion an der Quelle
ACTION_MAP = {"HAPANEL_TIMER_ADD": "add", "HAPANEL_TIMER_SET": "set", "HAPANEL_TIMER_PAUSE": "pause",
              "HAPANEL_TIMER_RESUME": "resume", "HAPANEL_TIMER_CANCEL": "cancel"}
KIND_TIMER, KIND_TIMER_LIST, KIND_LIST, KIND_SINGLE = "timer", "timer_list", "list", "single"
# Attribute, in denen Integrationen ihre Timer-Liste ablegen (Google Home, HOMEii, Alexa Media)
LIST_ATTRS = ("timers", "sorted_active", "sorted_paused", "active_timers")
OFF_STATES = {"", "unknown", "unavailable", "none", "off", "idle", "inactive", "standby", "finished", "done",
              "cancelled", "canceled", "ready", "stopped"}
DEFAULT_PAUSED = {"paused", "pause"}
# Zeitfelder in Listen-Einträgen (Google Home, Alexa Media, HOMEii, generisch)
_ID_KEYS = ("timer_id", "id", "uid")
_NAME_KEYS = ("label", "timerLabel", "name", "title")
_END_KEYS = ("local_time_iso", "finishes_at", "end_time", "end", "fire_at", "ends_at", "due")
_END_MS_KEYS = ("triggerTime", "trigger_time_ms")
_LEFT_MS_KEYS = ("remainingTime", "remaining_ms")
_LEFT_KEYS = ("remaining", "remaining_seconds", "remain_time", "left")
_TOTAL_MS_KEYS = ("originalDurationInMillis", "duration_ms")
_TOTAL_KEYS = ("duration", "total_duration", "total", "original_duration")
# Puffer: so früh darf ein Timer verschwinden und trotzdem als abgelaufen gelten (Abfrage-Intervalle der Dienste)
FINISH_SLACK = 5.0


@dataclass
class Item:
    """Ein Timer einer Quelle, einheitlich."""

    key: str  # Kennung innerhalb der Quelle (leer = die Entität selbst ist der Timer)
    name: str
    total: int
    left: int
    active: bool
    end: datetime | None = None
    ringing: bool = False
    extra: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------------------------- Zeit-Hilfen


def _num(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip())
    except ValueError:
        return None


def parse_seconds(value: Any, units: str = "") -> int | None:
    """Dauer in Sekunden: Zahl (Einheit units: seconds/minutes/hours/ms), „H:MM:SS“, ISO „PT5M“ oder dict."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, timedelta):
        return int(value.total_seconds())
    if isinstance(value, dict):
        try:
            return int(timedelta(**{k: float(v) for k, v in value.items()
                                    if k in ("days", "hours", "minutes", "seconds", "milliseconds")}).total_seconds())
        except (TypeError, ValueError):
            return None
    n = _num(value)
    if n is not None:
        factor = {"ms": 0.001, "milliseconds": 0.001, "minutes": 60, "min": 60, "hours": 3600, "h": 3600}.get(units, 1)
        return int(n * factor)
    text = str(value).strip()
    if m := re.fullmatch(r"(?:(\d+) days?, )?(\d+):(\d{1,2}):(\d{1,2})(?:\.\d+)?", text):
        d, h, mi, s = (int(x or 0) for x in m.groups())
        return ((d * 24 + h) * 60 + mi) * 60 + s
    if m := re.fullmatch(r"(\d+):(\d{1,2})", text):
        return int(m.group(1)) * 60 + int(m.group(2))
    if text.upper().startswith("P"):
        td = dt_util.parse_duration(text)
        return int(td.total_seconds()) if td is not None else None
    return None


def parse_time(value: Any) -> datetime | None:
    """Zeitpunkt: datetime, ISO-Text oder Epoche (s oder ms)."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, datetime):
        return dt_util.as_utc(value) if value.tzinfo else value.replace(tzinfo=dt_util.UTC)
    n = _num(value)
    if n is not None:
        if n > 1e11:  # Millisekunden
            n /= 1000
        if n > 1e9:
            return datetime.fromtimestamp(n, tz=dt_util.UTC)
        return None
    parsed = dt_util.parse_datetime(str(value).strip())
    if parsed is None:
        return None
    return dt_util.as_utc(parsed) if parsed.tzinfo else dt_util.as_utc(parsed.replace(tzinfo=dt_util.get_default_time_zone()))


def _first(d: dict[str, Any], keys: tuple[str, ...]) -> Any:
    for k in keys:
        if d.get(k) not in (None, ""):
            return d[k]
    return None


# ---------------------------------------------------------------------------------------------- Formen


def detect(state: State | None) -> str | None:
    """Form der Entität (KIND_*) oder None, wenn sie nicht als Timer lesbar ist."""
    if state is None:
        return None
    domain = state.entity_id.split(".", 1)[0]
    if domain == "timer":
        return KIND_TIMER
    if domain == "timer_list":
        return KIND_TIMER_LIST
    if any(isinstance(_list_attr(state.attributes.get(a)), list) for a in LIST_ATTRS):
        return KIND_LIST
    return KIND_SINGLE


def _list_attr(value: Any) -> list[Any] | None:
    if isinstance(value, str) and value[:1] in "[{":
        try:
            value = json.loads(value)
        except ValueError:
            return None
    if isinstance(value, dict):
        value = list(value.values())
    return value if isinstance(value, list) else None


def _name(state: State) -> str:
    return str(state.attributes.get("friendly_name") or state.entity_id.split(".", 1)[1])


def items_timer(state: State, now: datetime) -> list[Item]:
    """timer-Helfer: aktiv/angehalten = ein Timer."""
    if state.state not in ("active", "paused"):
        return []
    a = state.attributes
    total = parse_seconds(a.get("duration")) or 0
    end = parse_time(a.get("finishes_at"))
    if state.state == "active" and end is not None:
        left = int((end - now).total_seconds())
    else:
        left = parse_seconds(a.get("remaining")) or 0
        end = None if state.state == "paused" else now + timedelta(seconds=left)
    return [Item("", _name(state), total, max(0, left), state.state == "active", end)]


def items_timer_list(entity: Any, now: datetime) -> list[Item]:
    """timer_list-Entität: ihre laufenden und angehaltenen Timer (Objekt aus dem EntityComponent)."""
    out: list[Item] = []
    for t in list(getattr(entity, "timers", None) or []):
        status = str(getattr(t, "status", "active"))
        if status not in ("active", "paused", "finished"):
            continue
        try:
            left = int(t.remaining_at(now).total_seconds())
        except (AttributeError, TypeError, ValueError):
            left = 0
        total = int(t.total_duration.total_seconds()) if getattr(t, "total_duration", None) else 0
        name = str(getattr(t, "name", None) or "")
        end = now + timedelta(seconds=max(0, left)) if status == "active" else None
        out.append(Item(str(t.timer_id), name, total, max(0, left), status == "active", end,
                        ringing=status == "finished"))
    return out


def _status(raw: Any) -> str:
    s = str(raw or "").lower()
    if "pause" in s:
        return "paused"
    if any(x in s for x in ("ring", "fired", "finished", "done", "expired")):
        return "ringing"
    if s in ("off", "cancelled", "canceled", "none", "stopped", "removed"):
        return "off"
    return "active"


def items_list(state: State, now: datetime) -> list[Item]:
    """Timer-Liste im Attribut (Google Home, Alexa Media, HOMEii, generisch)."""
    out: list[Item] = []
    seen: set[str] = set()
    for attr in LIST_ATTRS:
        entries = _list_attr(state.attributes.get(attr))
        if not entries:
            continue
        for i, raw in enumerate(entries):
            key, d = "", raw
            if isinstance(raw, (list, tuple)) and len(raw) == 2 and isinstance(raw[1], dict):
                key, d = str(raw[0]), raw[1]  # Alexa Media: [id, {…}]
            if not isinstance(d, dict):
                continue
            key = str(_first(d, _ID_KEYS) or key or f"{attr}{i}")
            if key in seen:
                continue
            status = _status(d.get("status") or d.get("state") or ("paused" if attr == "sorted_paused" else ""))
            if status == "off":
                continue
            end = parse_time(_first(d, _END_KEYS))
            if end is None and (ms := _num(_first(d, _END_MS_KEYS))) is not None:
                end = datetime.fromtimestamp(ms / 1000, tz=dt_util.UTC)
            if end is None and (ft := _num(d.get("fire_time"))) is not None:
                end = parse_time(ft) if ft > 1e9 else now + timedelta(seconds=ft)
            left_ms = _num(_first(d, _LEFT_MS_KEYS))
            left = int(left_ms / 1000) if left_ms is not None else parse_seconds(_first(d, _LEFT_KEYS))
            total_ms = _num(_first(d, _TOTAL_MS_KEYS))
            total = int(total_ms / 1000) if total_ms is not None else (parse_seconds(_first(d, _TOTAL_KEYS)) or 0)
            if status == "paused":
                end = None
            elif end is not None:
                left = int((end - now).total_seconds())
            elif left is not None:
                end = now + timedelta(seconds=left)
            if left is None:
                continue
            seen.add(key)
            out.append(Item(key, str(_first(d, _NAME_KEYS) or ""), total, max(0, left), status == "active", end,
                            ringing=status == "ringing"))
    return out


def _prop(hass: HomeAssistant, state: State, spec: Any, default_attr: str) -> Any:
    """Wert einer Zuordnung wie bei der timer-bar-card: {attribute}, {entity[, attribute]}, {fixed}, {state}."""
    if spec is None:
        return state.attributes.get(default_attr)
    if isinstance(spec, str):
        spec = {"attribute": spec}
    if not isinstance(spec, dict):
        return None
    if "fixed" in spec:
        return spec["fixed"]
    if "state" in spec:
        return state.state
    src = state
    if spec.get("entity"):
        src = hass.states.get(str(spec["entity"]))
        if src is None:
            return None
        if not spec.get("attribute"):
            return src.state
    return src.attributes.get(str(spec.get("attribute") or default_attr))


def _units(spec: Any) -> str:
    return str(spec.get("units") or "") if isinstance(spec, dict) else ""


def items_single(hass: HomeAssistant, state: State, opts: dict[str, Any], now: datetime) -> list[Item]:
    """Einzelne Endzeit: Zeitstempel-/Restzeit-Sensor oder Attribute (Zuordnungen wie timer-bar-card)."""
    a = state.attributes
    raw = state.state
    st = str(raw).lower()
    if opts.get("state_attribute"):
        st = str(a.get(str(opts["state_attribute"])) or "").lower()
    active_states = {str(s).lower() for s in _as_list(opts.get("active_state"))} or None
    pause_states = {str(s).lower() for s in _as_list(opts.get("pause_state"))} or DEFAULT_PAUSED
    if raw in ("unavailable", "unknown"):
        return []
    end = parse_time(_prop(hass, state, opts.get("end_time"), "end_time")) if "end_time" in opts else None
    start = parse_time(_prop(hass, state, opts.get("start_time"), "start_time"))
    total = parse_seconds(_prop(hass, state, opts.get("duration"), "duration"), _units(opts.get("duration")))
    left = parse_seconds(_prop(hass, state, opts.get("remain_time"), "remain_time"), _units(opts.get("remain_time")))
    if end is None and "end_time" not in opts:
        end = parse_time(_first(dict(a), ("end_time", "finishes_at", "end", "finish_time", "ends_at")))
    if left is None and "remain_time" not in opts:
        left = parse_seconds(_first(dict(a), ("remaining", "remain_time", "time_remaining")))
    dc = a.get("device_class")
    if end is None and dc == "timestamp":
        end = parse_time(raw)
    if left is None and end is None and dc == "duration":
        left = parse_seconds(raw, str(a.get("unit_of_measurement") or ""))
        left = left if left and left > 0 else None
    if end is None and start is not None and total:
        end = start + timedelta(seconds=total)
    paused = st in pause_states
    if paused:
        if left is None and end is not None:
            left = int((end - now).total_seconds())
        if left is None or left <= 0:
            return []
        return [Item("", _name(state), int(total or 0), left, False, None)]
    if active_states is not None and st not in active_states:
        return []
    if active_states is None and st in OFF_STATES:
        return []  # ohne eigene Zuordnung: aus/inaktiv = kein Timer (Zeitstempel-Sensoren haben nie diese Zustände)
    if end is None and left is not None:
        end = now + timedelta(seconds=left)
    if end is None:
        return []
    remaining = int((end - now).total_seconds())
    if remaining <= 0:
        return []
    if total is None and start is not None:
        total = int((end - start).total_seconds())
    return [Item("", _name(state), int(total or 0), remaining, True, end)]


def _as_list(v: Any) -> list[Any]:
    if v is None or v == "":
        return []
    return list(v) if isinstance(v, (list, tuple, set)) else [v]


# ---------------------------------------------------------------------------------------------- Steuerung


def controls(hass: HomeAssistant, kind: str | None, state: State | None, opts: dict[str, Any]) -> list[str]:
    """Tasten, die die Quelle kann."""
    if kind == KIND_TIMER:
        return list(ALL_CONTROLS)
    if kind == KIND_TIMER_LIST:
        feat = int((state.attributes.get("supported_features") if state else 0) or 0)
        out = []
        if feat & 8:
            out += [C_ADD, C_SET]
        if feat & 2:
            out.append(C_PAUSE)
        if feat & 4:
            out.append(C_CANCEL)
        return out
    if kind == KIND_LIST and state is not None:
        domain = _platform(hass, state.entity_id)
        if domain == "google_home" and hass.services.has_service("google_home", "delete_timer"):
            return [C_CANCEL]
    if opts.get("stop"):
        return [C_CANCEL]
    return []


def _platform(hass: HomeAssistant, entity_id: str) -> str:
    from homeassistant.helpers import entity_registry as er

    entry = er.async_get(hass).async_get(entity_id)
    return entry.platform if entry is not None else ""


async def async_control(hass: HomeAssistant, entity_id: str, key: str, action: str, seconds: int | None,
                        opts: dict[str, Any] | None = None, item: Item | None = None) -> bool:
    """Taste an einem Timer einer Quelle ausführen. action: add|set|pause|resume|cancel. False = nicht möglich."""
    opts = opts or {}
    state = hass.states.get(entity_id)
    kind = detect(state)
    secs = max(1, int(seconds or 300))
    call = hass.services.async_call
    try:
        if kind == KIND_TIMER:
            base = {"entity_id": entity_id}
            if action == "cancel":
                await call("timer", "cancel", base, blocking=True)
            elif action == "pause":
                await call("timer", "pause", base, blocking=True)
            elif action == "resume":
                await call("timer", "start", base, blocking=True)
            elif action == "add":
                if state is not None and state.state == "paused":
                    left = (item.left if item else 0) + secs
                    await call("timer", "start", {**base, "duration": left}, blocking=True)
                else:
                    await call("timer", "change", {**base, "duration": secs}, blocking=True)
            elif action == "set":
                await call("timer", "start", {**base, "duration": secs}, blocking=True)
            else:
                return False
            return True
        if kind == KIND_TIMER_LIST:
            base = {"entity_id": entity_id, "timer_id": key}
            if action in ("cancel", "pause", "resume"):
                svc = {"cancel": "cancel_timer", "pause": "pause_timer", "resume": "unpause_timer"}[action]
                await call("timer_list", svc, base, blocking=True)
            elif action == "add":
                await call("timer_list", "add_time", {**base, "duration": {"seconds": secs}}, blocking=True)
            elif action == "set" and item is not None and secs != item.left:
                svc = "add_time" if secs > item.left else "subtract_time"
                await call("timer_list", svc, {**base, "duration": {"seconds": abs(secs - item.left)}}, blocking=True)
            elif action != "set":
                return False
            return True
        if action != "cancel":
            return False
        if kind == KIND_LIST and _platform(hass, entity_id) == "google_home" and key:
            await call("google_home", "delete_timer", {"entity_id": entity_id, "timer_id": key}, blocking=True)
            return True
        stop = str(opts.get("stop") or "")
        if "." in stop:
            domain = stop.split(".", 1)[0]
            svc = {"button": "press", "input_button": "press", "script": "turn_on", "scene": "turn_on",
                   "automation": "trigger", "switch": "turn_off", "input_boolean": "turn_off",
                   "timer": "cancel"}.get(domain)
            if svc is None:
                return False
            await call(domain, svc, {"entity_id": stop}, blocking=True)
            return True
    except Exception as err:  # noqa: BLE001 - Dienstfehler sind je Integration verschieden
        _LOGGER.warning("Timer-Quelle %s: %s nicht ausführbar: %s", entity_id, action, err)
    return False


# ---------------------------------------------------------------------------------------------- Konfiguration


def clean(sources: Any) -> list[dict[str, Any]]:
    """voice cfg ``timer_sources`` säubern: Liste von {entity, …Zuordnungen}, höchstens MAX_SOURCES, keine doppelten."""
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for s in _as_list(sources):
        if isinstance(s, str):
            s = {"entity": s}
        if not isinstance(s, dict):
            continue
        eid = str(s.get("entity") or "").strip()
        if not re.fullmatch(r"[a-z0-9_]+\.[a-z0-9_]+", eid) or eid in seen:
            continue
        seen.add(eid)
        entry: dict[str, Any] = {"entity": eid}
        for k in ("active_state", "pause_state"):
            if s.get(k) not in (None, "", []):
                entry[k] = [str(x)[:40] for x in _as_list(s[k])][:10]
        for k in ("start_time", "end_time", "duration", "remain_time"):
            v = s.get(k)
            if isinstance(v, str) and v:
                v = {"attribute": v}
            if isinstance(v, dict):
                entry[k] = {kk: (vv if kk == "fixed" else str(vv)[:100]) for kk, vv in v.items()
                            if kk in ("attribute", "entity", "units", "fixed", "state")}
        for k in ("state_attribute", "stop", "name"):
            if s.get(k):
                entry[k] = str(s[k])[:100]
        out.append(entry)
        if len(out) >= MAX_SOURCES:
            break
    return out


def from_cards(config: Any) -> list[dict[str, Any]]:
    """Timer-Quellen aus Dashboard-Karten (timer-bar-card, timer-Kacheln, Listen-Karten): Entitäten samt Zuordnungen."""
    found: list[dict[str, Any]] = []

    def walk(node: Any, inherit: dict[str, Any]) -> None:
        if isinstance(node, list):
            for x in node:
                walk(x, inherit)
            return
        if not isinstance(node, dict):
            return
        ctype = str(node.get("type") or "")
        keys = ("active_state", "pause_state", "start_time", "end_time", "duration", "remain_time", "state_attribute")
        own = {k: node[k] for k in keys if k in node}
        if ctype == "custom:timer-bar-card":
            base = {**inherit, **own}
            for e in _as_list(node.get("entities")) + _as_list(node.get("entity")):
                if isinstance(e, str):
                    found.append({"entity": e, **base})
                elif isinstance(e, dict) and e.get("entity"):
                    found.append({**base, **{k: e[k] for k in keys if k in e}, "entity": e["entity"]})
        elif ctype in ("timer-list", "custom:timer-list-card", "custom:alexa-timer-card", "custom:google-home-timers-card"):
            for e in _as_list(node.get("entities")) + _as_list(node.get("entity")):
                eid = e.get("entity") if isinstance(e, dict) else e
                if eid:
                    found.append({"entity": str(eid)})
        elif ctype in ("tile", "entity", "entities", "glance") or ctype.startswith("custom:"):
            for e in _as_list(node.get("entities")) + _as_list(node.get("entity")):
                eid = e.get("entity") if isinstance(e, dict) else e
                if isinstance(eid, str) and eid.startswith(("timer.", "timer_list.")):
                    found.append({"entity": eid})
        for k, v in node.items():
            if k not in ("entities", "entity") and isinstance(v, (list, dict)):
                walk(v, inherit)

    walk(config, {})
    return clean(found)


def timer_id(entity_id: str, key: str) -> str:
    """Kennung eines fremden Timers für App und Ablaufmeldung (stabil, ohne Punkte/Doppelpunkte)."""
    return ID_PREFIX + hashlib.sha1(f"{entity_id}|{key}".encode()).hexdigest()[:12]


# ---------------------------------------------------------------------------------------------- Beobachtung

# Senke: (event started|updated|cancelled|finished, Timer-ID, Quelle, Item, Displays, Tasten)
Sink = Callable[[str, str, str, Item, list[str], list[str]], None]


class TimerSources:
    """Beobachtet die gewählten Quellen aller Displays und meldet Änderungen an die Senke (Spiegel)."""

    def __init__(self, hass: HomeAssistant, hub: Any, sink: Sink) -> None:
        self.hass = hass
        self.hub = hub
        self.sink = sink
        self.by_entity: dict[str, list[str]] = {}  # Quelle → Displays
        self.opts: dict[str, dict[str, Any]] = {}
        self.known: dict[str, dict[str, Item]] = {}  # Quelle → Timer-ID → letzter Stand
        self.index: dict[str, tuple[str, str]] = {}  # Timer-ID → (Quelle, key)
        self._unsub_state: Callable[[], None] | None = None
        self._unsub_tl: dict[str, Callable[[], None]] = {}
        self._timers: dict[str, Callable[[], None]] = {}

    # --- Konfiguration
    @callback
    def reload(self) -> None:
        from . import assist_satellite

        by: dict[str, list[str]] = {}
        opts: dict[str, dict[str, Any]] = {}
        from .voice_timer_end import timer_entities

        own: set[str] = set()  # Timer-Listen der Displays selbst laufen über „Timer anderer Displays zeigen“
        for dev_id, dev in self.hub.devices.items():
            try:
                own.update(timer_entities(self.hass, dev_id, dev))
            except Exception:  # noqa: BLE001 - Register im Test/Start ggf. unvollständig
                pass
        for dev_id, dev in self.hub.devices.items():
            for s in clean(assist_satellite.config(dev).get("timer_sources")):
                if s["entity"] in own:
                    continue
                by.setdefault(s["entity"], []).append(dev_id)
                opts.setdefault(s["entity"], s)
        for gone in [e for e in self.known if e not in by]:
            for tid, it in self.known.pop(gone).items():
                self.index.pop(tid, None)
                self.sink("cancelled", tid, gone, it, self.by_entity.get(gone, []), [])
        changed = set(by) != set(self.by_entity) or self._unsub_state is None
        moved = [e for e in by if e in self.by_entity and sorted(by[e]) != sorted(self.by_entity[e])]
        self.by_entity, self.opts = by, opts
        for eid in moved:  # andere Displays gewählt: laufende Timer neu verteilen (Spiegel räumt abgewählte ab)
            state = self.hass.states.get(eid)
            ctl = controls(self.hass, detect(state), state, opts.get(eid, {}))
            for tid, it in self.known.get(eid, {}).items():
                if not it.ringing:
                    self.sink("updated", tid, eid, it, by[eid], ctl)
        if changed:
            if self._unsub_state:
                self._unsub_state()
                self._unsub_state = None
            if by:
                self._unsub_state = async_track_state_change_event(self.hass, list(by), self._on_state)
        self._sub_timer_lists()
        for eid in by:
            self.refresh(eid)

    def _sub_timer_lists(self) -> None:
        wanted = [e for e in self.by_entity if e.startswith("timer_list.")]
        for eid in [e for e in self._unsub_tl if e not in wanted]:
            self._unsub_tl.pop(eid)()
        ent_of = self._tl_entity
        for eid in wanted:
            if eid in self._unsub_tl:
                continue
            ent = ent_of(eid)
            if ent is not None and hasattr(ent, "async_subscribe_updates"):
                self._unsub_tl[eid] = ent.async_subscribe_updates(lambda _ev, e=eid: self.refresh(e))

    def _tl_entity(self, entity_id: str) -> Any:
        try:
            from homeassistant.components.timer_list.const import DATA_COMPONENT  # type: ignore[import-not-found]
        except ImportError:
            return None
        comp = self.hass.data.get(DATA_COMPONENT)
        return comp.get_entity(entity_id) if comp is not None else None

    @callback
    def stop(self) -> None:
        if self._unsub_state:
            self._unsub_state()
        for u in [*self._unsub_tl.values(), *self._timers.values()]:
            u()
        self._unsub_tl.clear()
        self._timers.clear()

    # --- Abgleich
    @callback
    def _on_state(self, event: Event) -> None:
        self.refresh(str(event.data.get("entity_id")))

    def current(self, entity_id: str, now: datetime) -> list[Item]:
        state = self.hass.states.get(entity_id)
        kind = detect(state)
        if state is None or kind is None:
            return []
        if kind == KIND_TIMER:
            return items_timer(state, now)
        if kind == KIND_TIMER_LIST:
            return items_timer_list(self._tl_entity(entity_id), now)
        if kind == KIND_LIST:
            return items_list(state, now)
        return items_single(self.hass, state, self.opts.get(entity_id, {}), now)

    @callback
    def refresh(self, entity_id: str, now: datetime | None = None) -> None:
        if entity_id not in self.by_entity:
            return
        now = now or dt_util.utcnow()
        state = self.hass.states.get(entity_id)
        displays = self.by_entity[entity_id]
        opts = self.opts.get(entity_id, {})
        ctl = controls(self.hass, detect(state), state, opts)
        fallback = str(opts.get("name") or (_name(state) if state else entity_id))
        old = self.known.get(entity_id, {})
        new: dict[str, Item] = {}
        for it in self.current(entity_id, now):
            if not it.name:
                it.name = fallback
            elif opts.get("name"):
                it.name = f"{opts['name']}: {it.name}"
            tid = timer_id(entity_id, it.key)
            prev = old.get(tid)
            if it.ringing:
                if prev is not None and not prev.ringing:
                    self.sink("finished", tid, entity_id, it, displays, [])
                new[tid] = it  # klingelt: bleibt bekannt, bis es verschwindet (kein zweites „finished“)
                continue
            new[tid] = it
            self.index[tid] = (entity_id, it.key)
            if prev is None or prev.ringing:
                self.sink("started", tid, entity_id, it, displays, ctl)
            elif (prev.active != it.active or prev.total != it.total or prev.name != it.name
                  or abs(_left_at(prev, now) - it.left) > 2):
                self.sink("updated", tid, entity_id, it, displays, ctl)
        for tid, prev in old.items():
            if tid in new:
                continue
            self.index.pop(tid, None)
            if prev.ringing:
                continue
            due = prev.active and prev.end is not None and (prev.end - now).total_seconds() <= FINISH_SLACK
            self.sink("finished" if due else "cancelled", tid, entity_id, prev, displays, [])
        self.known[entity_id] = new
        self._schedule(entity_id, new, now)

    def _schedule(self, entity_id: str, items: dict[str, Item], now: datetime) -> None:
        """Nächstes Ende nachsehen, auch wenn die Quelle sich dann nicht meldet (Zeitstempel-Sensoren)."""
        if u := self._timers.pop(entity_id, None):
            u()
        ends = [it.end for it in items.values() if it.active and it.end is not None and not it.ringing]
        if not ends:
            return
        at = max(min(ends), now) + timedelta(seconds=1)

        @callback
        def _due(_now: datetime) -> None:
            self._timers.pop(entity_id, None)
            self.refresh(entity_id)

        self._timers[entity_id] = async_track_point_in_utc_time(self.hass, _due, at)

    # --- Tasten
    def lookup(self, tid: str) -> tuple[str, str, Item | None] | None:
        src = self.index.get(tid)
        if src is None:
            return None
        return src[0], src[1], self.known.get(src[0], {}).get(tid)

    async def async_action(self, tid: str, action: str, seconds: int | None) -> bool:
        found = self.lookup(tid)
        if found is None:
            return False
        entity_id, key, item = found
        ok = await async_control(self.hass, entity_id, key, action, seconds, self.opts.get(entity_id), item)
        self.refresh(entity_id)
        return ok


def _left_at(it: Item, now: datetime) -> int:
    if it.active and it.end is not None:
        return int((it.end - now).total_seconds())
    return it.left


def get_sources(hass: HomeAssistant) -> TimerSources | None:
    return hass.data.get(DATA)


async def async_scan_cards(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Timer-Quellen aus allen Dashboards (Knopf „Aus Dashboard-Karten übernehmen“)."""
    try:
        from homeassistant.components.lovelace.const import LOVELACE_DATA  # noqa: PLC0415

        data = hass.data.get(LOVELACE_DATA)
    except ImportError:
        data = hass.data.get("lovelace")
    dashboards = getattr(data, "dashboards", None)
    if dashboards is None and isinstance(data, dict):
        dashboards = data.get("dashboards")
    found: list[dict[str, Any]] = []
    for dash in list((dashboards or {}).values()):
        try:
            cfg = await dash.async_load(False)
        except Exception:  # noqa: BLE001 - leere/automatische Dashboards, YAML-Fehler
            continue
        found.extend(from_cards(cfg))
    found = clean(found)
    return [s for s in found if hass.states.get(s["entity"]) is not None]


def selectable(state: State | None) -> bool:
    """ab 3.2.8rc5: in der Auswahl nur echte Timer – Timer-Helfer, Timer-Listen und Sensoren mit Timer-Liste im
    Attribut (Google Home, Alexa Media, HOMEii). Endzeit-/Restzeit-Sensoren kommen nur über den Karten-Import."""
    if state is None:
        return False
    return state.domain in ("timer", "timer_list") or any(_list_attr(state.attributes.get(a)) is not None
                                                          for a in LIST_ATTRS)


async def async_allowed(hass: HomeAssistant, new: list[dict[str, Any]], old: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """ab 3.2.8rc5: Speichern nur mit Timer-Entitäten. Bleibt erlaubt: schon eingetragene Quellen und Quellen aus
    Dashboard-Karten (timer-bar-card usw. mit ihren Zuordnungen)."""
    keep = {s["entity"] for s in old}
    rest = [s for s in new if s["entity"] not in keep and not selectable(hass.states.get(s["entity"]))]
    if not rest:
        return new
    cards = {s["entity"] for s in await async_scan_cards(hass)}
    drop = {s["entity"] for s in rest if s["entity"] not in cards}
    if drop:
        _LOGGER.warning("Timer sources ignored (not a timer entity): %s", ", ".join(sorted(drop)))
    return [s for s in new if s["entity"] not in drop]


def candidates(hass: HomeAssistant, exclude: set[str]) -> list[str]:
    """Entitäten, die erkennbar Timer führen (Auswahl „Timer hinzufügen“)."""
    out = [st.entity_id for st in hass.states.async_all() if st.entity_id not in exclude and selectable(st)]
    return sorted(out)[:200]
