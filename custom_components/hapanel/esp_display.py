"""ESP displays (from 3.2.0): ESP32 touch screens with the HA Panel ESP firmware (ESPHome, project hapanel.esp_display).

The firmware draws its tiles at runtime. This module finds those devices among the ESPHome devices, turns the chosen
dashboard into a tile layout (translate), sends it and the states of its entities through the device's API actions
(`<node>_layout`, `<node>_state`), and carries out what a tap on the display asks for (event esphome.hapanel_esp_action).
"""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass, field
from typing import Any

from homeassistant.const import EVENT_STATE_CHANGED
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.storage import Store

from .checker import DEFAULT_DASHBOARD, async_load_dashboard

_LOGGER = logging.getLogger(__name__)

MANUFACTURER = "hapanel"  # ESPHome: project name "hapanel.esp_display" -> manufacturer "hapanel", model "esp_display"
MODEL = "esp_display"
ACTION_EVENT = "esphome.hapanel_esp_action"
STORAGE_KEY = "hapanel.esp_displays"
CHUNK = 900  # characters per layout piece (one API call each)
MAX_PAGES = 8
LAYOUT_VERSION = 1
# Grid per screen size (columns, rows); later from the firmware's own report.
DEFAULT_GRID = (3, 3)

SWITCH_DOMAINS = {"light", "switch", "fan", "input_boolean"}
SCENE_DOMAINS = {"scene", "script", "button", "input_button"}
SENSOR_DOMAINS = {"sensor", "binary_sensor"}
# Cards that stand for one entity: their `entity` becomes a tile.
ENTITY_CARDS = {"tile", "entity", "button", "light", "sensor", "gauge", "thermostat", "humidifier", "media-control",
                "picture-entity", "alarm-panel", "plant-status"}
# Cards that only hold other cards.
STACK_CARDS = {"grid", "vertical-stack", "horizontal-stack"}
STATE_ATTRS = ("brightness", "unit_of_measurement")


@dataclass
class Skipped:
    """A card the display cannot show, with where it is and why."""

    view: str
    card: str
    reason: str


@dataclass
class Translation:
    layout: dict[str, Any]
    entities: set[str] = field(default_factory=set)
    skipped: list[Skipped] = field(default_factory=list)
    hidden: list[dict[str, str]] = field(default_factory=list)  # tiles the user took off the display: {"e", "n", "view"}


def clean_override(value: Any) -> dict[str, Any] | None:
    """Per-entity ESP adjustment as stored: hide (bool), w (tile width 1–4), n (name); None = nothing left."""
    if not isinstance(value, dict):
        return None
    out: dict[str, Any] = {}
    if value.get("hide") is True:
        out["hide"] = True
    if isinstance(value.get("w"), int) and not isinstance(value.get("w"), bool) and 1 <= value["w"] <= 4:
        out["w"] = value["w"]
    if isinstance(value.get("n"), str) and value["n"].strip():
        out["n"] = value["n"].strip()[:40]
    return out or None


def _kind(entity_id: str, light_dimmable: bool) -> str:
    domain = entity_id.split(".", 1)[0]
    if domain == "light":
        return "light"
    if domain in SWITCH_DOMAINS:
        return "switch"
    if domain in SCENE_DOMAINS:
        return "scene"
    return "sensor"  # everything else shows its state (climate, cover, media … get their own tiles later)


def _entity_of(card: dict[str, Any]) -> str | None:
    entity = card.get("entity")
    if isinstance(entity, dict):
        entity = entity.get("entity")
    return entity if isinstance(entity, str) and "." in entity else None


def _card_items(card: Any, view: str, skipped: list[Skipped]) -> list[dict[str, Any]]:
    """The tiles one card stands for, in reading order: {"e", "n"?} or {"heading": text}."""
    if not isinstance(card, dict):
        return []
    ctype = str(card.get("type", ""))
    if ctype in STACK_CARDS:
        out: list[dict[str, Any]] = []
        for sub in card.get("cards") or []:
            out += _card_items(sub, view, skipped)
        return out
    if ctype == "conditional":
        return _card_items(card.get("card"), view, skipped)
    if ctype == "heading":
        heading = card.get("heading")
        return [{"heading": heading}] if isinstance(heading, str) and heading.strip() else []
    if ctype in ("entities", "glance"):
        out = []
        for row in card.get("entities") or []:
            entity = row if isinstance(row, str) else (row.get("entity") if isinstance(row, dict) else None)
            if isinstance(entity, str) and "." in entity:
                item: dict[str, Any] = {"e": entity}
                if isinstance(row, dict) and isinstance(row.get("name"), str):
                    item["n"] = row["name"]
                out.append(item)
        if isinstance(card.get("title"), str) and out:
            out.insert(0, {"heading": card["title"]})
        return out
    entity = _entity_of(card)
    if ctype in ENTITY_CARDS or (ctype.startswith("custom:") and entity):
        if entity is None:
            skipped.append(Skipped(view, ctype, "no_entity"))
            return []
        item = {"e": entity}
        if isinstance(card.get("name"), str):
            item["n"] = card["name"]
        return [item]
    skipped.append(Skipped(view, ctype or "?", "unsupported"))
    return []


def _view_cards(view: dict[str, Any]) -> list[Any]:
    cards = list(view.get("cards") or [])
    for section in view.get("sections") or []:
        if isinstance(section, dict):
            cards += list(section.get("cards") or [])
    return cards


def translate(config: dict[str, Any], states: dict[str, Any], grid: tuple[int, int] = DEFAULT_GRID,
              view_path: str | None = None, overrides: dict[str, dict[str, Any]] | None = None) -> Translation:
    """Dashboard config -> tile layout. `states`: entity_id -> State (for names and light features); pure otherwise.
    `overrides`: entity_id -> ESP adjustment (see clean_override); the dashboard itself stays as it is."""
    cols, rows = grid
    overrides = overrides or {}
    pages: list[dict[str, Any]] = []
    entities: set[str] = set()
    skipped: list[Skipped] = []
    hidden: list[dict[str, str]] = []
    views = [v for v in config.get("views") or [] if isinstance(v, dict)]
    if view_path:
        views = [v for i, v in enumerate(views) if str(v.get("path") or i) == view_path] or views
    for index, view in enumerate(views):
        title = str(view.get("title") or view.get("path") or f"{index + 1}")
        if view.get("strategy"):
            skipped.append(Skipped(title, "strategy", "strategy_view"))
            continue
        items: list[dict[str, Any]] = []
        for card in _view_cards(view):
            items += _card_items(card, title, skipped)
        page_tiles: list[dict[str, Any]] = []
        taken = [[False] * cols for _ in range(rows)]

        def new_page() -> None:
            nonlocal page_tiles, taken
            if page_tiles:
                pages.append({"title": title, "tiles": page_tiles})
            page_tiles = []
            taken = [[False] * cols for _ in range(rows)]

        def place(width: int) -> tuple[int, int] | None:
            for r in range(rows):
                for c in range(cols - width + 1):
                    if all(not taken[r][c + i] for i in range(width)):
                        return r, c
            return None

        for item in items:
            if "heading" in item:
                width, tile = cols, {"k": "heading", "n": item["heading"]}
            else:
                entity = item["e"]
                state = states.get(entity)
                attrs = getattr(state, "attributes", {}) or {}
                modes = attrs.get("supported_color_modes") or []
                dimmable = any(m != "onoff" for m in modes)
                kind = _kind(entity, dimmable)
                adjust = overrides.get(entity) or {}
                name = adjust.get("n") or item.get("n") or attrs.get("friendly_name") or entity
                if adjust.get("hide"):
                    if not any(h["e"] == entity for h in hidden):
                        hidden.append({"e": entity, "n": name, "view": title})
                    continue
                width = 2 if kind == "light" and dimmable and cols >= 2 else 1
                width = max(1, min(cols, int(adjust.get("w") or width)))
                tile = {"e": entity, "k": kind, "n": name}
                entities.add(entity)
            spot = place(width)
            if spot is None:
                new_page()
                spot = place(width)
            if spot is None:  # a page cannot hold it at all
                continue
            r, c = spot
            for i in range(width):
                taken[r][c + i] = True
            tile.update({"c": c, "r": r, "w": width, "h": 1})
            page_tiles.append(tile)
        new_page()
    if len(pages) > MAX_PAGES:
        for page in pages[MAX_PAGES:]:
            skipped.append(Skipped(page["title"], "page", "too_many_pages"))
        pages = pages[:MAX_PAGES]
    body = {"v": LAYOUT_VERSION, "cols": cols, "rows": rows, "pages": pages}
    digest = hashlib.sha1(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
    body["id"] = digest
    entities = {t["e"] for p in pages for t in p["tiles"] if "e" in t}
    return Translation(body, entities, skipped, hidden)


def _devices(hass: HomeAssistant) -> list[dr.DeviceEntry]:
    """All devices; newer HA iterates the registry's devices directly, older HA gives a mapping (keys on iteration)."""
    devices = dr.async_get(hass).devices
    items = list(iter(devices))
    if items and isinstance(items[0], str):
        return list(devices.values())
    return items


def _state_attrs(state: Any) -> str:
    attrs = getattr(state, "attributes", {}) or {}
    return json.dumps({k: attrs[k] for k in STATE_ATTRS if k in attrs}, ensure_ascii=False)


@dataclass
class EspDisplay:
    device_id: str
    node: str  # ESPHome node name with "_" (service names esphome.<node>_layout / _state)
    name: str
    dashboard: str = DEFAULT_DASHBOARD
    view: str | None = None
    entities: set[str] = field(default_factory=set)
    layout_id: str = ""
    skipped: list[Skipped] = field(default_factory=list)
    report: str | None = None
    layout: dict[str, Any] = field(default_factory=dict)
    hidden: list[dict[str, str]] = field(default_factory=list)  # the display's "Layout" sensor: the layout id it shows ("none" after a restart)


class EspDisplayManager:
    """Finds the ESP displays, keeps their layout and states current and carries out their taps."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.displays: dict[str, EspDisplay] = {}
        self._store: Store = Store(hass, 1, STORAGE_KEY)
        self._settings: dict[str, dict[str, Any]] = {}
        self._unsubs: list[Any] = []

    async def async_start(self) -> None:
        self._settings = (await self._store.async_load()) or {}
        bus = self.hass.bus
        self._unsubs += [
            bus.async_listen(EVENT_STATE_CHANGED, self._on_state),
            bus.async_listen(ACTION_EVENT, self._on_action),
            bus.async_listen("lovelace_updated", self._on_lovelace),
            bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, self._on_devices),
            # an ESP display that comes online (again) registers its actions anew: send it its layout
            bus.async_listen("service_registered", self._on_service),
        ]
        await self.async_refresh()

    def stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    def _find(self) -> dict[str, EspDisplay]:
        found: dict[str, EspDisplay] = {}
        for device in _devices(self.hass):
            if device.manufacturer != MANUFACTURER or device.model != MODEL:
                continue
            node = self._node_of(device)
            if node is None:
                continue
            settings = self._settings.get(device.id, {})
            old = self.displays.get(device.id)
            found[device.id] = EspDisplay(
                device.id, node, device.name_by_user or device.name or node,
                settings.get("dashboard", DEFAULT_DASHBOARD), settings.get("view"),
                old.entities if old else set(), old.layout_id if old else "", old.skipped if old else [],
                self._report_of(device.id), old.layout if old else {}, old.hidden if old else [])
        return found

    def _report_of(self, device_id: str) -> str | None:
        for entry in er.async_entries_for_device(er.async_get(self.hass), device_id):
            if entry.platform == "esphome" and entry.domain == "sensor" and entry.unique_id.lower().endswith("layout"):
                return entry.entity_id
        return None

    def _node_of(self, device: dr.DeviceEntry) -> str | None:
        # HA 2026.12+: a device belongs to one config entry (config_entry_id); before, a set
        ids = [device.config_entry_id] if hasattr(device, "config_entry_id") else device.config_entries
        for entry_id in ids:
            entry = self.hass.config_entries.async_get_entry(entry_id)
            if entry is not None and entry.domain == "esphome":
                name = entry.data.get("device_name") or device.name or ""
                return name.replace("-", "_") or None
        return None

    async def async_refresh(self, only: str | None = None, force: bool = False) -> None:
        self.displays = self._find()
        for display in list(self.displays.values()):
            if only is None or display.device_id == only:
                await self._async_send_layout(display, force)

    async def async_set(self, device_id: str, dashboard: str, view: str | None) -> None:
        self._settings[device_id] = {**self._settings.get(device_id, {}), "dashboard": dashboard, "view": view}
        await self._store.async_save(self._settings)
        await self.async_refresh(device_id, force=True)

    def overrides(self, device_id: str) -> dict[str, dict[str, Any]]:
        return dict(self._settings.get(device_id, {}).get("overrides") or {})

    async def async_override(self, device_id: str, entity: str, value: Any) -> None:
        """Set (or with None/empty clear) the ESP adjustment of one entity on one display."""
        settings = dict(self._settings.get(device_id, {}))
        overrides = dict(settings.get("overrides") or {})
        clean = clean_override(value)
        if clean is None:
            overrides.pop(entity, None)
        else:
            overrides[entity] = clean
        settings["overrides"] = overrides
        self._settings[device_id] = settings
        await self._store.async_save(self._settings)
        await self.async_refresh(device_id, force=True)

    def online(self, display: EspDisplay) -> bool:
        return self.hass.services.has_service("esphome", f"{display.node}_layout")

    async def _async_send_layout(self, display: EspDisplay, force: bool) -> None:
        # translated also while offline: the config page shows the preview either way
        config = await async_load_dashboard(self.hass, display.dashboard) or {}
        states = {s.entity_id: s for s in self.hass.states.async_all()}
        result = translate(config, states, DEFAULT_GRID, display.view, self.overrides(display.device_id))
        display.entities, display.skipped, display.hidden = result.entities, result.skipped, result.hidden
        display.layout = result.layout
        if not self.online(display):
            return  # offline, or not yet registered: sent when its actions appear
        if result.layout["id"] == display.layout_id and not force:
            return
        text = json.dumps(result.layout, ensure_ascii=False, separators=(",", ":"))
        parts = [text[i:i + CHUNK] for i in range(0, len(text), CHUNK)] or [""]
        for index, part in enumerate(parts):
            await self.hass.services.async_call("esphome", f"{display.node}_layout",
                                                {"chunk": part, "index": index, "total": len(parts)}, blocking=True)
        display.layout_id = result.layout["id"]
        _LOGGER.info("ESP display %s: layout %s sent (%d bytes, %d entities, %d cards left out)",
                     display.name, display.layout_id, len(text), len(display.entities), len(display.skipped))
        for entity in sorted(display.entities):
            await self._async_send_state(display, entity, self.hass.states.get(entity))

    async def _async_send_state(self, display: EspDisplay, entity: str, state: Any) -> None:
        service = f"{display.node}_state"
        if not self.hass.services.has_service("esphome", service):
            return
        await self.hass.services.async_call("esphome", service, {
            "entity": entity, "state": state.state if state else "unavailable", "attrs": _state_attrs(state)})

    @callback
    def _on_state(self, event: Event) -> None:
        entity = event.data.get("entity_id")
        for display in self.displays.values():
            if entity == display.report:
                self._check_report(display, event.data.get("new_state"))
            if entity in display.entities:
                self.hass.async_create_task(self._async_send_state(display, entity, event.data.get("new_state")))

    @callback
    def _check_report(self, display: EspDisplay, state: Any) -> None:
        # a restarted display reports "none"; any other mismatch (e.g. lost piece) also gets the layout again
        shown = state.state if state else None
        if shown in (None, "unavailable", "unknown") or shown == display.layout_id:
            return
        _LOGGER.debug("ESP display %s shows layout %s, expected %s: resending", display.name, shown, display.layout_id)
        self.hass.async_create_task(self.async_refresh(display.device_id, force=True))

    @callback
    def _on_lovelace(self, event: Event) -> None:
        url = event.data.get("url_path") or DEFAULT_DASHBOARD
        for display in self.displays.values():
            if display.dashboard == url:
                self.hass.async_create_task(self.async_refresh(display.device_id))

    @callback
    def _on_devices(self, _event: Event) -> None:
        self.hass.async_create_task(self.async_refresh())

    @callback
    def _on_service(self, event: Event) -> None:
        if event.data.get("domain") == "esphome" and str(event.data.get("service", "")).endswith("_layout"):
            self.hass.async_create_task(self.async_refresh(force=True))

    @callback
    def _on_action(self, event: Event) -> None:
        data = event.data
        display = self.displays.get(data.get("device_id", ""))
        entity = str(data.get("entity", ""))
        if display is None or entity not in display.entities:
            _LOGGER.debug("ESP display action ignored: %s", data)
            return  # only the entities its own layout shows
        call = action_call(entity, str(data.get("action", "")), data.get("value"))
        if call is None:
            return
        domain, service, service_data = call
        self.hass.async_create_task(self.hass.services.async_call(domain, service, service_data))


def action_call(entity: str, action: str, value: Any) -> tuple[str, str, dict[str, Any]] | None:
    """A tap on the display -> (domain, service, data), or None when the action does not fit the entity."""
    domain = entity.split(".", 1)[0]
    if action == "toggle" and domain in SWITCH_DOMAINS:
        return domain, "toggle", {"entity_id": entity}
    if action == "activate" and domain in SCENE_DOMAINS:
        service = "press" if domain in ("button", "input_button") else "turn_on"
        return domain, service, {"entity_id": entity}
    if action == "brightness" and domain == "light":
        try:
            level = max(0, min(255, round(float(value))))
        except (TypeError, ValueError):
            return None
        if level == 0:
            return "light", "turn_off", {"entity_id": entity}
        return "light", "turn_on", {"entity_id": entity, "brightness": level}
    return None


def get_manager(hass: HomeAssistant) -> EspDisplayManager:
    key = "hapanel_esp_displays"
    if key not in hass.data:
        hass.data[key] = EspDisplayManager(hass)
    return hass.data[key]
