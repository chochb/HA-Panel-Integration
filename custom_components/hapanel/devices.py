"""Angemeldete Displays (HA Panel) und Vorschau-Aufträge.

Die App meldet sich über ihre bestehende WebSocket-Verbindung zu HA an
(``hapanel/device/subscribe``) und erhält darüber Aufträge. Ergebnisse schickt sie
mit ``hapanel/device/render_result`` zurück. Absicherung der Geräte folgt mit der
Vollintegration; bis dahin kann sich jeder angemeldete HA-Benutzer als Display melden.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import Any
import uuid

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DATA_DEVICES, DEVICES_STORAGE_KEY, STORAGE_VERSION

PREVIEW_TIMEOUT = 25.0


class DeviceHub:
    """Geräteliste (gespeichert) und Verbindungen der gerade verbundenen Geräte."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._store: Store = Store(hass, STORAGE_VERSION, DEVICES_STORAGE_KEY)
        self.devices: dict[str, dict[str, Any]] = {}
        self.online: dict[str, Callable[[dict[str, Any]], None]] = {}
        self._pending: dict[str, asyncio.Future] = {}
        self._loaded = False

    async def async_load(self) -> None:
        if self._loaded:
            return
        data = await self._store.async_load() or {}
        self.devices = data.get("devices", {})
        self._loaded = True

    def _save(self) -> None:
        self._store.async_delay_save(lambda: {"devices": self.devices}, 5)

    async def async_connected(self, info: dict[str, Any], send: Callable[[dict[str, Any]], None]) -> None:
        await self.async_load()
        dev_id = info["device_id"]
        entry = {**self.devices.get(dev_id, {}), **info, "last_seen": dt_util.utcnow().isoformat()}
        self.devices[dev_id] = entry
        self.online[dev_id] = send
        self._save()

    def disconnected(self, dev_id: str, send: Callable[[dict[str, Any]], None]) -> None:
        if self.online.get(dev_id) is send:
            self.online.pop(dev_id)
            if dev_id in self.devices:
                self.devices[dev_id]["last_seen"] = dt_util.utcnow().isoformat()
                self._save()

    async def async_list(self) -> list[dict[str, Any]]:
        await self.async_load()
        return [
            {**d, "online": dev_id in self.online}
            for dev_id, d in sorted(self.devices.items(), key=lambda kv: kv[1].get("name", kv[0]))
        ]

    async def async_request(self, dev_id: str, payload: dict[str, Any], timeout: float = PREVIEW_TIMEOUT) -> dict[str, Any]:
        """Auftrag an ein verbundenes Gerät schicken und auf das Ergebnis warten."""
        send = self.online.get(dev_id)
        if send is None:
            raise LookupError("Gerät ist nicht verbunden")
        req_id = uuid.uuid4().hex
        fut: asyncio.Future = self.hass.loop.create_future()
        self._pending[req_id] = fut
        try:
            send({**payload, "request_id": req_id})
            return await asyncio.wait_for(fut, timeout)
        finally:
            self._pending.pop(req_id, None)

    def result(self, req_id: str, data: dict[str, Any]) -> bool:
        fut = self._pending.get(req_id)
        if fut is None or fut.done():
            return False
        fut.set_result(data)
        return True


def get_hub(hass: HomeAssistant) -> DeviceHub:
    if DATA_DEVICES not in hass.data:
        hass.data[DATA_DEVICES] = DeviceHub(hass)
    return hass.data[DATA_DEVICES]
