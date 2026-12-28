"""Sprachantworten, Ansagen und Timer-Ende auf einem Lautsprecher (ab 3.2.8b8, App ab 3.4.7b8).

Je Display wählt man in ``voice`` einen ``speaker`` (media_player) und wohin der Ton geht:

- ``speaker_voice``: Antworten des Sprachassistenten und Ansagen (assist_satellite.announce / start_conversation)
  auf ``display`` (wie bisher), ``speaker`` oder ``both``. Die App bekommt die TTS-Adresse wie immer und schickt sie
  über ``hapanel/device/speaker`` hierher; die Antwort auf den Befehl kommt erst, wenn der Lautsprecher fertig ist.
  Danach hört das Display bei Rückfragen wieder zu. Schlägt das fehl (Lautsprecher nicht erreichbar), spielt die App
  selbst. So gilt das für den HA-Panel-Satelliten und den ESPHome-Modus gleich.
- ``speaker_timer``: Ende eines Timers (Sprache, lokal, Blueprint/Automation über die Timer-Liste) auf ``display``,
  ``speaker`` oder ``both``; ``speaker_timer_kind`` = ``tone`` (Gong), ``tts`` („Der Timer Pizza ist abgelaufen“) oder
  ``both``. Bei ``speaker`` klingelt das Display nicht – außer der Lautsprecher ist nicht erreichbar.

- ``speaker_chime`` (ab 3.2.8b9): Ankündigungston (Vorab-Gong) bei Music-Assistant-Playern: ``player`` (Einstellung
  des Players, wie bisher), ``off``, ``on`` oder (ab 3.2.8rc1) ``announce``: Gong nur bei Ansagen
  (assist_satellite.announce/start_conversation) und Timer-Ende, Sprachantworten ohne Gong. Dann läuft die Ausgabe über ``music_assistant.play_announcement``
  statt ``media_player.play_media``; ohne Gong beginnt die Antwort spürbar früher. Andere Player: ohne Wirkung.
  Lehnt Music Assistant ab, geht es wie bisher über ``play_media``.
- ``speaker_timer_chime`` (ab 3.2.8rc1): Gong vor dem Timer-Ende: ``follow`` (wie Ankündigungston bei einer Ansage),
  ``on`` oder ``off``.

Vorauswahl: Ohne eigene Wahl schlägt die Konfigseite den ersten Medienplayer des Musik-Schoners (``saver.media``) vor.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from homeassistant.const import STATE_PLAYING, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event

from .const import DOMAIN, STATIC_URL

_LOGGER = logging.getLogger(__name__)

TARGETS = ("display", "speaker", "both")
TIMER_KINDS = ("tone", "tts", "both")
CHIMES = ("player", "off", "on", "announce")
TIMER_CHIMES = ("follow", "on", "off")
MA_DOMAIN = "music_assistant"
TONE_URL = f"{STATIC_URL}/sounds/timer.mp3"
TONE_SECONDS = 3.6
START_WAIT = 5.0  # so lange warten, bis der Lautsprecher „playing“ meldet
MAX_PLAY = 300.0
END_SLACK = 10.0  # Puffer auf die Schätzung, wenn der Player kein Ende meldet
# Sprechtempo für die Schätzung, wenn der Lautsprecher keinen Zustand meldet (z. B. Ansage über laufender Musik)
SECONDS_PER_CHAR = 0.075

# „Der Timer … ist abgelaufen“ je HA-Sprache (die Ansage entsteht in HA, nicht in der App)
TIMER_TEXT = {
    "de": ("Der Timer {name} ist abgelaufen.", "Der Timer ist abgelaufen."),
    "en": ("The {name} timer is done.", "Your timer is done."),
    "fr": ("Le minuteur {name} est terminé.", "Le minuteur est terminé."),
    "nl": ("De timer {name} is afgelopen.", "De timer is afgelopen."),
    "es": ("El temporizador {name} ha terminado.", "El temporizador ha terminado."),
    "it": ("Il timer {name} è terminato.", "Il timer è terminato."),
    "pl": ("Minutnik {name} zakończył odliczanie.", "Minutnik zakończył odliczanie."),
    "sk": ("Časovač {name} skončil.", "Časovač skončil."),
}


def speaker_of(dev: dict[str, Any] | None) -> str:
    """Gewählter Lautsprecher des Displays (media_player.*) oder leer."""
    sp = str(((dev or {}).get("voice") or {}).get("speaker") or "")
    return sp if sp.startswith("media_player.") else ""


def suggestion(dev: dict[str, Any] | None) -> str:
    """Vorschlag für die Konfigseite: erster Medienplayer des Musik-Schoners."""
    for e in ((dev or {}).get("saver") or {}).get("media") or []:
        if isinstance(e, str) and e.startswith("media_player."):
            return e
    return ""


def chime_of(dev: dict[str, Any] | None) -> str:
    """Ankündigungston bei Music-Assistant-Playern (ab 3.2.8b9): player, off oder on."""
    c = ((dev or {}).get("voice") or {}).get("speaker_chime")
    return c if c in CHIMES else "player"


def chime_for(chime: str, announcement: bool) -> str:
    """Wirksamer Ankündigungston: ``announce`` = an bei Ansagen/Timer-Ende, aus bei Sprachantworten."""
    if chime == "announce":
        return "on" if announcement else "off"
    return chime


def timer_chime(dev: dict[str, Any] | None) -> str:
    """Gong vor dem Timer-Ende (ab 3.2.8rc1): ``follow`` = wie Ankündigungston (Ansage), sonst ``on``/``off``."""
    tc = ((dev or {}).get("voice") or {}).get("speaker_timer_chime")
    if tc in ("on", "off"):
        return tc
    return chime_for(chime_of(dev), True)


def is_announcing(hass: HomeAssistant, dev_id: str, dev: dict[str, Any] | None) -> bool:
    """Läuft gerade eine Ansage (assist_satellite.announce / start_conversation) über den Satelliten dieses Displays –
    HA-Panel-Satellit oder ESPHome-Gerät? Sonst ist es eine Sprachantwort. HA setzt dafür ``_is_announcing``."""
    from homeassistant.components.assist_satellite.const import DATA_COMPONENT
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er

    from . import esphome_voice

    component = hass.data.get(DATA_COMPONENT)
    if component is None:
        return False
    devices = set()
    if (own := dr.async_get(hass).async_get_device(identifiers={(DOMAIN, dev_id)})) is not None:
        devices.add(own.id)
    if (esp := esphome_voice.esphome_device(hass, dev)) is not None:
        devices.add(esp.id)
    ent_reg = er.async_get(hass)
    for device_id in devices:
        for entry in er.async_entries_for_device(ent_reg, device_id):
            if entry.domain == "assist_satellite" and (ent := component.get_entity(entry.entity_id)) is not None \
                    and getattr(ent, "_is_announcing", False):
                return True
    return False


def is_music_assistant(hass: HomeAssistant, entity_id: str) -> bool:
    """Gehört der Player zu Music Assistant (und gibt es dessen Ansage-Dienst)?"""
    from homeassistant.helpers import entity_registry as er

    entry = er.async_get(hass).async_get(entity_id) if entity_id else None
    return entry is not None and entry.platform == MA_DOMAIN and hass.services.has_service(MA_DOMAIN, "play_announcement")


def available(hass: HomeAssistant, entity_id: str) -> bool:
    st = hass.states.get(entity_id) if entity_id else None
    return st is not None and st.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)


def voice_target(dev: dict[str, Any] | None) -> str:
    v = (dev or {}).get("voice") or {}
    return v.get("speaker_voice") if v.get("speaker_voice") in TARGETS and speaker_of(dev) else "display"


def timer_target(dev: dict[str, Any] | None) -> str:
    v = (dev or {}).get("voice") or {}
    return v.get("speaker_timer") if v.get("speaker_timer") in TARGETS and speaker_of(dev) else "display"


def display_rings(hass: HomeAssistant, dev: dict[str, Any] | None) -> bool:
    """Klingelt das Display selbst beim Timer-Ende? Nein nur bei „Lautsprecher“ mit erreichbarem Lautsprecher."""
    return timer_target(dev) != "speaker" or not available(hass, speaker_of(dev))


def _estimate(text: str, fallback: float = 4.0) -> float:
    return max(2.0, min(60.0, len(text) * SECONDS_PER_CHAR + 1.5)) if text else fallback


async def _wait_done(hass: HomeAssistant, entity_id: str, was_playing: bool, estimate: float) -> None:
    """Warten, bis der Lautsprecher fertig ist: „playing“ und danach etwas anderes. Meldet er nichts (oder spielte er
    schon vorher, z. B. Ansage über Musik), reicht die geschätzte Dauer."""
    started = asyncio.Event()
    ended = asyncio.Event()

    @callback
    def _changed(event: Event) -> None:
        new = event.data.get("new_state")
        if new is None:
            return
        if new.state == STATE_PLAYING:
            started.set()
        elif started.is_set():
            ended.set()

    unsub = async_track_state_change_event(hass, [entity_id], _changed)
    try:
        if was_playing:
            await asyncio.sleep(estimate)
            return
        try:
            await asyncio.wait_for(started.wait(), START_WAIT)
        except TimeoutError:
            await asyncio.sleep(max(0.0, estimate - START_WAIT))
            return
        # Ende: anderer Zustand; sonst Dauer des Titels (media_duration, z. B. Music Assistant, Sonos, Cast) bzw.
        # Schätzung + Puffer – manche Player bleiben nach der Ansage auf „playing“ stehen
        st = hass.states.get(entity_id)
        duration = (st.attributes.get("media_duration") if st else None) or 0
        limit = float(duration) + 2 if isinstance(duration, (int, float)) and 0 < duration < MAX_PLAY else estimate + END_SLACK
        try:
            await asyncio.wait_for(ended.wait(), min(MAX_PLAY, limit))
        except TimeoutError:
            pass
    finally:
        unsub()


async def async_play(hass: HomeAssistant, entity_id: str, urls: list[str], text: str = "",
                     estimates: list[float] | None = None, chime: str = "player") -> None:
    """Adressen nacheinander auf dem Lautsprecher abspielen und warten, bis er fertig ist.

    Relative Adressen (TTS-Proxy, statische Dateien) macht HA absolut. Kann der Player Ansagen
    (MEDIA_ANNOUNCE), läuft es als Ansage: Musik wird leiser bzw. unterbrochen und läuft danach weiter.
    ``chime`` off/on bei Music-Assistant-Playern: über music_assistant.play_announcement mit/ohne Vorab-Gong.
    Fehler (nicht erreichbar, Dienst lehnt ab) gehen als HomeAssistantError an den Aufrufer."""
    from homeassistant.components.media_player import (
        MediaPlayerEntityFeature,
        async_process_play_media_url,
    )
    from homeassistant.exceptions import HomeAssistantError

    st = hass.states.get(entity_id)
    if st is None or st.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
        raise HomeAssistantError(f"{entity_id} is not available")
    announce = bool(int(st.attributes.get("supported_features") or 0) & MediaPlayerEntityFeature.MEDIA_ANNOUNCE)
    use_ma = chime in ("off", "on") and is_music_assistant(hass, entity_id)
    for i, url in enumerate(u for u in urls if u):
        was_playing = (cur := hass.states.get(entity_id)) is not None and cur.state == STATE_PLAYING
        media = async_process_play_media_url(hass, url)
        est = estimates[i] if estimates and i < len(estimates) else _estimate(text if i == len(urls) - 1 else "")
        # Zuhören schon vor dem Abspielen: Music Assistant kehrt bei play_announcement evtl. erst nach der Ansage zurück
        waiter = hass.async_create_task(_wait_done(hass, entity_id, was_playing, est))
        await asyncio.sleep(0)  # Zustands-Abo steht, bevor der Player loslegt
        try:
            if use_ma:
                try:
                    await hass.services.async_call(MA_DOMAIN, "play_announcement", {
                        "entity_id": entity_id, "url": media, "use_pre_announce": chime == "on"}, blocking=True)
                    await waiter
                    continue
                except Exception as err:  # noqa: BLE001 – Rückfall auf den bisherigen Weg
                    _LOGGER.info("Music-Assistant-Ansage auf %s nicht möglich, nehme play_media: %s", entity_id, err)
                    use_ma = False
            data: dict[str, Any] = {"entity_id": entity_id, "media_content_type": "music", "media_content_id": media}
            if announce:
                data["announce"] = True
            await hass.services.async_call("media_player", "play_media", data, blocking=True)
            await waiter
        finally:
            if not waiter.done():
                waiter.cancel()


def _pipeline_tts(hass: HomeAssistant, dev_id: str) -> tuple[str, str, dict[str, Any]] | None:
    """TTS-Dienst, Sprache und Stimme des Assistenten dieses Displays (sonst des bevorzugten Assistenten)."""
    try:
        from homeassistant.components import assist_pipeline
        from homeassistant.components.assist_pipeline.select import get_chosen_pipeline
    except ImportError:
        return None
    pipeline_id = None
    try:
        pipeline_id = get_chosen_pipeline(hass, DOMAIN, dev_id)
    except Exception:  # noqa: BLE001 – Auswahl fehlt (ESPHome-Modus, Sprache aus): bevorzugter Assistent
        pipeline_id = None
    try:
        p = assist_pipeline.async_get_pipeline(hass, pipeline_id)
    except Exception:  # noqa: BLE001
        return None
    if not p.tts_engine:
        return None
    return p.tts_engine, p.tts_language or p.language, ({"voice": p.tts_voice} if p.tts_voice else {})


async def _tts_url(hass: HomeAssistant, dev_id: str, entity_id: str, message: str) -> str | None:
    from homeassistant.components import media_source, tts

    found = _pipeline_tts(hass, dev_id)
    if found is None:
        return None
    engine, language, options = found
    mid = tts.generate_media_source_id(hass, message, engine, language, options)
    media = await media_source.async_resolve_media(hass, mid, entity_id)
    return media.url


def timer_text(hass: HomeAssistant, name: str) -> str:
    lang = (hass.config.language or "en").split("-")[0]
    with_name, without = TIMER_TEXT.get(lang, TIMER_TEXT["en"])
    return with_name.format(name=name) if name else without


async def async_timer_end(hass: HomeAssistant, hub: Any, dev_id: str, name: str) -> bool:
    """Timer-Ende auf dem Lautsprecher des Displays (falls so eingestellt). True = gespielt."""
    dev = hub.devices.get(dev_id) if hub else None
    if timer_target(dev) == "display":
        return False
    entity_id = speaker_of(dev)
    if not available(hass, entity_id):
        _LOGGER.info("Timer-Ende %s: Lautsprecher %s nicht erreichbar, Display klingelt", dev_id, entity_id)
        return False
    kind = str(((dev or {}).get("voice") or {}).get("speaker_timer_kind") or "tone")
    urls: list[str] = []
    est: list[float] = []
    if kind in ("tone", "both"):
        urls.append(TONE_URL)
        est.append(TONE_SECONDS)
    message = timer_text(hass, name)
    if kind in ("tts", "both"):
        try:
            if url := await _tts_url(hass, dev_id, entity_id, message):
                urls.append(url)
                est.append(_estimate(message))
        except Exception as err:  # noqa: BLE001 – TTS-Fehler: wenigstens der Gong
            _LOGGER.warning("Timer-Ansage für %s nicht möglich: %s", dev_id, err)
        if len(urls) == 0:
            urls.append(TONE_URL)
            est.append(TONE_SECONDS)
    try:
        await async_play(hass, entity_id, urls, message, est, timer_chime(dev))
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Timer-Ende auf %s nicht abspielbar: %s", entity_id, err)
        return False
    return True


async def async_test(hass: HomeAssistant, hub: Any, dev_id: str, entity_id: str) -> None:
    """Knopf „Testen“ der Konfigseite: Gong und kurze Ansage auf dem gewählten Lautsprecher."""
    urls = [TONE_URL]
    est = [TONE_SECONDS]
    lang = (hass.config.language or "en").split("-")[0]
    message = {"de": "Hier spricht HA Panel.", "fr": "Ici HA Panel.", "nl": "Hier is HA Panel.", "es": "Aquí HA Panel.",
               "it": "Qui HA Panel.", "pl": "Tu HA Panel.", "sk": "Tu je HA Panel."}.get(lang, "This is HA Panel.")
    try:
        if url := await _tts_url(hass, dev_id, entity_id, message):
            urls.append(url)
            est.append(_estimate(message))
    except Exception as err:  # noqa: BLE001
        _LOGGER.info("Lautsprecher-Test ohne Ansage: %s", err)
    chime = chime_for(chime_of(hub.devices.get(dev_id) if hub else None), True)
    await async_play(hass, entity_id, urls, message, est, chime)
