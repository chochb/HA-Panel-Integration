"""ab 3.3.3b2/b3: Sendspin-Player je Display (App 3.4.11b2): Einstellungen, Auftrag, Zustandsmeldung."""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant

from custom_components.hapanel import devices
from custom_components.hapanel.devices import DeviceError, DeviceHub, sendspin_settings


def _hub(hass: HomeAssistant) -> tuple[DeviceHub, list]:
    hub = DeviceHub.__new__(DeviceHub)
    hub.hass = hass
    hub.devices = {"d1": {"name": "Küche"}}
    hub.online = {}
    hub.sendspin = {}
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


def test_settings_defaults_and_types() -> None:
    assert sendspin_settings({}) == {"enabled": False, "unpaired": False, "server": ""}
    assert sendspin_settings({"sendspin": {"enabled": True, "server": 5, "unpaired": "x"}}) == \
        {"enabled": True, "unpaired": False, "server": ""}


async def test_set_sends_and_stores_only_changes(hass: HomeAssistant, monkeypatch) -> None:
    monkeypatch.setattr(devices, "display_name", lambda *a, **k: "Küche")
    hub, sent = _hub(hass)
    await hub.async_set_sendspin("d1", enabled=True, server=" 192.168.1.5:8927 ")
    assert hub.devices["d1"]["sendspin"] == {"enabled": True, "server": "192.168.1.5:8927"}
    assert sent[-1] == {"type": "set_sendspin", "enabled": True, "unpaired": False, "server": "192.168.1.5:8927", "name": "Küche"}
    hub.sendspin["d1"] = {"status": "Bereit"}
    await hub.async_set_sendspin("d1", enabled=False, server="")
    assert "sendspin" not in hub.devices["d1"] and "d1" not in hub.sendspin
    with pytest.raises(DeviceError):
        await hub.async_set_sendspin("d1", server="bad host")
    with pytest.raises(DeviceError):
        await hub.async_set_sendspin("d1", server="http://host")
    with pytest.raises(DeviceError):
        await hub.async_set_sendspin("nope", enabled=True)
