"""ab 3.1.8b3: adb-Port je Display (Vorgabe 5555; Glassworks gibt Netz-adb nur auf 5556 frei)."""

from __future__ import annotations

import asyncio

import pytest
from homeassistant.core import HomeAssistant

from custom_components.hapanel import adb, cards, installer, layout


@pytest.fixture(autouse=True)
def _clean_ports():
    adb.set_device_ports({})
    adb._SETUP_PORTS.clear()
    yield
    adb.set_device_ports({})
    adb._SETUP_PORTS.clear()


def test_valid_port() -> None:
    assert adb.valid_port(None) is None and adb.valid_port("") is None
    assert adb.valid_port(5555) is None  # Vorgabe wird nicht gespeichert
    assert adb.valid_port("5556") == 5556 and adb.valid_port(5556.0) == 5556
    for bad in (80, 70000, "abc"):
        with pytest.raises(ValueError):
            adb.valid_port(bad)


def test_port_for_order() -> None:
    assert adb.port_for("198.51.100.10") == 5555 and adb.port_for(None) == 5555
    adb.set_setup_port("198.51.100.10", 5557)
    assert adb.port_for("198.51.100.10") == 5557
    adb.set_device_ports({"198.51.100.10": 5556, "198.51.100.11": 5555})
    assert adb.port_for("198.51.100.10") == 5556  # Gerät vor Einrichtung
    assert adb.port_for("198.51.100.11") == 5555
    adb.set_setup_port("198.51.100.10", None)
    assert adb.setup_port("198.51.100.10") is None


async def test_port_open_uses_display_port(monkeypatch) -> None:
    seen = []

    async def _open(host, port):
        seen.append((host, port))
        raise OSError("closed")

    monkeypatch.setattr(asyncio, "open_connection", _open)
    adb.set_device_ports({"198.51.100.10": 5556})
    assert not await adb.async_port_open("198.51.100.10", timeout=1)
    assert not await adb.async_port_open("198.51.100.12", timeout=1)
    assert seen == [("198.51.100.10", 5556), ("198.51.100.12", 5555)]


def test_install_keeps_display_port() -> None:
    assert installer.START_RIGHTS[-1] == "setprop persist.adb.tcp.port 5555"
    assert installer._port_rights("198.51.100.10")[-1] == "setprop persist.adb.tcp.port 5555"
    adb.set_device_ports({"198.51.100.10": 5556})
    rights = installer._port_rights("198.51.100.10")
    assert rights[-1] == "setprop persist.adb.tcp.port 5556" and rights[:-1] == installer.START_RIGHTS[:-1]


def test_panel_only_never_copied() -> None:
    assert "adb_port" in layout.EXTRA and "adb_port" in cards.NEVER["settings"]


async def test_hub_setting_and_setup_port(hass: HomeAssistant, monkeypatch) -> None:
    from custom_components.hapanel.devices import DeviceError, get_hub

    async def _closed(_host, timeout=5.0):
        return False

    monkeypatch.setattr(adb, "async_port_open", _closed)
    hub = get_hub(hass)
    await hub.async_load()
    hub.devices["xl"] = {"name": "XL", "network": {"ip": "198.51.100.10"}, "screen": {}}
    assert hub.adb_port("xl") == 5555
    desc = layout.describe(hass, hub, "xl")["adb_port"]
    assert desc["value"] == 5555 and desc["min"] == 1024 and desc["max"] == 65535
    await layout.async_set(hass, hub, "xl", "adb_port", 5556)
    await hass.async_block_till_done()
    assert hub.devices["xl"]["adb_port"] == 5556 and hub.adb_port("xl") == 5556
    assert adb.port_for("198.51.100.10") == 5556
    with pytest.raises(ValueError):
        await layout.async_set(hass, hub, "xl", "adb_port", 22)
    # zurück auf die Vorgabe: Eintrag weg
    await layout.async_set(hass, hub, "xl", "adb_port", "")
    await hass.async_block_till_done()
    assert "adb_port" not in hub.devices["xl"] and adb.port_for("198.51.100.10") == 5555
    with pytest.raises(DeviceError):
        await hub.async_set_adb_port("unknown", 5556)
    assert "adb_port" in hub.ARCHIVE_KEYS
    assert layout.describe(hass, hub, "xl")["adb_port"]["value"] == 5555

    # Einrichtungsassistent: gewählter Port geht beim ersten Anmelden an das neue Gerät
    adb.set_setup_port("198.51.100.20", 5556)
    await hub.async_connected({"device_id": "neu", "name": "XL 2", "network": {"ip": "198.51.100.20"}}, lambda _p: None)
    await hass.async_block_till_done()
    assert hub.devices["neu"]["adb_port"] == 5556 and adb.port_for("198.51.100.20") == 5556
