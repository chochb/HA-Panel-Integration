"""Sprachassistent (HP-085, ab 0.46.0)."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import assist_satellite  # noqa: E402
from custom_components.hapanel.entity import switched_off  # noqa: E402


class _Hub:
    def __init__(self, dev):
        self.devices = {"d": dev}


def test_config_defaults_and_bounds():
    assert assist_satellite.config({}) == assist_satellite.DEFAULTS
    cfg = assist_satellite.config({"voice": {"enabled": True, "wake_word": "nope", "sensitivity": 250}})
    assert cfg["enabled"] and cfg["wake_word"] == "okay_nabu" and cfg["sensitivity"] == 100
    assert assist_satellite.payload({"voice": {"wake_word": "hey_jarvis"}})["config"]["wake_word"] == "hey_jarvis"


def test_voice_feature_switched_off():
    assert switched_off(_Hub({}), "d", "voice")


def test_tone_defaults_and_bounds():
    """ab 3.0.2b1 (HA-Panel#48): Ton und Lautstärke beim Aktivwort."""
    cfg = assist_satellite.config({})
    assert cfg["tone"] == "blip" and cfg["tone_volume"] == 100
    cfg = assist_satellite.config({"voice": {"tone": "fanfare", "tone_volume": 180}})
    assert cfg["tone"] == "blip" and cfg["tone_volume"] == 100
    assert assist_satellite.payload({"voice": {"tone": "chime", "tone_volume": 40}})["config"]["tone"] == "chime"


def test_visual_and_color():
    """ab 3.0.2b2 (HA-Panel#48): optischer Hinweis und Farbe; die App bekommt Hex."""
    cfg = assist_satellite.config({"voice": {"visual": "laser", "color": "gold"}})
    assert cfg["visual"] == "off" and cfg["color"] == "blue"
    pl = assist_satellite.payload({"voice": {"visual": "both", "color": "violet"}})["config"]
    assert pl["visual"] == "both" and pl["color"] == "#a46bff"


def test_second_wake_word_defaults_and_bounds():
    """ab 3.0.2b5 (HA-Panel#48): zweites Aktivwort, nie gleich dem ersten."""
    cfg = assist_satellite.config({})
    assert cfg["wake_word_2"] == "off" and cfg["tone_2"] == "chime" and cfg["color_2"] == "violet"
    cfg = assist_satellite.config({"voice": {"wake_word": "alexa", "wake_word_2": "alexa", "sensitivity_2": -5}})
    assert cfg["wake_word_2"] == "off" and cfg["sensitivity_2"] == 0
    pl = assist_satellite.payload({"voice": {"wake_word_2": "hey_jarvis", "color_2": "orange"}})["config"]
    assert pl["wake_word_2"] == "hey_jarvis" and pl["color_2"] == "#ff9f1a"


def _sat():
    """Satellit ohne HA-Aufbau: nur on_pipeline_event + _send (Int#62)."""
    sat = assist_satellite.VoiceSatellite.__new__(assist_satellite.VoiceSatellite)
    sat._session = "s1"
    sat._queue = None
    sat._tts_url = None
    sat._tts_streamed = False
    sent = []
    sat._send = sent.append
    return sat, sent


def test_tts_streaming_sends_url_early():
    from homeassistant.components.assist_pipeline import PipelineEvent, PipelineEventType as T

    sat, sent = _sat()
    sat.on_pipeline_event(PipelineEvent(T.RUN_START, {"tts_output": {"url": "/api/tts_proxy/abc.mp3"}}))
    sat.on_pipeline_event(PipelineEvent(T.INTENT_PROGRESS, {"chat_log_delta": {"content": "Hal"}}))
    sat.on_pipeline_event(PipelineEvent(T.INTENT_PROGRESS, {"tts_start_streaming": True}))
    sat.on_pipeline_event(PipelineEvent(T.INTENT_PROGRESS, {"chat_log_delta": {"content": "lo"}}))
    sat.on_pipeline_event(PipelineEvent(T.TTS_END, {"tts_output": {"url": "/api/tts_proxy/abc.mp3"}}))
    events = [(m["event"], m["data"]) for m in sent]
    progress = [d for e, d in events if e == "intent-progress"]
    assert progress == [{"url": "/api/tts_proxy/abc.mp3", "streaming": True}]  # Textstücke nicht ans Display
    assert ("tts-end", {"url": "/api/tts_proxy/abc.mp3", "streamed": True}) in events


def test_tts_without_streaming_unchanged():
    from homeassistant.components.assist_pipeline import PipelineEvent, PipelineEventType as T

    sat, sent = _sat()
    sat.on_pipeline_event(PipelineEvent(T.RUN_START, {"tts_output": {"url": "/u.mp3"}}))
    sat.on_pipeline_event(PipelineEvent(T.INTENT_END, {"intent_output": {"continue_conversation": True}}))
    sat.on_pipeline_event(PipelineEvent(T.TTS_END, {"tts_output": {"url": "/u.mp3"}}))
    events = {m["event"]: m["data"] for m in sent}
    assert "intent-progress" not in events
    assert events["intent-end"]["continue"] is True
    assert events["tts-end"] == {"url": "/u.mp3"}
    # neue Sitzung setzt den Merker zurück
    sat.on_pipeline_event(PipelineEvent(T.RUN_START, {}))
    sat.on_pipeline_event(PipelineEvent(T.INTENT_PROGRESS, {"tts_start_streaming": True}))
    assert sent[-1]["event"] == "run-start"


def test_custom_wake_word_url_and_choice():
    """ab 3.1.8b1 (Int#59): eigenes Aktivwort per Manifest-URL, nur mit gültiger URL wählbar."""
    assert assist_satellite.clean_url(" /local/wakewords/hey_aether.json ") == "/local/wakewords/hey_aether.json"
    assert assist_satellite.clean_url("https://example.org/a.json") == "https://example.org/a.json"
    for bad in ("//evil/a.json", "ftp://x/a.json", "local/a.json", "/a b.json", "/" + "x" * 600):
        assert assist_satellite.clean_url(bad) == ""
    # ohne URL fällt „custom“ auf die Vorgabe zurück, Wort 2 auf „aus“
    cfg = assist_satellite.config({"voice": {"wake_word": "custom", "wake_word_2": "custom"}})
    assert cfg["wake_word"] == "okay_nabu" and cfg["wake_word_2"] == "off"
    assert "custom" not in assist_satellite.wake_words({})
    dev = {"voice": {"custom_url": "/local/ww/hey_aether.json", "wake_word": "alexa", "wake_word_2": "custom"}}
    cfg = assist_satellite.config(dev)
    assert cfg["wake_word_2"] == "custom" and cfg["custom_url"] == "/local/ww/hey_aether.json"
    assert assist_satellite.payload(dev)["config"]["custom_url"] == "/local/ww/hey_aether.json"
    assert assist_satellite.wake_words(dev)["custom"] == assist_satellite.CUSTOM_NAME
    assert assist_satellite.custom_state(dev) == "pending"


def test_custom_wake_word_state_from_display():
    """Name aus dem Manifest nur für die aktuelle URL; Fehler → Zustand error (Reparatur)."""
    dev = {"voice": {"custom_url": "/local/ww/a.json", "wake_word": "custom"},
           "voice_custom": {"url": "/local/ww/a.json", "ok": True, "name": "Hey Aether", "error": ""}}
    assert assist_satellite.wake_words(dev)["custom"] == "Hey Aether"
    assert assist_satellite.custom_state(dev) == "ok"
    dev["voice_custom"] = {"url": "/local/ww/a.json", "ok": False, "name": "", "error": "404"}
    assert assist_satellite.custom_state(dev) == "error"
    assert assist_satellite.wake_words(dev)["custom"] == assist_satellite.CUSTOM_NAME
    dev["voice_custom"]["url"] = "/local/ww/old.json"
    assert assist_satellite.custom_state(dev) == "pending"
    dev["voice"]["wake_word"] = "alexa"
    assert assist_satellite.custom_state(dev) == "off"


def test_mic_audio_settings_defaults_and_bounds():
    """ab 3.2.1b1 (Int#64): Mikrofon-Aufbereitung als AudioSettings; Vorgabe = unverändert."""
    cfg = assist_satellite.config({})
    assert cfg["auto_gain"] == 0 and cfg["noise_suppression"] == "off" and cfg["mic_volume"] == 100
    off = assist_satellite.audio_settings({})
    assert off.auto_gain_dbfs == 0 and off.noise_suppression_level == 0 and off.volume_multiplier == 1.0
    cfg = assist_satellite.config({"voice": {"auto_gain": 99, "noise_suppression": "loud", "mic_volume": 20}})
    assert cfg["auto_gain"] == 31 and cfg["noise_suppression"] == "off" and cfg["mic_volume"] == 100
    assert assist_satellite.config({"voice": {"auto_gain": "x", "mic_volume": None}})["auto_gain"] == 0
    st = assist_satellite.audio_settings({"voice": {"auto_gain": 20, "noise_suppression": "medium", "mic_volume": 250}})
    assert st.auto_gain_dbfs == 20 and st.noise_suppression_level == 2 and st.volume_multiplier == 2.5
    assert assist_satellite.audio_settings({"voice": {"noise_suppression": "max"}}).noise_suppression_level == 4


async def test_mic_audio_settings_reach_pipeline(hass):
    """Der Satellit gibt die Einstellungen beim Start der Pipeline mit (beide Aktivwörter)."""
    seen = {}

    async def accept(audio, **kwargs):
        seen.update(kwargs)

    sat, _ = _sat()
    sat.hass = hass
    sat.dev_id = "d"
    sat._task = None
    sat._slot = 0
    sat.hub = _Hub({"voice": {"auto_gain": 12, "noise_suppression": "low", "mic_volume": 300, "wake_word_2": "alexa"}})
    sat.hub.online = {}
    sat.async_accept_pipeline_from_satellite = accept
    sat._start("s2", "alexa")
    await sat._task
    st = seen["audio_settings"]
    assert st.auto_gain_dbfs == 12 and st.noise_suppression_level == 1 and st.volume_multiplier == 3.0
    assert sat._slot == 1


def test_mic_volume_entity_is_factor():
    """ab 3.2.6b6: Entität als Faktor 1–10, gespeichert bleibt Prozent (Altwerte wirken unverändert)."""
    from custom_components.hapanel import config_entities
    spec = config_entities.BY_KEY["voice_mic_volume"]
    assert (spec.min, spec.max, spec.step, spec.scale, spec.unit) == (1, 10, 0.25, 100, "×")
    assert spec.min * spec.scale == assist_satellite.MIC_VOLUME_MIN
    assert spec.max * spec.scale == assist_satellite.MIC_VOLUME_MAX


def test_think_tone_config():
    """ab 3.2.8rc4: Ton nach dem Sprechen – ab Werk aus, unbekannte Töne fallen auf aus zurück, geht an die App."""
    cfg = assist_satellite.config({"voice": {}})
    assert cfg["think_tone"] == "off" and cfg["think_tone_volume"] == 70
    cfg = assist_satellite.config({"voice": {"think_tone": "fanfare", "think_tone_volume": 180}})
    assert cfg["think_tone"] == "off" and cfg["think_tone_volume"] == 100
    p = assist_satellite.payload({"voice": {"think_tone": "ack", "think_tone_volume": 40}})["config"]
    assert p["think_tone"] == "ack" and p["think_tone_volume"] == 40
    assert set(assist_satellite.TONES) < set(assist_satellite.THINK_TONES)


@pytest.mark.parametrize("esp", [False, True])
@pytest.mark.parametrize(("value", "expected"), [(None, 0), ("bad", 0), (-1, 0), (13, 13), (99, 15)])
def test_display_gain_payload(esp, value, expected):
    dev = {"voice": {"display_gain_db": value}}
    assert assist_satellite.payload(dev, esp=esp)["config"]["display_gain_db"] == expected
    assert assist_satellite.payload({}, esp=esp)["config"]["display_gain_db"] == 0
