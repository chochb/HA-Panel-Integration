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

from . import timer_sounds
from .const import DOMAIN, STATIC_URL

_LOGGER = logging.getLogger(__name__)

TARGETS = ("display", "speaker", "both")
TIMER_KINDS = ("tone", "tts", "both")
CHIMES = ("player", "off", "on", "announce")
TIMER_CHIMES = ("follow", "on", "off")
MA_DOMAIN = "music_assistant"
TONE_URL = f"{STATIC_URL}/sounds/gong.mp3"
TONE_SECONDS = 3.6
CHIME_SECONDS = 2.5  # Music-Assistant-Gong vor einer Ansage (announce.mp3 2,13 s + Puffer)
GRACE_MA = 5.0  # Music Assistant wechselt die Warteschlange mit kurzem Zwischenzustand
GRACE = 2.0  # so lange nach dem Start zählt ein Wechsel weg von „playing“ nicht als Stopp (Player sortieren sich noch)
DATA_RINGS = f"{DOMAIN}_speaker_rings"
DATA_VOLUME = f"{DOMAIN}_speaker_ring_volume"  # entity_id → [Lautstärke vorher, laufende Klingeln]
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


def ring_volume(dev: dict[str, Any] | None) -> int:
    """Klingellautstärke am Lautsprecher in % (ab 3.2.8rc3); 0 = Lautstärke des Players lassen."""
    try:
        return max(0, min(100, int(((dev or {}).get("voice") or {}).get("speaker_ring_volume") or 0)))
    except (TypeError, ValueError):
        return 0


async def _set_volume(hass: HomeAssistant, entity_id: str, pct: int) -> bool:
    """Lautsprecher fürs Klingeln auf ``pct`` % stellen; die Lautstärke davor merken (je Player einmal, auch wenn
    mehrere Timer gleichzeitig klingeln). False = nichts verstellt (Player lassen, keine Lautstärke bekannt)."""
    from homeassistant.components.media_player import MediaPlayerEntityFeature

    st = hass.states.get(entity_id)
    if not pct or st is None:
        return False
    level = st.attributes.get("volume_level")
    if not isinstance(level, (int, float)) or \
            not int(st.attributes.get("supported_features") or 0) & MediaPlayerEntityFeature.VOLUME_SET:
        return False
    vols: dict[str, list[float]] = hass.data.setdefault(DATA_VOLUME, {})
    if (entry := vols.get(entity_id)) is not None:
        entry[1] += 1
    else:
        vols[entity_id] = [float(level), 1]
    try:
        await hass.services.async_call("media_player", "volume_set", {
            "entity_id": entity_id, "volume_level": pct / 100}, blocking=True)
    except Exception as err:  # noqa: BLE001
        _LOGGER.info("Klingellautstärke auf %s nicht setzbar: %s", entity_id, err)
    return True


async def _restore_volume(hass: HomeAssistant, entity_id: str) -> None:
    """Lautstärke von vor dem Klingeln zurück, sobald das letzte Klingeln auf dem Player endet – egal wie
    (ausgeklingelt, am Display/per Sprache bestätigt, Siri-Stopp, Fehler). Vor dem Fortsetzen der Musik."""
    vols: dict[str, list[float]] = hass.data.setdefault(DATA_VOLUME, {})
    entry = vols.get(entity_id)
    if entry is None:
        return
    entry[1] -= 1
    if entry[1] > 0:
        return
    vols.pop(entity_id, None)
    try:
        await hass.services.async_call("media_player", "volume_set", {
            "entity_id": entity_id, "volume_level": entry[0]}, blocking=True)
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Lautstärke auf %s nicht zurückgestellt: %s", entity_id, err)


def timer_chime(dev: dict[str, Any] | None) -> str:
    """Gong von Music Assistant vor dem Timer-Ende. Ab 3.2.8rc2 keiner: der Klingelton ist der Hinweis
    („Gong vor Timer-Ende“ entfällt). Nur die reine Ansage ohne Klingelton folgt dem Ankündigungston."""
    v = (dev or {}).get("voice") or {}
    if v.get("speaker_timer_kind") != "tts":
        return "off"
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


def speaker_ring_seconds(hass: HomeAssistant, dev: dict[str, Any] | None) -> int:
    """Wie lange der Lautsprecher beim Timer-Ende etwa klingelt (0 = gar nicht). Geht als ``speaker_ring_s`` in die
    Ablaufmeldung: die App hört solange auf „Stopp“, auch wenn das Display selbst still ist (ab 3.2.8rc3)."""
    if timer_target(dev) == "display" or not available(hass, speaker_of(dev)):
        return 0
    v = (dev or {}).get("voice") or {}
    tone = str(v.get("timer_sound") or "default")
    secs = timer_sounds.ring_length(tone, str(v.get("timer_ring") or "short"))
    return int(min(MAX_PLAY, secs + 15))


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


# Timer eines anderen Displays (ab 3.2.8rc3): Raum im Satz („Der Timer Pizza im Bad ist abgelaufen.“). {where} =
# Ortsangabe; nur Deutsch bildet die Präposition aus dem Raumnamen, sonst neutral „im Raum …“ je Sprache.
ROOM_TEXT = {
    "de": ("Der Timer {name} {where} ist abgelaufen.", "Der Timer {where} ist abgelaufen."),
    "en": ("The {name} timer {where} is done.", "The timer {where} is done."),
    "fr": ("Le minuteur {name} {where} est terminé.", "Le minuteur {where} est terminé."),
    "nl": ("De timer {name} {where} is afgelopen.", "De timer {where} is afgelopen."),
    "es": ("El temporizador {name} {where} ha terminado.", "El temporizador {where} ha terminado."),
    "it": ("Il timer {name} {where} è terminato.", "Il timer {where} è terminato."),
    "pl": ("Minutnik {name} {where} zakończył odliczanie.", "Minutnik {where} zakończył odliczanie."),
    "sk": ("Časovač {name} {where} skončil.", "Časovač {where} skončil."),
}
ROOM_NEUTRAL = {
    "de": "im Raum {room}", "en": "in the {room}", "fr": "de la pièce {room}", "nl": "in de ruimte {room}",
    "es": "de la habitación {room}", "it": "della stanza {room}", "pl": "w pomieszczeniu {room}",
    "sk": "v miestnosti {room}",
}
# Deutsch: Präposition am Wortende des Raumnamens (Komposita: „Badezimmer“, „Waschküche“); sonst neutral
_DE_PREP = (
    ("in der", ("küche", "kueche", "diele", "garage", "halle", "werkstatt", "sauna", "kammer", "loggia", "stube",
                "wohnung", "bibliothek", "veranda", "lounge", "ecke", "nische")),
    ("auf der", ("terrasse", "galerie", "empore")),
    ("auf dem", ("balkon", "dachboden", "speicher")),
    ("im", ("zimmer", "bad", "badezimmer", "büro", "buero", "flur", "keller", "garten", "gang", "studio", "atelier",
            "geschoss", "wc", "klo", "haus", "raum", "eingang", "foyer", "treppenhaus", "schlafzimmer", "office",
            "wintergarten", "esszimmer", "hobbyraum", "gästezimmer", "ankleide", "kinderzimmer", "labor")),
)


def room_where(lang: str, room: str) -> str:
    """Ortsangabe für die Ansage („im Bad“, „in der Küche“, „in the Kitchen“); unsicher → neutrale Form."""
    room = room.strip()
    if lang == "de":
        last = room.lower().split()[-1] if room.split() else ""
        for prep, ends in _DE_PREP:
            if any(last.endswith(e) for e in ends):
                return f"{prep} {room}"
    if lang == "en" and ("'" in room or "’" in room):
        return f"in {room}"  # „Emma's room“ ohne „the“
    return ROOM_NEUTRAL.get(lang, ROOM_NEUTRAL["en"]).format(room=room)


def timer_text(hass: HomeAssistant, name: str, room: str = "") -> str:
    lang = (hass.config.language or "en").split("-")[0]
    if room.strip():
        with_name, without = ROOM_TEXT.get(lang, ROOM_TEXT["en"])
        where = room_where(lang if lang in ROOM_TEXT else "en", room)
        return with_name.format(name=name, where=where) if name else without.format(where=where)
    with_name, without = TIMER_TEXT.get(lang, TIMER_TEXT["en"])
    return with_name.format(name=name) if name else without


async def _tts_message_url(hass: HomeAssistant, dev_id: str, entity_id: str, message: str) -> str | None:
    try:
        return await _tts_url(hass, dev_id, entity_id, message)
    except Exception as err:  # noqa: BLE001 – TTS-Fehler: wenigstens der Ton
        _LOGGER.warning("Timer-Ansage für %s nicht möglich: %s", dev_id, err)
        return None


def _ffmpeg(hass: HomeAssistant) -> str:
    try:
        from homeassistant.components.ffmpeg import get_ffmpeg_manager

        return get_ffmpeg_manager(hass).binary
    except Exception:  # noqa: BLE001 – ffmpeg-Integration nicht geladen
        return "ffmpeg"


async def _mixed_ring(hass: HomeAssistant, dev_id: str, entity_id: str, message: str, tone: str,
                      ring: str) -> tuple[str, float] | None:
    """Klingeln mit Ansage darüber (timer_sounds.async_mix) → (Adresse, Länge); None = wie bisher nacheinander."""
    from homeassistant.components import tts

    try:
        found = _pipeline_tts(hass, dev_id)
        if found is None:
            return None
        engine, language, options = found
        _ext, speech = await tts.async_get_media_source_audio(
            hass, tts.generate_media_source_id(hass, message, engine, language, options))
        body = await timer_sounds.async_mix(_ffmpeg(hass), await hass.async_add_executor_job(
            timer_sounds.ring_bytes, tone, ring), speech)
    except Exception as err:  # noqa: BLE001 – dann Ansage und Klingeln nacheinander
        _LOGGER.info("Timer-Ende %s: Mischen nicht möglich (%s), Ansage vor dem Klingeln", entity_id, err)
        return None
    return timer_sounds.store_mix(body), timer_sounds.mix_seconds(body)


class _Ring:
    """Ein klingelnder Lautsprecher (je Ablaufmeldung, Schlüssel = deren tag)."""

    def __init__(self, entity_id: str, was_playing: bool, resume: str = "") -> None:
        self.entity_id = entity_id
        self.was_playing = was_playing
        self.resume = resume  # Music Assistant: vorher gespielter Inhalt, kommt danach wieder (ab 3.2.8rc3)
        self.cancelled = asyncio.Event()


def _rings(hass: HomeAssistant) -> dict[str, list[_Ring]]:
    return hass.data.setdefault(DATA_RINGS, {})


def ringing(hass: HomeAssistant, tag: str) -> bool:
    return bool(_rings(hass).get(tag))


@callback
def cancel_ring(hass: HomeAssistant, tag: str) -> None:
    """Klingeln auf dem Lautsprecher beenden (Meldung bestätigt: Display, Sprache, anderer Lautsprecher)."""
    for ring in _rings(hass).get(tag, []):
        if not ring.cancelled.is_set():
            ring.cancelled.set()
            hass.async_create_task(_stop_player(hass, ring))


async def _stop_player(hass: HomeAssistant, ring: _Ring) -> None:
    """Lautsprecher anhalten. Lief vorher Musik (Klingeln als Ansage darüber), geht sie danach weiter."""
    try:
        await hass.services.async_call("media_player", "media_stop", {"entity_id": ring.entity_id}, blocking=True)
        if ring.resume:
            await asyncio.sleep(1.0)
            await _resume(hass, ring)
        elif ring.was_playing:
            await asyncio.sleep(1.0)
            await hass.services.async_call("media_player", "media_play", {"entity_id": ring.entity_id}, blocking=True)
    except Exception as err:  # noqa: BLE001
        _LOGGER.info("Klingeln auf %s nicht anhaltbar: %s", ring.entity_id, err)


async def _resume(hass: HomeAssistant, ring: _Ring) -> None:
    """Music Assistant: das vor dem Klingeln Gespielte wieder starten (Klingeln lief in der Warteschlange)."""
    try:
        await hass.services.async_call("media_player", "play_media", {
            "entity_id": ring.entity_id, "media_content_id": ring.resume, "media_content_type": "music",
            "enqueue": "play"}, blocking=True)
    except Exception as err:  # noqa: BLE001
        _LOGGER.info("Musik auf %s nicht fortsetzbar: %s", ring.entity_id, err)


async def async_ring(hass: HomeAssistant, entity_id: str, url: str, length: float, tag: str, chime: str = "off",
                     volume: int = 0) -> str:
    """Klingel-Stream (``length`` s) auf dem Lautsprecher. Ergebnis: ``done`` (ausgeklingelt), ``stopped`` (am
    Lautsprecher gestoppt, z. B. Siri „Stopp“ am HomePod oder Taste am Gerät) oder ``cancelled`` (anderswo bestätigt).

    Erkannt wird der Stopp am Zustand: wechselt der Player nach dem Start (+ GRACE) vor dem Ende weg von „playing“
    (pausiert, aus, bereit), hat ihn jemand angehalten. Meldet der Player gar keinen Zustand, klingelt es einfach aus.

    Music-Assistant-Player klingeln ab 3.2.8rc3 in der Warteschlange (enqueue „play“) statt als Ansage: eine
    MA-Ansage hält die Wiedergabe-Sperre des Players bis zu ihrem Ende – Stopp (Display, Sprache) und Siri am HomePod
    wirken dort erst danach. Lief vorher Musik, startet sie danach wieder (``_resume``).

    ``volume`` (ab 3.2.8rc3, „Klingellautstärke“): Player solange auf diesen Wert, danach zurück (``_restore_volume``
    im finally, also nach jedem Ende); 0 = Lautstärke des Players."""
    from homeassistant.components.media_player import MediaPlayerEntityFeature, async_process_play_media_url
    from homeassistant.exceptions import HomeAssistantError

    st = hass.states.get(entity_id)
    if st is None or st.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
        raise HomeAssistantError(f"{entity_id} is not available")
    ma = is_music_assistant(hass, entity_id)
    was_playing = st.state == STATE_PLAYING
    ring = _Ring(entity_id, was_playing, str(st.attributes.get("media_content_id") or "") if ma and was_playing else "")
    grace = GRACE_MA if ma else GRACE
    _rings(hass).setdefault(tag, []).append(ring)
    started = asyncio.Event()
    stopped = asyncio.Event()
    t0 = [0.0]
    loop = asyncio.get_running_loop()

    @callback
    def _changed(event: Event) -> None:
        new = event.data.get("new_state")
        if new is None:
            return
        if new.state == STATE_PLAYING:
            if not started.is_set():
                t0[0] = loop.time()
                started.set()
        elif (started.is_set() or ring.was_playing) and loop.time() - t0[0] >= grace \
                and loop.time() - t0[0] < length - 1.5:
            stopped.set()

    unsub = async_track_state_change_event(hass, [entity_id], _changed)
    resume = False
    vol_set = False
    try:
        vol_set = await _set_volume(hass, entity_id, volume)
        data: dict[str, Any] = {"entity_id": entity_id, "media_content_type": "music",
                                "media_content_id": async_process_play_media_url(hass, url)}
        if ma:
            data["enqueue"] = "play"
        elif int(st.attributes.get("supported_features") or 0) & MediaPlayerEntityFeature.MEDIA_ANNOUNCE:
            data["announce"] = True
        t0[0] = loop.time()
        if ring.was_playing:
            started.set()
        if chime == "on" and ma and not was_playing:
            # Gong von Music Assistant davor; nicht blockieren (MA kehrt erst nach der Ansage zurück)
            length += CHIME_SECONDS
            hass.async_create_task(hass.services.async_call(MA_DOMAIN, "play_announcement", {
                "entity_id": entity_id, "url": data["media_content_id"], "use_pre_announce": True}, blocking=True))
        else:
            await hass.services.async_call("media_player", "play_media", data, blocking=True)
        waits = {asyncio.ensure_future(stopped.wait()): "stopped", asyncio.ensure_future(ring.cancelled.wait()): "cancelled"}
        done, pending = await asyncio.wait(waits, timeout=min(MAX_PLAY * 2, length + END_SLACK),
                                           return_when=asyncio.FIRST_COMPLETED)
        for f in pending:
            f.cancel()
        if ring.cancelled.is_set():
            return "cancelled"  # _stop_player hält an und setzt fort
        result = waits[next(iter(done))] if done else "done"
        resume = bool(ring.resume)
        return result
    finally:
        unsub()
        if vol_set:
            await _restore_volume(hass, entity_id)
        if resume:
            hass.async_create_task(_resume(hass, ring))
        lst = _rings(hass).get(tag, [])
        if ring in lst:
            lst.remove(ring)
        if not lst:
            _rings(hass).pop(tag, None)


async def async_timer_end(hass: HomeAssistant, hub: Any, dev_id: str, name: str, tag: str = "", room: str = "") -> str:
    """Timer-Ende auf dem Lautsprecher des Displays (falls so eingestellt).

    Ergebnis: ``""`` (nicht gespielt), ``done``, ``stopped`` (am Lautsprecher gestoppt) oder ``cancelled``.
    Ab 3.2.8rc2 klingelt der Lautsprecher mit dem Ton und der Klingeldauer des Displays (Dateitöne, sonst Gong).
    ``room`` (Timer eines anderen Displays, „Raum ansagen“): Ansage mit Raum davor, auch wenn sonst nur der Ton käme."""
    dev = hub.devices.get(dev_id) if hub else None
    if timer_target(dev) == "display":
        return ""
    entity_id = speaker_of(dev)
    if not available(hass, entity_id):
        _LOGGER.info("Timer-Ende %s: Lautsprecher %s nicht erreichbar, Display klingelt", dev_id, entity_id)
        return ""
    v = (dev or {}).get("voice") or {}
    kind = str(v.get("speaker_timer_kind") or "tone")
    if room and kind == "tone":
        kind = "both"
    tone = str(v.get("timer_sound") or "default")
    ring = str(v.get("timer_ring") or "short")
    message = timer_text(hass, name, room)
    vol = ring_volume(dev)
    try:
        if kind == "both" and tone != "custom":
            # ab 3.2.8rc2: erst klingeln, die Ansage kommt dazu und das Klingeln wird solange leiser (ein Stream)
            if mixed := await _mixed_ring(hass, dev_id, entity_id, message, tone, ring):
                url, length = mixed
                return await async_ring(hass, entity_id, url, length, tag or f"_{dev_id}", "off", vol)
        if kind in ("tts", "both"):
            url = await _tts_message_url(hass, dev_id, entity_id, message)
            if url:
                await async_play(hass, entity_id, [url], message, [_estimate(message)], timer_chime(dev))
            elif kind == "tts":
                kind = "tone"  # ohne TTS wenigstens der Ton
        if kind == "tts":
            return "done"
        if tone == "custom" and (own := timer_sounds.custom_url(v)):
            return await _ring_custom(hass, entity_id, own, ring, tag, vol)
        return await async_ring(hass, entity_id, timer_sounds.ring_url(tone, ring), timer_sounds.ring_length(tone, ring),
                                tag or f"_{dev_id}", "off" if kind == "both" else timer_chime(dev), vol)
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Timer-Ende auf %s nicht abspielbar: %s", entity_id, err)
        return ""


async def _ring_custom(hass: HomeAssistant, entity_id: str, url: str, ring: str, tag: str, volume: int = 0) -> str:
    """Eigene Tondatei: einzeln wiederholen (Länge unbekannt – je Durchgang warten, bis der Player fertig ist).
    Ein Stopp am Lautsprecher ist hier nicht erkennbar; bestätigen am Display oder per Sprache beendet es."""
    st = hass.states.get(entity_id)
    ring_obj = _Ring(entity_id, st is not None and st.state == STATE_PLAYING)
    _rings(hass).setdefault(tag, []).append(ring_obj)
    secs = timer_sounds.ring_seconds(ring)
    loop = asyncio.get_running_loop()
    end = loop.time() + (secs or 0)
    times = 0
    vol_set = False
    try:
        vol_set = await _set_volume(hass, entity_id, volume)
        while not ring_obj.cancelled.is_set():
            await async_play(hass, entity_id, [url])
            times += 1
            if (secs is None and times >= timer_sounds.SHORT_TIMES) or (secs is not None and loop.time() >= end):
                return "done"
            await asyncio.sleep(timer_sounds.GAP_SECONDS)
        return "cancelled"
    finally:
        if vol_set:
            await _restore_volume(hass, entity_id)
        lst = _rings(hass).get(tag, [])
        if ring_obj in lst:
            lst.remove(ring_obj)
        if not lst:
            _rings(hass).pop(tag, None)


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


async def async_preview_tone(hass: HomeAssistant, hub: Any, dev_id: str, entity_id: str, tone: str) -> None:
    """ab 3.2.8rc2: Timer-Ton einmal auf dem Lautsprecher (Dateiton, eigene Datei, sonst Gong)."""
    dev = hub.devices.get(dev_id) if hub else None
    if tone == "custom":
        url = timer_sounds.custom_url((dev or {}).get("voice") or {})
        if url:
            await async_play(hass, entity_id, [url])
            return
    await async_play(hass, entity_id, [timer_sounds.file_url(tone)], "", [timer_sounds.tone_seconds(timer_sounds.speaker_tone(tone))])
