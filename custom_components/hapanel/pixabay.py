"""Wetterfotos von Pixabay (ab 0.61.0b5, ersetzt Pexels aus 0.61.0b4).

Optional statt der Fotos aus dem App-Repository: die Integration sucht mit dem API-Schlüssel des Nutzers (bleibt in HA,
Optionen des Eintrags) passend zu Wetterzustand und Tageszeit. Pixabay verbietet dauerhaftes Verlinken der Bilder und
verlangt, Suchergebnisse 24 h zwischenzuspeichern: die Integration lädt ein Bild erst beim ersten Abruf herunter, legt es
unter <config>/hapanel/pixabay ab und liefert es selbst aus (/api/hapanel/pixabay/<id>.jpg, mit HA-Anmeldung).
Höchstens MAX_FILES Bilder, ältere werden gelöscht.
"""
from __future__ import annotations

import os
import time
from typing import Any

from aiohttp import web

from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN

CONF_KEY = "pixabay_key"
API = "https://pixabay.com/api/"
TTL = 24 * 3600
MAX_FILES = 300
URL = "/api/hapanel/pixabay"
QUERY = {
    "sunny": "sunny landscape blue sky", "clear-night": "starry sky night landscape", "partlycloudy": "clouds sun landscape",
    "cloudy": "overcast sky landscape", "fog": "fog landscape", "rainy": "rain landscape", "pouring": "heavy rain",
    "lightning": "lightning storm", "lightning-rainy": "thunderstorm rain", "snowy": "snow landscape", "snowy-rainy": "sleet winter",
    "hail": "hail storm", "windy": "wind trees storm", "windy-variant": "wind clouds landscape", "exceptional": "storm sky dramatic",
}
# ab 0.61.0b7: eigene Suchen je Tageszeit (Tagesbegriffe wie „blue sky“ lieferten nachts Tagfotos)
QUERY_NIGHT = {
    "clear-night": "starry sky night landscape", "sunny": "starry sky night landscape", "partlycloudy": "night clouds moon",
    "cloudy": "cloudy night sky moon", "fog": "fog night", "rainy": "rain night", "pouring": "heavy rain night",
    "lightning": "lightning night", "lightning-rainy": "thunderstorm night", "snowy": "snow night landscape",
    "snowy-rainy": "snow rain night", "hail": "storm night", "windy": "windy night clouds", "windy-variant": "windy night clouds",
    "exceptional": "storm night",
}
# Schlagworte (Pixabay „tags“): Treffer müssen zum Wetter und zur Tageszeit passen
COND_WORDS = {
    "sunny": ("sunny", "sunshine", "sun", "blue sky", "clear sky", "summer"),
    "clear-night": ("starry", "stars", "starry sky", "night sky", "milky way", "moon", "moonlight"),
    "partlycloudy": ("clouds", "cloud", "cloudy", "sky"),
    "cloudy": ("overcast", "cloudy", "clouds", "cloud", "gloomy", "grey", "gray"),
    "fog": ("fog", "foggy", "mist", "misty", "haze", "hazy"),
    "rainy": ("rain", "rainy", "raindrops", "rainfall", "raining", "wet"),
    "pouring": ("rain", "heavy rain", "downpour", "rainfall", "raining", "raindrops"),
    "lightning": ("lightning", "thunderstorm", "thunder", "flash"),
    "lightning-rainy": ("lightning", "thunderstorm", "thunder", "storm"),
    "snowy": ("snow", "snowy", "snowfall", "winter", "snowflakes"),
    "snowy-rainy": ("sleet", "snow", "rain", "winter"),
    "hail": ("hail", "hailstorm", "storm"),
    "windy": ("wind", "windy", "storm", "clouds"),
    "windy-variant": ("wind", "windy", "storm", "clouds"),
    "exceptional": ("storm", "dramatic"),
}
PHASE_WORDS = {
    "night": ("night", "moon", "moonlight", "stars", "starry", "night sky", "midnight", "full moon", "at night"),
    "dawn": ("sunrise", "dawn", "morning"),
    "dusk": ("sunset", "dusk", "evening", "twilight"),
}
NIGHT_WORDS = PHASE_WORDS["night"] + PHASE_WORDS["dawn"] + PHASE_WORDS["dusk"]
STORM_WORDS = ("lightning", "thunder", "thunderstorm", "storm", "tornado", "hurricane")
STORMY = ("lightning", "lightning-rainy", "hail", "windy", "windy-variant", "exceptional")
BAN = ("space", "planet", "galaxy", "universe", "astronomy", "cosmos", "aurora", "northern lights", "aurora borealis",
       "woman", "man", "girl", "boy", "people", "person", "umbrella", "neon", "shop", "store", "halloween", "fantasy",
       "car", "traffic", "food", "animal", "dog", "cat", "bird", "kid", "child", "children", "baby", "kite")
PHASE = {"night": "night", "dawn": "sunrise", "dusk": "sunset"}
_cache: dict[str, tuple[float, list[dict[str, str]]]] = {}
# Bild-ID → Download-Adresse aus der letzten Suche (für den ersten Abruf)
_src: dict[str, str] = {}


class PixabayError(Exception):
    """Abfrage fehlgeschlagen (Schlüssel, Netz, Limit)."""


def api_key(hass: HomeAssistant) -> str:
    for entry in hass.config_entries.async_entries(DOMAIN):
        key = str((entry.options or {}).get(CONF_KEY) or "").strip()
        if key:
            return key
    return ""


async def async_set_key(hass: HomeAssistant, key: str) -> None:
    key = key.strip()
    if key:
        await async_search(hass, "sunny", "day", "landscape", key=key, cache=False)
    for entry in hass.config_entries.async_entries(DOMAIN):
        opts = {k: v for k, v in (entry.options or {}).items() if k != "pexels_key"}
        if key:
            opts[CONF_KEY] = key
        else:
            opts.pop(CONF_KEY, None)
        hass.config_entries.async_update_entry(entry, options=opts)
        break
    _cache.clear()


def query(condition: str, phase: str) -> str:
    if phase == "night":
        return QUERY_NIGHT.get(condition, "night sky landscape")
    q = QUERY.get(condition, "sky landscape")
    p = PHASE.get(phase)
    return f"{q} {p}" if p and p not in q else q


def fits(tags: str, condition: str, phase: str) -> bool:
    """Passt ein Treffer nach seinen Schlagworten zu Wetter und Tageszeit? (ab 0.61.0b7)"""
    tl = [t.strip().lower() for t in tags.split(",") if t.strip()]
    words = set(tl) | {w for t in tl for w in t.split()}

    def has(cands: tuple[str, ...]) -> bool:
        return any(c in words or c in tl for c in cands)

    if has(BAN):
        return False
    if condition not in STORMY and has(STORM_WORDS):
        return False
    cond_words = COND_WORDS.get(condition)
    if cond_words and not has(cond_words):
        return False
    if phase in PHASE_WORDS:
        return has(PHASE_WORDS[phase])
    return not has(NIGHT_WORDS)


async def async_search(hass: HomeAssistant, condition: str, phase: str, orientation: str = "landscape",
                       key: str | None = None, cache: bool = True) -> list[dict[str, str]]:
    key = key if key is not None else api_key(hass)
    if not key:
        raise PixabayError("no_key")
    orient = "vertical" if orientation == "portrait" else "horizontal"
    q = query(condition, phase)
    ck = f"{q}|{orient}"
    hit = _cache.get(ck)
    if cache and hit and time.time() - hit[0] < TTL:
        return hit[1]
    session = async_get_clientsession(hass)
    params = {"key": key, "q": q, "image_type": "photo", "orientation": orient, "safesearch": "true",
              "per_page": "100", "min_width": "1280"}
    try:
        async with session.get(API, params=params, timeout=15, headers={"User-Agent": "HA-Panel"}) as resp:
            if resp.status == 429:
                raise PixabayError("rate_limit")
            if resp.status != 200:
                text = (await resp.text())[:120]
                raise PixabayError("invalid_key" if "key" in text.lower() else f"http_{resp.status}")
            data: dict[str, Any] = await resp.json(content_type=None)
    except PixabayError:
        raise
    except Exception as err:  # noqa: BLE001 – Netzfehler
        raise PixabayError(f"network: {err}") from err
    out = []
    for h in data.get("hits") or []:
        pid, src = str(h.get("id") or ""), h.get("largeImageURL") or h.get("webformatURL")
        if pid.isdigit() and src and fits(str(h.get("tags") or ""), condition, phase):
            _src[pid] = src
            out.append({"url": f"{URL}/{pid}.jpg", "by": str(h.get("user") or ""), "link": str(h.get("pageURL") or "")})
    if cache:
        _cache[ck] = (time.time(), out)
    return out


def _dir(hass: HomeAssistant) -> str:
    return hass.config.path("hapanel", "pixabay")


def _store(folder: str, name: str, data: bytes) -> None:
    os.makedirs(folder, exist_ok=True)
    tmp = os.path.join(folder, name + ".part")
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, os.path.join(folder, name))
    files = sorted((os.path.join(folder, n) for n in os.listdir(folder) if n.endswith(".jpg")), key=os.path.getmtime)
    for old in files[:-MAX_FILES]:
        try:
            os.remove(old)
        except OSError:
            pass


class PixabayImageView(HomeAssistantView):
    """Liefert ein Pixabay-Bild aus dem lokalen Speicher; lädt es beim ersten Abruf herunter."""

    url = URL + "/{name}"
    name = "api:hapanel:pixabay"
    requires_auth = True

    async def get(self, request: web.Request, name: str) -> web.StreamResponse:
        hass: HomeAssistant = request.app["hass"]
        pid = name.removesuffix(".jpg")
        if not pid.isdigit():
            return web.Response(status=404)
        folder = _dir(hass)
        path = os.path.join(folder, pid + ".jpg")
        if not await hass.async_add_executor_job(os.path.isfile, path):
            src = _src.get(pid)
            if not src:
                return web.Response(status=404)
            try:
                async with async_get_clientsession(hass).get(src, timeout=30) as resp:
                    if resp.status != 200:
                        return web.Response(status=502)
                    data = await resp.read()
            except Exception:  # noqa: BLE001
                return web.Response(status=502)
            await hass.async_add_executor_job(_store, folder, pid + ".jpg", data)
        return web.FileResponse(path, headers={"Cache-Control": "private, max-age=86400"})
