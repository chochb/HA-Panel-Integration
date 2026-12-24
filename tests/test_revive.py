"""Wache gegen fremden Force-Stop (revive.py, ab 3.2.3b3): Stargate beendete HA Panel am XL, nichts startete es neu."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers import issue_registry as ir  # noqa: E402

from custom_components.hapanel import adb as adb_mod  # noqa: E402
from custom_components.hapanel import revive  # noqa: E402
from custom_components.hapanel.const import DOMAIN  # noqa: E402
from custom_components.hapanel.devices import get_hub  # noqa: E402


@pytest.fixture
def fake_adb(monkeypatch):
    state = {"open": True, "pid": "", "cmds": []}

    async def port_open(host, timeout=5.0):
        return state["open"]

    async def shell(hass, host, cmd, timeout=30.0):
        state["cmds"].append(cmd)
        return state["pid"] if cmd.startswith("pidof") else ""

    monkeypatch.setattr(adb_mod, "async_port_open", port_open)
    monkeypatch.setattr(adb_mod, "async_shell", shell)
    monkeypatch.setattr(revive, "DELAYS", (0,))
    return state


def _hub(hass: HomeAssistant, app: str = "hapanel"):
    hub = get_hub(hass)
    hub._loaded = True
    hub.devices = {"wz": {"name": "XL", "app": app, "network": {"ip": "10.0.0.5"}}}
    return hub


async def _run(hass: HomeAssistant, hub) -> None:
    rev = revive.Revive(hass, hub)
    rev.watch("wz")
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_starts_stopped_app(hass: HomeAssistant, fake_adb) -> None:
    await _run(hass, _hub(hass))
    assert fake_adb["cmds"] == ["pidof io.github.chochb.hapanel", *revive.CMDS]
    assert ir.async_get(hass).async_get_issue(DOMAIN, "app_revived_wz") is not None


async def test_running_app_untouched(hass: HomeAssistant, fake_adb) -> None:
    fake_adb["pid"] = "13905"
    await _run(hass, _hub(hass))
    assert fake_adb["cmds"] == ["pidof io.github.chochb.hapanel"]
    assert ir.async_get(hass).async_get_issue(DOMAIN, "app_revived_wz") is None


async def test_stargate_mode_and_online_skipped(hass: HomeAssistant, fake_adb) -> None:
    await _run(hass, _hub(hass, app="stargate"))
    hub = _hub(hass)
    hub.online["wz"] = lambda _m: None
    await _run(hass, hub)
    hub.online.clear()
    hub.adb_hold.add("wz")
    await _run(hass, hub)
    assert fake_adb["cmds"] == []


async def test_adb_closed_repair_and_back(hass: HomeAssistant, fake_adb) -> None:
    fake_adb["open"] = False
    hub = _hub(hass)
    rev = revive.Revive(hass, hub)
    rev.watch("wz")
    await hass.async_block_till_done(wait_background_tasks=True)
    reg = ir.async_get(hass)
    assert fake_adb["cmds"] == []
    assert reg.async_get_issue(DOMAIN, "app_stopped_wz") is not None
    rev.back("wz")
    assert reg.async_get_issue(DOMAIN, "app_stopped_wz") is None
