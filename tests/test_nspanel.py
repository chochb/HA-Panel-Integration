"""Device profiles beyond Shelly (ab 1.1.0): Sonoff NSPanel Pro names, install rights, diagnostics."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")


@pytest.fixture(autouse=True)
def _auto_custom(enable_custom_integrations):
    import sys
    from pathlib import Path

    import custom_components

    ours = str(Path(__file__).parents[1] / "custom_components")
    if ours not in list(custom_components.__path__):
        custom_components.__path__.append(ours)
    sys.modules.pop("custom_components.hapanel", None)
    yield


def test_device_names() -> None:
    from custom_components.hapanel.const import REFLECTANCE_MODELS, device_label, model_name

    assert device_label("Pegasus") == "Shelly Wall Display X2"
    assert device_label("NSPanelPro") == "Sonoff NSPanel Pro 86"
    assert model_name("NSPanelPro") == "NSPanel Pro 86"
    assert device_label("NSPanelPro120") == "Sonoff NSPanel Pro 120"
    assert "NSPanelPro120" in REFLECTANCE_MODELS
    assert device_label("Tablet") == "Tablet"
    assert device_label("Cally") == "Shelly Wall Display X1i"
    assert model_name("Dayna") == "Wall Display X1"
    # ab 2.2.3: 86 Gen2 (app 2.43 profile), standard proximity sensor
    assert device_label("NSPanelProGen2") == "Sonoff NSPanel Pro 86 Gen2"
    assert "NSPanelProGen2" not in REFLECTANCE_MODELS


def test_apk_source_default() -> None:
    """ab 2.2.3 (#15): never set = GitHub releases; cleared on purpose = files by hand."""
    from custom_components.hapanel import dist

    assert dist.apk_source({}) == dist.DEFAULT_APK_SOURCE
    assert dist.apk_source({"apk_source": ""}) == ""
    assert dist.apk_source({"apk_source": " http://x/dist "}) == "http://x/dist"


class _FakeAdb:
    def __init__(self, model: str) -> None:
        self.model = model
        self.cmds: list[str] = []

    async def async_shell(self, cmd: str) -> str:
        self.cmds.append(cmd)
        return self.model if cmd == "getprop ro.product.model" else ""


async def test_install_rights_per_profile() -> None:
    from custom_components.hapanel import installer

    ns = _FakeAdb("px30_evb")
    await installer._async_start_rights(ns)
    assert "settings put system screen_brightness_mode 0" in ns.cmds
    assert any("WRITE_SETTINGS allow" in c for c in ns.cmds)

    gen2 = _FakeAdb("PX30_Android11")
    await installer._async_start_rights(gen2)
    assert any("WRITE_SETTINGS allow" in c for c in gen2.cmds)
    assert any(c.startswith("chmod 666 /sys/class/st_relay/relay1") for c in gen2.cmds)   # ab 2.4.1

    shelly = _FakeAdb("Pegasus")
    await installer._async_start_rights(shelly)
    assert not any("screen_brightness_mode" in c for c in shelly.cmds)
    assert not any("nspanelpro" in c for c in shelly.cmds)
    assert not any("st_relay" in c for c in shelly.cmds)


def test_is_shelly() -> None:
    """ab 1.4.0: Stargate switch and factory reset only on Shelly Wall Displays."""
    from custom_components.hapanel.const import is_shelly

    for model in ("Pegasus", "Jenna", "Blake", "Atlantis", "SAWD-0A1XX10EU1"):
        assert is_shelly({"model": model})
    for model in ("NSPanelPro", "T65", "", None):
        assert not is_shelly({"model": model})
    assert is_shelly({"model": "T65", "app": "stargate"})
    assert not is_shelly(None)


def test_original_interface() -> None:
    """ab 2.2.3b2: switch back to eWeLink (NSPanel Pro) or the Android launcher + HA Companion (tablets)."""
    from custom_components.hapanel.const import is_shelly
    from custom_components.hapanel.switchover import original_kind, pick_home

    assert original_kind({"model": "Pegasus"}) == "stargate"
    assert original_kind({"model": "NSPanelProGen2"}) == "ewelink"
    assert original_kind({"model": "SM-X200"}) == "companion"
    homes = ["com.eWeLinkControlPanel/com.coolkit.nspanelpro.ui.activity.MainActivity",
             "io.github.chochb.hapanel/io.github.chochb.hapanel.MainActivity",
             "uk.nktnet.webviewkiosk/uk.nktnet.webviewkiosk.HomeActivity",
             "com.android.settings/com.android.settings.FallbackHome"]
    assert pick_home(homes, "ewelink") == homes[0]
    assert pick_home(homes[1:], "ewelink") is None
    tablet = ["io.github.chochb.hapanel/io.github.chochb.hapanel.MainActivity",
              "com.android.launcher3/.uioverrides.QuickstepLauncher"]
    assert pick_home(tablet, "companion") == tablet[1]
    assert pick_home(homes, "companion", stored=homes[2]) == homes[2]
    # a tablet running its original launcher is still no Shelly display
    assert not is_shelly({"model": "SM-X200", "app": "stargate", "original_home": tablet[1]})
    assert is_shelly({"app": "stargate"})


def test_proximity_diagnostic_attributes() -> None:
    """ab 3.0.1b4 (Int#38): raw value, range and learned levels as unrecorded attributes."""
    from types import SimpleNamespace

    from custom_components.hapanel.binary_sensor import Proximity

    ent = Proximity.__new__(Proximity)
    ent.dev_id = "d1"
    ent.hub = SimpleNamespace(hw={"d1": {"proximity": True, "proximity_raw": 0.0, "proximity_range": 5.0,
                                         "proximity_far": 1.0}})
    assert ent.is_on is True
    assert ent.extra_state_attributes == {"raw": 0.0, "range": 5.0, "far_level": 1.0}
    assert {"raw", "range", "far_level", "resting_level", "threshold"} == Proximity._unrecorded_attributes
    ent.hub.hw["d1"] = {"proximity": False}
    assert ent.extra_state_attributes == {}
