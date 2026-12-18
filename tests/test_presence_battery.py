"""Anwesenheit (HP-118), Akkuautomatik (HP-117) und Live-Badge-Modus (HP-116), ab 2.4.0."""

from datetime import datetime, timedelta, timezone

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import battery, notifications, presence  # noqa: E402


def test_presence_config_and_states():
    assert presence.config({}) == presence.DEFAULTS
    # alt (bis 2.4.0b3): entities + area → Ziel
    cfg = presence.config({"presence": {"enabled": 1, "entities": ["binary_sensor.a", "x", 3], "area": "kueche", "delay": -5, "absent": "x", "live": 0}})
    assert cfg["enabled"] is True and cfg["target"] == {"entity_id": ["binary_sensor.a"], "area_id": ["kueche"]} and cfg["delay"] == 0
    assert "entities" not in cfg and "area" not in cfg
    assert presence.norm_target({"entity_id": "person.c", "device_id": ["d1", "d1", ""], "foo": ["x"]}) == {"entity_id": ["person.c"], "device_id": ["d1"]}
    assert presence.config({"presence": {"target": {"area_id": "bad"}, "entities": ["binary_sensor.old"]}})["target"] == {"area_id": ["bad"]}
    with pytest.raises(ValueError):
        presence.validate({"target": ["x"]})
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
    assert notifications.badge_config(None)["mode"] == "bar" and notifications.badge_config(None)["saver"] is True
    b = notifications.badge_config({"mode": "badge", "saver": 1, "saver_tap": "close"})
    assert b["mode"] == "badge" and b["saver"] is True and b["saver_tap"] == "close"
    assert notifications.badge_config({"mode": "x", "saver_tap": "y"})["mode"] == "bar"
    assert notifications.badge_config(None)["saver_mode"] is False
    assert notifications.badge_config({"saver_mode": 1})["saver_mode"] is True
    # ab 2.4.7 (HP-130): Tippen auf ein Badge
    assert notifications.badge_config(None)["badge_tap"] == "live"
    assert notifications.badge_config({"badge_tap": "entity"})["badge_tap"] == "entity"
    assert notifications.badge_config({"badge_tap": "x"})["badge_tap"] == "live"
    # ab 3.1.4b3: Tippen auf Musik
    assert notifications.badge_config(None)["music_tap"] == "homeii"
    assert notifications.badge_config(None)["music_path"] == ""
    assert notifications.badge_config({"music_tap": "page", "music_path": " /db-wohnzimmer/homeii "})["music_path"] == "/db-wohnzimmer/homeii"
    assert notifications.badge_config({"music_tap": "page"})["music_tap"] == "page"
    assert notifications.badge_config({"music_tap": "x", "music_path": 3})["music_tap"] == "homeii"
    # ab 3.1.5b1: beliebige Karte, auch Wetter
    c = notifications.badge_config({"music_tap": "card", "music_card": "media-control", "weather_tap": "card", "weather_card": " custom:clock-weather-card "})
    assert (c["music_tap"], c["music_card"], c["weather_tap"], c["weather_card"]) == ("card", "media-control", "card", "custom:clock-weather-card")
    c = notifications.badge_config({"music_tap": "card", "music_card": "custom:homeii-music-flow", "weather_tap": "card"})
    assert (c["music_tap"], c["music_card"], c["weather_tap"]) == ("homeii", "", "more_info")
    assert notifications.badge_config(None)["weather_tap"] == "more_info"
    assert notifications.badge_config({"music_tap": "page", "music_card": "x"})["music_card"] == ""


async def test_presence_resolve_target(hass):
    from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    entry = MockConfigEntry(domain="demo")
    entry.add_to_hass(hass)
    kitchen = ar.async_get(hass).async_create("Kitchen")
    hall = ar.async_get(hass).async_create("Hall")
    dev = dr.async_get(hass).async_get_or_create(config_entry_id=entry.entry_id, identifiers={("demo", "fp2")})
    dr.async_get(hass).async_update_device(dev.id, area_id=kitchen.id)
    reg = er.async_get(hass)
    occ = reg.async_get_or_create("binary_sensor", "demo", "occ", suggested_object_id="fp2_occ", device_id=dev.id,
                                  original_device_class="occupancy")
    lux = reg.async_get_or_create("sensor", "demo", "lux", suggested_object_id="fp2_lux", device_id=dev.id)
    door = reg.async_get_or_create("binary_sensor", "demo", "door", suggested_object_id="door", device_id=dev.id,
                                   original_device_class="door")
    # eigener Bereich schlägt Gerätebereich
    mov = reg.async_get_or_create("binary_sensor", "demo", "mov", suggested_object_id="hall_motion", device_id=dev.id,
                                  original_device_class="motion", original_name="Hall motion")
    reg.async_update_entity(mov.entity_id, area_id=hall.id)
    assert presence.resolve(hass, {"area_id": [kitchen.id]}) == [occ.entity_id]
    assert sorted(presence.resolve(hass, {"device_id": [dev.id]})) == sorted([occ.entity_id, mov.entity_id])
    assert presence.resolve(hass, {"area_id": [hall.id], "entity_id": ["person.c"]}) == ["person.c", mov.entity_id]
    assert lux.entity_id not in presence.resolve(hass, {"device_id": [dev.id]})
    assert door.entity_id not in presence.resolve(hass, {"device_id": [dev.id]})
    # ausschließen wie in HA 2026.12 (exclude im Ziel)
    t = presence.norm_target({"device_id": dev.id, "exclude": {"entity_id": [mov.entity_id]}})
    assert t["exclude"] == {"entity_id": [mov.entity_id]}
    assert presence.resolve(hass, t) == [occ.entity_id]
    assert presence.resolve(hass, {"device_id": [dev.id], "exclude": {"area_id": [hall.id]}}) == [occ.entity_id]
    # Router-Tracker und Helfer im Bereich zählen nicht (immer „home“), Personen schon
    tr = reg.async_get_or_create("device_tracker", "demo", "ap", suggested_object_id="ap")
    reg.async_update_entity(tr.entity_id, area_id=kitchen.id)
    ib = reg.async_get_or_create("input_boolean", "demo", "gast", suggested_object_id="gast")
    reg.async_update_entity(ib.entity_id, area_id=kitchen.id)
    pe = reg.async_get_or_create("person", "demo", "c", suggested_object_id="c")
    reg.async_update_entity(pe.entity_id, area_id=kitchen.id)
    assert presence.resolve(hass, {"area_id": [kitchen.id]}) == [occ.entity_id, pe.entity_id]
    # HA 2026.9+: Kind-Gerät ohne eigenen Bereich erbt den Bereich des Elterngeräts
    dreg = dr.async_get(hass)
    if hasattr(dreg, "async_get_or_create_child"):
        child = dreg.async_get_or_create_child(config_entry_id=entry.entry_id, identifiers={("demo", "fp2_zone")},
                                               parent_device_id=dev.id)
        zone = reg.async_get_or_create("binary_sensor", "demo", "zone", suggested_object_id="fp2_zone",
                                       device_id=child.id, original_device_class="occupancy")
        assert zone.entity_id in presence.resolve(hass, {"area_id": [kitchen.id]})
