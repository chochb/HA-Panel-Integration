"""Mitgelieferte Blueprints (ab 2.4.7, HP-129)."""

import pytest

pytest.importorskip("homeassistant")


def test_blueprints_install(tmp_path) -> None:
    """Mitgelieferte Blueprints (2.4.7): ablegen, unverändert lassen, eigene Änderungen nicht überschreiben."""
    from homeassistant.components.blueprint.models import Blueprint
    from homeassistant.components.blueprint.schemas import BLUEPRINT_SCHEMA
    from homeassistant.util.yaml import load_yaml

    from custom_components.hapanel import blueprints

    assert blueprints.install(str(tmp_path)) == ["automation/hapanel/ask.yaml", "automation/hapanel/doorbell.yaml",
                                                 "automation/hapanel/timer.yaml", "script/hapanel/notify.yaml"]
    for name in ("ask", "doorbell", "timer"):
        Blueprint(load_yaml(tmp_path / "blueprints" / "automation" / "hapanel" / f"{name}.yaml"),
                  expected_domain="automation", schema=BLUEPRINT_SCHEMA)
    dst = tmp_path / "blueprints" / "script" / "hapanel" / "notify.yaml"
    bp = Blueprint(load_yaml(dst), expected_domain="script", schema=BLUEPRINT_SCHEMA)
    assert {"displays", "card", "live", "entity"} <= set(bp.inputs)
    assert blueprints.install(str(tmp_path)) == []
    # alte, unveränderte Fassung wird ersetzt
    text = dst.read_text()
    old = text.replace("mode: queued", "mode: single").splitlines(keepends=True)[1:]
    dst.write_text(f"{blueprints.MARK}{blueprints._body_hash(''.join(old))}\n" + "".join(old))
    assert blueprints.install(str(tmp_path)) == ["script/hapanel/notify.yaml"] and dst.read_text() == text
    # von Hand geändert: bleibt
    dst.write_text(text + "# eigen\n")
    assert blueprints.install(str(tmp_path)) == [] and dst.read_text().endswith("# eigen\n")



async def _settle() -> None:
    import asyncio

    for _ in range(30):
        await asyncio.sleep(0)


async def _blueprint_env(hass):
    """Blueprints into the test config, fake hapanel.notify recording calls, a script that counts runs."""
    from homeassistant.core import ServiceCall
    from homeassistant.setup import async_setup_component

    from custom_components.hapanel import blueprints

    await hass.async_add_executor_job(blueprints.install, hass.config.config_dir)
    calls: list[dict] = []

    async def _notify(call: ServiceCall) -> None:
        calls.append(dict(call.data))

    hass.services.async_register("hapanel", "notify", _notify)
    assert await async_setup_component(hass, "script", {"script": {"opened": {"sequence": [{"event": "opened_ran"}]}}})
    return calls


async def test_doorbell_blueprint(hass) -> None:
    """Klingel (3.2.0b1): Mitteilung mit Kamera-Pop-up, „Öffnen“ schließt überall und startet das Skript."""
    from homeassistant.setup import async_setup_component
    from pytest_homeassistant_custom_component.common import async_capture_events

    calls = await _blueprint_env(hass)
    hass.states.async_set("binary_sensor.klingel", "off")
    assert await async_setup_component(hass, "automation", {"automation": {"use_blueprint": {
        "path": "hapanel/doorbell.yaml",
        "input": {"doorbell": "binary_sensor.klingel", "camera": "camera.tuer", "displays": {"device_id": ["dev1"]},
                  "open_script": "script.opened", "timeout": 30}}}})
    ran = async_capture_events(hass, "opened_ran")
    hass.states.async_set("binary_sensor.klingel", "on")
    await _settle()   # not async_block_till_done: in the test harness it lets wait_for_trigger time out at once
    assert len(calls) == 1, calls
    data = calls[0]["data"]
    assert data["tag"] == "hapanel_doorbell" and data["popup"] is True and data["card"]["entity"] == "camera.tuer"
    acts = [a["action"] for a in data["actions"]]
    assert len(acts) == 2 and acts[0].startswith("HP_DOOR_OPEN_")
    hass.bus.async_fire("mobile_app_notification_action", {"action": acts[0]})
    await hass.async_block_till_done()
    assert calls[1]["message"] == "clear_notification" and calls[1]["data"]["tag"] == "hapanel_doorbell"
    assert len(ran) == 1


async def test_ask_blueprint(hass) -> None:
    """Frage (3.2.0b1): bis zu 3 Antworten, die gewählte startet ihr Skript, die Frage verschwindet überall."""
    from homeassistant.setup import async_setup_component
    from pytest_homeassistant_custom_component.common import async_capture_events

    calls = await _blueprint_env(hass)
    assert await async_setup_component(hass, "automation", {"automation": {"use_blueprint": {
        "path": "hapanel/ask.yaml",
        "input": {"when": [{"trigger": "event", "event_type": "ask_now"}], "displays": {"device_id": ["dev1"]},
                  "message": "Garage schließen?", "answer_1": "Ja", "script_1": "", "answer_2": "Später",
                  "script_2": "script.opened", "timeout": 30}}}})
    ran = async_capture_events(hass, "opened_ran")
    hass.bus.async_fire("ask_now")
    await _settle()
    data = calls[0]["data"]
    assert calls[0]["message"] == "Garage schließen?" and [a["title"] for a in data["actions"]] == ["Ja", "Später"]
    hass.bus.async_fire("mobile_app_notification_action", {"action": data["actions"][1]["action"]})
    await hass.async_block_till_done()
    assert calls[1]["message"] == "clear_notification" and calls[1]["data"]["tag"] == data["tag"]
    assert len(ran) == 1


async def test_timer_blueprint(hass) -> None:
    """Timer (3.2.7b3): Auslöser startet hapanel.start_timer; Ablauf mit Filter, eigenen Aktionen und Abräumen."""
    from homeassistant.core import ServiceCall
    from homeassistant.setup import async_setup_component
    from pytest_homeassistant_custom_component.common import async_capture_events

    calls = await _blueprint_env(hass)
    starts: list[dict] = []

    async def _start(call: ServiceCall) -> None:
        starts.append(dict(call.data))

    hass.services.async_register("hapanel", "start_timer", _start)
    assert await async_setup_component(hass, "automation", {"automation": {"use_blueprint": {
        "path": "hapanel/timer.yaml",
        "input": {"start_when": [{"trigger": "event", "event_type": "tee_knopf"}], "start_displays": {"device_id": ["dev1"]},
                  "duration": {"minutes": 4}, "timer_name": "Tee",
                  "only_from": ["dev_az"], "source": "local",
                  "finished_actions": [{"event": "rang", "event_data": {"n": "{{ trigger.event.data.timer_name }}"}}],
                  "clear_after": 1, "clear_displays": {"device_id": ["dev_az", "dev_wz"]}}}}})
    hass.bus.async_fire("tee_knopf")
    await hass.async_block_till_done()
    assert len(starts) == 1 and starts[0]["name"] == "Tee" and starts[0]["device_id"] == ["dev1"]
    rang = async_capture_events(hass, "rang")
    hass.bus.async_fire("hapanel_timer_finished", {"device_id": "dev_wz", "source": "local", "timer_name": "x", "tag": "timer_1"})
    hass.bus.async_fire("hapanel_timer_finished", {"device_id": "dev_az", "source": "voice", "timer_name": "x", "tag": "timer_2"})
    await hass.async_block_till_done()
    assert not rang and len(starts) == 1
    hass.bus.async_fire("hapanel_timer_finished", {"device_id": "dev_az", "source": "local", "timer_name": "Tee", "tag": "timer_abc"})
    await hass.async_block_till_done()
    assert [e.data["n"] for e in rang] == ["Tee"]
    assert calls and calls[0]["message"] == "clear_notification" and calls[0]["data"]["tag"] == "timer_abc"


async def test_timer_blueprint_only_finished(hass) -> None:
    """Ohne Auslöser zum Starten: nur der Ablauf-Teil läuft."""
    from homeassistant.setup import async_setup_component
    from pytest_homeassistant_custom_component.common import async_capture_events

    await _blueprint_env(hass)
    assert await async_setup_component(hass, "automation", {"automation": {"use_blueprint": {
        "path": "hapanel/timer.yaml", "input": {"finished_actions": [{"event": "rang"}]}}}})
    rang = async_capture_events(hass, "rang")
    hass.bus.async_fire("hapanel_timer_finished", {"device_id": "d", "source": "voice", "tag": "timer_x"})
    await hass.async_block_till_done()
    assert len(rang) == 1
    assert hass.states.get("automation.use_blueprint") is None or hass.states.get("automation.use_blueprint").state == "on"
