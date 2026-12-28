"""Timer auf anderen Displays spiegeln (ab 3.2.7b3, App ab 3.4.6rc4).

Ein Timer gehört einem Display (Ursprung): Sprach-Timer der ``timer_list``-Entität (HA-Panel- oder ESPHome-Modus) oder
lokaler Timer der App (Geste, Taste, Einstellungsseite, Aktion ``hapanel.start_timer``). Displays mit der Option
„Timer anderer Displays zeigen“ (voice cfg ``timer_mirror``) bekommen ihn im selben Format wie ihre eigenen
(``voice_timer`` + ``origin``), also dieselbe Live-Aktivität mit denselben Tasten. Die Tasten wirken auf den
Original-Timer: HA-Timer über die ``timer_list`` des Ursprungs, lokale Timer per ``timer_action`` an die Ursprungs-App.
Beim Ablauf bekommen die Spiegel-Displays die Ablaufmeldung nach ihren eigenen Timer-Einstellungen; Bestätigen an
einem Display räumt sie überall ab (gleicher Tag ``timer_<letzte 8>``).
"""

from __future__ import annotations

from time import monotonic
from typing import Any

from homeassistant.core import HomeAssistant, callback

DATA = "hapanel_timer_mirror"
LOCAL = "local-"
# ab 3.2.8rc4: Ursprung eines Timers anderer Dienste = "src:<entity_id>" (timer_sources.py)
SOURCE = "src:"


def _mirror_on(dev: dict[str, Any]) -> bool:
    from . import assist_satellite

    return bool(assist_satellite.config(dev).get("timer_mirror"))


class TimerMirror:
    """Laufende Timer aller Displays (Ursprung, Stand) und Weitergabe an die Spiegel-Displays."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        # timer_id → {origin, name, total, left, active, at}
        self.timers: dict[str, dict[str, Any]] = {}
        # Tag der Ablaufmeldung → Displays, die sie zeigen (Ursprung + Spiegel)
        self.ended: dict[str, set[str]] = {}
        # ab 3.2.8rc2: still zugestellte Ablaufmeldungen (niemand da) → Tag → Display → Daten bis Klingelende
        self.quiet: dict[str, dict[str, dict[str, Any]]] = {}

    @property
    def hub(self) -> Any:
        from .devices import get_hub

        return get_hub(self.hass)

    def origin_of(self, timer_id: str) -> str | None:
        t = self.timers.get(timer_id)
        return t["origin"] if t else None

    def targets(self, origin: str) -> list[str]:
        hub = self.hub
        return [d for d in hub.online if d != origin and _mirror_on(hub.devices.get(d) or {})]

    def _json(self, timer_id: str, t: dict[str, Any]) -> dict[str, Any]:
        left = t["left"] - int(monotonic() - t["at"]) if t["active"] else t["left"]
        return {"id": timer_id, "name": t["name"], "total": t["total"], "left": max(0, left), "active": t["active"]}

    @callback
    def update(self, origin: str, event: str, timer_id: str, name: str, total: int, left: int, active: bool,
               entity: str = "") -> bool:
        """Stand eines Timers vom Ursprung (event started|updated|cancelled|finished) an die Spiegel weitergeben.
        Bei finished: True, wenn mindestens ein Spiegel-Display klingelt, weil dort jemand da ist (ab 3.2.8rc5)."""
        from .devices import display_name

        if event in ("cancelled", "finished"):
            t = self.timers.pop(timer_id, None) or {"origin": origin, "name": name, "total": total, "left": 0,
                                                    "active": False, "at": monotonic()}
        else:
            t = self.timers.setdefault(timer_id, {"origin": origin})
            t.update({"origin": origin, "name": name, "total": max(0, int(total)), "left": max(0, int(left)),
                      "active": bool(active), "at": monotonic(), "entity": entity})
        targets = self.targets(origin)
        if not targets:
            return False
        msg = {"type": "voice_timer", "event": event, "timer": self._json(timer_id, t),
               "origin": display_name(self.hass, origin)}
        if t.get("entity"):
            msg["entity"] = t["entity"]  # ab 3.2.8b3: Timer-Liste des Ursprungs (Tippen auf den Timer, App 3.4.7b5)
        for d in targets:
            if send := self.hub.online.get(d):
                send(msg)
        if event == "finished":
            return self._end(origin, timer_id, t["name"], t["total"], targets)
        return False

    @callback
    def external(self, event: str, timer_id: str, source: str, item: Any, displays: list[str],
                 controls: list[str]) -> None:
        """ab 3.2.8rc4: Timer anderer Dienste (timer_sources.py) an die Displays, die die Quelle gewählt haben.

        Gleiches Format wie gespiegelte Timer; ``origin`` = Name der Quelle, ``controls`` = Tasten, die die Quelle kann
        (App ab 3.4.7rc3 blendet nur diese ein). Ablauf: Meldung + Klingeln nach den Timer-Einstellungen jedes Displays."""
        origin = SOURCE + source
        prev = self.timers.get(timer_id)
        old_targets = set(prev.get("targets") or []) if prev else set()
        if event in ("cancelled", "finished"):
            t = self.timers.pop(timer_id, None) or {"origin": origin, "name": item.name, "total": item.total, "left": 0,
                                                    "active": False, "at": monotonic()}
        else:
            t = self.timers.setdefault(timer_id, {"origin": origin})
            t.update({"origin": origin, "name": item.name, "total": max(0, int(item.total)),
                      "left": max(0, int(item.left)), "active": bool(item.active), "at": monotonic(),
                      "targets": list(displays), "controls": list(controls)})
        label = source_label(self.hass, source, str(t["name"]), int(t["total"]))
        # entity: Tippen auf die Aktivität öffnet die Quelle; ohne Herkunft zeigt die App die Dauer
        msg = {"type": "voice_timer", "event": event, "timer": {**self._json(timer_id, t), "controls": list(controls)},
               "origin": label, "entity": source}
        for d in displays:
            if send := self.hub.online.get(d):
                send(msg)
        for d in old_targets - set(displays):  # Quelle an diesem Display abgewählt
            if send := self.hub.online.get(d):
                send({**msg, "event": "cancelled"})
        if event == "finished":
            self._end(origin, timer_id, t["name"], t["total"], list(displays), label=label)

    def _end(self, origin: str, timer_id: str, name: str, total: int, targets: list[str], label: str = "") -> bool:
        """Ablaufmeldung an die Spiegel-Displays, jeweils nach deren Timer-Einstellungen.

        ab 3.2.8rc2: auch auf ihrem Lautsprecher (``speaker_timer``; ein gemeinsamer Lautsprecher klingelt nur einmal).
        Mit „Nur bei Anwesenheit klingeln“ (``timer_mirror_presence``, Standard an) und erkannter Abwesenheit
        (Anwesenheit des Displays) kommt die Meldung still; betritt jemand den Raum, solange es noch klingelt, klingelt
        es dort ab dann mit. Ohne Anwesenheitsmelder gilt die normale Einstellung. Der Ursprung klingelt, außer mit
        „Hier nur bei Anwesenheit klingeln“ (``origin_quiet``). Rückgabe: ein Display klingelt wegen Anwesenheit."""
        from . import timer_sounds
        from . import assist_satellite, voice_timer_end
        from .devices import display_name

        lang = (self.hass.config.language or "en").split("-")[0]
        ended = voice_timer_end.LABELS.get(lang, voice_timer_end.LABELS["en"])[3]
        title = f"{name} · {ended}" if name else f"Timer · {ended}"
        message = (label or display_name(self.hass, origin)) + (f" · {voice_timer_end._fmt(total)}" if total else "")
        tag = voice_timer_end.end_tag(timer_id)
        shown = set() if origin.startswith(SOURCE) else {origin}
        present_ring = False
        for d in targets:
            cfg = assist_satellite.config(self.hub.devices.get(d) or {})
            if not cfg.get("timer_end", True):
                continue
            shown.add(d)
            quiet = bool(cfg.get("timer_mirror_presence", True)) and self._absent(d)
            if quiet:
                until = timer_sounds_until(self.hass, cfg)
                self.quiet.setdefault(tag, {})[d] = {"until": until, "name": name, "timer_id": timer_id,
                                                     "total": total, "title": title, "message": message,
                                                     "origin": origin}
            self._ring(d, tag, name, timer_id, total, title, message, ring=not quiet, origin=origin)
            if not quiet and self._present(d) and timer_sounds.ring_at(cfg) != "none":
                present_ring = True
        self.ended[tag] = shown
        while len(self.ended) > 50:
            self.ended.pop(next(iter(self.ended)))
        while len(self.quiet) > 50:
            self.quiet.pop(next(iter(self.quiet)))
        return present_ring

    def _present(self, dev_id: str) -> bool:
        """Anwesenheit des Displays meldet ausdrücklich „jemand da“."""
        watch = getattr(self.hub, "presence", None)
        return watch is not None and watch.state.get(dev_id) is True

    def origin_quiet(self, dev_id: str, cfg: dict[str, Any], present_ring: bool) -> bool:
        """ab 3.2.8rc5: „Hier nur bei Anwesenheit klingeln“ – am Ursprung still, wenn dort niemand da ist UND ein anderes
        Display wegen Anwesenheit klingelt. Sonst (Rückfall) klingelt der Ursprung wie bisher."""
        return bool(cfg.get("timer_origin_presence")) and present_ring and self._absent(dev_id)

    def hold(self, dev_id: str, tag: str, cfg: dict[str, Any], name: str, timer_id: str, total: int, title: str,
             message: str) -> None:
        """Still gekommene Ablaufmeldung am Ursprung merken: betritt jemand den Raum, klingelt es dort nach."""
        self.quiet.setdefault(tag, {})[dev_id] = {"until": timer_sounds_until(self.hass, cfg), "name": name,
                                                  "timer_id": timer_id, "total": total, "title": title,
                                                  "message": message, "origin": ""}

    def _absent(self, dev_id: str) -> bool:
        """Anwesenheit des Displays sagt ausdrücklich „niemand da“ (ohne Melder/aus: nicht abwesend)."""
        watch = getattr(self.hub, "presence", None)
        return watch is not None and watch.state.get(dev_id) is False

    def _ring(self, d: str, tag: str, name: str, timer_id: str, total: int, title: str, message: str,
              ring: bool, origin: str = "") -> None:
        from . import assist_satellite, speaker, timer_sounds, voice_timer_end
        from .notifications import get_notifier

        dev = self.hub.devices.get(d) or {}
        cfg = assist_satellite.config(dev)
        lang = (self.hass.config.language or "en").split("-")[0]
        sound = str(cfg.get("timer_sound")) if ring and speaker.display_rings(self.hass, dev) else "off"
        data = voice_timer_end.end_data(name, timer_id, "", total, bool(cfg.get("timer_edge")), lang, sound,
                                        str(cfg.get("timer_ring")), timer_sounds.custom_url(cfg))
        data.pop("timer_entity", None)
        if ring and (secs := speaker.speaker_ring_seconds(self.hass, dev)):
            data["speaker_ring_s"] = secs
        self.hass.async_create_task(get_notifier(self.hass).async_send(d, message, title, data))
        if ring:
            # ab 3.2.8rc2: „Raum ansagen“ – der Lautsprecher sagt, wo der Timer lief
            room = room_of(self.hass, origin) if origin and cfg.get("timer_mirror_room", True) else ""
            self.hass.async_create_task(voice_timer_end.async_speaker_end(self.hass, self.hub, d, name, timer_id,
                                                                          total, local=False, room=room))

    @callback
    def arrived(self, dev_id: str) -> None:
        """Jemand ist am Display angekommen: still gekommene, noch klingelnde Ablaufmeldungen jetzt klingeln lassen."""
        from .notifications import get_notifier

        now = self.hass.loop.time()
        items = get_notifier(self.hass).items.get(dev_id, [])
        for tag, per in list(self.quiet.items()):
            q = per.pop(dev_id, None)
            if not per:
                self.quiet.pop(tag, None)
            if q is None or now >= q["until"] or not any(x.get("tag") == tag for x in items):
                continue  # ausgeklingelt oder schon bestätigt
            self._ring(dev_id, tag, q["name"], q["timer_id"], q["total"], q["title"], q["message"], ring=True,
                       origin=q.get("origin", ""))

    @callback
    def confirmed(self, tag: str, by: str) -> None:
        """Ablaufmeldung an einem Display bestätigt → auf allen anderen (inkl. lokaler Meldung am Ursprung) weg."""
        from .notifications import get_notifier

        shown = self.ended.pop(tag, None)
        if not shown:
            return
        notifier = get_notifier(self.hass)
        for d in shown - {by}:
            notifier.clear(d, tag)

    @callback
    def action(self, by: str, timer_id: str, action: str, duration: int | None) -> bool:
        """Taste an einem gespiegelten lokalen Timer → an die Ursprungs-App (True = weitergegeben)."""
        origin = self.origin_of(timer_id)
        if not timer_id.startswith(LOCAL) or origin is None or origin == by:
            return False
        if send := self.hub.online.get(origin):
            msg: dict[str, Any] = {"type": "timer_action", "id": timer_id, "action": action}
            if duration is not None:
                msg["duration"] = duration
            send(msg)
            return True
        return False

    @callback
    def sync(self, dev_id: str) -> None:
        """Display verbunden: laufende Timer der anderen Displays zustellen (wenn es spiegelt)."""
        from .devices import display_name

        hub = self.hub
        send = hub.online.get(dev_id)
        if send is None:
            return
        if not _mirror_on(hub.devices.get(dev_id) or {}):
            self._sync_sources(dev_id, send)
            return
        for timer_id, t in self.timers.items():
            if t["origin"].startswith(SOURCE):
                if dev_id in (t.get("targets") or []):  # ab 3.2.8rc4: Timer anderer Dienste, unabhängig von „spiegeln“
                    send({"type": "voice_timer", "event": "updated",
                          "timer": {**self._json(timer_id, t), "controls": t.get("controls") or []},
                          "origin": source_label(self.hass, t["origin"][len(SOURCE):])})
                continue
            if t["origin"] != dev_id:
                msg = {"type": "voice_timer", "event": "updated", "timer": self._json(timer_id, t),
                       "origin": display_name(self.hass, t["origin"])}
                if t.get("entity"):
                    msg["entity"] = t["entity"]
                send(msg)


    def _sync_sources(self, dev_id: str, send: Any) -> None:
        for timer_id, t in self.timers.items():
            if t["origin"].startswith(SOURCE) and dev_id in (t.get("targets") or []):
                send({"type": "voice_timer", "event": "updated",
                      "timer": {**self._json(timer_id, t), "controls": t.get("controls") or []},
                      "origin": source_label(self.hass, t["origin"][len(SOURCE):])})


def source_label(hass: HomeAssistant, entity_id: str, name: str = "", total: int = 0) -> str:
    """ab 3.2.8rc4: Herkunft eines Timers anderer Dienste als Untertitel: Bereich der Entität (bzw. ihres Geräts),
    sonst Gerätename bzw. Entitätsname, wenn er nicht nur den Timernamen wiederholt. Bleibt nichts übrig, zeigt die App
    die Dauer; ohne Dauer (reine Endzeit) der Name der Integration (z. B. „Home Connect“)."""
    from homeassistant.helpers import area_registry as ar
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er

    entry = er.async_get(hass).async_get(entity_id)
    dev = dr.async_get(hass).async_get(entry.device_id) if entry and entry.device_id else None
    area_id = (entry.area_id if entry else None) or (dev.area_id if dev else None)
    if area_id and (area := ar.async_get(hass).async_get_area(area_id)):
        return area.name
    same = name.strip().casefold()
    st = hass.states.get(entity_id)
    for cand in ((dev.name_by_user or dev.name) if dev else None, st.attributes.get("friendly_name") if st else None):
        if cand and str(cand).strip().casefold() != same:
            return str(cand)
    if total > 0:
        return ""
    platform = entry.platform if entry else entity_id.split(".", 1)[0]
    return platform.replace("_", " ").title()


def room_of(hass: HomeAssistant, dev_id: str) -> str:
    """Raum des Displays (Bereich im Geräteregister), sonst sein Name – für die Ansage „Der Timer … in der Küche …“."""
    from homeassistant.helpers import area_registry as ar
    from homeassistant.helpers import device_registry as dr

    from .const import DOMAIN
    from .devices import display_name

    if dev_id.startswith(SOURCE):
        return source_label(hass, dev_id[len(SOURCE):])
    device = dr.async_get(hass).async_get_device(identifiers={(DOMAIN, dev_id)})
    if device is not None and device.area_id and (area := ar.async_get(hass).async_get_area(device.area_id)):
        return area.name
    return display_name(hass, dev_id)


def timer_sounds_until(hass: HomeAssistant, cfg: dict[str, Any]) -> float:
    """Bis wann es am Display klingeln würde (Klingeldauer; kurz = etwa 10 s)."""
    from . import timer_sounds

    return hass.loop.time() + float(timer_sounds.ring_seconds(str(cfg.get("timer_ring"))) or 10)


def get_mirror(hass: HomeAssistant) -> TimerMirror:
    if DATA not in hass.data:
        hass.data[DATA] = TimerMirror(hass)
    return hass.data[DATA]
