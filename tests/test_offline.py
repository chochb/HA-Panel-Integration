"""ab 3.3.4b1: „Bei HA-Ausfall“ je Display, unabhängig vom Thermostat."""
from custom_components.hapanel.devices import offline_config


def test_offline_default_dashboard() -> None:
    assert offline_config({}) == {"mode": "dashboard", "wake": False}


def test_offline_migrates_thermostat_switch() -> None:
    assert offline_config({"thermostat": {"enabled": True}})["mode"] == "local"
    assert offline_config({"thermostat": {"enabled": True, "offline_front": False}})["mode"] == "dashboard"
    assert offline_config({"thermostat": {"enabled": False, "offline_front": True}})["mode"] == "dashboard"


def test_offline_own_setting_wins() -> None:
    dev = {"thermostat": {"enabled": True}, "offline": {"mode": "dashboard", "wake": True}}
    assert offline_config(dev) == {"mode": "dashboard", "wake": True}
    assert offline_config({"offline": {"mode": "bogus"}})["mode"] == "dashboard"
