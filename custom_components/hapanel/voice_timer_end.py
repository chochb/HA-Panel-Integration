"""Ende eines Sprach-Timers als Mitteilung mit Timer-Knöpfen (ab 3.2.6b9, App ab 3.4.6rc2).

Einheitliche Logik: Läuft ein Timer der ``timer_list``-Entität eines Displays ab (HA-Panel- oder ESPHome-Modus),
schickt die Integration über den normalen Mitteilungsdienst eine Live-Mitteilung an genau dieses Display. Die Knöpfe
sind Standard-Aktionen, die jede Mitteilung (Blueprint, Automation, Skript) ebenso tragen kann:

- ``HAPANEL_TIMER_ADD``: neuer Timer mit gleichem Namen am ``timer_list`` des Displays. Dauer aus ``duration`` (s)
  der Taste; mit ``behavior: duration`` wählt man sie am Display per Schieberegler.
- ``HAPANEL_TIMER_DONE``: nur quittieren.

Ab 3.2.7b1 trägt auch der laufende Timer (lokale Live-Aktivität der App, Kennung ``voice_timer:<Timer-ID>``) Tasten:
``HAPANEL_TIMER_ADD`` verlängert ihn, ``HAPANEL_TIMER_SET`` setzt die Restzeit (``duration``), ``HAPANEL_TIMER_CANCEL``
bricht ihn ab – direkt am HA-Timer (intent TimerManager), ohne neuen Timer. Ab 3.2.8b5 (App ab 3.4.7b7)
``HAPANEL_TIMER_PAUSE`` hält ihn an, ``HAPANEL_TIMER_RESUME`` lässt ihn weiterlaufen.

Jeder Tastendruck löst zusätzlich wie immer ``mobile_app_notification_action`` aus (mit ``duration``), Automationen
können also mitreagieren. Bezug: ``data.timer_name`` und optional ``data.timer_entity`` der Mitteilung.
"""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval

from . import timer_names, timer_sounds
from .ha_compat import display_device

_LOGGER = logging.getLogger(__name__)

DOMAIN_TL = "timer_list"
ACTION_ADD = "HAPANEL_TIMER_ADD"
ACTION_DONE = "HAPANEL_TIMER_DONE"
ACTION_SET = "HAPANEL_TIMER_SET"
ACTION_CANCEL = "HAPANEL_TIMER_CANCEL"
# ab 3.2.8b5: Pause/Fortsetzen im laufenden Timer (App ab 3.4.7b7)
ACTION_PAUSE = "HAPANEL_TIMER_PAUSE"
ACTION_RESUME = "HAPANEL_TIMER_RESUME"
ACTIONS = (ACTION_ADD, ACTION_DONE)
# ab 3.2.7b1: Tasten im laufenden Timer (App ab 3.4.6rc3, Kennung voice_timer:<HA-Timer-ID>)
RUNNING_TAG = "voice_timer:"
RUNNING_ACTIONS = (ACTION_ADD, ACTION_SET, ACTION_CANCEL, ACTION_PAUSE, ACTION_RESUME)
# Ton am Display beim Ablauf: aus, Systemton, Wecker, ein Ton des Sprachassistenten, ab 3.2.8rc2 Klingeltöne + eigene Datei
SOUNDS = timer_sounds.SOUNDS
TAG = "timer_"
# ab 3.2.7b3: Ereignis bei jedem abgelaufenen Display-Timer (lokal in der App oder Sprach-Timer in HA)
EVENT_FINISHED = "hapanel_timer_finished"
# ab 3.2.8rc2: Klingeln bestätigt (Display angetippt/weggewischt, Sprache „Stopp“/Aktivwort, Stopp am Lautsprecher)
EVENT_ACKNOWLEDGED = "hapanel_timer_acknowledged"


def end_tag(timer_id: str) -> str:
    """Kennung der Ablaufmeldung wie in eigenen Automationen: timer_<letzte 8 Zeichen der Timer-ID, klein>.
    So räumt ein „Fertig“ an einem anderen Panel (script mit gleichem tag) auch diese Meldung weg."""
    return TAG + str(timer_id)[-8:].lower()
ADD_DEFAULT = 300
ADD_MAX = 4 * 3600
ALERT = "#ff9f1a"
# Tastentexte je HA-Sprache (Mitteilung entsteht in HA, nicht in der App)
LABELS = {
    "de": ("+5 Min", "Laufzeit …", "Fertig", "Abgelaufen"), "en": ("+5 min", "Duration …", "Done", "Done"),
    "fr": ("+5 min", "Durée …", "OK", "Terminé"), "it": ("+5 min", "Durata …", "Fatto", "Terminato"),
    "es": ("+5 min", "Duración …", "Listo", "Terminado"), "nl": ("+5 min", "Duur …", "Klaar", "Afgelopen"),
    "pl": ("+5 min", "Czas …", "Gotowe", "Zakończony"), "sk": ("+5 min", "Dĺžka …", "Hotovo", "Skončil"),
}


def timer_entities(hass: HomeAssistant, dev_id: str, dev: dict[str, Any] | None) -> list[str]:
    """timer_list-Entitäten des Displays: am HA-Panel-Gerät oder am verknüpften ESPHome-Gerät."""
    from . import esphome_voice

    ids = {d.id for d in (display_device(hass, dev_id), esphome_voice.esphome_device(hass, dev)) if d is not None}
    reg = er.async_get(hass)
    return sorted(e.entity_id for e in reg.entities.values()
                  if e.domain == DOMAIN_TL and e.device_id in ids and e.disabled_by is None)


async def async_create_timer(hass: HomeAssistant, dev_id: str, dev: dict[str, Any] | None, seconds: int,
                             name: str = "") -> str | None:
    """Timer in der Timer-Liste des Displays anlegen (ab 3.2.8b3, die zentrale Stelle). None = Display ohne Timer-Liste."""
    # nicht erreichbare Liste (z. B. ESPHome-Gerät getrennt): das Display bekäme den Timer nicht → None (lokaler Timer)
    ents = [e for e in timer_entities(hass, dev_id, dev)
            if (st := hass.states.get(e)) is not None and st.state != "unavailable"]
    if not ents or not hass.services.has_service(DOMAIN_TL, "create_timer"):
        return None
    payload: dict[str, Any] = {"entity_id": ents[0], "duration": {"seconds": int(seconds)}}
    if name:
        payload["name"] = name
    await hass.services.async_call(DOMAIN_TL, "create_timer", payload, blocking=True)
    return ents[0]


def _fmt(seconds: int) -> str:
    h, rest = divmod(max(0, int(seconds)), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def end_data(name: str, timer_id: str, entity_id: str, total: int, edge: bool, lang: str = "en",
             sound: str = "default", ring: str = "short", sound_url: str = "") -> dict[str, Any]:
    """Daten der Ablauf-Mitteilung (Companion-Format + HA-Panel-Erweiterungen)."""
    # ab 3.2.7b1 (Christoph): abgelaufen = fertig – reine Meldung ohne Tasten; verlängert wird nur der laufende Timer
    # (Sprache oder Tasten der Live-Aktivität). Antippen/Wegwischen schließt sie, sonst nach 10 min weg.
    data: dict[str, Any] = {
        "tag": end_tag(timer_id), "live_update": True, "importance": "high", "timeout": 600,
        "notification_icon": "mdi:timer-alert-outline", "color": ALERT, "badge_text": "0:00",
        "timer_name": name, "timer_entity": entity_id, "voice_timer": True,
    }
    # ab 3.2.7b1: Ton am Display einstellbar (aus = still, Automationen übernehmen z. B. je nach Anwesenheit);
    # ab 3.2.8rc2 Klingeltöne, eigene Datei und Klingeldauer (sound_ring_s)
    data.update(timer_sounds.display_data({"timer_sound": sound, "timer_ring": ring, "timer_sound_url": sound_url}))
    if edge:
        data["edge_glow"] = ALERT
    return data


@callback
def fire_finished(hass: HomeAssistant, dev_id: str, name: str, duration: int, source: str, timer_id: str = "") -> None:
    """``hapanel_timer_finished`` {device_id, display, timer_name, duration, source local|voice, timer_id, tag}.

    ``tag`` = Kennung der Ablaufmeldung (``clear_notification`` räumt sie ab, z. B. nachdem HomePods geklingelt haben).

    Lokale Timer laufen ganz in der App (ohne HA); erreicht die App HA beim Ablauf, meldet sie ihn hierher. So kann
    eine Automation z. B. über HomePods klingeln – gleich, ob der Timer per Sprache, Geste oder Einstellungen kam.
    """
    from .devices import display_name

    dev = display_device(hass, dev_id)
    hass.bus.async_fire(EVENT_FINISHED, {
        "device_id": dev.id if dev else None, "display": display_name(hass, dev_id), "timer_name": name,
        "duration": max(0, int(duration)), "source": source, "timer_id": timer_id,
        "tag": end_tag(timer_id) if timer_id else "",
    })


async def async_speaker_end(hass: HomeAssistant, hub: Any, dev_id: str, name: str, timer_id: str, total: int,
                            local: bool, room: str = "") -> None:
    """Timer-Ende auf dem Lautsprecher des Displays (ab 3.2.8b8). Lokale Timer: Die App (ab 3.4.7b8) klingelt bei
    „Lautsprecher“ nicht selbst – spielt der Lautsprecher nicht, kommt die Ablaufmeldung mit Ton von hier."""
    from . import assist_satellite, speaker
    from .notifications import get_notifier

    dev = hub.devices.get(dev_id) if hub else None
    target = speaker.timer_target(dev)
    if target == "display":
        return
    tag = end_tag(timer_id) if timer_id else ""
    # ab 3.2.8rc2: teilen sich Displays (Ursprung + Spiegel) einen Lautsprecher, klingelt er je Timer-Ende nur einmal
    if tag and not claim_speaker(hass, tag, speaker.speaker_of(dev)):
        return
    played = await speaker.async_timer_end(hass, hub, dev_id, name, tag, room)
    if played == "stopped" and tag:
        # ab 3.2.8rc2: am Lautsprecher gestoppt (z. B. Siri „Stopp“ am HomePod) = bestätigt, überall Ruhe
        acknowledge(hass, tag, dev_id, "speaker")
        return
    if played or not local or target != "speaker" or not timer_id:
        return
    cfg = assist_satellite.config(dev or {})
    lang = (hass.config.language or "en").split("-")[0]
    ended = LABELS.get(lang, LABELS["en"])[3]
    await get_notifier(hass).async_send(
        dev_id, _fmt(total) if total else "", f"{name} · {ended}" if name else f"Timer · {ended}",
        end_data(name, timer_id, "", total, bool(cfg.get("timer_edge")), lang, str(cfg.get("timer_sound")),
                 str(cfg.get("timer_ring")), timer_sounds.custom_url(cfg)))


@callback
def claim_speaker(hass: HomeAssistant, tag: str, entity_id: str) -> bool:
    """Lautsprecher für dieses Timer-Ende belegen; False = spielt schon für ein anderes Display (ab 3.2.8rc2)."""
    claims: dict[str, set[str]] = hass.data.setdefault("hapanel_speaker_claims", {})
    used = claims.setdefault(tag, set())
    if entity_id in used:
        return False
    used.add(entity_id)
    while len(claims) > 50:
        claims.pop(next(iter(claims)))
    return True


@callback
def acknowledge(hass: HomeAssistant, tag: str, dev_id: str, source: str, notifier: Any = None) -> None:
    """Klingeln eines abgelaufenen Timers bestätigt (ab 3.2.8rc2): Ablaufmeldung auf allen Displays weg (dort endet
    das Klingeln), Lautsprecher still, Ereignis ``hapanel_timer_acknowledged`` {tag, device_id, display, source}.

    ``source``: ``display`` (angetippt/weggewischt), ``voice`` (Aktivwort oder „Stopp“ am Display), ``speaker``
    (am Lautsprecher gestoppt). Mehrfaches Bestätigen desselben Tags innerhalb weniger Sekunden meldet nur einmal."""
    from . import speaker
    from .devices import DATA_DEVICES, display_name
    from .notifications import get_notifier

    if not tag.startswith(TAG):
        return
    now = hass.loop.time()
    seen = hass.data.setdefault("hapanel_timer_acks", {})
    for k in [k for k, t in seen.items() if now - t > 30]:
        seen.pop(k, None)
    first = tag not in seen
    seen[tag] = now
    speaker.cancel_ring(hass, tag)
    notifier = notifier or get_notifier(hass)
    hub = hass.data.get(DATA_DEVICES)
    for d in {dev_id, *(hub.devices if hub else {}), *(k for k, v in notifier.items.items() if any(x.get("tag") == tag for x in v))}:
        if d:
            notifier.clear(d, tag)
    if first:
        dev = display_device(hass, dev_id) if dev_id else None
        hass.bus.async_fire(EVENT_ACKNOWLEDGED, {
            "tag": tag, "device_id": dev.id if dev else None, "display": display_name(hass, dev_id) if dev_id else "",
            "source": source,
        })


class VoiceTimerEnd:
    """Beobachtet die timer_list-Entitäten aller Displays und meldet abgelaufene Timer."""

    def __init__(self, hass: HomeAssistant, hub: Any) -> None:
        self.hass = hass
        self.hub = hub
        self._subs: dict[str, Any] = {}

    @callback
    def async_setup(self) -> Any:
        self.rescan()
        unsub_reg = self.hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, self._on_registry)
        unsub_tick = async_track_time_interval(self.hass, lambda _now: self.rescan(), timedelta(minutes=5))

        @callback
        def _unsub() -> None:
            unsub_reg()
            unsub_tick()
            for u in self._subs.values():
                u()
            self._subs.clear()

        return _unsub

    @callback
    def _on_registry(self, event: Event) -> None:
        if str(event.data.get("entity_id", "")).startswith(DOMAIN_TL + "."):
            self.rescan()

    @callback
    def rescan(self) -> None:
        try:
            from homeassistant.components.timer_list.const import DATA_COMPONENT
        except ImportError:  # HA ohne timer_list
            return
        comp = self.hass.data.get(DATA_COMPONENT)
        if comp is None:
            return
        wanted: dict[str, str] = {}
        for dev_id, dev in self.hub.devices.items():
            for eid in timer_entities(self.hass, dev_id, dev):
                wanted[eid] = dev_id
        for eid in [e for e in self._subs if e not in wanted]:
            self._subs.pop(eid)()
        for eid, dev_id in wanted.items():
            if eid in self._subs:
                continue
            ent = comp.get_entity(eid)
            if ent is None:
                continue
            self._subs[eid] = ent.async_subscribe_updates(lambda ev, e=eid, d=dev_id: self._on_event(d, e, ev))

    @callback
    def _on_event(self, dev_id: str, entity_id: str, event: Any) -> None:
        kind = str(getattr(event, "event_type", ""))
        item = getattr(event, "item", None)
        if item is None:
            return
        from .notifications import get_notifier
        from .timer_mirror import get_mirror

        # ab 3.2.7b3: Stand an Displays mit „Timer anderer Displays zeigen“ weitergeben
        mirror_ev = {"created": "started", "cancelled": "cancelled", "removed": "cancelled", "finished": "finished"}.get(kind, "updated")
        try:
            from homeassistant.util import dt as dt_util

            left = int(item.remaining_at(dt_util.utcnow()).total_seconds())
        except (AttributeError, TypeError, ValueError):
            left = 0
        mirror = get_mirror(self.hass)
        present_ring = mirror.update(dev_id, mirror_ev, str(item.timer_id), timer_names.clean(item.name),
                                     int(item.total_duration.total_seconds()) if item.total_duration else 0, left,
                                     str(getattr(item, "status", "active")) == "active", entity_id)
        notifier = get_notifier(self.hass)
        tag = end_tag(str(item.timer_id))
        if kind in ("cancelled", "removed", "created"):
            notifier.clear(dev_id, tag)
            return
        if kind != "finished":
            return
        total_s = int(item.total_duration.total_seconds()) if item.total_duration else 0
        fire_finished(self.hass, dev_id, timer_names.clean(item.name), total_s, "voice", str(item.timer_id))
        from . import assist_satellite, speaker

        dev = self.hub.devices.get(dev_id) or {}
        cfg = assist_satellite.config(dev)
        # ab 3.2.8b8: Lautsprecher klingelt/sagt an; bei „Lautsprecher“ bleibt das Display still, solange er erreichbar ist
        rings = speaker.display_rings(self.hass, dev)
        # ab 3.2.8rc5: niemand da, aber ein anderes Display klingelt wegen Anwesenheit → hier still (Meldung bleibt)
        quiet = mirror.origin_quiet(dev_id, cfg, present_ring)
        if not quiet:
            self.hass.async_create_task(async_speaker_end(self.hass, self.hub, dev_id, timer_names.clean(item.name),
                                                          str(item.timer_id), total_s, local=False))
        if not cfg.get("timer_end", True):
            return
        total = total_s
        name = timer_names.clean(item.name)
        lang = (self.hass.config.language or "en").split("-")[0]
        ended = LABELS.get(lang, LABELS["en"])[3]
        title = f"{name} · {ended}" if name else f"Timer · {ended}"
        message = _fmt(total) if total else ""
        data = end_data(name, str(item.timer_id), entity_id, total, bool(cfg.get("timer_edge")), lang,
                        str(cfg.get("timer_sound")) if rings and not quiet else "off", str(cfg.get("timer_ring")),
                        timer_sounds.custom_url(cfg))
        if not quiet and (secs := speaker.speaker_ring_seconds(self.hass, dev)):
            data["speaker_ring_s"] = secs  # ab 3.2.8rc3: App hört auf „Stopp“, solange der Lautsprecher klingelt
        if quiet:
            mirror.hold(dev_id, tag, cfg, name, str(item.timer_id), total, title, message)
        self.hass.async_create_task(notifier.async_send(dev_id, message, title, data))


async def async_action(hass: HomeAssistant, hub: Any, dev_id: str, n: dict[str, Any] | None, action: str,
                       duration: int | None) -> None:
    """Timer-Taste einer Mitteilung ausführen (gleich, woher die Mitteilung kam)."""
    if action != ACTION_ADD:
        return
    data = (n or {}).get("data") or {}
    seconds = max(1, min(ADD_MAX, int(duration or data.get("duration") or ADD_DEFAULT)))
    entity_id = str(data.get("timer_entity") or "")
    if not entity_id:
        ents = timer_entities(hass, dev_id, hub.devices.get(dev_id))
        entity_id = ents[0] if ents else ""
    if not entity_id:
        _LOGGER.warning("Timer-Taste: keine timer_list-Entität für Display %s", dev_id)
        return
    payload: dict[str, Any] = {"entity_id": entity_id, "duration": {"seconds": seconds}}
    if data.get("timer_name"):
        payload["name"] = str(data["timer_name"])
    await hass.services.async_call(DOMAIN_TL, "create_timer", payload, blocking=False)


def running_timer_id(tag: str) -> str | None:
    """HA-Timer-ID aus der Kennung der lokalen Live-Aktivität (voice_timer:<id>), sonst None."""
    return (tag[len(RUNNING_TAG):] or None) if tag.startswith(RUNNING_TAG) else None


def _left_of(item: Any) -> int | None:
    """Restzeit (s) eines Timers aus get_timers (Feldnamen je HA-Version unterschiedlich), None = unbekannt."""
    if not isinstance(item, dict):
        return None
    for key in ("seconds_left", "remaining_seconds", "remaining", "time_left"):
        v = item.get(key)
        if isinstance(v, (int, float)):
            return int(v)
        if isinstance(v, str) and v.count(":") == 2:
            h, m, sec = (float(x) for x in v.split(":"))
            return int(h * 3600 + m * 60 + sec)
    return None


async def _timer_list_find(hass: HomeAssistant, entities: list[str], timer_id: str) -> tuple[str, int | None] | None:
    """timer_list-Entität, die den Timer führt (Sprach-Timer der Satelliten), und seine Restzeit."""
    for eid in entities:
        try:
            resp = await hass.services.async_call(DOMAIN_TL, "get_timers", {"entity_id": eid}, blocking=True,
                                                  return_response=True)
        except Exception:  # noqa: BLE001 - ältere HA ohne get_timers/Antwort
            return None
        resp = resp or {}
        # Entitätsdienst: {entity_id: {"timers": [...]}}; sonst direkt {"timers": [...]}
        for val in ([resp] if "timers" in resp else resp.values()):
            timers = val.get("timers") if isinstance(val, dict) else None
            for t in timers or []:
                if isinstance(t, dict) and str(t.get("timer_id") or t.get("id")) == timer_id:
                    return eid, _left_of(t)
    return None


async def _manager_call(manager: Any, timer_id: str, action: str, seconds: int = 0) -> None:
    """Assist-Timer (intent TimerManager) ändern: ab HA 2026.12 async_* (add_time mit timedelta), davor synchron."""
    name = {ACTION_CANCEL: "cancel_timer", ACTION_PAUSE: "pause_timer", ACTION_RESUME: "unpause_timer"}.get(action, "add_time")
    args: tuple[Any, ...] = (timer_id,)
    if fn := getattr(manager, "async_" + name, None):
        await fn(*args, timedelta(seconds=seconds)) if name == "add_time" else await fn(*args)
        return
    getattr(manager, name)(*args, seconds) if name == "add_time" else getattr(manager, name)(*args)


async def async_running_action(hass: HomeAssistant, hub: Any, dev_id: str, timer_id: str, action: str,
                               duration: int | None) -> bool:
    """Taste im laufenden Sprach-Timer: verlängern, Restzeit setzen, anhalten, fortsetzen oder abbrechen.
    False = nicht ausführbar.

    Zuerst über die timer_list-Entität des Displays (dann ziehen andere Displays, iPhones und Automationen nach),
    sonst direkt am Assist-Timer (intent TimerManager)."""
    seconds = max(1, min(ADD_MAX, int(duration or ADD_DEFAULT)))
    manager = None
    try:
        from homeassistant.components.intent.const import TIMER_DATA

        manager = hass.data.get(TIMER_DATA)
    except ImportError:
        pass
    timer = getattr(manager, "timers", {}).get(timer_id) if manager is not None else None
    found = await _timer_list_find(hass, timer_entities(hass, dev_id, hub.devices.get(dev_id) if hub else None), timer_id)
    try:
        if found:
            eid, left = found
            if left is None and timer is not None:
                left = int(timer.seconds_left)
            base = {"entity_id": eid, "timer_id": timer_id}
            if action == ACTION_CANCEL:
                await hass.services.async_call(DOMAIN_TL, "cancel_timer", base, blocking=True)
            elif action in (ACTION_PAUSE, ACTION_RESUME):
                svc = "pause_timer" if action == ACTION_PAUSE else "unpause_timer"
                await hass.services.async_call(DOMAIN_TL, svc, base, blocking=True)
            elif action == ACTION_ADD:
                await hass.services.async_call(DOMAIN_TL, "add_time", {**base, "duration": {"seconds": seconds}}, blocking=True)
            elif action == ACTION_SET and left is not None and seconds != left:
                svc = "add_time" if seconds > left else "subtract_time"
                await hass.services.async_call(DOMAIN_TL, svc, {**base, "duration": {"seconds": abs(seconds - left)}}, blocking=True)
            elif action != ACTION_SET:
                return False
            return True
        if timer is None:
            _LOGGER.warning("Timer-Taste: Timer %s läuft nicht mehr", timer_id)
            return False
        if action == ACTION_SET:
            await _manager_call(manager, timer_id, action, seconds - int(timer.seconds_left))
        elif action in (ACTION_ADD, ACTION_CANCEL, ACTION_PAUSE, ACTION_RESUME):
            await _manager_call(manager, timer_id, action, seconds)
        else:
            return False
    except Exception as err:  # noqa: BLE001 - TimerNotFoundError/ServiceValidationError je nach HA-Version
        _LOGGER.warning("Timer-Taste %s für %s nicht ausführbar: %s", action, timer_id, err)
        return False
    return True
