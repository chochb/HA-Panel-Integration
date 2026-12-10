"""Compatibility helpers for Home Assistant registry API changes.

HA 2026.8 made device identifiers/connections unique per config entry and deprecated
``DeviceRegistry.async_get_device`` (stops working in 2027.8) as well as
``merge_connections`` (2027.9) and ``DeviceEntry.config_entries`` (2027.10).
HA 2026.9 added child devices that inherit the area of their parent device.
The helpers use the new APIs when available and fall back on older HA versions.
"""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import DOMAIN


def device_by_identifier(hass: HomeAssistant, identifier: tuple[str, str]) -> dr.DeviceEntry | None:
    """Return the device with this identifier (any config entry)."""
    reg = dr.async_get(hass)
    if hasattr(reg, "async_get_devices"):
        devices = reg.async_get_devices(identifiers={identifier})
        return devices[0] if devices else None
    return reg.async_get_device(identifiers={identifier})


def display_device(hass: HomeAssistant, dev_id: str) -> dr.DeviceEntry | None:
    """Return the device registry entry of a HA Panel display."""
    return device_by_identifier(hass, (DOMAIN, dev_id))


def add_connection(hass: HomeAssistant, device: dr.DeviceEntry, connection: tuple[str, str]) -> None:
    """Add a connection to a device, keeping the existing ones."""
    dr.async_get(hass).async_update_device(
        device.id, new_connections=set(device.connections) | {connection}
    )


def device_entry_ids(device: dr.DeviceEntry | None) -> set[str]:
    """Config entry ids of a device (one since HA 2026.8)."""
    if device is None:
        return set()
    if hasattr(device, "config_entry_id"):
        return {device.config_entry_id} if device.config_entry_id else set()
    return set(device.config_entries)


def device_area_id(hass: HomeAssistant, device) -> str | None:
    """Area of a device; a child device without own area inherits its parent's (HA 2026.9+)."""
    if device is None:
        return None
    effective = getattr(dr, "async_get_effective_area_id", None)
    if effective is not None:
        return effective(hass, device)
    return device.area_id


def entity_area_id(hass: HomeAssistant, entry: er.RegistryEntry | None) -> str | None:
    """Area of an entity: its own, else the (effective) area of its device."""
    if entry is None:
        return None
    if entry.area_id:
        return entry.area_id
    if not entry.device_id:
        return None
    return device_area_id(hass, dr.async_get(hass).async_get(entry.device_id))
