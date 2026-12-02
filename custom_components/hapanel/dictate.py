"""Spracheingabe für Textfelder des Displays (ab 0.61.0, HP-106).

Das Display schickt das Mikrofon (16 kHz, 16 Bit, mono, base64) über ``hapanel/device/dictate``; die Integration
lässt nur die Spracherkennung (STT) der bevorzugten Assist-Pipeline laufen – ohne Absicht und Antwort – und gibt
den erkannten Text als ``dictate_event`` zurück. Unabhängig vom Sprachassistenten (Aktivwort) des Displays.
"""

from __future__ import annotations

import asyncio
import base64
import logging
from collections.abc import AsyncIterable
from typing import Any

from homeassistant.components import stt
from homeassistant.components.assist_pipeline import (
    PipelineEvent,
    PipelineEventType,
    PipelineStage,
    async_pipeline_from_audio_stream,
)
from homeassistant.core import Context, HomeAssistant, callback

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

METADATA = stt.SpeechMetadata(
    language="",
    format=stt.AudioFormats.WAV,
    codec=stt.AudioCodecs.PCM,
    bit_rate=stt.AudioBitRates.BITRATE_16,
    sample_rate=stt.AudioSampleRates.SAMPLERATE_16000,
    channel=stt.AudioChannels.CHANNEL_MONO,
)


class Dictation:
    """Eine laufende Spracheingabe je Display."""

    def __init__(self, hass: HomeAssistant, dev_id: str, send) -> None:
        self.hass = hass
        self.dev_id = dev_id
        self.send = send
        self.session = ""
        self.queue: asyncio.Queue[bytes | None] | None = None
        self.task: asyncio.Task | None = None

    def _event(self, event: str, **data: Any) -> None:
        self.send({"type": "dictate_event", "session": self.session, "event": event, **data})

    def end(self) -> None:
        if self.queue is not None:
            self.queue.put_nowait(None)
        self.queue = None

    def stop(self) -> None:
        self.end()
        if self.task and not self.task.done():
            self.task.cancel()

    def audio(self, session: str | None, data: str | None) -> None:
        if self.queue is None or session != self.session:
            return
        try:
            self.queue.put_nowait(base64.b64decode(data or ""))
        except (ValueError, asyncio.QueueFull):
            pass

    @callback
    def start(self, session: str, user_id: str | None) -> None:
        self.stop()
        self.session = session
        self.queue = queue = asyncio.Queue(maxsize=600)

        async def _audio() -> AsyncIterable[bytes]:
            while True:
                chunk = await queue.get()
                if chunk is None:
                    return
                yield chunk

        def _on_event(ev: PipelineEvent) -> None:
            data = dict(ev.data or {})
            if ev.type in (PipelineEventType.STT_VAD_END, PipelineEventType.STT_END):
                self.end()
            if ev.type == PipelineEventType.STT_VAD_END:
                self._event("listening_end")
            elif ev.type == PipelineEventType.STT_END:
                self._event("text", text=(data.get("stt_output") or {}).get("text") or "")
            elif ev.type == PipelineEventType.ERROR:
                self._event("error", code=data.get("code"), message=data.get("message"))

        async def _run() -> None:
            try:
                await async_pipeline_from_audio_stream(
                    self.hass, context=Context(user_id=user_id), event_callback=_on_event,
                    stt_metadata=METADATA, stt_stream=_audio(),
                    start_stage=PipelineStage.STT, end_stage=PipelineStage.STT,
                )
            except asyncio.CancelledError:
                raise
            except Exception as err:  # noqa: BLE001 – Fehler ans Display
                _LOGGER.warning("Spracheingabe %s: %s", self.dev_id, err)
                self._event("error", code="failed", message=str(err))
            finally:
                self.end()

        self.task = self.hass.async_create_background_task(_run(), f"{DOMAIN} dictate {self.dev_id}")


def get(hass: HomeAssistant, dev_id: str, send) -> Dictation:
    store: dict[str, Dictation] = hass.data.setdefault(f"{DOMAIN}_dictate", {})
    d = store.get(dev_id)
    if d is None:
        d = store[dev_id] = Dictation(hass, dev_id, send)
    d.send = send
    return d
