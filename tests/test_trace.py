"""Ablaufprotokoll (ab 2.4.7b8, HP-127): Meldungen der App, Logbuch-Text, Kontext von Dienstaufrufen, Verlauf."""

from __future__ import annotations

from homeassistant.core import Context, HomeAssistant

from custom_components.hapanel import trace
from custom_components.hapanel.logbook import message

from test_integration import _auto_custom, _no_approval, _setup  # noqa: F401


def test_message_texts() -> None:
    assert message({"kind": "screen", "state": "on", "cause": "proximity"}, "de") == "eingeschaltet durch Annäherung"
    assert message({"kind": "thermostat", "state": "set", "cause": "display", "detail": "21 °C"}, "en") == "changed (21 °C) by use on the display"
    assert message({"kind": "saver", "state": "off", "cause": "gesture"}, "fr") == "économiseur d'écran désactivé par geste"


async def test_trace_flow(hass: HomeAssistant, hass_ws_client) -> None:
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "tr", "app_version": "2.54b10"})
    assert (await device.receive_json())["success"]
    st = {"available": True, "enabled": True, "on": False, "brightness": 180, "saver": False}
    await device.send_json({"id": 2, "type": "hapanel/device/state", "device_id": "tr", "screen": st})
    assert (await device.receive_json())["success"]
    await hass.async_block_till_done()
    light = er.async_get(hass).async_get_entity_id("light", "hapanel", "tr_screen")
    assert light

    events = []
    hass.bus.async_listen(trace.EVENT, events.append)

    async def send(i: int, ev: dict) -> dict:
        await device.send_json({"id": i, "type": "hapanel/device/trace", "device_id": "tr", "event": ev})
        while True:
            msg = await device.receive_json()
            if msg.get("id") == i:
                return msg

    # Auslöser am Display
    assert (await send(3, {"kind": "screen", "state": "on", "cause": "proximity", "why": "Annäherung", "t": 1765360000000}))["success"]
    await hass.async_block_till_done()
    assert events[-1].data["entity"] == light and events[-1].data["cause"] == "proximity"
    # ab 3.0.0b3: der folgende Zustand trägt den Kontext der Meldung (Aktivität in HA nennt sie als Ursache)
    await device.send_json({"id": 4, "type": "hapanel/device/state", "device_id": "tr", "screen": {**st, "on": True}})
    while (await device.receive_json()).get("id") != 4:
        pass
    await hass.async_block_till_done()
    assert hass.states.get(light).state == "on" and hass.states.get(light).context.id == events[-1].context.id
    # ab 3.0.0rc6: Logbuch-Name nennt Display und Auslöser (Aktivität „Was ist passiert“), keine eigene Zeile an der Entität
    from homeassistant.components.logbook import LOGBOOK_ENTRY_ENTITY_ID, LOGBOOK_ENTRY_NAME
    from custom_components.hapanel import logbook as lb

    described = {}
    lb.async_describe_events(hass, lambda d, e, fn: described.setdefault(e, fn))
    out = described[trace.EVENT](events[-1])
    assert out[LOGBOOK_ENTRY_NAME].endswith("· proximity") and LOGBOOK_ENTRY_ENTITY_ID not in out
    # Auslöser HA: Kontext des Dienstaufrufs hängt an
    ctx = Context(user_id="u1")
    trace.get(hass).note("tr", "screen", ctx)
    await send(41, {"kind": "screen", "state": "off", "cause": "ha"})
    await hass.async_block_till_done()
    assert events[-1].context.id == ctx.id
    # Unbekanntes wird verworfen
    await send(51, {"kind": "door", "state": "on"})
    await hass.async_block_till_done()
    assert len(events) == 2
    # Verlauf für die Seitenleiste, neueste zuerst
    admin = await hass_ws_client(hass)
    await admin.send_json({"id": 1, "type": "hapanel/config/trace", "device_id": "tr"})
    res = (await admin.receive_json())["result"]
    assert [e["cause"] for e in res] == ["ha", "proximity"]
    assert res[1]["t"] == 1765360000.0
    # fremdes Display
    await device.send_json({"id": 61, "type": "hapanel/device/trace", "device_id": "nope", "event": {"kind": "screen", "state": "on"}})
    while True:
        msg = await device.receive_json()
        if msg.get("id") == 61:
            break
    assert not msg["success"]


async def test_setting_changed_on_display(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.0.0b5: Einstellung am Display geändert (ohne Dienstaufruf) → Verlauf „Bedienung am Display“ + Kontext."""
    from homeassistant.helpers import entity_registry as er

    await _setup(hass)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "ts", "app_version": "3.0b5"})
    assert (await device.receive_json())["success"]

    async def state(i: int, screen: dict) -> None:
        await device.send_json({"id": i, "type": "hapanel/device/state", "device_id": "ts", "screen": screen})
        while (await device.receive_json()).get("id") != i:
            pass
        await hass.async_block_till_done()

    st = {"available": True, "enabled": True, "on": True, "brightness": 180, "saver": False, "min_brightness": 10}
    await state(2, st)
    sw = er.async_get(hass).async_get_entity_id("number", "hapanel", "ts_min_brightness")
    assert sw and float(hass.states.get(sw).state) == 10
    events = []
    hass.bus.async_listen(trace.EVENT, events.append)
    # am Display geändert
    await state(3, {**st, "min_brightness": 25})
    assert float(hass.states.get(sw).state) == 25
    assert len(events) == 1 and events[0].data["kind"] == "setting" and events[0].data["cause"] == "display"
    assert events[0].data["detail"] == "10 → 25" and events[0].data["entity"] == sw
    assert hass.states.get(sw).context.id == events[0].context.id
    assert message(dict(events[0].data), "de") == "Einstellung geändert (10 → 25) durch Bedienung am Display"
    # über HA geschaltet: kein Eintrag (HA kennt den Auslöser selbst)
    # (wie HA es beim Dienstaufruf tut: Kontext an der Entität, die Antwort des Displays folgt gleich)
    ent = next(e for e in hass.data["entity_components"]["number"].entities if e.entity_id == sw)
    ent.async_set_context(Context(user_id="u1"))
    await state(4, {**st, "min_brightness": 40})
    assert float(hass.states.get(sw).state) == 40 and len(events) == 1
    # unverändert (z. B. andere Meldung): kein Eintrag
    await state(5, {**st, "min_brightness": 40, "brightness": 120})
    assert len(events) == 1


async def test_call_service_names_display(hass: HomeAssistant, hass_ws_client) -> None:
    """ab 3.0.0rc4: Aktion vom Display → hapanel_trace (kind action) zuerst, gleicher Kontext wie die Aktion."""
    from homeassistant.components.logbook import LOGBOOK_ENTRY_ENTITY_ID, LOGBOOK_ENTRY_MESSAGE

    await _setup(hass)
    calls = []

    async def handler(call) -> None:
        calls.append(call)

    hass.services.async_register("test", "turn_on", handler)
    device = await hass_ws_client(hass)
    await device.send_json({"id": 1, "type": "hapanel/device/subscribe", "device_id": "tr", "app_version": "3.0rc1"})
    assert (await device.receive_json())["success"]
    events = []
    hass.bus.async_listen(trace.EVENT, events.append)

    async def call(i: int, **kw) -> dict:
        await device.send_json({"id": i, "type": "hapanel/device/call_service", **kw})
        while True:
            msg = await device.receive_json()
            if msg.get("id") == i:
                return msg

    res = await call(2, device_id="tr", domain="test", service="turn_on", target={"entity_id": ["light.a", "light.b"]}, service_data={"brightness": 9})
    assert res["success"], res
    await hass.async_block_till_done()
    assert calls[0].data["brightness"] == 9 and calls[0].data["entity_id"] == ["light.a", "light.b"]
    ev = events[-1]
    assert ev.data["kind"] == "action" and ev.data["target"] == "light.a" and ev.context.id == calls[0].context.id == res["result"]["context"]["id"]
    assert message(dict(ev.data), "de") == "Bedienung am Display"
    # Admin: ohne Benutzer, sonst nennt „Was ist passiert“ den App-Benutzer statt des Displays
    assert calls[0].context.user_id is None
    # Logbuch: Name = Display, keine Entität (die Entität verweist über den Kontext darauf)
    from custom_components.hapanel import logbook as lb

    described = {}
    lb.async_describe_events(hass, lambda d, e, fn: described.setdefault(e, fn))
    out = described[trace.EVENT](ev)
    assert out[LOGBOOK_ENTRY_MESSAGE] and LOGBOOK_ENTRY_ENTITY_ID not in out
    # unbekannte Aktion / fremdes Display
    assert (await call(3, device_id="tr", domain="test", service="nope"))["error"]["code"] == "not_found"
    assert not (await call(4, device_id="xx", domain="test", service="turn_on"))["success"]


async def test_unrestricted_for_display_context(hass: HomeAssistant, hass_admin_user, hass_read_only_user) -> None:
    """ab 3.0.0rc6: Kontext ohne Benutzer nur, wenn HA nichts verbieten würde."""
    from homeassistant.helpers.service import async_register_admin_service
    from custom_components.hapanel.websocket_api import _unrestricted

    async def h(call) -> None:
        return None

    hass.services.async_register("test", "plain", h)
    async_register_admin_service(hass, "test", "admin_only", h)
    user = await hass.auth.async_create_user("Panel", group_ids=["system-users"])
    assert _unrestricted(hass, None, "test", "plain")
    assert _unrestricted(hass, user, "test", "plain")
    assert not _unrestricted(hass, user, "test", "admin_only")
    assert _unrestricted(hass, hass_admin_user, "test", "admin_only")
    assert not _unrestricted(hass, hass_read_only_user, "test", "plain")


async def test_presence_cause_uses_sensor_context(hass: HomeAssistant) -> None:
    """ab 3.0.0rc6: Schoner/Bildschirm durch Anwesenheit trägt den Kontext der Melder-Änderung (Kette in „Was ist passiert“)."""
    events = []
    hass.bus.async_listen(trace.EVENT, events.append)
    t = trace.get(hass)
    sensor_ctx = Context()
    t.note_cause("tr", "presence", sensor_ctx)
    t.add("tr", {"kind": "saver", "state": "off", "cause": "presence"})
    await hass.async_block_till_done()
    assert events[-1].context.id == sensor_ctx.id and "entity_id" not in events[-1].data
    assert t.state_context("tr", "saver") is sensor_ctx
    # andere Ursache: eigener Kontext
    t.add("tr", {"kind": "saver", "state": "on", "cause": "timer"})
    await hass.async_block_till_done()
    assert events[-1].context.id != sensor_ctx.id
