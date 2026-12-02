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
    q = QUERY.get(condition, "sky landscape")
    p = PHASE.get(phase)
    return f"{q} {p}" if p and p not in q else q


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
              "per_page": "50", "min_width": "1280"}
    try:
        async with session.get(API, params=params, timeout=15) as resp:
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
        if pid.isdigit() and src:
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
