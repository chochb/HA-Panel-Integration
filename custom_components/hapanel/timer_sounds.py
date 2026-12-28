"""Klingeltöne und Klingeldauer am Timer-Ende (ab 3.2.8rc2, App ab 3.4.7rc1).

Töne (``voice.timer_sound``):

- ``off`` / ``default`` (Systemton) / ``alarm`` (Wecker) und die in der App erzeugten Töne ``blip``, ``chime``,
  ``computer``, ``robot``, ``click`` – nur am Display. Auf dem Lautsprecher spielt dafür der Gong.
- Klingeltöne als Dateien (``FILE_TONES``): am Display (in der App enthalten) und auf dem Lautsprecher gleich.
  Herkunft und Lizenz: ``frontend/sounds/LICENSES.md`` (Android Open Source Project, Apache 2.0; Voice PE, CC BY 4.0).
- ``custom``: eigene Tondatei aus HA (``voice.timer_sound_url``, z. B. ``/local/klingel.mp3``).

Klingeldauer (``voice.timer_ring``): ``short`` (3×) oder eine Dauer in Sekunden, ``until_confirmed`` = 10 min.
Der Lautsprecher bekommt die Wiederholungen als EIN Stream (``RingView``: Ton + 1 s Pause, aneinandergehängt), damit
Musik nur einmal unterbrochen wird und ein Stopp am Lautsprecher (z. B. Siri am HomePod) das ganze Klingeln beendet.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from aiohttp import web

from homeassistant.components.http import HomeAssistantView

from .const import STATIC_URL

SOUNDS_DIR = Path(__file__).parent / "frontend" / "sounds"
# Dateitöne: Kennung → Länge in s (MP3 44,1 kHz mono 128 kbit/s CBR ohne ID3/Xing, damit sie sich aneinanderhängen lassen)
FILE_TONES: dict[str, float] = {
    "oxygen": 2.12, "osmium": 2.48, "cesium": 2.12, "timing": 3.97, "scandium": 3.97, "departure": 2.12,
    "helium": 8.88, "carbon": 5.98, "platinum": 6.77, "argon": 7.03, "voice_pe": 2.77,
}
GONG = "gong"
GONG_SECONDS = 3.63
GAP_SECONDS = 1.04  # silence.mp3
DISPLAY_TONES = ("off", "default", "alarm", "blip", "chime", "computer", "robot", "click")
SOUNDS = (*DISPLAY_TONES, *FILE_TONES, "custom")
# Klingeldauer: Kennung → Sekunden (None = 3× kurz)
RINGS: dict[str, int | None] = {"short": None, "30s": 30, "1m": 60, "2m": 120, "5m": 300, "until_confirmed": 600}
SHORT_TIMES = 3
RING_URL = "/api/hapanel/ring"


def ring_seconds(ring: str | None) -> int | None:
    """Klingeldauer in s, None = 3× kurz (auch für unbekannte Werte)."""
    return RINGS.get(str(ring or "short"))


def tone_seconds(tone: str) -> float:
    return FILE_TONES.get(tone, GONG_SECONDS)


def speaker_tone(tone: str | None) -> str:
    """Ton für den Lautsprecher: Dateiton wie am Display, sonst der Gong."""
    return tone if tone in FILE_TONES else GONG


def repeats(tone: str, ring: str | None) -> int:
    """Wie oft der Ton für diese Klingeldauer spielt (mindestens 1)."""
    secs = ring_seconds(ring)
    if secs is None:
        return SHORT_TIMES
    return max(1, round(secs / (tone_seconds(tone) + GAP_SECONDS)))


def ring_url(tone: str, ring: str | None) -> str:
    """Adresse des Klingel-Streams (relativ, HA macht sie für den Lautsprecher absolut)."""
    tone = speaker_tone(tone)
    return f"{RING_URL}/{tone}/{repeats(tone, ring)}.mp3"


def ring_bytes(tone: str, ring: str | None) -> bytes:
    tone = speaker_tone(tone)
    return _build(tone, repeats(tone, ring))


def ring_length(tone: str, ring: str | None) -> float:
    tone = speaker_tone(tone)
    return repeats(tone, ring) * (tone_seconds(tone) + GAP_SECONDS)


def file_url(tone: str) -> str:
    return f"{STATIC_URL}/sounds/{speaker_tone(tone)}.mp3"


def custom_url(cfg: dict[str, Any]) -> str:
    """Eigene Tondatei (nur /local/…, /media/… oder http(s)); sonst leer."""
    url = str(cfg.get("timer_sound_url") or "").strip()
    return url if url.startswith(("/local/", "/media/", "http://", "https://")) else ""


def display_data(cfg: dict[str, Any], sound: str | None = None) -> dict[str, Any]:
    """Ton-Schlüssel der Ablaufmeldung für die App: sound, sound_repeat (ältere Apps), sound_ring_s, sound_url."""
    sound = str(sound if sound is not None else cfg.get("timer_sound") or "default")
    if sound not in SOUNDS:
        sound = "default"
    ring = str(cfg.get("timer_ring") or "short")
    secs = ring_seconds(ring)
    out: dict[str, Any] = {
        "sound": False if sound == "off" else (True if sound == "default" else sound),
        # ältere Apps (bis 3.4.7) wiederholen alle 3 s
        "sound_repeat": SHORT_TIMES if secs is None else max(1, min(200, secs // 3)),
    }
    if secs is not None:
        out["sound_ring_s"] = secs
    if sound == "custom":
        url = custom_url(cfg)
        if url:
            out["sound_url"] = url
        else:
            out["sound"] = True
    return out


class RingView(HomeAssistantView):
    """Klingel-Stream für Lautsprecher: Ton + Pause, ``count``-mal hintereinander (ohne Anmeldung – Lautsprecher
    holen die Adresse selbst ab; es sind nur die mitgelieferten Töne erreichbar)."""

    url = RING_URL + "/{tone}/{count}.mp3"
    name = "api:hapanel:ring"
    requires_auth = False

    async def get(self, request: web.Request, tone: str, count: str) -> web.Response:
        if tone != GONG and tone not in FILE_TONES:
            raise web.HTTPNotFound
        try:
            n = int(count)
        except ValueError as err:
            raise web.HTTPNotFound from err
        if not 1 <= n <= 400:
            raise web.HTTPNotFound
        hass = request.app["hass"]
        body = await hass.async_add_executor_job(_build, tone, n)
        return web.Response(body=body, content_type="audio/mpeg", headers={"Cache-Control": "no-store"})


_CACHE: dict[str, bytes] = {}


def _read(name: str) -> bytes:
    if name not in _CACHE:
        _CACHE[name] = (SOUNDS_DIR / f"{name}.mp3").read_bytes()
    return _CACHE[name]


def _build(tone: str, count: int) -> bytes:
    part = _read(tone) + _read("silence")
    return part * count


# --- ab 3.2.8rc2: Klingeln mit Ansage darüber (Christoph: erst klingeln, die Ansage kommt dazu, das Klingeln wird
# solange leiser). Ein Stream – so bleibt es eine Wiedergabe und ein Stopp am Lautsprecher beendet beides. ---
MIX_URL = "/api/hapanel/ring_mix"
SPEECH_DELAY = 1.5  # s nach Klingelbeginn
_MIXES: dict[str, bytes] = {}
_MAX_MIXES = 8


def mix_filter(delay: float = SPEECH_DELAY) -> str:
    """ffmpeg-Filter: Eingang 0 = Klingeln, 1 = Ansage. Die Ansage steuert per Sidechain die Lautstärke des
    Klingelns (wie Ducking bei Navigationsansagen, gemessen etwa −16 dB), danach beide gemischt; Länge = die
    längere Spur (``apad``: die Sidechain endet sonst mit der Ansage und schneidet das Klingeln ab)."""
    ms = int(delay * 1000)
    fmt = "aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=mono"
    return (f"[0:a]{fmt}[r];[1:a]{fmt},adelay={ms}:all=1,asplit=2[sc0][v];[sc0]apad[sc];"
            f"[r][sc]sidechaincompress=threshold=0.005:ratio=20:attack=20:release=400:level_sc=1:mix=1[dk];"
            f"[dk][v]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[out]")


async def async_mix(ffmpeg: str, ring: bytes, speech: bytes) -> bytes:
    """Klingeln + Ansage zu einem MP3 (128 kbit/s CBR, damit die Länge aus der Größe folgt)."""
    import asyncio
    import tempfile

    loop = asyncio.get_running_loop()
    tmp = await loop.run_in_executor(None, tempfile.mkdtemp)
    try:
        rp, sp = Path(tmp) / "ring.mp3", Path(tmp) / "speech"
        await loop.run_in_executor(None, rp.write_bytes, ring)
        await loop.run_in_executor(None, sp.write_bytes, speech)
        proc = await asyncio.create_subprocess_exec(
            ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(rp), "-i", str(sp),
            "-filter_complex", mix_filter(), "-map", "[out]", "-ac", "1", "-ar", "44100",
            "-c:a", "libmp3lame", "-b:a", "128k", "-f", "mp3", "pipe:1",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        out, err = await asyncio.wait_for(proc.communicate(), 30)
    finally:
        import shutil

        await loop.run_in_executor(None, shutil.rmtree, tmp, True)
    if proc.returncode or not out:
        raise RuntimeError(f"ffmpeg {proc.returncode}: {err.decode(errors='replace')[:200]}")
    return out


def mix_seconds(body: bytes) -> float:
    return len(body) * 8 / 128000


def store_mix(body: bytes) -> str:
    """Gemischten Stream ablegen (wenige, die ältesten fallen raus); Ergebnis = Adresse für den Lautsprecher."""
    import secrets

    while len(_MIXES) >= _MAX_MIXES:
        _MIXES.pop(next(iter(_MIXES)))
    token = secrets.token_urlsafe(16)
    _MIXES[token] = body
    return f"{MIX_URL}/{token}.mp3"


class MixView(HomeAssistantView):
    """Gemischter Klingel-Stream (Adresse mit Zufallskennung, ohne Anmeldung wie RingView)."""

    url = MIX_URL + "/{token}.mp3"
    name = "api:hapanel:ring_mix"
    requires_auth = False

    async def get(self, request: web.Request, token: str) -> web.Response:
        body = _MIXES.get(token)
        if body is None:
            raise web.HTTPNotFound
        return web.Response(body=body, content_type="audio/mpeg", headers={"Cache-Control": "no-store"})


# --- ab 3.2.8rc2: „Klingelt auf“ (eine Einstellung für ob und wo) aus den bisherigen Schlüsseln ---
RING_AT = ("none", "display", "speaker", "both")


def ring_at(cfg: dict[str, Any]) -> str:
    """„Klingelt auf“ aus ``timer_sound`` (Display-Ton, ``off`` = Display still) und ``speaker_timer``.

    Bisher regelten zwei Zeilen dasselbe: Ton „Aus“ mit „Timer-Ende auf: Lautsprecher/Beide“ hieß „nur der
    Lautsprecher“; nur „Aus“ mit „Display“ hieß „nirgends“. Ohne gewählten Lautsprecher zählt nur das Display."""
    display = str(cfg.get("timer_sound") or "default") != "off"
    target = str(cfg.get("speaker_timer") or "display") if cfg.get("speaker") else "display"
    if target == "display":
        return "display" if display else "none"
    if target == "both" and display:
        return "both"
    return "speaker"


def ring_at_changes(choice: str, cfg: dict[str, Any]) -> dict[str, Any]:
    """Wahl „Klingelt auf“ → Änderungen an den bisherigen Schlüsseln (die Moduseinstellung „Ton bei Timer-Ende“
    stellt weiter nur das Display still). Der Klingelton bleibt erhalten; war er „Aus“, wird es der Systemton."""
    if choice not in RING_AT:
        raise ValueError(f"timer_ring_at must be one of {RING_AT}")
    tone = str(cfg.get("timer_sound") or "default")
    # ab 3.2.8rc5: „Nirgends“ merkt sich den Klingelton (timer_sound_keep), damit er danach – z. B. wenn ein Modus wie
    # Schlafen endet – wiederkommt statt des Systemtons
    if choice == "none":
        return {"timer_sound": "off", "speaker_timer": "display", **({"timer_sound_keep": tone} if tone != "off" else {})}
    keep = tone if tone != "off" else str(cfg.get("timer_sound_keep") or "default")
    if choice == "display":
        return {"timer_sound": keep, "speaker_timer": "display"}
    return {"timer_sound": keep, "speaker_timer": choice}
