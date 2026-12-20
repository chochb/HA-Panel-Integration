"""Kartenmenü: Übertragen auf andere Displays (ab 3.1.5b3: Prüfung je Ziel, Kopier- und Nie-Liste)."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import assist_satellite, cards, config_entities, layout, saver  # noqa: E402
from custom_components.hapanel.notifications import BADGE_DEFAULTS  # noqa: E402


def _covered(group: str) -> set[str]:
    keys = {k for spec in cards.CARDS.values() for k in spec.get(group, ())}
    return keys | set(cards.NEVER.get(group, ()))


def test_every_setting_has_a_side() -> None:
    """Jede Einstellung steht in einer Kopierliste oder bewusst in NEVER – neue dürfen nicht stillschweigend fehlen."""
    settings = (set(layout.PANEL_ONLY) | set(layout.EXTRA) | set(layout.BOTH)) - set(config_entities.KEYS) - {"auto_mode_source"}
    assert settings - _covered("settings") == set()
    assert set(saver.DEFAULTS) - _covered("saver") == set()
    assert set(BADGE_DEFAULTS) - _covered("badges") == set()
    assert set(assist_satellite.DEFAULTS) - _covered("voice") == set()
    # nichts gleichzeitig in Kopier- und Nie-Liste
    for group, never in cards.NEVER.items():
        copied = {k for spec in cards.CARDS.values() for k in spec.get(group, ())}
        assert copied & set(never) == set()


class _Hub:
    def __init__(self, devices):
        self.devices = devices


def _fake_settings(table):
    def fn(hass, hub, dev_id, keys):
        return {k: {"available": True, "value": v} for k, v in table[dev_id].items() if k in keys}
    return fn


def _ids(findings, level=None):
    return {f["id"] for f in findings if level is None or f["level"] == level}


def test_no_wake_is_blocked(monkeypatch) -> None:
    """Berührung aus + Annäherung an → Ziel ohne Näherungssensor: nichts würde mehr wecken."""
    table = {"a": {"wake_on_touch": False, "proximity_action": "on", "notification_action": "none", "dashboard": "d"},
             "b": {"wake_on_touch": True, "notification_action": "none", "dashboard": "d"}}
    monkeypatch.setattr(cards, "_settings", _fake_settings(table))
    hub = _Hub({"a": {}, "b": {}})
    values = {"settings": {"wake_on_touch": False, "proximity_action": "on", "notification_action": "none"}}
    f = cards.check(None, hub, "a", "b", values)
    assert "settings.proximity_action" in _ids(f, "skip")
    assert "settings.wake_on_touch" in _ids(f, "block")
    # Ziel mit Sensor: kein Bruch
    table["b"]["proximity_action"] = "none"
    assert "settings.wake_on_touch" not in _ids(cards.check(None, hub, "a", "b", values), "block")
    # Sensor abgewählt zählt wie fehlend
    hub.devices["b"] = {"off": ["proximity"]}
    f = cards.check(None, hub, "a", "b", values)
    assert "settings.proximity_action" in _ids(f, "skip") and "settings.wake_on_touch" in _ids(f, "block")


def test_other_dashboard_and_room(monkeypatch) -> None:
    table = {"a": {"dashboard": "wz"}, "b": {"dashboard": "bad"}}
    monkeypatch.setattr(cards, "_settings", _fake_settings(table))
    hub = _Hub({"a": {"model": "XL"}, "b": {"model": "X2", "saver": {"enabled": True}}})
    values = {"saver": {"view": "lights", "media": ["media_player.wz"], "clock": "analog"}, "badges": {"views": ["home"]}}
    f = cards.check(None, hub, "a", "b", values)
    assert {"saver.view", "badges.views"} <= _ids(f, "block")
    assert "saver.media" in _ids(f, "hint") and "saver.clock" not in _ids(f)
    # gleiches Dashboard: Ansichten passen
    table["b"]["dashboard"] = "wz"
    assert "saver.view" not in _ids(cards.check(None, hub, "a", "b", values))


def test_saver_gestures_vs_proximity(monkeypatch) -> None:
    table = {"a": {"dashboard": "d", "proximity_action": "on"}, "b": {"dashboard": "d", "proximity_action": "on"}}
    monkeypatch.setattr(cards, "_settings", _fake_settings(table))
    hub = _Hub({"a": {}, "b": {"saver": {"enabled": True}}})
    f = cards.check(None, hub, "a", "b", {"saver": {"gestures": True}})
    assert any(x["id"] == "saver.gestures" and x["exclude"] for x in f)


def test_saver_off_hint_and_keys(monkeypatch) -> None:
    table = {"a": {"dashboard": "d"}, "b": {"dashboard": "d", "proximity_action": "none"}}
    monkeypatch.setattr(cards, "_settings", _fake_settings(table))
    hub = _Hub({"a": {}, "b": {"hardware": {"buttons": ["power"]}}})
    values = {"settings": {"proximity_action": "saver"}, "gestures": {"keys": [{"source": "input_1"}, {"source": "power"}]}}
    f = cards.check(None, hub, "a", "b", values)
    assert "settings.proximity_action" in _ids(f, "hint")
    keys = next(x for x in f if x["id"] == "gestures.keys")
    assert keys["detail"] == ["input_1"] and not keys["exclude"]


def test_cards_of() -> None:
    assert cards.cards_of(["saver.view"]) == ["saver"]
    assert cards.cards_of(["settings.theme", "badges.pos"]) == ["badges", "look"]


def test_every_copy_id_has_a_section() -> None:
    """ab 3.1.5b4: jede übertragbare Einstellung steht in einem Abschnitt der Seitenleiste (ids: [...]) – sonst fehlt sie beim Kopieren."""
    import pathlib
    import re

    js = (pathlib.Path(cards.__file__).parent / "frontend" / "hapanel-panel.js").read_text(encoding="utf-8")
    # Bezeichnungen (_idLabel) und Zuordnung von Nachrichten (_copyIds) nennen alle Ids – sie zählen nicht als Abschnitt
    for fn in ("_idLabel(id) {", "_copyIds(msg, d) {"):
        i = js.index(fn)
        js = js[:i] + js[js.index("\n  }\n", i):]
    sections = set(re.findall(r'"((?:settings|saver|badges|voice|gestures|presence|battery|auto_mode|thermostat)\.[a-z_0-9]+)"', js))
    missing = set(cards.universe()) - sections
    assert missing == set(), f"ohne Abschnitt: {sorted(missing)}"
    unknown = {i for i in sections if not i.endswith(".*")} - set(cards.universe())
    assert unknown == set(), f"nicht übertragbar: {sorted(unknown)}"


def test_thermostat_copy(monkeypatch) -> None:
    """ab 3.1.5b6: Thermostat über das Kopierfenster – Zeitplan/Temperaturen ja, Relais/Sensor nie; Ziel aus → Hinweis."""
    import asyncio

    sched = {"mon": [["06:00", "08:00", "comfort"]]}
    src = {"thermostat": {"enabled": True, "relay": 1, "sensor": "sensor.a", "schedule": sched, "presets": {"comfort": 23.0}, "hysteresis": 0.5}}
    tgt = {"thermostat": {"enabled": False, "relay": 0, "sensor": "sensor.b"}}

    class Hub(_Hub):
        async def async_set_thermostat_config(self, dev_id, changes):
            self.got = (dev_id, changes)

    hub = Hub({"a": src, "b": tgt})
    vals = cards._values(None, hub, "a", [], ["thermostat.schedule", "thermostat.presets", "thermostat.hysteresis"])
    th = vals["thermostat"]
    assert th["schedule"]["schedule"]["mon"] == sched["mon"] and th["presets"]["comfort"] == 23.0 and th["hysteresis"] == 0.5
    assert {"relay", "sensor", "enabled", "temp_offset"}.isdisjoint(th)
    assert not {"thermostat.relay", "thermostat.sensor", "thermostat.enabled"} & set(cards.universe())
    monkeypatch.setattr(cards, "_settings", lambda *a: {})
    assert "thermostat.*" in _ids(cards.check(None, hub, "a", "b", vals), "hint")
    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(cards._apply(None, hub, "b", vals))
    finally:
        loop.close()
    dev, changes = hub.got
    assert dev == "b" and changes["schedule"]["mon"] == sched["mon"] and changes["schedule_source"] == "own" and "relay" not in changes


def test_saver_music_view_needs_media() -> None:
    """ab 3.1.5rc2 (HP-149): „Musik läuft“ nur mit Wiedergabe-Entität, Auto-Ein nur mit Ansicht."""
    assert saver.normalize({})["music_view"] is False
    assert saver.normalize({"music_view": True, "music_auto": True})["music_auto"] is False
    n = saver.normalize({"media": ["media_player.wz"], "music_view": True, "music_auto": True})
    assert (n["music_view"], n["music_auto"]) == (True, True)
    assert saver.normalize({"media": ["media_player.wz"], "music_auto": True})["music_auto"] is False
    assert "saver.music_auto" in cards.universe()
    # ab 3.1.5rc6: Auslöser für „Musik läuft“ nur aus den Wiedergabe-Entitäten, Reihenfolge wie media
    n = saver.normalize({"media": ["media_player.a", "media_player.b"], "music_view": True, "music_entities": ["media_player.b", "media_player.x"]})
    assert n["music_entities"] == ["media_player.b"]
    assert saver.normalize({"media": ["media_player.a"], "music_entities": "x"})["music_entities"] == []
    assert "saver.music_entities" in cards.universe()


def test_music_background():
    """ab 3.1.6b1: Hintergrund von „Musik läuft“ und Glas-Abdunkelung werden begrenzt."""
    assert saver.normalize({})["music_bg"] == "cover"
    assert saver.normalize({"music_bg": "photo"})["music_bg"] == "photo"
    assert saver.normalize({"music_bg": "x"})["music_bg"] == "cover"
    assert saver.normalize({"music_glass": 150})["music_glass"] == 90
    assert saver.normalize({"music_glass": "x"})["music_glass"] == 40
    assert saver.normalize({})["music_photo_tint"] == 0
    assert saver.normalize({"music_photo_tint": 250})["music_photo_tint"] == 100
    assert saver.normalize({"music_photo_tint": "x"})["music_photo_tint"] == 0
    assert "saver.music_photo_tint" in cards.universe()
    assert "saver.music_bg" in cards.universe() and "saver.music_glass" in cards.universe()
    # ab 3.1.6b5: Position Uhr/Wetter
    assert saver.normalize({})["music_clock_pos"] == "top_center"
    assert saver.normalize({"music_weather_pos": "bottom_end"})["music_weather_pos"] == "bottom_end"
    assert saver.normalize({"music_clock_pos": "middle"})["music_clock_pos"] == "top_center"
    assert saver.normalize({})["music_no_cover_photo"] is False
    # ab 3.1.7b2: nur bei Apps
    assert saver.normalize({})["music_apps"] == []
    assert saver.normalize({"music_apps": [" Musik ", "musik", "Spotify", ""]})["music_apps"] == ["Musik", "Spotify"]
    assert saver.normalize({"music_apps": "Spotify"})["music_apps"] == []
    assert "saver.music_apps" in cards.universe()
    assert saver.normalize({"music_no_cover_photo": 1})["music_no_cover_photo"] is True
    assert "saver.music_clock_pos" in cards.universe() and "saver.music_weather_pos" in cards.universe()


def test_saver_clock_styles() -> None:
    """ab 3.1.5rc4 (HP-152): Uhren, Schrift und Farbe."""
    n = saver.normalize({"clock": "word", "clock_font": "serif", "clock_color": "#AABBCC"})
    assert (n["clock"], n["clock_font"], n["clock_color"]) == ("word", "serif", "#AABBCC")
    n = saver.normalize({"clock": "cuckoo", "clock_font": "comic", "clock_color": "red"})
    assert (n["clock"], n["clock_font"], n["clock_color"]) == ("digital", "system", "")
    assert "saver.clock_font" in cards.universe()
