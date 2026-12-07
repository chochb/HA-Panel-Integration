"""Anwesenheit (HP-118), Akkuautomatik (HP-117) und Live-Badge-Modus (HP-116), ab 2.4.0."""

from datetime import datetime, timedelta, timezone

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import battery, notifications, presence  # noqa: E402


def test_presence_config_and_states():
    assert presence.config({}) == presence.DEFAULTS
    cfg = presence.config({"presence": {"enabled": 1, "entities": ["binary_sensor.a", "x", 3], "delay": -5, "absent": "x", "live": 0}})
    assert cfg["enabled"] is True and cfg["entities"] == ["binary_sensor.a"] and cfg["delay"] == 0
    assert cfg["absent"] == "none" and cfg["present"] == "none" and cfg["live"] is False
    with pytest.raises(ValueError):
        presence.validate({"absent": "boom"})
    assert presence.is_present_state("binary_sensor.m", "on")
    assert presence.is_present_state("person.c", "home")
    assert not presence.is_present_state("person.c", "not_home")
    assert presence.is_present_state("zone.home", "2") and not presence.is_present_state("zone.home", "0")
    assert not presence.is_present_state("binary_sensor.m", "unavailable")


def test_presence_payload():
    cfg = presence.normalize({**presence.DEFAULTS, "enabled": True, "absent": "off"})
    assert presence.payload(cfg, False) == {"type": "presence", "known": True, "present": False, "absent": "off",
                                            "present_action": "none", "live": True}
    # aus bzw. nichts gewählt: Display gilt als „anwesend“, keine Aktion
    assert presence.payload(cfg, None)["known"] is False and presence.payload(cfg, None)["present"] is True


def test_battery_decide():
    now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
    cfg = battery.normalize({"enabled": True, "switch": "switch.plug", "start": 20, "stop": 80})
    assert battery.decide(cfg, 19, True, None, False) is True
    assert battery.decide(cfg, 19, True, None, True) is None
    assert battery.decide(cfg, 50, True, None, False) is None  # Hysterese
    assert battery.decide(cfg, 80, True, None, True) is False
    assert battery.decide(cfg, None, True, None, True) is None
    # Offline-Schutz nach offline_min (10)
    assert battery.decide(cfg, None, False, now - timedelta(minutes=5), False, now) is None
    assert battery.decide(cfg, None, False, now - timedelta(minutes=11), False, now) is True
    assert battery.decide({**cfg, "offline_on": False}, None, False, now - timedelta(hours=1), False, now) is None
    # ohne Schalter oder aus: nichts
    assert battery.decide({**cfg, "switch": ""}, 5, True, None, False) is None
    assert battery.decide({**cfg, "enabled": False}, 5, True, None, False) is None


def test_battery_method():
    base = battery.normalize({"enabled": True, "start": 20, "stop": 80})
    assert base["method"] == "auto"
    assert battery.method(base, {"charge_ctl": True}) == "device"
    assert battery.method(base, {}) is None
    assert battery.method({**base, "switch": "switch.p"}, {}) == "switch"
    assert battery.method({**base, "method": "device", "switch": "switch.p"}, {}) is None
    assert battery.method({**base, "method": "switch", "switch": "switch.p"}, {"charge_ctl": True}) == "switch"
    # Gerät: ohne Steckdose entscheiden, offline nie (App schützt selbst)
    assert battery.decide(base, 15, True, None, None, via="device") is True
    assert battery.decide(base, 85, True, None, True, via="device") is False
    assert battery.decide(base, 50, True, None, False, via="device") is None
    now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
    assert battery.decide(base, None, False, now - timedelta(hours=1), False, now, via="device") is None
    assert battery.normalize({"method": "x"})["method"] == "auto"
    with pytest.raises(ValueError):
        battery.validate({"method": "boom"})


def test_battery_bounds():
    cfg = battery.normalize({"enabled": True, "switch": "sensor.x", "start": 90, "stop": 50})
    assert cfg["switch"] == "" and cfg["start"] == 90 and cfg["stop"] == 95
    with pytest.raises(ValueError):
        battery.validate({"switch": "sensor.x"})


def test_badge_modes():
    assert notifications.badge_config(None)["mode"] == "bar" and notifications.badge_config(None)["saver"] is False
    b = notifications.badge_config({"mode": "badge", "saver": 1, "saver_tap": "close"})
    assert b["mode"] == "badge" and b["saver"] is True and b["saver_tap"] == "close"
    assert notifications.badge_config({"mode": "x", "saver_tap": "y"})["mode"] == "bar"
