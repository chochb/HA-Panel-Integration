"""Mitteilungen (HP-074/HP-075): Aufbau aus dem Companion-Format."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel.notifications import build, service_name  # noqa: E402


def test_service_name():
    assert service_name("Arbeitszimmer Wall Display X2") == "hapanel_arbeitszimmer_wall_display_x2"


def test_build_tag_timeout_when():
    n = build("Läuft", "Waschmaschine", {"tag": "wm", "timeout": 60, "live_update": True, "chronometer": True,
                                          "when": 600, "when_relative": True}, now=1000.0)
    assert n["tag"] == "wm"
    assert n["expires"] == 1_060_000
    assert n["when_ms"] == 1_600_000
    assert n["data"]["live_update"] is True


def test_build_without_tag_gets_one():
    a = build("x", None, None, now=0)
    b = build("x", None, None, now=0)
    assert a["tag"] and a["tag"] != b["tag"]
    assert "expires" not in a and a["title"] == ""


def test_build_absolute_when():
    assert build("x", None, {"when": 1700000000}, now=0)["when_ms"] == 1_700_000_000_000


def test_supports():
    from custom_components.hapanel.notifications import supports

    assert supports("1.76") and supports("2.0") and supports("1.100")
    assert not supports("1.75") and not supports("") and not supports(None) and not supports("x")


def test_live_without_timeout_ends_after_8h():
    from custom_components.hapanel.notifications import LIVE_MAX_AGE

    n = build("Läuft", None, {"tag": "wm", "live_update": True}, now=1000.0)
    assert n["expires"] == int((1000 + LIVE_MAX_AGE) * 1000)
    # Aktualisierung mit gleichem tag verlängert (neu gebaut)
    assert build("Läuft", None, {"tag": "wm", "live_update": True}, now=5000.0)["expires"] > n["expires"]
    # timeout gewinnt, end_when und normale Mitteilungen ohne 8-h-Grenze
    assert build("x", None, {"live_update": True, "timeout": 60}, now=0)["expires"] == 60_000
    assert "expires" not in build("x", None, {"live_update": True,
                                              "end_when": {"entity_id": "sensor.wm", "state": "off"}}, now=0)
    assert "expires" not in build("x", None, {"tag": "t"}, now=0)


def test_end_when_parse():
    from custom_components.hapanel.notifications import end_when

    assert end_when({"end_when": {"entity_id": "sensor.wm", "state": "off"}}) == ("sensor.wm", {"off"})
    assert end_when({"end_when": {"entity_id": "sensor.wm", "state": ["off", "idle"]}}) == ("sensor.wm", {"off", "idle"})
    assert end_when({"end_when": {"entity_id": "binary_sensor.x", "state": False}}) == ("binary_sensor.x", {"false"})
    assert end_when({"end_when": {"entity_id": "wm", "state": "off"}}) is None
    assert end_when({"end_when": {"entity_id": "sensor.wm"}}) is None
    assert end_when({"end_when": "sensor.wm"}) is None
    assert end_when(None) is None


async def test_end_when_clears_on_state_and_after_restart(hass):
    from custom_components.hapanel.notifications import Notifier

    pushed: list = []
    nt = Notifier(hass)
    nt._push = lambda dev_id, payload: pushed.append((dev_id, payload)) or True
    hass.states.async_set("sensor.wm", "running")
    await nt.async_load()
    data = {"tag": "wm", "live_update": True, "end_when": {"entity_id": "sensor.wm", "state": ["off", "idle"]}}
    await nt.async_send("d1", "Läuft", None, data)
    await nt.async_send("d1", "Andere", None, {"tag": "x"})
    assert [n["tag"] for n in nt.items["d1"]] == ["wm", "x"]

    # Entität kurz weg (neu laden) → bleibt
    hass.states.async_remove("sensor.wm")
    await hass.async_block_till_done()
    assert len(nt.items["d1"]) == 2

    hass.states.async_set("sensor.wm", "idle")
    await hass.async_block_till_done()
    assert [n["tag"] for n in nt.items["d1"]] == ["x"]
    assert ("d1", {"type": "notify_clear", "tag": "wm"}) in pushed
    nt.async_unload()

    # „nach Neustart“: gespeicherte Mitteilung, Entität schon im Zielzustand bzw. nicht mehr vorhanden
    nt2 = Notifier(hass)
    nt2._push = lambda dev_id, payload: True
    nt2._store.async_load = _stored({"d1": [{"tag": "a", "data": {"end_when": {"entity_id": "sensor.wm", "state": "idle"}}},
                                            {"tag": "b", "data": {"end_when": {"entity_id": "sensor.gone", "state": "off"}}},
                                            {"tag": "c", "data": {"end_when": {"entity_id": "sensor.run", "state": "off"}}}]})
    hass.states.async_set("sensor.run", "on")
    await nt2.async_load()
    assert [n["tag"] for n in nt2.items["d1"]] == ["c"]
    nt2.async_unload()


def _stored(items):
    async def _load():
        return {"items": items}

    return _load
