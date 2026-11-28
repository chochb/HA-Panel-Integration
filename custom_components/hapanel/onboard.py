"""Neue Displays einrichten (ab 0.21.0; stand-alone ab 0.38.0).

Wall Displays der HA-Integration „shelly“ (Kandidaten, nur IP/MAC) ohne HA Panel bekommen die Reparatur „HA Panel
einrichten“ (setup_flow.py); weitere Displays per IP über die Optionen der Integration. Nach der Installation ruht die
Meldung eine Stunde (SETUP_TTL); meldet sich die App an, entfällt sie.
"""

from __future__ import annotations

import time
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar, device_registry as dr, issue_registry as ir

from .const import DOMAIN
from .devices import SETUP_TTL

ISSUE_PREFIX = "setup_"
SHELLY_PREFIX = "setup_shelly_"
SHELLY_DOMAIN = "shelly"
_RECENT: dict[str, float] = {}  # Kandidat (Eintrag bzw. IP) -> Zeitpunkt der Installation


def _mac(net: dict[str, Any]) -> str:
    mac = (net.get("mac") or "").strip()
    return dr.format_mac(mac) if mac else ""


def has_panel_at(hub: Any, host: str | None, mac: str = "") -> bool:
    """Gibt es ein HA-Panel-Gerät mit dieser IP bzw. MAC?"""
    for dev in hub.devices.values():
        net = dev.get("network") or {}
        if (mac and _mac(net) == mac) or (host and net.get("ip") == host):
            return True
    return False


def _is_wall_display(device: dr.DeviceEntry) -> bool:
    text = f"{device.model or ''} {getattr(device, 'model_id', None) or ''}".lower()
    return "wall display" in text or "sawd" in text


def _dev_mac(device: dr.DeviceEntry) -> str:
    return next((dr.format_mac(v) for k, v in device.connections if k == dr.CONNECTION_NETWORK_MAC), "")


def candidates(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Wall Displays der Integration „shelly“ (Kandidaten für HA Panel). Je Kandidat: entry_id, host, mac, title, area."""
    reg, areas = dr.async_get(hass), ar.async_get(hass)
    out: list[dict[str, Any]] = []
    for entry in hass.config_entries.async_entries(SHELLY_DOMAIN):
        host = entry.data.get("host")
        if entry.disabled_by or not host:
            continue
        dev = next((d for d in dr.async_entries_for_config_entry(reg, entry.entry_id) if _is_wall_display(d)), None)
        if dev is None:
            continue
        mac = _dev_mac(dev)
        area = areas.async_get_area(dev.area_id) if dev.area_id else None
        name = dev.name_by_user or dev.name or entry.title
        out.append({"entry_id": entry.entry_id, "host": host, "mac": mac, "area": area.name if area else None,
                    "title": f"{name} ({area.name})" if area and area.name not in name else name})
    return out


def mark_installed(entry_id: str) -> None:
    _RECENT[entry_id] = time.monotonic()


@callback
def async_sync(hass: HomeAssistant) -> None:
    """Meldungen „HA Panel einrichten“ an den Bestand anpassen."""
    from .devices import get_hub

    hub = get_hub(hass)
    wanted: set[str] = set()
    for cand in candidates(hass):
        if has_panel_at(hub, cand["host"], cand["mac"]):
            continue
        if any(time.monotonic() - _RECENT.get(k, -1e9) < SETUP_TTL for k in (cand["entry_id"], cand["host"])):
            continue
        iid = f"{SHELLY_PREFIX}{cand['entry_id']}"
        wanted.add(iid)
        ir.async_create_issue(
            hass, DOMAIN, iid, is_fixable=True, is_persistent=False, severity=ir.IssueSeverity.WARNING,
            translation_key="setup_standalone",
            translation_placeholders={"display": cand["title"], "ip": cand["host"]},
            data={"shelly_entry_id": cand["entry_id"]},
        )
    for domain, iid in list(ir.async_get(hass).issues):
        if domain == DOMAIN and iid.startswith(ISSUE_PREFIX) and iid not in wanted:
            ir.async_delete_issue(hass, DOMAIN, iid)
    # ab 0.53.0 (HP-088): Wechsel von Shelly abschließen (migrate.py)
    from . import migrate

    migrate.async_sync(hass)
