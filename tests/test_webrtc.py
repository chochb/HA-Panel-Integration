"""ab 3.3.4b3: WebRTC für Kameras je Display (App 3.4.12b3): Einstellung, Auftrag, Modulzustand, Umschalten am Display."""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant

from custom_components.hapanel.devices import DeviceError, DeviceHub, webrtc_enabled


def _hub(hass: HomeAssistant) -> tuple[DeviceHub, list]:
    hub = DeviceHub.__new__(DeviceHub)
    hub.hass = hass
    hub.devices = {"d1": {"name": "Küche"}}
    hub.online = {}
    hub.sendspin = {}
    hub.webrtc = {}
    hub.conn = None
    hub.health = {}
    hub.bt_proxy = {}
    sent: list = []
    hub.online["d1"] = sent.append

    async def _load() -> None:
        return None

    hub.async_load = _load
    hub._save = lambda: None
    return hub, sent


def test_default_off() -> None:
    assert webrtc_enabled({}) is False
    assert webrtc_enabled({"webrtc": "yes"}) is False
    assert webrtc_enabled({"webrtc": {"enabled": True}}) is True


async def test_set_sends_and_stores(hass: HomeAssistant) -> None:
    hub, sent = _hub(hass)
    await hub.async_set_webrtc("d1", enabled=True)
    assert hub.devices["d1"]["webrtc"] == {"enabled": True}
    assert sent[-1] == {"type": "set_webrtc", "enabled": True}
    await hub.async_set_webrtc("d1", action="download")
    assert sent[-1] == {"type": "set_webrtc", "enabled": True, "action": "download"}
    await hub.async_set_webrtc("d1", enabled=False)
    assert hub.devices["d1"]["webrtc"] == {"enabled": False}
    assert sent[-1] == {"type": "set_webrtc", "enabled": False}
    assert hub.webrtc_config("d1") == {"enabled": False}
    with pytest.raises(DeviceError):
        await hub.async_set_webrtc("nope", enabled=True)
    hub.online.clear()
    with pytest.raises(DeviceError):
        await hub.async_set_webrtc("d1", action="delete")
    await hub.async_set_webrtc("d1", enabled=True)  # offline: nur speichern
    assert webrtc_enabled(hub.devices["d1"])


async def test_state_from_display(hass: HomeAssistant) -> None:
    hub, _ = _hub(hass)
    await hub.async_update_state("d1", None, webrtc={"want": True, "module": "ready", "size_mb": 12.34})
    assert webrtc_enabled(hub.devices["d1"]) and hub.devices["d1"]["webrtc_seen"]
    assert hub.webrtc["d1"] == {"module": "ready", "size_mb": 12.3, "error": ""}
    await hub.async_update_state("d1", None, webrtc={"want": False, "module": "weird"})
    assert not webrtc_enabled(hub.devices["d1"])
    assert hub.webrtc["d1"]["module"] == "missing"
