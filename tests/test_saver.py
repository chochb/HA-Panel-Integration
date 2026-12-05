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


def test_layout_options() -> None:
    """ab 0.61.0 (HP-110): Lage, Größe, Uhr- und Inhaltsoptionen."""
    from custom_components.hapanel import saver

    cfg = saver.normalize({"positions": {"clock": "tr", "date": "xx", "foo": "c"}, "sizes": {"clock": "l", "weather": "huge"},
                           "time_format": "12", "face_style": "roman", "ticks": "bad", "border": False,
                           "entity_content": ["state", "icon", "x"], "media_content": "title"})
    assert cfg["positions"] == {"clock": "tr"}
    assert cfg["sizes"] == {"clock": "l"}
    assert cfg["time_format"] == "12" and cfg["face_style"] == "roman" and cfg["ticks"] == "minute" and cfg["border"] is False
    assert cfg["entity_content"] == ["icon", "state"]
    assert cfg["media_content"] == ["title", "artist"]
    assert saver.default_slot("photos") == "bl" and saver.default_slot("clock") == "c"


def test_pixabay_motif_filter():
    from custom_components.hapanel import pixabay
    assert pixabay.query("cloudy", "night", "landscape") == "night clouds landscape"
    assert pixabay.fits("night, clouds, landscape, moon", "cloudy", "night", "landscape")
    assert not pixabay.fits("night, clouds, landscape, stars", "cloudy", "night", "landscape")
    assert not pixabay.fits("rain, landscape, moon, night", "rainy", "night", "landscape")
    assert not pixabay.fits("night, clouds, castle, landscape", "cloudy", "night", "landscape")
    assert pixabay.fits("night, clouds, city, skyline", "cloudy", "night", "city")
    assert not pixabay.fits("moon, night, clouds", "cloudy", "night", "landscape")
    assert saver.normalize({"photo_motif": "city"})["photo_motif"] == "city"
    assert saver.normalize({"photo_motif": "x"})["photo_motif"] == "landscape"


def test_backdrop():
    assert saver.normalize({})["backdrop"] == "tiles"
    assert saver.normalize({"backdrop": "scrim"})["backdrop"] == "scrim"
    assert saver.normalize({"backdrop": "x"})["backdrop"] == "tiles"


def test_weather_source_and_pixabay_query():
    from custom_components.hapanel import pixabay, saver
    assert saver.normalize({"weather_source": "pixabay"})["weather_source"] == "pixabay"
    assert saver.normalize({"weather_source": "pexels"})["weather_source"] == "pixabay"
    assert saver.normalize({"weather_source": "x"})["weather_source"] == "repo"
    assert pixabay.query("rainy", "night") == "rain night landscape"
    assert pixabay.query("partlycloudy", "dusk") == "clouds sun landscape sunset"
    assert pixabay.query("clear-night", "night") == "starry night landscape"
    assert pixabay.fits("night, moon, clouds, night sky, landscape", "cloudy", "night")
    assert not pixabay.fits("sky, clouds, blue sky, landscape", "cloudy", "night")
    assert not pixabay.fits("thunderstorm, clouds, night, landscape", "cloudy", "night")
    assert not pixabay.fits("moon, clouds, night, landscape", "cloudy", "day")
    assert pixabay.query("unknown", "day") == "clouds landscape"
