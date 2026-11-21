"""Integrationstest mit echter HA-Testumgebung (pytest-homeassistant-custom-component)."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant import config_entries  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.setup import async_setup_component  # noqa: E402

DOMAIN = "hapanel"


@pytest.fixture(autouse=True)
def _auto_custom(enable_custom_integrations):
    """Die Testumgebung bringt ein eigenes custom_components-Paket mit; unseres anhängen."""
    import sys
    from pathlib import Path

    import custom_components

    ours = str(Path(__file__).parents[1] / "custom_components")
    if ours not in list(custom_components.__path__):
        custom_components.__path__.append(ours)
    sys.modules.pop("custom_components.hapanel", None)
    yield


_REAL_AUTHORIZE = None


@pytest.fixture(autouse=True)
def _no_approval(monkeypatch):
    """Diese Tests prüfen die Funktionen hinter der Anmeldung; Freigabe und Schlüssel prüft test_approval.py."""
    from custom_components.hapanel import devices

    global _REAL_AUTHORIZE
    _REAL_AUTHORIZE = devices.DeviceHub.authorize
    monkeypatch.setattr(devices.DeviceHub, "authorize", lambda self, dev_id, key: ("ok", None))
    yield


async def _setup(hass: HomeAssistant):
    assert await async_setup_component(hass, "http", {})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] == "form"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    return result["result"]


async def test_setup_panel_and_ws(hass: HomeAssistant, hass_ws_client) -> None:
    entry = await _setup(hass)
    assert "hapanel-builder" in hass.data["frontend_panels"]

    # zweiter Eintrag nicht möglich
    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert again["type"] == "abort"

    ws = await hass_ws_client(hass)
    cfg = {"kiosk_mode": {}, "views": [{"type": "sections", "sections": [{"cards": [{"type": "entities"}]}]}]}
    await ws.send_json({"id": 1, "type": "hapanel/analyze", "url_path": "db-x", "config": cfg})
    res = await ws.receive_json()
    assert res["success"], res
    assert res["result"]["summary"]["level"] == "unsupported"

    targets = [["kiosk_mode"], ["views", 0, "sections", 0, "cards", 0]]
    await ws.send_json({"id": 2, "type": "hapanel/apply", "config": cfg, "targets": targets})
    res = await ws.receive_json()
    assert res["result"]["config"] == {"views": [{"type": "sections", "sections": [{"cards": []}]}]}

    for i in range(12):
        await ws.send_json({"id": 10 + i, "type": "hapanel/backup/save", "url_path": "db-x", "config": {"n": i}})
        assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 30, "type": "hapanel/backup/list", "url_path": "db-x"})
    lst = (await ws.receive_json())["result"]
    assert len(lst) == 10 and "config" not in lst[0]
    await ws.send_json({"id": 31, "type": "hapanel/backup/get", "backup_id": lst[0]["id"]})
    assert (await ws.receive_json())["result"]["config"] == {"n": 11}

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert "hapanel-builder" not in hass.data["frontend_panels"]


async def test_non_admin_rejected(hass: HomeAssistant, hass_ws_client, hass_admin_user) -> None:
    await _setup(hass)
    hass_admin_user.groups = []
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/analyze", "config": {}})
    res = await ws.receive_json()
    assert not res["success"] and res["error"]["code"] == "unauthorized"


async def test_device_preview_roundtrip(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    device = await hass_ws_client(hass)
    builder = await hass_ws_client(hass)

    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "name": "Arbeitszimmer",
                            "width": 720, "height": 1440, "density": 1.5, "app_version": "0.8", "dashboard": "db-x"})
    assert (await device.receive_json())["success"]

    await hass.async_block_till_done()
    await builder.send_json({"id": 1, "type": "hapanel/devices"})
    devs = (await builder.receive_json())["result"]
    assert devs[0]["device_id"] == "az" and devs[0]["online"] is True and devs[0]["width"] == 720
    # Reiter „Display“: HA-Gerät und Entitäten je Schlüssel
    ents = devs[0]["entities"]
    assert devs[0]["ha_device_id"] and ents["dashboard"].startswith("select.") and ents["screen_saver"].startswith("switch.")
    assert ents["connected"].startswith("binary_sensor.") and devs[0]["elevate"]["device_id"] is None

    # Vorschau anfordern; das "Display" antwortet
    await builder.send_json({"id": 2, "type": "hapanel/preview", "device_id": "az", "config": {"views": []}, "view": 0, "scale": 0.5})
    ev = await device.receive_json()
    assert ev["type"] == "event" and ev["event"]["type"] == "render" and ev["event"]["scale"] == 0.5
    req = ev["event"]["request_id"]
    await device.send_json({"id": 2, "type": "hapanel/device/render_result", "request_id": req, "image": "abc", "width": 360, "height": 720})
    assert (await device.receive_json())["success"]
    res = await builder.receive_json()
    assert res["success"] and res["result"]["image"] == "abc" and res["result"]["width"] == 360

    # Fehler vom Display wird durchgereicht
    await builder.send_json({"id": 3, "type": "hapanel/preview", "device_id": "az", "source": "screen"})
    req = (await device.receive_json())["event"]["request_id"]
    await device.send_json({"id": 3, "type": "hapanel/device/render_result", "request_id": req, "error": "kaputt"})
    await device.receive_json()
    res = await builder.receive_json()
    assert not res["success"] and res["error"]["message"] == "kaputt"
    assert res["error"]["translation_key"] == "device_error" and res["error"]["translation_placeholders"] == {"error": "kaputt"}

    # App ab 0.21: Fehler mit Schlüssel
    await builder.send_json({"id": 31, "type": "hapanel/preview", "device_id": "az", "source": "screen"})
    req = (await device.receive_json())["event"]["request_id"]
    await device.send_json({"id": 31, "type": "hapanel/device/render_result", "request_id": req,
                            "error": "Display is rendering another preview", "error_key": "busy"})
    await device.receive_json()
    res = await builder.receive_json()
    assert not res["success"] and res["error"]["translation_key"] == "app_busy" and res["error"]["message"] == "Display is rendering another preview"

    # Gerät trennt -> offline, Vorschau schlägt sofort fehl
    await device.close()
    await hass.async_block_till_done()
    await builder.send_json({"id": 40, "type": "hapanel/devices"})
    assert (await builder.receive_json())["result"][0]["online"] is False
    await builder.send_json({"id": 41, "type": "hapanel/preview", "device_id": "az", "source": "screen"})
    res = await builder.receive_json()
    assert not res["success"] and res["error"]["code"] == "not_found"
    assert res["error"]["translation_key"] == "device_offline" and res["error"]["translation_domain"] == DOMAIN


async def test_device_commands_without_admin(hass: HomeAssistant, hass_ws_client, hass_admin_user) -> None:
    await _setup(hass)
    hass_admin_user.groups = []
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "d1"})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 2, "type": "hapanel/preview", "device_id": "d1", "source": "screen"})
    assert (await ws.receive_json())["error"]["code"] == "unauthorized"


async def test_report_language(hass: HomeAssistant, hass_ws_client) -> None:
    """Prüfliste in der Benutzersprache: Text kommt in der gewünschten Sprache, ohne Angabe in der Systemsprache."""
    await _setup(hass)
    hass.config.language = "de"
    device = await hass_ws_client(hass)
    page = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "name": "AZ", "app_version": "0.20", "dashboard": "db-gibts-nicht"})
    assert (await device.receive_json())["success"]

    async def report(i: int, **extra):
        await page.send_json({"id": i, "type": "hapanel/report", "device_id": "az", "refresh": True, **extra})
        res = await page.receive_json()
        assert res["success"], res
        return res["result"]

    from custom_components.hapanel.i18n import text

    de = await report(1)
    en = await report(2, language="en-GB")
    fr = await report(3, language="fr")
    assert de["error"] == text("de", "error_dashboard_missing", url="db-gibts-nicht")
    assert en["error"] == text("en", "error_dashboard_missing", url="db-gibts-nicht")
    assert fr["error"] == en["error"] != de["error"]


async def test_device_theme(hass: HomeAssistant, hass_ws_client) -> None:
    """Ab 0.18: Theme an jede Ansicht des Dashboards (mit Sicherung), Modus je Display in der Integration."""
    await _setup(hass)
    assert await async_setup_component(hass, "lovelace", {})
    page = await hass_ws_client(hass)
    await page.send_json({"id": 1, "type": "lovelace/dashboards/create", "url_path": "db-x", "title": "X", "mode": "storage"})
    assert (await page.receive_json())["success"]
    await page.send_json({"id": 2, "type": "lovelace/config/save", "url_path": "db-x",
                          "config": {"views": [{"title": "A"}, {"title": "B", "theme": "alt"}]}})
    assert (await page.receive_json())["success"]

    device = await hass_ws_client(hass)
    st = {"theme": "", "mode": "auto", "effective": "default", "dark": False}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.06", "dashboard": "db-x", "theme": st})
    res = await device.receive_json()
    assert res["success"] and "mode" not in res["result"]
    await page.send_json({"id": 3, "type": "hapanel/devices"})
    assert (await page.receive_json())["result"][0]["theme"] == st

    await page.send_json({"id": 4, "type": "hapanel/device/set_theme", "device_id": "az", "theme": "walldisplay", "mode": "dark"})
    assert (await page.receive_json())["result"] == {"ok": True}
    assert (await device.receive_json())["event"] == {"type": "set_mode", "mode": "dark"}
    await page.send_json({"id": 5, "type": "lovelace/config", "url_path": "db-x"})
    cfg = (await page.receive_json())["result"]
    assert [v.get("theme") for v in cfg["views"]] == ["walldisplay", "walldisplay"]
    await page.send_json({"id": 6, "type": "hapanel/backup/list", "url_path": "db-x"})
    assert (await page.receive_json())["result"]

    # Standard-Theme: theme entfernt; eine neue Anmeldung bekommt den Modus mit
    await page.send_json({"id": 7, "type": "hapanel/device/set_theme", "device_id": "az", "theme": "", "mode": "light"})
    assert (await page.receive_json())["success"]
    await page.send_json({"id": 8, "type": "lovelace/config", "url_path": "db-x"})
    assert all("theme" not in v for v in (await page.receive_json())["result"]["views"])
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.06", "dashboard": "db-x"})
    assert (await device2.receive_json())["result"]["mode"] == "light"

    # unbekanntes Gerät
    await page.send_json({"id": 9, "type": "hapanel/device/set_theme", "device_id": "gibtsnicht", "theme": "", "mode": "auto"})
    assert not (await page.receive_json())["success"]


async def test_login_issue(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """Zugang: App mit Langzeit-Token bekommt einen Refresh-Token (set_login); passt er, bleibt er."""
    from custom_components.hapanel import login
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    user = await hass.auth.async_create_user("Shelly Elevate", group_ids=["system-users"], local_only=True)

    async def _user(_hass):
        return user

    monkeypatch.setattr(login, "async_user", _user)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.06",
                            "login": {"type": "token", "client_id": ""}})
    assert (await device.receive_json())["success"]
    ev = (await device.receive_json())["event"]
    assert ev["type"] == "set_login" and ev["client_id"] == login.CLIENT_ID and ev["refresh_token"]
    await device.send_json({"id": 2, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    hub = get_hub(hass)
    tid = hub.logins["az"]
    tok = hass.auth.async_get_refresh_token(tid)
    tok = await tok if hasattr(tok, "__await__") else tok
    assert tok.user.id == user.id and tok.client_id == login.CLIENT_ID and tok.token == ev["refresh_token"]

    # App meldet sich mit diesem Refresh-Token an (Hash passt): nichts Neues
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07",
                             "login": {"type": "refresh", "client_id": login.CLIENT_ID, "hash": login.token_hash(ev["refresh_token"])}})
    assert (await device2.receive_json())["success"]
    await hass.async_block_till_done()
    assert hub.logins["az"] == tid

    # App hat einen anderen Token (Hash passt nicht): neuer Zugang, der alte wird widerrufen
    device3 = await hass_ws_client(hass)
    await device3.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07",
                             "login": {"type": "refresh", "client_id": login.CLIENT_ID, "hash": "0000000000000000"}})
    assert (await device3.receive_json())["success"]
    ev3 = (await device3.receive_json())["event"]
    assert ev3["type"] == "set_login"
    await device3.send_json({"id": 2, "type": "hapanel/device/render_result", "request_id": ev3["request_id"], "ok": True})
    assert (await device3.receive_json())["success"]
    await hass.async_block_till_done()
    assert hub.logins["az"] != tid and hass.auth.async_get_refresh_token(tid) is None


async def test_install(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """hapanel.install: APK über den adb-Zugang der Shelly-Elevate-Integration, ShellyElevate einstellen, Einrichtung per adb."""
    from custom_components.hapanel import devices as _devices

    monkeypatch.undo()  # echte Freigabe (die autouse-Attrappe würde jede Anmeldung durchlassen)
    monkeypatch.setattr(_devices.DeviceHub, "authorize", _REAL_AUTHORIZE)
    from pathlib import Path
    from types import SimpleNamespace

    from homeassistant.helpers import device_registry as dr
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import login
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    user = await hass.auth.async_create_user("Shelly Elevate", group_ids=["system-users"], local_only=True)

    async def _user(_hass):
        return user

    monkeypatch.setattr(login, "async_user", _user)
    hass.config.internal_url = "http://192.0.2.13:8123"
    apk = Path(hass.config.path("hapanel"))
    apk.mkdir(parents=True, exist_ok=True)
    (apk / "hapanel.apk").write_bytes(b"APK")

    calls: dict = {"apk": None, "shell": [], "settings": None}

    class Adb:
        async def async_install_apk(self, data, progress=None):
            calls["apk"] = data

        async def async_shell(self, command, *, timeout=30, auth_timeout=5):
            calls["shell"].append(command)
            return "a1b2c3d4e5f60718\n" if "android_id" in command else ""

    se = MockConfigEntry(domain="shellyelevateintegration", title="Wall Display X2", data={"host": "192.0.2.120"})
    se.add_to_hass(hass)
    se.runtime_data = SimpleNamespace(adb=Adb())
    se_dev = dr.async_get(hass).async_get_or_create(config_entry_id=se.entry_id, identifiers={("shellyelevateintegration", "x2")})

    async def set_settings(call):
        calls["settings"] = dict(call.data)

    hass.services.async_register("shellyelevateintegration", "set_settings", set_settings)

    res = await hass.services.async_call("hapanel", "install", {"device_id": se_dev.id, "dashboard": "db-arbeitszimmer"},
                                         blocking=True, return_response=True)
    assert res["dashboard"] == "db-arbeitszimmer" and "display_id" not in res
    assert calls["apk"] == b"APK"
    assert calls["settings"]["settings"] == {"displayModule": "app", "app.package": "io.github.chochb.hapanel", "app.keepInFront": True, "liteMode": False}
    cmd = calls["shell"][-1]
    assert cmd.startswith("am start -n io.github.chochb.hapanel/.MainActivity") and "--es dashboard db-arbeitszimmer" in cmd
    assert "--es key " in cmd and "--es refresh_token " in cmd and "--es url http://192.0.2.13:8123" in cmd
    hub = get_hub(hass)
    assert not any("android_id" in c for c in calls["shell"])
    key = cmd.split("--es key ")[1].split()[0]
    assert len(hub.setups) == 1 and not hub.keys

    # erste Anmeldung der App mit diesem Schlüssel: Kennung bekommt Schlüssel, Zugang und Dashboard
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "appid1234567890a", "app_version": "1.07", "key": key})
    res2 = await ws.receive_json()
    while res2.get("type") == "event":  # z. B. set_dashboard (Dashboard der Einrichtung) vor der Antwort
        res2 = await ws.receive_json()
    assert res2["success"] and "pending" not in res2["result"]
    await hass.async_block_till_done()
    assert "appid1234567890a" in hub.keys and "appid1234567890a" in hub.logins and not hub.setups
    assert hub.devices["appid1234567890a"]["target"] == "db-arbeitszimmer"
    assert hass.states.async_entity_ids("binary_sensor")

    # nur aktualisieren: nur die APK
    calls["shell"].clear()
    res = await hass.services.async_call("hapanel", "install", {"device_id": se_dev.id, "update_only": True}, blocking=True, return_response=True)
    assert res == {"installed": True, "updated_only": True} and calls["shell"] == []

    # kein Shelly-Elevate-Gerät
    import pytest as _pt
    from homeassistant.exceptions import ServiceValidationError

    other = dr.async_get(hass).async_get_or_create(config_entry_id=(await _first_entry(hass)).entry_id, identifiers={("x", "y")})
    with _pt.raises(ServiceValidationError):
        await hass.services.async_call("hapanel", "install", {"device_id": other.id}, blocking=True, return_response=True)


async def _first_entry(hass):
    return hass.config_entries.async_entries("hapanel")[0]


async def test_night_switch(hass: HomeAssistant, hass_ws_client) -> None:
    """Schalter „Dunkelmodus“: Wert in der Anmeldeantwort, Umschalten als Auftrag set_night."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.38"})
    res = await device.receive_json()
    assert res["success"] and res["result"] == {"night": False, "debug": False, "screen": {}}
    await hass.async_block_till_done()
    ent = next(e for e in hass.states.async_entity_ids("switch") if e.endswith("dunkelmodus") or e.endswith("dark_mode"))
    assert hass.states.get(ent).state == "off"

    task = hass.async_create_task(hass.services.async_call("switch", "turn_on", {"entity_id": ent}, blocking=True))
    ev = (await device.receive_json())["event"]
    assert ev["type"] == "set_night" and ev["dark"] is True
    await device.send_json({"id": 2, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    assert (await device.receive_json())["success"]
    await task
    assert hass.states.get(ent).state == "on"

    # neue Anmeldung bekommt den gespeicherten Wert
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.38"})
    assert (await device2.receive_json())["result"] == {"night": True, "debug": False, "screen": {}}


async def test_debug_switch(hass: HomeAssistant, hass_ws_client) -> None:
    """Schalter „Debug Vorladen“: Auftrag set_debug, Ergebnis der Prüfung als Attribute."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.73"})
    assert (await device.receive_json())["result"]["debug"] is False
    await hass.async_block_till_done()
    ent = next(e for e in hass.states.async_entity_ids("switch") if "debug" in e)
    task = hass.async_create_task(hass.services.async_call("switch", "turn_on", {"entity_id": ent}, blocking=True))
    ev = (await device.receive_json())["event"]
    assert ev["type"] == "set_debug" and ev["on"] is True
    await device.send_json({"id": 2, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    assert (await device.receive_json())["success"]
    await task
    assert hass.states.get(ent).state == "on"
    r = {"ok": True, "pages": "2/2", "details": "10/10", "page_hits": 3, "page_misses": 0, "detail_hits": 4, "detail_misses": 1, "missing": []}
    await device.send_json({"id": 3, "type": "hapanel/device/state", "device_id": "az", "debug_result": r})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    a = hass.states.get(ent).attributes
    assert a["pruefung"] == "ok" and a["seiten"] == "2/2" and a["details_treffer"] == "4/5"


async def test_timer_presets(hass: HomeAssistant, hass_ws_client, hass_admin_user) -> None:
    """Timer-Voreinstellungen aus den Entitätsoptionen – auch für Nicht-Admin (Display)."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    reg = er.async_get(hass)
    e = reg.async_get_or_create("timer", "timer", "eier", suggested_object_id="eier")
    reg.async_update_entity_options(e.entity_id, "timer", {"presets": [300, "600", 0, "x"]})
    reg.async_get_or_create("timer", "timer", "leer", suggested_object_id="leer")
    hass_admin_user.groups = []
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/timer_presets"})
    res = await ws.receive_json()
    assert res["success"] and res["result"]["presets"] == {"timer.eier": [300, 600]}


async def test_stats(hass: HomeAssistant, hass_ws_client) -> None:
    """Messwerte per device/state „stats“: Sensoren mit Wert und Attributen, nach Trennung nicht verfügbar."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.92"})
    await device.receive_json()
    await hass.async_block_till_done()
    from homeassistant.helpers import entity_registry as er

    reg = er.async_get(hass)
    load = reg.async_get_entity_id("sensor", "hapanel", "az_loadavg")
    app_ram = reg.async_get_entity_id("sensor", "hapanel", "az_app_ram")
    assert hass.states.get(load).state == "unavailable"
    st = {"loadavg": 5.9, "load_5m": 6.1, "load_15m": 6.2, "cores": 4, "ram": 61.0, "ram_total_mb": 1900, "ram_free_mb": 740, "low_memory": 0,
          "app_cpu": 3.2, "app_ram": 182, "app_heap_mb": 40}
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "az", "stats": st})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert hass.states.get(load).state == "5.9" and hass.states.get(load).attributes["cores"] == 4
    assert hass.states.get(app_ram).state == "182"
    await device.close()
    await hass.async_block_till_done()
    assert hass.states.get(load).state == "unavailable"


async def test_elevate_check(hass: HomeAssistant, hass_ws_client) -> None:
    """ShellyElevate-Gegenprüfung (ohne Anzeigemodul, alte Regel): Zuordnung über IP, Konflikte als Reparatur, Auflösung nach Korrektur."""
    from types import SimpleNamespace

    from homeassistant.helpers import issue_registry as ir
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    await _setup(hass)
    se = MockConfigEntry(domain="shellyelevateintegration", title="X2 Arbeitszimmer", data={"host": "192.0.2.120"})
    se.add_to_hass(hass)
    se.runtime_data = SimpleNamespace(settings={"liteMode": False, "screenSaver": True, "automaticBrightness": False, "publishSwipeEvents": True})
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.95",
                            "network": {"ip": "192.0.2.120", "mac": "02:00:00:00:00:00"}, "takes_over": ["screen", "gestures"]})
    await device.receive_json()
    await hass.async_block_till_done()
    issues = [i for (d, i) in ir.async_get(hass).issues if d == "hapanel" and i.startswith("elevate_az_")]
    assert len(issues) == 1
    ph = ir.async_get(hass).issues[("hapanel", issues[0])].translation_placeholders
    # liteMode immer, screenSaver wegen „screen“; Gesten ohne Regel → publishSwipeEvents bleibt unbeanstandet
    assert ph["count"] == "2" and "liteMode" in ph["settings"] and "screenSaver" in ph["settings"] and "publishSwipeEvents" not in ph["settings"]
    se.runtime_data.settings.update({"liteMode": True, "screenSaver": False})
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "az", "stats": {"ram": 40}})
    await device.receive_json()
    await hass.async_block_till_done()
    assert not [i for (d, i) in ir.async_get(hass).issues if d == "hapanel" and i.startswith("elevate_")]
    ent = next(e for e in hass.states.async_entity_ids("binary_sensor"))
    assert hass.states.get(ent).attributes["shellyelevate"] == "ok"


async def test_screen(hass: HomeAssistant, hass_ws_client) -> None:
    """Bildschirm: Zustand aus der App, Licht/Taste/Schalter als Auftrag set_screen, Einstellungen gespeichert."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.98"})
    assert (await device.receive_json())["result"]["screen"] == {}
    await hass.async_block_till_done()
    reg = er.async_get(hass)
    light = reg.async_get_entity_id("light", "hapanel", "az_screen")
    saver = reg.async_get_entity_id("switch", "hapanel", "az_screen_saver")
    wake = reg.async_get_entity_id("button", "hapanel", "az_screen_wake")
    assert hass.states.get(light).state == "unavailable"
    st = {"available": True, "enabled": False, "on": False, "brightness": 180, "delay": 15, "wake_proximity": True, "wake_touch": True}
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "az", "screen": st})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert hass.states.get(light).state == "off" and hass.states.get(saver).state == "off"

    ids = iter(range(100, 200))

    async def answer(expect: dict) -> None:
        ev = (await device.receive_json())["event"]
        assert ev["type"] == "set_screen" and all(ev[k] == v for k, v in expect.items())
        await device.send_json({"id": next(ids), "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
        assert (await device.receive_json())["success"]

    task = hass.async_create_task(hass.services.async_call("button", "press", {"entity_id": wake}, blocking=True))
    await answer({"on": True})
    await task
    task = hass.async_create_task(hass.services.async_call("switch", "turn_on", {"entity_id": saver}, blocking=True))
    await answer({"enabled": True})
    await task
    # Helligkeit von Hand schaltet die Automatik aus
    task = hass.async_create_task(hass.services.async_call("light", "turn_on", {"entity_id": light, "brightness": 120}, blocking=True))
    await answer({"on": True, "brightness": 120, "auto_brightness": False})
    await task
    # Einstellung gespeichert und bei neuer Anmeldung mitgegeben
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.98"})
    assert (await device2.receive_json())["result"]["screen"] == {"enabled": True, "brightness": 120, "auto_brightness": False}


async def test_elevate_start_app(hass: HomeAssistant, hass_ws_client) -> None:
    """Start: ShellyElevate mit Anzeigemodul soll HA Panel starten (displayModule=app, Paket, Lite-Modus aus)."""
    from types import SimpleNamespace

    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import issue_registry as ir
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import elevate

    await _setup(hass)
    se = MockConfigEntry(domain="shellyelevateintegration", title="X2", data={"host": "192.0.2.120"})
    se.add_to_hass(hass)
    # Paket nie gesetzt (fehlt), Lite-Modus an, Web-Dashboard gewählt
    se.runtime_data = SimpleNamespace(settings={"displayModule": "webview", "app.keepInFront": True, "liteMode": True, "screenSaver": True})
    se_dev = dr.async_get(hass).async_get_or_create(config_entry_id=se.entry_id, identifiers={("shellyelevateintegration", "x2")},
                                                    connections={(dr.CONNECTION_NETWORK_MAC, "02:00:00:53:e0:a7")})
    calls = []

    async def set_settings(call):
        calls.append(dict(call.data))
        se.runtime_data.settings.update(call.data["settings"])

    hass.services.async_register("shellyelevateintegration", "set_settings", set_settings)
    [hp] = hass.config_entries.async_entries("hapanel")
    dr.async_get(hass).async_update_device(
        dr.async_get(hass).async_get_or_create(config_entry_id=hp.entry_id, identifiers={("hapanel", "az")}, name="Pegasus").id,
        name_by_user="Wall Display X2")
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "name": "Pegasus", "app_version": "1.03",
                            "network": {"ip": "203.0.113.9", "mac": "02:00:00:53:E0:A7"}, "takes_over": []})
    await device.receive_json()
    await hass.async_block_till_done()
    # Zuordnung über die MAC (IP passt absichtlich nicht); eigenes Gerät mit MAC und Verweis „verbunden über“
    [own] = [d for d in dr.async_entries_for_config_entry(dr.async_get(hass), hp.entry_id) if ("hapanel", "az") in d.identifiers]
    assert (dr.CONNECTION_NETWORK_MAC, "02:00:00:53:e0:a7") in own.connections and own.via_device_id == se_dev.id and own.id != se_dev.id
    [iid] = [i for (d, i) in ir.async_get(hass).issues if d == "hapanel" and i.startswith("elevate_az_")]
    ph = ir.async_get(hass).issues[("hapanel", iid)].translation_placeholders
    # Name aus dem Geräteregister (in HA umbenannt), nicht der von der App gemeldete
    assert ph["display"] == "Wall Display X2"
    # screenSaver ohne Übernahme „screen“ unbeanstandet
    assert ph["count"] == "3" and "screenSaver" not in ph["settings"]
    assert all(k in ph["settings"] for k in ("displayModule", "app.package", "liteMode"))
    dev = {"network": {"mac": "02:00:00:53:e0:a7"}, "takes_over": []}
    assert await elevate.async_fix(hass, dev) == {"changed": {"displayModule": "app", "app.package": "io.github.chochb.hapanel", "liteMode": False}}
    # Reihenfolge: Anzeigemodul vor Lite-Modus
    assert list(calls[0]["settings"]) == ["displayModule", "app.package", "liteMode"] and calls[0]["device_id"] == [se_dev.id]
    assert elevate.check(hass, dev)["status"] == "ok"


async def test_elevate_fix(hass: HomeAssistant, hass_ws_client) -> None:
    """Beheben-Dialog: setzt die Sollwerte über shellyelevateintegration.set_settings, danach keine Meldung."""
    from types import SimpleNamespace

    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import issue_registry as ir
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import repairs

    await _setup(hass)
    se = MockConfigEntry(domain="shellyelevateintegration", title="X2", data={"host": "192.0.2.120"})
    se.add_to_hass(hass)
    se.runtime_data = SimpleNamespace(settings={"liteMode": True, "screenSaver": True, "automaticBrightness": True})
    se_dev = dr.async_get(hass).async_get_or_create(config_entry_id=se.entry_id, identifiers={("shellyelevateintegration", "x2")})
    calls = []

    async def set_settings(call):
        calls.append(dict(call.data))
        se.runtime_data.settings.update(call.data["settings"])

    hass.services.async_register("shellyelevateintegration", "set_settings", set_settings)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.98",
                            "network": {"ip": "192.0.2.120"}, "takes_over": ["screen"]})
    await device.receive_json()
    await hass.async_block_till_done()
    [iid] = [i for (d, i) in ir.async_get(hass).issues if d == "hapanel" and i.startswith("elevate_az_")]
    assert ir.async_get(hass).issues[("hapanel", iid)].is_fixable
    flow = await repairs.async_create_fix_flow(hass, iid, {"device_id": "az"})
    flow.hass = hass
    flow.flow_id = "x"
    flow.handler = "hapanel"
    assert (await flow.async_step_init())["type"] == "form"
    res = await flow.async_step_confirm({})
    assert res["type"] == "create_entry"
    assert calls == [{"device_id": [se_dev.id], "settings": {"screenSaver": False, "automaticBrightness": False}}]
    await hass.async_block_till_done()
    assert not [i for (d, i) in ir.async_get(hass).issues if d == "hapanel" and i.startswith("elevate_")]

