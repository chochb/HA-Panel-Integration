"""Freigabe neuer Displays und Schlüssel je Display (approval.py)."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant import config_entries  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers import issue_registry as ir  # noqa: E402
from homeassistant.setup import async_setup_component  # noqa: E402

DOMAIN = "hapanel"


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


async def _setup(hass: HomeAssistant):
    assert await async_setup_component(hass, "http", {})
    assert await async_setup_component(hass, "homeassistant", {})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    await hass.async_block_till_done()
    return result["result"]


def _sub(dev_id: str, key=None, **extra):
    msg = {"id": 1, "type": "hapanel/device/subscribe", "device_id": dev_id, "name": "Flur", "app_version": "1.04",
           "network": {"ip": "192.0.2.99", "mac": "02:11:22:33:44:55"}, **extra}
    if key is not None:
        msg["key"] = key
    return msg


def _issues(hass):
    return {i: v for (d, i), v in ir.async_get(hass).issues.items() if d == DOMAIN and i.startswith("pending_")}


async def _flow(hass, iid, dev_id):
    from custom_components.hapanel import repairs

    flow = await repairs.async_create_fix_flow(hass, iid, {"device_id": dev_id})
    flow.hass = hass
    flow.flow_id = "x"
    flow.handler = DOMAIN
    return flow


async def test_new_display_approve(hass: HomeAssistant, hass_ws_client) -> None:
    """Unbekanntes Display wartet; Freigabe schickt einen Schlüssel; mit Schlüssel entsteht das Gerät."""
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    hub = get_hub(hass)
    ws = await hass_ws_client(hass)
    await ws.send_json(_sub("new1", key=""))
    res = await ws.receive_json()
    assert res["success"] and res["result"] == {"pending": True, "reason": "new"}
    await hass.async_block_till_done()
    assert "new1" not in hub.devices and "new1" not in hub.online
    assert not hass.states.async_entity_ids("binary_sensor")
    issues = _issues(hass)
    assert list(issues) == ["pending_new1"] and issues["pending_new1"].translation_key == "device_new"
    assert issues["pending_new1"].is_fixable

    flow = await _flow(hass, "pending_new1", "new1")
    menu = await flow.async_step_init()
    assert menu["type"] == "menu" and menu["menu_options"] == ["approve", "reject"]
    assert (await flow.async_step_approve())["type"] == "create_entry"
    ev = await ws.receive_json()
    key = ev["event"]["key"]
    assert ev["event"]["type"] == "approved" and len(key) >= 32
    assert hub.keys["new1"] != key and not _issues(hass)

    ws2 = await hass_ws_client(hass)
    await ws2.send_json(_sub("new1", key=key))
    res = await ws2.receive_json()
    assert res["success"] and "pending" not in res["result"] and "key" not in res["result"]
    await hass.async_block_till_done()
    assert "new1" in hub.online and hass.states.async_entity_ids("binary_sensor")


async def test_wrong_key_keeps_display_and_reject(hass: HomeAssistant, hass_ws_client) -> None:
    """Falscher Schlüssel: verbundenes Display bleibt, Anmeldung wartet; Ablehnen sperrt bis zum Neustart."""
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    hub = get_hub(hass)
    hub.devices["az"] = {"device_id": "az", "name": "Pegasus"}  # bekannt, vor 0.15
    ws = await hass_ws_client(hass)
    await ws.send_json(_sub("az", key=""))
    res = await ws.receive_json()
    key = res["result"]["key"]  # Übergang: Schlüssel bei der ersten Anmeldung
    await hass.async_block_till_done()
    online = hub.online["az"]

    ws2 = await hass_ws_client(hass)
    await ws2.send_json(_sub("az", key="falsch", name="Fremd"))
    res = await ws2.receive_json()
    assert res["result"] == {"pending": True, "reason": "key"}
    # verbundenes Display bleibt, seine Daten werden nicht überschrieben
    assert hub.online["az"] is online and hub.devices["az"]["name"] == "Flur"
    assert _issues(hass)["pending_az"].translation_key == "device_key"

    # ältere App ohne Feld „key“ bei gespeichertem Schlüssel: ebenfalls nur vorgemerkt
    ws3 = await hass_ws_client(hass)
    await ws3.send_json(_sub("az"))
    assert (await ws3.receive_json())["result"]["reason"] == "key"
    assert hub.online["az"] is online

    flow = await _flow(hass, "pending_az", "az")
    assert (await flow.async_step_reject())["type"] == "create_entry"
    assert (await ws3.receive_json())["event"] == {"type": "rejected"}
    assert not _issues(hass)
    ws4 = await hass_ws_client(hass)
    await ws4.send_json(_sub("az", key="falsch"))
    res = await ws4.receive_json()
    assert not res["success"] and res["error"]["translation_key"] == "device_rejected"
    assert not _issues(hass)

    # das echte Display kommt mit seinem Schlüssel weiter herein
    ws5 = await hass_ws_client(hass)
    await ws5.send_json(_sub("az", key=key))
    assert (await ws5.receive_json())["success"]


async def test_transition_and_old_app(hass: HomeAssistant, hass_ws_client) -> None:
    """Bekanntes Display mit alter App: unverändert ohne Schlüssel; neues Display mit alter App: abgelehnt."""
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    hub = get_hub(hass)
    hub.devices["az"] = {"device_id": "az"}
    ws = await hass_ws_client(hass)
    await ws.send_json(_sub("az"))
    res = await ws.receive_json()
    assert res["success"] and "key" not in res["result"] and "az" not in hub.keys

    ws2 = await hass_ws_client(hass)
    await ws2.send_json(_sub("neu"))
    res = await ws2.receive_json()
    assert not res["success"] and res["error"]["translation_key"] == "device_app_too_old"
    assert not _issues(hass)


async def test_pending_disconnect_removes_issue(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    ws = await hass_ws_client(hass)
    await ws.send_json(_sub("new2", key=""))
    await ws.receive_json()
    await hass.async_block_till_done()
    assert "pending_new2" in _issues(hass)
    await ws.close()
    await hass.async_block_till_done()
    assert not _issues(hass)
