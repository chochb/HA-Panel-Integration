"""Ideen aus Glassworks (3.2.0b1): Tasten-LEDs XL, Diagnose Speicher/CPU-Temperatur, adb befristet, Sprach-Timer."""

import asyncio

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.core import HomeAssistant  # noqa: E402

from tests.test_integration import _auto_custom, _no_approval, _setup  # noqa: E402,F401


async def _until(device, msg_id):
    for _ in range(30):
        msg = await device.receive_json()
        if msg.get("id") == msg_id and msg.get("type") == "result":
            return msg
    raise AssertionError(msg_id)


async def test_button_leds(hass: HomeAssistant, hass_ws_client) -> None:
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    reg = er.async_get(hass)
    device = await hass_ws_client(hass)
    hw = {"provides": ["start", "relay", "input"], "model": "Blake", "relays": 1, "leds": 4,
          "buttons": ["button_1", "button_2", "button_3", "button_4", "power", "input_1"]}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "xl", "app_version": "3.4b1", "hardware": hw})
    msg = await _until(device, 1)
    assert msg.get("success"), msg
    await hass.async_block_till_done()
    ids = [reg.async_get_entity_id("switch", "hapanel", f"xl_button_{i}_led") for i in range(1, 5)]
    assert all(ids), ids
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "xl",
                            "hw": {"relays": [False], "leds": [False, True, False, False]}})
    assert (await _until(device, 2))["success"]
    await hass.async_block_till_done()
    assert hass.states.get(ids[1]).state == "on" and hass.states.get(ids[0]).state == "off"
    task = hass.async_create_task(hass.services.async_call("switch", "turn_on", {"entity_id": ids[2]}, blocking=True))
    for _ in range(20):
        msg = await device.receive_json()
        if msg.get("event", {}).get("type") == "set_led":
            break
    ev = msg["event"]
    assert ev["led"] == 2 and ev["on"] is True
    await device.send_json({"id": 3, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    await asyncio.wait_for(task, 5)
    assert hass.states.get(ids[2]).state == "on"
    # X2 without LEDs: no LED entities
    assert reg.async_get_entity_id("switch", "hapanel", "xl_button_5_led") is None


async def test_storage_and_cpu_temp(hass: HomeAssistant, hass_ws_client) -> None:
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "3.4b1"})
    await device.receive_json()
    await hass.async_block_till_done()
    reg = er.async_get(hass)
    storage = reg.async_get_entity_id("sensor", "hapanel", "az_storage_free")
    cpu = reg.async_get_entity_id("sensor", "hapanel", "az_cpu_temp")
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "az",
                            "stats": {"storage_free": 3.4, "storage_total_gb": 11.9, "cpu_temp": 48.5, "thermal_status": 2}})
    assert (await _until(device, 2))["success"]
    await hass.async_block_till_done()
    assert hass.states.get(storage).state == "3.4" and hass.states.get(storage).attributes["storage_total_gb"] == 11.9
    st = hass.states.get(cpu)
    assert st.state == "48.5" and st.attributes["thermal_status"] == "moderate"


async def test_adb_time_limit(hass: HomeAssistant, monkeypatch) -> None:
    from datetime import timedelta

    from homeassistant.util import dt as dt_util
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    from custom_components.hapanel import installer
    from custom_components.hapanel.devices import get_hub

    hub = get_hub(hass)
    await hub.async_load()
    hub.devices["d1"] = {"name": "XL", "network": {"ip": "198.51.100.9"}}
    sent = []
    now = {"t": 1_000_000.0}
    import time as _time
    from types import SimpleNamespace

    from custom_components.hapanel import devices as dm

    monkeypatch.setattr(dm, "time", SimpleNamespace(time=lambda: now["t"], monotonic=_time.monotonic))

    def send(payload):
        sent.append(payload)
        if payload.get("request_id"):
            hass.loop.call_soon(hub.result, payload["request_id"], {"ok": True})

    async def port_open(_host, timeout=2.0):
        return True

    monkeypatch.setattr(installer.adb_mod, "async_port_open", port_open)
    hub.online["d1"] = send
    await hub.async_update_state("d1", None, adb={"enabled": False, "control": True})
    await hass.async_block_till_done()
    await hub.async_set_adb_minutes("d1", 10)
    await hub.async_set_adb_wanted("d1", True)
    assert hub.devices["d1"]["adb_until"] == now["t"] + 600
    sent.clear()
    now["t"] += 601
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=602))
    await hass.async_block_till_done()
    assert hub.devices["d1"]["adb_wanted"] is False and "adb_until" not in hub.devices["d1"]
    assert [p["enabled"] for p in sent if p["type"] == "set_adb"][:1] == [False]
    # 0 = no limit
    await hub.async_set_adb_minutes("d1", 0)
    await hub.async_set_adb_wanted("d1", True)
    assert "adb_until" not in hub.devices["d1"]
    # own adb port (another app controls it, e.g. Glassworks 5556) = no limit, a running one ends
    await hub.async_set_adb_minutes("d1", 10)
    assert "adb_until" in hub.devices["d1"]
    await hub.async_set_adb_port("d1", 5556)
    assert "adb_until" not in hub.devices["d1"]
    await hub.async_set_adb_wanted("d1", True)
    assert "adb_until" not in hub.devices["d1"]


def test_timer_message() -> None:
    from homeassistant.components import intent

    from custom_components.hapanel import assist_satellite

    sat = assist_satellite.VoiceSatellite.__new__(assist_satellite.VoiceSatellite)
    sat._timers = {}
    sent = []
    sat._send = sent.append
    t = intent.TimerInfo(id="t1", name="Nudeln", seconds=600, device_id="dev", start_hours=None, start_minutes=10,
                         start_seconds=None, created_at=0, updated_at=0, language="de")
    sat._on_timer(intent.TimerEventType.STARTED, t)
    assert sent[-1]["type"] == "voice_timer" and sent[-1]["event"] == "started"
    assert sent[-1]["timer"]["name"] == "Nudeln" and sent[-1]["timer"]["total"] == 600 and "t1" in sat._timers
    sat._on_timer(intent.TimerEventType.FINISHED, t)
    assert sent[-1]["event"] == "finished" and not sat._timers
