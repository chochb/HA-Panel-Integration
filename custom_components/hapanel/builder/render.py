"""Lovelace config from the house model.

Three tile styles (standard, mushroom, bubble) and two room styles (subview: own page per room, bubble: pop-up per
room). Only card types HA Panel renders natively are used; builder_ha runs the analyzer over the result.
"""

from __future__ import annotations

from typing import Any

from .model import (
    GROUPS, LIGHTS_ON, MAINTENANCE, OPEN_COUNT, House, Room, ventilate_id, window_heating_id,
)

TEXT = {
    "de": {
        "home": "Zuhause", "security": "Sicherheit", "climate": "Klima", "light": "Licht", "switch": "Schalter",
        "cover": "Rollos", "media": "Medien", "other": "Geräte", "scene": "Szenen", "transport": "Abfahrten",
        "open": "Offen", "locks": "Schlösser & Alarm", "cameras": "Kameras", "hazards": "Melder", "readings": "Raumklima",
        "notices": "Hinweise", "nothing_open": "Alles zu",
    },
    "en": {
        "home": "Home", "security": "Security", "climate": "Climate", "light": "Lights", "switch": "Switches",
        "cover": "Shades", "media": "Media", "other": "Devices", "scene": "Scenes", "transport": "Departures",
        "open": "Open", "locks": "Locks & alarm", "cameras": "Cameras", "hazards": "Detectors", "readings": "Room climate",
        "notices": "Notices", "nothing_open": "All closed",
    },
}
GROUP_ICON = {
    "climate": "mdi:thermostat", "light": "mdi:lightbulb-group", "switch": "mdi:power-socket-de", "cover": "mdi:window-shutter",
    "media": "mdi:speaker", "security": "mdi:shield-home", "other": "mdi:devices", "scene": "mdi:palette",
}


class Renderer:
    def __init__(self, house: House, settings: dict[str, Any], states: dict[str, Any], derived: set[str] | None = None) -> None:
        self.h = house
        self.s = settings
        self.states = states
        self.t = TEXT["de" if house.lang.startswith("de") else "en"]
        self.url = settings["url_path"]
        self.tiles = settings["tiles"]
        if self.tiles == "mushroom" and "mushroom" not in house.resources:
            self.tiles = "standard"
        if self.tiles == "bubble" and "bubble" not in house.resources:
            self.tiles = "standard"
        self.rooms = settings["rooms"] if settings["rooms"] != "bubble" or "bubble" in house.resources else "subview"
        # derived entities that exist (None: assume all of them, e.g. in tests)
        self.derived = derived

    # --- helpers ---

    def _has(self, eid: str) -> bool:
        return self.s["notices"] and (self.derived is None or eid in self.derived)

    def _attrs(self, eid: str) -> dict[str, Any]:
        return (self.states.get(eid) or {}).get("attributes") or {}

    def _room_nav(self, room: Room) -> dict[str, Any]:
        if self.rooms == "bubble":
            return {"action": "navigate", "navigation_path": f"#{room.area_id}"}
        return {"action": "navigate", "navigation_path": f"/{self.url}/{room.area_id}"}

    def _heading(self, text: str, icon: str | None = None, style: str = "title", badges: list[str] | None = None) -> dict[str, Any]:
        card: dict[str, Any] = {"type": "heading", "heading": text, "heading_style": style}
        if icon:
            card["icon"] = icon
        if badges:
            card["badges"] = [{"type": "entity", "entity": b} for b in badges]
        return card

    # --- tiles ---

    def _features(self, eid: str) -> list[dict[str, Any]]:
        domain = eid.split(".", 1)[0]
        a = self._attrs(eid)
        if domain == "light":
            modes = a.get("supported_color_modes") or []
            return [{"type": "light-brightness"}] if modes and modes != ["onoff"] else []
        if domain == "cover":
            return [{"type": "cover-open-close"}]
        if domain in ("climate", "water_heater"):
            return [{"type": "target-temperature"}] if domain == "climate" else []
        if domain == "media_player":
            return [{"type": "media-player-playback"}]
        if domain == "lock":
            return [{"type": "lock-commands"}]
        if domain == "vacuum":
            return [{"type": "vacuum-commands", "commands": ["start_pause", "return_home"]}]
        if domain == "alarm_control_panel":
            return [{"type": "alarm-modes", "modes": ["armed_home", "armed_away", "disarmed"]}]
        return []

    def _scene_action(self, eid: str) -> dict[str, Any]:
        return {"action": "perform-action", "perform_action": "scene.turn_on", "target": {"entity_id": eid}}

    def tile(self, eid: str) -> dict[str, Any]:
        domain = eid.split(".", 1)[0]
        if domain == "camera":
            return {"type": "picture-entity", "entity": eid, "camera_view": "auto", "show_state": False}
        if self.tiles == "mushroom" and domain not in ("alarm_control_panel",):
            return self._mushroom(eid, domain)
        if self.tiles == "bubble" and domain not in ("alarm_control_panel", "vacuum", "lock"):
            return self._bubble(eid, domain)
        card: dict[str, Any] = {"type": "tile", "entity": eid}
        if domain == "scene":
            card["tap_action"] = self._scene_action(eid)
            card["icon_tap_action"] = self._scene_action(eid)
        feats = self._features(eid)
        if feats:
            card["features"] = feats
            card["features_position"] = "bottom"
        return card

    def _mushroom(self, eid: str, domain: str) -> dict[str, Any]:
        if domain == "light":
            card = {"type": "custom:mushroom-light-card", "entity": eid, "use_light_color": True}
            if self._features(eid):
                card["show_brightness_control"] = True
            return card
        if domain == "cover":
            return {"type": "custom:mushroom-cover-card", "entity": eid, "show_buttons_control": True}
        if domain == "climate":
            return {"type": "custom:mushroom-climate-card", "entity": eid, "show_temperature_control": True}
        if domain == "media_player":
            return {"type": "custom:mushroom-media-player-card", "entity": eid, "use_media_info": True,
                    "media_controls": ["play_pause_stop", "previous", "next"]}
        if domain == "lock":
            return {"type": "custom:mushroom-lock-card", "entity": eid}
        if domain == "fan":
            return {"type": "custom:mushroom-fan-card", "entity": eid, "show_percentage_control": True}
        if domain == "vacuum":
            return {"type": "custom:mushroom-vacuum-card", "entity": eid, "commands": ["start_pause", "return_home"]}
        if domain == "humidifier":
            return {"type": "custom:mushroom-humidifier-card", "entity": eid}
        card = {"type": "custom:mushroom-entity-card", "entity": eid}
        if domain in ("switch", "input_boolean"):
            card["tap_action"] = {"action": "toggle"}
        elif domain == "scene":
            card["tap_action"] = self._scene_action(eid)
        return card

    def _bubble(self, eid: str, domain: str) -> dict[str, Any]:
        if domain == "cover":
            return {"type": "custom:bubble-card", "card_type": "cover", "entity": eid}
        if domain == "climate":
            return {"type": "custom:bubble-card", "card_type": "climate", "entity": eid}
        if domain == "media_player":
            return {"type": "custom:bubble-card", "card_type": "media-player", "entity": eid}
        card: dict[str, Any] = {"type": "custom:bubble-card", "card_type": "button", "entity": eid}
        if domain == "light":
            card["button_type"] = "slider" if self._features(eid) else "switch"
        elif domain in ("switch", "input_boolean", "fan"):
            card["button_type"] = "switch"
        elif domain == "scene":
            card["button_type"] = "name"
            card["tap_action"] = self._scene_action(eid)
        else:
            card["button_type"] = "state"
        return card

    # --- rooms ---

    def _room_notices(self, room: Room) -> list[dict[str, Any]]:
        out = []
        for eid, ok in ((window_heating_id(room.area_id), room.can_window_heating), (ventilate_id(room.area_id), room.can_ventilate)):
            if ok and self._has(eid):
                out.append({"type": "conditional", "conditions": [{"condition": "state", "entity": eid, "state": "on"}],
                            "card": {"type": "tile", "entity": eid, "tap_action": self._room_nav(room)}})
        return out

    def room_sections(self, room: Room, popup: bool = False) -> list[list[dict[str, Any]]]:
        """Room content as sections (list of card lists). popup: without the room title (the pop-up shows it)."""
        readings = [room.readings[k] for k in ("temperature", "humidity", "carbon_dioxide") if k in room.readings]
        first: list[dict[str, Any]] = []
        if not popup:
            first.append(self._heading(room.name, room.icon, "title", readings))
        elif readings:
            first.append(self._heading(self.t["readings"], "mdi:home-thermometer", "subtitle", readings))
        first.extend(self._room_notices(room))
        sections = [first] if first else []
        for g in GROUPS:
            ids = room.groups.get(g) or []
            if not ids:
                continue
            sections.append([self._heading(self.t[g], GROUP_ICON[g], "subtitle")] + [self.tile(e) for e in ids])
        return sections

    def room_button(self, room: Room) -> dict[str, Any]:
        nav = self._room_nav(room)
        temp = room.readings.get("temperature")
        if self.tiles == "mushroom":
            card: dict[str, Any] = {"type": "custom:mushroom-template-card", "primary": room.name,
                                    "icon": room.icon or "mdi:home", "tap_action": nav}
            if temp:
                card["secondary"] = "{{ states('%s') }} {{ state_attr('%s', 'unit_of_measurement') or '' }}" % (temp, temp)
            return card
        if self.tiles == "bubble":
            card = {"type": "custom:bubble-card", "card_type": "button", "button_type": "state" if temp else "name",
                    "name": room.name, "icon": room.icon or "mdi:home", "tap_action": nav}
            if temp:
                card["entity"] = temp
                card["show_state"] = True
            return card
        return {"type": "area", "area": room.area_id, "display_type": "compact", "navigation_path": nav["navigation_path"],
                "sensor_classes": ["temperature", "humidity"], "alert_classes": ["window", "door", "moisture"]}

    def popup(self, room: Room) -> dict[str, Any]:
        cards = [c for sec in self.room_sections(room, popup=True) for c in sec]
        return {"type": "custom:bubble-card", "card_type": "pop-up", "hash": f"#{room.area_id}", "name": room.name,
                "icon": room.icon or "mdi:home", "show_header": True, "cards": cards}

    # --- views ---

    def _status_badges(self) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        if self.s["persons"]:
            out += [{"type": "entity", "entity": p} for p in self.h.persons]
        for eid, icon, color in ((LIGHTS_ON, "mdi:lightbulb-group", "amber"), (OPEN_COUNT, "mdi:window-open-variant", "red"),
                                 (MAINTENANCE, "mdi:wrench", "orange")):
            if self._has(eid):
                out.append({"type": "entity", "entity": eid, "icon": icon, "color": color,
                            "visibility": [{"condition": "numeric_state", "entity": eid, "above": 0}]})
        return out

    def _chips(self) -> dict[str, Any] | None:
        chips: list[dict[str, Any]] = []
        if self.s["weather"] and self.h.weather:
            chips.append({"type": "weather", "entity": self.h.weather, "show_conditions": True, "show_temperature": True})
        if self.s["persons"]:
            chips += [{"type": "entity", "entity": p, "use_entity_picture": True} for p in self.h.persons]
        for eid, icon, color in ((LIGHTS_ON, "mdi:lightbulb-group", "amber"), (OPEN_COUNT, "mdi:window-open-variant", "red"),
                                 (MAINTENANCE, "mdi:wrench", "orange")):
            if self._has(eid):
                chips.append({"type": "conditional", "conditions": [{"entity": eid, "state_not": "0"}],
                              "chip": {"type": "entity", "entity": eid, "icon": icon, "icon_color": color}})
        return {"type": "custom:mushroom-chips-card", "chips": chips} if chips else None

    def _transport_card(self) -> dict[str, Any] | None:
        if not (self.s["transport"] and self.h.transport):
            return None
        if self.h.transport_platform == "berlin_transport" and "berlin_transport" in self.h.resources:
            return {"type": "custom:berlin-transport-card", "entities": self.h.transport, "show_stop_name": True, "max_entries": 6}
        return {"type": "entities", "title": self.t["transport"], "entities": self.h.transport}

    def home(self) -> dict[str, Any]:
        sections: list[dict[str, Any]] = []
        view: dict[str, Any] = {"title": self.t["home"], "path": "home", "icon": "mdi:home", "type": "sections", "max_columns": 4}
        top: list[dict[str, Any]] = []
        if self.tiles == "mushroom":
            chips = self._chips()
            if chips:
                top.append(chips)
        else:
            badges = self._status_badges()
            if badges:
                view["badges"] = badges
        for room in self.h.rooms.values():
            top.extend(self._room_notices(room))
        if self.s["weather"] and self.h.weather and self.tiles != "mushroom":
            top.append({"type": "weather-forecast", "entity": self.h.weather, "forecast_type": "daily", "show_forecast": True})
        if top:
            sections.append({"type": "grid", "cards": top})
        transport = self._transport_card()
        if transport:
            sections.append({"type": "grid", "cards": [self._heading(self.t["transport"], "mdi:bus-clock", "title"), transport]})
        if self.h.scenes:
            sections.append({"type": "grid", "cards": [self._heading(self.t["scene"], "mdi:palette", "title")]
                             + [self.tile(s) for s in self.h.scenes]})
        for floor in self.h.floors:
            sections.append({"type": "grid", "cards": [self._heading(floor.name, floor.icon, "title")]
                             + [self.room_button(r) for r in floor.rooms]})
        if self.rooms == "bubble":
            sections.append({"type": "grid", "cards": [self.popup(r) for r in self.h.rooms.values()]})
        view["sections"] = sections
        return view

    def security(self) -> dict[str, Any] | None:
        h = self.h
        if not (h.openings or h.locks or h.alarms or h.cameras or h.hazards):
            return None
        sections: list[dict[str, Any]] = []
        if h.openings:
            sections.append({"type": "grid", "cards": [
                self._heading(self.t["open"], "mdi:window-open-variant", "title"),
                {"type": "entity-filter", "entities": h.openings, "conditions": [{"condition": "state", "state": "on"}],
                 "card": {"type": "entities"}, "show_empty": False},
            ]})
        if h.locks or h.alarms:
            sections.append({"type": "grid", "cards": [self._heading(self.t["locks"], "mdi:lock", "title")]
                             + [self.tile(e) for e in h.alarms + h.locks]})
        if h.hazards:
            sections.append({"type": "grid", "cards": [self._heading(self.t["hazards"], "mdi:smoke-detector", "title")]
                             + [{"type": "tile", "entity": e} for e in h.hazards]})
        if h.cameras:
            sections.append({"type": "grid", "column_span": 2, "cards": [self._heading(self.t["cameras"], "mdi:cctv", "title")]
                             + [self.tile(e) for e in h.cameras]})
        return {"title": self.t["security"], "path": "security", "icon": "mdi:shield-home", "type": "sections",
                "max_columns": 4, "sections": sections}

    def subview(self, room: Room) -> dict[str, Any]:
        return {"title": room.name, "path": room.area_id, "icon": room.icon or "mdi:home", "subview": True, "type": "sections", "max_columns": 4,
                "sections": [{"type": "grid", "cards": cards} for cards in self.room_sections(room)]}

    def dashboard(self) -> dict[str, Any]:
        views = [self.home()]
        if self.s["security"]:
            sec = self.security()
            if sec:
                views.append(sec)
        if self.rooms == "subview":
            views += [self.subview(r) for r in self.h.rooms.values()]
        return {"title": self.s["title"] or self.t["home"], "views": views}


def render(house: House, settings: dict[str, Any], states: dict[str, Any], derived: set[str] | None = None) -> dict[str, Any]:
    return Renderer(house, settings, states, derived).dashboard()
