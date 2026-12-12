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


async def _event(device, kind: str) -> dict:
    while True:
        msg = await asyncio.wait_for(device.receive_json(), 5)
        ev = msg.get("event") or {}
        if ev.get("type") == kind:
            return ev


async def test_debug_logging_switches_displays(hass: HomeAssistant, hass_ws_client, caplog) -> None:
    """Ab 3.0.1b8: HAs „Debug-Protokollierung“ schaltet die Displays auf „ausführlich“, ihr Log landet anonymisiert im HA-Log."""
    import logging

    from homeassistant.const import EVENT_LOGGING_CHANGED

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "dl", "app_version": "3.1b7"})
    while (msg := await device.receive_json()).get("id") != 1 or msg.get("type") != "result":
        pass
    assert msg["success"]
    await hass.async_block_till_done()
    root = logging.getLogger("custom_components.hapanel")
    old = root.level
    try:
        # die Testumgebung startet mit Debug: erst aus, dann wieder an
        root.setLevel(logging.INFO)
        hass.bus.async_fire(EVENT_LOGGING_CHANGED)
        assert (await _event(device, "set_debug"))["enabled"] is False
        root.setLevel(logging.DEBUG)
        hass.bus.async_fire(EVENT_LOGGING_CHANGED)
        assert (await _event(device, "set_debug"))["enabled"] is True
        caplog.set_level(logging.DEBUG, logger="custom_components.hapanel.app")
        await device.send_json({"id": 2, "type": "hapanel/device/log", "device_id": "dl", "lines": ["2026-12-12 10:00:00  connect 192.168.1.20 ok"]})
        while (msg := await device.receive_json()).get("id") != 2:
            pass
        assert msg["success"]
        app = [r.getMessage() for r in caplog.records if r.name == "custom_components.hapanel.app"]
        assert app == ["dl: 2026-12-12 10:00:00  connect <ip> ok"]
    finally:
        root.setLevel(old)


async def test_config_diagnostics_links(hass: HomeAssistant, hass_ws_client) -> None:
    """Ab 3.0.1b8: Knöpfe „Diagnose herunterladen“ (signierter Pfad) und „Fehler melden“ (GitHub-Formular mit Versionen)."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "dk", "app_version": "3.1b7"})
    while (msg := await device.receive_json()).get("type") != "result":
        pass
    assert msg["success"]
    await hass.async_block_till_done()
    admin = await hass_ws_client(hass)
    await admin.send_json({"id": 1, "type": "hapanel/config/diagnostics", "device_id": "dk"})
    res = await admin.receive_json()
    assert res["success"], res
    r = res["result"]
    assert r["download"].startswith("/api/diagnostics/config_entry/") and "/device/" in r["download"] and "authSig=" in r["download"]
    assert r["report"].startswith("https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml&versions=3.1b7")
    await admin.send_json({"id": 2, "type": "hapanel/config/diagnostics", "device_id": "nope"})
    assert not (await admin.receive_json())["success"]
