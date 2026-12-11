"""Shelly Stargate display automation off while HA Panel runs (ab 3.0.1b5)."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import stargate_ui  # noqa: E402


class FakeStargate:
    def __init__(self, radar: bool = True) -> None:
        self.ui = {"brightness": {"auto": True, "level": 0, "min_level": 1, "auto_dim": {"enable": True, "timeout": 5}}}
        self.radar = radar
        self.wake = True
        self.calls: list[str] = []

    async def rpc(self, hass, host, method, params=None):
        self.calls.append(method)
        if method == "Ui.GetConfig":
            return self.ui
        if method == "Motion.GetConfig":
            if not self.radar:
                raise RuntimeError("no motion")
            return {"wake_screen": self.wake}
        if method == "Ui.SetConfig":
            b = params["config"]["brightness"]
            self.ui["brightness"]["auto"] = b["auto"]
            self.ui["brightness"]["auto_dim"].update(b["auto_dim"])
            return {"restart_required": False}
        if method == "Motion.SetConfig":
            self.wake = params["config"]["wake_screen"]
            return {"restart_required": False}
        raise AssertionError(method)


@pytest.mark.parametrize("radar", [True, False])
async def test_quiet_and_restore(monkeypatch, radar: bool) -> None:
    fake = FakeStargate(radar)
    monkeypatch.setattr(stargate_ui, "_rpc", fake.rpc)
    dev: dict = {}
    assert await (stargate_ui.async_quiet(None, "h", dev)) is True
    assert fake.ui["brightness"]["auto"] is False and fake.ui["brightness"]["auto_dim"]["enable"] is False
    assert fake.wake is (not radar)
    assert dev[stargate_ui.KEY] == {"auto": True, "auto_dim": True, "auto_dim_timeout": 5, "wake_screen": True if radar else None}
    # second connect: nothing to do, saved originals stay
    assert await (stargate_ui.async_quiet(None, "h", dev)) is False
    assert stargate_ui.KEY in dev
    assert await (stargate_ui.async_restore(None, "h", dev)) is True
    assert fake.ui["brightness"]["auto"] is True and fake.ui["brightness"]["auto_dim"] == {"enable": True, "timeout": 5}
    assert fake.wake is True and stargate_ui.KEY not in dev
    assert await (stargate_ui.async_restore(None, "h", dev)) is False
