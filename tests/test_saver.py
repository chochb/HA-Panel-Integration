"""Bildschirmschoner (HP-043, ab 0.55.0)."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import saver  # noqa: E402


def test_defaults_and_bounds():
    assert saver.config({}) == saver.DEFAULTS
    cfg = saver.config({"saver": {"enabled": 1, "after": 1, "content": "x", "clock": "analog", "weather": "sensor.t",
                                  "entities": ["calendar.a", "calendar.a", "zone.home", "todo.b"] + [f"sensor.s{i}" for i in range(10)]}})
    assert cfg["enabled"] is True and cfg["after"] == 5 and cfg["content"] == "clock" and cfg["clock"] == "analog"
    assert cfg["weather"] == "" and cfg["entities"][:2] == ["calendar.a", "todo.b"] and len(cfg["entities"]) == saver.MAX_ENTITIES
    assert saver.payload({"saver": {"content": "photos"}}) == {"type": "saver_config", "config": {**saver.DEFAULTS, "content": "photos"}}
