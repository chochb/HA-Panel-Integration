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


async def test_setup_icons_and_backups(hass: HomeAssistant, hass_ws_client, hass_storage) -> None:
    """Ab 0.19.0: keine Seite in der Seitenleiste mehr, nur das Symbolskript; Entwicklerbefehle entfernt.
    Ab 0.25.0: keine eigenen Sicherungen mehr, alte Datei hapanel.backups wird beim Start gelöscht."""
    hass_storage["hapanel.backups"] = {"version": 1, "key": "hapanel.backups", "data": {"backups": []}}
    entry = await _setup(hass)
    assert "hapanel.backups" not in hass_storage
    assert "hapanel-builder" not in hass.data.get("frontend_panels", {})
    assert hass.data["hapanel_icons_url"].startswith("/hapanel_static/hapanel-icons.js?v=")

    # zweiter Eintrag nicht möglich
    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert again["type"] == "abort"

    ws = await hass_ws_client(hass)
    for i, cmd in enumerate(("hapanel/analyze", "hapanel/apply", "hapanel/preview", "hapanel/devices", "hapanel/report",
                             "hapanel/backup/list", "hapanel/device/set_theme", "hapanel/capabilities"), start=1):
        await ws.send_json({"id": i, "type": cmd})
        res = await ws.receive_json()
        assert not res["success"] and res["error"]["code"] == "unknown_command", (cmd, res)

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert "hapanel_icons_url" not in hass.data


async def test_non_admin_rejected(hass: HomeAssistant, hass_ws_client, hass_admin_user) -> None:
    await _setup(hass)
    hass_admin_user.groups = []
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/icons/missing"})
    res = await ws.receive_json()
    assert not res["success"] and res["error"]["code"] == "unauthorized"


async def test_device_commands_without_admin(hass: HomeAssistant, hass_ws_client, hass_admin_user) -> None:
    await _setup(hass)
    hass_admin_user.groups = []
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "d1"})
    assert (await ws.receive_json())["success"]
    # Rückmeldung zu einem unbekannten Auftrag
    await ws.send_json({"id": 2, "type": "hapanel/device/render_result", "request_id": "gibtsnicht", "ok": True})
    assert (await ws.receive_json())["error"]["code"] == "not_found"


async def test_check_language_and_caps(hass: HomeAssistant, hass_ws_client) -> None:
    """Prüfung: Text in der Systemsprache; ohne gemeldete Fähigkeiten keine Prüfung (capabilities.json entfernt)."""
    from custom_components.hapanel.checker import get_checker
    from custom_components.hapanel.i18n import text

    await _setup(hass)
    hass.config.language = "de"
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "name": "AZ", "app_version": "1.07",
                            "dashboard": "db-gibts-nicht", "capabilities": {"cards": {}}})
    assert (await device.receive_json())["success"]
    old = await hass_ws_client(hass)
    await old.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "alt", "app_version": "0.15", "dashboard": "db-gibts-nicht"})
    assert (await old.receive_json())["success"]
    checker = get_checker(hass)
    assert (await checker.async_check("az"))["error"] == text("de", "error_dashboard_missing", url="db-gibts-nicht")
    res = await checker.async_check("alt")
    assert res["error"] == text("de", "error_no_caps") and "analysis" not in res


async def test_mode_select(hass: HomeAssistant, hass_ws_client) -> None:
    """Ab 0.19.0: Hell/Dunkel/Automatisch je Display über die Auswahl „Modus“ (vorher über die Seite)."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07"})
    res = await device.receive_json()
    assert res["success"] and "mode" not in res["result"]
    await hass.async_block_till_done()
    ent = er.async_get(hass).async_get_entity_id("select", "hapanel", "az_theme_mode")
    assert ent and hass.states.get(ent).state == "unknown"
    assert hass.states.get(ent).attributes["options"] == ["auto", "light", "dark"]

    await hass.services.async_call("select", "select_option", {"entity_id": ent, "option": "dark"}, blocking=True)
    assert (await device.receive_json())["event"] == {"type": "set_mode", "mode": "dark"}
    await hass.async_block_till_done()
    assert hass.states.get(ent).state == "dark"

    # neue Anmeldung bekommt den Modus mit
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07"})
    assert (await device2.receive_json())["result"]["mode"] == "dark"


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

    from custom_components.hapanel import installer, login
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
    # ab 0.24.0: Rechte für den eigenen Start der App (Einblenden, Doze, Unisoc-Startsperre)
    assert "appops set io.github.chochb.hapanel SYSTEM_ALERT_WINDOW allow" in calls["shell"]
    assert "dumpsys deviceidle whitelist +io.github.chochb.hapanel" in calls["shell"]
    assert any(c.startswith("su 0 sh -c ") and "appPowerSaveConfig.xml" in c for c in calls["shell"])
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

    # nur aktualisieren: APK und Start-Rechte (ab 0.24.0), kein Start, keine Einstellungen
    calls["shell"].clear()
    res = await hass.services.async_call("hapanel", "install", {"device_id": se_dev.id, "update_only": True}, blocking=True, return_response=True)
    assert res == {"installed": True, "updated_only": True, "adb": "elevate"} and calls["shell"] == list(installer.START_RIGHTS)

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
    assert res["success"] and res["result"] == {"night": False, "screen": {}, "header": True, "theme": ""}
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
    assert (await device2.receive_json())["result"] == {"night": True, "screen": {}, "header": True, "theme": ""}


async def test_reset_ignored(hass: HomeAssistant, hass_ws_client) -> None:
    """Knopf „Ignorierte Befunde zurücksetzen“: leert die einzeln ignorierten Befunde des zugewiesenen Dashboards."""
    from homeassistant.helpers import entity_registry as er
    from custom_components.hapanel.checker import get_checker

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07", "dashboard": "db-x"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert not [e for e in hass.states.async_entity_ids("switch") if "debug" in e]
    checker = get_checker(hass)
    await checker.async_load()
    checker.ignored["db-x"] = {"k1", "k2"}
    checker.ignored["db-y"] = {"k3"}
    btn = er.async_get(hass).async_get_entity_id("button", "hapanel", "az_reset_ignored")
    await hass.services.async_call("button", "press", {"entity_id": btn}, blocking=True)
    assert not checker.ignored.get("db-x") and checker.ignored["db-y"] == {"k3"}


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


async def test_elevate_self_start() -> None:
    """Ab 0.24.0: App meldet „start“ (startet sich selbst) -> ShellyElevate in den Lite-Modus, Anzeigemodul egal."""
    from custom_components.hapanel import elevate

    full = {"displayModule": "app", "app.package": "io.github.chochb.hapanel", "app.keepInFront": True, "liteMode": False}
    assert [r[0] for r in elevate.rules(full, {"start"}) if r[2] is None] == ["liteMode"]
    assert dict((k, v) for k, v, n in elevate.rules(full, {"start"}) if n is None) == {"liteMode": True}
    # ohne „start“ wie bisher: ShellyElevate startet HA Panel (Lite aus)
    assert ("liteMode", False, None) in elevate.rules(full, set())
    assert ("liteMode", True, None) in elevate.rules({"liteMode": False}, set())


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



async def test_update_entity(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """Ab 0.20.0: Update-Eintrag je Display – installiert (App) gegen bereitgestellt (hapanel.json), Installieren nur Update."""
    import hashlib
    import json
    from pathlib import Path
    from types import SimpleNamespace

    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers import entity_registry as er
    from homeassistant.helpers.entity_component import async_update_entity

    from custom_components.hapanel import elevate, installer

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    ent = er.async_get(hass).async_get_entity_id("update", "hapanel", "az_app_update")
    assert ent

    # App-Version im Geräteregister; nach Update und neuer Anmeldung nachgezogen (0.22.1)
    from homeassistant.helpers import device_registry as dr

    assert dr.async_get(hass).async_get_device(identifiers={("hapanel", "az")}).sw_version == "1.07"
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07b"})
    assert (await device2.receive_json())["success"]
    await hass.async_block_till_done()
    assert dr.async_get(hass).async_get_device(identifiers={("hapanel", "az")}).sw_version == "1.07b"
    await device2.send_json({"id": 2, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07"})
    assert (await device2.receive_json())["success"]
    await hass.async_block_till_done()

    # ohne bereitgestellte APK: kein Update
    await async_update_entity(hass, ent)
    assert hass.states.get(ent).state == "off"

    folder = Path(hass.config.path("hapanel"))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "hapanel.apk").write_bytes(b"APK-108")
    (folder / "hapanel.json").write_text(json.dumps({"version": "1.08", "version_code": 109,
                                                     "sha256": hashlib.sha256(b"APK-108").hexdigest()}))
    await async_update_entity(hass, ent)
    st = hass.states.get(ent)
    assert st.state == "on" and st.attributes["installed_version"] == "1.07" and st.attributes["latest_version"] == "1.08"

    calls = []

    async def fake_install(_hass, device_id, dashboard, update_only=False, **_kw):
        calls.append((device_id, dashboard, update_only))
        return {"installed": True, "adb": "own"}

    monkeypatch.setattr(elevate, "find_device", lambda _hass, _dev: SimpleNamespace(id="se-dev"))
    monkeypatch.setattr(installer, "async_install", fake_install)
    await hass.services.async_call("update", "install", {"entity_id": ent}, blocking=True)
    assert calls == [("se-dev", None, True)]
    st = hass.states.get(ent)
    assert st.attributes["last_install_adb"] == "own" and st.attributes["last_install_version"] == "1.08"

    # APK passt nicht zur Versionsdatei: nicht installieren
    monkeypatch.undo()
    installed = []

    class Adb:
        async def async_install_apk(self, data, progress=None):
            installed.append(data)

    monkeypatch.setattr(installer, "_elevate", lambda _hass, _id: (SimpleNamespace(title="X2"), Adb()))
    (folder / "hapanel.apk").write_bytes(b"ANDERE")
    with pytest.raises(HomeAssistantError):
        await installer.async_install(hass, "se-dev", None, update_only=True)
    assert not installed
    (folder / "hapanel.apk").write_bytes(b"APK-108")
    res = await installer.async_install(hass, "se-dev", None, update_only=True)
    assert res["updated_only"] and res["adb"] == "elevate"
    assert installed == [b"APK-108"]


async def test_onboard(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """Ab 0.21.0: ShellyElevate-Display ohne HA Panel -> Reparatur; Dialog schaltet adb ein, Dashboard, Installation."""
    from types import SimpleNamespace

    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import issue_registry as ir
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import installer, onboard, repairs

    await _setup(hass)
    assert await async_setup_component(hass, "lovelace", {})
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "lovelace/dashboards/create", "url_path": "db-badezimmer", "title": "Badezimmer", "mode": "storage"})
    assert (await ws.receive_json())["success"]

    panel = MockConfigEntry(domain="shellyelevateintegration", title="Shelly Elevate panel", data={"panel": True})
    panel.add_to_hass(hass)
    se = MockConfigEntry(domain="shellyelevateintegration", title="Shelly Wall Display X2i",
                         data={"host": "192.0.2.124", "mac": "02:00:00:9D:95:2E"}, options={"thermostat": True})
    se.add_to_hass(hass)
    se_dev = dr.async_get(hass).async_get_or_create(
        config_entry_id=se.entry_id, identifiers={("shellyelevateintegration", "x2i")},
        connections={(dr.CONNECTION_NETWORK_MAC, "02:00:00:9d:95:2e")}, name="Wall Display Bad")
    from homeassistant.helpers import area_registry as ar

    bad_area = ar.async_get(hass).async_create("Badezimmer")
    dr.async_get(hass).async_update_device(se_dev.id, area_id=bad_area.id)
    onboard.async_sync(hass)
    iid = f"setup_{se.entry_id}"
    issues = [i for (d, i) in ir.async_get(hass).issues if d == "hapanel" and i.startswith("setup_")]
    assert issues == [iid]  # nicht für den Eintrag „panel“
    assert ir.async_get(hass).issues[("hapanel", iid)].translation_placeholders["display"] == "Wall Display Bad (Badezimmer)"

    # Dialog: adb aus -> Schritt adb; Einschalten setzt die Option
    reloads = []

    async def fake_reload(entry_id):
        reloads.append(entry_id)
        se.runtime_data = SimpleNamespace(adb=object())
        return True

    monkeypatch.setattr(hass.config_entries, "async_reload", fake_reload)
    flow = await repairs.async_create_fix_flow(hass, iid, {"entry_id": se.entry_id})
    flow.hass, flow.flow_id, flow.handler = hass, "x", "hapanel"
    res = await flow.async_step_init()
    assert res["type"] == "form" and res["step_id"] == "adb"
    res = await flow.async_step_adb({})
    assert reloads == [se.entry_id] and se.options == {"thermostat": True, "adb": True}
    assert res["type"] == "form" and res["step_id"] == "dashboard"

    calls = []

    async def fake_install(_hass, device_id, dashboard, update_only=False, **_kw):
        calls.append((device_id, dashboard, update_only))
        onboard.mark_installed(se.entry_id)
        onboard.async_sync(_hass)
        return {"installed": True}

    monkeypatch.setattr(installer, "async_install", fake_install)
    res = await flow.async_step_dashboard({"dashboard": "db-badezimmer"})
    if res["type"] == "progress":  # echte Installation läuft im Hintergrund; die Attrappe ist sofort fertig
        await hass.async_block_till_done()
        res = await flow.async_step_install()
    assert res["type"] == "progress_done" and res["step_id"] == "done"
    assert (await flow.async_step_done())["type"] == "create_entry"
    assert calls == [(se_dev.id, "db-badezimmer", False)]
    assert ("hapanel", iid) not in ir.async_get(hass).issues

    # Fehler bei der Installation: Meldung im Dialog
    async def bad_install(_hass, device_id, dashboard, update_only=False):
        raise RuntimeError("adb: nicht autorisiert")

    monkeypatch.setattr(installer, "async_install", bad_install)
    flow2 = await repairs.async_create_fix_flow(hass, iid, {"entry_id": se.entry_id})
    flow2.hass, flow2.flow_id, flow2.handler = hass, "y", "hapanel"
    assert (await flow2.async_step_init())["step_id"] == "dashboard"  # adb ist jetzt da
    res = await flow2.async_step_dashboard({"dashboard": "db-badezimmer"})
    if res["type"] == "progress":
        await hass.async_block_till_done()
        res = await flow2.async_step_install()
    assert res["step_id"] == "failed"
    res = await flow2.async_step_failed()
    assert res["type"] == "abort" and "nicht autorisiert" in res["description_placeholders"]["error"]

    # Display mit HA Panel (gleiche IP): keine Meldung. Nur IP, weil die Test-HA (vor 2026.8) Geräte mit gleicher MAC
    # über Integrationen hinweg zusammenführt (im echten HA ab 2026.8 gilt die Zuordnung über die MAC).
    onboard._RECENT.clear()
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "bad", "app_version": "1.13",
                            "network": {"ip": "192.0.2.124"}})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    onboard.async_sync(hass)
    assert ("hapanel", iid) not in ir.async_get(hass).issues
    # Gerätename und Bereich vom ShellyElevate-Gerät abgeleitet (0.21.4)
    panel_dev = dr.async_get(hass).async_get_device(identifiers={("hapanel", "bad")})
    assert panel_dev.name == "Wall Display Bad HA Panel"
    assert panel_dev.area_id == bad_area.id


async def test_header_switch(hass: HomeAssistant, hass_ws_client) -> None:
    """Ab 0.22.0: Schalter „Titelleiste“ je Display (Standard an), Auftrag set_header, Anmeldeantwort header."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.20"})
    res = await device.receive_json()
    assert res["success"] and res["result"]["header"] is True
    await hass.async_block_till_done()
    ent = er.async_get(hass).async_get_entity_id("switch", "hapanel", "az_header")
    assert ent and hass.states.get(ent).state == "on"

    await hass.services.async_call("switch", "turn_off", {"entity_id": ent}, blocking=True)
    assert (await device.receive_json())["event"] == {"type": "set_header", "show": False}
    await hass.async_block_till_done()
    assert hass.states.get(ent).state == "off"

    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.20"})
    assert (await device2.receive_json())["result"]["header"] is False


async def test_theme_select(hass: HomeAssistant, hass_ws_client) -> None:
    """Ab 0.23.0: Grundtheme je Display (Auftrag set_theme, Anmeldeantwort theme); Modus nur bei Themes mit beiden Modi."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    # Themes wie nach frontend.reload_themes (das Frontend legt beim Start ein leeres frontend_themes an)
    hass.data["frontend_themes"] = {"Glas": {"modes": {"light": {}, "dark": {}}}, "Nur dunkel": {"modes": {"dark": {}}}, "Schlicht": {"primary-color": "red"}}
    hass.bus.async_fire("themes_updated")
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.22"})
    res = await device.receive_json()
    assert res["success"] and res["result"]["theme"] == ""
    await hass.async_block_till_done()
    reg = er.async_get(hass)
    ent = reg.async_get_entity_id("select", "hapanel", "az_theme")
    mode = reg.async_get_entity_id("select", "hapanel", "az_theme_mode")
    st = hass.states.get(ent)
    assert st.state == "system" and st.attributes["options"] == ["system", "default", "Glas", "Nur dunkel", "Schlicht"]
    assert hass.states.get(mode).state != "unavailable"

    await hass.services.async_call("select", "select_option", {"entity_id": ent, "option": "Schlicht"}, blocking=True)
    assert (await device.receive_json())["event"] == {"type": "set_theme", "theme": "Schlicht"}
    await hass.async_block_till_done()
    assert hass.states.get(ent).state == "Schlicht"
    assert hass.states.get(mode).state == "unavailable"

    await hass.services.async_call("select", "select_option", {"entity_id": ent, "option": "Glas"}, blocking=True)
    assert (await device.receive_json())["event"] == {"type": "set_theme", "theme": "Glas"}
    await hass.async_block_till_done()
    assert hass.states.get(mode).state != "unavailable"

    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.22"})
    assert (await device2.receive_json())["result"]["theme"] == "Glas"


async def test_dashboard_fix_ignore_items(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """Ab 0.25.0: Dashboard-Meldung immer mit Dialog; einzelne Befunde per Mehrfachauswahl ignorieren; ohne Lösung Schritt „manual“."""
    import json
    from pathlib import Path

    from homeassistant.helpers import issue_registry as ir
    from custom_components.hapanel import checker as checker_mod, repairs
    from custom_components.hapanel.checker import get_checker

    caps = json.loads(Path(__file__).with_name("capabilities.json").read_text(encoding="utf-8"))
    cfg = {"views": [{"type": "sections", "sections": [], "badges": [{"type": "entity", "entity": "input_boolean.x", "foo": "bar"}],
                      "cards": [{"type": "foo-card"}]}]}
    state = {"cfg": cfg}

    async def load(hass_, url):
        return json.loads(json.dumps(state["cfg"])) if url == "db-x" else None

    monkeypatch.setattr(checker_mod, "async_load_dashboard", load)
    monkeypatch.setattr(repairs, "async_load_dashboard", load)
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "name": "AZ", "app_version": "1.49",
                            "dashboard": "db-x", "capabilities": caps})
    assert (await device.receive_json())["success"]
    checker = get_checker(hass)
    await checker.async_check("az")

    def issue():
        found = [i for (d, iid), i in ir.async_get(hass).issues.items() if d == "hapanel" and iid.startswith("dashboard_db-x")]
        assert len(found) == 1
        return found[0]

    iss = issue()
    assert iss.is_fixable and iss.translation_key == "dashboard_problems"
    count = int(iss.translation_placeholders["count"])
    flow = repairs.DashboardFixFlow(iss.issue_id, "db-x", "az")
    flow.hass = hass
    res = await flow.async_step_init()
    assert res["type"] == "form" and res["step_id"] == "select"
    keys = list(flow.ignore_opts)
    badge = [k for k in keys if k.endswith("badges[0]")]  # je Element, Schlüssel = where
    assert badge and len(keys) >= 2
    # Ignorieren allein: „Ersetzen“ ist vorbelegt, betrifft aber nicht den Badge; nichts wird gespeichert
    res = await flow.async_step_select({"ignore_items": badge, "remove": []})
    assert res["type"] == "create_entry"
    assert flow.ignore_keys[badge[0]] <= checker.ignored["db-x"]
    assert int(issue().translation_placeholders["count"]) == count - 1

    # Nur Befunde ohne automatische Lösung (Ansicht, kein Element): Schritt „manual“ mit Mehrfachauswahl
    state["cfg"] = {"views": [{"title": "Masonry", "cards": []}]}  # Ansicht ohne Typ: nur „teilweise“, kein Ziel
    await checker.async_check("az")
    iss = issue()
    flow = repairs.DashboardFixFlow(iss.issue_id, "db-x", "az")
    flow.hass = hass
    res = await flow.async_step_init()
    assert res["type"] == "form" and res["step_id"] == "manual" and flow.ignore_opts
    assert (await flow.async_step_manual({}))["reason"] == "nothing_selected"


def test_elevate_mode() -> None:
    """Betriebsart und Anbieter (0.26.0, HP-035)."""
    from custom_components.hapanel.elevate import mode

    hw = lambda inst, prov=(): {"elevate": {"installed": inst}, "provides": list(prov)}  # noqa: E731
    r = mode({"hardware": hw(True, ["start", "screen"])}, "ok")
    assert r["mode"] == "elevate" and r["mode_detail"] is None
    assert r["providers"]["screen"] == "hapanel" and r["providers"]["relay"] == "elevate" and r["providers"]["audio"] == "elevate"
    r = mode({"hardware": hw(False, ["start", "audio"])}, "not_found")
    assert r["mode"] == "standalone" and r["providers"]["start"] == "hapanel"
    assert r["providers"]["audio"] is None and r["providers"]["relay"] is None
    # 0.36.1: Hardware bleibt bei ShellyElevate, solange es läuft; eigenständig liefert HA Panel
    r = mode({"hardware": hw(True, ["start", "relay", "lux"])}, "ok")
    assert r["providers"]["relay"] == "elevate" and r["providers"]["lux"] == "elevate" and r["providers"]["start"] == "hapanel"
    r = mode({"hardware": hw(False, ["relay", "lux"])}, "not_found")
    assert r["providers"]["relay"] == "hapanel" and r["providers"]["lux"] == "hapanel"
    assert mode({"hardware": hw(False)}, "ok") == {**mode({"hardware": hw(False)}, "ok"), "mode": "mixed", "mode_detail": "entry_without_app"}
    assert mode({"hardware": hw(True)}, "not_found")["mode_detail"] == "app_without_entry"
    # ältere App ohne hardware: Eintrag entscheidet, takes_over zählt als bereitgestellt
    r = mode({"takes_over": ["screen"]}, "conflicts")
    assert r["mode"] == "elevate" and r["providers"]["screen"] == "hapanel"
    assert mode({}, "not_found")["mode"] == "standalone"
    assert mode({"hardware": hw(True)}, "no_info")["mode"] == "elevate"


async def test_dist_fetch(hass: HomeAssistant, aioclient_mock, tmp_path) -> None:
    """App-Update per Pull (0.27.0, HP-003): Prüfsumme, Ablage, Vorversion."""
    import hashlib
    import json as _json

    import pytest

    from custom_components.hapanel import dist, installer

    hass.config.config_dir = str(tmp_path)
    src = "http://dist.test/dist"
    apk1, apk2 = b"apk-1", b"apk-2"
    info = lambda v, c, b: {"version": v, "version_code": c, "sha256": hashlib.sha256(b).hexdigest(), "summary": "s", "notes": "n"}  # noqa: E731

    aioclient_mock.get(f"{src}/hapanel.json", text=_json.dumps(info("1.0", 1, apk1)))
    aioclient_mock.get(f"{src}/hapanel.apk", content=apk1)
    assert (await dist.async_fetch(hass, src))["status"] == "updated"
    assert (tmp_path / "hapanel" / "hapanel.apk").read_bytes() == apk1
    assert (await dist.async_fetch(hass, src + "/"))["status"] == "current"

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{src}/hapanel.json", text=_json.dumps(info("1.1", 2, apk2)))
    aioclient_mock.get(f"{src}/hapanel.apk", content=apk2)
    r = await dist.async_fetch(hass, src)
    assert r == {"status": "updated", "version": "1.1", "previous": "1.0"}
    assert (tmp_path / "hapanel" / "hapanel.apk").read_bytes() == apk2
    assert (tmp_path / "hapanel" / dist.PREV_APK).read_bytes() == apk1
    assert (await installer.async_apk_info(hass, dist.PREV_INFO))["version"] == "1.0"

    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{src}/hapanel.json", text=_json.dumps(info("1.2", 3, b"other")))
    aioclient_mock.get(f"{src}/hapanel.apk", content=b"tampered")
    with pytest.raises(dist.FetchError):
        await dist.async_fetch(hass, src)
    assert (tmp_path / "hapanel" / "hapanel.apk").read_bytes() == apk2
    with pytest.raises(dist.FetchError):
        await dist.async_fetch(hass, "ftp://x")


async def test_login_own_user(hass: HomeAssistant) -> None:
    """Eigener Display-Benutzer „HA Panel“ (0.29.0, HP-037)."""
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import login

    await hass.auth.async_create_user("Besitzer")  # erster Benutzer wird Besitzer – wie in einer echten Installation vorher
    entry = MockConfigEntry(domain="hapanel", data={})
    entry.add_to_hass(hass)
    user = await login.async_user(hass)
    assert user.name == "HA Panel" and not user.is_admin and user.local_only
    assert entry.data[login.CONF_USER_ID] == user.id
    assert (await login.async_user(hass)).id == user.id
    await hass.auth.async_remove_user(user)
    again = await login.async_user(hass)
    assert again.id != user.id and entry.data[login.CONF_USER_ID] == again.id


def test_entity_provided() -> None:
    """Entitäten nur bei Anbieter HA Panel (0.30.0, HP-036)."""
    from types import SimpleNamespace

    from custom_components.hapanel.entity import provided

    hub = SimpleNamespace(devices={"a": {}, "b": {"providers": {"screen": "hapanel", "brightness": "elevate"}}})
    assert provided(hub, "a", "screen")          # Anbieter unbekannt: wie bisher anlegen
    assert provided(hub, "b", None)              # ohne Funktion: immer
    assert provided(hub, "b", "screen")
    assert not provided(hub, "b", "brightness")
    assert not provided(hub, "b", "relay")       # Funktion ohne Eintrag: nicht HA Panel


async def test_entities_follow_providers(hass: HomeAssistant, hass_ws_client) -> None:
    """Bildschirm-Entitäten verschwinden, wenn HA Panel den Bildschirm nicht bereitstellt, und kommen mit gleicher ID wieder."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    reg = er.async_get(hass)
    device = await hass_ws_client(hass)
    hw = {"elevate": {"installed": False}, "provides": ["start", "screen"]}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "pv", "app_version": "1.50", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    light = reg.async_get_entity_id("light", "hapanel", "pv_screen")
    assert light and reg.async_get_entity_id("switch", "hapanel", "pv_screen_saver")
    # Display meldet: Bildschirm nicht mehr bereitgestellt
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "pv", "hardware": {**hw, "provides": ["start"]}})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("light", "hapanel", "pv_screen") is None
    assert reg.async_get_entity_id("number", "hapanel", "pv_density")  # Anzeigedichte gehört zur App
    assert reg.async_get_entity_id("select", "hapanel", "pv_theme")
    # wieder bereitgestellt: gleiche Entitäts-ID
    await device.send_json({"id": 3, "type": "hapanel/device/state", "device_id": "pv", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("light", "hapanel", "pv_screen") == light


async def test_adb_channel(hass: HomeAssistant, tmp_path, monkeypatch) -> None:
    """Eigener adb-Zugang (0.31.0, HP-037): ok → eigener Weg; nicht freigegeben → Reparatur und ShellyElevate; ohne beides Fehler."""
    import pytest
    from homeassistant.exceptions import ServiceValidationError
    from homeassistant.helpers import issue_registry as ir

    from custom_components.hapanel import adb, installer

    hass.config.config_dir = str(tmp_path)
    state = {"v": "ok"}

    async def check(_hass, host, auth_timeout=1.0):
        return state["v"]

    monkeypatch.setattr(adb, "async_check", check)
    se = object()
    ch = await installer.async_channel(hass, "198.51.100.9", se, "X2")
    assert isinstance(ch, installer._OwnAdb) and ch.host == "198.51.100.9"
    state["v"] = "unauthorized"
    assert await installer.async_channel(hass, "198.51.100.9", se, "X2") is se
    assert ir.async_get(hass).async_get_issue("hapanel", "adb_unauthorized_198.51.100.9") is not None
    state["v"] = "ok"
    await installer.async_channel(hass, "198.51.100.9", se, "X2")
    assert ir.async_get(hass).async_get_issue("hapanel", "adb_unauthorized_198.51.100.9") is None
    state["v"] = "unreachable"
    with pytest.raises(ServiceValidationError):
        await installer.async_channel(hass, "198.51.100.9", None, "X2")
    # Schlüssel wird beim ersten Bedarf erzeugt
    assert (await adb.async_public_key(hass)).startswith("QAAAA")


async def test_elevate_disabled_entry(hass: HomeAssistant) -> None:
    """Deaktivierter Eintrag von ShellyElevate zählt als nicht vorhanden (0.31.2)."""
    from homeassistant.config_entries import ConfigEntryDisabler
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import elevate

    MockConfigEntry(domain=elevate.ELEVATE_DOMAIN, data={"host": "198.51.100.9"}, title="X2",
                    disabled_by=ConfigEntryDisabler.USER).add_to_hass(hass)
    e = MockConfigEntry(domain=elevate.ELEVATE_DOMAIN, data={"host": "198.51.100.8"}, title="X2 b")
    e.add_to_hass(hass)
    assert elevate._find(hass, {"ip": "198.51.100.8"}) is e
    net = {"ip": "198.51.100.9"}
    assert elevate._find(hass, net) is None
    assert elevate.check(hass, {"network": net, "hardware": {"elevate": {"installed": False}, "provides": ["start"]}})["mode"] == "standalone"


async def test_adb_install_timeouts(hass: HomeAssistant, monkeypatch) -> None:
    """Installation über eigenen adb: längere Transport-Wartezeit für langsame Displays (0.31.3)."""
    from custom_components.hapanel import adb

    calls = []

    class Dev:
        async def push(self, *a, **kw):
            calls.append(("push", kw))

        async def shell(self, cmd, **kw):
            calls.append((cmd.split()[0], kw))
            return "Success" if cmd.startswith("pm ") else ""

        async def close(self):
            pass

    async def _connect(*_a):
        return Dev()

    monkeypatch.setattr(adb, "_async_connect", _connect)
    await adb.async_install_apk(hass, "198.51.100.9", b"apk")
    assert [c[0] for c in calls] == ["push", "pm", "rm"]
    assert calls[0][1]["transport_timeout_s"] == adb.INSTALL_TRANSPORT_TIMEOUT == calls[1][1]["transport_timeout_s"]


async def test_adb_switching(hass: HomeAssistant, monkeypatch) -> None:
    """adb im Betrieb aus, für Installation an (0.32.0); Weg über ShellyElevate oder App (0.33.0, HP-047)."""
    from types import SimpleNamespace

    from custom_components.hapanel import elevate, installer
    from custom_components.hapanel.devices import get_hub

    hub = get_hub(hass)
    await hub.async_load()
    hub.devices["d1"] = {"name": "X2", "network": {"ip": "198.51.100.9"}}
    sent, se_calls = [], []
    port = {"open": True}

    def send(payload):
        sent.append(payload)
        if payload.get("request_id"):
            hass.loop.call_soon(hub.result, payload["request_id"], {"ok": True})
            port["open"] = payload["enabled"]

    async def port_open(_host, timeout=2.0):
        return port["open"]

    monkeypatch.setattr(installer.adb_mod, "async_port_open", port_open)
    hub.online["d1"] = send
    # ohne ShellyElevate: App schaltet, Standard aus
    await hub.async_update_state("d1", None, adb={"enabled": True, "control": True})
    await hass.async_block_till_done()
    assert hub.adb["d1"]["via"] == "app"
    assert [p["enabled"] for p in sent if p["type"] == "set_adb"] == [False]
    # Installation: an, danach wieder aus
    hub._adb_sent.clear()
    async with installer.adb_open(hass, "d1", "198.51.100.9"):
        assert "d1" in hub.adb_hold and port["open"]
    await hass.async_block_till_done()
    assert [p["enabled"] for p in sent if p["type"] == "set_adb"] == [False, True, False]
    # mit ShellyElevate: Einstellung adbWifiEnabled statt App
    sent.clear()

    async def set_settings(call):
        se_calls.append(dict(call.data))
        port["open"] = call.data["settings"]["adbWifiEnabled"]

    hass.services.async_register(elevate.ELEVATE_DOMAIN, "set_settings", set_settings)
    hub.elevate["d1"] = {"mode": "elevate"}
    monkeypatch.setattr(elevate, "find_device", lambda _hass, _dev: SimpleNamespace(id="se1"))
    await hub.async_set_adb_wanted("d1", True)
    assert se_calls == [{"device_id": ["se1"], "settings": {"adbWifiEnabled": True}}] and not sent
    assert hub.devices["d1"]["adb_wanted"] is True
    # Nachprüfung 15 s später (0.33.1: Rückruf im Ereignis-Loop, nicht im Thread)
    from datetime import timedelta

    from homeassistant.util import dt as dt_util
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    hub.adb["d1"]["listening"] = None
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=16))
    await hass.async_block_till_done()
    assert hub.adb["d1"]["listening"] is True


async def test_adb_fallback(hass: HomeAssistant, monkeypatch) -> None:
    """adb-Rückfall mit ShellyElevate (0.34.0): 30 min ohne App bei Bildschirm an → adb über ShellyElevate an."""
    from datetime import timedelta

    from homeassistant.helpers import device_registry as dr, entity_registry as er, issue_registry as ir
    from homeassistant.util import dt as dt_util
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import adb, elevate
    from custom_components.hapanel.devices import get_hub

    se_entry = MockConfigEntry(domain=elevate.ELEVATE_DOMAIN, data={"host": "198.51.100.9"}, title="X2")
    se_entry.add_to_hass(hass)
    se_dev = dr.async_get(hass).async_get_or_create(config_entry_id=se_entry.entry_id, identifiers={(elevate.ELEVATE_DOMAIN, "x2")})
    light = er.async_get(hass).async_get_or_create("light", elevate.ELEVATE_DOMAIN, "x2_screen", device_id=se_dev.id,
                                                   config_entry=se_entry, translation_key="screen")
    hub = get_hub(hass)
    await hub.async_load()
    hub._started = dt_util.utcnow() - timedelta(minutes=20)
    hub.devices["d1"] = {"name": "X2", "network": {"ip": "198.51.100.9"},
                         "last_seen": (dt_util.utcnow() - timedelta(minutes=40)).isoformat()}
    calls = []

    async def set_settings(call):
        calls.append(dict(call.data))

    hass.services.async_register(elevate.ELEVATE_DOMAIN, "set_settings", set_settings)
    monkeypatch.setattr(elevate, "find_device", lambda _hass, _dev: se_dev)

    async def port_open(_host, timeout=2.0):
        return False

    monkeypatch.setattr(adb, "async_port_open", port_open)
    # Bildschirm aus (Ruhezustand): kein Rückfall
    hass.states.async_set(light.entity_id, "off")
    await hub.async_adb_fallback()
    assert not calls
    # Bildschirm an: Rückfall, einmalig, mit Meldung
    hass.states.async_set(light.entity_id, "on")
    await hub.async_adb_fallback()
    await hub.async_adb_fallback()
    assert calls == [{"device_id": [se_dev.id], "settings": {"adbWifiEnabled": True}}]
    assert ir.async_get(hass).async_get_issue("hapanel", "adb_fallback_d1") is not None
    # zu kurz getrennt: nichts
    hub._adb_fallback.clear()
    hub.devices["d1"]["last_seen"] = (dt_util.utcnow() - timedelta(minutes=5)).isoformat()
    await hub.async_adb_fallback()
    assert len(calls) == 1


async def test_adb_external_change(hass: HomeAssistant, monkeypatch) -> None:
    """Änderung von außen wird Sollwert, erst nach zwei Messungen (0.34.1); Schalter zeigt sofort."""
    from custom_components.hapanel import installer
    from custom_components.hapanel.devices import get_hub

    hub = get_hub(hass)
    await hub.async_load()
    hub.devices["d2"] = {"name": "XL", "network": {"ip": "198.51.100.8"}, "adb_wanted": False}
    port = {"open": False}

    def send(payload):
        if payload.get("request_id"):
            hass.loop.call_soon(hub.result, payload["request_id"], {"ok": True})
            port["open"] = payload["enabled"]

    async def port_open(_host, timeout=5.0):
        return port["open"]

    monkeypatch.setattr(installer.adb_mod, "async_port_open", port_open)
    hub.online["d2"] = send
    await hub.async_update_state("d2", None, adb={"enabled": True, "control": True})
    await hass.async_block_till_done()
    assert hub.adb["d2"]["listening"] is False
    # von außen eingeschaltet: erste Messung noch nicht übernommen, zweite schon
    port["open"] = True
    await hub.async_adb_refresh("d2")
    assert hub.devices["d2"]["adb_wanted"] is False and hub.adb["d2"]["listening"] is False
    await hub.async_adb_refresh("d2")
    assert hub.devices["d2"]["adb_wanted"] is True and hub.adb["d2"]["listening"] is True
    await hass.async_block_till_done()
    assert port["open"] is True
    # Schalter aus: sofort angezeigt
    await hub.async_set_adb_wanted("d2", False)
    assert hub.adb["d2"]["listening"] is False and port["open"] is False


async def test_install_standalone(hass: HomeAssistant, monkeypatch) -> None:
    """HP-038 (0.35.0): ohne ShellyElevate – Kandidat aus „shelly“ als Reparatur, Einrichtung per Optionen und Aktion mit IP."""
    from pathlib import Path
    from types import SimpleNamespace

    from homeassistant.helpers import area_registry as ar, device_registry as dr, issue_registry as ir
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import adb as adb_mod, installer, login, onboard, setup_flow

    entry = await _setup(hass)
    user = await hass.auth.async_create_user("HA Panel", local_only=True)

    async def _user(_hass):
        return user

    monkeypatch.setattr(login, "async_user", _user)
    hass.config.internal_url = "http://192.0.2.13:8123"
    apk_dir = Path(hass.config.path("hapanel"))
    apk_dir.mkdir(parents=True, exist_ok=True)
    (apk_dir / "hapanel.apk").write_bytes(b"APK")
    (apk_dir / "hapanel.json").unlink(missing_ok=True)

    calls: dict = {"apk": [], "shell": []}

    async def _check(_hass, host, auth_timeout=1.0):
        return "ok"

    async def _port(host, timeout=5.0):
        return True

    async def _shell(_hass, host, cmd, timeout=30.0):
        calls["shell"].append((host, cmd))
        return ""

    async def _apk(_hass, host, data):
        calls["apk"].append(host)

    monkeypatch.setattr(adb_mod, "async_check", _check)
    monkeypatch.setattr(adb_mod, "async_port_open", _port)
    monkeypatch.setattr(adb_mod, "async_shell", _shell)
    monkeypatch.setattr(adb_mod, "async_install_apk", _apk)
    monkeypatch.setattr(setup_flow, "lovelace_dashboards",
                        lambda _h: {"db-buero": SimpleNamespace(config={"title": "Büro"}), "db-kueche": SimpleNamespace(config={"title": "Küche"})})

    # Kandidat: Wall Display der Integration „shelly“ ohne ShellyElevate → Reparatur
    area = ar.async_get(hass).async_create("Büro")
    sh = MockConfigEntry(domain="shelly", title="Wall Display Büro", data={"host": "192.0.2.121"})
    sh.add_to_hass(hass)
    dr.async_get(hass).async_get_or_create(config_entry_id=sh.entry_id, identifiers={("shelly", "wd1")}, name="Wall Display",
                                           model="Wall Display X2", connections={(dr.CONNECTION_NETWORK_MAC, "aa:bb:cc:dd:ee:01")})
    dev = next(iter(dr.async_entries_for_config_entry(dr.async_get(hass), sh.entry_id)))
    dr.async_get(hass).async_update_device(dev.id, area_id=area.id)
    # anderes Shelly-Gerät (kein Wall Display) zählt nicht
    other = MockConfigEntry(domain="shelly", title="Plug", data={"host": "192.0.2.50"})
    other.add_to_hass(hass)
    dr.async_get(hass).async_get_or_create(config_entry_id=other.entry_id, identifiers={("shelly", "plug")}, model="Plus Plug S")
    assert [c["host"] for c in onboard.candidates(hass)] == ["192.0.2.121"]
    onboard.async_sync(hass)
    iid = f"setup_shelly_{sh.entry_id}"
    assert ir.async_get(hass).async_get_issue(DOMAIN, iid) is not None

    # Reparatur durchlaufen: adb ok → Freigabe → Dashboard (Vorschlag Bereich) → Installation
    from custom_components.hapanel.repairs import async_create_fix_flow

    flow = await async_create_fix_flow(hass, iid, {"shelly_entry_id": sh.entry_id})
    flow.hass, flow.flow_id, flow.handler = hass, "f1", DOMAIN
    res = await flow.async_step_init()
    if res["type"] == "progress":
        assert res["step_id"] == "pair"
        await flow._pair_task
        res = await flow.async_step_pair()
    assert res["type"] == "progress_done" and res["step_id"] == "dashboard"
    res = await flow.async_step_dashboard()
    assert res["type"] == "form" and res["data_schema"]({})["dashboard"] == "db-buero"
    res = await flow.async_step_dashboard({"dashboard": "db-buero"})
    if res["type"] == "progress":
        await flow._task
        res = await flow.async_step_install()
    assert res["step_id"] == "done" and flow._error is None
    res = await flow.async_step_done()
    assert res["type"] == "create_entry" and ir.async_get(hass).async_get_issue(DOMAIN, iid) is None
    cmds = [c for h, c in calls["shell"] if h == "192.0.2.121"]
    assert calls["apk"] == ["192.0.2.121"] and "setprop persist.adb.tcp.port 5555" in cmds
    assert any(c.startswith("cmd package set-home-activity") for c in cmds)
    assert cmds[-1].startswith("am start -n io.github.chochb.hapanel/.MainActivity") and "--es dashboard db-buero" in cmds[-1]
    # nach der Installation ruht die Meldung
    onboard.async_sync(hass)
    assert ir.async_get(hass).async_get_issue(DOMAIN, iid) is None

    # Optionen: Menü, Display per IP; ungültige IP, Port zu → Anleitung, dann ok
    res = await hass.config_entries.options.async_init(entry.entry_id)
    assert res["type"] == "menu" and set(res["menu_options"]) == {"source", "add_display"}
    res = await hass.config_entries.options.async_configure(res["flow_id"], {"next_step_id": "add_display"})
    assert res["step_id"] == "add_display"
    res = await hass.config_entries.options.async_configure(res["flow_id"], {"host": "kein-ip"})
    assert res["errors"] == {"host": "invalid_host"}
    open_ = {"v": False}

    async def _port2(host, timeout=5.0):
        return open_["v"]

    monkeypatch.setattr(adb_mod, "async_port_open", _port2)
    res = await hass.config_entries.options.async_configure(res["flow_id"], {"host": "192.0.2.130", "name": "Wall Display Küche"})
    assert res["step_id"] == "adb" and not res["errors"]
    res = await hass.config_entries.options.async_configure(res["flow_id"], {})
    assert res["step_id"] == "adb" and res["errors"] == {"base": "unreachable"}
    open_["v"] = True
    res = await hass.config_entries.options.async_configure(res["flow_id"], {})
    await hass.async_block_till_done()
    res = await hass.config_entries.options.async_configure(res["flow_id"])
    assert res["step_id"] == "dashboard" and res["data_schema"]({})["dashboard"] == "db-kueche"
    res = await hass.config_entries.options.async_configure(res["flow_id"], {"dashboard": "db-kueche"})
    await hass.async_block_till_done()
    res = await hass.config_entries.options.async_configure(res["flow_id"])
    assert res["type"] == "create_entry"
    assert calls["apk"][-1] == "192.0.2.130"

    # Optionen „Quelle“ (Abruf ausgeschaltet)
    from custom_components.hapanel import dist

    async def _no_fetch(_hass, _source):
        return {}

    monkeypatch.setattr(dist, "async_fetch", _no_fetch)
    res = await hass.config_entries.options.async_init(entry.entry_id)
    res = await hass.config_entries.options.async_configure(res["flow_id"], {"next_step_id": "source"})
    res = await hass.config_entries.options.async_configure(res["flow_id"], {"apk_source": " http://x/dist "})
    assert res["type"] == "create_entry" and entry.options["apk_source"] == "http://x/dist"

    # Aktion mit IP statt Gerät
    res = await hass.services.async_call(DOMAIN, "install", {"host": "192.0.2.140", "name": "X2i", "dashboard": "db-kueche"},
                                         blocking=True, return_response=True)
    assert res["mode"] == "standalone" and res["adb"] == "own" and calls["apk"][-1] == "192.0.2.140"
    import voluptuous as vol

    with pytest.raises(vol.Invalid):
        await hass.services.async_call(DOMAIN, "install", {"dashboard": "x"}, blocking=True, return_response=True)
    assert installer.START_RIGHTS[-1] == "setprop persist.adb.tcp.port 5555"


async def test_hw_entities(hass: HomeAssistant, hass_ws_client) -> None:
    """Sensoren, Relais, Tasten ohne ShellyElevate (0.36.0, HP-039/HP-040)."""
    import asyncio

    from homeassistant.helpers import entity_registry as er

    from custom_components.hapanel.entity import provided

    # ohne Anbieterangaben (ältere App): keine Hardware-Entitäten
    from types import SimpleNamespace
    assert not provided(SimpleNamespace(devices={"a": {}}), "a", "relay")

    await _setup(hass)
    reg = er.async_get(hass)
    device = await hass_ws_client(hass)
    hw = {"elevate": {"installed": False}, "provides": ["start", "lux", "proximity", "temperature", "humidity", "relay", "input"],
          "model": "Pegasus", "relays": 2, "buttons": ["input_1"]}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "hw", "app_version": "1.57", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    ids = {k: reg.async_get_entity_id(d, "hapanel", f"hw_{k}") for d, k in (
        ("sensor", "illuminance"), ("sensor", "temperature"), ("sensor", "humidity"), ("binary_sensor", "proximity"),
        ("binary_sensor", "input_1"), ("switch", "relay_1"), ("switch", "relay_2"), ("event", "press_input_1"))}
    assert all(ids.values()), ids
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "hw",
                            "hw": {"lux": 12.5, "proximity": True, "temperature": 21.3, "humidity": 45, "relays": [False, True], "inputs": [False]}})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert hass.states.get(ids["temperature"]).state == "21.3"
    assert hass.states.get(ids["proximity"]).state == "on"
    assert hass.states.get(ids["relay_2"]).state == "on" and hass.states.get(ids["relay_1"]).state == "off"
    assert hass.states.get(ids["input_1"]).state == "off"

    # Relais schalten: Auftrag set_relay ans Display, Ergebnis ok
    task = hass.async_create_task(hass.services.async_call("switch", "turn_on", {"entity_id": ids["relay_1"]}, blocking=True))
    for _ in range(20):
        msg = await device.receive_json()
        if msg.get("event", {}).get("type") == "set_relay":
            break
    ev = msg["event"]
    assert ev["relay"] == 0 and ev["on"] is True
    await device.send_json({"id": 3, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    await asyncio.wait_for(task, 5)
    assert hass.states.get(ids["relay_1"]).state == "on"

    # Tastendruck
    await device.send_json({"id": 4, "type": "hapanel/device/event", "device_id": "hw", "source": "input_1", "press": "double"})
    for _ in range(20):
        msg = await device.receive_json()
        if msg.get("id") == 4:
            break
    assert msg["success"]
    await hass.async_block_till_done()
    assert hass.states.get(ids["press_input_1"]).attributes["event_type"] == "double"

    # ShellyElevate übernimmt nicht mehr bereitgestellte Funktion: Relais-Entitäten verschwinden
    await device.send_json({"id": 5, "type": "hapanel/device/state", "device_id": "hw", "hardware": {**hw, "provides": ["start", "lux"]}})
    for _ in range(20):
        msg = await device.receive_json()
        if msg.get("id") == 5:
            break
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "hw_relay_1") is None
    assert reg.async_get_entity_id("sensor", "hapanel", "hw_illuminance")
