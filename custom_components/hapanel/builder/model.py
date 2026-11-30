"""House model for the dashboard builder: which rooms exist, which entities belong where and in which order.

Input is a plain snapshot (built by builder_ha.snapshot from the registries and states):

    {
      "lang": "de",
      "floors": [{"floor_id", "name", "icon", "level"}],            # in HA's order
      "areas": [{"area_id", "name", "icon", "floor_id"}],            # in HA's order
      "devices": {device_id: {"name", "area_id"}},
      "entities": [{"entity_id", "device_id", "area_id", "platform", "name", "hidden", "disabled", "category",
                    "device_class", "main"}],                          # registry entries; main: the device's main entity
      "states": {entity_id: {"state": str, "attributes": {...}}},
      "resources": ["mushroom", "bubble", "berlin_transport"],         # custom cards installed
    }
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# Order of groups in a room (HausPanel: heating, lights, sockets, the rest)
GROUPS = ("climate", "light", "switch", "cover", "media", "security", "other", "scene")

# domain -> group; None = not shown as a tile
DOMAIN_GROUP: dict[str, str] = {
    "climate": "climate", "water_heater": "climate", "humidifier": "climate",
    "light": "light",
    "switch": "switch", "input_boolean": "switch",
    "cover": "cover", "valve": "other",
    "media_player": "media",
    "lock": "security", "alarm_control_panel": "security", "camera": "security",
    "fan": "other", "vacuum": "other", "lawn_mower": "other",
    "scene": "scene",
}
SECURITY_BINARY = ("window", "door", "garage_door", "opening", "smoke", "moisture", "gas", "carbon_monoxide", "safety")
OPENING_CLASSES = ("window", "door", "garage_door", "opening")
WINDOW_CLASSES = ("window", "opening")
READING_CLASSES = ("temperature", "humidity", "carbon_dioxide")
TRANSPORT_PLATFORMS = ("berlin_transport", "hafas", "db_infoscreen", "deutschebahn", "rmvtransport", "mvglive", "vasttrafik",
                       "wiener_linien", "nmbs", "ns", "transport_nsw", "gtfs", "gtfs2")
OUTDOOR_WORDS = ("garten", "garden", "terrasse", "terrace", "balkon", "balcony", "hof", "yard", "outdoor", "außen", "aussen",
                 "draußen", "draussen", "einfahrt", "driveway", "carport", "garage", "pool", "patio", "veranda")

OWN_PLATFORMS = ("hapanel",)  # the displays' own entities (screen, relays …) are not room devices; their thermostat is
MAX_SOCKETS = 6  # a device with power measurement and up to 6 switches counts as socket (strip); more: a server or similar

# HausPanel thresholds for "time to air"
CO2_LIMIT = 1400.0
HUMIDITY_LIMIT = 70.0


@dataclass
class Room:
    area_id: str
    name: str
    icon: str | None
    floor_id: str | None
    groups: dict[str, list[str]] = field(default_factory=dict)  # group -> entity_ids in display order
    readings: dict[str, str] = field(default_factory=dict)      # temperature/humidity/carbon_dioxide -> entity_id
    windows: list[str] = field(default_factory=list)            # binary_sensor window/opening
    climates: list[str] = field(default_factory=list)
    air: list[str] = field(default_factory=list)                # co2/humidity sensors for "time to air"

    @property
    def empty(self) -> bool:
        return not any(self.groups.values())

    @property
    def can_ventilate(self) -> bool:
        return bool(self.air)

    @property
    def can_window_heating(self) -> bool:
        return bool(self.windows and self.climates)


@dataclass
class Floor:
    floor_id: str | None
    name: str
    icon: str | None
    rooms: list[Room] = field(default_factory=list)


@dataclass
class House:
    floors: list[Floor]
    rooms: dict[str, Room]
    lang: str
    persons: list[str]
    weather: str | None
    scenes: list[str]          # scenes without area
    transport: list[str]
    transport_platform: str | None
    resources: set[str]
    lights: list[str]          # all shown lights (status counter)
    openings: list[str]        # doors/windows (status counter, security)
    locks: list[str]
    alarms: list[str]
    cameras: list[str]
    hazards: list[str]         # smoke, moisture, gas
    batteries: list[str]       # battery sensors (maintenance)


def _num(v: Any) -> float | None:
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _is_outdoor(name: str) -> bool:
    n = name.lower()
    return any(w in n for w in OUTDOOR_WORDS)


def _hidden_by_settings(e: dict[str, Any], name: str, settings: dict[str, Any]) -> bool:
    if e["entity_id"] in settings["hidden_entities"] or e.get("platform") in settings["hidden_platforms"]:
        return True
    text = f"{e['entity_id']} {name}".lower()
    return any(t in text for t in settings["hidden_text"])


def entity_name(snap: dict[str, Any], e: dict[str, Any]) -> str:
    st = snap["states"].get(e["entity_id"]) or {}
    return str((st.get("attributes") or {}).get("friendly_name") or e.get("name") or e["entity_id"])


def _sort_key(snap: dict[str, Any], eid: str) -> tuple:
    st = snap["states"].get(eid) or {}
    return (str((st.get("attributes") or {}).get("friendly_name") or eid).lower(), eid)


def build(snap: dict[str, Any], settings: dict[str, Any]) -> House:
    """Snapshot + settings -> House."""
    states = snap["states"]
    devices = snap.get("devices") or {}
    areas = {a["area_id"]: a for a in snap.get("areas") or []}
    rooms: dict[str, Room] = {}
    for a in snap.get("areas") or []:
        if a["area_id"] in settings["hidden_areas"] or (a.get("floor_id") and a["floor_id"] in settings["hidden_floors"]):
            continue
        rooms[a["area_id"]] = Room(a["area_id"], a["name"], a.get("icon"), a.get("floor_id"))

    persons: list[str] = []
    weather: str | None = None
    scenes: list[str] = []
    transport: list[str] = []
    transport_platform: str | None = None
    lights: list[str] = []
    openings: list[str] = []
    locks: list[str] = []
    alarms: list[str] = []
    cameras: list[str] = []
    hazards: list[str] = []
    batteries: list[str] = []

    # switches: only sockets and main switches of a device (not the settings switches of a TV or a server)
    power_devices: set[str] = set()
    switch_count: dict[str, int] = {}
    for e in snap.get("entities") or []:
        if e.get("disabled") or e.get("hidden") or e.get("category") or not e.get("device_id"):
            continue
        dom = e["entity_id"].split(".", 1)[0]
        if dom == "sensor" and e.get("device_class") in ("power", "energy"):
            power_devices.add(e["device_id"])
        elif dom == "switch":
            switch_count[e["device_id"]] = switch_count.get(e["device_id"], 0) + 1

    for e in sorted(snap.get("entities") or [], key=lambda x: _sort_key(snap, x["entity_id"])):
        eid = e["entity_id"]
        if e.get("disabled") or eid not in states:
            continue
        domain = eid.split(".", 1)[0]
        dc = e.get("device_class") or (states[eid].get("attributes") or {}).get("device_class")
        # battery sensors count for maintenance even when they are diagnostic entities
        if dc == "battery" and domain in ("sensor", "binary_sensor"):
            batteries.append(eid)
        if e.get("hidden") or e.get("category"):
            continue
        name = entity_name(snap, e)
        if _hidden_by_settings(e, name, settings):
            continue
        if e.get("platform") in TRANSPORT_PLATFORMS and domain == "sensor":
            transport.append(eid)
            transport_platform = transport_platform or e["platform"]
            continue
        if domain == "person":
            persons.append(eid)
            continue
        if domain == "weather":
            weather = weather or eid
            continue
        area_id = e.get("area_id") or (devices.get(e.get("device_id") or "") or {}).get("area_id")
        room = rooms.get(area_id or "")
        if area_id and area_id in areas and room is None:
            continue  # area hidden
        if domain == "scene" and room is None:
            scenes.append(eid)
            continue
        if domain == "sensor":
            if room is not None and dc in READING_CLASSES:
                room.readings.setdefault(dc, eid)
                if dc in ("carbon_dioxide", "humidity"):
                    room.air.append(eid)
            continue
        if domain == "binary_sensor":
            if dc in OPENING_CLASSES:
                openings.append(eid)
                if room is not None and dc in WINDOW_CLASSES:
                    room.windows.append(eid)
            if dc in SECURITY_BINARY and dc not in OPENING_CLASSES:
                hazards.append(eid)
            if room is not None and dc in SECURITY_BINARY:
                room.groups.setdefault("security", []).append(eid)
            continue
        group = DOMAIN_GROUP.get(domain)
        if group is None or (e.get("platform") in OWN_PLATFORMS and domain != "climate"):
            continue
        dev = e.get("device_id")
        n = switch_count.get(dev or "", 0)
        if domain == "switch" and dev and not (dc == "outlet" or e.get("main", True) or n <= 1
                                               or (dev in power_devices and n <= MAX_SOCKETS)):
            continue
        if domain == "light":
            lights.append(eid)
        elif domain == "lock":
            locks.append(eid)
        elif domain == "alarm_control_panel":
            alarms.append(eid)
        elif domain == "camera":
            cameras.append(eid)
        if domain == "climate" and room is not None:
            room.climates.append(eid)
        if room is not None:
            room.groups.setdefault(group, []).append(eid)

    # floors in HA's order, then rooms without floor ("Outdoor" by name, else "More rooms")
    floors: list[Floor] = []
    for f in snap.get("floors") or []:
        if f["floor_id"] in settings["hidden_floors"]:
            continue
        fl = Floor(f["floor_id"], f["name"], f.get("icon"), [r for r in rooms.values() if r.floor_id == f["floor_id"] and not r.empty])
        if fl.rooms:
            floors.append(fl)
    known = {f["floor_id"] for f in snap.get("floors") or []}
    loose = [r for r in rooms.values() if r.floor_id not in known and not r.empty]
    inside = [r for r in loose if not _is_outdoor(r.name)]
    outside = [r for r in loose if _is_outdoor(r.name)]
    de = (snap.get("lang") or "en").startswith("de")
    if inside:
        floors.append(Floor(None, ("Räume" if de else "Rooms") if not floors else ("Weitere Räume" if de else "More rooms"), "mdi:home", inside))
    if outside:
        floors.append(Floor("_outdoor", "Draußen" if de else "Outdoor", "mdi:tree", outside))

    shown = {r.area_id: r for f in floors for r in f.rooms}
    return House(floors, shown, snap.get("lang") or "en", persons, weather, scenes, transport, transport_platform,
                 set(snap.get("resources") or []), lights, openings, locks, alarms, cameras, hazards, batteries)


# --- rules for the derived entities (also used by builder_entities) ---

def ventilate(states: dict[str, Any], air: list[str], windows: list[str]) -> bool:
    """Time to air: CO2 >= 1400 ppm or humidity >= 70 %, unless a window is already open."""
    if any((states.get(w) or {}).get("state") == "on" for w in windows):
        return False
    for eid in air:
        st = states.get(eid) or {}
        v = _num(st.get("state"))
        if v is None:
            continue
        dc = (st.get("attributes") or {}).get("device_class")
        if (dc == "carbon_dioxide" and v >= CO2_LIMIT) or (dc == "humidity" and v >= HUMIDITY_LIMIT):
            return True
    return False


def window_heating(states: dict[str, Any], windows: list[str], climates: list[str]) -> bool:
    """A window is open while the room's heating runs."""
    if not any((states.get(w) or {}).get("state") == "on" for w in windows):
        return False
    for c in climates:
        st = states.get(c) or {}
        action = (st.get("attributes") or {}).get("hvac_action")
        if action == "heating" or (action is None and st.get("state") in ("heat", "heat_cool", "auto")):
            return True
    return False


def battery_low(state: dict[str, Any] | None) -> bool:
    if not state:
        return False
    if state.get("state") == "on" and (state.get("attributes") or {}).get("device_class") == "battery":
        return True  # binary_sensor battery: on = low
    v = _num(state.get("state"))
    return v is not None and v <= 20


# --- entity ids of the derived entities (builder_entities creates them with exactly these ids) ---

LIGHTS_ON = "sensor.hapanel_lights_on"
OPEN_COUNT = "sensor.hapanel_open"
MAINTENANCE = "sensor.hapanel_maintenance"


def ventilate_id(area_id: str) -> str:
    return f"binary_sensor.hapanel_{area_id}_ventilate"


def window_heating_id(area_id: str) -> str:
    return f"binary_sensor.hapanel_{area_id}_window_heating"


def maintenance_items(states: dict[str, Any], house: House) -> list[str]:
    """Low batteries and shown entities that are unavailable."""
    out = [b for b in house.batteries if battery_low(states.get(b))]
    for room in house.rooms.values():
        for ids in room.groups.values():
            out.extend(e for e in ids if (states.get(e) or {}).get("state") == "unavailable" and e not in out)
    return out
