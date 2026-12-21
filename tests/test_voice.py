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
