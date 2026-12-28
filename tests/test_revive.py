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

    state["front"] = ""

    async def shell(hass, host, cmd, timeout=30.0):
        state["cmds"].append(cmd)
        if cmd == revive.FRONT:
            return state["front"]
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
    fake_adb["front"] = "mResumedActivity: ActivityRecord{1 u0 io.github.chochb.hapanel/.MainActivity t12}"
    await _run(hass, _hub(hass))
    assert fake_adb["cmds"] == ["pidof io.github.chochb.hapanel", revive.FRONT]
    assert ir.async_get(hass).async_get_issue(DOMAIN, "app_revived_wz") is None


async def test_running_screen_asleep_untouched(hass: HomeAssistant, fake_adb) -> None:
    fake_adb["pid"] = "13905"  # kein ResumedActivity: Bildschirm schläft oder unbekanntes Format
    await _run(hass, _hub(hass))
    assert fake_adb["cmds"] == ["pidof io.github.chochb.hapanel", revive.FRONT]


async def test_background_app_brought_to_front(hass: HomeAssistant, fake_adb) -> None:
    """Int#71: X2 nach dem Update – Prozess lebt (von Android geweckt), vorn sind die Android-Einstellungen."""
    fake_adb["pid"] = "4711"
    fake_adb["front"] = "mResumedActivity: ActivityRecord{2 u0 com.android.settings/.FallbackHome t3}"
    await _run(hass, _hub(hass))
    assert fake_adb["cmds"] == ["pidof io.github.chochb.hapanel", revive.FRONT, f"am start -n {revive.PANEL_HOME}"]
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


async def test_start_check_without_proven_autostart(hass: HomeAssistant, fake_adb, monkeypatch) -> None:
    """Int#71 (ab 3.2.8): App meldet kein „start“ → beim Verbinden Stand lesen, dann HOME + Unisoc-Eintrag setzen."""
    monkeypatch.setattr(revive, "START_CHECK_WAIT", 0)
    answers = {revive.HOME_QUERY: "priority=0 preferredOrder=0\n cloud.shelly.stargate/.activities.SplashActivity",
               revive.APSC_QUERY: ""}
    base = adb_mod.async_shell

    async def shell(hass, host, cmd, timeout=30.0):
        if cmd in answers:
            fake_adb["cmds"].append(cmd)
            return answers[cmd]
        return await base(hass, host, cmd, timeout)

    monkeypatch.setattr(adb_mod, "async_shell", shell)
    hub = _hub(hass)
    hub.devices["wz"]["takes_over"] = ["adb"]
    hub.online["wz"] = lambda _m: None
    rev = revive.Revive(hass, hub)
    rev.back("wz")
    await hass.async_block_till_done(wait_background_tasks=True)
    assert fake_adb["cmds"][:3] == [revive.HOME_QUERY, revive.APSC_QUERY, f"cmd package set-home-activity {revive.PANEL_HOME}"]
    assert fake_adb["cmds"][3].startswith("su 0 sh -c ") and "appPowerSaveConfig.xml" in fake_adb["cmds"][3]
    res = hub.devices["wz"]["start_check"]
    assert res["home_is_panel"] is False and res["autolaunch"] is None and "stargate" in res["home"]
    # gleich wieder verbunden: nicht erneut (höchstens alle 6 h)
    fake_adb["cmds"].clear()
    rev.back("wz")
    await hass.async_block_till_done(wait_background_tasks=True)
    assert fake_adb["cmds"] == []


async def test_start_check_skipped_with_proven_autostart(hass: HomeAssistant, fake_adb, monkeypatch) -> None:
    monkeypatch.setattr(revive, "START_CHECK_WAIT", 0)
    hub = _hub(hass)
    hub.devices["wz"]["takes_over"] = ["adb", "start"]
    hub.online["wz"] = lambda _m: None
    revive.Revive(hass, hub).back("wz")
    await hass.async_block_till_done(wait_background_tasks=True)
    assert fake_adb["cmds"] == [] and "start_check" not in hub.devices["wz"]
