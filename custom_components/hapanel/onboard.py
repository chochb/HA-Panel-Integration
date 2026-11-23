"""Neue Displays einrichten (ab 0.21.0): ShellyElevate-Displays ohne HA Panel als Reparatur melden.

Für jedes Display der Integration shellyelevateintegration, zu dem es kein HA-Panel-Gerät gibt (Zuordnung über MAC,
sonst IP), legt die Integration die Reparatur „HA Panel einrichten“ an (Entscheidung 21.11.2026: automatisch;
nicht gewünschte Displays ignorieren). Der Dialog:
1. adb: Ist „ADB verwenden“ bei ShellyElevate aus, nach Bestätigung einschalten und den Eintrag neu laden
   (ShellyElevate lädt nur über den eigenen Optionsdialog selbst neu)
2. Dashboard wählen (Vorschlag: Dashboard mit dem Namen des Bereichs)
3. Installieren wie hapanel.install: APK, ShellyElevate auf „HA Panel anzeigen“, Zugang und Schlüssel
Nach der Installation ruht die Meldung eine Stunde (SETUP_TTL); meldet sich die App an, entfällt sie.

Ab 0.35.0 (HP-038) auch ohne ShellyElevate: Wall Displays der HA-Integration „shelly“ (Kandidaten) ohne HA Panel und ohne
ShellyElevate-Eintrag bekommen die Reparatur „HA Panel einrichten (ohne ShellyElevate)“ (setup_flow.py); weitere Displays
per IP über die Optionen der Integration.
"""

from __future__ import annotations

import asyncio
import time
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar, device_registry as dr, issue_registry as ir

from .const import DOMAIN
from .devices import SETUP_TTL
from .elevate import ELEVATE_DOMAIN, _mac

ISSUE_PREFIX = "setup_"
SHELLY_PREFIX = "setup_shelly_"
SHELLY_DOMAIN = "shelly"
OPT_ADB = "adb"
_RECENT: dict[str, float] = {}  # ShellyElevate-Eintrag -> Zeitpunkt der Installation


def displays(hass: HomeAssistant) -> list[ConfigEntry]:
    """Display-Einträge von ShellyElevate (ohne den Eintrag „panel“)."""
    return [e for e in hass.config_entries.async_entries(ELEVATE_DOMAIN) if e.data.get("host") and not e.data.get("panel") and not e.disabled_by]


def se_device(hass: HomeAssistant, entry: ConfigEntry) -> dr.DeviceEntry | None:
    devices = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
    mac = dr.format_mac(entry.data.get("mac") or "") if entry.data.get("mac") else ""
    return next((d for d in devices if mac and (dr.CONNECTION_NETWORK_MAC, mac) in d.connections), devices[0] if devices else None)


def display_title(hass: HomeAssistant, entry: ConfigEntry) -> str:
    dev = se_device(hass, entry)
    name = (dev.name_by_user or dev.name) if dev else None
    area = ar.async_get(hass).async_get_area(dev.area_id) if dev and dev.area_id else None
    base = name or entry.title
    return f"{base} ({area.name})" if area and area.name not in base else base


def area_name(hass: HomeAssistant, entry: ConfigEntry) -> str | None:
    dev = se_device(hass, entry)
    area = ar.async_get(hass).async_get_area(dev.area_id) if dev and dev.area_id else None
    return area.name if area else None


def has_panel(hub: Any, entry: ConfigEntry) -> bool:
    mac = dr.format_mac(entry.data.get("mac") or "") if entry.data.get("mac") else ""
    return has_panel_at(hub, entry.data.get("host"), mac)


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
    """Wall Displays der Integration „shelly“ ohne ShellyElevate-Eintrag (Kandidaten für HA Panel ohne ShellyElevate).

    Je Kandidat: entry_id, host, mac, title, area. Displays mit ShellyElevate laufen über die Reparatur „HA Panel einrichten“.
    """
    se_hosts = {e.data.get("host") for e in displays(hass)}
    se_macs = {dr.format_mac(e.data["mac"]) for e in displays(hass) if e.data.get("mac")}
    reg, areas = dr.async_get(hass), ar.async_get(hass)
    out: list[dict[str, Any]] = []
    for entry in hass.config_entries.async_entries(SHELLY_DOMAIN):
        host = entry.data.get("host")
        if entry.disabled_by or not host or host in se_hosts:
            continue
        dev = next((d for d in dr.async_entries_for_config_entry(reg, entry.entry_id) if _is_wall_display(d)), None)
        if dev is None:
            continue
        mac = _dev_mac(dev)
        if mac and mac in se_macs:
            continue
        area = areas.async_get_area(dev.area_id) if dev.area_id else None
        name = dev.name_by_user or dev.name or entry.title
        out.append({"entry_id": entry.entry_id, "host": host, "mac": mac, "area": area.name if area else None,
                    "title": f"{name} ({area.name})" if area and area.name not in name else name})
    return out


def adb_of(entry: ConfigEntry | None) -> Any:
    return getattr(getattr(entry, "runtime_data", None), "adb", None) if entry else None


def mark_installed(entry_id: str) -> None:
    _RECENT[entry_id] = time.monotonic()


@callback
def async_sync(hass: HomeAssistant) -> None:
    """Meldungen „HA Panel einrichten“ an den Bestand anpassen."""
    from .devices import get_hub

    hub = get_hub(hass)
    wanted: set[str] = set()
    for entry in displays(hass):
        if entry.disabled_by or has_panel(hub, entry):
            continue
        if time.monotonic() - _RECENT.get(entry.entry_id, -1e9) < SETUP_TTL:
            continue
        iid = f"{ISSUE_PREFIX}{entry.entry_id}"
        wanted.add(iid)
        ir.async_create_issue(
            hass, DOMAIN, iid, is_fixable=True, is_persistent=False, severity=ir.IssueSeverity.WARNING,
            translation_key="setup_display",
            translation_placeholders={"display": display_title(hass, entry), "ip": entry.data.get("host") or "?"},
            data={"entry_id": entry.entry_id},
        )
    # ohne ShellyElevate (ab 0.35.0, HP-038)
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


async def async_enable_adb(hass: HomeAssistant, entry: ConfigEntry, wait: float = 30) -> bool:
    """„ADB verwenden“ bei ShellyElevate einschalten, Eintrag neu laden, auf den adb-Zugang warten."""
    if adb_of(entry) is not None:
        return True
    hass.config_entries.async_update_entry(entry, options={**entry.options, OPT_ADB: True})
    await hass.config_entries.async_reload(entry.entry_id)
    end = time.monotonic() + wait
    while time.monotonic() < end:
        current = hass.config_entries.async_get_entry(entry.entry_id)
        if adb_of(current) is not None:
            return True
        await asyncio.sleep(1)
    return False
