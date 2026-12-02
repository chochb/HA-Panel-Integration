"""Wetterfotos von Pexels (ab 0.61.0b4).

Optional statt der Fotos aus dem App-Repository: die Integration sucht mit dem API-Schlüssel des Nutzers (bleibt in HA,
Optionen des Eintrags) passend zu Wetterzustand und Tageszeit und gibt dem Display nur Bildadressen und Fotografen
zurück (Pexels verlangt die Namensnennung). Treffer 12 h je Suchbegriff zwischengespeichert (Limit 200/h).
"""
from __future__ import annotations

import time
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN

CONF_KEY = "pexels_key"
API = "https://api.pexels.com/v1/search"
TTL = 12 * 3600
QUERY = {
    "sunny": "sunny landscape blue sky", "clear-night": "starry night sky landscape", "partlycloudy": "partly cloudy sky landscape",
    "cloudy": "overcast sky landscape", "fog": "foggy landscape", "rainy": "rain landscape", "pouring": "heavy rain",
    "lightning": "lightning storm", "lightning-rainy": "thunderstorm rain", "snowy": "snowy landscape", "snowy-rainy": "sleet winter",
    "hail": "hail storm", "windy": "windy trees", "windy-variant": "windy clouds landscape", "exceptional": "dramatic storm sky",
}
PHASE = {"night": "night", "dawn": "sunrise", "dusk": "sunset"}
_cache: dict[str, tuple[float, list[dict[str, str]]]] = {}


class PexelsError(Exception):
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
        opts = dict(entry.options or {})
        if key:
            opts[CONF_KEY] = key
        else:
            opts.pop(CONF_KEY, None)
        hass.config_entries.async_update_entry(entry, options=opts)
        break
    _cache.clear()


def query(condition: str, phase: str) -> str:
    q = QUERY.get(condition, "weather sky landscape")
    p = PHASE.get(phase)
    return f"{q} {p}" if p and p not in q else q


async def async_search(hass: HomeAssistant, condition: str, phase: str, orientation: str = "landscape",
                       key: str | None = None, cache: bool = True) -> list[dict[str, str]]:
    key = key if key is not None else api_key(hass)
    if not key:
        raise PexelsError("no_key")
    orientation = orientation if orientation in ("landscape", "portrait") else "landscape"
    q = query(condition, phase)
    ck = f"{q}|{orientation}"
    hit = _cache.get(ck)
    if cache and hit and time.time() - hit[0] < TTL:
        return hit[1]
    session = async_get_clientsession(hass)
    try:
        async with session.get(API, params={"query": q, "orientation": orientation, "per_page": "40"},
                               headers={"Authorization": key}, timeout=15) as resp:
            if resp.status in (401, 403):
                raise PexelsError("invalid_key")
            if resp.status == 429:
                raise PexelsError("rate_limit")
            if resp.status != 200:
                raise PexelsError(f"http_{resp.status}")
            data: dict[str, Any] = await resp.json()
    except PexelsError:
        raise
    except Exception as err:  # noqa: BLE001 – Netzfehler
        raise PexelsError(f"network: {err}") from err
    out = []
    for p in data.get("photos") or []:
        src = p.get("src") or {}
        url = src.get("large2x") or src.get("large") or src.get("original")
        if url:
            out.append({"url": url, "by": str(p.get("photographer") or ""), "link": str(p.get("url") or "")})
    if cache:
        _cache[ck] = (time.time(), out)
    return out
