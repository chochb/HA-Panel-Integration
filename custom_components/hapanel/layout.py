"""Aufteilung der Einstellungen zwischen Geräteseite und Seitenleiste „HA Panel“ (ab 0.51.0, HP-091).

- BOTH: im Gerät und in der Seitenleiste (Softwareupdate, Bildschirmschoner, Modus, Theme, Titelleiste, Zoom, Diagnose).
- PANEL_ONLY: in der Seitenleiste; im Gerät ausgeblendet (Entitätsregister hidden_by=integration, HA zeigt sie dort
  eingeklappt unter „nicht angezeigte Entitäten“). Je Display und Eintrag schaltbar „auch im Gerät zeigen“
  (devices[id]["on_device"]). Die Entitäten bleiben voll nutzbar (Automationen, Dashboards).
Einmal ausgeblendet wird je Entität nur einmal (devices[id]["layout_done"]); blendet man sie in HA von Hand wieder ein,
bleibt das so. Andere Entitäten (Bildschirm, Relais, Sensoren …) bleiben unverändert im Gerät.
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import DOMAIN

PANEL_ONLY = (
    "adb", "restart_app", "reboot", "auto_brightness", "wake_on_proximity", "wake_on_touch", "screen_saver_delay",
    "lux_dark", "lux_bright", "dashboard", "reset_ignored", "problems", "home_on_wake",
)
BOTH = ("app_update", "screen_saver", "theme_mode", "theme", "header", "zoom")
DIAGNOSE = ("connected", "ram", "app_ram", "app_cpu", "loadavg")


def key_of(dev_id: str, unique_id: str) -> str | None:
    prefix = f"{dev_id}_"
    return unique_id[len(prefix):] if unique_id.startswith(prefix) else None


def on_device(dev: dict[str, Any]) -> list[str]:
    return [k for k in (dev.get("on_device") or []) if k in PANEL_ONLY]


@callback
def entities(hass: HomeAssistant, dev_id: str) -> dict[str, str]:
    """{Schlüssel: entity_id} der Entitäten dieses Displays (Relais/Eingänge mit Nummer: relay_1 …)."""
    device = dr.async_get(hass).async_get_device(identifiers={(DOMAIN, dev_id)})
    if device is None:
        return {}
    out: dict[str, str] = {}
    for e in er.async_entries_for_device(er.async_get(hass), device.id, include_disabled_entities=False):
        if e.platform == DOMAIN and (k := key_of(dev_id, e.unique_id)):
            out[k] = e.entity_id
    return out


@callback
def apply_entity(hass: HomeAssistant, hub: Any, dev_id: str, entity_id: str | None, unique_id: str | None) -> None:
    """Beim Anlegen einer Entität: PANEL_ONLY einmalig im Gerät ausblenden (außer „auch im Gerät zeigen“)."""
    if not entity_id or not unique_id:
        return
    key = key_of(dev_id, unique_id)
    dev = hub.devices.get(dev_id)
    if key not in PANEL_ONLY or dev is None:
        return
    done = dev.setdefault("layout_done", [])
    if key in done:
        return
    done.append(key)
    hub._save()
    if key in on_device(dev):
        return
    reg = er.async_get(hass)
    ent = reg.async_get(entity_id)
    if ent is not None and ent.hidden_by is None:
        reg.async_update_entity(entity_id, hidden_by=er.RegistryEntryHider.INTEGRATION)


@callback
def set_shown(hass: HomeAssistant, hub: Any, dev_id: str, key: str, show: bool) -> None:
    """Schalter „auch im Gerät zeigen“ der Seitenleiste."""
    dev = hub.devices[dev_id]
    keys = set(on_device(dev))
    keys.add(key) if show else keys.discard(key)
    dev["on_device"] = sorted(keys)
    done = dev.setdefault("layout_done", [])
    if key not in done:
        done.append(key)
    hub._save()
    entity_id = entities(hass, dev_id).get(key)
    reg = er.async_get(hass)
    ent = reg.async_get(entity_id) if entity_id else None
    if ent is None:
        return
    if show and ent.hidden_by == er.RegistryEntryHider.INTEGRATION:
        reg.async_update_entity(entity_id, hidden_by=None)
    elif not show and ent.hidden_by is None:
        reg.async_update_entity(entity_id, hidden_by=er.RegistryEntryHider.INTEGRATION)
