"""Diagnose-Download (ab 3.0.1b6, Debug-Strategie Stufe 1): App-Bericht, Selbsttest, Verlauf, Anonymisierung."""

from __future__ import annotations

import asyncio
import json

from homeassistant.core import HomeAssistant

from custom_components.hapanel import diagnostics, redact
from custom_components.hapanel.devices import get_hub

from test_integration import _auto_custom, _no_approval, _setup  # noqa: F401

PRIVATE = ("192.168.1.20", "AA:BB:CC:01:02:03", "max@example.com", "homeassistant.local", "fe80::1c2d:3eff:fe4a:5b6c",
           "Wohnzimmer Display", "0123456789abcdef0123456789abcdef")


def test_redact_text() -> None:
    assert redact.text("connect 192.168.1.20:8123 failed") == "connect <ip>:8123 failed"
    assert redact.text("via fe80::1c2d:3eff:fe4a:5b6c ok") == "via <ip> ok"
    assert redact.text("wlan AA:bb:cc:01:02:03") == "wlan <mac>"
    assert redact.text("user max.mustermann@example.com") == "user <email>"
    assert redact.text("ws://homeassistant.local:8123/api/websocket") == "ws://<host>/api/websocket"
    assert redact.text("auth eyJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJ4In0.abc_-") == "auth <token>"
    keep = "2026-12-12 08:30:45  screen on (touch) · App 3.1b6 · light.wohnzimmer_screen 0.5 · at a.b.Screen.on(Screen.kt:120)"
    assert redact.text(keep) == keep


def test_redact_data() -> None:
    out = redact.data({"network": {"ip": "1.2.3.4"}, "nested": [{"token": "x", "msg": "from 10.0.0.5"}], "token": None})
    assert out == {"network": redact.REDACTED, "nested": [{"token": redact.REDACTED, "msg": "from <ip>"}], "token": None}


async def test_device_diagnostics(hass: HomeAssistant, hass_ws_client) -> None:
    from homeassistant.helpers import device_registry as dr

    entry = await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "dg", "app_version": "3.1b6", "model": "Wall Display XL",
                            "name": "Wohnzimmer Display", "network": {"ip": "192.168.1.20", "mac": "AA:BB:CC:01:02:03"}})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    dev = dr.async_get(hass).async_get_device(identifiers={("hapanel", "dg")})
    assert dev

    app = {"app": "3.1b6", "log": ["2026-12-12 08:00:00  connect ws://homeassistant.local:8123 from 192.168.1.20 (max@example.com)"],
           "crashes": [{"at": 1, "text": "java.lang.IllegalStateException: AA:BB:CC:01:02:03\n\tat a.b.C(C.kt:1)"}]}
    task = hass.async_create_task(diagnostics.async_get_device_diagnostics(hass, entry, dev))
    asked: list[str] = []
    ids = iter(range(10, 100))
    while not task.done():
        try:
            msg = await asyncio.wait_for(device.receive_json(), 0.5)
        except TimeoutError:
            continue
        ev = msg.get("event") or {}
        if not ev.get("request_id"):
            continue
        asked.append(ev["type"])
        rep = app if ev["type"] == "diag_report" else {"build": {"model": "XL"}, "sensors": [{"name": "LTR-578 Proximity"}]}
        await device.send_json({"id": next(ids), "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True, "report": rep})
    out = await task
    assert "diag_report" in asked and "hw_report" in asked
    dump = json.dumps(out)
    for p in PRIVATE:
        assert p.lower() not in dump.lower(), p
    assert out["versions"]["app"] == "3.1b6" and out["versions"]["home_assistant"]
    assert out["online"] and isinstance(out["self_check"], list)
    assert out["app_report"]["crashes"][0]["text"].startswith("java.lang.IllegalStateException: <mac>")
    assert "ws://<host>" in out["app_report"]["log"][0] and "<ip>" in out["app_report"]["log"][0]
    assert out["hardware_report"]["sensors"][0]["name"] == "LTR-578 Proximity"
    assert "network" not in out["settings"] and "name" not in out["settings"]
    assert out["settings"]["device_id"] == redact.REDACTED

    # offline: zuletzt geholter App-Bericht bleibt
    await device.close()
    await hass.async_block_till_done()
    hub = get_hub(hass)
    hub.online.pop("dg", None)
    out = await diagnostics.async_get_device_diagnostics(hass, entry, dev)
    assert not out["online"] and out["app_report"]["crashes"] and "fetched_at" in out["app_report"]


async def test_old_app_and_entry(hass: HomeAssistant, hass_ws_client) -> None:
    from homeassistant.helpers import device_registry as dr

    entry = await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "old", "app_version": "3.0"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    dev = dr.async_get(hass).async_get_device(identifiers={("hapanel", "old")})
    task = hass.async_create_task(diagnostics.async_get_device_diagnostics(hass, entry, dev))
    ids = iter(range(10, 100))
    while not task.done():
        try:
            msg = await asyncio.wait_for(device.receive_json(), 0.5)
        except TimeoutError:
            continue
        ev = msg.get("event") or {}
        assert ev.get("type") != "diag_report"
        if ev.get("request_id"):
            await device.send_json({"id": next(ids), "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True, "report": {}})
    out = await task
    assert "app too old" in out["app_report"]["error"]
    ent = await diagnostics.async_get_config_entry_diagnostics(hass, entry)
    assert ent["versions"]["integration"] and ent["displays"][0]["app_version"] == "3.0"
