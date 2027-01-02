"""Integrationstest mit echter HA-Testumgebung (pytest-homeassistant-custom-component)."""

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant import config_entries  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.setup import async_setup_component  # noqa: E402

DOMAIN = "hapanel"


async def _after_progress(hass, res):
    """Fortschrittsschritt abschließen; ab HA 2026.12 kommt bei fertiger Aufgabe gleich der nächste Schritt."""
    from homeassistant.data_entry_flow import FlowResultType

    if res["type"] in (FlowResultType.SHOW_PROGRESS, FlowResultType.SHOW_PROGRESS_DONE):
        await hass.async_block_till_done()
        res = await hass.config_entries.options.async_configure(res["flow_id"])
    return res


def display_device(hass, dev_id):
    """Geräteeintrag eines Displays (ohne das ab HA 2026.8 veraltete async_get_device)."""
    from custom_components.hapanel.ha_compat import display_device as _get

    return _get(hass, dev_id)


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
    assert await async_setup_component(hass, "homeassistant", {})  # ab 0.46.0: conversation (Assist) braucht es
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

    # ab 3.0.0b2: kein zweiter Hub – „Integration hinzufügen“ startet den Assistenten für ein Display
    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert again["type"] == "form" and again["step_id"] == "pick"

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
    from custom_components.hapanel import layout as _layout
    from custom_components.hapanel.devices import get_hub as _get_hub

    _layout.set_shown(hass, _get_hub(hass), "az", "theme_mode", True)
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
    user = await hass.auth.async_create_user("HA Panel", group_ids=["system-users"], local_only=True)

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
    """hapanel.install: APK über den eigenen adb-Zugang (IP), Rechte, Einrichtung per adb."""
    from custom_components.hapanel import devices as _devices

    monkeypatch.undo()  # echte Freigabe (die autouse-Attrappe würde jede Anmeldung durchlassen)
    monkeypatch.setattr(_devices.DeviceHub, "authorize", _REAL_AUTHORIZE)
    from pathlib import Path

    from custom_components.hapanel import installer, login
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    user = await hass.auth.async_create_user("HA Panel", group_ids=["system-users"], local_only=True)

    async def _user(_hass):
        return user

    monkeypatch.setattr(login, "async_user", _user)
    hass.config.internal_url = "http://192.0.2.13:8123"
    apk = Path(hass.config.path("hapanel"))
    apk.mkdir(parents=True, exist_ok=True)
    (apk / "hapanel.apk").write_bytes(b"APK")

    calls: dict = {"apk": None, "shell": []}

    class Adb:
        async def async_install_apk(self, data, progress=None):
            calls["apk"] = data

        async def async_shell(self, command, *, timeout=30, auth_timeout=5):
            calls["shell"].append(command)
            return "a1b2c3d4e5f60718\n" if "android_id" in command else ""

    async def channel(_hass, host, title):
        assert host == "192.0.2.120"
        return Adb()

    monkeypatch.setattr(installer, "async_channel", channel)

    res = await hass.services.async_call("hapanel", "install", {"host": "192.0.2.120", "dashboard": "db-arbeitszimmer"},
                                         blocking=True, return_response=True)
    assert res["dashboard"] == "db-arbeitszimmer" and "display_id" not in res and "mode" not in res
    assert calls["apk"] == b"APK"
    # ab 0.24.0: Rechte für den eigenen Start der App (Einblenden, Doze, Unisoc-Startsperre)
    assert "appops set io.github.chochb.hapanel SYSTEM_ALERT_WINDOW allow" in calls["shell"]
    # ab 2.0.1 (#15): Stargate may no longer draw its navigation over HA Panel
    assert "appops set cloud.shelly.stargate SYSTEM_ALERT_WINDOW ignore" in calls["shell"]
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
    res = await hass.services.async_call("hapanel", "install", {"host": "192.0.2.120", "update_only": True}, blocking=True, return_response=True)
    assert res == {"installed": True, "updated_only": True, "adb": "own"} and [c for c in calls["shell"] if c != "getprop ro.product.model"] == [*installer.START_RIGHTS, installer.RELAUNCH_CMD]

    # ohne IP: Aufruf ungültig (ab 0.38.0 nur noch per IP)
    import pytest as _pt
    import voluptuous as _vol

    with _pt.raises(_vol.Invalid):
        await hass.services.async_call("hapanel", "install", {"device_id": "x"}, blocking=True, return_response=True)


async def _first_entry(hass):
    return hass.config_entries.async_entries("hapanel")[0]


async def test_night_switch(hass: HomeAssistant, hass_ws_client) -> None:
    """Dunkelmodus des Displays: Wert in der Anmeldeantwort, Änderung als Auftrag set_night. Ab 0.51.2 ohne Schalter
    (HP-042: setzt die Integration bei Modus „Automatisch“ nach Sonnenstand/Uhrzeit)."""
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.38"})
    res = await device.receive_json()
    # ab 3.3.4b2: Einstellungszugang immer ausdrücklich im screen; ab 3.3.3b2: Sendspin-Player immer mit (aus = bleibt aus)
    screen = {"settings_access": "always", "settings_pin_hash": "", "settings_pin_salt": ""}
    sendspin = {"enabled": False, "unpaired": False, "server": "", "name": "az"}
    assert res["success"] and {k: v for k, v in res["result"].items() if k not in ("bt_proxy", "op_mode")} == {"night": False, "screen": screen, "header": True, "theme": "", "sendspin": sendspin}
    await hass.async_block_till_done()
    assert not [e for e in hass.states.async_entity_ids("switch") if e.endswith("dunkelmodus") or e.endswith("dark_mode")]

    task = hass.async_create_task(get_hub(hass).async_set_night("az", True))
    ev = (await device.receive_json())["event"]
    assert ev["type"] == "set_night" and ev["dark"] is True
    await device.send_json({"id": 2, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    assert (await device.receive_json())["success"]
    await task

    # neue Anmeldung bekommt den gespeicherten Wert
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.38"})
    assert {k: v for k, v in (await device2.receive_json())["result"].items() if k not in ("bt_proxy", "op_mode")} == {"night": True, "screen": screen, "header": True, "theme": "", "sendspin": sendspin}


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
    # ab 0.51.1 (HP-091): ohne Entität, in der Seitenleiste
    assert er.async_get(hass).async_get_entity_id("button", "hapanel", "az_reset_ignored") is None
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/config/setting", "device_id": "az", "key": "reset_ignored"})
    assert (await ws.receive_json())["success"]
    assert not checker.ignored.get("db-x") and checker.ignored["db-y"] == {"k3"}
    # ab 0.60.0b6: in HA unter Reparaturen ignorierte Meldung wird wieder gezeigt; ohne Ignoriertes Fehlermeldung
    from homeassistant.helpers import issue_registry as ir

    ir.async_create_issue(hass, "hapanel", "dashboard_db-x_abc", is_fixable=False, severity=ir.IssueSeverity.WARNING, translation_key="dashboard_problems")
    ir.async_get(hass).async_ignore("hapanel", "dashboard_db-x_abc", True)
    from custom_components.hapanel.button import ignored_count

    assert ignored_count(hass, "db-x") == 1
    await ws.send_json({"id": 2, "type": "hapanel/config/setting", "device_id": "az", "key": "reset_ignored"})
    assert (await ws.receive_json())["success"]
    issue = ir.async_get(hass).async_get_issue("hapanel", "dashboard_db-x_abc")
    assert issue is None or not issue.dismissed_version
    await ws.send_json({"id": 3, "type": "hapanel/config/setting", "device_id": "az", "key": "reset_ignored"})
    assert not (await ws.receive_json())["success"]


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


async def test_screen(hass: HomeAssistant, hass_ws_client) -> None:
    """Bildschirm (ab 0.59.0): Licht = Display, Schalter „Bildschirmschoner“ nur bei aktivem Schoner, Einstellungen gespeichert."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.98"})
    # ab 3.3.4b2: Einstellungszugang immer ausdrücklich (sonst behält die App eine alte lokale PIN-Sperre)
    assert (await device.receive_json())["result"]["screen"] == {"settings_access": "always", "settings_pin_hash": "", "settings_pin_salt": ""}
    await hass.async_block_till_done()
    reg = er.async_get(hass)
    light = reg.async_get_entity_id("light", "hapanel", "az_screen")
    assert hass.states.get(light).state == "unavailable"
    # alte Steuerung gibt es nicht mehr
    assert reg.async_get_entity_id("button", "hapanel", "az_screen_wake") is None
    assert reg.async_get_entity_id("select", "hapanel", "az_screen_state") is None
    assert reg.async_get_entity_id("switch", "hapanel", "az_screen_saver") is None
    assert reg.async_get_entity_id("switch", "hapanel", "az_saver") is None  # Schoner aus → kein Schalter
    st = {"available": True, "enabled": False, "on": False, "brightness": 180, "delay": 15, "proximity_target": "on", "wake_touch": True,
          "saver": False, "notif_target": "saver"}
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "az", "screen": st})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert hass.states.get(light).state == "off"

    ids = iter(range(100, 200))

    async def answer(expect: dict) -> dict:
        ev = (await device.receive_json())["event"]
        while ev["type"] != "set_screen":
            ev = (await device.receive_json())["event"]
        assert all(ev[k] == v for k, v in expect.items()), ev
        await device.send_json({"id": next(ids), "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
        assert (await device.receive_json())["success"]
        return ev

    task = hass.async_create_task(hass.services.async_call("light", "turn_on", {"entity_id": light}, blocking=True))
    await answer({"on": True})
    await task
    # Seitenleiste: Automatisch ausschalten (ohne Entität), Bei Annäherung mit Zuordnung für ältere Apps
    admin = await hass_ws_client(hass)
    task = hass.async_create_task(admin.send_json({"id": 1, "type": "hapanel/config/setting", "device_id": "az", "key": "auto_off", "value": True}))
    await answer({"enabled": True})
    assert (await admin.receive_json())["success"]
    await admin.send_json({"id": 2, "type": "hapanel/config/setting", "device_id": "az", "key": "proximity_action", "value": "saver"})
    ev = await answer({"proximity_target": "saver", "proximity_action": "wake", "wake_proximity": True})
    assert (await admin.receive_json())["success"]
    # ab 3.1.1b5 (HA-Panel#56): Zugriff auf die lokalen Einstellungen; PIN nur als Hash mit Salz, „mit PIN“ erst mit PIN
    import hashlib  # noqa: PLC0415

    sa = await hass_ws_client(hass)
    await sa.send_json({"id": 1, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_access", "value": "offline_pin"})
    assert not (await sa.receive_json())["success"]
    await sa.send_json({"id": 2, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_pin", "value": "12a4"})
    assert not (await sa.receive_json())["success"]
    await sa.send_json({"id": 3, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_pin", "value": "4711"})
    ev = await answer({})
    assert "4711" not in str(ev) and hashlib.sha256((ev["settings_pin_salt"] + "4711").encode()).hexdigest() == ev["settings_pin_hash"]
    res = await sa.receive_json()
    assert res["success"] and res["result"]["settings"]["settings_pin"]["value"] is True
    assert res["result"]["settings"]["settings_access"]["value"] == "always"
    await sa.send_json({"id": 4, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_access", "value": "offline_pin"})
    await answer({"settings_access": "offline_pin"})
    res = await sa.receive_json()
    assert res["success"] and res["result"]["settings"]["settings_access"]["value"] == "offline_pin"
    # PIN entfernen → „nur ohne Verbindung“
    await sa.send_json({"id": 5, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_pin", "value": ""})
    await answer({"settings_access": "offline", "settings_pin_hash": ""})
    res = await sa.receive_json()
    assert res["success"] and res["result"]["settings"]["settings_pin"]["value"] is False
    # ab 3.1.2b1 (Int#54): „Immer, mit PIN“ – erst mit PIN, PIN entfernen → „Immer“
    await sa.send_json({"id": 6, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_access", "value": "always_pin"})
    assert not (await sa.receive_json())["success"]
    await sa.send_json({"id": 7, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_pin", "value": "0815"})
    await answer({})
    assert (await sa.receive_json())["success"]
    await sa.send_json({"id": 8, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_access", "value": "always_pin"})
    await answer({"settings_access": "always_pin"})
    res = await sa.receive_json()
    assert res["success"] and res["result"]["settings"]["settings_access"]["options"][1] == "always_pin"
    await sa.send_json({"id": 9, "type": "hapanel/config/setting", "device_id": "az", "key": "settings_pin", "value": ""})
    await answer({"settings_access": "always", "settings_pin_hash": ""})
    res = await sa.receive_json()
    assert res["success"] and res["result"]["settings"]["settings_access"]["value"] == "always"
    # Schoner einschalten → Schalter „Bildschirmschoner“ entsteht
    await admin.send_json({"id": 3, "type": "hapanel/config/saver", "device_id": "az", "changes": {"enabled": True}})
    assert (await admin.receive_json())["success"]
    await hass.async_block_till_done()
    sw = reg.async_get_entity_id("switch", "hapanel", "az_saver")
    assert sw
    task = hass.async_create_task(hass.services.async_call("switch", "turn_on", {"entity_id": sw}, blocking=True))
    await answer({"saver": True})
    await task
    # Helligkeit von Hand schaltet die Automatik aus
    task = hass.async_create_task(hass.services.async_call("light", "turn_on", {"entity_id": light, "brightness": 120}, blocking=True))
    await answer({"on": True, "brightness": 120, "auto_brightness": False})
    await task
    # Entität abwählen (Seitenleiste „nur hier“) → Schalter verschwindet
    await admin.send_json({"id": 4, "type": "hapanel/config/on_device", "device_id": "az", "key": "saver", "show": False})
    assert (await admin.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "az_saver") is None
    # Einstellung gespeichert und bei neuer Anmeldung mitgegeben
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "0.98"})
    msg = await device2.receive_json()
    while "result" not in msg:
        msg = await device2.receive_json()
    scr = msg["result"]["screen"]
    assert scr["enabled"] is True and scr["proximity_target"] == "saver" and scr["brightness"] == 120


async def test_update_entity(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """Ab 0.20.0: Update-Eintrag je Display – installiert (App) gegen bereitgestellt (hapanel.json), Installieren nur Update."""
    import hashlib
    import json
    from pathlib import Path

    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers import entity_registry as er
    from homeassistant.helpers.entity_component import async_update_entity

    from custom_components.hapanel import installer

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07",
                            "network": {"ip": "192.0.2.120"}})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    ent = er.async_get(hass).async_get_entity_id("update", "hapanel", "az_app_update")
    assert ent

    # App-Version im Geräteregister; nach Update und neuer Anmeldung nachgezogen (0.22.1)
    from homeassistant.helpers import device_registry as dr

    assert display_device(hass, "az").sw_version == "1.07"
    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07b"})
    assert (await device2.receive_json())["success"]
    await hass.async_block_till_done()
    assert display_device(hass, "az").sw_version == "1.07b"
    await device2.send_json({"id": 2, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07",
                             "network": {"ip": "192.0.2.120"}})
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

    async def fake_install(_hass, host, dashboard, update_only=False, **_kw):
        calls.append((host, dashboard, update_only))
        return {"installed": True, "adb": "own"}

    monkeypatch.setattr(installer, "async_install", fake_install)
    await hass.services.async_call("update", "install", {"entity_id": ent}, blocking=True)
    assert calls == [("192.0.2.120", None, True)]
    # ab 3.2.2.1: App-Neustart → kurz „nicht verfügbar“ (HAs Sprach-Einrichtungsdialog wartet darauf), bis die App
    # die neue Version meldet und die Mindestzeit vorbei ist
    from datetime import timedelta

    from homeassistant.util import dt as dt_util
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    from custom_components.hapanel import update as upd_mod

    assert hass.states.get(ent).state == "unavailable"
    await device2.send_json({"id": 3, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.08",
                             "network": {"ip": "192.0.2.120"}})
    assert (await device2.receive_json())["success"]
    await hass.async_block_till_done()
    assert hass.states.get(ent).state == "unavailable"  # Mindestzeit noch nicht vorbei
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=upd_mod.RESTART_MIN_S + 1))
    await hass.async_block_till_done()
    st = hass.states.get(ent)
    assert st.state == "off"
    assert st.attributes["last_install_adb"] == "own" and st.attributes["last_install_version"] == "1.08"
    # zurück auf 1.07 für die weiteren Schritte
    await device2.send_json({"id": 4, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "1.07",
                             "network": {"ip": "192.0.2.120"}})
    assert (await device2.receive_json())["success"]
    await hass.async_block_till_done()
    # meldet sich die App nicht mit der neuen Version: spätestens nach RESTART_MAX_S wieder verfügbar
    await hass.services.async_call("update", "install", {"entity_id": ent}, blocking=True)
    assert hass.states.get(ent).state == "unavailable"
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=upd_mod.RESTART_MAX_S + 1))
    await hass.async_block_till_done()
    assert hass.states.get(ent).state == "on"

    # APK passt nicht zur Versionsdatei: nicht installieren
    monkeypatch.undo()
    installed = []
    shells = []

    class Adb:
        async def async_install_apk(self, data, progress=None):
            installed.append(data)

        async def async_shell(self, cmd):
            shells.append(cmd)
            return ""

    async def channel(_hass, _host, _title):
        return Adb()

    monkeypatch.setattr(installer, "async_channel", channel)
    (folder / "hapanel.apk").write_bytes(b"ANDERE")
    with pytest.raises(HomeAssistantError):
        await installer.async_install(hass, "192.0.2.120", None, update_only=True)
    assert not installed
    (folder / "hapanel.apk").write_bytes(b"APK-108")
    res = await installer.async_install(hass, "192.0.2.120", None, update_only=True)
    assert res["updated_only"] and res["adb"] == "own"
    assert installed == [b"APK-108"]
    # ab 3.2.6 (Int#71): nach dem Update startet die Integration die Oberfläche selbst, zuletzt nach den Startrechten
    assert shells[-1] == installer.RELAUNCH_CMD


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


async def test_bt_proxy(hass: HomeAssistant, hass_ws_client) -> None:
    """Ab 0.54.0 (HP-095): Bluetooth-Proxy nur in der Seitenleiste (ohne Entität), Auftrag set_bt_proxy mit Name und MAC,
    Anmeldeantwort bt_proxy, Zustandsmeldung der App als Wert der Einstellung."""
    from homeassistant.helpers import entity_registry as er

    from custom_components.hapanel import layout
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "2.12",
                            "name": "Arbeitszimmer", "network": {"ip": "192.0.2.120", "mac": "02:00:00:53:e0:a7"}})
    res = await device.receive_json()
    assert res["success"]
    await hass.async_block_till_done()
    assert er.async_get(hass).async_get_entity_id("switch", "hapanel", "az_bt_proxy") is None
    hub = get_hub(hass)
    assert layout.describe(hass, hub, "az")["bt_proxy"]["value"] is False

    await layout.async_set(hass, hub, "az", "bt_proxy", True)
    ev = (await device.receive_json())["event"]
    while ev["type"] != "set_bt_proxy":  # vorher z. B. notify_sync nach der Anmeldung
        ev = (await device.receive_json())["event"]
    assert ev["type"] == "set_bt_proxy" and ev["enabled"] is True and ev["mac"] == "02:00:00:53:E0:A7" and ev["name"]
    assert layout.describe(hass, hub, "az")["bt_proxy"]["value"] is True

    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "az",
                            "bt_proxy": {"enabled": True, "status": "verbunden", "ads": 5}})
    assert (await device.receive_json())["success"]
    assert hub.bt_proxy["az"]["status"] == "verbunden"

    device2 = await hass_ws_client(hass)
    await device2.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "2.12"})
    assert (await device2.receive_json())["result"]["bt_proxy"]["enabled"] is True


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
    from custom_components.hapanel import layout as _layout
    from custom_components.hapanel.devices import get_hub as _get_hub

    _layout.set_shown(hass, _get_hub(hass), "az", "theme_mode", True)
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

    hub = SimpleNamespace(devices={"a": {}, "b": {"providers": {"screen": "hapanel", "brightness": None}}})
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
    hw = {"provides": ["start", "screen"]}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "pv", "app_version": "1.50", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    light = reg.async_get_entity_id("light", "hapanel", "pv_screen")
    assert light
    # Display meldet: Bildschirm nicht mehr bereitgestellt
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "pv", "hardware": {**hw, "provides": ["start"]}})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("light", "hapanel", "pv_screen") is None
    assert reg.async_get_entity_id("select", "hapanel", "pv_zoom")  # Zoom gehört zur App
    assert reg.async_get_entity_id("select", "hapanel", "pv_theme")
    # wieder bereitgestellt: gleiche Entitäts-ID
    await device.send_json({"id": 3, "type": "hapanel/device/state", "device_id": "pv", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("light", "hapanel", "pv_screen") == light


async def test_adb_channel(hass: HomeAssistant, tmp_path, monkeypatch) -> None:
    """Eigener adb-Zugang (0.31.0, HP-037): ok → eigener Weg; nicht freigegeben → Reparatur und Fehler; nicht erreichbar → Fehler."""
    import pytest
    from homeassistant.exceptions import ServiceValidationError
    from homeassistant.helpers import issue_registry as ir

    from custom_components.hapanel import adb, installer

    hass.config.config_dir = str(tmp_path)
    state = {"v": "ok"}

    async def check(_hass, host, auth_timeout=1.0):
        return state["v"]

    monkeypatch.setattr(adb, "async_check", check)
    ch = await installer.async_channel(hass, "198.51.100.9", "X2")
    assert isinstance(ch, installer._OwnAdb) and ch.host == "198.51.100.9"
    state["v"] = "unauthorized"
    with pytest.raises(ServiceValidationError):
        await installer.async_channel(hass, "198.51.100.9", "X2")
    assert ir.async_get(hass).async_get_issue("hapanel", "adb_unauthorized_198.51.100.9") is not None
    state["v"] = "ok"
    await installer.async_channel(hass, "198.51.100.9", "X2")
    assert ir.async_get(hass).async_get_issue("hapanel", "adb_unauthorized_198.51.100.9") is None
    state["v"] = "unreachable"
    with pytest.raises(ServiceValidationError):
        await installer.async_channel(hass, "198.51.100.9", "X2")
    # ab 3.2.9a16: Abfrage steht am Display → bis zu 60 s auf „Zulassen“ warten
    waits = []

    async def check_wait(_hass, host, auth_timeout=1.0):
        waits.append(auth_timeout)
        return "ok" if auth_timeout >= 60 else "unauthorized"

    monkeypatch.setattr(adb, "async_check", check_wait)
    ch = await installer.async_channel(hass, "198.51.100.9", "X2")
    assert isinstance(ch, installer._OwnAdb) and waits == [1.0, 60.0]
    assert ir.async_get(hass).async_get_issue("hapanel", "adb_unauthorized_198.51.100.9") is None
    monkeypatch.setattr(adb, "async_check", check)
    # Schlüssel wird beim ersten Bedarf erzeugt
    assert (await adb.async_public_key(hass)).startswith("QAAAA")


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


async def test_adb_install_retry_on_stall(hass: HomeAssistant, monkeypatch) -> None:
    """Hängende Übertragung: einmal mit neuer Verbindung wiederholen (0.43.1)."""
    from custom_components.hapanel import adb

    pushes = []

    class Dev:
        async def push(self, *a, **kw):
            pushes.append(1)
            if len(pushes) == 1:
                raise TimeoutError("Sending data to 198.51.100.9:5555 timed out after 30.0 seconds. No data was sent.")

        async def shell(self, cmd, **kw):
            return "Success" if cmd.startswith("pm ") else ""

        async def close(self):
            pass

    async def _connect(*_a):
        return Dev()

    async def _sleep(*_a):
        return None

    monkeypatch.setattr(adb, "_async_connect", _connect)
    monkeypatch.setattr(adb.asyncio, "sleep", _sleep)
    await adb.async_install_apk(hass, "198.51.100.9", b"apk")
    assert len(pushes) == 2
    pushes.clear()
    pushes.extend([1, 1])  # jede weitere Übertragung hängt

    class Stuck(Dev):
        async def push(self, *a, **kw):
            raise TimeoutError("timed out")

    async def _connect2(*_a):
        return Stuck()

    monkeypatch.setattr(adb, "_async_connect", _connect2)
    with pytest.raises(adb.AdbError) as err:
        await adb.async_install_apk(hass, "198.51.100.9", b"apk")
    assert err.value.reason == "failed"


async def test_adb_switching(hass: HomeAssistant, monkeypatch) -> None:
    """adb im Betrieb aus, für Installation an (0.32.0); die App schaltet (HP-047)."""
    from custom_components.hapanel import installer
    from custom_components.hapanel.devices import get_hub

    hub = get_hub(hass)
    await hub.async_load()
    hub.devices["d1"] = {"name": "X2", "network": {"ip": "198.51.100.9"}}
    sent = []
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
    # App schaltet, Standard aus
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
    # Schalter „adb“ an: Auftrag an die App
    sent.clear()
    await hub.async_set_adb_wanted("d1", True)
    assert [p["enabled"] for p in sent if p["type"] == "set_adb"] == [True]
    assert hub.devices["d1"]["adb_wanted"] is True
    # Nachprüfung 15 s später (0.33.1: Rückruf im Ereignis-Loop, nicht im Thread)
    from datetime import timedelta

    from homeassistant.util import dt as dt_util
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    hub.adb["d1"]["listening"] = None
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=16))
    await hass.async_block_till_done()
    assert hub.adb["d1"]["listening"] is True


async def test_adb_kept_for_restart(hass: HomeAssistant, monkeypatch) -> None:
    """Int#71 (ab 3.2.6): App weist ihren Selbststart nicht nach (takes_over ohne „start“) → adb bleibt an (Wache)."""
    from custom_components.hapanel import installer
    from custom_components.hapanel.devices import get_hub

    hub = get_hub(hass)
    await hub.async_load()
    hub.devices["d1"] = {"name": "X2", "network": {"ip": "198.51.100.9"}, "takes_over": ["adb"]}
    sent = []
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
    assert hub.adb_rescue("d1") and hub.adb_target("d1")
    await hub.async_update_state("d1", None, adb={"enabled": True, "control": True})
    await hass.async_block_till_done()
    assert not [p for p in sent if p["type"] == "set_adb"]  # bleibt an
    # Schalter aus: trotzdem an (Rückweg), Schalter-Sollwert gemerkt
    await hub.async_set_adb_wanted("d1", False)
    assert [p["enabled"] for p in sent if p["type"] == "set_adb"] == [True]
    assert hub.devices["d1"]["adb_wanted"] is False
    # App meldet den Selbststart → wieder Standard aus
    sent.clear()
    hub.devices["d1"]["takes_over"] = ["adb", "start"]
    hub._adb_sent.clear()
    assert not hub.adb_rescue("d1")
    hub.adb["d1"]["listening"] = True  # Nachprüfung: Port offen
    hub.adb_reconcile("d1")
    await hass.async_block_till_done()
    assert [p["enabled"] for p in sent if p["type"] == "set_adb"] == [False]
    # Stargate-Modus: kein Rückweg nötig
    hub.devices["d1"].update(takes_over=["adb"], app="stargate")
    assert not hub.adb_rescue("d1")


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
    """HP-038 (0.35.0): Kandidat aus „shelly“ als Reparatur, Einrichtung per Optionen und Aktion mit IP."""
    from pathlib import Path
    from types import SimpleNamespace

    from homeassistant.helpers import area_registry as ar, device_registry as dr, issue_registry as ir
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel import adb as adb_mod, checker as checker_mod, installer, login, onboard, setup_flow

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

    async def _apk(_hass, host, data, progress=None):
        calls["apk"].append(host)

    monkeypatch.setattr(adb_mod, "async_check", _check)
    monkeypatch.setattr(adb_mod, "async_port_open", _port)
    monkeypatch.setattr(adb_mod, "async_shell", _shell)
    monkeypatch.setattr(adb_mod, "async_install_apk", _apk)
    monkeypatch.setattr(checker_mod, "lovelace_dashboards",
                        lambda _h: {"db-buero": SimpleNamespace(config={"title": "Büro"}), "db-kueche": SimpleNamespace(config={"title": "Küche"})})

    # Kandidat: Wall Display der Integration „shelly“ → Reparatur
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
    from custom_components.hapanel import config_flow

    monkeypatch.setattr(config_flow, "ONLINE_TIMEOUT", 0.2)
    monkeypatch.setattr(config_flow, "POLL", 0.05)
    # ab 3.0.0b2 (Paket C): Kandidat als „Entdeckt“ statt Reparatur „HA Panel einrichten“
    onboard.async_sync(hass)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, f"setup_shelly_{sh.entry_id}") is None
    flows = [f for f in hass.config_entries.flow.async_progress_by_handler(DOMAIN)
             if f["context"].get("unique_id") == "display_aa:bb:cc:dd:ee:01"]
    assert len(flows) == 1 and flows[0]["context"]["hp_kind"] == "shelly" and flows[0]["step_id"] == "card"
    fid = flows[0]["flow_id"]
    fm = hass.config_entries.flow

    async def _next(res, data=None):
        while res["type"] in ("progress", "progress_done"):
            await hass.async_block_till_done()
            res = await fm.async_configure(fid)
        return res

    # Modellkarte → adb ok → Freigabe → Dashboard (Vorschlag Bereich) → Installation → warten (App meldet sich hier nicht)
    res = await _next(await fm.async_configure(fid, {}))
    assert res["type"] == "form" and res["step_id"] == "dashboard"
    assert res["data_schema"]({})["dashboard"] == "db-buero"
    res = await _next(await fm.async_configure(fid, {"dashboard": "db-buero"}))
    assert res["type"] == "abort" and res["reason"] == "not_online"
    cmds = [c for h, c in calls["shell"] if h == "192.0.2.121"]
    assert calls["apk"] == ["192.0.2.121"] and "setprop persist.adb.tcp.port 5555" in cmds
    assert any(c.startswith("cmd package set-home-activity") for c in cmds)
    assert cmds[-1].startswith("am start -n io.github.chochb.hapanel/.MainActivity") and "--es dashboard db-buero" in cmds[-1]
    # Shelly-Eintrag bleibt, bis die App verbunden ist (Übernahme im Assistenten)
    assert hass.config_entries.async_get_entry(sh.entry_id).disabled_by is None
    # nach der Installation ruht das Angebot
    onboard.async_sync(hass)
    await hass.async_block_till_done()
    assert not [f for f in hass.config_entries.flow.async_progress_by_handler(DOMAIN)
                if f["context"].get("unique_id") == "display_aa:bb:cc:dd:ee:01"]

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
    res = await _after_progress(hass, await hass.config_entries.options.async_configure(res["flow_id"], {}))
    assert res["step_id"] == "dashboard" and res["data_schema"]({})["dashboard"] == "db-kueche"
    res = await _after_progress(hass, await hass.config_entries.options.async_configure(res["flow_id"], {"dashboard": "db-kueche"}))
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
    assert "mode" not in res and res["adb"] == "own" and calls["apk"][-1] == "192.0.2.140"
    import voluptuous as vol

    with pytest.raises(vol.Invalid):
        await hass.services.async_call(DOMAIN, "install", {"dashboard": "x"}, blocking=True, return_response=True)
    assert installer.START_RIGHTS[-1] == "setprop persist.adb.tcp.port 5555"


async def test_hw_entities(hass: HomeAssistant, hass_ws_client) -> None:
    """Sensoren, Relais, Tasten des Displays (0.36.0, HP-039/HP-040)."""
    import asyncio

    from homeassistant.helpers import entity_registry as er

    from custom_components.hapanel.entity import provided

    # ohne Anbieterangaben (ältere App): keine Hardware-Entitäten
    from types import SimpleNamespace
    assert not provided(SimpleNamespace(devices={"a": {}}), "a", "relay")

    await _setup(hass)
    reg = er.async_get(hass)
    device = await hass_ws_client(hass)
    hw = {"provides": ["start", "lux", "proximity", "temperature", "humidity", "relay", "input"],
          "model": "Pegasus", "relays": 2, "buttons": ["input_1"]}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "hw", "app_version": "1.57", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    ids = {k: reg.async_get_entity_id(d, "hapanel", f"hw_{k}") for d, k in (
        ("sensor", "illuminance"), ("sensor", "temperature"), ("sensor", "humidity"), ("binary_sensor", "proximity"),
        ("binary_sensor", "input_1"), ("switch", "relay_1"), ("switch", "relay_2"), ("event", "press_input_1"))}
    assert all(ids.values()), ids
    # ohne Akku (Wanddisplay): keine Akku-Entitäten (GitHub #8)
    assert reg.async_get_entity_id("sensor", "hapanel", "hw_battery") is None
    assert reg.async_get_entity_id("binary_sensor", "hapanel", "hw_charging") is None
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "hw",
                            "hw": {"lux": 12.5, "proximity": True, "temperature": 21.3, "humidity": 45, "relays": [False, True], "inputs": [False]}})
    msg = await device.receive_json()
    while (msg.get("event") or {}).get("type") == "set_features":  # ab 3.3.4a1: Relaisnamen für die Lokale Steuerung
        msg = await device.receive_json()
    assert msg["success"]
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

    # App stellt Relais nicht mehr bereit: Relais-Entitäten verschwinden
    await device.send_json({"id": 5, "type": "hapanel/device/state", "device_id": "hw", "hardware": {**hw, "provides": ["start", "lux"]}})
    for _ in range(20):
        msg = await device.receive_json()
        if msg.get("id") == 5:
            break
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "hw_relay_1") is None
    assert reg.async_get_entity_id("sensor", "hapanel", "hw_illuminance")

    # Taste fällt weg (X2i ohne Ein/Aus-Taste, HP-082): Entität wird entfernt
    hw2 = {**hw, "buttons": ["power", "input_1"]}
    await device.send_json({"id": 6, "type": "hapanel/device/state", "device_id": "hw", "hardware": hw2})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 6:
            break
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("event", "hapanel", "hw_press_power")
    await device.send_json({"id": 7, "type": "hapanel/device/state", "device_id": "hw", "hardware": hw})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 7:
            break
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("event", "hapanel", "hw_press_power") is None
    assert reg.async_get_entity_id("event", "hapanel", "hw_press_input_1")

    # Int#60 (app 3.4b2): the X2 reports one relay instead of two – relay 2 is removed, relay 1 stays
    assert reg.async_get_entity_id("switch", "hapanel", "hw_relay_2")
    await device.send_json({"id": 8, "type": "hapanel/device/state", "device_id": "hw", "hardware": {**hw, "relays": 1}})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 8:
            break
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "hw_relay_2") is None
    assert reg.async_get_entity_id("switch", "hapanel", "hw_relay_1")
    await device.send_json({"id": 9, "type": "hapanel/device/state", "device_id": "hw", "hardware": hw})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 9:
            break
    await hass.async_block_till_done()

    # Int#60: input_1 switched off and on again in the display settings – the input entities come back without a
    # reload or restart, and the input reports its state again once the app sends it
    from custom_components.hapanel.devices import get_hub as _get_hub
    hub = _get_hub(hass)
    await hub.async_set_off("hw", ["input_1"])
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("binary_sensor", "hapanel", "hw_input_1") is None
    assert reg.async_get_entity_id("event", "hapanel", "hw_press_input_1") is None
    await device.send_json({"id": 10, "type": "hapanel/device/state", "device_id": "hw", "hw": {"inputs": [None]}})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 10:
            break
    await hub.async_set_off("hw", [])
    await hass.async_block_till_done()
    input_id = reg.async_get_entity_id("binary_sensor", "hapanel", "hw_input_1")
    assert input_id
    assert reg.async_get_entity_id("event", "hapanel", "hw_press_input_1")
    await device.send_json({"id": 11, "type": "hapanel/device/state", "device_id": "hw", "hw": {"inputs": [True]}})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 11:
            break
    await hass.async_block_till_done()
    assert hass.states.get(input_id).state == "on"


def test_valid_mac() -> None:
    """MAC aus adb-/ARP-Text (HP-081), ohne Android-Platzhalter."""
    from custom_components.hapanel.devices import valid_mac

    assert valid_mac("02:00:00:9C:F9:43\n") == "02:00:00:9c:f9:43"
    assert valid_mac("02:00:00:00:00:00") is None
    assert valid_mac("cat: permission denied") is None


async def test_mac_learn_and_keep(hass: HomeAssistant, monkeypatch) -> None:
    """Android 11 liefert keine MAC: Integration ermittelt sie (ARP, sonst adb) und behält sie (HP-081)."""
    from homeassistant.helpers import device_registry as dr

    from custom_components.hapanel import adb as adb_mod, devices as devmod
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    hub = get_hub(hass)
    monkeypatch.setattr(devmod, "arp_mac", lambda host: None)

    async def shell(_hass, host, cmd, timeout=30.0):
        assert "wlan0/address" in cmd
        return "02:00:00:9c:f9:43\n"

    monkeypatch.setattr(adb_mod, "async_shell", shell)
    await hub.async_connected({"device_id": "xl", "name": "XL", "app_version": "1.89", "network": {"ip": "192.0.2.110"}}, lambda p: None)
    await hass.async_block_till_done()
    assert not hub._has_mac("xl")
    assert await hub.async_learn_mac("xl", via_adb=True) == "02:00:00:9c:f9:43"
    device = display_device(hass, "xl")
    assert (dr.CONNECTION_NETWORK_MAC, "02:00:00:9c:f9:43") in device.connections
    # erneute Anmeldung ohne MAC: gespeicherte bleibt
    await hub.async_connected({"device_id": "xl", "network": {"ip": "192.0.2.110"}}, lambda p: None)
    assert hub.devices["xl"]["network"]["mac"] == "02:00:00:9c:f9:43"


async def test_restart_buttons(hass: HomeAssistant, monkeypatch) -> None:
    """App neu starten über die App, sonst adb; Display neu starten per adb (HP-080)."""
    from custom_components.hapanel import adb as adb_mod, installer
    from custom_components.hapanel.devices import DeviceError, get_hub

    await _setup(hass)
    hub = get_hub(hass)
    sent, cmds = [], []

    def send(payload):
        sent.append(payload)
        if payload.get("request_id"):
            hass.loop.call_soon(hub.result, payload["request_id"], {"ok": True})

    async def port_open(_host, timeout=2.0):
        return True

    async def shell(_hass, host, cmd, timeout=30.0):
        cmds.append(cmd)
        return ""

    monkeypatch.setattr(adb_mod, "async_port_open", port_open)
    monkeypatch.setattr(installer.adb_mod, "async_port_open", port_open)
    monkeypatch.setattr(adb_mod, "async_shell", shell)
    await hub.async_connected({"device_id": "r1", "name": "X2", "app_version": "1.89", "network": {"ip": "192.0.2.120", "mac": "02:00:00:53:e0:a7"}}, send)
    await hass.async_block_till_done()
    await hub.async_restart_app("r1")
    assert [p["type"] for p in sent if p.get("type") == "restart_app"] == ["restart_app"] and not cmds
    hub.online.pop("r1")
    await hub.async_restart_app("r1")
    assert "am force-stop io.github.chochb.hapanel" in cmds[-1]
    await hub.async_reboot("r1")
    assert cmds[-1] == "reboot"

    async def closed(_host, timeout=2.0):
        return False

    monkeypatch.setattr(adb_mod, "async_port_open", closed)
    try:
        await hub.async_reboot("r1")
        raise AssertionError("adb zu: Fehler erwartet")
    except DeviceError as err:
        assert err.key == "adb_unreachable"



async def test_device_reboot_ws(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.0.2b6: the display asks for its own reboot; only a connected display, via adb."""
    from unittest.mock import AsyncMock, patch

    from custom_components.hapanel.devices import DeviceError, DeviceHub as Hub

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/reboot", "device_id": "rb"})
    assert (await device.receive_json())["error"]["code"] == "not_found"
    await device.send_json({"id": 2, "type": "hapanel/device/subscribe", "device_id": "rb", "app_version": "3.2", "hardware": {"provides": ["start"]}})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    with patch.object(Hub, "async_reboot", AsyncMock()) as reboot:
        await device.send_json({"id": 3, "type": "hapanel/device/reboot", "device_id": "rb"})
        for _ in range(20):
            msg = await device.receive_json()
            if msg.get("id") == 3:
                break
        assert msg["success"] and msg["result"] == {"rebooting": True}
        reboot.assert_awaited_once_with("rb")
    with patch.object(Hub, "async_reboot", AsyncMock(side_effect=DeviceError("adb_unreachable", "adb off"))):
        await device.send_json({"id": 4, "type": "hapanel/device/reboot", "device_id": "rb"})
        for _ in range(20):
            msg = await device.receive_json()
            if msg.get("id") == 4:
                break
        assert msg["error"]["code"] == "adb_unreachable"

async def test_standalone_cleanup(hass: HomeAssistant) -> None:
    """Ab 0.38.0 stand-alone: alte ShellyElevate-Meldungen weg, Anbieter nur HA Panel oder keiner."""
    from homeassistant.helpers import issue_registry as ir

    from custom_components.hapanel.providers import providers

    for iid in ("elevate_d1_unreadable", "adb_fallback_d1"):
        ir.async_create_issue(hass, DOMAIN, iid, is_fixable=False, severity=ir.IssueSeverity.WARNING, translation_key="x")
    await _setup(hass)
    assert not [i for (d, i) in ir.async_get(hass).issues if d == DOMAIN and i.startswith(("elevate_", "adb_fallback_"))]
    p = providers({"hardware": {"provides": ["screen", "relay"]}, "takes_over": ["start"]})
    assert p["screen"] == p["relay"] == p["start"] == "hapanel" and p["lux"] is None
    assert set(p.values()) <= {"hapanel", None}


async def test_local_settings(hass: HomeAssistant) -> None:
    """Einstellungsseite der App (0.40.0): Werte wie über die Entitäten speichern, fremde Schlüssel ignorieren."""
    from custom_components.hapanel.devices import DeviceError, get_hub

    hub = get_hub(hass)
    await hub.async_load()
    hub.devices["d1"] = {"name": "X2", "user_id": "u1", "screen": {"delay": 30}}
    sent = []
    hub.online["d1"] = sent.append
    await hub.async_local_settings("d1", "u1", {"screen": {"delay": 60, "density": 200, "on": False, "x": 1},
                                               "mode": "dark", "theme": "Mushroom", "header": False, "night": True})
    dev = hub.devices["d1"]
    assert dev["screen"] == {"delay": 60, "density": 200}
    assert dev["mode"] == "dark" and dev["base_theme"] == "Mushroom" and dev["header"] is False and dev["night"] is True
    assert {p["type"] for p in sent} == {"set_mode", "set_theme", "set_header"}
    try:
        await hub.async_local_settings("d1", "fremd", {"header": True})
        raise AssertionError("fremder Benutzer angenommen")
    except DeviceError:
        pass
    assert dev["header"] is False


async def test_notifications(hass: HomeAssistant, hass_ws_client) -> None:
    """Mitteilungen (HP-074/HP-075): Dienst je Display, Zustellung, Taste → Companion-Ereignis, Puffer offline."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "name": "Arbeitszimmer", "app_version": "1.76"})
    assert (await device.receive_json())["success"]
    sync = await device.receive_json()
    assert sync["event"] == {"type": "notify_sync", "notifications": [], "mute": 0}
    await hass.async_block_till_done()
    assert hass.services.has_service("notify", "hapanel_arbeitszimmer")
    from homeassistant.helpers.service import SERVICE_DESCRIPTION_CACHE

    desc = hass.data[SERVICE_DESCRIPTION_CACHE][("notify", "hapanel_arbeitszimmer")]
    assert set(desc["fields"]) == {"message", "title", "data"}
    await hass.services.async_call("notify", "hapanel_arbeitszimmer", {
        "title": "Tür", "message": "Klingel", "data": {"tag": "door", "actions": [{"action": "OPEN", "title": "Öffnen"}]}}, blocking=True)
    ev = (await device.receive_json())["event"]
    assert ev["type"] == "notify" and ev["notification"]["tag"] == "door" and ev["notification"]["title"] == "Tür"
    await hass.async_block_till_done()
    sensor = [s for s in hass.states.async_all("sensor") if s.attributes.get("dienst") == "notify.hapanel_arbeitszimmer"][0]
    assert sensor.state == "1"
    fired = []
    hass.bus.async_listen("mobile_app_notification_action", lambda e: fired.append(e.data))
    await device.send_json({"id": 2, "type": "hapanel/device/notification", "device_id": "az", "op": "action", "tag": "door", "action": "OPEN"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert fired and fired[0]["action"] == "OPEN" and fired[0]["tag"] == "door" and fired[0]["message"] == "Klingel"
    assert hass.states.get(sensor.entity_id).state == "0"
    # offline: puffern, beim Verbinden zustellen; clear_notification entfernt
    await device.close()
    await hass.async_block_till_done()
    await hass.services.async_call("notify", "hapanel_arbeitszimmer", {"message": "Waschmaschine", "data": {"tag": "wm", "live_update": True, "progress": 40, "progress_max": 100}}, blocking=True)
    await hass.services.async_call("notify", "hapanel_arbeitszimmer", {"message": "Post", "data": {"tag": "post"}}, blocking=True)
    await hass.services.async_call("notify", "hapanel_arbeitszimmer", {"message": "clear_notification", "data": {"tag": "post"}}, blocking=True)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "name": "Arbeitszimmer", "app_version": "1.76"})
    assert (await device.receive_json())["success"]
    sync = (await device.receive_json())["event"]
    assert [n["tag"] for n in sync["notifications"]] == ["wm"]
    # Stumm (0.42.0): Schalter → Display; Display → Schalter
    mute = [s for s in hass.states.async_all("switch") if s.entity_id.endswith("_notifications_muted") or "stumm" in s.entity_id or "mute" in s.entity_id][0]
    assert mute.state == "off"
    await hass.services.async_call("switch", "turn_on", {"entity_id": mute.entity_id}, blocking=True)
    assert (await device.receive_json())["event"] == {"type": "notify_mute", "mute": -1}
    assert hass.states.get(mute.entity_id).state == "on"
    await device.send_json({"id": 3, "type": "hapanel/device/notification", "device_id": "az", "op": "mute", "until": 0})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert hass.states.get(mute.entity_id).state == "off"
    # ab 2.4.7 (HP-129): hapanel.notify mit Gerät als Ziel, Karte wird durchgereicht
    from homeassistant.helpers import device_registry as dr

    dev = display_device(hass, "az")
    card = {"type": "tile", "entity": "light.x"}
    await hass.services.async_call(DOMAIN, "notify", {"device_id": [dev.id], "title": "Licht", "message": "an",
                                                      "data": {"tag": "lx", "card": card, "popup": True}}, blocking=True)
    ev = (await device.receive_json())["event"]
    assert ev["type"] == "notify" and ev["notification"]["data"]["card"] == card and ev["notification"]["data"]["popup"] is True
    from homeassistant.exceptions import ServiceValidationError

    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "notify", {"device_id": ["nicht-da"], "message": "x"}, blocking=True)


def test_zoom_factor() -> None:
    """Zoom als Faktor der Systemdichte, nur bedienbare Stufen (HP-083)."""
    from types import SimpleNamespace

    from custom_components.hapanel.select import ZoomSelect

    z = object.__new__(ZoomSelect)
    z.dev_id = "x2"
    z.hub = SimpleNamespace(devices={"x2": {"width": 720}}, screen={"x2": {"system_density": 280, "density": 0}}, online={"x2": 1})
    opts = z.options
    assert opts[0] == "60 %" and opts[-1] == "170 %" and "system" in opts and "105 %" in opts
    assert z.current_option == "system"
    z.hub.screen["x2"]["density"] = 350  # 125 %
    assert z.current_option == "125 %"
    z.hub.screen["x2"]["density"] = 265  # alter Wert zwischen den Stufen: 95 %
    assert z.current_option == "95 %"
    attrs = z.extra_state_attributes
    assert attrs["systemdichte"] == 280 and attrs["breiten"]["system"] == 411 and attrs["spalten"]["60 %"] == 2


async def test_gestures(hass: HomeAssistant, hass_ws_client) -> None:
    """Ab 0.49.0 (HP-068): Wischen mit 2–3 Fingern und gespeicherte Kombinationen als Ereignisse."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    reg = er.async_get(hass)
    device = await hass_ws_client(hass)
    hw = {"provides": ["start", "gestures"], "model": "X2", "relays": 0, "buttons": [], "gestures": ["Radio"]}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "g", "app_version": "1.99", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    swipe = reg.async_get_entity_id("event", "hapanel", "g_swipe")
    gesture = reg.async_get_entity_id("event", "hapanel", "g_gesture")
    assert swipe and gesture
    assert "right_2" in hass.states.get(swipe).attributes["event_types"]
    assert hass.states.get(gesture).attributes["event_types"] == ["Radio"]
    await device.send_json({"id": 2, "type": "hapanel/device/gesture", "device_id": "g", "kind": "swipe", "gesture": "right_2"})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 2:
            break
    await hass.async_block_till_done()
    assert hass.states.get(swipe).attributes["event_type"] == "right_2"
    # neue Kombination: Ereignistypen folgen hardware.gestures
    await device.send_json({"id": 3, "type": "hapanel/device/state", "device_id": "g", "hardware": {**hw, "gestures": ["Radio", "Licht"]}})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 3:
            break
    await device.send_json({"id": 4, "type": "hapanel/device/gesture", "device_id": "g", "kind": "combo", "gesture": "Licht"})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 4:
            break
    await hass.async_block_till_done()
    assert hass.states.get(gesture).attributes["event_type"] == "Licht"
    tap = reg.async_get_entity_id("event", "hapanel", "g_tap")
    assert tap and "double_1" in hass.states.get(tap).attributes["event_types"]
    await device.send_json({"id": 5, "type": "hapanel/device/gesture", "device_id": "g", "kind": "tap", "gesture": "long_1"})
    for _ in range(20):
        if (await device.receive_json()).get("id") == 5:
            break
    await hass.async_block_till_done()
    assert hass.states.get(tap).attributes["event_type"] == "long_1"
    assert "from_left" in hass.states.get(swipe).attributes["event_types"]


async def test_layout_and_auto_mode(hass: HomeAssistant, hass_ws_client) -> None:
    """Ab 0.51.0: HP-091 Einstellungen nur in der Seitenleiste (im Gerät ausgeblendet, schaltbar), HP-042 Hell/Dunkel
    automatisch nach Uhrzeit, HP-090 Schalter „Beim Einschalten zur Startseite“."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "2.02"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    reg = er.async_get(hass)
    # nur Seitenleiste: keine Entität
    assert reg.async_get_entity_id("switch", "hapanel", "az_adb") is None
    assert reg.async_get_entity_id("switch", "hapanel", "az_home_on_wake") is None
    assert reg.async_get_entity_id("button", "hapanel", "az_reboot") is None
    header = reg.async_get_entity_id("switch", "hapanel", "az_header")
    assert header

    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/config/list"})
    d = (await ws.receive_json())["result"]["displays"][0]
    assert "adb" not in d["entities"] and "adb" in d["panel_only"] and d["on_device"] == ["screen", "saver"]
    assert d["settings"]["adb"]["domain"] == "switch" and d["settings"]["reboot"]["domain"] == "button"
    assert d["settings"]["home_view"]["value"] == ""
    assert d["auto_mode"] == {"source": "sun", "dark": "21:00", "light": "07:00"}
    assert "theme_mode" not in d["entities"] and d["settings"]["theme_mode"]["domain"] == "select"

    # Symbol „auch im Gerät“: Entität entsteht, aus: wieder ganz weg
    await ws.send_json({"id": 2, "type": "hapanel/config/on_device", "device_id": "az", "key": "adb", "show": True})
    res = await ws.receive_json()
    assert res["success"] and res["result"]["on_device"] == ["adb", "screen", "saver"]
    await hass.async_block_till_done()
    adb = reg.async_get_entity_id("switch", "hapanel", "az_adb")
    assert adb and reg.async_get(adb).hidden_by is None
    await ws.send_json({"id": 3, "type": "hapanel/config/on_device", "device_id": "az", "key": "adb", "show": False})
    assert (await ws.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "az_adb") is None
    await ws.send_json({"id": 4, "type": "hapanel/config/on_device", "device_id": "az", "key": "header", "show": True})
    assert not (await ws.receive_json())["success"]

    # Seite beim Einschalten (HP-090) ohne Entität: Auftrag set_screen ans Display, gespeichert
    await ws.send_json({"id": 5, "type": "hapanel/config/setting", "device_id": "az", "key": "home_view", "value": "kueche"})
    ev = (await device.receive_json())["event"]
    while ev["type"] != "set_screen":
        ev = (await device.receive_json())["event"]
    assert ev["home_view"] == "kueche"
    await device.send_json({"id": 3, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    assert (await device.receive_json())["success"]
    res = await ws.receive_json()
    assert res["success"] and res["result"]["settings"]["home_view"]["value"] == "kueche"

    # HP-042: Modus „Automatisch“, Quelle Uhrzeit: jetzt liegt zwischen „dunkel ab“ (vor 1 h) und „hell ab“ (in 1 h)
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now()
    dark, light = (now - timedelta(hours=1)).strftime("%H:%M"), (now + timedelta(hours=1)).strftime("%H:%M")
    from custom_components.hapanel.devices import get_hub

    hub = get_hub(hass)
    hub.devices["az"]["mode"] = "auto"
    await ws.send_json({"id": 6, "type": "hapanel/config/auto_mode", "device_id": "az",
                        "changes": {"source": "times", "dark": dark, "light": light}})
    assert (await ws.receive_json())["result"]["auto_mode"]["source"] == "times"
    ev = (await device.receive_json())["event"]
    while ev["type"] != "set_night":  # Mitteilungen o. ä. vorher
        ev = (await device.receive_json())["event"]
    assert ev["type"] == "set_night" and ev["dark"] is True
    await device.send_json({"id": 4, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert hub.devices["az"]["night"] is True
    await ws.send_json({"id": 7, "type": "hapanel/config/auto_mode", "device_id": "az", "changes": {"dark": "25:99"}})
    assert not (await ws.receive_json())["success"]


def test_daynight_desired() -> None:
    from datetime import datetime

    from custom_components.hapanel import daynight

    cfg = daynight.config({"auto_mode": {"source": "times", "dark": "21:00", "light": "07:00"}})
    assert daynight.desired(None, cfg, datetime(2026, 1, 1, 22, 0)) is True
    assert daynight.desired(None, cfg, datetime(2026, 1, 1, 3, 0)) is True
    assert daynight.desired(None, cfg, datetime(2026, 1, 1, 7, 0)) is False
    assert daynight.desired(None, cfg, datetime(2026, 1, 1, 20, 59)) is False
    assert daynight.config({"auto_mode": {"source": "switch"}})["source"] == "sun"


async def test_card_menu(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 0.61.0: Kartenmenü – Karte zurücksetzen bzw. auf andere Displays übernehmen."""
    await _setup(hass)
    for dev_id in ("az", "wz"):
        device = await hass_ws_client(hass)
        await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": dev_id, "app_version": "2.28"})
        assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/config/saver", "device_id": "az",
                        "changes": {"photos": "media-source://media_source/local/x", "photo_interval": 90, "content": "photos", "dim": 30}})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 2, "type": "hapanel/config/card", "device_id": "az", "card": "photos", "action": "copy", "targets": ["wz"]})
    res = await ws.receive_json()
    assert res["success"], res
    from custom_components.hapanel.devices import get_hub

    hub = get_hub(hass)
    assert hub.devices["wz"]["saver"]["photos"] == "media-source://media_source/local/x" and hub.devices["wz"]["saver"]["photo_interval"] == 90
    assert hub.devices["wz"]["saver"].get("dim", 0) == 0  # andere Karte bleibt
    await ws.send_json({"id": 3, "type": "hapanel/config/card", "device_id": "az", "card": "photos", "action": "reset"})
    assert (await ws.receive_json())["success"]
    assert hub.devices["az"]["saver"]["photos"] == "" and hub.devices["az"]["saver"]["dim"] == 30
    await ws.send_json({"id": 4, "type": "hapanel/config/card", "device_id": "az", "card": "badges", "action": "copy", "targets": ["wz", "x"]})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 5, "type": "hapanel/config/card", "device_id": "az", "card": "gibtsnicht", "action": "reset"})
    assert not (await ws.receive_json())["success"]
    await ws.send_json({"id": 6, "type": "hapanel/config/card", "device_id": "az", "card": "wake", "action": "copy", "targets": ["wz"]})
    assert (await ws.receive_json())["success"]


async def test_voice_tone_and_preview(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.0.2b1 (HA-Panel#48): Ton/Lautstärke speichern, ans Display schicken, Vorhören."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "3.2b1"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/config/voice", "device_id": "az",
                        "changes": {"enabled": True, "tone": "robot", "tone_volume": 45, "visual": "edge", "color": "green",
                                    "think_tone": "ack", "think_tone_volume": 55}})
    res = await ws.receive_json()
    assert res["success"], res
    assert res["result"]["voice"]["tone"] == "robot" and res["result"]["voice"]["tone_volume"] == 45
    assert res["result"]["voice_tones"][0] == "blip"
    assert res["result"]["voice"]["think_tone"] == "ack" and res["result"]["voice"]["think_tone_volume"] == 55
    assert res["result"]["voice_think_tones"][0] == "off"
    msg = await device.receive_json()
    while msg.get("event", {}).get("type") != "voice_config":
        msg = await device.receive_json()
    assert msg["event"]["config"]["tone"] == "robot" and msg["event"]["config"]["visual"] == "edge"
    assert msg["event"]["config"]["color"] == "#43c463" and res["result"]["voice"]["color"] == "green"
    await ws.send_json({"id": 2, "type": "hapanel/config/voice_preview", "device_id": "az", "tone": "chime", "volume": 30})
    assert (await ws.receive_json())["success"]
    msg = await device.receive_json()
    while msg.get("event", {}).get("type") != "voice_preview":
        msg = await device.receive_json()
    assert msg["event"]["tone"] == "chime" and msg["event"]["volume"] == 30
    # ab 3.0.2b5: zweites Aktivwort, Satellit nimmt den Assistenten des erkannten Worts
    await ws.send_json({"id": 5, "type": "hapanel/config/voice", "device_id": "az",
                        "changes": {"wake_word": "hey_jarvis", "wake_word_2": "alexa", "tone_2": "computer"}})
    res = await ws.receive_json()
    assert res["success"] and res["result"]["voice"]["wake_word_2"] == "alexa", res
    from homeassistant.helpers import entity_registry as er

    reg = er.async_get(hass)
    sel2 = reg.async_get_entity_id("select", "hapanel", "az_2-pipeline")
    sel1 = reg.async_get_entity_id("select", "hapanel", "az-pipeline")
    assert sel1 and sel2 and sel1 != sel2
    sat_id = reg.async_get_entity_id("assist_satellite", "hapanel", "az_voice")
    sat = hass.data["entity_components"]["assist_satellite"].get_entity(sat_id)
    assert sat.async_get_configuration().active_wake_words == ["hey_jarvis", "alexa"]
    sat._slot = 1
    assert sat.pipeline_entity_id == sel2
    sat._slot = 0
    assert sat.pipeline_entity_id == sel1
    await ws.send_json({"id": 3, "type": "hapanel/config/voice_preview", "device_id": "az", "tone": "fanfare"})
    assert not (await ws.receive_json())["success"]
    await ws.send_json({"id": 4, "type": "hapanel/config/voice_preview", "device_id": "wz", "tone": "chime"})
    assert not (await ws.receive_json())["success"]


async def test_gesture_builder(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 0.61.0 (HP-108): Gesten-Builder – Liste setzen, ans Display schicken, App-Änderung ohne Rücksendung."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "2.29"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    ws = await hass_ws_client(hass)
    combos = [
        {"name": "Licht", "seq": "tap2,tap2", "action": "entity", "target": "light.flur"},
        {"name": "Dienst", "seq": "down2", "action": "service", "target": "light.toggle"},
        {"name": "Skript", "seq": "fromleft1", "action": "script", "target": "script.gute_nacht"},
        {"name": "Kaputt", "seq": "wink1", "action": "ha"},
        {"name": "Doppelt", "seq": "tap2,tap2", "action": "ha"},
        {"name": "Ohne Ziel", "seq": "up3", "action": "entity"},
    ]
    await ws.send_json({"id": 1, "type": "hapanel/config/gestures", "device_id": "az", "gestures": combos})
    res = await ws.receive_json()
    assert res["success"], res
    got = res["result"]["gestures"]
    assert [g["name"] for g in got] == ["Licht", "Skript"]
    assert got[0]["target"] == "light.flur"
    msg = await device.receive_json()
    while msg.get("event", {}).get("type") != "set_gestures":
        msg = await device.receive_json()
    assert [g["name"] for g in msg["event"]["gestures"]] == ["Licht", "Skript"]
    await device.send_json({"id": 2, "type": "hapanel/device/gestures", "device_id": "az",
                            "gestures": [{"name": "Radio", "seq": "right2", "action": "ha"}]})
    assert (await device.receive_json())["success"]
    from custom_components.hapanel.devices import get_hub

    hub = get_hub(hass)
    assert hub.devices["az"]["gesture_combos"] == [{"name": "Radio", "seq": "right2", "action": "ha"}]
    assert hub.devices["az"]["hardware"]["gestures"] == ["Radio"]
    await ws.send_json({"id": 2, "type": "hapanel/config/card", "device_id": "az", "card": "gestures", "action": "reset"})
    assert (await ws.receive_json())["success"]
    assert hub.devices["az"]["gesture_combos"][0]["action"] == "restart"


def test_key_actions_normalize() -> None:
    """ab 1.3.0: Tastenbelegung prüfen, Werkseinstellung nur mit Ein/Aus-Taste, neue Aktionen für Gesten."""
    from custom_components.hapanel import gestures

    keys = gestures.normalize_keys([
        {"source": "button_1", "press": "short", "action": "toggle", "target": "light.flur"},
        {"source": "button_1", "press": "short", "action": "home"},  # doppelt
        {"source": "button_2", "press": "long", "action": "dashboard", "target": "/kameras/eingang/"},
        {"source": "button_3", "press": "double", "action": "view", "target": ""},  # Ziel fehlt
        {"source": "button_9", "press": "short", "action": "home"},  # unbekannte Quelle
        {"source": "power", "press": "short", "action": "ha"},  # nur Ereignis wird nicht gespeichert
    ])
    assert keys == [{"source": "button_1", "press": "short", "action": "toggle", "target": "light.flur"},
                    {"source": "button_2", "press": "long", "action": "dashboard", "target": "kameras/eingang"}]
    assert gestures.keys_config({"hardware": {"buttons": ["button_1", "power", "input_1"]}}) == [{"source": "power", "press": "short", "action": "screen"}]
    assert gestures.keys_config({"hardware": {"buttons": ["input_1"]}}) == []
    assert gestures.normalize([{"name": "Kamera", "seq": "up2", "action": "view", "target": "kamera"}])[0]["target"] == "kamera"


async def test_key_actions_ws(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 1.3.0: Tastenbelegung über die Konfigseite setzen und ans Display schicken."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    hw = {"provides": ["start"], "model": "Blake", "relays": 2, "buttons": ["button_1", "button_2", "power", "input_1"]}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "xl", "app_version": "2.34", "hardware": hw})
    msg = await device.receive_json()
    while msg.get("type") != "result":
        msg = await device.receive_json()
    assert msg["success"]
    await hass.async_block_till_done()
    ws = await hass_ws_client(hass)
    keys = [{"source": "button_1", "press": "short", "action": "view", "target": "licht"}]
    await ws.send_json({"id": 1, "type": "hapanel/config/keys", "device_id": "xl", "keys": keys})
    res = await ws.receive_json()
    assert res["success"], res
    assert res["result"]["keys"] == keys
    assert res["result"]["key_sources"] == ["button_1", "button_2", "power", "input_1"]
    msg = await device.receive_json()
    while msg.get("event", {}).get("type") != "set_gestures" or msg["event"].get("keys") != keys:
        msg = await device.receive_json()
    await ws.send_json({"id": 2, "type": "hapanel/config/card", "device_id": "xl", "card": "gestures", "action": "reset"})
    assert (await ws.receive_json())["success"]
    from custom_components.hapanel.devices import get_hub

    assert get_hub(hass).devices["xl"]["key_actions"] == [{"source": "power", "press": "short", "action": "screen"}]


async def test_battery_entities_only_with_battery(hass, hass_ws_client):
    """Tablet mit Akku (GitHub #8): Akku-Sensor und Laden-Binärsensor aus „hw“."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    reg = er.async_get(hass)
    device = await hass_ws_client(hass)
    hw = {"provides": ["start", "lux", "battery"], "model": "", "relays": 0, "buttons": []}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "tab", "app_version": "2.30", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    bat = reg.async_get_entity_id("sensor", "hapanel", "tab_battery")
    chg = reg.async_get_entity_id("binary_sensor", "hapanel", "tab_charging")
    assert bat and chg
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "tab", "hw": {"battery": 57, "charging": True}})
    for _ in range(20):
        msg = await device.receive_json()
        if msg.get("id") == 2:
            break
    assert msg["success"]
    await hass.async_block_till_done()
    assert hass.states.get(bat).state == "57"
    assert hass.states.get(bat).attributes["device_class"] == "battery"
    assert hass.states.get(chg).state == "on"


async def test_camera_entities_only_with_camera(hass, hass_ws_client):
    """ab 2.1.0: camera motion (App 2.37b1) only on devices that report a camera; switch and sensitivity send set_camera."""
    import asyncio

    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    reg = er.async_get(hass)

    # Shelly display without camera: no camera entities
    shelly = await hass_ws_client(hass)
    await shelly.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "x2", "app_version": "2.37b1",
                            "hardware": {"provides": ["start", "lux", "proximity"], "model": "Pegasus", "relays": 2, "buttons": []}})
    assert (await shelly.receive_json())["success"]
    await hass.async_block_till_done()
    for dom, key in (("switch", "camera_motion"), ("binary_sensor", "motion"), ("number", "motion_sensitivity"),
                     ("sensor", "camera_illuminance")):
        assert reg.async_get_entity_id(dom, "hapanel", f"x2_{key}") is None

    # tablet with camera
    device = await hass_ws_client(hass)
    hw = {"provides": ["start", "battery", "camera"], "model": "", "relays": 0, "buttons": [], "camera": True}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "tab", "app_version": "2.37b1", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    sw = reg.async_get_entity_id("switch", "hapanel", "tab_camera_motion")
    mo = reg.async_get_entity_id("binary_sensor", "hapanel", "tab_motion")
    sens = reg.async_get_entity_id("number", "hapanel", "tab_motion_sensitivity")
    lux = reg.async_get_entity_id("sensor", "hapanel", "tab_camera_illuminance")
    assert sw and mo and sens and lux

    async def state(i, h):
        await device.send_json({"id": i, "type": "hapanel/device/state", "device_id": "tab", "hw": h})
        for _ in range(20):
            msg = await device.receive_json()
            if msg.get("id") == i:
                break
        assert msg["success"]
        await hass.async_block_till_done()

    # off (default): switch off, motion unavailable
    await state(2, {"cam_on": False, "motion_sensitivity": 50, "motion": None, "cam_lux": None})
    assert hass.states.get(sw).state == "off"
    assert hass.states.get(mo).state == "unavailable"
    assert hass.states.get(sens).state == "50"

    # switch on: command set_camera, app answers
    task = hass.async_create_task(hass.services.async_call("switch", "turn_on", {"entity_id": sw}, blocking=True))
    ev = (await device.receive_json())["event"]
    while ev["type"] != "set_camera":
        ev = (await device.receive_json())["event"]
    assert ev["enabled"] is True
    await device.send_json({"id": 3, "type": "hapanel/device/render_result", "request_id": ev["request_id"], "ok": True})
    await asyncio.wait_for(task, 5)
    assert hass.states.get(sw).state == "on"

    await state(4, {"cam_on": True, "motion": True, "cam_lux": 120.5})
    assert hass.states.get(mo).state == "on"
    assert hass.states.get(mo).attributes["device_class"] == "motion"
    assert hass.states.get(lux).state == "120.5"


async def test_camera_not_on_shelly_and_deselectable(hass, hass_ws_client):
    """ab 2.1.1: no camera entities on Shelly displays even if the app reports a camera; camera deselectable."""
    from homeassistant.helpers import entity_registry as er

    from custom_components.hapanel import display_config
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    reg = er.async_get(hass)
    shelly = await hass_ws_client(hass)
    await shelly.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "x2", "app_version": "2.37",
                            "hardware": {"provides": ["start", "lux", "camera"], "model": "Pegasus", "relays": 2,
                                         "buttons": [], "camera": True}})
    assert (await shelly.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "x2_camera_motion") is None
    assert "camera" not in display_config.features(get_hub(hass), "x2")

    tab = await hass_ws_client(hass)
    await tab.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "tab", "app_version": "2.37",
                         "hardware": {"provides": ["start", "camera"], "model": "", "relays": 0, "buttons": [], "camera": True}})
    assert (await tab.receive_json())["success"]
    await hass.async_block_till_done()
    hub = get_hub(hass)
    assert reg.async_get_entity_id("switch", "hapanel", "tab_camera_motion")
    assert "camera" in display_config.features(hub, "tab")
    await hub.async_set_off("tab", ["camera"])
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "tab_camera_motion") is None
    assert reg.async_get_entity_id("binary_sensor", "hapanel", "tab_motion") is None


async def test_dashboard_issue_only_for_active_displays(hass: HomeAssistant, hass_ws_client, monkeypatch) -> None:
    """Ab 2.2.1b2: Ein Display, das seit über einer Stunde nicht verbunden ist (alter Eintrag, Emulator), erzeugt keine Reparatur mehr."""
    import json
    from datetime import timedelta
    from pathlib import Path

    from homeassistant.helpers import issue_registry as ir
    from homeassistant.util import dt as dt_util
    from custom_components.hapanel import checker as checker_mod
    from custom_components.hapanel.checker import get_checker
    from custom_components.hapanel.devices import get_hub

    caps = json.loads(Path(__file__).with_name("capabilities.json").read_text(encoding="utf-8"))
    cfg = {"views": [{"type": "sections", "sections": [], "cards": [{"type": "foo-card"}]}]}

    async def load(hass_, url):
        return json.loads(json.dumps(cfg)) if url == "db-y" else None

    monkeypatch.setattr(checker_mod, "async_load_dashboard", load)
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "old", "name": "Old", "app_version": "1.49",
                            "dashboard": "db-y", "capabilities": caps})
    assert (await device.receive_json())["success"]
    checker = get_checker(hass)
    await checker.async_check("old")

    def found():
        return [iid for (d, iid) in ir.async_get(hass).issues if d == "hapanel" and iid.startswith("dashboard_db-y")]

    assert len(found()) == 1
    hub = get_hub(hass)
    hub.online.pop("old")
    hub.devices["old"]["last_seen"] = (dt_util.utcnow() - timedelta(minutes=30)).isoformat()
    checker._sync_issues()
    assert len(found()) == 1  # kurz getrennt: Meldung bleibt
    hub.devices["old"]["last_seen"] = (dt_util.utcnow() - timedelta(hours=2)).isoformat()
    checker._sync_issues()
    assert found() == []


async def test_nspanel_gen2_relays_writable_on_connect(hass: HomeAssistant, monkeypatch) -> None:
    """ab 2.4.1 (HA-Panel#15): NSPanel Pro 86 Gen2 – relay nodes made writable via adb on every connect without relays."""
    from custom_components.hapanel import devices as devmod
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    hub = get_hub(hass)
    monkeypatch.setattr(devmod, "arp_mac", lambda host: "02:00:00:00:00:15")
    cmds: list[tuple[str, str]] = []

    async def adb_cmd(dev_id, cmd, wait=True):
        cmds.append((dev_id, cmd))

    monkeypatch.setattr(hub, "_async_adb_cmd", adb_cmd)
    bg: list[str] = []

    async def background(dev_id):
        bg.append(dev_id)

    monkeypatch.setattr(hub, "_original_background", background)
    await hub.async_connected({"device_id": "ns2", "model": "NSPanelProGen2", "network": {"ip": "192.0.2.15"},
                               "hardware": {"relays": 0}}, lambda p: None)
    await hass.async_block_till_done()
    assert ("ns2", "chmod 666 /sys/class/st_relay/relay1 /sys/class/st_relay/relay2") in cmds
    cmds.clear()
    # relays already reported, or another model: nothing
    await hub.async_connected({"device_id": "ns2", "model": "NSPanelProGen2", "network": {"ip": "192.0.2.15"},
                               "hardware": {"relays": 2}}, lambda p: None)
    await hub.async_connected({"device_id": "ns1", "model": "NSPanelPro", "network": {"ip": "192.0.2.16"}}, lambda p: None)
    await hass.async_block_till_done()
    assert not [c for c in cmds if "st_relay" in c[1]]
    assert bg == ["ns2", "ns2", "ns1"]   # ab 2.4.1b2: eWeLink background check on every NSPanel connect

    # ab 2.4.1b2: Gen2 relays are switched as root via adb, not by the app
    cmds.clear()
    await hub.async_set_relay("ns2", 1, True)
    assert cmds == [("ns2", "echo 1 > /sys/class/st_relay/relay2")]


async def test_ewelink_background(hass: HomeAssistant, monkeypatch) -> None:
    """ab 2.4.1b2 (HA-Panel#15): eWeLink launcher started once in the background when it isn't running."""
    import contextlib

    from custom_components.hapanel import installer, switchover
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    hub = get_hub(hass)
    hub.devices["ns"] = {"model": "NSPanelPro", "app": "hapanel", "network": {"ip": "192.0.2.17"}}
    running = {"boot": "b1"}
    shells: list[str] = []

    class Ch:
        async def async_shell(self, cmd):
            shells.append(cmd)
            if "boot_id" in cmd:
                return running["boot"]
            if "query-activities" in cmd:
                return "com.android.launcher3/.Launcher\ncom.eWeLinkControlPanel/com.coolkit.nspanelpro.ui.activity.MainActivity\n"
            return ""

    @contextlib.asynccontextmanager
    async def adb_open(*a):
        yield

    async def channel(*a):
        return Ch()

    async def no_sleep(_):
        return None

    monkeypatch.setattr(installer, "adb_open", adb_open)
    monkeypatch.setattr(installer, "async_channel", channel)
    monkeypatch.setattr(switchover.asyncio, "sleep", no_sleep)
    await switchover.async_original_background(hass, "ns")
    assert "am start -n com.eWeLinkControlPanel/com.coolkit.nspanelpro.ui.activity.MainActivity" in shells
    assert shells[-1] == "am start -n io.github.chochb.hapanel/.MainActivity"
    # same boot: nothing more; a new boot: again (even if eWeLink's process already runs)
    shells.clear()
    await switchover.async_original_background(hass, "ns")
    assert shells == ["cat /proc/sys/kernel/random/boot_id"]
    running["boot"] = "b2"
    shells.clear()
    await switchover.async_original_background(hass, "ns")
    assert shells[-1] == "am start -n io.github.chochb.hapanel/.MainActivity"
    # eWeLink mode or a tablet: nothing
    shells.clear()
    hub.devices["ns"]["app"] = "stargate"
    hub.devices["tab"] = {"model": "Tablet", "network": {"ip": "192.0.2.18"}}
    await switchover.async_original_background(hass, "ns")
    await switchover.async_original_background(hass, "tab")
    assert shells == []


async def test_default_dashboard_selectable(hass: HomeAssistant, monkeypatch) -> None:
    """HA-Panel#15: the default dashboard (/lovelace, None in HA's table) is offered and loadable."""
    from types import SimpleNamespace

    from custom_components.hapanel import checker as checker_mod

    class _Missing(Exception):
        pass

    _Missing.__name__ = "ConfigNotFound"

    async def _load_missing(_force):
        raise _Missing

    async def _load_ok(_force):
        return {"views": [{"title": "Start"}]}

    dashes = {None: SimpleNamespace(config=None, async_load=_load_missing),
              "db-kueche": SimpleNamespace(config={"title": "Küche"}, async_load=_load_ok)}
    monkeypatch.setattr(checker_mod, "lovelace_dashboards", lambda _h: dashes)
    assert checker_mod.dashboard_urls(hass) == ["lovelace", "db-kueche"]
    assert checker_mod.dashboard_key("lovelace") is None and checker_mod.dashboard_key("db-kueche") == "db-kueche"
    assert checker_mod.dashboard_title(hass, "lovelace") in ("Default dashboard", "Standard-Dashboard")
    assert checker_mod.dashboard_title(hass, "db-kueche") == "Küche"
    # default dashboard never taken over → Overview strategy (resolved like the display does)
    assert await checker_mod.async_load_dashboard(hass, "lovelace") == {"strategy": {"type": "home"}}
    assert await checker_mod.async_load_dashboard(hass, "db-kueche") == {"views": [{"title": "Start"}]}
    assert await checker_mod.async_load_dashboard(hass, "db-x") is None



async def test_builtin_panels_selectable(hass: HomeAssistant) -> None:
    """HA-Panel#15: HA's built-in dashboards (Energy, Lights …) are offered when registered, with a title."""
    from custom_components.hapanel import checker as checker_mod

    hass.data["frontend_panels"] = {"energy": object(), "light": object(), "map": object()}
    assert checker_mod.builtin_panels(hass) == ["energy", "light"]
    assert checker_mod.dashboard_title(hass, "energy") in ("Energy", "Energie")
    assert checker_mod.dashboard_title(hass, "home") in ("Overview", "Übersicht")
    assert "energy" in checker_mod.AUTO_URLS and "map" not in checker_mod.AUTO_URLS

async def test_sleep_via_adb(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 2.4.3b1 (HA-Panel#15): App meldet sleep_adb → einmal KEYCODE_SLEEP per adb, nur wenn adb an ist."""
    from unittest.mock import AsyncMock, patch

    from custom_components.hapanel.devices import DeviceHub as Hub, get_hub

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "2.50b1"})
    assert (await device.receive_json())["success"]
    hub = get_hub(hass)
    st = {"available": True, "enabled": True, "on": False, "brightness": 180, "sleep_adb": True}
    with patch.object(Hub, "_async_adb_cmd", AsyncMock()) as cmd:
        hub.adb["az"] = {"enabled": False, "control": True}
        await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "az", "screen": st})
        assert (await device.receive_json())["success"]
        await hass.async_block_till_done()
        assert cmd.await_count == 0  # adb aus: nur Androids Timeout
        hub.screen["az"] = {}
        hub.adb["az"] = {"enabled": True, "control": True}
        await device.send_json({"id": 3, "type": "hapanel/device/state", "device_id": "az", "screen": st})
        assert (await device.receive_json())["success"]
        await device.send_json({"id": 4, "type": "hapanel/device/state", "device_id": "az", "screen": st})
        assert (await device.receive_json())["success"]
        await hass.async_block_till_done()
        assert cmd.await_count == 1
        assert cmd.await_args.args[1] == "input keyevent 223"


async def test_energy_without_sources(hass: HomeAssistant) -> None:
    """ab 2.4.3b1: Energie ohne Quellen → Hinweiskarte statt Strategie-Fehler (HA zeigt dann die Einrichtung)."""
    from custom_components.hapanel import strategy as st

    class B:
        def __init__(self, res):
            self.res = res

        async def call(self, msg):
            if isinstance(self.res, Exception):
                raise self.res
            return self.res

    eng = st.StrategyEngine.__new__(st.StrategyEngine)
    assert not await eng._energy_configured(B({"energy_sources": [], "device_consumption": []}))
    assert not await eng._energy_configured(B(st.StrategyError("config_not_found", "x")))
    assert await eng._energy_configured(B({"energy_sources": [{"type": "grid"}], "device_consumption": []}))
    cfg = st._energy_setup("de")
    card = cfg["views"][0]["sections"][0]["cards"][0]
    assert card["type"] == "empty-state" and card["title"] == "Energie nicht eingerichtet"


async def test_x1i_relay_2_disabled_by_default(hass: HomeAssistant, hass_ws_client) -> None:
    """GitHub #16: X1i standard base has one output; relay 2 is registered but disabled (2-output base: enable it)."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    reg = er.async_get(hass)
    device = await hass_ws_client(hass)
    hw = {"provides": ["start", "relay"], "model": "Cally", "relays": 2}
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "x1i", "app_version": "2.49", "hardware": hw})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    r1 = reg.async_get(reg.async_get_entity_id("switch", "hapanel", "x1i_relay_1"))
    r2 = reg.async_get(reg.async_get_entity_id("switch", "hapanel", "x1i_relay_2"))
    assert r1.disabled_by is None
    assert r2.disabled_by is er.RegistryEntryDisabler.INTEGRATION


async def test_shelly_android_sleep_off(hass: HomeAssistant, monkeypatch) -> None:
    """ab 2.4.6b2 (Int#32) / 3.1.4b7: Android's own screen timeout off once (screen and adb on), previous values saved
    in the device entry and written back on switch/uninstall."""
    from custom_components.hapanel import android_sleep
    from custom_components.hapanel import devices as devmod
    from custom_components.hapanel.devices import get_hub

    await _setup(hass)
    hub = get_hub(hass)
    hub.devices["sx"] = {"network": {"ip": "192.0.2.7"}}
    cmds: list[str] = []
    answer = {"v": "60000\nnull\n"}

    async def adb_cmd(dev_id, cmd, wait=True):
        cmds.append(cmd)
        return answer["v"] if cmd == android_sleep.CHECK_CMD else ""

    monkeypatch.setattr(hub, "_async_adb_cmd", adb_cmd)
    monkeypatch.setattr(devmod, "ANDROID_SLEEP_DELAY", 0)
    # screen off (app may be using the timeout itself): nothing
    hub.screen["sx"] = {"on": False}
    await hub.async_android_sleep_off("sx")
    assert cmds == []
    # a timeout of a few seconds is the app's own: read, not saved
    hub.screen["sx"] = {"on": True}
    answer["v"] = "1000\n0\n"
    await hub.async_android_sleep_off("sx")
    assert cmds == [android_sleep.CHECK_CMD] and android_sleep.KEY not in hub.devices["sx"]
    cmds.clear(); answer["v"] = "60000\nnull\n"
    await hub.async_android_sleep_off("sx")
    assert cmds == [android_sleep.CHECK_CMD, android_sleep.OFF_CMD]
    assert hub.devices["sx"][android_sleep.KEY] == ["60000", "null"]
    # saved: later connects change nothing
    cmds.clear()
    await hub.async_android_sleep_off("sx")
    assert cmds == []
    # switch away / uninstall: previous values back, then forgotten
    assert android_sleep.restore_cmds(hub.devices["sx"]) == [
        "settings put system screen_off_timeout 60000", "settings delete global stay_on_while_plugged_in"]
    android_sleep.forget(hub.devices["sx"])
    assert android_sleep.KEY not in hub.devices["sx"]
    # values read on install win over the ones the first connect sees (already off)
    android_sleep.remember("192.0.2.7", ["30000", "0"])
    answer["v"] = "2147483647\n7\n"
    await hub.async_android_sleep_off("sx")
    assert cmds == [android_sleep.CHECK_CMD]
    assert hub.devices["sx"][android_sleep.KEY] == ["30000", "0"]


async def test_reonboard_after_forget(hass: HomeAssistant, hass_ws_client) -> None:
    """3.0.0b1 (Onboarding-Simulation): Display entfernt und ohne HA-Neustart neu eingerichtet → Entitäten wieder da."""
    from homeassistant.helpers import device_registry as dr, entity_registry as er

    from custom_components.hapanel import switchover

    await _setup(hass)
    reg = er.async_get(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "ro", "app_version": "3.0"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("light", "hapanel", "ro_screen")
    await device.close()
    await hass.async_block_till_done()
    # „Gerät löschen“ in HA: Integration vergisst das Display, HA entfernt Gerät und Entitäten
    await switchover.async_forget(hass, "ro", remove_device=False)
    dreg = dr.async_get(hass)
    dev = display_device(hass, "ro")
    if dev is not None:
        dreg.async_remove_device(dev.id)
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("light", "hapanel", "ro_screen") is None
    # erneut angemeldet (gleiche Kennung)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "ro", "app_version": "3.0"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    light = reg.async_get_entity_id("light", "hapanel", "ro_screen")
    assert light and hass.states.get(light) is not None


async def test_config_entities(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.0.0rc3: Schoner, Anwesenheit, Sprache, Automatik-Quelle als optionale Entitäten (Augen-Symbol),
    Schreiben über die Entität = gleiche Konfiguration wie die Seitenleiste; alle zeigen / Standard."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "2.02"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    reg = er.async_get(hass)
    assert reg.async_get_entity_id("switch", "hapanel", "az_saver_enabled") is None

    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/config/list"})
    d = (await ws.receive_json())["result"]["displays"][0]
    assert d["settings"]["saver_enabled"] == {"domain": "switch", "available": True, "value": False}
    assert d["settings"]["presence_delay"]["value"] == 5 and d["settings"]["presence_delay"]["unit"] == "min"
    assert d["settings"]["auto_mode_source"]["options"] == ["sun", "times"]
    assert "battery_auto" not in d["settings"]  # ohne Akku keine Akkuautomatik

    for i, key in enumerate(("saver_enabled", "saver_dim", "presence_delay", "auto_mode_source", "voice_wake_word"), 2):
        await ws.send_json({"id": i, "type": "hapanel/config/on_device", "device_id": "az", "key": key, "show": True})
        assert (await ws.receive_json())["success"]
    await hass.async_block_till_done()
    sw = reg.async_get_entity_id("switch", "hapanel", "az_saver_enabled")
    dim = reg.async_get_entity_id("number", "hapanel", "az_saver_dim")
    delay = reg.async_get_entity_id("number", "hapanel", "az_presence_delay")
    src = reg.async_get_entity_id("select", "hapanel", "az_auto_mode_source")
    word = reg.async_get_entity_id("select", "hapanel", "az_voice_wake_word")
    assert all((sw, dim, delay, src, word)) and reg.async_get(sw).entity_category == "config"
    assert hass.states.get(sw).state == "off" and hass.states.get(src).state == "sun"

    await hass.services.async_call("switch", "turn_on", {"entity_id": sw}, blocking=True)
    await hass.services.async_call("number", "set_value", {"entity_id": dim, "value": 40}, blocking=True)
    await hass.services.async_call("number", "set_value", {"entity_id": delay, "value": 10}, blocking=True)
    await hass.services.async_call("select", "select_option", {"entity_id": src, "option": "times"}, blocking=True)
    await hass.services.async_call("select", "select_option", {"entity_id": word, "option": "alexa"}, blocking=True)
    await hass.async_block_till_done()
    await ws.send_json({"id": 10, "type": "hapanel/config/list"})
    d = (await ws.receive_json())["result"]["displays"][0]
    assert d["saver"]["enabled"] and d["saver"]["dim"] == 40 and d["presence"]["delay"] == 600
    assert d["auto_mode"]["source"] == "times" and d["voice"]["wake_word"] == "alexa"
    # Seitenleiste ändert → Entität folgt
    await ws.send_json({"id": 11, "type": "hapanel/config/saver", "device_id": "az", "changes": {"dim": 70}})
    assert (await ws.receive_json())["success"]
    await hass.async_block_till_done()
    assert float(hass.states.get(dim).state) == 70 and hass.states.get(sw).state == "on"

    # alle zeigen / Standard wiederherstellen
    await ws.send_json({"id": 12, "type": "hapanel/config/on_device_all", "device_id": "az", "mode": "all"})
    res = await ws.receive_json()
    assert res["success"] and "adb" in res["result"]["on_device"] and "voice_sound" in res["result"]["on_device"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "az_adb") and reg.async_get_entity_id("switch", "hapanel", "az_voice_sound")
    await ws.send_json({"id": 13, "type": "hapanel/config/on_device_all", "device_id": "az", "mode": "default"})
    res = await ws.receive_json()
    assert res["success"] and res["result"]["on_device"] == ["screen", "saver"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "az_adb") is None and reg.async_get_entity_id("switch", "hapanel", "az_saver_enabled") is None
    assert reg.async_get_entity_id("switch", "hapanel", "az_saver")  # Schoner-Schalter bleibt (Standard)


async def test_on_device_all_only_this_display(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.0.1b2: „Alle zeigen“/„Standard“ ändern nur das gewählte Display."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    for i, dev in enumerate(("az", "bz"), 1):
        c = await hass_ws_client(hass)
        await c.send_json({"id": i, "type": "hapanel/device/subscribe", "device_id": dev, "app_version": "2.02"})
        assert (await c.receive_json())["success"]
    await hass.async_block_till_done()
    reg = er.async_get(hass)
    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/config/on_device", "device_id": "bz", "key": "adb", "show": True})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 2, "type": "hapanel/config/on_device_all", "device_id": "az", "mode": "all"})
    assert (await ws.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "az_saver_enabled")
    assert reg.async_get_entity_id("switch", "hapanel", "bz_saver_enabled") is None
    assert reg.async_get_entity_id("switch", "hapanel", "bz_adb")
    await ws.send_json({"id": 3, "type": "hapanel/config/on_device_all", "device_id": "az", "mode": "default"})
    assert (await ws.receive_json())["success"]
    await hass.async_block_till_done()
    assert reg.async_get_entity_id("switch", "hapanel", "az_adb") is None
    assert reg.async_get_entity_id("switch", "hapanel", "bz_adb")  # anderes Display unverändert
    await ws.send_json({"id": 4, "type": "hapanel/config/list"})
    ds = {d["id"]: d for d in (await ws.receive_json())["result"]["displays"]}
    assert ds["bz"]["on_device"] == ["adb", "screen", "saver"] and ds["az"]["on_device"] == ["screen", "saver"]


# --- Modi (ab 3.1.0): Vorgaben, Umschalten je Display, Rückkehr zu Standard, Dauer, Zeitplan, Migration Hell/Dunkel ---


async def _connect_mode(hass, hass_ws_client, dev_id="az"):
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": dev_id, "app_version": "3.1"})
    res = await device.receive_json()
    assert res["success"]
    await hass.async_block_till_done()
    return device, res["result"]


async def test_modes_activate_and_restore(hass: HomeAssistant, hass_ws_client) -> None:
    from custom_components.hapanel.devices import get_hub
    from custom_components.hapanel.modes import STANDARD, get_manager
    from custom_components.hapanel.notifications import get_notifier

    from homeassistant.helpers import entity_registry as er

    hass.config.language = "de"
    await _setup(hass)
    _device, result = await _connect_mode(hass, hass_ws_client)
    assert result["op_mode"]["id"] == STANDARD
    assert [m["name"] for m in result["op_mode"]["modes"]] == ["Standard", "Nicht stören", "Fokus", "Schlafen"]

    reg = er.async_get(hass)
    ent = reg.async_get_entity_id("select", "hapanel", "az_op_mode")
    assert ent and hass.states.get(ent).state == "Standard"
    assert hass.states.get(ent).attributes["options"] == ["Standard", "Nicht stören", "Fokus", "Schlafen"]

    hub = get_hub(hass)
    m = get_manager(hass)
    assert m.read("az", "notify_mute") is False
    before_saver = m.read("az", "saver_content")

    await hass.services.async_call("select", "select_option", {"entity_id": ent, "option": "Schlafen"}, blocking=True)
    await hass.async_block_till_done()
    assert hass.states.get(ent).state == "Schlafen"
    assert hass.states.get(ent).attributes["quelle"] == "automation"
    assert hub.devices["az"]["mode"] == "dark"  # Hell/Dunkel
    assert get_notifier(hass).is_muted("az")
    assert m.read("az", "saver_content") == "clock"
    assert "theme_mode" in hub.devices["az"]["op_mode"]["base"]

    # Abweichung im laufenden Modus ändern bzw. entfernen wirkt sofort
    await m.async_set_override("sleep", "notify_mute", None)
    assert not get_notifier(hass).is_muted("az")
    await m.async_set_override("sleep", "notify_mute", True)
    assert get_notifier(hass).is_muted("az")

    # Wechsel zu Fokus: Schlafen-Werte, die Fokus nicht hat, zurück
    await m.async_activate("az", "focus")
    assert hub.devices["az"]["mode"] in (None, "auto")
    assert not get_notifier(hass).is_muted("az")
    assert get_notifier(hass).badge_settings("az")["enabled"] is False

    await m.async_activate("az", STANDARD)
    assert get_notifier(hass).badge_settings("az")["enabled"] is True
    assert m.read("az", "saver_content") == before_saver
    assert hub.devices["az"]["op_mode"]["base"] == {}


async def test_modes_service_duration_and_ws(hass: HomeAssistant, hass_ws_client) -> None:
    from datetime import timedelta

    from homeassistant.util import dt as dt_util
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    from custom_components.hapanel.ha_compat import display_device
    from custom_components.hapanel.modes import get_manager

    hass.config.language = "en"
    await _setup(hass)
    await _connect_mode(hass, hass_ws_client)
    device = display_device(hass, "az")
    await hass.services.async_call("hapanel", "set_mode", {"device_id": [device.id], "mode": "sleep", "duration": {"minutes": 30}}, blocking=True)
    m = get_manager(hass)
    assert m.active("az") == "sleep" and m.state("az")["until"]
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=31))
    await hass.async_block_till_done()
    assert m.active("az") == "standard"

    ws = await hass_ws_client(hass)
    await ws.send_json({"id": 1, "type": "hapanel/modes/save", "name": "Party", "device_id": "az"})
    res = (await ws.receive_json())["result"]
    party = next(x for x in res["modes"] if x["name"] == "Party")
    assert any(i["key"] == "notify_mute" for i in res["catalog"])
    await ws.send_json({"id": 2, "type": "hapanel/modes/override", "mode_id": party["id"], "key": "touch_sound", "value": True, "device_id": "az"})
    assert (await ws.receive_json())["success"]
    await ws.send_json({"id": 3, "type": "hapanel/modes/activate", "mode_id": party["id"], "device_id": "az"})
    res = (await ws.receive_json())["result"]
    assert res["states"]["az"]["id"] == party["id"] and res["states"]["az"]["overridden"] == ["touch_sound"]
    await ws.send_json({"id": 4, "type": "hapanel/modes/save", "name": "party"})
    assert not (await ws.receive_json())["success"]  # Name doppelt
    await ws.send_json({"id": 5, "type": "hapanel/modes/delete", "mode_id": party["id"], "device_id": "az"})
    res = (await ws.receive_json())["result"]
    assert res["states"]["az"]["id"] == "standard" and all(x["name"] != "Party" for x in res["modes"])


async def test_modes_timer_sound(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.2.8b1: Ton bei Timer-Ende je Modus; die Vorgaben lassen ihn in Ruhe (Timer klingeln auch bei Nicht stören)."""
    from custom_components.hapanel.devices import get_hub
    from custom_components.hapanel.modes import PRESETS, STANDARD, get_manager

    hass.config.language = "en"
    await _setup(hass)
    await _connect_mode(hass, hass_ws_client)
    assert all("voice_timer_sound" not in p["overrides"] for p in PRESETS)
    m = get_manager(hass)
    assert any(i["key"] == "voice_timer_sound" and i["group"] == "timer" and "off" in i["options"] for i in m.catalog("az"))
    assert m.read("az", "voice_timer_sound") == "default"

    await m.async_activate("az", "dnd")
    assert m.read("az", "voice_timer_sound") == "default"
    await m.async_activate("az", STANDARD)

    await m.async_set_override("sleep", "voice_timer_sound", "off", "az")
    await m.async_activate("az", "sleep")
    assert m.read("az", "voice_timer_sound") == "off"
    assert get_hub(hass).devices["az"]["voice"]["timer_sound"] == "off"
    await m.async_activate("az", STANDARD)
    assert m.read("az", "voice_timer_sound") == "default"


async def test_modes_timer_ring_at(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.2.8rc5: „Klingelt auf“ je Modus – setzt Display-Ton und Lautsprecher gemeinsam, Klingelton kommt zurück."""
    from custom_components.hapanel.devices import get_hub
    from custom_components.hapanel.modes import PRESETS, STANDARD, get_manager

    hass.config.language = "en"
    await _setup(hass)
    await _connect_mode(hass, hass_ws_client)
    assert all("voice_timer_ring_at" not in p["overrides"] for p in PRESETS)  # Vorgabe: klingelt auch bei Nicht stören
    hub = get_hub(hass)
    m = get_manager(hass)
    item = next(i for i in m.catalog("az") if i["key"] == "voice_timer_ring_at")
    assert item["options"] == ["none", "display"] and item["standard"] == "display"  # ohne Lautsprecher
    await hub.async_set_voice_config("az", {"speaker": "media_player.bad", "timer_sound": "oxygen", "timer_ring_at": "both"})
    item = next(i for i in m.catalog("az") if i["key"] == "voice_timer_ring_at")
    assert item["options"] == ["none", "display", "speaker", "both"] and item["standard"] == "both"

    await m.async_set_override("sleep", "voice_timer_ring_at", "none", "az")
    await m.async_activate("az", "sleep")
    v = hub.devices["az"]["voice"]
    assert m.read("az", "voice_timer_ring_at") == "none" and v["timer_sound"] == "off" and v["speaker_timer"] == "display"
    await m.async_activate("az", STANDARD)
    v = hub.devices["az"]["voice"]
    assert m.read("az", "voice_timer_ring_at") == "both" and v["timer_sound"] == "oxygen"  # Ton kommt zurück

    await m.async_set_override("dnd", "voice_timer_ring_at", "speaker", "az")
    await m.async_activate("az", "dnd")
    assert m.read("az", "voice_timer_ring_at") == "speaker"
    await m.async_activate("az", STANDARD)
    assert m.read("az", "voice_timer_ring_at") == "both" and hub.devices["az"]["voice"]["timer_sound"] == "oxygen"

    # ab 3.2.8rc6: Klingeldauer und Klingellautstärke je Modus
    keys = {i["key"]: i for i in m.catalog("az")}
    assert keys["voice_timer_ring"]["standard"] == "short" and "until_confirmed" in keys["voice_timer_ring"]["options"]
    assert keys["voice_speaker_ring_volume"]["standard"] == 0 and keys["voice_speaker_ring_volume"]["max"] == 100
    await m.async_set_override("sleep", "voice_speaker_ring_volume", 30, "az")
    await m.async_set_override("sleep", "voice_timer_ring", "30s", "az")
    await m.async_activate("az", "sleep")
    v = hub.devices["az"]["voice"]
    assert v["speaker_ring_volume"] == 30 and v["timer_ring"] == "30s"
    await m.async_activate("az", STANDARD)
    v = hub.devices["az"]["voice"]
    assert v["speaker_ring_volume"] == 0 and v["timer_ring"] == "short"


async def test_modes_new_settings(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.2.9a17: neue Modus-Einstellungen (Abschnittsfelder, Live-Anzeige, Timer-Anwesenheit) setzen und zurückstellen."""
    from custom_components.hapanel.devices import get_hub
    from custom_components.hapanel.modes import GROUP, STANDARD, get_manager

    await _setup(hass)
    await _connect_mode(hass, hass_ws_client)
    m = get_manager(hass)
    assert GROUP["settings_access"] == "system" and GROUP["presence_absent"] == "screen" and "voice_assistant" not in GROUP
    keys = {i["key"] for i in m.catalog("az")}
    assert {"timer_end", "timer_edge", "live_mode"} <= keys
    assert m.read("az", "timer_end") is True and m.read("az", "live_mode") == "bar"
    await m.async_set_override("sleep", "timer_end", False, "az")
    await m.async_set_override("sleep", "live_mode", "badge", "az")
    await m.async_set_override("sleep", "timer_presence", "all", "az")
    await m.async_activate("az", "sleep")
    v = get_hub(hass).devices["az"]["voice"]
    assert v["timer_end"] is False and v["timer_origin_presence"] is True and v["timer_mirror_presence"] is True
    assert m.read("az", "live_mode") == "badge"
    await m.async_activate("az", STANDARD)
    assert m.read("az", "timer_end") is True and m.read("az", "live_mode") == "bar"
    assert m.read("az", "timer_presence") in ("foreign", "never")


async def test_persons_layer(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.2.9a18: Benutzer aus person.*, Ebene unter dem Modus (Standard < Benutzer < Modus), Entität + Aktion."""
    from custom_components.hapanel.devices import get_hub
    from custom_components.hapanel.ha_compat import display_device
    from custom_components.hapanel.modes import GUEST, STANDARD, get_manager

    hass.states.async_set("person.anna", "home", {"friendly_name": "Anna"})
    await _setup(hass)
    await _connect_mode(hass, hass_ws_client)
    m = get_manager(hass)
    assert [p["name"] for p in m.persons] == ["Anna"]
    pid = m.persons[0]["id"]
    assert pid.startswith("p_") and m.person("az") == GUEST
    before = m.read("az", "theme_mode")
    await m.async_set_override(pid, "theme_mode", "dark", "az")
    await m.async_set_override(pid, "touch_sound", False, "az")  # kein P-Schlüssel → wirkt nicht
    await m.async_set_person("az", pid)
    assert m.read("az", "theme_mode") == "dark" and m.person_state("az")["name"] == "Anna"
    # Modus gewinnt über Benutzer; endet der Modus, gilt wieder der Benutzerwert
    await m.async_set_override("sleep", "theme_mode", "light", "az")
    await m.async_activate("az", "sleep")
    assert m.read("az", "theme_mode") == "light"
    await m.async_activate("az", STANDARD)
    assert m.read("az", "theme_mode") == "dark"
    await m.async_set_person("az", GUEST)
    assert m.read("az", "theme_mode") == before
    assert not get_hub(hass).devices["az"]["op_mode"].get("base")
    # Aktion und Anzeige
    await hass.services.async_call("hapanel", "set_person", {"device_id": [display_device(hass, "az").id], "person": "Anna"}, blocking=True)
    assert m.person("az") == pid
    await m.async_set_indicator("az", {"show": "circle", "pos_dash": 4, "tap": "cycle"})
    assert m.indicator("az")["show"] == "circle" and m.payload("az")["indicator"]["pos_dash"] == 4
    assert {x["id"] for x in m.payload("az")["persons"]} == {GUEST, pid}
    # ab 3.3.2a1: je Ort (Dashboard, Schoner, Musikschoner) eigene Werte; Musikschoner ohne Mitte (Cover)
    ind = m.indicator("az")
    assert ind["dash"] is True and ind["pos_music"] == 2 and ind["size_music"] == "s" and ind["tap_music"] == ""
    await m.async_set_indicator("az", {"dash": False, "pos_music": 6, "place_music": "image", "size_music": "l", "tap_saver": "none", "tap_dash": "cycle"})
    ind = m.payload("az")["indicator"]
    assert (ind["dash"], ind["pos_music"], ind["place_music"], ind["size_music"], ind["tap_saver"], ind["tap_dash"]) == (False, 6, "image", "l", "none", "cycle")
    for bad in ({"pos_music": 4}, {"pos_music": 9}, {"tap_music": "x"}, {"place_music": "grid"}):
        with pytest.raises(ValueError):
            await m.async_set_indicator("az", bad)
    await m.async_set_indicator("az", {"tap_dash": ""})
    assert m.indicator("az")["tap_dash"] == ""
    # ab 3.3.2a2: Zeigen als, Zeigt, Auch ohne je Ort; ohne Ortswert gelten die gemeinsamen Werte, das Dashboard spiegelt sie für ältere Apps
    ind = m.indicator("az")
    assert (ind["show_saver"], ind["mode_music"], ind["user_dash"], ind["always_saver"]) == ("circle", True, True, False)
    await m.async_set_indicator("az", {"show_saver": "badge", "mode_dash": False, "always_music": True})
    ind = m.payload("az")["indicator"]
    assert (ind["show_dash"], ind["show_saver"], ind["show_music"], ind["show"]) == ("circle", "badge", "circle", "circle")
    assert (ind["mode_dash"], ind["mode"], ind["mode_saver"], ind["always_music"], ind["always"]) == (False, False, True, True, False)
    await m.async_set_indicator("az", {"show_dash": "badge"})
    assert (m.indicator("az")["show"], m.indicator("az")["show_music"]) == ("badge", "circle")
    with pytest.raises(ValueError):
        await m.async_set_indicator("az", {"show_dash": "off"})
    # ab 3.3.0a3: Standard heißt „Kein Benutzer“; none/guest/Gast gehen weiter, ein eigener Benutzer „Gast“ hat Vorrang
    hass.config.language = "de"
    assert m.person_options()[0] == "Kein Benutzer"
    assert {m.person_by_name(x) for x in ("none", "guest", "Gast", "kein benutzer")} == {GUEST}
    with pytest.raises(ValueError):
        await m.async_save_person({"name": "Kein Benutzer"})
    gid = (await m.async_save_person({"name": "Gast"}))["id"]
    assert m.person_by_name("Gast") == gid and m.person_by_name("none") == GUEST
    await hass.services.async_call("hapanel", "set_person", {"device_id": [display_device(hass, "az").id], "person": "none"}, blocking=True)
    assert m.person("az") == GUEST


async def test_modes_keep_standard_edit(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.3.0a1: Während ein Modus/Benutzer einen Wert setzt, in der Standard-Ansicht geändert → gilt nach dem Modus weiter."""
    from custom_components.hapanel.modes import GUEST, STANDARD, get_manager

    hass.states.async_set("person.anna", "home", {"friendly_name": "Anna"})
    await _setup(hass)
    await _connect_mode(hass, hass_ws_client)
    m = get_manager(hass)
    before = m.read("az", "theme_mode")
    assert before != "dark"
    await m.async_set_override("sleep", "theme_mode", "dark", "az")
    # ohne Änderung: zurück auf den alten Standard
    await m.async_activate("az", "sleep")
    assert m.read("az", "theme_mode") == "dark"
    await m.async_activate("az", STANDARD)
    assert m.read("az", "theme_mode") == before
    # Änderung während des Modus (Zeile in der Standard-Ansicht schreibt direkt) → neuer Standard
    await m.async_activate("az", "sleep")
    await m.write("az", "theme_mode", "light")
    await m.async_activate("az", STANDARD)
    assert m.read("az", "theme_mode") == "light"
    assert not m.hub.devices["az"]["op_mode"].get("applied")
    # gleiches beim Benutzer; Änderung des Werts in der Ebene selbst (override) zählt nicht als Standard-Änderung
    pid = m.persons[0]["id"]
    await m.async_set_override(pid, "theme_mode", "dark", "az")
    await m.async_set_person("az", pid)
    await m.async_set_override(pid, "theme_mode", "auto", "az")
    assert m.read("az", "theme_mode") == "auto"
    await m.async_set_person("az", GUEST)
    assert m.read("az", "theme_mode") == "light"
    # Anzeige: ohne gewählten Modus/Benutzer kein Symbol, außer „always“
    assert m.indicator("az")["always"] is False
    await m.async_set_indicator("az", {"always": True})
    assert m.payload("az")["indicator"]["always"] is True


async def test_person_image(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.3.0a2: Benutzerbild – Standard aus HA, eigenes Bild, nur Symbol; ungültige Werte abgelehnt."""
    from custom_components.hapanel.modes import get_manager

    hass.states.async_set("person.anna", "home", {"friendly_name": "Anna", "entity_picture": "/api/image/serve/ha1/512x512"})
    await _setup(hass)
    await _connect_mode(hass, hass_ws_client)
    m = get_manager(hass)
    p = m.persons[0]
    assert m._picture(p) == "/api/image/serve/ha1/512x512"
    await m.async_save_person({"id": p["id"], "image": "own"})
    assert m._picture(p) == "/api/image/serve/ha1/512x512"  # noch kein eigenes Bild → HA
    await m.async_save_person({"id": p["id"], "image": "own", "image_url": "/api/image/serve/own1/512x512"})
    assert m._picture(p) == "/api/image/serve/own1/512x512"
    assert m.payload("az")["persons"][1]["picture"] == "/api/image/serve/own1/512x512"
    await m.async_save_person({"id": p["id"], "image": "icon"})
    assert m._picture(p) is None
    await m.async_save_person({"id": p["id"], "image": "ha"})
    assert m._picture(p) == "/api/image/serve/ha1/512x512" and p["image_url"] == "/api/image/serve/own1/512x512"
    for bad in ({"image": "x"}, {"image_url": "file:///etc/passwd"}):
        with pytest.raises(ValueError):
            await m.async_save_person({"id": p["id"], **bad})


async def test_modes_schedule(hass: HomeAssistant, hass_ws_client) -> None:
    from custom_components.hapanel.modes import get_manager

    await _setup(hass)
    await _connect_mode(hass, hass_ws_client)
    m = get_manager(hass)
    hass.states.async_set("schedule.night", "off")
    await m.async_save_mode({"id": "sleep", "schedule": "schedule.night", "schedule_displays": ["az"]})
    hass.states.async_set("schedule.night", "on")
    await hass.async_block_till_done()
    assert m.active("az") == "sleep" and m.state("az")["source"] == "schedule"
    hass.states.async_set("schedule.night", "off")
    await hass.async_block_till_done()
    assert m.active("az") == "standard"


async def test_modes_per_display(hass: HomeAssistant) -> None:
    """ab 3.1.5b5: Abweichungen je Display; alte gemeinsame Werte werden verteilt, Kopieren über cards ersetzt sie am Ziel."""
    from custom_components.hapanel import cards
    from custom_components.hapanel.modes import ModeManager

    class Hub:
        def __init__(self) -> None:
            self.devices = {"a": {}, "b": {}}
            self.online: dict = {}
            self.modes = [{"id": "sleep", "name": "Sleep", "overrides": {"brightness": 5}, "per_display": {"b": {"touch_sound": False}},
                           "schedule": None, "schedule_displays": []}]

        def _save(self) -> None:
            pass

    hub = Hub()
    m = ModeManager(hass, hub)
    hub.mode_manager = m
    assert m.overrides("sleep", "a") == {"brightness": 5}
    assert m.overrides("sleep", "b") == {"brightness": 5, "touch_sound": False}  # Migration: nichts geht verloren
    await m.async_set_override("sleep", "brightness", 20, "a")
    assert m.overrides("sleep", "a") == {"brightness": 20} and m.overrides("sleep", "b")["brightness"] == 5
    await m.async_set_override("sleep", "brightness", None, "a")
    assert m.overrides("sleep", "a") == {}  # leer bleibt leer, nicht wieder Vorlage
    hub.devices["c"] = {}
    assert m.overrides("sleep", "c") == {"brightness": 5}  # neues Display: Vorlage
    vals = cards._values(hass, hub, "b", [], ["modes.sleep"])
    assert vals == {"modes": {"sleep": {"brightness": 5, "touch_sound": False}}}
    await cards._apply(hass, hub, "a", vals)
    assert m.overrides("sleep", "a") == {"brightness": 5, "touch_sound": False}


async def test_modes_voice_pause_migration(hass: HomeAssistant) -> None:
    """ab 3.2.4b6: Nicht stören/Schlafen pausieren die Sprache statt sie auszuschalten; eigene Modi bleiben."""
    from custom_components.hapanel.modes import ModeManager, defaults

    class Hub:
        def __init__(self) -> None:
            self.devices = {"a": {}}
            self.online: dict = {}
            self.modes = [
                {"id": "dnd", "name": "DND", "overrides": {"voice_sound": False}, "per_display": {"a": {"voice_sound": False}}, "pd": 2},
                {"id": "sleep", "name": "Sleep", "overrides": {"voice_assistant": False},
                 "per_display": {"a": {"voice_assistant": False, "brightness": 5}}, "pd": 2},
                {"id": "m1", "name": "Own", "overrides": {"voice_assistant": False}, "per_display": {"a": {"voice_assistant": False}}, "pd": 2},
            ]
            self.saved = 0

        def _save(self) -> None:
            self.saved += 1

    hub = Hub()
    m = ModeManager(hass, hub)
    assert m.overrides("dnd", "a") == {"voice_sound": False, "voice_pause": True}
    assert m.overrides("sleep", "a") == {"brightness": 5, "voice_pause": True}
    # ab 3.2.9a17: Sprachassistent an/aus ist keine Modus-Einstellung mehr (bleibt gespeichert, wirkt nicht)
    assert m.overrides("m1", "a") == {}
    assert hub.saved == 1
    m.overrides("dnd", "a")
    assert hub.saved == 1  # nur einmal
    assert all(p["vp"] == 1 for p in defaults("de"))
    assert next(p for p in defaults("de") if p["id"] == "dnd")["overrides"]["voice_pause"] is True


async def test_theme_mode_entity_renamed(hass: HomeAssistant, hass_ws_client) -> None:
    """Alte Auswahl Hell/Dunkel …_modus wird zu …_hell_dunkel, damit die neue Auswahl Modus …_modus heißen kann."""
    from homeassistant.helpers import entity_registry as er
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    reg = er.async_get(hass)
    old = MockConfigEntry(domain="other")
    old.add_to_hass(hass)
    reg.async_get_or_create("select", "hapanel", "az_theme_mode", suggested_object_id="wohnzimmer_display_modus")
    await _setup(hass)
    assert reg.async_get("select.wohnzimmer_display_hell_dunkel") is not None
    assert reg.async_get("select.wohnzimmer_display_modus") is None
    from homeassistant.helpers import issue_registry as ir

    assert ir.async_get(hass).async_get_issue("hapanel", "theme_mode_renamed") is not None


def test_repair_flows_do_not_set_issue_id() -> None:
    """HP-142: HA setzt issue_id selbst; direktes Setzen meldet HA ab 2026.12 (bricht 2027.12)."""
    from custom_components.hapanel import migrate, repairs, setup_flow

    flows = [
        repairs.DashboardFixFlow("dashboard_x", "db-x", "az"),
        repairs.ApprovalFixFlow("pending_x", "az"),
        migrate.MigrateFixFlow("migrate_x", "az"),
        setup_flow.StandaloneFixFlow("setup_shelly_x", "e1"),
    ]
    for flow in flows:
        assert flow._issue.endswith("_x")
        assert "issue_id" not in vars(flow) and "_deprecated_issue_id" not in vars(flow)


def test_sub_back_views_validation():
    """HP-150: Abweichungen je Unterseite – JSON-Text oder Objekt, nur bool-Werte, begrenzt."""
    from custom_components.hapanel import layout

    assert layout.sub_back_views("") == {}
    assert layout.sub_back_views('{"db-x/licht": false, "~temp": true, "db-x/bad": 1}') == {"db-x/licht": False, "~temp": True}
    assert layout.sub_back_views({"db-x/a": True}) == {"db-x/a": True}
    import pytest

    with pytest.raises(ValueError):
        layout.sub_back_views("[1]")
    with pytest.raises(ValueError):
        layout.sub_back_views({f"db/{i}": True for i in range(layout.SUB_BACK_MAX + 1)})
    assert "sub_back_views" in layout.EXTRA


def test_popup_style_validation() -> None:
    """ab 3.1.5rc3 (HP-151): Pop-up-Einstellungen – nur gültige Werte, nur Abweichungen von der Vorgabe."""
    from custom_components.hapanel import layout

    assert layout.popup_style("") == {}
    assert layout.popup_style('{"position": "sheet", "blur": 99, "dim": 50, "color": "#ff00aa", "x": 1}') == {"position": "sheet", "blur": 40, "color": "#ff00aa"}
    assert layout.popup_style({"color": "red", "close_outside": False, "opacity": 5}) == {"close_outside": False, "opacity": 20}
    # ab 3.2.2b3: Standard 60 s; 0 (nie) ist jetzt eine Abweichung und wird gespeichert
    assert layout.POPUP_DEFAULTS["auto_close"] == 60
    assert layout.popup_style({"auto_close": 60}) == {}
    assert layout.popup_style({"auto_close": 0}) == {"auto_close": 0}
    with pytest.raises(ValueError):
        layout.popup_style("[1]")


async def test_install_lost_usb_debugging(hass: HomeAssistant, monkeypatch) -> None:
    """Int#65: Installation scheitert, weil das Display die USB-Debugging-Freigabe vergessen hat → klarer Hinweis."""
    from pathlib import Path

    import pytest
    from homeassistant.exceptions import ServiceValidationError

    from custom_components.hapanel import adb as adb_mod, installer

    await _setup(hass)
    apk = Path(hass.config.path("hapanel"))
    apk.mkdir(parents=True, exist_ok=True)
    (apk / "hapanel.apk").write_bytes(b"APK")

    class Adb:
        async def async_install_apk(self, data, progress=None):
            raise RuntimeError("closed")

    state = {"n": 0}

    async def check(_hass, host, auth_timeout=1.0):
        state["n"] += 1
        return "ok" if state["n"] == 1 else "unauthorized"

    monkeypatch.setattr(adb_mod, "async_check", check)
    monkeypatch.setattr(installer, "_OwnAdb", lambda _hass, _host: Adb())
    with pytest.raises(ServiceValidationError) as err:
        await installer.async_install(hass, "192.0.2.120", None, update_only=True, title="X2i")
    assert err.value.translation_key == "install_adb_unauthorized"
    assert err.value.translation_placeholders == {"display": "X2i", "host": "192.0.2.120"}


async def test_voice_ring_at_saved(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.2.8rc2: „Klingelt auf“ über die Konfigseite setzt Display-Ton und Ziel; Klingelton bleibt erhalten (ab 3.2.8rc5 auch nach „Nirgends“)."""
    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "az", "app_version": "3.4.7rc1"})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    hass.states.async_set("media_player.hp", "idle")
    ws = await hass_ws_client(hass)
    steps = [({"speaker": "media_player.hp", "timer_sound": "oxygen", "timer_mirror_room": False}, None),
             ({"timer_ring_at": "none"}, ("off", "display")), ({"timer_ring_at": "speaker"}, ("oxygen", "speaker")),
             ({"timer_sound": "helium"}, ("helium", "speaker")), ({"timer_ring_at": "both"}, ("helium", "both")),
             ({"timer_ring_at": "display"}, ("helium", "display")),
             ({"timer_ring_at": "speaker", "timer_sound": "argon"}, ("argon", "speaker"))]  # beides in einem Schritt
    for i, (changes, want) in enumerate(steps, 1):
        await ws.send_json({"id": i, "type": "hapanel/config/voice", "device_id": "az", "changes": changes})
        res = await ws.receive_json()
        assert res["success"], res
        v = res["result"]["voice"]
        if want:
            assert (v["timer_sound"], v["speaker_timer"]) == want, changes
        assert "timer_ring_at" not in v and v["timer_mirror_room"] is False
    await ws.send_json({"id": 99, "type": "hapanel/config/voice", "device_id": "az", "changes": {"timer_ring_at": "x"}})
    assert not (await ws.receive_json())["success"]


async def test_adb_auth_timeout_is_unauthorized(hass: HomeAssistant, tmp_path, monkeypatch) -> None:
    """ab 3.2.9a16: Läuft die Zeit nach dem Senden des Schlüssels ab, wartet die Abfrage am Display → unauthorized, nicht unreachable."""
    from adb_shell import adb_device_async
    from adb_shell.exceptions import TcpTimeoutException

    from custom_components.hapanel import adb

    hass.config.config_dir = str(tmp_path)

    class Dev:
        asks = True

        def __init__(self, *a, **kw):
            pass

        async def connect(self, rsa_keys=None, auth_timeout_s=None, auth_callback=None):
            if Dev.asks:
                auth_callback(self)
            raise TcpTimeoutException("Reading from 198.51.100.9:5555 timed out (1.0 seconds)")

        async def close(self):
            pass

    monkeypatch.setattr(adb_device_async, "AdbDeviceTcpAsync", Dev)
    assert await adb.async_check(hass, "198.51.100.9") == "unauthorized"
    Dev.asks = False
    assert await adb.async_check(hass, "198.51.100.9") == "unreachable"


async def test_navigate_and_show_camera_services(hass: HomeAssistant, hass_ws_client) -> None:
    """hapanel.navigate (Int#72) und hapanel.show_camera (Int#73): Ziel Gerät, Weitergabe an die App, Fehler ohne Ziel."""
    import pytest as _pytest
    from homeassistant.exceptions import ServiceValidationError as _SVE
    import voluptuous as _vol

    from custom_components.hapanel.ha_compat import display_device

    await _setup(hass)
    sock, _res = await _connect_mode(hass, hass_ws_client)
    device = display_device(hass, "az")

    async def next_event(kind):
        # nach dem Anmelden kommen erst Sync-Ereignisse (notify_sync, voice_config …)
        for _ in range(30):
            ev = (await sock.receive_json()).get("event") or {}
            if ev.get("type") == kind:
                return ev
        raise AssertionError(kind)

    await hass.services.async_call("hapanel", "navigate", {"device_id": [device.id], "path": "/lovelace/security",
                                                           "return_after": {"seconds": 90}}, blocking=True)
    assert await next_event("navigate") == {"type": "navigate", "path": "/lovelace/security", "return_after": 90}
    await hass.services.async_call("hapanel", "navigate", {"device_id": [device.id], "path": "security"}, blocking=True)
    assert await next_event("navigate") == {"type": "navigate", "path": "security"}
    await hass.services.async_call("hapanel", "show_camera", {"device_id": [device.id], "entity_id": "camera.doorbell",
                                                              "duration": {"seconds": 120}, "tag": "door"}, blocking=True)
    assert await next_event("show_camera") == {"type": "show_camera", "entity_id": "camera.doorbell", "tag": "door", "duration": 120}
    with _pytest.raises(_SVE):
        await hass.services.async_call("hapanel", "navigate", {"path": "x"}, blocking=True)
    with _pytest.raises(_vol.Invalid):
        await hass.services.async_call("hapanel", "show_camera", {"device_id": [device.id], "entity_id": "light.x"}, blocking=True)
