"""Ablaufmeldung eines Sprach-Timers (ab 3.2.6b9): Kennung und Tasten."""

from custom_components.hapanel import voice_timer_end as vte


def test_tag_matches_own_automations():
    assert vte.end_tag("01KNAJQQNW88S9Z4MA9CR5RNQS") == "timer_9cr5rnqs"


def test_end_data_without_buttons():
    """ab 3.2.7b1: abgelaufen = fertig – nur Anzeige, keine Tasten, nicht sticky."""
    d = vte.end_data("Pizza", "01KNAJQQNW88S9Z4MA9CR5RNQS", "timer_list.kueche", 600, True, "de")
    assert d["tag"] == "timer_9cr5rnqs"
    assert d["timer_name"] == "Pizza" and d["timer_entity"] == "timer_list.kueche" and d["voice_timer"] is True
    assert "actions" not in d and "sticky" not in d and d["timeout"] == 600 and d["edge_glow"] == vte.ALERT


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


def test_end_sound_setting():
    """ab 3.2.7b1: Ton am Display beim Timer-Ende einstellbar."""
    assert vte.end_data("", "abc", "x", 0, False)["sound"] is True
    assert vte.end_data("", "abc", "x", 0, False, sound="off")["sound"] is False
    assert vte.end_data("", "abc", "x", 0, False, sound="alarm")["sound"] == "alarm"
    assert vte.end_data("", "abc", "x", 0, False, sound="chime")["sound"] == "chime"
    assert vte.end_data("", "abc", "x", 0, False, sound="kaputt")["sound"] is True


def test_running_tag():
    assert vte.running_timer_id("voice_timer:abc123") == "abc123"
    assert vte.running_timer_id("voice_timer:") is None
    assert vte.running_timer_id("timer_abc") is None


class _FakeTimer:
    def __init__(self, left):
        self.seconds_left = left


class _FakeManager:
    def __init__(self):
        self.timers = {"t1": _FakeTimer(200)}
        self.calls: list = []

    def add_time(self, timer_id, seconds):
        self.calls.append(("add", timer_id, seconds))

    def cancel_timer(self, timer_id):
        self.calls.append(("cancel", timer_id))


async def test_running_timer_buttons(hass, monkeypatch):
    """ab 3.2.7b1: Tasten im laufenden Timer ändern den HA-Timer direkt (kein neuer Timer)."""
    from homeassistant.components.intent.const import TIMER_DATA

    from custom_components.hapanel.notifications import Notifier

    import importlib

    mgr = _FakeManager()
    hass.data[TIMER_DATA] = mgr
    monkeypatch.setattr(importlib.import_module("custom_components.hapanel.devices"), "get_hub", lambda h: None)
    events: list = []
    hass.bus.async_listen("mobile_app_notification_action", lambda e: events.append(e.data))
    nt = Notifier(hass)
    nt.feedback("d1", "action", "voice_timer:t1", vte.ACTION_ADD, duration=300)
    nt.feedback("d1", "action", "voice_timer:t1", vte.ACTION_SET, duration=600)
    nt.feedback("d1", "action", "voice_timer:t1", vte.ACTION_CANCEL)
    nt.feedback("d1", "action", "voice_timer:gone", vte.ACTION_ADD, duration=300)
    await hass.async_block_till_done()
    assert mgr.calls == [("add", "t1", 300), ("add", "t1", 400), ("cancel", "t1")]
    assert len(events) == 4 and events[0]["tag"] == "voice_timer:t1"


async def test_end_dismiss_clears_everywhere(hass, monkeypatch):
    """ab 3.2.7b1: Wegwischen/Antippen der Ablaufmeldung bestätigt sie auf allen Displays, Ereignis einmal."""
    from custom_components.hapanel import notifications
    from custom_components.hapanel.notifications import Notifier

    monkeypatch.setattr(notifications.Notifier, "_save", lambda self: None, raising=False)
    pushed: list = []
    events: list = []
    hass.bus.async_listen("mobile_app_notification_cleared", lambda e: events.append(e.data))
    nt = Notifier(hass)
    nt._push = lambda dev_id, payload: pushed.append((dev_id, payload)) or True
    await nt.async_load()
    data = vte.end_data("Pizza", "01KNAJQQNW88S9Z4MA9CR5RNQS", None, 600, False, "de")
    await nt.async_send("d1", "x", "Pizza · Abgelaufen", data)
    await nt.async_send("d2", "x", "Pizza · Abgelaufen", data)
    nt.feedback("d2", "dismiss", "timer_9cr5rnqs")
    await hass.async_block_till_done()
    assert not nt.items["d1"] and not nt.items["d2"]
    assert ("d1", {"type": "notify_clear", "tag": "timer_9cr5rnqs"}) in pushed
    assert len(events) == 1 and events[0]["tag"] == "timer_9cr5rnqs"
    nt.async_unload()


def test_end_ringing():
    assert vte.end_data("", "abc", "x", 0, False)["sound_repeat"] == 3
    assert vte.end_data("", "abc", "x", 0, False, ring="until_confirmed")["sound_repeat"] == 200
    d = vte.end_data("", "abc", "x", 0, False, sound="voice_pe", ring="2m")
    assert d["sound"] == "voice_pe" and d["sound_ring_s"] == 120 and d["sound_repeat"] == 40
    assert "sound_ring_s" not in vte.end_data("", "abc", "x", 0, False)
    d = vte.end_data("", "abc", "x", 0, False, sound="custom", sound_url="/local/k.mp3")
    assert d["sound"] == "custom" and d["sound_url"] == "/local/k.mp3"
    assert vte.end_data("", "abc", "x", 0, False, sound="custom", sound_url="ftp://x")["sound"] is True


async def test_running_timer_via_timer_list(hass, monkeypatch):
    """ab 3.2.7b1: führt die timer_list des Displays den Timer, gehen die Tasten dorthin (andere Geräte ziehen nach)."""
    from homeassistant.core import SupportsResponse

    calls: list = []

    async def get_timers(call):
        return {"timers": [{"timer_id": "t9", "name": "Tee", "remaining": "0:03:20"}]}

    async def rec(call):
        calls.append((call.service, dict(call.data)))

    hass.services.async_register("timer_list", "get_timers", get_timers, supports_response=SupportsResponse.ONLY)
    for svc in ("add_time", "subtract_time", "cancel_timer"):
        hass.services.async_register("timer_list", svc, rec)
    monkeypatch.setattr(vte, "timer_entities", lambda h, d, dev: ["timer_list.kueche"])

    assert await vte.async_running_action(hass, None, "d1", "t9", vte.ACTION_ADD, 300)
    assert await vte.async_running_action(hass, None, "d1", "t9", vte.ACTION_SET, 60)
    assert await vte.async_running_action(hass, None, "d1", "t9", vte.ACTION_CANCEL, None)
    assert [c[0] for c in calls] == ["add_time", "subtract_time", "cancel_timer"]
    assert calls[0][1]["duration"] == {"seconds": 300} and calls[1][1]["duration"] == {"seconds": 140}
    assert calls[2][1]["timer_id"] == "t9"


async def test_running_timer_pause_resume_timer_list(hass, monkeypatch):
    """ab 3.2.8b5: Pause/Fortsetzen im laufenden Timer → pause_timer/unpause_timer an der timer_list."""
    from homeassistant.core import SupportsResponse

    calls: list = []

    async def get_timers(call):
        return {"timers": [{"timer_id": "t9", "name": "Tee", "remaining": "0:03:20"}]}

    async def rec(call):
        calls.append((call.service, dict(call.data)))

    hass.services.async_register("timer_list", "get_timers", get_timers, supports_response=SupportsResponse.ONLY)
    for svc in ("pause_timer", "unpause_timer"):
        hass.services.async_register("timer_list", svc, rec)
    monkeypatch.setattr(vte, "timer_entities", lambda h, d, dev: ["timer_list.kueche"])

    assert await vte.async_running_action(hass, None, "d1", "t9", vte.ACTION_PAUSE, None)
    assert await vte.async_running_action(hass, None, "d1", "t9", vte.ACTION_RESUME, None)
    assert calls == [("pause_timer", {"entity_id": "timer_list.kueche", "timer_id": "t9"}),
                     ("unpause_timer", {"entity_id": "timer_list.kueche", "timer_id": "t9"})]
    assert vte.ACTION_PAUSE in vte.RUNNING_ACTIONS and vte.ACTION_RESUME in vte.RUNNING_ACTIONS


class _AsyncManager:
    """TimerManager ab HA 2026.12: nur async_*-Methoden, add_time mit timedelta."""

    def __init__(self):
        self.timers = {"t1": _FakeTimer(200)}
        self.calls: list = []

    async def async_add_time(self, timer_id, duration):
        self.calls.append(("add", timer_id, int(duration.total_seconds())))

    async def async_cancel_timer(self, timer_id):
        self.calls.append(("cancel", timer_id))

    async def async_pause_timer(self, timer_id):
        self.calls.append(("pause", timer_id))

    async def async_unpause_timer(self, timer_id):
        self.calls.append(("unpause", timer_id))


async def test_running_timer_manager_variants(hass, monkeypatch):
    """Ohne timer_list: Assist-Timer direkt, alte (synchron) und neue (async, ab 2026.12) TimerManager-API."""
    from homeassistant.components.intent.const import TIMER_DATA

    monkeypatch.setattr(vte, "timer_entities", lambda h, d, dev: [])
    mgr = _AsyncManager()
    hass.data[TIMER_DATA] = mgr
    for action, dur in ((vte.ACTION_ADD, 300), (vte.ACTION_SET, 60), (vte.ACTION_PAUSE, None),
                        (vte.ACTION_RESUME, None), (vte.ACTION_CANCEL, None)):
        assert await vte.async_running_action(hass, None, "d1", "t1", action, dur)
    assert mgr.calls == [("add", "t1", 300), ("add", "t1", -140), ("pause", "t1"), ("unpause", "t1"), ("cancel", "t1")]

    class _Old(_FakeManager):
        def pause_timer(self, timer_id):
            self.calls.append(("pause", timer_id))

    old = _Old()
    hass.data[TIMER_DATA] = old
    assert await vte.async_running_action(hass, None, "d1", "t1", vte.ACTION_PAUSE, None)
    assert await vte.async_running_action(hass, None, "d1", "t1", vte.ACTION_ADD, 120)
    assert old.calls == [("pause", "t1"), ("add", "t1", 120)]


async def test_acknowledge_by_voice_stops_speaker_and_fires_once(hass, monkeypatch):
    """ab 3.2.8rc2: „Stopp“ am Display (source voice) → überall weg, Lautsprecher still, Ereignis einmal."""
    from custom_components.hapanel import notifications, speaker
    from custom_components.hapanel.notifications import Notifier

    monkeypatch.setattr(notifications.Notifier, "_save", lambda self: None, raising=False)
    cancelled: list = []
    monkeypatch.setattr(speaker, "cancel_ring", lambda h, tag: cancelled.append(tag))
    pushed: list = []
    acks: list = []
    hass.bus.async_listen(vte.EVENT_ACKNOWLEDGED, lambda e: acks.append(e.data))
    nt = Notifier(hass)
    nt._push = lambda dev_id, payload: pushed.append((dev_id, payload)) or True
    await nt.async_load()
    data = vte.end_data("Pizza", "01KNAJQQNW88S9Z4MA9CR5RNQS", None, 600, False, "de", ring="until_confirmed")
    await nt.async_send("d1", "x", "Pizza · Abgelaufen", data)
    await nt.async_send("d2", "x", "Pizza · Abgelaufen", data)
    nt.feedback("d1", "dismiss", "timer_9cr5rnqs", source="voice")
    nt.feedback("d2", "dismiss", "timer_9cr5rnqs")
    await hass.async_block_till_done()
    assert not nt.items["d1"] and not nt.items["d2"]
    assert "timer_9cr5rnqs" in cancelled
    assert len(acks) == 1 and acks[0]["source"] == "voice" and acks[0]["tag"] == "timer_9cr5rnqs"
    nt.async_unload()
