"""Ablaufprotokoll (ab 2.4.7b8, HP-127): wer oder was hat Bildschirm, Schoner oder Thermostat ausgelöst.

Die App meldet jede Änderung mit Auslöser („hapanel/device/trace“, ab App 2.54b10): Bildschirm an/aus, Schoner an/aus,
Thermostat (Heizung ein/aus, Sollwert/Modus geändert). Die Integration
- feuert das Ereignis ``hapanel_trace``; das Logbuch zeigt es als Zeile an der Entität (logbook.py),
- hängt bei Auslöser „ha“ den Kontext des Dienstaufrufs an (Benutzer bzw. Automation/Skript, wie bei HA-eigenen Einträgen),
- hält je Display die letzten [MAX] Einträge für die Seitenleiste (System › Diagnose › Verlauf).
Echte HA-Traces gibt es nur für Automationen und Skripte; das hier ist das Gegenstück für das Display selbst.
"""

from __future__ import annotations

import time
from collections import deque
from typing import Any

from homeassistant.core import Context, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN

EVENT = "hapanel_trace"
MAX = 50
CTX_TTL = 20.0  # s: so lange gilt ein Dienstaufruf als Auslöser der nächsten Meldung derselben Art
CAUSE_CTX_TTL = 600.0  # s: Zustandsänderung eines Anwesenheitsmelders gilt so lange als Ursache (ab 3.0.0rc6)
STATE_CTX_TTL = 4.0  # s: so lange schreibt die Entität ihren Zustand mit dem Kontext der Meldung (HA nimmt ihn bis 5 s)
# Art -> (Plattform, Schlüssel der Entität)
KINDS: dict[str, tuple[str, str]] = {"screen": ("light", "screen"), "saver": ("switch", "saver"), "thermostat": ("climate", "thermostat")}
CAUSES = ("touch", "proximity", "gesture", "key", "presence", "motion", "notification", "voice", "ha", "timer",
          "schedule", "sensor", "display", "boot", "app")
STATES = ("on", "off", "heating", "idle", "set")
PANEL_TTL = 20.0  # s: so lange gilt eine Änderung über die Seitenleiste als Auslöser der nächsten Einstellungsmeldung


class Tracer:
    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.log: dict[str, deque[dict[str, Any]]] = {}
        self._ctx: dict[tuple[str, str], tuple[float, Context]] = {}
        # ab 3.0.0rc6: Kontext der Melder-Änderung, die die Anwesenheit umgeschaltet hat („Was ist passiert“ nennt den Melder)
        self._cause_ctx: dict[tuple[str, str], tuple[float, Context]] = {}
        # ab 3.0.0b3: Kontext der letzten Meldung je Art – die Entität schreibt ihren neuen Zustand damit, so nennt die
        # Aktivität in HA („Was ist passiert“) das Ereignis hapanel_trace als Ursache (logbook.py beschreibt es)
        self._state_ctx: dict[tuple[str, str], tuple[float, Context]] = {}
        # ab 3.0.0b5: Einstellung über die Seitenleiste (ohne Dienstaufruf) – Benutzer für die folgende Meldung
        self._panel: dict[str, tuple[float, Context]] = {}

    @callback
    def note(self, dev_id: str, kind: str, context: Context | None) -> None:
        """Dienstaufruf an einer Entität des Displays: Kontext für die folgende Meldung merken."""
        if context is not None and kind in KINDS:
            self._ctx[(dev_id, kind)] = (time.monotonic(), context)

    @callback
    def note_cause(self, dev_id: str, cause: str, context: Context | None) -> None:
        """Zustandsänderung (z. B. Anwesenheitsmelder) hat eine Ursache am Display ausgelöst: Kontext merken."""
        if context is not None:
            self._cause_ctx[(dev_id, cause)] = (time.monotonic(), context)

    def _cause_context(self, dev_id: str, cause: str) -> Context | None:
        hit = self._cause_ctx.get((dev_id, cause))
        if hit is None or time.monotonic() - hit[0] > CAUSE_CTX_TTL:
            return None
        return hit[1]

    def _context(self, dev_id: str, kind: str) -> Context | None:
        hit = self._ctx.pop((dev_id, kind), None)
        if hit is None or time.monotonic() - hit[0] > CTX_TTL:
            return None
        return hit[1]

    @callback
    def add(self, dev_id: str, ev: dict[str, Any]) -> dict[str, Any] | None:
        kind = str(ev.get("kind") or "")
        if kind not in KINDS:
            return None
        state = str(ev.get("state") or "")
        if state not in STATES:
            return None
        cause = str(ev.get("cause") or "app")
        if cause not in CAUSES:
            cause = "app"
        platform, key = KINDS[kind]
        entity_id = er.async_get(self.hass).async_get_entity_id(platform, DOMAIN, f"{dev_id}_{key}")
        ctx = self._context(dev_id, kind) if cause == "ha" else None
        ha_ctx = ctx
        if cause == "presence":
            # Kontext des Melders: HA nennt dann „durch Zustandsänderung von <Melder>“
            ctx = self._cause_context(dev_id, cause)
        entry: dict[str, Any] = {
            "t": float(ev.get("t") or time.time() * 1000) / 1000.0,
            "kind": kind, "state": state, "cause": cause,
            "why": str(ev.get("why") or "")[:80], "detail": str(ev.get("detail") or "")[:80],
            "entity_id": entity_id, "device_id": dev_id,
        }
        if ha_ctx is not None:
            # Benutzer bzw. Automation/Skript (parent_id); Namen löst die Seitenleiste auf, das Logbuch selbst
            if ctx.user_id:
                entry["user_id"] = ctx.user_id
            if ctx.parent_id:
                entry["parent_id"] = ctx.parent_id
        self.log.setdefault(dev_id, deque(maxlen=MAX)).append(entry)
        if ctx is None:
            # Auslöser am Display: eigener Kontext, dessen erstes Ereignis diese Meldung ist
            ctx = Context()
        if ha_ctx is None:
            self._state_ctx[(dev_id, kind)] = (time.monotonic(), ctx)
        self.hass.bus.async_fire(EVENT, _event_data(entry), context=ctx)
        return entry

    @callback
    def note_panel(self, dev_id: str, context: Context | None) -> None:
        """Einstellung über die Seitenleiste gesetzt: die nächste Einstellungsänderung kommt von dort, nicht vom Display."""
        if context is not None:
            self._panel[dev_id] = (time.monotonic(), context)

    @callback
    def setting(self, dev_id: str, entity_id: str, old: str, new: str) -> Context:
        """Einstellungs-Entität hat sich ohne Dienstaufruf geändert (ab 3.0.0b5): am Display oder über die Seitenleiste.

        Liefert den Kontext, mit dem die Entität ihren Zustand schreibt („Was ist passiert“ nennt dann diese Zeile).
        """
        hit = self._panel.get(dev_id)
        panel = hit[1] if hit is not None and time.monotonic() - hit[0] <= PANEL_TTL else None
        entry: dict[str, Any] = {
            "t": time.time(), "kind": "setting", "state": "set", "cause": "ha" if panel else "display",
            "why": "", "detail": f"{old} → {new}"[:80], "entity_id": entity_id, "device_id": dev_id,
        }
        if panel is not None and panel.user_id:
            entry["user_id"] = panel.user_id
        self.log.setdefault(dev_id, deque(maxlen=MAX)).append(entry)
        ctx = Context(user_id=panel.user_id) if panel is not None else Context()
        self.hass.bus.async_fire(EVENT, _event_data(entry), context=ctx)
        return ctx

    def state_context(self, dev_id: str, kind: str) -> Context | None:
        """Kontext für den Zustand, den die Entität gleich schreibt (nur kurz nach der Meldung)."""
        hit = self._state_ctx.get((dev_id, kind))
        if hit is None or time.monotonic() - hit[0] > STATE_CTX_TTL:
            self._state_ctx.pop((dev_id, kind), None)
            return None
        return hit[1]

    def entries(self, dev_id: str) -> list[dict[str, Any]]:
        return list(reversed(self.log.get(dev_id) or ()))


def get(hass: HomeAssistant) -> Tracer:
    data = hass.data.setdefault(DOMAIN, {})
    tracer = data.get("trace")
    if not isinstance(tracer, Tracer):
        tracer = data["trace"] = Tracer(hass)
    return tracer


def _event_data(entry: dict[str, Any]) -> dict[str, Any]:
    """Ereignisdaten ohne „entity_id“ (ab 3.0.0rc6): sonst steht die Meldung als eigene Zeile in der Aktivität der
    Entität, und HA zeigt dort „kein Grund festgehalten“. So erscheint sie nur als Ursache der Zustandsänderung."""
    data = {k: v for k, v in entry.items() if k not in ("t", "entity_id")}
    if entry.get("entity_id"):
        data["entity"] = entry["entity_id"]
    return data
