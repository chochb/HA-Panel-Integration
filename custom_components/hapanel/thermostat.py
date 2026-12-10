"""Thermostat auf dem Display (ab 0.45.0, HP-083).

Das Display regelt selbst: es liest einen Bluetooth-Sensor (BTHome oder SwitchBot) direkt über die BLE-Werbung und
schaltet ein Relais nach Zeitplan und Voreinstellungen. HA konfiguriert und zeigt an (climate.py); ohne HA regelt das
Display weiter. Konfiguration je Display in devices[dev_id]["thermostat"]:

- enabled, relay (0-basiert), sensor (Entitäts-ID in HA), mac/kind (aus dem Gerät des Sensors), hysteresis, temp_offset
- presets {comfort, eco, sleep, away} in °C, default (Voreinstellung außerhalb der Zeitplan-Blöcke)
- schedule_source "own" (Zeitplan in der Integration) oder "helper" (Zeitplan-Helfer, nur lesen), helper
- schedule {mon..sun: [[von, bis, preset], …]} – bei „helper“ aus dem Helfer abgeleitet
- offline_front: Thermostat bei fehlender HA-Verbindung im Vordergrund

Das Display bekommt alles als Auftrag „set_thermostat_config“ (beim Verbinden und nach jeder Änderung) und meldet
seinen Zustand in hw["thermo"] (mode, preset, target, current, humidity, action, source, age).
"""

from __future__ import annotations

import logging
import re
from typing import Any

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event
from .ha_compat import device_area_id, device_entry_ids

_LOGGER = logging.getLogger(__name__)

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
HELPER_DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
PRESETS = ("comfort", "eco", "sleep")
# ab 0.47.0: Abwesend mit eigener Temperatur; gilt bis zur Aufhebung, nicht in Zeitplan-Blöcken (App ab 1.97)
AWAY = "away"
TEMPS = (*PRESETS, AWAY)
DEFAULTS: dict[str, Any] = {
    "enabled": False,
    "relay": 0,
    "sensor": "",
    "mac": "",
    "kind": "",
    "hysteresis": 0.3,
    # ab 2.4.6b1 (#34): Korrektur des Sensorwerts in °C, wird am Display angewendet (App ab 2.53b1)
    "temp_offset": 0.0,
    "presets": {"comfort": 22.0, "eco": 19.0, "sleep": 18.0, "away": 16.0},
    "default": "sleep",
    "schedule_source": "own",
    "helper": "",
    "schedule": {d: [] for d in DAYS},
    "offline_front": True,
    "min_temp": 5.0,
    "max_temp": 30.0,
}
_TIME = re.compile(r"^([01]\d|2[0-4]):([0-5]\d)$")


def config(dev: dict[str, Any]) -> dict[str, Any]:
    """Gespeicherte Konfiguration mit Vorgaben ergänzt."""
    cfg = {**DEFAULTS, **(dev.get("thermostat") or {})}
    cfg["presets"] = {**DEFAULTS["presets"], **(cfg.get("presets") or {})}
    cfg["schedule"] = {d: list((cfg.get("schedule") or {}).get(d) or []) for d in DAYS}
    return cfg


def clean_schedule(raw: Any) -> dict[str, list[list[str]]]:
    """Zeitplan prüfen: je Tag Blöcke [von, bis, preset], HH:MM, von < bis, sortiert, ohne Überlappung."""
    out: dict[str, list[list[str]]] = {}
    raw = raw if isinstance(raw, dict) else {}
    for d in DAYS:
        blocks = []
        for b in raw.get(d) or []:
            if not isinstance(b, (list, tuple)) or len(b) < 3:
                raise ValueError(f"{d}: block {b!r}")
            start, end, preset = str(b[0])[:5], str(b[1])[:5], str(b[2])
            if not _TIME.match(start) or not _TIME.match(end) or start >= end or preset not in PRESETS:
                raise ValueError(f"{d}: block {b!r}")
            blocks.append([start, end, preset])
        blocks.sort()
        for a, b in zip(blocks, blocks[1:]):
            if b[0] < a[1]:
                raise ValueError(f"{d}: overlap {a!r} {b!r}")
        out[d] = blocks
    return out


def helper_schedule(hass: HomeAssistant, entity_id: str, fallback: str = "comfort") -> dict[str, list[list[str]]] | None:
    """Zeitplan aus einem Zeitplan-Helfer (schedule.*): Blöcke mit data.preset (sonst fallback)."""
    comp = (hass.data.get("entity_components") or {}).get("schedule")
    ent = comp.get_entity(entity_id) if comp else None
    cfg = getattr(ent, "_config", None) if ent else None
    if not isinstance(cfg, dict):
        return None
    out: dict[str, list[list[str]]] = {}
    for d, hd in zip(DAYS, HELPER_DAYS):
        blocks = []
        for b in cfg.get(hd) or []:
            start, end = b.get("from"), b.get("to")
            fmt = lambda t: "24:00" if str(t).startswith("23:59:59") else str(t)[:5]  # noqa: E731
            preset = str((b.get("data") or {}).get("preset") or fallback)
            blocks.append([fmt(start), fmt(end), preset if preset in PRESETS else fallback])
        out[d] = sorted(blocks)
    return out


DISPLAY_SENSOR = "display"


def sensor_source(hass: HomeAssistant, entity_id: str) -> tuple[str, str]:
    """(MAC, Art) des Bluetooth-Geräts hinter einem Sensor: bthome/switchbot, sonst ("", "").
    ab 0.46.2: „display“ = eingebauter Temperatursensor des Displays (App ab 1.95)."""
    if entity_id == DISPLAY_SENSOR:
        return "", DISPLAY_SENSOR
    ent = er.async_get(hass).async_get(entity_id) if entity_id else None
    if ent is None or ent.platform not in ("bthome", "switchbot") or not ent.device_id:
        return "", ""
    device = dr.async_get(hass).async_get(ent.device_id)
    mac = ""
    for kind, value in (device.connections if device else set()):
        if kind == dr.CONNECTION_BLUETOOTH:
            mac = value
    if not mac:
        for entry_id in device_entry_ids(device):
            entry = hass.config_entries.async_get_entry(entry_id)
            if entry and entry.domain == ent.platform:
                mac = str(entry.data.get("address") or entry.unique_id or "")
    mac = mac.replace("-", "").replace(":", "").upper()
    if len(mac) != 12:
        return "", ""
    return ":".join(mac[i:i + 2] for i in range(0, 12, 2)), ent.platform


def candidates(hass: HomeAssistant) -> list[dict[str, str]]:
    """Temperatursensoren von BTHome-/SwitchBot-Geräten, die das Display direkt lesen kann."""
    from homeassistant.helpers import area_registry as ar, device_registry as dr

    out = []
    devs, areas = dr.async_get(hass), ar.async_get(hass)
    for ent in er.async_get(hass).entities.values():
        if ent.domain != "sensor" or ent.platform not in ("bthome", "switchbot") or ent.disabled_by:
            continue
        st = hass.states.get(ent.entity_id)
        if (ent.device_class or ent.original_device_class) != "temperature" and (
                not st or st.attributes.get("device_class") != "temperature"):
            continue
        mac, kind = sensor_source(hass, ent.entity_id)
        if mac:
            name = st.attributes.get("friendly_name") if st else None
            device = devs.async_get(ent.device_id) if ent.device_id else None
            area_id = ent.area_id or device_area_id(hass, device)
            area = areas.async_get_area(area_id) if area_id else None
            # ab 0.46.1: Bereich, Gerät, Messwert für die Suche in der Seitenleiste (wie die Auswahl in HA)
            out.append({"entity_id": ent.entity_id, "name": str(name or ent.entity_id), "mac": mac, "kind": kind,
                        "entity_name": ent.name or ent.original_name or "",
                        "device": (device.name_by_user or device.name) if device else "",
                        "area": area.name if area else "",
                        "state": f"{st.state} {st.attributes.get('unit_of_measurement', '')}".strip() if st else ""})
    return sorted(out, key=lambda c: c["name"].lower())


def payload(hass: HomeAssistant, dev_id: str, dev: dict[str, Any]) -> dict[str, Any]:
    """Auftrag „set_thermostat_config“ fürs Display (Zeitplan vom Helfer aufgelöst, Klima-Entität mitgeschickt)."""
    cfg = config(dev)
    if cfg["schedule_source"] == "helper" and cfg["helper"]:
        sched = helper_schedule(hass, cfg["helper"])
        if sched is not None:
            cfg["schedule"] = sched
    from .const import DOMAIN

    cfg["entity_id"] = er.async_get(hass).async_get_entity_id("climate", DOMAIN, f"{dev_id}_thermostat") or ""
    return {"type": "set_thermostat_config", "config": cfg}


class HelperWatch:
    """Zeitplan-Helfer beobachten und geänderte Pläne an die Displays geben."""

    def __init__(self, hass: HomeAssistant, hub) -> None:
        self.hass = hass
        self.hub = hub
        self._unsub = None
        self._watched: tuple[str, ...] = ()
        self._last: dict[str, Any] = {}

    @callback
    def sync(self, *_args: Any) -> None:
        helpers = tuple(sorted({config(d)["helper"] for d in self.hub.devices.values()
                                if config(d)["enabled"] and config(d)["schedule_source"] == "helper" and config(d)["helper"]}))
        if helpers == self._watched:
            return
        if self._unsub:
            self._unsub()
            self._unsub = None
        self._watched = helpers
        if helpers:
            self._unsub = async_track_state_change_event(self.hass, list(helpers), self._changed)

    @callback
    def _changed(self, event: Event) -> None:
        eid = event.data["entity_id"]
        sched = helper_schedule(self.hass, eid)
        if sched is None or self._last.get(eid) == sched:
            return
        self._last[eid] = sched
        for dev_id, dev in self.hub.devices.items():
            cfg = config(dev)
            if cfg["schedule_source"] == "helper" and cfg["helper"] == eid:
                self.hub.push_thermostat(dev_id)

    @callback
    def stop(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None
