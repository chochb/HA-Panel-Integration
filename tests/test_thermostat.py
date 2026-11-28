"""Thermostat auf dem Display (HP-083) und Funktionen abwählen (HP-086)."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import thermostat  # noqa: E402
from custom_components.hapanel.entity import switched_off  # noqa: E402


class _Hub:
    def __init__(self, dev):
        self.devices = {"d": dev}


def test_clean_schedule_sorts_and_checks():
    s = thermostat.clean_schedule({"mon": [["17:00", "22:00", "comfort"], ["05:30", "08:00", "eco"]]})
    assert s["mon"] == [["05:30", "08:00", "eco"], ["17:00", "22:00", "comfort"]]
    assert s["sun"] == []
    assert thermostat.clean_schedule({"tue": [["20:00", "24:00", "sleep"]]})["tue"] == [["20:00", "24:00", "sleep"]]
    for bad in ({"mon": [["08:00", "08:00", "eco"]]}, {"mon": [["06:00", "09:00", "eco"], ["08:00", "10:00", "eco"]]},
                {"mon": [["06:00", "09:00", "boost"]]}, {"mon": [["6:00", "09:00", "eco"]]}):
        with pytest.raises(ValueError):
            thermostat.clean_schedule(bad)


def test_config_defaults():
    cfg = thermostat.config({"thermostat": {"enabled": True, "presets": {"comfort": 21}}})
    assert cfg["presets"] == {"comfort": 21, "eco": 19.0, "sleep": 18.0, "away": 16.0}
    assert set(cfg["schedule"]) == set(thermostat.DAYS)
    assert cfg["schedule_source"] == "own"


def test_switched_off():
    hub = _Hub({"off": ["input_1"], "thermostat": {"enabled": True, "relay": 0}})
    assert switched_off(hub, "d", "input_1")
    assert switched_off(hub, "d", "relay_1")  # schaltet das Thermostat
    assert not switched_off(hub, "d", "relay_2")
    assert not switched_off(hub, "d", None)
    assert switched_off(hub, "d", "thermostat")


def test_display_sensor_source():
    assert thermostat.sensor_source(None, "display") == ("", "display")


def test_away_not_in_schedule():
    """Abwesend (0.47.0) hat eine Temperatur, ist aber kein Zeitplan-Block."""
    import pytest

    assert thermostat.AWAY in thermostat.TEMPS and thermostat.AWAY not in thermostat.PRESETS
    with pytest.raises(ValueError):
        thermostat.clean_schedule({"mon": [["08:00", "10:00", "away"]]})
