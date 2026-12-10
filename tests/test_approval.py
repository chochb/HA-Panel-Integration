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


def _discovered(hass, dev_id):
    """Offener Discovery-Ablauf zu einem Display (ab 3.0.0b2 statt Reparatur „Neues Display“)."""
    return [f for f in hass.config_entries.flow.async_progress_by_handler(DOMAIN)
            if (f.get("context") or {}).get("unique_id") == f"display_{dev_id}"]


async def test_new_display_approve(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """Unbekanntes Display wartet und erscheint als „Entdeckt“; der Assistent gibt es frei, prüft und endet „bereit“."""
    from custom_components.hapanel import config_flow, selfcheck
    from custom_components.hapanel.devices import get_hub

    monkeypatch.setattr(selfcheck, "REPORT_TIMEOUT", 0.2)
    monkeypatch.setattr(config_flow, "POLL", 0.05)
    monkeypatch.setattr(config_flow, "SETTLE", 0.05)
    await _setup(hass)
    hub = get_hub(hass)
    ws = await hass_ws_client(hass)
    await ws.send_json(_sub("new1", key=""))
    res = await ws.receive_json()
    assert res["success"] and res["result"] == {"pending": True, "reason": "new"}
    await hass.async_block_till_done()
    assert "new1" not in hub.devices and "new1" not in hub.online
    assert not hass.states.async_entity_ids("binary_sensor")
    assert not _issues(hass)
    flows = _discovered(hass, "new1")
    assert len(flows) == 1 and flows[0]["step_id"] == "card"
    assert flows[0]["context"]["title_placeholders"] == {"name": "Flur"}
    fid = flows[0]["flow_id"]

    menu = await hass.config_entries.flow.async_configure(fid, {})
    assert menu["type"] == "menu" and menu["menu_options"] == ["approve", "reject"]
    prog = await hass.config_entries.flow.async_configure(fid, {"next_step_id": "approve"})
    assert prog["type"] == "progress" and prog["step_id"] == "wait"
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

    step = await hass.config_entries.flow.async_configure(fid)
    while step["type"] == "progress":
        await hass.async_block_till_done()
        step = await hass.config_entries.flow.async_configure(fid)
    if step["step_id"] == "functions":
        step = await hass.config_entries.flow.async_configure(fid, {})
    assert step["type"] == "form" and step["step_id"] == "selfcheck"
    assert "Key and access" in step["description_placeholders"]["result"]
    done = await hass.config_entries.flow.async_configure(fid, {"again": False})
    assert done["type"] == "abort" and done["reason"] == "display_ready"
    # ab 3.0.0b3: einziges Display ohne andere → Kanal stabil gesetzt
    assert hub.devices["new1"]["update_channel"] == "stable"
    # kein eigener Eintrag je Display: nur der Hub
    assert [e.unique_id for e in hass.config_entries.async_entries(DOMAIN)] == ["hub"]

    # Selbsttest und Modell-Standard über die Seitenleiste (HP-128, HP-123)
    admin = await hass_ws_client(hass)
    await admin.send_json({"id": 5, "type": "hapanel/config/selfcheck", "device_id": "new1"})
    res = await admin.receive_json()
    assert res["success"] and res["result"]["state"] in ("ok", "warn", "fail")
    items = {i["key"]: i for i in res["result"]["items"]}
    assert items["access"]["state"] == "ok" and items["access"]["name"] == "Key and access"
    assert all("fix" in i for i in items.values() if i["state"] in ("warn", "fail"))
    await admin.send_json({"id": 6, "type": "hapanel/config/profile", "device_id": "new1"})
    res = await admin.receive_json()
    assert res["success"] and res["result"]["saver"]["enabled"] is True


async def test_discovery_reject_and_withdraw(hass: HomeAssistant, hass_ws_client) -> None:
    """Ablehnen im Assistenten sperrt; ein nicht begonnener Ablauf verschwindet, wenn die App trennt."""
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    ws = await hass_ws_client(hass)
    await ws.send_json(_sub("new3", key=""))
    await ws.receive_json()
    await hass.async_block_till_done()
    fid = _discovered(hass, "new3")[0]["flow_id"]
    await hass.config_entries.flow.async_configure(fid, {})
    res = await hass.config_entries.flow.async_configure(fid, {"next_step_id": "reject"})
    assert res["type"] == "abort" and res["reason"] == "rejected"
    assert "new3" in get_hub(hass).rejected

    ws2 = await hass_ws_client(hass)
    await ws2.send_json({**_sub("new4", key=""), "network": {"ip": "192.0.2.98"}})
    await ws2.receive_json()
    await hass.async_block_till_done()
    assert _discovered(hass, "new4")
    await ws2.close()
    await hass.async_block_till_done()
    assert not _discovered(hass, "new4")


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
    assert _discovered(hass, "new2") and not _issues(hass)
    await ws.close()
    await hass.async_block_till_done()
    assert not _discovered(hass, "new2")


def test_profile_kinds() -> None:
    """Werkseinstellungen je Modelltyp: nur vorhandene Funktionen; ohne Anbieter-Meldung nur der Schoner."""
    from types import SimpleNamespace

    from custom_components.hapanel import profile

    def hub(model, providers=None):
        dev = {"model": model}
        if providers is not None:
            dev["providers"] = providers
        return SimpleNamespace(devices={"d": dev})

    assert profile.options(hub("Pegasus"), "d") == {"saver": True}
    assert profile.kind(hub("Pegasus"), "d") == "shelly"
    assert profile.options(hub("Pegasus", {"proximity": "hapanel", "temperature": "hapanel"}), "d") == {
        "proximity": True, "saver": True, "thermostat": False}
    assert profile.kind(hub("NSPanelProGen2"), "d") == "nspanel"
    assert profile.options(hub("SM-T510", {"battery": "hapanel"}), "d") == {"saver": True, "battery": True}


def test_default_channel() -> None:
    """Neues Display übernimmt den Update-Kanal der Mehrheit der übrigen (ohne Auswahl = stabil)."""
    from custom_components.hapanel.dist import default_channel

    assert default_channel({}) == "stable"
    assert default_channel({"a": {"update_channel": "beta"}, "b": {"update_channel": "beta"}, "c": {}}) == "beta"
    assert default_channel({"a": {"update_channel": "beta"}, "b": {}}) == "stable"
    assert default_channel({"a": {"update_channel": "beta"}, "new": {}}, exclude="new") == "beta"
