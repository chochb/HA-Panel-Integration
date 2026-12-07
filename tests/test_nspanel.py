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

    shelly = _FakeAdb("Pegasus")
    await installer._async_start_rights(shelly)
    assert not any("screen_brightness_mode" in c for c in shelly.cmds)
    assert not any("nspanelpro" in c for c in shelly.cmds)


def test_is_shelly() -> None:
    """ab 1.4.0: Stargate switch and factory reset only on Shelly Wall Displays."""
    from custom_components.hapanel.const import is_shelly

    for model in ("Pegasus", "Jenna", "Blake", "Atlantis", "SAWD-0A1XX10EU1"):
        assert is_shelly({"model": model})
    for model in ("NSPanelPro", "T65", "", None):
        assert not is_shelly({"model": model})
    assert is_shelly({"model": "T65", "app": "stargate"})
    assert not is_shelly(None)
