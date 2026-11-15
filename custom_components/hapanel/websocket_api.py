"""WebSocket-Befehle des Panel-Builders.

Lesen und Schreiben der Dashboards übernimmt das Frontend über die offiziellen
Lovelace-Befehle. Hier liegen nur Prüfung, Bereinigung und Sicherungen.
"""

from __future__ import annotations

from typing import Any
import uuid

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import analyzer
from .const import BACKUPS_PER_DASHBOARD, DATA_CAPS, DATA_STORE, STORAGE_KEY, STORAGE_VERSION


@callback
def async_register(hass: HomeAssistant) -> None:
    """Befehle registrieren."""
    for handler in (ws_capabilities, ws_analyze, ws_apply, ws_backup_save, ws_backup_list, ws_backup_get):
        websocket_api.async_register_command(hass, handler)


async def _caps(hass: HomeAssistant) -> dict[str, Any]:
    if DATA_CAPS not in hass.data:
        hass.data[DATA_CAPS] = await hass.async_add_executor_job(analyzer.load_capabilities)
    return hass.data[DATA_CAPS]


def _store(hass: HomeAssistant) -> Store:
    if DATA_STORE not in hass.data:
        hass.data[DATA_STORE] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
    return hass.data[DATA_STORE]


async def _backups(hass: HomeAssistant) -> list[dict[str, Any]]:
    data = await _store(hass).async_load() or {}
    return list(data.get("backups", []))


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/capabilities"})
@websocket_api.async_response
async def ws_capabilities(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Fähigkeitsliste der App."""
    connection.send_result(msg["id"], await _caps(hass))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/analyze",
        vol.Required("config"): dict,
        vol.Optional("url_path"): vol.Any(str, None),
    }
)
@websocket_api.async_response
async def ws_analyze(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Dashboard-Konfiguration prüfen."""
    caps = await _caps(hass)
    connection.send_result(msg["id"], analyzer.analyze(msg["config"], msg.get("url_path"), caps))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/apply",
        vol.Required("config"): dict,
        vol.Required("targets"): [[vol.Any(str, int)]],
    }
)
@callback
def ws_apply(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Bereinigte Konfiguration berechnen (speichert nichts)."""
    connection.send_result(msg["id"], {"config": analyzer.apply_removals(msg["config"], msg["targets"])})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "hapanel/backup/save",
        vol.Required("url_path"): str,
        vol.Required("config"): dict,
        vol.Optional("title", default=""): str,
        vol.Optional("reason", default=""): str,
    }
)
@websocket_api.async_response
async def ws_backup_save(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Sicherung anlegen; je Dashboard bleiben die neuesten Einträge erhalten."""
    backups = await _backups(hass)
    entry = {
        "id": uuid.uuid4().hex,
        "url_path": msg["url_path"],
        "title": msg["title"],
        "reason": msg["reason"],
        "created": dt_util.utcnow().isoformat(),
        "config": msg["config"],
    }
    backups.append(entry)
    same = [b for b in backups if b["url_path"] == msg["url_path"]]
    drop = {b["id"] for b in same[:-BACKUPS_PER_DASHBOARD]}
    backups = [b for b in backups if b["id"] not in drop]
    await _store(hass).async_save({"backups": backups})
    connection.send_result(msg["id"], {"id": entry["id"], "created": entry["created"]})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/backup/list", vol.Optional("url_path"): str})
@websocket_api.async_response
async def ws_backup_list(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Sicherungen ohne Inhalt, neueste zuerst."""
    backups = await _backups(hass)
    if msg.get("url_path"):
        backups = [b for b in backups if b["url_path"] == msg["url_path"]]
    result = [{k: v for k, v in b.items() if k != "config"} for b in reversed(backups)]
    connection.send_result(msg["id"], result)


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "hapanel/backup/get", vol.Required("backup_id"): str})
@websocket_api.async_response
async def ws_backup_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Eine Sicherung mit Inhalt."""
    for b in await _backups(hass):
        if b["id"] == msg["backup_id"]:
            connection.send_result(msg["id"], b)
            return
    connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Sicherung nicht gefunden")
