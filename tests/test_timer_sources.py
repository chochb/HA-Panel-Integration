"""Timer anderer Dienste (timer_sources.py, ab 3.2.8rc4)."""

from datetime import datetime, timedelta
import json
from types import SimpleNamespace

from homeassistant.core import State
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.hapanel import timer_sources as ts

NOW = datetime(2026, 12, 28, 17, 0, 0, tzinfo=dt_util.UTC)


def iso(sec: int) -> str:
    return (NOW + timedelta(seconds=sec)).isoformat()


def test_parse_helpers():
    assert ts.parse_seconds("0:05:00") == 300
    assert ts.parse_seconds("1 day, 1:00:00") == 90000
    assert ts.parse_seconds("PT2M") == 120
    assert ts.parse_seconds(5, "minutes") == 300
    assert ts.parse_seconds(1500, "ms") == 1
    assert ts.parse_seconds({"minutes": 2}) == 120
    assert ts.parse_seconds("abc") is None
    assert ts.parse_time(1798477200) == datetime.fromtimestamp(1798477200, tz=dt_util.UTC)
    assert ts.parse_time(1798477200000) == datetime.fromtimestamp(1798477200, tz=dt_util.UTC)
    assert ts.parse_time(iso(60)) == NOW + timedelta(seconds=60)
    assert ts.parse_time("kaputt") is None


def test_detect():
    assert ts.detect(State("timer.tee", "idle")) == ts.KIND_TIMER
    assert ts.detect(State("timer_list.voice_pe", "1")) == ts.KIND_TIMER_LIST
    assert ts.detect(State("sensor.kueche_timers", "x", {"timers": []})) == ts.KIND_LIST
    assert ts.detect(State("sensor.echo_next_timer", "x", {"sorted_active": "[]"})) == ts.KIND_LIST
    assert ts.detect(State("sensor.spueler_ende", iso(60), {"device_class": "timestamp"})) == ts.KIND_SINGLE
    assert ts.detect(None) is None


def test_timer_helper():
    st = State("timer.tee", "active", {"duration": "0:05:00", "remaining": "0:05:00", "finishes_at": iso(240),
                                      "friendly_name": "Tee"})
    [it] = ts.items_timer(st, NOW)
    assert (it.key, it.name, it.total, it.left, it.active) == ("", "Tee", 300, 240, True)
    [p] = ts.items_timer(State("timer.tee", "paused", {"duration": "0:05:00", "remaining": "0:02:00"}), NOW)
    assert (p.left, p.active, p.end) == (120, False, None)
    assert ts.items_timer(State("timer.tee", "idle", {"duration": "0:05:00"}), NOW) == []


def test_google_home_list():
    st = State("sensor.kueche_timers", iso(90), {"timers": [
        {"timer_id": "timer/a", "fire_time": int((NOW + timedelta(seconds=90)).timestamp()), "local_time_iso": iso(90),
         "duration": 600, "status": "set", "label": "Pizza"},
        {"timer_id": "timer/b", "local_time_iso": None, "duration": "0:10:00", "status": "paused", "label": None,
         "remaining": 300},
        {"timer_id": "timer/c", "local_time_iso": iso(-3), "duration": 60, "status": "ringing", "label": "Eier"},
        {"timer_id": "timer/d", "status": "none"},
    ]})
    items = {i.key: i for i in ts.items_list(st, NOW)}
    assert set(items) == {"timer/a", "timer/b", "timer/c"}
    assert (items["timer/a"].name, items["timer/a"].left, items["timer/a"].total, items["timer/a"].active) == ("Pizza", 90, 600, True)
    assert (items["timer/b"].left, items["timer/b"].active, items["timer/b"].total) == (300, False, 600)
    assert items["timer/c"].ringing


def test_alexa_media_list():
    trig = int((NOW + timedelta(seconds=120)).timestamp() * 1000)
    active = json.dumps([["id1", {"id": "id1", "triggerTime": trig, "remainingTime": 125000,
                                  "originalDurationInMillis": 300000, "timerLabel": "Nudeln", "status": "ON"}]])
    paused = json.dumps([["id2", {"id": "id2", "remainingTime": 60000, "originalDurationInMillis": 600000,
                                  "timerLabel": None, "status": "PAUSED"}]])
    st = State("sensor.echo_next_timer", iso(120), {"sorted_active": active, "sorted_paused": paused})
    items = {i.key: i for i in ts.items_list(st, NOW)}
    assert (items["id1"].name, items["id1"].left, items["id1"].total, items["id1"].active) == ("Nudeln", 120, 300, True)
    assert (items["id2"].left, items["id2"].active) == (60, False)


async def test_single_end_time(hass):
    st = State("sensor.spueler_programm_endzeit", iso(1800), {"device_class": "timestamp", "friendly_name": "Spüler"})
    [it] = ts.items_single(hass, st, {}, NOW)
    assert (it.name, it.left, it.active) == ("Spüler", 1800, True)
    assert ts.items_single(hass, State("sensor.x", iso(-5), {"device_class": "timestamp"}), {}, NOW) == []
    assert ts.items_single(hass, State("sensor.x", "unavailable", {"device_class": "timestamp"}), {}, NOW) == []
    # Restzeit-Sensor in Minuten
    [d] = ts.items_single(hass, State("sensor.wm_rest", "42", {"device_class": "duration", "unit_of_measurement": "min"}), {}, NOW)
    assert d.left == 42 * 60
    assert ts.items_single(hass, State("sensor.wm_rest", "0", {"device_class": "duration", "unit_of_measurement": "min"}), {}, NOW) == []
    # Attribute wie timer-bar-card (Standard: start_time + duration)
    st2 = State("switch.bewaesserung", "on", {"start_time": iso(-60), "duration": "0:10:00"})
    [b] = ts.items_single(hass, st2, {}, NOW)
    assert (b.left, b.total) == (540, 600)
    assert ts.items_single(hass, State("switch.bewaesserung", "off", {"start_time": iso(-60), "duration": "0:10:00"}), {}, NOW) == []


async def test_single_mappings(hass):
    hass.states.async_set("sensor.drucker_rest", "15")
    opts = {"active_state": ["printing"], "remain_time": {"entity": "sensor.drucker_rest", "units": "minutes"},
            "duration": {"fixed": 3600, "units": "seconds"}}
    [it] = ts.items_single(hass, State("sensor.drucker", "printing"), opts, NOW)
    assert (it.left, it.total) == (900, 3600)
    assert ts.items_single(hass, State("sensor.drucker", "idle"), opts, NOW) == []
    opts2 = {"end_time": {"attribute": "fertig_um"}, "pause_state": "angehalten", "remain_time": "rest"}
    [p] = ts.items_single(hass, State("sensor.ofen", "angehalten", {"fertig_um": iso(100), "rest": 90}), opts2, NOW)
    assert (p.active, p.left) == (False, 90)


async def test_controls_and_actions(hass):
    hass.states.async_set("timer.tee", "active", {"duration": "0:05:00", "finishes_at": iso(200)})
    assert ts.controls(hass, ts.KIND_TIMER, hass.states.get("timer.tee"), {}) == list(ts.ALL_CONTROLS)
    assert ts.controls(hass, ts.KIND_TIMER_LIST, State("timer_list.x", "1", {"supported_features": 2 | 4 | 8}), {}) == ["add", "set", "pause", "cancel"]
    assert ts.controls(hass, ts.KIND_TIMER_LIST, State("timer_list.x", "1", {"supported_features": 1}), {}) == []
    assert ts.controls(hass, ts.KIND_SINGLE, State("sensor.x", "1"), {}) == []
    assert ts.controls(hass, ts.KIND_SINGLE, State("sensor.x", "1"), {"stop": "button.ofen_stopp"}) == ["cancel"]
    change = async_mock_service(hass, "timer", "change")
    cancel = async_mock_service(hass, "timer", "cancel")
    start = async_mock_service(hass, "timer", "start")
    assert await ts.async_control(hass, "timer.tee", "", "add", 300)
    assert change[-1].data == {"entity_id": "timer.tee", "duration": 300}
    assert await ts.async_control(hass, "timer.tee", "", "set", 90)
    assert start[-1].data == {"entity_id": "timer.tee", "duration": 90}
    assert await ts.async_control(hass, "timer.tee", "", "cancel", None)
    assert cancel
    press = async_mock_service(hass, "button", "press")
    hass.states.async_set("sensor.ofen_ende", iso(100), {"device_class": "timestamp"})
    assert await ts.async_control(hass, "sensor.ofen_ende", "", "cancel", None, {"stop": "button.ofen_stopp"})
    assert press[-1].data == {"entity_id": "button.ofen_stopp"}
    assert not await ts.async_control(hass, "sensor.ofen_ende", "", "pause", None, {"stop": "button.ofen_stopp"})
    tl_add = async_mock_service(hass, "timer_list", "subtract_time")
    hass.states.async_set("timer_list.pe", "1", {"supported_features": 15})
    it = ts.Item("t1", "", 600, 300, True)
    assert await ts.async_control(hass, "timer_list.pe", "t1", "set", 120, None, it)
    assert tl_add[-1].data == {"entity_id": "timer_list.pe", "timer_id": "t1", "duration": {"seconds": 180}}


def test_clean_and_cards():
    assert ts.clean(["timer.tee", {"entity": "timer.tee"}, {"entity": "kaputt"}, 5]) == [{"entity": "timer.tee"}]
    assert ts.clean([{"entity": "sensor.x", "end_time": "fertig", "active_state": "on"}]) == [
        {"entity": "sensor.x", "active_state": ["on"], "end_time": {"attribute": "fertig"}}]
    view = {"views": [{"cards": [
        {"type": "custom:timer-bar-card", "active_state": "printing", "entities": [
            "sensor.drucker", {"entity": "sensor.ofen", "end_time": {"attribute": "fertig"}}]},
        {"type": "vertical-stack", "cards": [{"type": "tile", "entity": "timer.tee"},
                                             {"type": "tile", "entity": "light.x"}]},
        {"type": "timer-list", "entity": "timer_list.pe"},
    ]}]}
    got = {s["entity"]: s for s in ts.from_cards(view)}
    assert set(got) == {"sensor.drucker", "sensor.ofen", "timer.tee", "timer_list.pe"}
    assert got["sensor.drucker"]["active_state"] == ["printing"]
    assert got["sensor.ofen"]["end_time"] == {"attribute": "fertig"}
    assert ts.timer_id("timer.tee", "").startswith("ext-") and len(ts.timer_id("timer.tee", "")) == 16


async def test_watch_started_updated_finished_cancelled(hass, monkeypatch):
    from custom_components.hapanel import timer_sources

    events: list = []
    hub = SimpleNamespace(devices={"az": {"voice": {"timer_sources": [{"entity": "timer.tee"}, {"entity": "sensor.spueler"}]}},
                                   "wz": {"voice": {"timer_sources": ["timer.tee"]}}, "bad": {}})
    src = timer_sources.TimerSources(hass, hub, lambda ev, tid, e, it, d, c: events.append((ev, e, it.name, it.left, sorted(d), c)))
    now = dt_util.utcnow()
    hass.states.async_set("timer.tee", "active", {"duration": "0:05:00", "finishes_at": (now + timedelta(seconds=300)).isoformat(),
                                                  "friendly_name": "Tee"})
    src.reload()
    assert events[-1][0] == "started" and events[-1][1] == "timer.tee" and events[-1][4] == ["az", "wz"]
    assert events[-1][5] == list(ts.ALL_CONTROLS)
    # Pause → updated
    hass.states.async_set("timer.tee", "paused", {"duration": "0:05:00", "remaining": "0:04:00", "friendly_name": "Tee"})
    await hass.async_block_till_done()
    assert events[-1][0] == "updated" and events[-1][3] == 240
    # Abbruch vor dem Ende → cancelled
    hass.states.async_set("timer.tee", "idle", {"duration": "0:05:00", "friendly_name": "Tee"})
    await hass.async_block_till_done()
    assert events[-1][0] == "cancelled"
    # Zeitstempel-Sensor: Ende ohne Zustandswechsel → finished durch Nachsehen am Ende
    hass.states.async_set("sensor.spueler", (now + timedelta(seconds=30)).isoformat(), {"device_class": "timestamp", "friendly_name": "Spüler"})
    await hass.async_block_till_done()
    assert events[-1][:3] == ("started", "sensor.spueler", "Spüler") and events[-1][5] == []
    src.refresh("sensor.spueler", now + timedelta(seconds=31))
    assert events[-1][0] == "finished" and events[-1][4] == ["az"]
    src.stop()


async def test_ringing_list_finishes_once(hass):
    from custom_components.hapanel import timer_sources

    events: list = []
    hub = SimpleNamespace(devices={"az": {"voice": {"timer_sources": ["sensor.kueche_timers"]}}})
    src = timer_sources.TimerSources(hass, hub, lambda ev, tid, e, it, d, c: events.append((ev, it.name)))
    now = dt_util.utcnow()
    t = {"timer_id": "timer/a", "local_time_iso": (now + timedelta(seconds=60)).isoformat(), "duration": 60, "status": "set", "label": "Pizza"}
    hass.states.async_set("sensor.kueche_timers", "x", {"timers": [t]})
    src.reload()
    hass.states.async_set("sensor.kueche_timers", "x", {"timers": [{**t, "status": "ringing"}]})
    await hass.async_block_till_done()
    hass.states.async_set("sensor.kueche_timers", "y", {"timers": [{**t, "status": "ringing"}]})
    await hass.async_block_till_done()
    hass.states.async_set("sensor.kueche_timers", "unavailable", {"timers": []})
    await hass.async_block_till_done()
    assert [e[0] for e in events] == ["started", "finished"]
    src.stop()


async def test_mirror_external(hass, monkeypatch):
    import importlib

    from custom_components.hapanel import notifications
    from custom_components.hapanel.timer_mirror import TimerMirror

    sent: dict = {d: [] for d in ("az", "wz", "bad")}
    hub = SimpleNamespace(devices={"az": {}, "wz": {}, "bad": {}},
                          online={d: (lambda m, d=d: sent[d].append(m)) for d in sent})
    monkeypatch.setattr(importlib.import_module("custom_components.hapanel.devices"), "get_hub", lambda h: hub)
    sends: list = []

    class FakeNotifier:
        items: dict = {}

        async def async_send(self, dev_id, message, title, data):
            sends.append((dev_id, message, title, data))

        def clear(self, dev_id, tag):
            sends.append(("clear", dev_id, tag))

    monkeypatch.setattr(notifications, "get_notifier", lambda h: FakeNotifier())
    hass.states.async_set("sensor.kueche_timers", "x", {"friendly_name": "Küche Timer"})
    m = TimerMirror(hass)
    it = ts.Item("timer/a", "Pizza", 600, 90, True)
    tid = ts.timer_id("sensor.kueche_timers", "timer/a")
    m.external("started", tid, "sensor.kueche_timers", it, ["az", "wz"], ["cancel"])
    msg = sent["az"][-1]
    assert msg["type"] == "voice_timer" and msg["origin"] == "Küche Timer" and msg["timer"]["controls"] == ["cancel"]
    assert msg["timer"]["name"] == "Pizza" and not sent["bad"]
    assert msg["entity"] == "sensor.kueche_timers"
    # Untertitel wiederholt nicht den Timernamen; ohne Dauer der Integrationsname
    from custom_components.hapanel.timer_mirror import source_label
    hass.states.async_set("timer.pizza", "active", {"friendly_name": "Pizza"})
    assert source_label(hass, "timer.pizza", "Pizza", 300) == ""
    assert source_label(hass, "timer.pizza", "Pizza", 0) == "Timer"
    # Display abgewählt → dort weg
    m.external("updated", tid, "sensor.kueche_timers", it, ["az"], ["cancel"])
    assert sent["wz"][-1]["event"] == "cancelled"
    # Verbinden: nur gewählte Displays bekommen ihn, auch ohne „spiegeln“
    sent["az"].clear()
    m.sync("az")
    m.sync("bad")
    assert sent["az"][-1]["timer"]["id"] == tid and not sent["bad"]
    # Ablauf: Meldung nach den Einstellungen des Displays, Herkunft = Quelle
    m.external("finished", tid, "sensor.kueche_timers", it, ["az"], [])
    await hass.async_block_till_done()
    dev, message, title, data = next(x for x in sends if x[0] == "az")
    assert "Küche Timer" in message and "Pizza" in title and data["tag"] == "timer_" + tid[-8:]
    m.confirmed("timer_" + tid[-8:], "az")
    assert not any(x[0] == "clear" and str(x[1]).startswith("src:") for x in sends)


async def test_only_timer_entities_selectable(hass, monkeypatch):
    """ab 3.2.8rc5: Auswahl/Speichern nur Timer-Entitäten; Endzeiten nur aus Karten, Bestehendes bleibt."""
    hass.states.async_set("timer.pizza", "idle")
    hass.states.async_set("sensor.kueche_timers", "1", {"timers": []})
    hass.states.async_set("sensor.echo_next_timer", "x", {"sorted_active": "[]"})
    hass.states.async_set("sensor.spueler_ende", iso(600), {"device_class": "timestamp"})
    hass.states.async_set("sensor.ofen_ende", iso(600), {"device_class": "timestamp"})
    hass.states.async_set("sensor.drucker_ende", iso(600), {"device_class": "timestamp"})
    assert ts.candidates(hass, set()) == ["sensor.echo_next_timer", "sensor.kueche_timers", "timer.pizza"]

    async def cards(h):
        return [{"entity": "sensor.ofen_ende", "end_time": {"state": "x"}}]

    monkeypatch.setattr(ts, "async_scan_cards", cards)
    new = ts.clean(["timer.pizza", "sensor.kueche_timers", "sensor.spueler_ende", "sensor.ofen_ende",
                    "sensor.drucker_ende"])
    got = await ts.async_allowed(hass, new, ts.clean(["sensor.drucker_ende"]))
    assert [s["entity"] for s in got] == ["timer.pizza", "sensor.kueche_timers", "sensor.ofen_ende",
                                          "sensor.drucker_ende"]
