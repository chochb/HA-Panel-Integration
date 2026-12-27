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
               entity: str = "") -> None:
        """Stand eines Timers vom Ursprung (event started|updated|cancelled|finished) an die Spiegel weitergeben."""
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
            return
        msg = {"type": "voice_timer", "event": event, "timer": self._json(timer_id, t),
               "origin": display_name(self.hass, origin)}
        if t.get("entity"):
            msg["entity"] = t["entity"]  # ab 3.2.8b3: Timer-Liste des Ursprungs (Tippen auf den Timer, App 3.4.7b5)
        for d in targets:
            if send := self.hub.online.get(d):
                send(msg)
        if event == "finished":
            self._end(origin, timer_id, t["name"], t["total"], targets)

    def _end(self, origin: str, timer_id: str, name: str, total: int, targets: list[str]) -> None:
        """Ablaufmeldung an die Spiegel-Displays, jeweils nach deren Timer-Einstellungen."""
        from . import assist_satellite, voice_timer_end
        from .devices import display_name
        from .notifications import get_notifier

        notifier = get_notifier(self.hass)
        lang = (self.hass.config.language or "en").split("-")[0]
        ended = voice_timer_end.LABELS.get(lang, voice_timer_end.LABELS["en"])[3]
        title = f"{name} · {ended}" if name else f"Timer · {ended}"
        message = display_name(self.hass, origin) + (f" · {voice_timer_end._fmt(total)}" if total else "")
        tag = voice_timer_end.end_tag(timer_id)
        shown = {origin}
        for d in targets:
            cfg = assist_satellite.config(self.hub.devices.get(d) or {})
            if not cfg.get("timer_end", True):
                continue
            shown.add(d)
            data = voice_timer_end.end_data(name, timer_id, "", total, bool(cfg.get("timer_edge")), lang,
                                            str(cfg.get("timer_sound")), str(cfg.get("timer_ring")))
            data.pop("timer_entity", None)
            self.hass.async_create_task(notifier.async_send(d, message, title, data))
        self.ended[tag] = shown
        while len(self.ended) > 50:
            self.ended.pop(next(iter(self.ended)))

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
        if send is None or not _mirror_on(hub.devices.get(dev_id) or {}):
            return
        for timer_id, t in self.timers.items():
            if t["origin"] != dev_id:
                msg = {"type": "voice_timer", "event": "updated", "timer": self._json(timer_id, t),
                       "origin": display_name(self.hass, t["origin"])}
                if t.get("entity"):
                    msg["entity"] = t["entity"]
                send(msg)


def get_mirror(hass: HomeAssistant) -> TimerMirror:
    if DATA not in hass.data:
        hass.data[DATA] = TimerMirror(hass)
    return hass.data[DATA]
