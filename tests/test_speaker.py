"""Sprachantworten, Ansagen und Timer-Ende auf einem Lautsprecher (ab 3.2.8b8)."""

from homeassistant.core import ServiceCall

from custom_components.hapanel import assist_satellite, speaker


def _dev(**voice):
    return {"voice": voice}


def test_config_defaults_and_validation():
    cfg = assist_satellite.config(_dev())
    assert cfg["speaker"] == "" and cfg["speaker_voice"] == "display" and cfg["speaker_timer"] == "display"
    assert cfg["speaker_timer_kind"] == "tone" and cfg["speaker_chime"] == "player"
    assert assist_satellite.config(_dev(speaker_chime="off"))["speaker_chime"] == "off"
    assert assist_satellite.config(_dev(speaker_chime="x"))["speaker_chime"] == "player"
    cfg = assist_satellite.config(_dev(speaker="light.x", speaker_voice="loud", speaker_timer="both", speaker_timer_kind="x"))
    assert cfg["speaker"] == "" and cfg["speaker_voice"] == "display" and cfg["speaker_timer"] == "both"
    assert cfg["speaker_timer_kind"] == "tone"


def test_targets_need_a_speaker():
    assert speaker.voice_target(_dev(speaker_voice="speaker")) == "display"
    assert speaker.voice_target(_dev(speaker="media_player.bad", speaker_voice="speaker")) == "speaker"
    assert speaker.timer_target(_dev(speaker="media_player.bad", speaker_timer="both")) == "both"


def test_suggestion_from_music_screensaver():
    assert speaker.suggestion({"saver": {"media": ["sensor.x", "media_player.wc"]}}) == "media_player.wc"
    assert speaker.suggestion({}) == ""


def test_timer_text_languages(hass):
    hass.config.language = "de"
    assert speaker.timer_text(hass, "Pizza") == "Der Timer Pizza ist abgelaufen."
    assert speaker.timer_text(hass, "") == "Der Timer ist abgelaufen."
    hass.config.language = "xx"
    assert speaker.timer_text(hass, "") == "Your timer is done."


def test_timer_text_with_room(hass):
    """Ab 3.2.8rc3: Raum im Satz statt davor; Deutsch mit passender Präposition, sonst neutral."""
    hass.config.language = "de"
    assert speaker.timer_text(hass, "Pizza", "Badezimmer") == "Der Timer Pizza im Badezimmer ist abgelaufen."
    assert speaker.timer_text(hass, "Pizza", "Küche") == "Der Timer Pizza in der Küche ist abgelaufen."
    assert speaker.timer_text(hass, "", "Bad") == "Der Timer im Bad ist abgelaufen."
    assert speaker.timer_text(hass, "", "Waschküche") == "Der Timer in der Waschküche ist abgelaufen."
    assert speaker.timer_text(hass, "Tee", "Terrasse") == "Der Timer Tee auf der Terrasse ist abgelaufen."
    assert speaker.timer_text(hass, "Tee", "Emma") == "Der Timer Tee im Raum Emma ist abgelaufen."
    hass.config.language = "en"
    assert speaker.timer_text(hass, "Pizza", "Kitchen") == "The Pizza timer in the Kitchen is done."
    assert speaker.timer_text(hass, "", "Emma's room") == "The timer in Emma's room is done."
    hass.config.language = "fr"
    assert speaker.timer_text(hass, "", "Cuisine") == "Le minuteur de la pièce Cuisine est terminé."
    hass.config.language = "pl"
    assert "w pomieszczeniu Kuchnia" in speaker.timer_text(hass, "Pizza", "Kuchnia")


async def test_display_rings_only_without_reachable_speaker(hass):
    dev = _dev(speaker="media_player.bad", speaker_timer="speaker")
    assert speaker.display_rings(hass, dev)  # Lautsprecher fehlt
    hass.states.async_set("media_player.bad", "idle")
    assert not speaker.display_rings(hass, dev)
    hass.states.async_set("media_player.bad", "unavailable")
    assert speaker.display_rings(hass, dev)
    hass.states.async_set("media_player.bad", "idle")
    assert speaker.display_rings(hass, _dev(speaker="media_player.bad", speaker_timer="both"))


async def test_play_as_announcement_with_absolute_url(hass, monkeypatch):
    from homeassistant.components.media_player import MediaPlayerEntityFeature

    hass.config.internal_url = "http://ha.local:8123"
    hass.states.async_set("media_player.bad", "idle", {"supported_features": int(MediaPlayerEntityFeature.MEDIA_ANNOUNCE)})
    calls: list[ServiceCall] = []

    async def play(call: ServiceCall) -> None:
        calls.append(call)
        hass.states.async_set("media_player.bad", "playing", {"supported_features": int(MediaPlayerEntityFeature.MEDIA_ANNOUNCE)})
        hass.loop.call_later(0.05, lambda: hass.states.async_set("media_player.bad", "idle"))

    hass.services.async_register("media_player", "play_media", play)
    await speaker.async_play(hass, "media_player.bad", ["/api/tts_proxy/abc.mp3"], "Hallo")
    assert len(calls) == 1
    data = calls[0].data
    assert data["announce"] is True and data["media_content_id"].startswith("http://ha.local:8123/api/tts_proxy/abc.mp3")


async def test_play_unavailable_raises(hass):
    import pytest
    from homeassistant.exceptions import HomeAssistantError

    hass.states.async_set("media_player.bad", "unavailable")
    with pytest.raises(HomeAssistantError):
        await speaker.async_play(hass, "media_player.bad", ["/x.mp3"])


async def test_timer_end_tone_on_speaker(hass, monkeypatch):
    hass.states.async_set("media_player.bad", "idle")
    rung: list = []

    async def fake_ring(hass_, entity_id, url, length, tag, chime="off", volume=0):
        rung.append((entity_id, url, tag))
        return "done"

    monkeypatch.setattr(speaker, "async_ring", fake_ring)

    class Hub:
        devices = {"d1": _dev(speaker="media_player.bad", speaker_timer="speaker", speaker_timer_kind="tone")}

    assert await speaker.async_timer_end(hass, Hub(), "d1", "Pizza", "timer_abc") == "done"
    # Systemton am Display → Gong am Lautsprecher, 3× kurz
    assert rung == [("media_player.bad", "/api/hapanel/ring/gong/3.mp3", "timer_abc")]
    Hub.devices["d1"]["voice"].update(timer_sound="oxygen", timer_ring="1m")
    await speaker.async_timer_end(hass, Hub(), "d1", "Pizza", "timer_abc")
    assert rung[-1][1] == "/api/hapanel/ring/oxygen/19.mp3"
    Hub.devices["d1"]["voice"]["speaker_timer"] = "display"
    assert not await speaker.async_timer_end(hass, Hub(), "d1", "Pizza")


async def test_ring_stopped_at_speaker(hass, monkeypatch):
    """Siri „Stopp“ am HomePod: Player wechselt vor dem Ende auf paused → stopped."""
    import asyncio

    monkeypatch.setattr(speaker, "GRACE", 0.05)
    hass.config.internal_url = "http://ha.local:8123"
    hass.states.async_set("media_player.hp", "idle")

    async def play(call: ServiceCall) -> None:
        hass.states.async_set("media_player.hp", "playing")
        hass.loop.call_later(0.2, lambda: hass.states.async_set("media_player.hp", "paused"))

    hass.services.async_register("media_player", "play_media", play)
    assert await speaker.async_ring(hass, "media_player.hp", "http://h/x.mp3", 10.0, "timer_x") == "stopped"
    assert not speaker.ringing(hass, "timer_x")


async def test_ring_cancelled_elsewhere_stops_player(hass, monkeypatch):
    import asyncio

    hass.config.internal_url = "http://ha.local:8123"
    hass.states.async_set("media_player.hp", "idle")
    stops: list = []

    async def play(call: ServiceCall) -> None:
        hass.states.async_set("media_player.hp", "playing")

    async def stop(call: ServiceCall) -> None:
        stops.append(call.data["entity_id"])

    hass.services.async_register("media_player", "play_media", play)
    hass.services.async_register("media_player", "media_stop", stop)
    task = hass.async_create_task(speaker.async_ring(hass, "media_player.hp", "http://h/x.mp3", 10.0, "timer_y"))
    await asyncio.sleep(0.1)
    assert speaker.ringing(hass, "timer_y")
    speaker.cancel_ring(hass, "timer_y")
    assert await task == "cancelled"
    await hass.async_block_till_done()
    assert stops == ["media_player.hp"]


async def test_wait_ends_by_duration_when_player_stays_playing(hass):
    """Player bleibt auf „playing“: Ende nach media_duration statt nach 5 Minuten."""
    import asyncio
    import time

    hass.states.async_set("media_player.x", "idle")

    async def flip():
        await asyncio.sleep(0.05)
        hass.states.async_set("media_player.x", "playing", {"media_duration": 0.3})

    hass.async_create_task(flip())
    t = time.monotonic()
    await speaker._wait_done(hass, "media_player.x", False, 2.0)
    assert time.monotonic() - t < 4


async def test_ma_ring_in_queue_stoppable_and_resumes(hass, monkeypatch):
    """Ab 3.2.8rc3: Music Assistant klingelt in der Warteschlange (keine Ansage – deren Sperre blockiert Stopp/Siri);
    Bestätigen hält an und startet die vorher laufende Musik wieder."""
    import asyncio

    _ma_player(hass)
    hass.services.async_register("music_assistant", "play_announcement", lambda call: None)
    hass.states.async_set("media_player.ma", "playing", {"media_content_id": "library://radio/7", "supported_features": 0})
    plays: list = []
    stops: list = []

    async def play(call: ServiceCall) -> None:
        plays.append(dict(call.data))
        hass.states.async_set("media_player.ma", "playing", {"media_content_id": call.data["media_content_id"]})

    async def stop(call: ServiceCall) -> None:
        stops.append(call.data["entity_id"])
        hass.states.async_set("media_player.ma", "idle")

    hass.services.async_register("media_player", "play_media", play)
    hass.services.async_register("media_player", "media_stop", stop)
    task = hass.async_create_task(speaker.async_ring(hass, "media_player.ma", "http://h/x.mp3", 30.0, "timer_m"))
    await asyncio.sleep(0.1)
    assert plays[0]["enqueue"] == "play" and "announce" not in plays[0]
    speaker.cancel_ring(hass, "timer_m")
    assert await task == "cancelled"
    await asyncio.sleep(1.2)
    await hass.async_block_till_done()
    assert stops == ["media_player.ma"]
    assert plays[-1]["media_content_id"] == "library://radio/7" and plays[-1]["enqueue"] == "play"


async def test_ma_ring_siri_stop_detected(hass, monkeypatch):
    """HomePod/Apple TV per Siri angehalten → MA meldet paused → stopped (überall bestätigt)."""
    _ma_player(hass)
    hass.services.async_register("music_assistant", "play_announcement", lambda call: None)
    monkeypatch.setattr(speaker, "GRACE_MA", 0.05)

    async def play(call: ServiceCall) -> None:
        hass.states.async_set("media_player.ma", "playing")
        hass.loop.call_later(0.2, lambda: hass.states.async_set("media_player.ma", "paused"))

    hass.services.async_register("media_player", "play_media", play)
    assert await speaker.async_ring(hass, "media_player.ma", "http://h/x.mp3", 10.0, "timer_s") == "stopped"


def _ma_player(hass, entity_id="media_player.ma"):
    hass.config.internal_url = "http://ha.local:8123"
    from homeassistant.helpers import entity_registry as er

    er.async_get(hass).async_get_or_create("media_player", "music_assistant", "ma1", suggested_object_id="ma")
    hass.states.async_set(entity_id, "idle", {"supported_features": 0})


async def test_ma_chime_off_uses_play_announcement(hass):
    """Ab 3.2.8b9: Ankündigungston aus → music_assistant.play_announcement ohne Vorab-Gong; Dienst kehrt erst nach der
    Ansage zurück, das Warten läuft trotzdem nicht doppelt."""
    hass.config.internal_url = "http://ha.local:8123"
    _ma_player(hass)
    calls: list[ServiceCall] = []

    async def announce(call: ServiceCall) -> None:
        calls.append(call)
        hass.states.async_set("media_player.ma", "playing")
        await __import__("asyncio").sleep(0.05)
        hass.states.async_set("media_player.ma", "idle")

    hass.services.async_register("music_assistant", "play_announcement", announce)
    assert speaker.is_music_assistant(hass, "media_player.ma")
    import time

    t0 = time.monotonic()
    await speaker.async_play(hass, "media_player.ma", ["/api/tts_proxy/abc.mp3"], "Hallo", chime="off")
    assert time.monotonic() - t0 < 2
    assert len(calls) == 1
    assert calls[0].data["use_pre_announce"] is False
    assert calls[0].data["url"].startswith("http://ha.local:8123/api/tts_proxy/abc.mp3")


async def test_ma_failure_falls_back_to_play_media(hass):
    from homeassistant.exceptions import HomeAssistantError

    _ma_player(hass)
    media: list[ServiceCall] = []

    async def announce(call: ServiceCall) -> None:
        raise HomeAssistantError("nope")

    async def play(call: ServiceCall) -> None:
        media.append(call)
        hass.states.async_set("media_player.ma", "playing")
        hass.loop.call_later(0.05, lambda: hass.states.async_set("media_player.ma", "idle"))

    hass.services.async_register("music_assistant", "play_announcement", announce)
    hass.services.async_register("media_player", "play_media", play)
    await speaker.async_play(hass, "media_player.ma", ["/api/tts_proxy/x.mp3"], chime="on")
    assert len(media) == 1


async def test_chime_player_keeps_play_media(hass):
    _ma_player(hass)
    ma: list = []
    media: list = []

    async def announce(call: ServiceCall) -> None:
        ma.append(call)

    async def play(call: ServiceCall) -> None:
        media.append(call)
        hass.states.async_set("media_player.ma", "playing")
        hass.loop.call_later(0.05, lambda: hass.states.async_set("media_player.ma", "idle"))

    hass.services.async_register("music_assistant", "play_announcement", announce)
    hass.services.async_register("media_player", "play_media", play)
    await speaker.async_play(hass, "media_player.ma", ["/api/tts_proxy/x.mp3"])
    assert not ma and len(media) == 1
    assert not speaker.is_music_assistant(hass, "media_player.other")


def test_chime_for_announcements_only():
    """Ab 3.2.8rc1: „announce“ = Gong bei Ansagen/Timer-Ende, Sprachantworten ohne."""
    assert speaker.chime_for("announce", True) == "on"
    assert speaker.chime_for("announce", False) == "off"
    assert speaker.chime_for("player", False) == "player"
    assert speaker.chime_for("off", True) == "off"
    assert assist_satellite.config(_dev(speaker_chime="announce"))["speaker_chime"] == "announce"



def test_timer_chime_own_row():
    """Ab 3.2.8rc1: Gong vor Timer-Ende eigene Zeile, „follow“ = wie Ankündigungston bei einer Ansage."""
    # ab 3.2.8rc2: kein Vorab-Gong vor dem Klingelton; reine Ansage folgt dem Ankündigungston
    assert speaker.timer_chime({}) == "off"
    assert speaker.timer_chime(_dev(speaker_chime="announce", speaker_timer_chime="on")) == "off"
    assert speaker.timer_chime(_dev(speaker_timer_kind="tts")) == "player"
    assert speaker.timer_chime(_dev(speaker_timer_kind="tts", speaker_chime="announce")) == "on"
    assert speaker.timer_chime(_dev(speaker_timer_kind="tts", speaker_chime="off")) == "off"
    assert assist_satellite.config(_dev(speaker_timer_chime="x"))["speaker_timer_chime"] == "follow"

async def test_is_announcing_reads_satellite_of_display(hass):
    from unittest.mock import MagicMock

    from homeassistant.components.assist_satellite.const import DATA_COMPONENT
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.hapanel.const import DOMAIN

    assert not speaker.is_announcing(hass, "d1", {})  # ohne assist_satellite
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(config_entry_id=entry.entry_id, identifiers={(DOMAIN, "d1")})
    sat = er.async_get(hass).async_get_or_create("assist_satellite", DOMAIN, "d1_sat", device_id=device.id)
    ent = MagicMock(_is_announcing=False)
    component = MagicMock()
    component.get_entity = lambda eid: ent if eid == sat.entity_id else None
    hass.data[DATA_COMPONENT] = component
    assert not speaker.is_announcing(hass, "d1", {})
    ent._is_announcing = True
    assert speaker.is_announcing(hass, "d1", {})
    assert not speaker.is_announcing(hass, "d2", {})


async def test_timer_end_announce_over_ring_and_room(hass, monkeypatch):
    """ab 3.2.8rc2: Ansage an → ein gemischter Stream (Klingeln, Ansage darüber); Raum davor bei fremden Timern;
    Mischen nicht möglich → wie bisher Ansage, dann Klingeln."""
    hass.states.async_set("media_player.hp", "idle")
    rung: list = []
    said: list = []

    async def fake_ring(hass_, entity_id, url, length, tag, chime="off", volume=0):
        rung.append((url, round(length, 1), chime))
        return "done"

    async def fake_mixed(hass_, dev_id, entity_id, message, tone, ring):
        said.append(message)
        return ("/api/hapanel/ring_mix/abc.mp3", 9.5)

    monkeypatch.setattr(speaker, "async_ring", fake_ring)
    monkeypatch.setattr(speaker, "_mixed_ring", fake_mixed)

    class Hub:
        devices = {"d1": _dev(speaker="media_player.hp", speaker_timer="speaker", speaker_timer_kind="both",
                              timer_sound="oxygen")}

    assert await speaker.async_timer_end(hass, Hub(), "d1", "Pizza", "timer_a") == "done"
    assert rung == [("/api/hapanel/ring_mix/abc.mp3", 9.5, "off")]
    # Klingelton ohne Namensansage, aber Timer eines anderen Displays mit „Raum ansagen“ → gemischt mit Raum
    Hub.devices["d1"]["voice"]["speaker_timer_kind"] = "tone"
    await speaker.async_timer_end(hass, Hub(), "d1", "Pizza", "timer_b", room="Küche")
    assert said[-1] == "Der Timer Pizza ist abgelaufen." or said[-1].endswith("in the Küche is done.") \
        or said[-1] == "Der Timer Pizza in der Küche ist abgelaufen."
    assert "Küche" in said[-1] and len(rung) == 2

    async def no_mix(*_a):
        return None

    played: list = []

    async def fake_play(hass_, entity_id, urls, *a, **k):
        played.append(urls)

    async def fake_url(*_a):
        return "/api/tts_proxy/x.mp3"

    monkeypatch.setattr(speaker, "_mixed_ring", no_mix)
    monkeypatch.setattr(speaker, "async_play", fake_play)
    monkeypatch.setattr(speaker, "_tts_message_url", fake_url)
    Hub.devices["d1"]["voice"]["speaker_timer_kind"] = "both"
    await speaker.async_timer_end(hass, Hub(), "d1", "Pizza", "timer_c")
    assert played == [["/api/tts_proxy/x.mp3"]] and rung[-1][0] == "/api/hapanel/ring/oxygen/3.mp3"


async def test_ring_volume_set_and_restored_after_cancel_and_music_resumes(hass):
    """Ab 3.2.8rc3: Klingellautstärke – Player solange auf den Wert, danach zurück; vor dem Fortsetzen der Musik."""
    import asyncio

    _ma_player(hass)
    hass.services.async_register("music_assistant", "play_announcement", lambda call: None)
    attrs = {"media_content_id": "library://radio/7", "supported_features": 4, "volume_level": 0.22}
    hass.states.async_set("media_player.ma", "playing", attrs)
    log: list = []

    async def play(call: ServiceCall) -> None:
        log.append(("play", call.data["media_content_id"]))
        hass.states.async_set("media_player.ma", "playing", {**attrs, "media_content_id": call.data["media_content_id"]})

    async def stop(call: ServiceCall) -> None:
        log.append(("stop",))
        hass.states.async_set("media_player.ma", "idle", attrs)

    async def volume(call: ServiceCall) -> None:
        log.append(("vol", call.data["volume_level"]))

    hass.services.async_register("media_player", "play_media", play)
    hass.services.async_register("media_player", "media_stop", stop)
    hass.services.async_register("media_player", "volume_set", volume)
    task = hass.async_create_task(speaker.async_ring(hass, "media_player.ma", "http://h/x.mp3", 30.0, "timer_v", "off", 70))
    await asyncio.sleep(0.1)
    assert log[0] == ("vol", 0.7) and log[1][0] == "play"
    speaker.cancel_ring(hass, "timer_v")
    assert await task == "cancelled"
    await asyncio.sleep(1.2)
    await hass.async_block_till_done()
    vols = [x for x in log if x[0] == "vol"]
    assert vols == [("vol", 0.7), ("vol", 0.22)]
    assert log.index(("vol", 0.22)) < log.index(("play", "library://radio/7"))
    assert not hass.data.get(speaker.DATA_VOLUME)


async def test_ring_volume_restored_after_siri_stop_and_two_rings(hass, monkeypatch):
    """Siri-Stopp → zurück; zwei Timer auf demselben Player → die Lautstärke von davor, erst nach dem letzten."""
    import asyncio

    _ma_player(hass)
    hass.services.async_register("music_assistant", "play_announcement", lambda call: None)
    monkeypatch.setattr(speaker, "GRACE_MA", 0.05)
    attrs = {"supported_features": 4, "volume_level": 0.3}
    hass.states.async_set("media_player.ma", "idle", attrs)
    vols: list = []

    async def play(call: ServiceCall) -> None:
        hass.states.async_set("media_player.ma", "playing", attrs)

    async def volume(call: ServiceCall) -> None:
        vols.append(call.data["volume_level"])
        attrs["volume_level"] = call.data["volume_level"]

    hass.services.async_register("media_player", "play_media", play)
    hass.services.async_register("media_player", "volume_set", volume)
    a = hass.async_create_task(speaker.async_ring(hass, "media_player.ma", "http://h/x.mp3", 10.0, "t1", "off", 80))
    b = hass.async_create_task(speaker.async_ring(hass, "media_player.ma", "http://h/x.mp3", 10.0, "t2", "off", 80))
    await asyncio.sleep(0.1)
    hass.states.async_set("media_player.ma", "paused", attrs)  # „Siri, stopp“
    assert await a == "stopped" and await b == "stopped"
    assert vols == [0.8, 0.8, 0.3]


def test_ring_volume_config():
    assert assist_satellite.config(_dev())["speaker_ring_volume"] == 0
    assert assist_satellite.config(_dev(speaker_ring_volume=150))["speaker_ring_volume"] == 100
    assert speaker.ring_volume(_dev(speaker_ring_volume="40")) == 40
    assert speaker.ring_volume(None) == 0
