"""Derived entities of the dashboard builder (from 0.60.0), created after the first build when "notices" is on.

- binary_sensor.hapanel_<area>_window_heating: a window is open while the room's heating runs
- binary_sensor.hapanel_<area>_ventilate: CO2 >= 1400 ppm or humidity >= 70 % and no window open
- sensor.hapanel_lights_on / sensor.hapanel_open / sensor.hapanel_maintenance: counters for the status badges/chips,
  attribute "entities" lists what is counted

Rules from builder.model (shared with the renderer). The entity sets follow the registries; states are followed live.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import area_registry as ar, entity_registry as er
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.event import async_track_state_change_event

from .builder import model
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
DATA = f"{DOMAIN}_builder_entities"

NAMES = {
    "de": {"window_heating": "{room}: Fenster offen, Heizung an", "ventilate": "{room}: Lüften",
           "lights_on": "Lichter an", "open": "Offen", "maintenance": "Wartung"},
    "en": {"window_heating": "{room}: window open, heating on", "ventilate": "{room}: time to air",
           "lights_on": "Lights on", "open": "Open doors and windows", "maintenance": "Maintenance"},
}
ICONS = {"window_heating": "mdi:window-open-variant", "ventilate": "mdi:weather-windy", "lights_on": "mdi:lightbulb-group",
         "open": "mdi:door-open", "maintenance": "mdi:wrench"}


def _data(hass: HomeAssistant) -> dict[str, Any]:
    return hass.data.setdefault(DATA, {"adders": {}, "entities": {}, "house": None, "unsub": [], "sync": False})


@callback
def register_platform(hass: HomeAssistant, platform: str, async_add_entities) -> None:
    """Called from binary_sensor/sensor async_setup_entry: remember how to add entities, then create them."""
    d = _data(hass)
    d["adders"][platform] = async_add_entities
    d["entities"] = {k: v for k, v in d["entities"].items() if k[0] != platform}
    if len(d["adders"]) == 2:
        hass.async_create_task(async_sync(hass))


def _states(hass: HomeAssistant, ids) -> dict[str, Any]:
    out = {}
    for eid in ids:
        st = hass.states.get(eid)
        if st is not None:
            out[eid] = {"state": st.state, "attributes": dict(st.attributes)}
    return out


class _Base(Entity):
    _attr_should_poll = False
    _attr_has_entity_name = False

    def __init__(self, hass: HomeAssistant, kind: str, area_id: str | None, room: str | None) -> None:
        self.hass = hass
        self.kind = kind
        self.area_id = area_id
        lang = "de" if (hass.config.language or "").startswith("de") else "en"
        self._attr_name = NAMES[lang][kind].format(room=room or "")
        self._attr_icon = ICONS[kind]
        self._attr_unique_id = f"builder_{kind}" + (f"_{area_id}" if area_id else "")
        if area_id:
            self.entity_id = (model.ventilate_id if kind == "ventilate" else model.window_heating_id)(area_id)
        else:
            self.entity_id = {"lights_on": model.LIGHTS_ON, "open": model.OPEN_COUNT, "maintenance": model.MAINTENANCE}[kind]
        self._unsub = None
        self.watch: list[str] = []

    def set_watch(self, ids: list[str]) -> None:
        if ids == self.watch and self._unsub is not None:
            return
        self.watch = list(ids)
        if self.hass is None or self.platform is None:
            return
        if self._unsub:
            self._unsub()
        self._unsub = async_track_state_change_event(self.hass, self.watch, self._changed) if self.watch else None
        self._recompute()
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        if self.area_id:
            reg = er.async_get(self.hass)
            entry = reg.async_get(self.entity_id)
            if entry is not None and entry.area_id is None:
                reg.async_update_entity(self.entity_id, area_id=self.area_id)
        w, self.watch = self.watch, []
        self.set_watch(w)

    async def async_will_remove_from_hass(self) -> None:
        if self._unsub:
            self._unsub()
            self._unsub = None

    @callback
    def _changed(self, _event: Event) -> None:
        self._recompute()
        self.async_write_ha_state()

    def _recompute(self) -> None:
        raise NotImplementedError


class RoomNotice(_Base, BinarySensorEntity):
    def __init__(self, hass: HomeAssistant, kind: str, room: model.Room) -> None:
        super().__init__(hass, kind, room.area_id, room.name)
        self.room = room
        self._attr_is_on = False

    def update_room(self, room: model.Room) -> None:
        self.room = room
        self.set_watch(sorted(set(room.windows + room.climates + room.air)))

    def _recompute(self) -> None:
        r = self.room
        states = _states(self.hass, self.watch)
        self._attr_is_on = (model.window_heating(states, r.windows, r.climates) if self.kind == "window_heating"
                            else model.ventilate(states, r.air, r.windows))


class Counter(_Base, SensorEntity):
    _attr_native_unit_of_measurement = None

    def __init__(self, hass: HomeAssistant, kind: str) -> None:
        super().__init__(hass, kind, None, None)
        self.house: model.House | None = None
        self._attr_native_value = 0
        self._attr_extra_state_attributes = {"entities": []}

    def update_house(self, house: model.House) -> None:
        self.house = house
        if self.kind == "lights_on":
            ids = house.lights
        elif self.kind == "open":
            ids = house.openings
        else:
            ids = sorted(set(house.batteries) | {e for r in house.rooms.values() for v in r.groups.values() for e in v})
        self.set_watch(ids)

    def _recompute(self) -> None:
        states = _states(self.hass, self.watch)
        if self.kind == "maintenance" and self.house is not None:
            items = model.maintenance_items(states, self.house)
        else:
            items = [e for e in self.watch if (states.get(e) or {}).get("state") == "on"]
        self._attr_native_value = len(items)
        self._attr_extra_state_attributes = {"entities": items}


async def async_sync(hass: HomeAssistant) -> None:
    """Create, update or remove the derived entities from the current settings and registries."""
    d = _data(hass)
    if len(d["adders"]) < 2:
        return
    from .builder_ha import get_store, snapshot

    store = get_store(hass)
    await store.async_load()
    s = store.settings
    want_on = s["built"] and s["notices"]
    house = model.build(snapshot(hass), s) if want_on else None
    wanted: dict[tuple[str, str], Any] = {}
    if house is not None:
        for kind in ("lights_on", "open", "maintenance"):
            wanted[("sensor", f"builder_{kind}")] = (kind, None)
        for room in house.rooms.values():
            if room.can_window_heating:
                wanted[("binary_sensor", f"builder_window_heating_{room.area_id}")] = ("window_heating", room)
            if room.can_ventilate:
                wanted[("binary_sensor", f"builder_ventilate_{room.area_id}")] = ("ventilate", room)
    ents: dict[tuple[str, str], _Base] = d["entities"]
    new: dict[str, list[_Base]] = {"sensor": [], "binary_sensor": []}
    for key, (kind, room) in wanted.items():
        ent = ents.get(key)
        if ent is None:
            ent = Counter(hass, kind) if room is None else RoomNotice(hass, kind, room)
            ents[key] = ent
            new[key[0]].append(ent)
        if isinstance(ent, Counter):
            ent.update_house(house)
        else:
            ent.update_room(room)
    for platform, items in new.items():
        if items:
            d["adders"][platform](items)
    reg = er.async_get(hass)
    for key in [k for k in ents if k not in wanted]:
        ent = ents.pop(key)
        if ent.hass is not None and ent.platform is not None:
            await ent.async_remove()
        entry_id = reg.async_get_entity_id(key[0], DOMAIN, key[1])
        if entry_id:
            reg.async_remove(entry_id)
    # leftovers in the registry from earlier runs (e.g. a room that no longer exists)
    for entry in list(reg.entities.values()):
        if entry.platform == DOMAIN and (entry.unique_id or "").startswith("builder_") \
                and (entry.domain, entry.unique_id) not in wanted:
            reg.async_remove(entry.entity_id)
    if not d["unsub"]:
        @callback
        def _registry_changed(event: Event) -> None:
            if str(event.data.get("entity_id") or "").startswith(("sensor.hapanel_", "binary_sensor.hapanel_")):
                return  # own entities (and display entities: no influence on the house model)
            if not d["sync"]:
                d["sync"] = True

                async def _run() -> None:
                    try:
                        await async_sync(hass)
                    finally:
                        d["sync"] = False
                hass.loop.call_later(5, lambda: hass.async_create_task(_run()))

        for ev in (ar.EVENT_AREA_REGISTRY_UPDATED, er.EVENT_ENTITY_REGISTRY_UPDATED, "device_registry_updated"):
            d["unsub"].append(hass.bus.async_listen(ev, _registry_changed))


@callback
def async_unload(hass: HomeAssistant) -> None:
    d = hass.data.pop(DATA, None)
    for u in (d or {}).get("unsub", []):
        u()
