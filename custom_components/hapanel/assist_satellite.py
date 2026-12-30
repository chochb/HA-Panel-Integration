"""Sprachassistent des Displays (ab 0.46.0, HP-085): Assist-Satellit mit Aktivwort auf dem Display.

Das Display erkennt das Aktivwort selbst (microWakeWord, App ab 1.94) und schickt danach das Mikrofon (16 kHz, 16 Bit,
mono, base64) über ``hapanel/device/voice`` hierher. Die Integration lässt die Assist-Pipeline ab STT laufen und gibt
die Ereignisse (Spracherkennung, Antwort, TTS-Adresse) als ``voice_event`` ans Display, das die Antwort abspielt.
Ansagen (assist_satellite.announce / start_conversation) gehen als ``voice_announce``.

Konfiguration je Display in devices[dev_id]["voice"]: enabled, wake_word (okay_nabu, hey_jarvis, alexa, hey_mycroft),
sensitivity (0–100, 50 = Vorgabe des Modells), sound (Ton beim Aktivwort), ab 3.0.2b1 (HA-Panel#48) tone (TONES) und
tone_volume (0–100) – ältere Apps ignorieren beides und spielen ihren festen Ton; ab 3.0.2b2 visual (VISUALS, optischer
Hinweis: Leuchtrand/Blase, App ab 3.2b3) und color (COLORS, Farbe des Aktivworts). Ab 3.0.2b5 zweites Aktivwort wie bei
ESPHome/Voice PE: wake_word_2 (off oder WAKE_WORDS), sensitivity_2, tone_2, tone_volume_2, color_2 und eigener Assistent
(Select „Assistent 2“, unique_id „<dev_id>_2-pipeline“). Die App meldet beim Start das erkannte Wort, danach wählt
pipeline_entity_id den Assistenten des passenden Platzes.

Ab 3.2.0b1 Sprach-Timer wie bei ESPHome: der Satellit meldet sich als Timer-Gerät an (intent.async_register_timer_handler),
damit „Stell einen Timer auf 10 Minuten“ am Display geht. Jede Änderung geht als ``voice_timer`` {event, timer} ans
Display (App ab 3.4b1 zeigt Countdown-Pille, Ende mit Ton und Wecken); laufende Timer gehen beim Verbinden erneut mit.

Ab 3.1.8b1 (Int#59) eigenes Aktivwort wie bei ESPHome: custom_url zeigt auf ein microWakeWord-v2-Manifest (JSON, das
.tflite daneben; relativ wie „/local/wakewords/hey_aether.json“ oder absolut). Das Display lädt und prüft es selbst
(App ab 3.3.9b2) und meldet per device/state ``voice_custom`` {url, ok, name, error}. Mit custom_url ist „custom“ für
Wort 1 und 2 wählbar; lädt das Modell nicht, hört das Display auf das eingebaute Wort und HA zeigt eine Reparatur.

Ab 3.2.1b1 (Int#64) Mikrofon wie bei ESPHome: auto_gain (0–31 dBFS), noise_suppression (NOISE, 0–4) und mic_volume
(100–1000 %, Faktor auf die PCM-Werte) gehen als AudioSettings an die Pipeline; HA verarbeitet sie selbst (speex,
volume_multiplier). Vorgabe aus (0 / off / 100 %) = Verhalten wie bisher. Gilt für beide Aktivwörter.

Ab 3.2.4b6 paused („Sprache pausiert“, z. B. im Modus „Nicht stören“): Das Display hört nicht auf das Aktivwort, kein Ton,
kein Leuchtrand. Anders als enabled=False bleiben Satellit, Assistenten und ESPHome-Gerät bestehen – beim Fortsetzen
startet keine Einrichtung. Ansagen und Timer laufen weiter. Ältere Apps ignorieren den Wert.

Ab 3.2.8b8 Ausgabe auf einem Lautsprecher: speaker (media_player), speaker_voice / speaker_timer (display, speaker, both),
speaker_timer_kind (tone, tts, both) – siehe speaker.py. Ältere Apps spielen weiter selbst.
"""

from __future__ import annotations

import asyncio
import base64
import logging
from collections.abc import AsyncIterable
from typing import Any

from homeassistant.components import assist_satellite, intent
from homeassistant.components.assist_pipeline import AudioSettings, PipelineEvent, PipelineEventType, PipelineStage
from homeassistant.components.assist_pipeline.select import AssistPipelineSelect
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import timer_names, timer_sounds
from .const import DOMAIN, SIGNAL_DEVICE_UPDATE
from .entity import DisplayEntity, async_setup_display_platform

_LOGGER = logging.getLogger(__name__)

SIGNAL_VOICE = f"{DOMAIN}_voice"
WAKE_WORDS = {"okay_nabu": "Okay Nabu", "hey_jarvis": "Hey Jarvis", "alexa": "Alexa", "hey_mycroft": "Hey Mycroft"}
TONES = ("blip", "chime", "computer", "robot", "click")
# ab 3.2.8rc4: Ton nach dem Sprechen (App ab 3.4.7rc3 spielt ihn am Display, sobald HA das Satzende erkennt – auch wenn
# die Antwort auf einem Lautsprecher kommt). „off“ = aus; ack/soft sind eigene Töne dafür (in der App synthetisiert).
THINK_TONES = ("off", "ack", "soft", *TONES)
# ab 3.2.7b1: Ton am Display beim Ablauf eines Sprach-Timers (App ab 3.4.6rc3 kennt alarm und die Töne);
# ab 3.2.8rc2 Klingeltöne (Display + Lautsprecher) und eigene Datei, siehe timer_sounds.py
TIMER_SOUNDS = timer_sounds.SOUNDS
# kurz = 3 Töne, ab 3.2.8rc2 30 s … 5 min, until_confirmed = bis Bestätigung (höchstens 10 min)
TIMER_RINGS = tuple(timer_sounds.RINGS)
VISUALS = ("off", "edge", "bubble", "both")
COLORS = {"blue": "#4fa3ff", "violet": "#a46bff", "green": "#43c463", "orange": "#ff9f1a", "red": "#e5484d",
          "cyan": "#22c7d6", "pink": "#ff5fa2", "white": "#f2f2f2"}
DEFAULTS: dict[str, Any] = {"enabled": False, "wake_word": "okay_nabu", "sensitivity": 50, "sound": True,
                            "tone": "blip", "tone_volume": 100, "visual": "off", "color": "blue",
                            "paused": False, "wake_word_2": "off", "sensitivity_2": 50, "tone_2": "chime", "tone_volume_2": 100, "color_2": "violet",
                            "custom_url": "", "auto_gain": 0, "noise_suppression": "off", "mic_volume": 100, "display_gain_db": 0,
                            "timer_edge": False, "timer_end": True, "timer_sound": "default", "timer_ring": "short", "timer_sound_url": "",
                            "timer_mirror": False, "timer_mirror_presence": True, "timer_mirror_room": True,
                            # ab 3.2.8rc5: eigene Timer hier still, wenn niemand da ist und ein Display mit Anwesenheit klingelt
                            "timer_origin_presence": False,
                            # ab 3.2.8rc4: Timer anderer Dienste (timer_sources.py)
                            "timer_sources": [],
                            # ab 3.2.8b8: Ausgabe auf einem Lautsprecher (speaker.py, App ab 3.4.7b8)
                            "speaker": "", "speaker_voice": "display", "speaker_timer": "display", "speaker_timer_kind": "tone",
                            # ab 3.2.8b9: Vorab-Gong bei Music-Assistant-Playern (player/off/on)
                            "speaker_chime": "player", "speaker_timer_chime": "follow",
                            # ab 3.2.8rc3: Klingellautstärke am Lautsprecher in %, 0 = wie der Player
                            "speaker_ring_volume": 0,
                            # ab 3.2.8rc4: Ton nach dem Sprechen (THINK_TONES)
                            "think_tone": "off", "think_tone_volume": 70}
ANNOUNCE_TIMEOUT = 120.0
# ab 3.2.1b1 (Int#64): Mikrofon-Aufbereitung in HA (AudioSettings), Stufe = Index
NOISE = ("off", "low", "medium", "high", "max")
AUTO_GAIN_MAX = 31
MIC_VOLUME_MIN, MIC_VOLUME_MAX = 100, 1000
# ab 3.1.8b1 (Int#59): eigenes Aktivwort per Manifest-URL
CUSTOM = "custom"
CUSTOM_NAME = "Custom wake word"
MAX_URL = 500


def clean_url(value: Any) -> str:
    """Manifest-Adresse: relativ zu HA („/local/…“) oder http(s)://…, sonst leer."""
    url = str(value or "").strip()
    if len(url) > MAX_URL or any(c.isspace() for c in url):
        return ""
    if url.startswith("/") and not url.startswith("//"):
        return url
    return url if url.lower().startswith(("http://", "https://")) else ""


def custom_name(dev: dict[str, Any], url: str | None = None) -> str:
    """Name des eigenen Worts aus dem Manifest (meldet das Display), sonst „Custom wake word“."""
    url = clean_url((dev.get("voice") or {}).get("custom_url")) if url is None else url
    st = dev.get("voice_custom") if isinstance(dev.get("voice_custom"), dict) else {}
    if url and st.get("url") == url and st.get("ok") and str(st.get("name") or "").strip():
        return str(st["name"]).strip()[:60]
    return CUSTOM_NAME


def wake_words(dev: dict[str, Any], url: str | None = None) -> dict[str, str]:
    """Wählbare Aktivwörter des Displays: eingebaute und, mit custom_url, das eigene."""
    url = clean_url((dev.get("voice") or {}).get("custom_url")) if url is None else url
    return {**WAKE_WORDS, CUSTOM: custom_name(dev, url)} if url else dict(WAKE_WORDS)


def custom_state(dev: dict[str, Any]) -> str:
    """Stand des eigenen Worts: off (keine URL oder nicht gewählt), pending, ok, error."""
    cfg = config(dev)
    if not cfg["custom_url"] or CUSTOM not in (cfg["wake_word"], cfg["wake_word_2"]):
        return "off"
    st = dev.get("voice_custom") if isinstance(dev.get("voice_custom"), dict) else {}
    if st.get("url") != cfg["custom_url"]:
        return "pending"
    return "ok" if st.get("ok") else "error"


REPAIR = "custom_wake_word_"


@callback
def async_custom_repair(hass: HomeAssistant, dev_id: str, display: str, dev: dict[str, Any]) -> None:
    """Reparatur, solange das gewählte eigene Aktivwort auf dem Display nicht lädt (ab 3.1.8b1, Int#59)."""
    from homeassistant.helpers import issue_registry as ir

    if custom_state(dev) != "error":
        ir.async_delete_issue(hass, DOMAIN, REPAIR + dev_id)
        return
    st = dev.get("voice_custom") or {}
    ir.async_create_issue(hass, DOMAIN, REPAIR + dev_id, is_fixable=False, is_persistent=False,
                          severity=ir.IssueSeverity.WARNING, translation_key="custom_wake_word",
                          learn_more_url="https://github.com/chochb/HA-Panel-Integration/wiki/Features",
                          translation_placeholders={"display": display, "url": str(st.get("url") or "")[:MAX_URL],
                                                    "error": str(st.get("error") or "?")[:300],
                                                    "fallback": WAKE_WORDS[DEFAULTS["wake_word"]]})


def config(dev: dict[str, Any]) -> dict[str, Any]:
    cfg = {**DEFAULTS, **(dev.get("voice") or {})}
    cfg["custom_url"] = clean_url(cfg.get("custom_url"))
    words = wake_words(dev, cfg["custom_url"])
    if cfg["wake_word"] not in words:
        cfg["wake_word"] = DEFAULTS["wake_word"]
    cfg["sensitivity"] = max(0, min(100, int(cfg.get("sensitivity") or 0)))
    cfg["paused"] = bool(cfg.get("paused"))
    cfg["timer_edge"] = bool(cfg.get("timer_edge"))
    cfg["timer_mirror"] = bool(cfg.get("timer_mirror"))
    cfg["timer_mirror_presence"] = bool(cfg.get("timer_mirror_presence", True))
    cfg["timer_origin_presence"] = bool(cfg.get("timer_origin_presence", False))
    cfg["timer_mirror_room"] = bool(cfg.get("timer_mirror_room", True))
    from . import timer_sources

    cfg["timer_sources"] = timer_sources.clean(cfg.get("timer_sources"))
    cfg["timer_end"] = bool(cfg.get("timer_end", True))
    if cfg.get("timer_sound") not in TIMER_SOUNDS:
        cfg["timer_sound"] = DEFAULTS["timer_sound"]
    if cfg.get("timer_ring") not in TIMER_RINGS:
        cfg["timer_ring"] = DEFAULTS["timer_ring"]
    cfg["timer_sound_url"] = timer_sounds.custom_url(cfg)
    if cfg["tone"] not in TONES:
        cfg["tone"] = DEFAULTS["tone"]
    cfg["tone_volume"] = max(0, min(100, int(cfg.get("tone_volume") or 0)))
    if cfg.get("think_tone") not in THINK_TONES:
        cfg["think_tone"] = DEFAULTS["think_tone"]
    cfg["think_tone_volume"] = max(0, min(100, int(cfg.get("think_tone_volume") or 0)))
    if cfg["wake_word_2"] not in words or cfg["wake_word_2"] == cfg["wake_word"]:
        cfg["wake_word_2"] = "off"
    cfg["sensitivity_2"] = max(0, min(100, int(cfg.get("sensitivity_2") or 0)))
    if cfg["tone_2"] not in TONES:
        cfg["tone_2"] = DEFAULTS["tone_2"]
    cfg["tone_volume_2"] = max(0, min(100, int(cfg.get("tone_volume_2") or 0)))
    if cfg["color_2"] not in COLORS:
        cfg["color_2"] = DEFAULTS["color_2"]
    if cfg["visual"] not in VISUALS:
        cfg["visual"] = DEFAULTS["visual"]
    if cfg["color"] not in COLORS:
        cfg["color"] = DEFAULTS["color"]
    cfg["auto_gain"] = clamp_int(cfg.get("auto_gain"), 0, AUTO_GAIN_MAX)
    if cfg["noise_suppression"] not in NOISE:
        cfg["noise_suppression"] = DEFAULTS["noise_suppression"]
    cfg["display_gain_db"] = clamp_int(cfg.get("display_gain_db"), 0, 15)
    cfg["mic_volume"] = clamp_int(cfg.get("mic_volume"), MIC_VOLUME_MIN, MIC_VOLUME_MAX)
    from . import speaker

    cfg["speaker"] = speaker.speaker_of({"voice": cfg})
    cfg["speaker_ring_volume"] = clamp_int(cfg.get("speaker_ring_volume"), 0, 100)
    for key, allowed in (("speaker_voice", speaker.TARGETS), ("speaker_timer", speaker.TARGETS),
                         ("speaker_timer_kind", speaker.TIMER_KINDS), ("speaker_chime", speaker.CHIMES),
                         ("speaker_timer_chime", speaker.TIMER_CHIMES)):
        if cfg.get(key) not in allowed:
            cfg[key] = DEFAULTS[key]
    return cfg


def clamp_int(value: Any, low: int, high: int) -> int:
    try:
        return max(low, min(high, int(value)))
    except (TypeError, ValueError):
        return low


def audio_settings(dev: dict[str, Any]) -> AudioSettings:
    """ab 3.2.1b1 (Int#64): Mikrofon-Einstellungen des Displays für die Pipeline (wie ESPHome-Satelliten)."""
    cfg = config(dev)
    return AudioSettings(noise_suppression_level=NOISE.index(cfg["noise_suppression"]),
                         auto_gain_dbfs=cfg["auto_gain"], volume_multiplier=cfg["mic_volume"] / 100)


def payload(dev: dict[str, Any], esp: bool = False) -> dict[str, Any]:
    cfg = config(dev)
    if esp:
        # ab 3.2.2b1: Wörter wählt HA am ESPHome-Gerät (App ab 3.4.2b3 behält ihre, solange keine kommen)
        for key in ("wake_word", "wake_word_2", "custom_url"):
            cfg.pop(key, None)
        cfg["esphome"] = True
    # App bekommt die Farbe als Hex (Namen nur in HA)
    return {"type": "voice_config", "config": {**cfg, "color": COLORS[cfg["color"]], "color_2": COLORS[cfg["color_2"]]}}


def voice_feature(hub, dev_id: str) -> str | None:
    """Satellit und Assistenten nur mit Sprachassistent an und ohne ESPHome-Modus (ab 3.2.2b1: dort legt ESPHome sie an)."""
    from .esphome_voice import esp_mode

    dev = hub.devices.get(dev_id) or {}
    return None if config(dev)["enabled"] and not esp_mode(hub.hass, dev) else "voice"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [VoiceSatellite(hub, dev_id)])


class VoicePipelineSelect(DisplayEntity, AssistPipelineSelect):
    """Assistent (Pipeline) des Displays; unique_id „<dev_id>-pipeline“ wie bei ESPHome (get_chosen_pipeline)."""

    def __init__(self, hub, dev_id: str) -> None:
        DisplayEntity.__init__(self, hub, dev_id, "pipeline")
        AssistPipelineSelect.__init__(self, hub.hass, DOMAIN, dev_id)

    @property
    def feature(self) -> str | None:
        return voice_feature(self.hub, self.dev_id)


class VoicePipelineSelect2(VoicePipelineSelect):
    """ab 3.0.2b5 (HA-Panel#48): Assistent des zweiten Aktivworts (wie ESPHome „Assistent 2“).

    Eigener unique_id-Präfix statt AssistPipelineSelect(index=…), das es erst in neueren HA-Versionen gibt."""

    def __init__(self, hub, dev_id: str) -> None:
        DisplayEntity.__init__(self, hub, dev_id, "pipeline_2")
        AssistPipelineSelect.__init__(self, hub.hass, DOMAIN, f"{dev_id}_2")


class VoiceSatellite(DisplayEntity, assist_satellite.AssistSatelliteEntity):
    """Nur mit eingeschaltetem Sprachassistenten (Seitenleiste „HA Panel“)."""

    _attr_supported_features = (assist_satellite.AssistSatelliteEntityFeature.ANNOUNCE
                                | assist_satellite.AssistSatelliteEntityFeature.START_CONVERSATION)

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "voice")
        self._session: str | None = None
        self._queue: asyncio.Queue[bytes | None] | None = None
        self._task: asyncio.Task | None = None
        self._announce: asyncio.Future | None = None
        self._slot = 0  # ab 3.0.2b5: Platz des zuletzt erkannten Aktivworts (0 = erstes, 1 = zweites)
        self._tts_url: str | None = None  # ab 3.1.8b1 (Int#62): TTS-Adresse aus run-start
        self._tts_streamed = False
        self._timers: dict[str, intent.TimerInfo] = {}  # ab 3.2.0b1: laufende Sprach-Timer dieses Displays
        self._was_online = False

    @property
    def feature(self) -> str | None:
        return voice_feature(self.hub, self.dev_id)

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online

    @property
    def pipeline_entity_id(self) -> str | None:
        # ab 3.0.2b5: Assistent des Platzes, dessen Aktivwort die Sitzung gestartet hat
        prefix = f"{self.dev_id}_2" if self._slot == 1 else self.dev_id
        return er.async_get(self.hass).async_get_entity_id("select", DOMAIN, f"{prefix}-pipeline")

    @property
    def vad_sensitivity_entity_id(self) -> str | None:
        return None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_VOICE, self._on_voice))
        # ab 3.2.0b1: Sprach-Timer (HassStartTimer braucht ein Gerät mit Timer-Anzeige)
        if self.device_entry is not None:
            self.async_on_remove(intent.async_register_timer_handler(self.hass, self.device_entry.id, self._on_timer))
        self._was_online = self.dev_id in self.hub.online
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_DEVICE_UPDATE, self._on_device_update))

    async def async_will_remove_from_hass(self) -> None:
        self._end_stream()
        await super().async_will_remove_from_hass()

    # --- Aktivwort ---

    @callback
    def async_get_configuration(self) -> assist_satellite.AssistSatelliteConfiguration:
        cfg = config(self.dev)
        return assist_satellite.AssistSatelliteConfiguration(
            available_wake_words=[assist_satellite.AssistSatelliteWakeWord(id=k, wake_word=v, trained_languages=["en"])
                                  for k, v in wake_words(self.dev).items()],
            active_wake_words=[cfg["wake_word"]] + ([cfg["wake_word_2"]] if cfg["wake_word_2"] != "off" else []),
            max_active_wake_words=2)

    async def async_set_configuration(self, config_: assist_satellite.AssistSatelliteConfiguration) -> None:
        words = wake_words(self.dev)
        active = [w for w in config_.active_wake_words if w in words]
        if active:
            await self.hub.async_set_voice_config(self.dev_id, {"wake_word": active[0],
                                                                "wake_word_2": active[1] if len(active) > 1 else "off"})

    # --- Sitzung vom Display ---

    def _send(self, msg: dict[str, Any]) -> None:
        if send := self.hub.online.get(self.dev_id):
            send(msg)

    @callback
    def _on_voice(self, dev_id: str, op: str, msg: dict[str, Any]) -> None:
        if dev_id != self.dev_id:
            return
        if op == "start":
            self._start(msg.get("session") or "", msg.get("wake_word"))
        elif op == "audio" and self._queue is not None and msg.get("session") == self._session:
            try:
                self._queue.put_nowait(base64.b64decode(msg.get("data") or ""))
            except (ValueError, asyncio.QueueFull):
                pass
        elif op in ("end", "stop") and msg.get("session") in (None, self._session):
            self._end_stream()
            if op == "stop" and self._task:
                self._task.cancel()
        elif op == "done" and self._announce and not self._announce.done():
            self._announce.set_result(True)

    def _end_stream(self) -> None:
        if self._queue is not None:
            self._queue.put_nowait(None)
        self._queue = None

    @callback
    def _start(self, session: str, wake_word: str | None) -> None:
        self._end_stream()
        if self._task and not self._task.done():
            self._task.cancel()
        self._session = session
        cfg = config(self.dev)
        self._slot = 1 if wake_word and wake_word == cfg["wake_word_2"] else 0
        self._queue = asyncio.Queue(maxsize=600)
        queue = self._queue

        async def _audio() -> AsyncIterable[bytes]:
            while True:
                chunk = await queue.get()
                if chunk is None:
                    return
                yield chunk

        async def _run() -> None:
            try:
                await self.async_accept_pipeline_from_satellite(
                    _audio(), start_stage=PipelineStage.STT, end_stage=PipelineStage.TTS,
                    audio_settings=audio_settings(self.dev),
                    wake_word_phrase=wake_words(self.dev).get(wake_word or "") if wake_word else None)
            except asyncio.CancelledError:
                raise
            except Exception as err:  # noqa: BLE001 – Pipeline-Fehler ans Display, nicht in den Ereignisbus
                _LOGGER.warning("Sprachassistent %s: %s", self.dev_id, err)
                self._send({"type": "voice_event", "session": session, "event": "error", "data": {"message": str(err)}})

        self._task = self.hass.async_create_background_task(_run(), f"{DOMAIN} voice {self.dev_id}")

    def on_pipeline_event(self, event: PipelineEvent) -> None:
        data = dict(event.data or {})
        if event.type == PipelineEventType.STT_VAD_END or event.type == PipelineEventType.STT_END:
            self._end_stream()
        out: dict[str, Any] = {}
        if event.type == PipelineEventType.RUN_START:
            # ab 3.1.8b1 (Int#62): TTS-Adresse steht schon beim Start fest; mit Streaming wird sie früh gebraucht
            self._tts_url = (data.get("tts_output") or {}).get("url")
            self._tts_streamed = False
        elif event.type == PipelineEventType.INTENT_PROGRESS:
            # nur das Startsignal fürs Streaming ans Display, nicht jedes Textstück (chat_log_delta)
            if not data.get("tts_start_streaming") or not self._tts_url or self._tts_streamed:
                return
            self._tts_streamed = True
            out["url"] = self._tts_url
            out["streaming"] = True
        elif event.type == PipelineEventType.STT_END:
            out["text"] = ((data.get("stt_output") or {}).get("text"))
        elif event.type == PipelineEventType.INTENT_END:
            resp = ((data.get("intent_output") or {}).get("response") or {})
            out["text"] = (((resp.get("speech") or {}).get("plain") or {}).get("speech"))
            out["continue"] = bool((data.get("intent_output") or {}).get("continue_conversation"))
        elif event.type == PipelineEventType.TTS_END:
            out["url"] = ((data.get("tts_output") or {}).get("url"))
            if self._tts_streamed:
                out["streamed"] = True  # Wiedergabe läuft schon (App ab 3.3.9b2 überspringt die Adresse)
        elif event.type == PipelineEventType.ERROR:
            out["message"] = data.get("message")
            out["code"] = data.get("code")
        self._send({"type": "voice_event", "session": self._session, "event": str(event.type), "data": out})

    # --- Sprach-Timer (ab 3.2.0b1) ---

    @staticmethod
    def _timer_json(t: intent.TimerInfo) -> dict[str, Any]:
        return {"id": t.id, "name": timer_names.clean(t.name), "total": int(t.seconds), "left": max(0, int(t.seconds_left)),
                "active": bool(t.is_active)}

    @callback
    def _on_timer(self, event_type: intent.TimerEventType, timer: intent.TimerInfo) -> None:
        if event_type in (intent.TimerEventType.CANCELLED, intent.TimerEventType.FINISHED):
            self._timers.pop(timer.id, None)
        else:
            self._timers[timer.id] = timer
        self._send({"type": "voice_timer", "event": str(event_type.value), "timer": self._timer_json(timer)})

    @callback
    def _on_device_update(self, dev_id: str) -> None:
        if dev_id != self.dev_id:
            return
        online = dev_id in self.hub.online
        if online and not self._was_online and self._timers:
            # Display war getrennt: laufende Timer erneut schicken (die App ersetzt sie anhand der Kennung)
            for t in list(self._timers.values()):
                self._send({"type": "voice_timer", "event": "updated", "timer": self._timer_json(t)})
        self._was_online = online

    # --- Ansagen ---

    async def async_announce(self, announcement: assist_satellite.AssistSatelliteAnnouncement) -> None:
        await self._play(announcement, listen=False)

    async def async_start_conversation(self, start_announcement: assist_satellite.AssistSatelliteAnnouncement) -> None:
        await self._play(start_announcement, listen=True)

    async def _play(self, a: assist_satellite.AssistSatelliteAnnouncement, listen: bool) -> None:
        self._announce = self.hass.loop.create_future()
        self._send({"type": "voice_announce", "url": a.media_id, "text": a.message,
                    "preannounce": getattr(a, "preannounce_media_id", None), "listen": listen})
        try:
            await asyncio.wait_for(self._announce, ANNOUNCE_TIMEOUT)
        except TimeoutError:
            pass
        finally:
            self._announce = None
