"""Dashboard builder, Home Assistant side (from 0.60.0): settings, snapshot, generate, WebSocket commands, action.

The panel (frontend/hapanel-builder.js) creates the dashboard with HA's own command lovelace/dashboards/create and then
calls hapanel/builder/generate; the builder only ever overwrites a dashboard it generated itself (or an empty one).
The previous config is kept (last 3) and can be restored.
"""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError, Unauthorized
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er
from homeassistant.helpers.storage import Store

from .builder import model, render
from .builder.settings import DEFAULTS, normalize
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

STORAGE_KEY = f"{DOMAIN}.builder"
DATA = f"{DOMAIN}_builder"
KEEP_BACKUPS = 3
RESOURCE_KEYS = {"mushroom": "mushroom", "bubble-card": "bubble", "berlin-transport-card": "berlin_transport"}


class BuilderStore:
    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, 1, STORAGE_KEY)
        self.settings: dict[str, Any] = normalize(None)
        self.generated: list[str] = []          # url paths this builder wrote
        self.backups: list[dict[str, Any]] = []  # {"url_path", "config"} newest first
        self.loaded = False

    async def async_load(self) -> None:
        if self.loaded:
            return
        data = await self._store.async_load() or {}
        self.settings = normalize(data.get("settings"))
        self.generated = list(data.get("generated") or [])
        self.backups = list(data.get("backups") or [])
        self.loaded = True

    async def async_save(self) -> None:
        await self._store.async_save({"settings": self.settings, "generated": self.generated, "backups": self.backups})


def get_store(hass: HomeAssistant) -> BuilderStore:
    if DATA not in hass.data:
        hass.data[DATA] = BuilderStore(hass)
    return hass.data[DATA]


# --- snapshot of HA ---

def _resources(hass: HomeAssistant) -> set[str]:
    out: set[str] = set()
    data = hass.data.get("lovelace")
    res = getattr(data, "resources", None) or (data.get("resources") if isinstance(data, dict) else None)
    try:
        items = res.async_items() if res is not None else []
    except Exception:  # noqa: BLE001 - not loaded yet
        items = []
    for item in items or []:
        url = str(item.get("url") or "").lower()
        for key, name in RESOURCE_KEYS.items():
            if key in url:
                out.add(name)
    return out


async def _ensure_resources_loaded(hass: HomeAssistant) -> None:
    data = hass.data.get("lovelace")
    res = getattr(data, "resources", None) or (data.get("resources") if isinstance(data, dict) else None)
    if res is not None and hasattr(res, "loaded") and not res.loaded and hasattr(res, "async_load"):
        try:
            await res.async_load()
            res.loaded = True
        except Exception:  # noqa: BLE001
            pass


def snapshot(hass: HomeAssistant) -> dict[str, Any]:
    """Registries and states as plain data for builder.model."""
    floors: list[dict[str, Any]] = []
    try:
        from homeassistant.helpers import floor_registry as fr

        floors = [{"floor_id": f.floor_id, "name": f.name, "icon": f.icon, "level": f.level}
                  for f in fr.async_get(hass).async_list_floors()]
    except ImportError:  # HA before 2024.4
        pass
    areas = [{"area_id": a.id, "name": a.name, "icon": a.icon, "floor_id": getattr(a, "floor_id", None)}
             for a in ar.async_get(hass).async_list_areas()]
    devices = {d.id: {"name": d.name_by_user or d.name, "area_id": d.area_id} for d in dr.async_get(hass).devices.values()}
    entities = []
    for e in er.async_get(hass).entities.values():
        if e.platform == DOMAIN and (e.unique_id or "").startswith("builder_"):
            continue  # own derived entities
        entities.append({
            "entity_id": e.entity_id, "device_id": e.device_id, "area_id": e.area_id, "platform": e.platform,
            "name": e.name or e.original_name, "hidden": e.hidden_by is not None, "disabled": e.disabled_by is not None,
            "category": e.entity_category.value if e.entity_category else None,
            "device_class": e.device_class or e.original_device_class,
            # main entity of its device (entity without own name), or an integration without entity names
            "main": not e.has_entity_name or not e.original_name,
        })
    known = {e["entity_id"] for e in entities}
    # entities without registry entry (YAML, persons, weather of some integrations)
    for st in hass.states.async_all():
        if st.entity_id not in known and not st.entity_id.startswith(("sensor.hapanel_", "binary_sensor.hapanel_")):
            entities.append({"entity_id": st.entity_id, "device_id": None, "area_id": None, "platform": None, "name": None,
                             "hidden": False, "disabled": False, "category": None,
                             "device_class": st.attributes.get("device_class")})
    states = {st.entity_id: {"state": st.state, "attributes": dict(st.attributes)} for st in hass.states.async_all()}
    return {"lang": hass.config.language or "en", "floors": floors, "areas": areas, "devices": devices,
            "entities": entities, "states": states, "resources": sorted(_resources(hass))}


def derived_ids(hass: HomeAssistant) -> set[str]:
    return {e.entity_id for e in er.async_get(hass).entities.values()
            if e.platform == DOMAIN and (e.unique_id or "").startswith("builder_")}


def _caps(hass: HomeAssistant) -> dict[str, Any] | None:
    """Capabilities of the display with the newest app (for the check)."""
    from .devices import get_hub

    best: tuple[str, dict[str, Any]] | None = None
    for dev in get_hub(hass).devices.values():
        caps = dev.get("capabilities")
        if isinstance(caps, dict) and isinstance(caps.get("cards"), dict):
            ver = str(dev.get("app_version") or "")
            if best is None or ver > best[0]:
                best = (ver, caps)
    return best[1] if best else None


def _summary(house: model.House) -> dict[str, Any]:
    return {
        "floors": [{"name": f.name, "rooms": [{"area_id": r.area_id, "name": r.name,
                                               "tiles": sum(len(v) for v in r.groups.values())} for r in f.rooms]}
                   for f in house.floors],
        "persons": len(house.persons), "weather": house.weather, "scenes": len(house.scenes),
        "transport": house.transport, "resources": sorted(house.resources),
    }


def build_config(hass: HomeAssistant, settings: dict[str, Any]) -> tuple[dict[str, Any], model.House, dict[str, Any]]:
    snap = snapshot(hass)
    house = model.build(snap, settings)
    cfg = render.render(house, settings, snap["states"], derived_ids(hass))
    return cfg, house, snap


def check(hass: HomeAssistant, cfg: dict[str, Any], url_path: str) -> dict[str, Any] | None:
    caps = _caps(hass)
    if caps is None:
        return None
    from . import analyzer

    tree = analyzer.analyze(cfg, url_path, caps, lang=hass.config.language)
    flat = analyzer._flatten(tree["tree"])
    return {"summary": tree.get("summary"), "findings": [{"where": f.get("where"), "message": f.get("message"),
                                                           "level": f.get("level")} for f in flat][:50]}


def _dashboard(hass: HomeAssistant, url_path: str):
    from .checker import lovelace_dashboards

    return lovelace_dashboards(hass).get(url_path)


async def async_generate(hass: HomeAssistant, force: bool = False) -> dict[str, Any]:
    """Generate and write the dashboard. Raises HomeAssistantError with a translation key on refusal."""
    store = get_store(hass)
    await store.async_load()
    s = store.settings
    url = s["url_path"]
    dash = _dashboard(hass, url)
    if dash is None:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="builder_no_dashboard",
                                 translation_placeholders={"url_path": url})
    from .checker import async_load_dashboard

    current = await async_load_dashboard(hass, url) or {}
    if current.get("views") and url not in store.generated and not force:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="builder_foreign_dashboard",
                                 translation_placeholders={"url_path": url})
    first = not s["built"]
    if first:
        s["built"] = True
        await store.async_save()
    if s["notices"]:
        from . import builder_entities

        await builder_entities.async_sync(hass)
    await _ensure_resources_loaded(hass)
    cfg, house, _snap = build_config(hass, s)
    result = check(hass, cfg, url)
    if current.get("views"):
        store.backups.insert(0, {"url_path": url, "config": current})
        del store.backups[KEEP_BACKUPS:]
    await dash.async_save(cfg)
    if url not in store.generated:
        store.generated.append(url)
    await store.async_save()
    return {"url_path": url, "views": len(cfg["views"]), "summary": _summary(house), "check": result}


async def async_restore(hass: HomeAssistant) -> dict[str, Any]:
    store = get_store(hass)
    await store.async_load()
    if not store.backups:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="builder_no_backup")
    b = store.backups.pop(0)
    dash = _dashboard(hass, b["url_path"])
    if dash is None:
        raise HomeAssistantError(translation_domain=DOMAIN, translation_key="builder_no_dashboard",
                                 translation_placeholders={"url_path": b["url_path"]})
    await dash.async_save(b["config"])
    await store.async_save()
    return {"url_path": b["url_path"], "backups": len(store.backups)}


# --- WebSocket (panel, admins only) ---

def _info(hass: HomeAssistant, store: BuilderStore) -> dict[str, Any]:
    snap = snapshot(hass)
    house = model.build(snap, store.settings)
    platforms = sorted({e["platform"] for e in snap["entities"] if e.get("platform") and not e.get("category")})
    return {
        "settings": store.settings, "defaults": DEFAULTS,
        "floors": snap["floors"], "areas": snap["areas"], "platforms": platforms,
        "resources": snap["resources"], "summary": _summary(house),
        "dashboard_exists": _dashboard(hass, store.settings["url_path"]) is not None,
        "generated": store.settings["url_path"] in store.generated, "backups": len(store.backups),
        "lang": snap["lang"],
    }


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/builder/get"})
@websocket_api.async_response
async def ws_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    store = get_store(hass)
    await store.async_load()
    await _ensure_resources_loaded(hass)
    connection.send_result(msg["id"], _info(hass, store))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/builder/save", vol.Required("settings"): dict})
@websocket_api.async_response
async def ws_save(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    store = get_store(hass)
    await store.async_load()
    built = store.settings["built"]
    store.settings = normalize({**store.settings, **msg["settings"], "built": built})
    await store.async_save()
    if built:
        from . import builder_entities

        await builder_entities.async_sync(hass)
    connection.send_result(msg["id"], _info(hass, store))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/builder/preview"})
@websocket_api.async_response
async def ws_preview(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    store = get_store(hass)
    await store.async_load()
    await _ensure_resources_loaded(hass)
    cfg, house, _ = build_config(hass, store.settings)
    connection.send_result(msg["id"], {"config": cfg, "summary": _summary(house),
                                       "check": check(hass, cfg, store.settings["url_path"])})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/builder/generate", vol.Optional("force", default=False): bool})
@websocket_api.async_response
async def ws_generate(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    try:
        result = await async_generate(hass, msg["force"])
    except HomeAssistantError as err:
        connection.send_error(msg["id"], err.translation_key or "failed", str(err))
        return
    store = get_store(hass)
    connection.send_result(msg["id"], {**result, "info": _info(hass, store)})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/builder/restore"})
@websocket_api.async_response
async def ws_restore(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    try:
        result = await async_restore(hass)
    except HomeAssistantError as err:
        connection.send_error(msg["id"], err.translation_key or "failed", str(err))
        return
    connection.send_result(msg["id"], {**result, "info": _info(hass, get_store(hass))})


@callback
def async_register(hass: HomeAssistant) -> None:
    for handler in (ws_get, ws_save, ws_preview, ws_generate, ws_restore):
        websocket_api.async_register_command(hass, handler)

    async def _build(call: ServiceCall) -> ServiceResponse:
        """Action hapanel.build_dashboard: generate the dashboard with the saved settings (admins)."""
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if user is None or not user.is_admin:
                raise Unauthorized(context=call.context)
        return await async_generate(hass, call.data.get("force", False))

    hass.services.async_register(DOMAIN, "build_dashboard", _build,
                                 schema=vol.Schema({vol.Optional("force", default=False): bool}),
                                 supports_response=SupportsResponse.OPTIONAL)
