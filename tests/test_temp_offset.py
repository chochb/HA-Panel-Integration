"""HA-Panel#53 (ab 3.1.1b6): Korrektur des eingebauten Temperatursensors."""

from __future__ import annotations

from typing import Any

from custom_components.hapanel import layout, number


class _Hub:
    def __init__(self) -> None:
        self.devices: dict[str, dict[str, Any]] = {"az": {"screen": {}, "providers": {"temperature": "hapanel"}}}
        self.sent: list[dict[str, Any]] = []
        self.hass = None

    async def async_set_screen(self, dev_id: str, changes: dict[str, Any]) -> None:
        self.sent.append(changes)
        self.devices[dev_id]["screen"] = {**self.devices[dev_id]["screen"], **changes}


def test_clamp() -> None:
    assert number.clamp_temp_offset(None) == 0.0
    assert number.clamp_temp_offset(-3.46) == -3.5
    assert number.clamp_temp_offset(-12) == -10.0
    assert number.clamp_temp_offset(11) == 10.0


async def test_entity_stores_in_screen_settings(monkeypatch) -> None:
    monkeypatch.setattr(number.TempOffset, "__init__", lambda self, hub, dev_id: (setattr(self, "hub", hub), setattr(self, "dev_id", dev_id), None)[-1])
    hub = _Hub()
    ent = number.TempOffset(hub, "az")
    assert ent.native_value == 0.0 and ent.available
    assert ent.native_min_value == -10 and ent.native_max_value == 10 and ent.native_step == 0.1
    await ent.async_set_native_value(-3.54)
    assert hub.sent == [{"temp_offset": -3.5}]
    assert ent.native_value == -3.5
    assert ent._function == "temperature"


def test_panel_only() -> None:
    assert "temp_offset" in layout.PANEL_ONLY
