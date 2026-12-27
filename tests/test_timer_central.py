"""Timer-Liste als zentrale Stelle (ab 3.2.8b3, App ab 3.4.7b5)."""

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from custom_components.hapanel import notifications, timer_list
from custom_components.hapanel import voice_timer_end as vte


async def test_create_in_timer_list(hass, monkeypatch):
    calls: list = []

    async def rec(call):
        calls.append(dict(call.data))

    hass.services.async_register("timer_list", "create_timer", rec)
    hass.states.async_set("timer_list.az_timer", "0")
    monkeypatch.setattr(vte, "timer_entities", lambda h, d, dev: ["timer_list.az_timer"])
    assert await vte.async_create_timer(hass, "az", {}, 300, "Tee") == "timer_list.az_timer"
    assert calls == [{"entity_id": "timer_list.az_timer", "duration": {"seconds": 300}, "name": "Tee"}]
    assert await vte.async_create_timer(hass, "az", {}, 60) == "timer_list.az_timer"
    assert "name" not in calls[1]


async def test_no_or_unavailable_list_falls_back(hass, monkeypatch):
    """Ohne (erreichbare) Timer-Liste: None – die App bzw. start_timer nimmt den lokalen Timer."""
    async def rec(call):
        raise AssertionError("darf nicht aufgerufen werden")

    hass.services.async_register("timer_list", "create_timer", rec)
    monkeypatch.setattr(vte, "timer_entities", lambda h, d, dev: [])
    assert await vte.async_create_timer(hass, "az", {}, 300) is None
    hass.states.async_set("timer_list.esp", "unavailable")
    monkeypatch.setattr(vte, "timer_entities", lambda h, d, dev: ["timer_list.esp"])
    assert await vte.async_create_timer(hass, "az", {}, 300) is None


async def test_no_service_falls_back(hass, monkeypatch):
    hass.states.async_set("timer_list.az_timer", "0")
    monkeypatch.setattr(vte, "timer_entities", lambda h, d, dev: ["timer_list.az_timer"])
    assert await vte.async_create_timer(hass, "az", {}, 300) is None


def test_timer_json():
    now = datetime(2026, 12, 27, 21, 0, tzinfo=timezone.utc)
    item = SimpleNamespace(timer_id="01J", name=None, total_duration=timedelta(minutes=5), status=SimpleNamespace(value="active"),
                           remaining_at=lambda n: timedelta(seconds=200))
    assert timer_list.timer_json(item, now) == {"id": "01J", "name": "", "total": 300, "left": 200, "active": True}
    item.status = SimpleNamespace(value="paused")
    assert timer_list.timer_json(item, now)["active"] is False


def test_app_events():
    assert timer_list.APP_EVENTS["created"] == "started"
    assert timer_list.APP_EVENTS["removed"] == "cancelled"
    assert timer_list.APP_EVENTS.get("time_changed", "updated") == "updated"


def test_tap_on_timer_config():
    assert notifications.badge_config({})["timer_tap"] == "live"
    cfg = notifications.badge_config({"timer_tap": "card"})
    assert cfg["timer_tap"] == "card" and cfg["timer_card"] == "timer-list"
    cfg = notifications.badge_config({"timer_tap": "card", "timer_card": "custom:m3-timer-card"})
    assert cfg["timer_card"] == "custom:m3-timer-card"
    assert notifications.badge_config({"timer_tap": "x"})["timer_tap"] == "live"
    assert notifications.badge_config({"timer_tap": "more_info"})["timer_tap"] == "more_info"
