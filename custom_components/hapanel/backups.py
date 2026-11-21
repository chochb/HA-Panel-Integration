"""Sicherungen von Dashboards vor Änderungen durch Reparaturen (Store hapanel.backups)."""

from __future__ import annotations

from typing import Any
import uuid

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import BACKUPS_PER_DASHBOARD, DATA_STORE, STORAGE_KEY, STORAGE_VERSION


def _store(hass: HomeAssistant) -> Store:
    if DATA_STORE not in hass.data:
        hass.data[DATA_STORE] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
    return hass.data[DATA_STORE]


async def async_backups(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Alle Sicherungen (älteste zuerst)."""
    data = await _store(hass).async_load() or {}
    return list(data.get("backups", []))


async def async_save_backup(hass: HomeAssistant, url_path: str, config: dict[str, Any], title: str, reason: str) -> dict[str, Any]:
    """Sicherung anlegen; je Dashboard bleiben die neuesten Einträge erhalten."""
    backups = await async_backups(hass)
    entry = {
        "id": uuid.uuid4().hex,
        "url_path": url_path,
        "title": title,
        "reason": reason,
        "created": dt_util.utcnow().isoformat(),
        "config": config,
    }
    backups.append(entry)
    same = [b for b in backups if b["url_path"] == url_path]
    drop = {b["id"] for b in same[:-BACKUPS_PER_DASHBOARD]}
    backups = [b for b in backups if b["id"] not in drop]
    await _store(hass).async_save({"backups": backups})
    return entry
