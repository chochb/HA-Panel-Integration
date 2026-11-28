"""Sprachassistent (HP-085, ab 0.46.0)."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import assist_satellite  # noqa: E402
from custom_components.hapanel.entity import switched_off  # noqa: E402


class _Hub:
    def __init__(self, dev):
        self.devices = {"d": dev}


def test_config_defaults_and_bounds():
    assert assist_satellite.config({}) == assist_satellite.DEFAULTS
    cfg = assist_satellite.config({"voice": {"enabled": True, "wake_word": "nope", "sensitivity": 250}})
    assert cfg["enabled"] and cfg["wake_word"] == "okay_nabu" and cfg["sensitivity"] == 100
    assert assist_satellite.payload({"voice": {"wake_word": "hey_jarvis"}})["config"]["wake_word"] == "hey_jarvis"


def test_voice_feature_switched_off():
    assert switched_off(_Hub({}), "d", "voice")
