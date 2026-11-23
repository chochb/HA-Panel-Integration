"""Gemeinsame Basis der Display-Entitäten."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import elevate
from .const import DOMAIN, SIGNAL_DEVICE_UPDATE, SIGNAL_NEW_DEVICE, SIGNAL_PROVIDERS
from .devices import DeviceHub, get_hub


class DisplayEntity(Entity):
    """Entität eines Wanddisplays (HA Panel)."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    # Funktion (elevate.FUNCTIONS), zu der die Entität gehört; None = immer vorhanden (HP-036)
    _function: str | None = None

    def __init__(self, hub: DeviceHub, dev_id: str, key: str) -> None:
        self.hub = hub
        self.dev_id = dev_id
        self._attr_unique_id = f"{dev_id}_{key}"
        self._attr_translation_key = key
        dev = hub.devices.get(dev_id, {})
        info: dict[str, Any] = {
            "identifiers": {(DOMAIN, dev_id)},
            "name": (dev.get("name") or dev_id).split(" · ")[0],
            "manufacturer": "HA Panel",
            "model": dev.get("model"),
            "sw_version": dev.get("app_version"),
        }
        # MAC des Displays (ab App 0.95). HA führt Geräte verschiedener Integrationen nicht mehr zusammen (seit 2026.8);
        # der Verweis auf das ShellyElevate-Gerät desselben Displays läuft deshalb über „verbunden über“.
        mac = ((dev.get("network") or {}).get("mac") or "").strip()
        if mac:
            info["connections"] = {(dr.CONNECTION_NETWORK_MAC, dr.format_mac(mac))}
        linked = elevate.find_device(hub.hass, dev)
        if linked is not None:
            # Name und Bereich vom ShellyElevate-Gerät ableiten (ab 0.21.4): „<Name> HA Panel“ statt Modellname der App.
            # Gilt für den Gerätenamen der Integration; ein von Hand vergebener Name (name_by_user) bleibt.
            se_name = linked.name_by_user or linked.name
            if se_name:
                info["name"] = f"{se_name} HA Panel"
            area = ar.async_get(hub.hass).async_get_area(linked.area_id) if linked.area_id else None
            if area is not None:
                info["suggested_area"] = area.name
            if "via_device_id" in getattr(DeviceInfo, "__annotations__", {}):
                info["via_device_id"] = linked.id
            elif linked.identifiers:  # HA vor 2026.8
                info["via_device"] = next(iter(linked.identifiers))
        self._attr_device_info = DeviceInfo(**info)

    @property
    def dev(self) -> dict[str, Any]:
        return self.hub.devices.get(self.dev_id, {})

    async def async_added_to_hass(self) -> None:
        for signal in (SIGNAL_DEVICE_UPDATE, f"{SIGNAL_DEVICE_UPDATE}_result"):
            self.async_on_remove(async_dispatcher_connect(self.hass, signal, self._on_update))

    @callback
    def _on_update(self, dev_id: str) -> None:
        if dev_id == self.dev_id:
            self.async_write_ha_state()


class HwEntity(DisplayEntity):
    """Hardware des Displays ohne ShellyElevate (ab 0.36.0, HP-039/HP-040); Zustand meldet die App per „hw“."""

    @property
    def _hw(self) -> dict[str, Any]:
        return self.hub.hw.get(self.dev_id) or {}

    @property
    def _info(self) -> dict[str, Any]:
        hw = self.dev.get("hardware")
        return hw if isinstance(hw, dict) else {}


def hw_relays(hub: DeviceHub, dev_id: str) -> int:
    """Anzahl Relais laut App (hardware.relays)."""
    hw = (hub.devices.get(dev_id) or {}).get("hardware")
    return int(hw.get("relays") or 0) if isinstance(hw, dict) else 0


def hw_buttons(hub: DeviceHub, dev_id: str) -> list[str]:
    """Ereignisquellen laut App (hardware.buttons): button_1…button_4, power, input_1."""
    hw = (hub.devices.get(dev_id) or {}).get("hardware")
    return [b for b in (hw.get("buttons") or []) if isinstance(b, str)] if isinstance(hw, dict) else []


# ab 0.36.0 (HP-039/HP-040): Funktionen, deren Entitäten nur mit ausdrücklichem Anbieter HA Panel entstehen
# (ältere Apps melden sie nicht; ohne Angaben würden sonst dauerhaft nicht verfügbare Entitäten angelegt)
STRICT = frozenset({"lux", "proximity", "temperature", "humidity", "relay", "input"})


def provided(hub: DeviceHub, dev_id: str, function: str | None) -> bool:
    """Gehört die Funktion auf diesem Display zu HA Panel? Ohne bekannte Anbieter (ältere App, noch nie geprüft): ja."""
    if function is None:
        return True
    providers = (hub.devices.get(dev_id) or {}).get("providers")
    if not isinstance(providers, dict):
        return function not in STRICT
    return providers.get(function) == "hapanel"


async def async_setup_display_platform(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
    factory: Callable[[DeviceHub, str], list[Entity]],
) -> None:
    """Entitäten für bekannte Displays anlegen und für neu angemeldete nachziehen.

    Ab 0.30.0 (HP-036): nur Entitäten, deren Funktion HA Panel bereitstellt (provided). Ändern sich die Anbieter eines
    Displays (SIGNAL_PROVIDERS), werden fehlende angelegt und nicht mehr bereitgestellte aus dem Entitätsregister
    entfernt; beim erneuten Anlegen bleibt die Entitäts-ID (gleiche unique_id).
    """
    hub = get_hub(hass)
    await hub.async_load()
    domain = getattr(factory, "__module__", "").rsplit(".", 1)[-1]
    added: set[str] = set()

    @callback
    def _sync(dev_id: str, initial: bool = False) -> None:
        new: list[Entity] = []
        reg = er.async_get(hass)
        for ent in factory(hub, dev_id):
            uid = ent.unique_id
            if provided(hub, dev_id, ent._function):
                if uid not in added:
                    added.add(uid)
                    new.append(ent)
            else:
                added.discard(uid)
                entity_id = reg.async_get_entity_id(domain, DOMAIN, uid) if domain else None
                if entity_id:
                    reg.async_remove(entity_id)
        if new:
            async_add_entities(new)

    for dev_id in list(hub.devices):
        _sync(dev_id, True)
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_NEW_DEVICE, _sync))
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_PROVIDERS, _sync))
