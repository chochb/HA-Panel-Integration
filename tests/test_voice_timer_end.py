"""Ablaufmeldung eines Sprach-Timers (ab 3.2.6b9): Kennung und Tasten."""

from custom_components.hapanel import voice_timer_end as vte


def test_tag_matches_own_automations():
    assert vte.end_tag("01KNAJQQNW88S9Z4MA9CR5RNQS") == "timer_9cr5rnqs"


def test_end_data_buttons_and_options():
    d = vte.end_data("Pizza", "01KNAJQQNW88S9Z4MA9CR5RNQS", "timer_list.kueche", 600, True, "de")
    assert d["tag"] == "timer_9cr5rnqs"
    assert d["timer_name"] == "Pizza" and d["timer_entity"] == "timer_list.kueche"
    acts = d["actions"]
    assert [a["action"] for a in acts] == [vte.ACTION_ADD, vte.ACTION_ADD, vte.ACTION_DONE]
    assert acts[0]["duration"] == 300 and acts[1]["behavior"] == "duration" and acts[1]["duration"] == 600
    assert acts[0]["title"] == "+5 Min" and d["edge_glow"] == vte.ALERT and d["actions_visible"] is True


def test_no_edge_glow_by_default():
    assert "edge_glow" not in vte.end_data("", "abc", "timer_list.x", 0, False)


async def test_timer_button_clears_on_all_displays(hass, monkeypatch):
    """Timer-Taste: sticky/live-Mitteilung verschwindet aktiv – am Display und auf anderen mit gleichem Tag."""
    from custom_components.hapanel import notifications, voice_timer_end
    from custom_components.hapanel.notifications import Notifier

    calls: list = []

    async def fake_action(hass_, hub, dev_id, n, action, duration):
        calls.append((dev_id, action, duration))

    monkeypatch.setattr(voice_timer_end, "async_action", fake_action)
    monkeypatch.setattr(notifications.Notifier, "_save", lambda self: None, raising=False)
    import importlib

    monkeypatch.setattr(importlib.import_module("custom_components.hapanel.devices"), "get_hub", lambda h: None)
    pushed: list = []
    nt = Notifier(hass)
    nt._push = lambda dev_id, payload: pushed.append((dev_id, payload)) or True
    await nt.async_load()
    data = voice_timer_end.end_data("Pizza", "01KNAJQQNW88S9Z4MA9CR5RNQS", None, 600, False, "de")
    await nt.async_send("d1", "x", "Pizza · Abgelaufen", data)
    await nt.async_send("d2", "x", "Pizza · Abgelaufen", data)
    nt.feedback("d1", "action", "timer_9cr5rnqs", voice_timer_end.ACTION_ADD, duration=1500)
    await hass.async_block_till_done()
    assert calls == [("d1", voice_timer_end.ACTION_ADD, 1500)]
    assert not nt.items["d1"] and not nt.items["d2"]
    for d in ("d1", "d2"):
        assert (d, {"type": "notify_clear", "tag": "timer_9cr5rnqs"}) in pushed
    nt.async_unload()
