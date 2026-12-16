"""Absturz, sicherer Modus, Kartenfehler als Reparaturen (health.py, ab 3.1.3b6, Int#56)."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers import issue_registry as ir  # noqa: E402

from custom_components.hapanel import health  # noqa: E402

from test_integration import DOMAIN, _auto_custom, _no_approval, _setup  # noqa: E402,F401 – Fixtures mitnehmen


def test_cards_markdown() -> None:
    md = health.cards_markdown([{"type": "custom:button-card", "phase": "measure", "error": "ArrayIndexOutOfBoundsException: length=0; index=0"}, "x"])
    assert md == "- `custom:button-card` (measure): ArrayIndexOutOfBoundsException: length=0; index=0"
    many = health.cards_markdown([{"type": f"t{i}", "phase": "build", "error": "e"} for i in range(12)])
    assert many.count("\n") == 10 and many.endswith("- … +2")


async def _result(ws, msg_id: int) -> dict:
    """Antwort auf msg_id (Ereignisse an das Display dazwischen überspringen)."""
    while True:
        msg = await ws.receive_json()
        if msg.get("id") == msg_id and msg.get("type") == "result":
            return msg


async def test_health_repairs(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "3.3.4b7"})
    await device.receive_json()
    await hass.async_block_till_done()
    reg = ir.async_get(hass)
    crash = {"at": 1765900000, "error": "ArrayIndexOutOfBoundsException: length=0; index=0",
             "where": "ButtonCustomCard.kt:715", "version": "3.3.4b7"}
    cards = [{"type": "custom:button-card", "phase": "measure", "error": "ArrayIndexOutOfBoundsException: length=0; index=0"}]
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "az",
                            "health": {"safe_mode": True, "safe_reason": crash["error"], "crash": crash, "card_errors": cards}})
    assert (await _result(device, 2))["success"]
    await hass.async_block_till_done()
    c = reg.async_get_issue(DOMAIN, "app_crash_az")
    assert c is not None and c.translation_placeholders["where"] == "ButtonCustomCard.kt:715"
    assert c.translation_placeholders["when"] == "2025-12-16 15:46 UTC"
    s = reg.async_get_issue(DOMAIN, "app_safe_mode_az")
    assert s is not None and s.severity == ir.IssueSeverity.ERROR
    e = reg.async_get_issue(DOMAIN, "card_error_az")
    assert e is not None and e.translation_placeholders["count"] == "1"
    # App wieder normal, keine Kartenfehler: sicherer Modus + Kartenfehler weg, Absturz bleibt (bis ignoriert/Neustart)
    await device.send_json({"id": 3, "type": "hapanel/device/state", "device_id": "az",
                            "health": {"safe_mode": False, "card_errors": []}})
    assert (await _result(device, 3))["success"]
    await hass.async_block_till_done()
    assert reg.async_get_issue(DOMAIN, "app_safe_mode_az") is None
    assert reg.async_get_issue(DOMAIN, "card_error_az") is None
    assert reg.async_get_issue(DOMAIN, "app_crash_az") is not None
    from custom_components.hapanel.devices import get_hub

    assert get_hub(hass).health["az"]["safe_mode"] is False
    await device.close()
    await hass.async_block_till_done()
