"""Mitteilungen und Live-Aktivitäten am Display (ab 0.41.0, HP-074/HP-075).

Je Display ein Dienst ``notify.hapanel_<display>`` im Datenformat der Companion App (``notify.mobile_app_*``):
``message``, ``title`` und ``data`` mit u. a. ``tag``, ``timeout``, ``sticky``, ``importance``/``priority``, ``color``,
``notification_icon``, ``image``, ``actions``, ``live_update``, ``progress``/``progress_max``, ``chronometer``/``when``.
Sondernachrichten wie dort: ``clear_notification`` (mit ``data.tag``), ``command_screen_on``/``command_screen_off``.

Die Integration hält die offenen Mitteilungen je Display (gespeichert) und stellt sie beim Verbinden zu, damit nichts
verloren geht, während ein Display getrennt ist. Tasten und Wegwischen am Display lösen dieselben Ereignisse aus wie
die Companion App (``mobile_app_notification_action``/``mobile_app_notification_cleared``).

Ab 0.42.0: „Stumm“ je Display (Schalter ``switch.*_mitteilungen_stumm`` bzw. Langdruck-Menü am Display): keine Banner,
kein Wecken, kein Leuchtbalken. Wert ``mute`` = bis (ms), ``-1`` = bis zum Ausschalten, ``0`` = aus.
"""

from __future__ import annotations

import logging
import time
import uuid
from datetime import timedelta
from typing import Any

import voluptuous as vol

from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, Event, HomeAssistant, ServiceCall, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.helpers.service import async_set_service_schema
from homeassistant.helpers.storage import Store
from homeassistant.util import slugify

from .const import DOMAIN, SIGNAL_DEVICE_UPDATE, STORAGE_VERSION
from .ha_compat import display_device

_LOGGER = logging.getLogger(__name__)

NOTIFY_DOMAIN = "notify"
STORAGE_KEY = f"{DOMAIN}.notifications"
DATA_NOTIFIER = f"{DOMAIN}_notifier"
MAX_PER_DEVICE = 50
MUTE_FOREVER = -1
# ohne timeout: wie lange eine (nicht wegegewischte) Mitteilung höchstens gepuffert wird
MAX_AGE = 7 * 24 * 3600
# ab 3.1.4b2: Live-Aktivität ohne timeout und ohne end_when endet 8 h nach der letzten Aktualisierung (wie iOS),
# damit sie nicht tagelang stehen bleibt, wenn das clear_notification ausbleibt (z. B. HA-Neustart mitten in der Automation)
LIVE_MAX_AGE = 8 * 3600
PURGE_INTERVAL = timedelta(seconds=30)

EVENT_ACTION = "mobile_app_notification_action"
EVENT_CLEARED = "mobile_app_notification_cleared"

CLEAR = "clear_notification"
SCREEN_ON = "command_screen_on"
SCREEN_OFF = "command_screen_off"
# Companion-Befehle ohne Gegenstück am Display: still annehmen
IGNORED = {"remove_channel", "request_location_update", "command_update_sensors"}

SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required("message"): cv.string,
        vol.Optional("title"): cv.string,
        vol.Optional("target"): vol.Any(cv.string, [cv.string]),
        vol.Optional("data"): dict,
    },
    extra=vol.ALLOW_EXTRA,
)


SERVICE_FIELDS = {
    "message": {"name": "Text", "description": "Text der Mitteilung; Sonderwerte: clear_notification (mit data.tag), command_screen_on, command_screen_off.",
                "required": True, "example": "Es hat geklingelt", "selector": {"text": {}}},
    "title": {"name": "Titel", "description": "Überschrift.", "example": "Haustür", "selector": {"text": {}}},
    "data": {
        "name": "Daten",
        "description": "Wie Companion App: tag, color, notification_icon, importance, sticky, timeout, actions (action/title/uri), "
                       "live_update, progress, progress_max, chronometer, when, when_relative, tap_action, hold_action, "
                       "entity_id bzw. clickAction/uri „entityId:<id>“ (Tippen öffnet die Ansicht mit der Entität und Mehr-Infos); "
                       "ab 2.4.7: card (Karte oder Liste wie im Dashboard, Tippen zeigt sie als Pop-up; ab 3.2.5 auch nur der Kartentyp, z. B. tile – "
                       "die Entität aus entity_id kommt hinein), card_size "
                       "(normal/wide/fullscreen), popup (Karte sofort zeigen), beim Live-Badge öffnet Halten die Karte; ab 3.2.5: badge_text "
                       "(Text im Live-Badge: auto = nur Restzeit bzw. %, leer = nur Symbol, sonst eigener Text); ab 3.1.4b2: end_when {entity_id, state} "
                       "(Live-Aktivität endet von selbst, wenn die Entität einen dieser Zustände erreicht oder nicht mehr "
                       "existiert, auch nach einem HA-Neustart). Live-Aktivitäten ohne timeout und ohne end_when enden "
                       "8 h nach der letzten Aktualisierung.",
        "example": {"tag": "waschmaschine", "live_update": True, "progress": 40, "progress_max": 100,
                    "notification_icon": "mdi:washing-machine", "color": "#ff9800"},
        "selector": {"object": {}},
    },
}


def notify_display_name(hass: HomeAssistant, dev_id: str, name: str) -> str:
    """Bereich + Gerätename (ab 0.42.2), damit der Dienst wie die Entitäten heißt (notify.hapanel_arbeitszimmer_…)."""
    from homeassistant.helpers import area_registry as ar

    dev = display_device(hass, dev_id)
    area = ar.async_get(hass).async_get_area(dev.area_id) if dev and dev.area_id else None
    if area is None or slugify(name).startswith(slugify(area.name)):
        return name
    return f"{area.name} {name}"


def service_name(name: str) -> str:
    """Dienstname wie bei mobile_app: hapanel_<Name des Displays als slug>."""
    return f"{DOMAIN}_{slugify(name) or 'display'}"


def _num(v: Any) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def end_when(data: dict[str, Any] | None) -> tuple[str, set[str]] | None:
    """data.end_when → (entity_id, Zielzustände) oder None (ab 3.1.4b2)."""
    raw = (data or {}).get("end_when")
    if not isinstance(raw, dict):
        return None
    ent = str(raw.get("entity_id") or "").strip()
    states = raw.get("state")
    if isinstance(states, (str, int, float, bool)):
        states = [states]
    if not ent or "." not in ent or not isinstance(states, list):
        return None
    targets = {str(x).lower() if isinstance(x, bool) else str(x) for x in states if str(x).strip()}
    return (ent, targets) if targets else None


def build(message: str, title: str | None, data: dict[str, Any] | None, now: float | None = None) -> dict[str, Any]:
    """Mitteilung für das Display aus den Dienstdaten (Companion-Format); Zeiten absolut in ms."""
    now = time.time() if now is None else now
    data = dict(data or {})
    tag = str(data.get("tag") or "") or uuid.uuid4().hex[:12]
    n: dict[str, Any] = {"tag": tag, "message": message, "title": title or "", "data": data, "created": int(now * 1000)}
    timeout = _num(data.get("timeout"))
    if timeout and timeout > 0:
        n["expires"] = int((now + timeout) * 1000)
    elif _true(data.get("live_update")) and end_when(data) is None:
        n["expires"] = int((now + LIVE_MAX_AGE) * 1000)
    when = _num(data.get("when"))
    if when is not None:
        rel = data.get("when_relative") in (True, "true", "True", 1)
        n["when_ms"] = int(((now + when) if rel else when) * 1000)
    return n


# ab 0.59.0: Dynamic Badges (App ab 2.28) – an/aus, Leiste anlegen, Seiten (Pfad oder Nummer; leer = alle), Einsortierung
# ab 2.4.0 (HP-116): mode bar = Live-Aktivität als Leiste (wegwischen → Badge), badge = gleich als Badge;
# saver = Live-Badges auch im Bildschirmschoner; saver_mode = Modus-Symbol im Schoner; saver_tap keep = Tippen darauf lässt den Schoner stehen, close beendet ihn
BADGE_DEFAULTS: dict[str, Any] = {"enabled": True, "row": True, "views": [], "pos": "center", "mode": "bar", "saver": True,
                                  "saver_tap": "keep", "badge_tap": "live", "saver_mode": False, "saver_line": "wrap",
                                  "music_tap": "homeii", "music_path": "", "music_card": "",
                                  "weather_tap": "more_info", "weather_path": "", "weather_card": "",
                                  "timer_tap": "live", "timer_path": "", "timer_card": ""}
BADGE_POS = ("center", "start", "end")
BADGE_MODES = ("bar", "badge")
SAVER_TAPS = ("keep", "close")
# ab 2.4.7 (HP-130): Tippen auf ein Live-Badge – live = Aktivität aufklappen (Halten/Tippen auf die Aktivität = Entität),
# entity = Entität als Pop-up (Halten = Aktivität, Verhalten bis 2.4.6)
BADGE_TAPS = ("live", "entity")
# ab 3.2.5 (App ab 3.4.5, HP-155): Badges im Schoner mehrzeilig (wrap) oder in einer Zeile (single; passt es nicht, nur Symbole)
SAVER_LINES = ("wrap", "single")
# ab 3.1.4b3 (App ab 3.3.5b2): Tippen auf Musik (Live-Badge/-Aktivität mit media_player, Medien im Schoner) –
# homeii = HOMEii Music Flow als Pop-up (ohne Engine Mehr-Infos), page = Seite music_path, more_info = Mehr-Infos
MUSIC_TAPS = ("homeii", "card", "page", "more_info")
# ab 3.1.5b1 (App ab 3.3.6b1): card = beliebige Karte als Pop-up (<art>_card = Kartentyp, erste Karte dieses Typs im
# Dashboard, sonst nur der Typ), auch für Wetter (Live-Badge/-Aktivität mit weather, Wetter im Schoner)
WEATHER_TAPS = ("card", "page", "more_info")
# ab 3.2.8b3 (App ab 3.4.7b5): Tippen auf einen Timer (Live-Aktivität/-Badge) – live = Tasten +5 Min/Restzeit/Stopp,
# card = Timer-Karte (timer-list, custom:m3-timer-card, …) mit der Timer-Liste des Displays, page, more_info = Timer-Liste
TIMER_TAPS = ("live", "card", "page", "more_info")
TAP_KINDS = {"music": MUSIC_TAPS, "weather": WEATHER_TAPS, "timer": TIMER_TAPS}


def badge_config(raw: dict[str, Any] | None) -> dict[str, Any]:
    raw = raw if isinstance(raw, dict) else {}
    out = dict(BADGE_DEFAULTS)
    if "enabled" in raw:
        out["enabled"] = bool(raw["enabled"])
    if "row" in raw:
        out["row"] = bool(raw["row"])
    if isinstance(raw.get("views"), list):
        out["views"] = [str(v) for v in raw["views"] if str(v).strip()][:50]
    if raw.get("pos") in BADGE_POS:
        out["pos"] = raw["pos"]
    if raw.get("mode") in BADGE_MODES:
        out["mode"] = raw["mode"]
    if "saver" in raw:
        out["saver"] = bool(raw["saver"])
    if raw.get("saver_tap") in SAVER_TAPS:
        out["saver_tap"] = raw["saver_tap"]
    if raw.get("badge_tap") in BADGE_TAPS:
        out["badge_tap"] = raw["badge_tap"]
    # ab 3.0.1rc1 (App ab 3.1rc2): Symbol des aktiven Modus links in der Badge-Leiste des Schoners
    if "saver_mode" in raw:
        out["saver_mode"] = bool(raw["saver_mode"])
    if raw.get("saver_line") in SAVER_LINES:
        out["saver_line"] = raw["saver_line"]
    for kind, taps in TAP_KINDS.items():
        if raw.get(f"{kind}_tap") in taps:
            out[f"{kind}_tap"] = raw[f"{kind}_tap"]
        if isinstance(raw.get(f"{kind}_path"), str):
            out[f"{kind}_path"] = raw[f"{kind}_path"].strip()[:200]
        if isinstance(raw.get(f"{kind}_card"), str):
            out[f"{kind}_card"] = raw[f"{kind}_card"].strip()[:100]
    # Karte ohne Typ = Standard der Art; HOMEii als Karte = „homeii“ (versteht auch App 3.3.5)
    if out["music_tap"] == "card" and out["music_card"] in ("", "custom:homeii-music-flow"):
        out["music_tap"] = "homeii"
    if out["music_tap"] != "card":
        out["music_card"] = ""
    if out["weather_tap"] == "card" and not out["weather_card"]:
        out["weather_tap"] = "more_info"
    if out["timer_tap"] == "card" and not out["timer_card"]:
        out["timer_card"] = "timer-list"
    return out


class Notifier:
    """Offene Mitteilungen je Display, Dienste notify.hapanel_*, Zustellung und Rückmeldungen."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.items: dict[str, list[dict[str, Any]]] = {}
        self.services: dict[str, str] = {}  # dev_id -> Dienstname
        self.mute: dict[str, int] = {}  # dev_id -> bis (ms) bzw. MUTE_FOREVER
        self.badges: dict[str, dict[str, Any]] = {}  # dev_id -> Dynamic-Badge-Einstellungen
        self._unsub = None
        self._unsub_end = None  # Beobachtung der end_when-Entitäten
        self._end_entities: frozenset[str] = frozenset()
        self._unsub_started = None

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.items = {k: v for k, v in (data.get("items") or {}).items() if isinstance(v, list)}
        self.mute = {k: int(v) for k, v in (data.get("mute") or {}).items() if isinstance(v, (int, float))}
        self.badges = {k: badge_config(v) for k, v in (data.get("badges") or {}).items() if isinstance(v, dict)}
        self._unsub = async_track_time_interval(self.hass, self._purge, PURGE_INTERVAL)
        self._watch_end()
        # nach einem HA-Neustart: erst prüfen, wenn alle Integrationen ihre Entitäten angelegt haben
        if self.hass.state is CoreState.running:
            self._check_end()
        elif self._unsub_started is None:
            self._unsub_started = self.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, self._on_started)

    def async_unload(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None
        if self._unsub_end:
            self._unsub_end()
            self._unsub_end = None
        self._end_entities = frozenset()
        if self._unsub_started:
            self._unsub_started()
            self._unsub_started = None
        for name in self.services.values():
            self.hass.services.async_remove(NOTIFY_DOMAIN, name)
        self.services.clear()

    def _save(self) -> None:
        self._store.async_delay_save(lambda: {"items": self.items, "mute": self.mute, "badges": self.badges}, 2)

    def _changed(self, dev_id: str) -> None:
        self._save()
        self._watch_end()
        async_dispatcher_send(self.hass, SIGNAL_DEVICE_UPDATE, dev_id)

    # --- Ende an Entität gebunden (end_when, ab 3.1.4b2) -------------------------------------------------------

    def _bound(self) -> list[tuple[str, str, str, set[str]]]:
        """(dev_id, tag, entity_id, Zielzustände) aller offenen Mitteilungen mit end_when."""
        out = []
        for dev_id, lst in self.items.items():
            for n in lst:
                ew = end_when(n.get("data"))
                if ew:
                    out.append((dev_id, n.get("tag", ""), ew[0], ew[1]))
        return out

    @callback
    def _watch_end(self) -> None:
        ents = frozenset(e for _d, _t, e, _s in self._bound())
        if ents == self._end_entities:
            return
        if self._unsub_end:
            self._unsub_end()
            self._unsub_end = None
        self._end_entities = ents
        if ents:
            self._unsub_end = async_track_state_change_event(self.hass, list(ents), self._on_state)

    @callback
    def _on_started(self, _event: Event) -> None:
        self._unsub_started = None
        self._check_end()

    @callback
    def _on_state(self, event: Event) -> None:
        self._check_end(event.data.get("entity_id"))

    @callback
    def _check_end(self, only: str | None = None) -> None:
        """Gebundene Mitteilungen beenden, deren Entität im Zielzustand ist oder nicht mehr existiert."""
        for dev_id, tag, ent, targets in self._bound():
            if only is not None and ent != only:
                continue
            st = self.hass.states.get(ent)
            # fehlt die Entität während HA läuft, wird sie meist nur neu geladen (Integration neu laden) → abwarten;
            # fehlt sie nach dem Start, gibt es sie nicht mehr
            if st is None and only is not None:
                continue
            if st is None or st.state in targets:
                _LOGGER.debug("Mitteilung %s an %s beendet (end_when %s = %s)", tag, dev_id, ent, st.state if st else None)
                self.clear(dev_id, tag)

    # --- Dienste -----------------------------------------------------------------------------------------------

    @callback
    def register(self, dev_id: str, name: str) -> None:
        """Dienst für ein Display anlegen (bzw. nach Umbenennen neu)."""
        svc = service_name(name)
        old = self.services.get(dev_id)
        if old == svc:
            return
        if old:
            self.hass.services.async_remove(NOTIFY_DOMAIN, old)
        if self.hass.services.has_service(NOTIFY_DOMAIN, svc) and svc not in self.services.values():
            svc = f"{svc}_{dev_id[-4:]}"
        self.services[dev_id] = svc

        async def _handle(call: ServiceCall) -> None:
            await self.async_send(dev_id, call.data["message"], call.data.get("title"), call.data.get("data"))

        self.hass.services.async_register(NOTIFY_DOMAIN, svc, _handle, schema=SERVICE_SCHEMA)
        # ab 0.42.1: Felder für Entwicklerwerkzeuge/Automationen (dynamischer Dienst, kein services.yaml-Eintrag)
        async_set_service_schema(self.hass, NOTIFY_DOMAIN, svc, {
            "name": f"HA Panel: {name}",
            "description": f"Mitteilung oder Live-Aktivität an {name} (Format wie notify.mobile_app_*).",
            "fields": SERVICE_FIELDS,
        })

    # --- Senden ------------------------------------------------------------------------------------------------

    def _push(self, dev_id: str, payload: dict[str, Any]) -> bool:
        from .devices import get_hub

        send = get_hub(self.hass).online.get(dev_id)
        if send is None:
            return False
        send(payload)
        return True

    async def async_send(self, dev_id: str, message: str, title: str | None, data: dict[str, Any] | None) -> None:
        data = dict(data or {})
        if message == CLEAR:
            self.clear(dev_id, str(data.get("tag") or ""))
            return
        if message in (SCREEN_ON, SCREEN_OFF):
            from .devices import get_hub

            try:
                await get_hub(self.hass).async_set_screen(dev_id, {"on": message == SCREEN_ON})
            except LookupError as err:
                _LOGGER.debug("Bildschirm %s nicht schaltbar: %s", dev_id, err)
            return
        if message in IGNORED:
            return
        n = build(message, title, data)
        lst = [x for x in self.items.get(dev_id, []) if x.get("tag") != n["tag"]]
        lst.append(n)
        self.items[dev_id] = lst[-MAX_PER_DEVICE:]
        self._changed(dev_id)
        self._push(dev_id, {"type": "notify", "notification": n})

    @callback
    def clear(self, dev_id: str, tag: str) -> None:
        """Mitteilung mit diesem tag entfernen (Dienst clear_notification); am Display verschwindet sie.
        Ab 3.2.8rc2 hört dann auch ein Lautsprecher auf, der für diese Ablaufmeldung klingelt."""
        from . import speaker

        speaker.cancel_ring(self.hass, tag)
        before = self.items.get(dev_id, [])
        after = [x for x in before if x.get("tag") != tag]
        if len(after) != len(before):
            self.items[dev_id] = after
            self._changed(dev_id)
        self._push(dev_id, {"type": "notify_clear", "tag": tag})

    @callback
    def sync(self, dev_id: str) -> None:
        """Beim Verbinden: alle offenen Mitteilungen zustellen (die App ersetzt ihre Liste damit); ab App 1.76."""
        from .devices import get_hub

        self._purge_dev(dev_id)
        if not supports(get_hub(self.hass).devices.get(dev_id, {}).get("app_version")):
            return
        payload = {"type": "notify_sync", "notifications": self.items.get(dev_id, []), "mute": self.mute_value(dev_id)}
        if dev_id in self.badges:  # sonst gilt die Einstellung des Displays (meldet sich mit op „badges“)
            payload["badges"] = self.badges[dev_id]
        self._push(dev_id, payload)

    # --- Dynamic Badges (ab 0.59.0) ----------------------------------------------------------------------------

    def badge_settings(self, dev_id: str) -> dict[str, Any]:
        return badge_config(self.badges.get(dev_id))

    @callback
    def set_badges(self, dev_id: str, changes: dict[str, Any], from_display: bool = False) -> dict[str, Any]:
        """Einstellungen ändern (Seitenleiste oder Display); das Display bekommt sie sofort, sonst beim Verbinden."""
        cfg = badge_config({**self.badge_settings(dev_id), **(changes or {})})
        self.badges[dev_id] = cfg
        self._changed(dev_id)
        if not from_display:
            self._push(dev_id, {"type": "notify_badges", "badges": cfg})
        return cfg

    # --- Stumm (ab 0.42.0) -------------------------------------------------------------------------------------

    def mute_value(self, dev_id: str, now_ms: int | None = None) -> int:
        """Stumm bis (ms), MUTE_FOREVER oder 0 (aus bzw. abgelaufen)."""
        now_ms = int(time.time() * 1000) if now_ms is None else now_ms
        v = self.mute.get(dev_id, 0)
        return v if v == MUTE_FOREVER or v > now_ms else 0

    def is_muted(self, dev_id: str) -> bool:
        return self.mute_value(dev_id) != 0

    @callback
    def set_mute(self, dev_id: str, until: int, from_display: bool = False) -> None:
        """Stumm setzen (until: ms, MUTE_FOREVER, 0 = aus); das Display bekommt es sofort, sonst beim Verbinden."""
        until = int(until)
        if until != MUTE_FOREVER and until <= int(time.time() * 1000):
            until = 0
        if until:
            self.mute[dev_id] = until
        else:
            self.mute.pop(dev_id, None)
        self._changed(dev_id)
        if not from_display:
            self._push(dev_id, {"type": "notify_mute", "mute": until})

    def _purge_dev(self, dev_id: str, now_ms: int | None = None) -> list[str]:
        now_ms = int(time.time() * 1000) if now_ms is None else now_ms
        lst = self.items.get(dev_id, [])
        keep = [x for x in lst if x.get("expires", x.get("created", now_ms) + MAX_AGE * 1000) > now_ms]
        gone = [x["tag"] for x in lst if x not in keep]
        if gone:
            self.items[dev_id] = keep
            self._changed(dev_id)
        return gone

    @callback
    def _purge(self, _now: Any = None) -> None:
        for dev_id in list(self.items):
            for tag in self._purge_dev(dev_id):
                self._push(dev_id, {"type": "notify_clear", "tag": tag})
        # abgelaufenes Stumm: Schalter aus
        for dev_id, v in list(self.mute.items()):
            if v != MUTE_FOREVER and v <= int(time.time() * 1000):
                self.mute.pop(dev_id)
                self._changed(dev_id)

    # --- Rückmeldungen vom Display -----------------------------------------------------------------------------

    def _event_data(self, dev_id: str, n: dict[str, Any] | None, tag: str) -> dict[str, Any]:
        from .devices import display_name

        n = n or {}
        out: dict[str, Any] = {k: v for k, v in (n.get("data") or {}).items() if k != "actions" and isinstance(v, (str, int, float, bool))}
        out.update({"tag": tag, "title": n.get("title", ""), "message": n.get("message", "")})
        dev = display_device(self.hass, dev_id)
        out["device_id"] = dev.id if dev else None
        out["display"] = display_name(self.hass, dev_id)
        out["service"] = self.services.get(dev_id)
        return out

    @callback
    def feedback(self, dev_id: str, op: str, tag: str, action: str | None = None, reply: str | None = None,
                 duration: int | None = None, source: str = "display") -> None:
        """Taste gedrückt (op=action) oder weggewischt (op=dismiss) am Display."""
        from . import voice_timer_end

        n = next((x for x in self.items.get(dev_id, []) if x.get("tag") == tag), None)
        data = self._event_data(dev_id, n, tag)
        if op == "action" and action:
            data["action"] = action
            if reply is not None:
                data["reply_text"] = reply
            # ab 3.2.6b9: Taste mit behavior duration (Schieberegler am Display) liefert die gewählte Dauer in s
            if duration is not None:
                data["duration"] = duration
            self.hass.bus.async_fire(EVENT_ACTION, data)
            running = voice_timer_end.running_timer_id(tag)
            if running and n is None:
                # ab 3.2.7b1: Taste im laufenden Sprach-Timer (lokale Live-Aktivität der App) → HA-Timer direkt ändern
                if action in voice_timer_end.RUNNING_ACTIONS:
                    from .devices import get_hub
                    from .timer_mirror import get_mirror

                    # ab 3.2.7b3: gespiegelter Timer – lokaler geht an die Ursprungs-App, HA-Timer über deren timer_list
                    mirror = get_mirror(self.hass)
                    from . import timer_sources

                    if running.startswith(timer_sources.ID_PREFIX):
                        # ab 3.2.8rc4: Timer anderer Dienste → an die Quelle (timer, timer_list, Google, Stopp-Aktion)
                        if src := timer_sources.get_sources(self.hass):
                            self.hass.async_create_task(src.async_action(
                                running, timer_sources.ACTION_MAP.get(action, ""), duration))
                    elif not mirror.action(dev_id, running, action, duration):
                        self.hass.async_create_task(voice_timer_end.async_running_action(
                            self.hass, get_hub(self.hass), mirror.origin_of(running) or dev_id, running, action, duration))
            elif action in voice_timer_end.ACTIONS:
                # ab 3.2.6b9: Timer-Tasten (jede Mitteilung) – Timer am timer_list des Displays, Mitteilung weg
                from .devices import get_hub

                self.hass.async_create_task(voice_timer_end.async_action(self.hass, get_hub(self.hass), dev_id, n, action, duration))
                # sticky/live räumt die App nicht selbst ab → aktiv entfernen, auf allen Displays mit diesem Tag
                for d in {dev_id, *(k for k, v in self.items.items() if any(x.get("tag") == tag for x in v))}:
                    self.clear(d, tag)
            # Companion: Tastendruck schließt die Mitteilung, außer sticky/live
            elif n and not _true((n.get("data") or {}).get("sticky")) and not _true((n.get("data") or {}).get("live_update")):
                self._remove(dev_id, tag)
        elif op == "dismiss":
            self.hass.bus.async_fire(EVENT_CLEARED, data)
            # ab 3.2.7b3: Ablaufmeldung gespiegelter/lokaler Timer an einem Display bestätigt → überall weg
            from .timer_mirror import get_mirror

            get_mirror(self.hass).confirmed(tag, dev_id)
            if (n and _true((n.get("data") or {}).get("voice_timer"))) or tag.startswith(voice_timer_end.TAG):
                # ab 3.2.7b1: Ablaufmeldung eines Sprach-Timers = Bestätigung → auf allen Displays mit diesem Tag weg
                # (das Ereignis kommt einmal; z. B. beendet ein HomePod-Skript daraufhin das Klingeln).
                # ab 3.2.8rc2 auch lokale Ablaufmeldungen der App; Lautsprecher still, hapanel_timer_acknowledged
                voice_timer_end.acknowledge(self.hass, tag, dev_id, source, self)
            else:
                self._remove(dev_id, tag)

    def _remove(self, dev_id: str, tag: str) -> None:
        before = self.items.get(dev_id, [])
        after = [x for x in before if x.get("tag") != tag]
        if len(after) != len(before):
            self.items[dev_id] = after
            self._changed(dev_id)

    def forget(self, dev_id: str) -> None:
        """Display entfernt: Puffer und Dienst weg."""
        self.items.pop(dev_id, None)
        self.mute.pop(dev_id, None)
        self.badges.pop(dev_id, None)
        svc = self.services.pop(dev_id, None)
        if svc:
            self.hass.services.async_remove(NOTIFY_DOMAIN, svc)
        self._save()


def supports(version: str | None) -> bool:
    """App kennt Mitteilungen (ab 1.76)."""
    try:
        major, minor = (int(x) for x in str(version or "").split(".")[:2])
    except ValueError:
        return False
    return (major, minor) >= (1, 76)


def _true(v: Any) -> bool:
    return v in (True, "true", "True", 1, "1")


def get_notifier(hass: HomeAssistant) -> Notifier:
    if DATA_NOTIFIER not in hass.data:
        hass.data[DATA_NOTIFIER] = Notifier(hass)
    return hass.data[DATA_NOTIFIER]
