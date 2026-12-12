"""Sprachassistent des Displays (ab 0.46.0, HP-085): Assist-Satellit mit Aktivwort auf dem Display.

Das Display erkennt das Aktivwort selbst (microWakeWord, App ab 1.94) und schickt danach das Mikrofon (16 kHz, 16 Bit,
mono, base64) über ``hapanel/device/voice`` hierher. Die Integration lässt die Assist-Pipeline ab STT laufen und gibt
die Ereignisse (Spracherkennung, Antwort, TTS-Adresse) als ``voice_event`` ans Display, das die Antwort abspielt.
Ansagen (assist_satellite.announce / start_conversation) gehen als ``voice_announce``.

Konfiguration je Display in devices[dev_id]["voice"]: enabled, wake_word (okay_nabu, hey_jarvis, alexa, hey_mycroft),
sensitivity (0–100, 50 = Vorgabe des Modells), sound (Ton beim Aktivwort), ab 3.0.2b1 (HA-Panel#48) tone (TONES) und
tone_volume (0–100) – ältere Apps ignorieren beides und spielen ihren festen Ton; ab 3.0.2b2 visual (VISUALS, optischer
Hinweis: Leuchtrand/Blase, App ab 3.2b3) und color (COLORS, Farbe des Aktivworts).
"""

from __future__ import annotations

import asyncio
import base64
import logging
from collections.abc import AsyncIterable
from typing import Any

from homeassistant.components import assist_satellite
from homeassistant.components.assist_pipeline import PipelineEvent, PipelineEventType, PipelineStage
from homeassistant.components.assist_pipeline.select import AssistPipelineSelect
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import DisplayEntity, async_setup_display_platform

_LOGGER = logging.getLogger(__name__)

SIGNAL_VOICE = f"{DOMAIN}_voice"
WAKE_WORDS = {"okay_nabu": "Okay Nabu", "hey_jarvis": "Hey Jarvis", "alexa": "Alexa", "hey_mycroft": "Hey Mycroft"}
TONES = ("blip", "chime", "computer", "robot", "click")
VISUALS = ("off", "edge", "bubble", "both")
COLORS = {"blue": "#4fa3ff", "violet": "#a46bff", "green": "#43c463", "orange": "#ff9f1a", "red": "#e5484d",
          "cyan": "#22c7d6", "pink": "#ff5fa2", "white": "#f2f2f2"}
DEFAULTS: dict[str, Any] = {"enabled": False, "wake_word": "okay_nabu", "sensitivity": 50, "sound": True,
                            "tone": "blip", "tone_volume": 100, "visual": "off", "color": "blue"}
ANNOUNCE_TIMEOUT = 120.0


def config(dev: dict[str, Any]) -> dict[str, Any]:
    cfg = {**DEFAULTS, **(dev.get("voice") or {})}
    if cfg["wake_word"] not in WAKE_WORDS:
        cfg["wake_word"] = DEFAULTS["wake_word"]
    cfg["sensitivity"] = max(0, min(100, int(cfg.get("sensitivity") or 0)))
    if cfg["tone"] not in TONES:
        cfg["tone"] = DEFAULTS["tone"]
    cfg["tone_volume"] = max(0, min(100, int(cfg.get("tone_volume") or 0)))
    if cfg["visual"] not in VISUALS:
        cfg["visual"] = DEFAULTS["visual"]
    if cfg["color"] not in COLORS:
        cfg["color"] = DEFAULTS["color"]
    return cfg


def payload(dev: dict[str, Any]) -> dict[str, Any]:
    cfg = config(dev)
    # App bekommt die Farbe als Hex (Namen nur in HA)
    return {"type": "voice_config", "config": {**cfg, "color": COLORS[cfg["color"]]}}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [VoiceSatellite(hub, dev_id)])


class VoicePipelineSelect(DisplayEntity, AssistPipelineSelect):
    """Assistent (Pipeline) des Displays; unique_id „<dev_id>-pipeline“ wie bei ESPHome (get_chosen_pipeline)."""

    def __init__(self, hub, dev_id: str) -> None:
        DisplayEntity.__init__(self, hub, dev_id, "pipeline")
        AssistPipelineSelect.__init__(self, hub.hass, DOMAIN, dev_id)

    @property
    def feature(self) -> str | None:
        return None if config(self.dev)["enabled"] else "voice"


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

    @property
    def feature(self) -> str | None:
        return None if config(self.dev)["enabled"] else "voice"

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online

    @property
    def pipeline_entity_id(self) -> str | None:
        return er.async_get(self.hass).async_get_entity_id("select", DOMAIN, f"{self.dev_id}-pipeline")

    @property
    def vad_sensitivity_entity_id(self) -> str | None:
        return None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_VOICE, self._on_voice))

    async def async_will_remove_from_hass(self) -> None:
        self._end_stream()
        await super().async_will_remove_from_hass()

    # --- Aktivwort ---

    @callback
    def async_get_configuration(self) -> assist_satellite.AssistSatelliteConfiguration:
        cfg = config(self.dev)
        return assist_satellite.AssistSatelliteConfiguration(
            available_wake_words=[assist_satellite.AssistSatelliteWakeWord(id=k, wake_word=v, trained_languages=["en"])
                                  for k, v in WAKE_WORDS.items()],
            active_wake_words=[cfg["wake_word"]], max_active_wake_words=1)

    async def async_set_configuration(self, config_: assist_satellite.AssistSatelliteConfiguration) -> None:
        active = [w for w in config_.active_wake_words if w in WAKE_WORDS]
        if active:
            await self.hub.async_set_voice_config(self.dev_id, {"wake_word": active[0]})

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
                    wake_word_phrase=WAKE_WORDS.get(wake_word or "") if wake_word else None)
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
        if event.type == PipelineEventType.STT_END:
            out["text"] = ((data.get("stt_output") or {}).get("text"))
        elif event.type == PipelineEventType.INTENT_END:
            resp = ((data.get("intent_output") or {}).get("response") or {})
            out["text"] = (((resp.get("speech") or {}).get("plain") or {}).get("speech"))
            out["continue"] = bool((data.get("intent_output") or {}).get("continue_conversation"))
        elif event.type == PipelineEventType.TTS_END:
            out["url"] = ((data.get("tts_output") or {}).get("url"))
        elif event.type == PipelineEventType.ERROR:
            out["message"] = data.get("message")
            out["code"] = data.get("code")
        self._send({"type": "voice_event", "session": self._session, "event": str(event.type), "data": out})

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
