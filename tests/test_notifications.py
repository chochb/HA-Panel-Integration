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
