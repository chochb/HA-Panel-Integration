"""Lokale Timer, Spiegeln auf andere Displays und Ereignis hapanel_timer_finished (ab 3.2.7b3)."""

import importlib
from types import SimpleNamespace

from custom_components.hapanel import timer_mirror  # noqa: F401  (Pfad wie die übrigen Tests)


def _hub(monkeypatch, devices):
    sent: dict[str, list] = {d: [] for d in devices}
    hub = SimpleNamespace(devices=devices, online={d: (lambda m, d=d: sent[d].append(m)) for d in devices})
    monkeypatch.setattr(importlib.import_module("custom_components.hapanel.devices"), "get_hub", lambda h: hub)
    return hub, sent


async def test_mirror_forwards_to_displays_with_option(hass, monkeypatch):
    from custom_components.hapanel import notifications
    from custom_components.hapanel.timer_mirror import TimerMirror

    _, sent = _hub(monkeypatch, {"az": {"name": "AZ"}, "wz": {"name": "WZ", "voice": {"timer_mirror": True}},
                                 "bad": {"name": "Bad"}})
    sends: list = []

    class FakeNotifier:
        async def async_send(self, dev_id, message, title, data):
            sends.append((dev_id, title, data))

        def clear(self, dev_id, tag):
            sends.append(("clear", dev_id, tag))

    monkeypatch.setattr(notifications, "get_notifier", lambda h: FakeNotifier())
    m = TimerMirror(hass)
    m.update("az", "started", "local-abc12345", "Tee", 300, 300, True)
    assert not sent["az"] and not sent["bad"]
    msg = sent["wz"][0]
    assert msg["type"] == "voice_timer" and msg["event"] == "started" and msg["origin"]
    assert msg["timer"] == {"id": "local-abc12345", "name": "Tee", "total": 300, "left": 300, "active": True}
    assert m.origin_of("local-abc12345") == "az"
    # Taste am Spiegel → Ursprungs-App
    assert m.action("wz", "local-abc12345", "HAPANEL_TIMER_ADD", 300)
    assert sent["az"][-1] == {"type": "timer_action", "id": "local-abc12345", "action": "HAPANEL_TIMER_ADD", "duration": 300}
    assert not m.action("az", "local-abc12345", "HAPANEL_TIMER_ADD", None)  # eigener Timer: App erledigt es selbst
    # Ablauf: Spiegel bekommt Meldung nach eigenen Einstellungen, Bestätigen räumt überall ab
    m.update("az", "finished", "local-abc12345", "Tee", 300, 0, False)
    await hass.async_block_till_done()
    assert sent["wz"][-1]["event"] == "finished" and m.origin_of("local-abc12345") is None
    dev, title, data = sends[0]
    assert dev == "wz" and data["tag"] == "timer_abc12345" and "Tee" in title and "timer_entity" not in data
    m.confirmed("timer_abc12345", "wz")
    assert ("clear", "az", "timer_abc12345") in sends and ("clear", "wz", "timer_abc12345") not in sends


async def test_mirror_sync_on_connect(hass, monkeypatch):
    from custom_components.hapanel.timer_mirror import TimerMirror

    _, sent = _hub(monkeypatch, {"az": {}, "wz": {"voice": {"timer_mirror": True}}})
    m = TimerMirror(hass)
    m.update("az", "started", "t1", "", 60, 60, True)
    sent["wz"].clear()
    m.sync("wz")
    m.sync("az")
    assert [x["timer"]["id"] for x in sent["wz"]] == ["t1"] and not sent["az"]


async def test_finished_event(hass, monkeypatch):
    from pytest_homeassistant_custom_component.common import async_capture_events

    from custom_components.hapanel import voice_timer_end

    _hub(monkeypatch, {"az": {"name": "Arbeitszimmer"}})
    ev = async_capture_events(hass, voice_timer_end.EVENT_FINISHED)
    voice_timer_end.fire_finished(hass, "az", "Tee", 240, "local", "local-abc12345")
    await hass.async_block_till_done()
    d = ev[0].data
    assert d["timer_name"] == "Tee" and d["duration"] == 240 and d["source"] == "local" and d["tag"] == "timer_abc12345"
    assert d["display"]


def test_mirror_option_default_off():
    from custom_components.hapanel import assist_satellite

    assert assist_satellite.config({})["timer_mirror"] is False
    assert assist_satellite.config({"voice": {"timer_mirror": 1}})["timer_mirror"] is True


def test_ws_timer_active_flag():
    """ab 3.2.8b5: App meldet angehaltene lokale Timer mit active=false (Spiegel zeigen sie pausiert)."""
    from custom_components.hapanel.websocket_api import ws_device_timer

    schema = ws_device_timer._ws_schema
    msg = schema({"id": 1, "type": "hapanel/device/timer", "device_id": "d", "op": "updated", "timer_id": "local-x",
                  "active": False})
    assert msg["active"] is False
    assert schema({"id": 1, "type": "hapanel/device/timer", "device_id": "d", "op": "updated"})["active"] is True
