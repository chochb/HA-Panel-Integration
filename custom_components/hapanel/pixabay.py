"""Wetterfotos von Pixabay (ab 0.61.0b5, ersetzt Pexels aus 0.61.0b4).

Optional statt der Fotos aus dem App-Repository: die Integration sucht mit dem API-Schlüssel des Nutzers (bleibt in HA,
Optionen des Eintrags) passend zu Wetterzustand und Tageszeit. Pixabay verbietet dauerhaftes Verlinken der Bilder und
verlangt, Suchergebnisse 24 h zwischenzuspeichern: die Integration lädt ein Bild erst beim ersten Abruf herunter, legt es
unter <config>/hapanel/pixabay ab und liefert es selbst aus (/api/hapanel/pixabay/<id>.jpg, mit HA-Anmeldung).
Höchstens MAX_FILES Bilder, ältere werden gelöscht.
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from typing import Any

from aiohttp import web

from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import DOMAIN, hub_entries

CONF_KEY = "pixabay_key"
API = "https://pixabay.com/api/"
TTL = 24 * 3600
MAX_FILES = 300
URL = "/api/hapanel/pixabay"
# ab 0.61.0b9: Suche = Wetter (je Tageszeit) + Motiv; kurze Begriffe, weil Pixabay alle Wörter verlangt
QUERY = {
    "sunny": "sunny", "clear-night": "starry night", "partlycloudy": "clouds blue sky", "cloudy": "overcast clouds", "fog": "fog",
    "rainy": "rain", "pouring": "heavy rain", "lightning": "lightning", "lightning-rainy": "thunderstorm", "snowy": "snow",
    "snowy-rainy": "sleet", "hail": "storm clouds", "windy": "windy", "windy-variant": "windy clouds", "exceptional": "storm",
}
QUERY_NIGHT = {
    "clear-night": "starry night", "sunny": "starry night", "partlycloudy": "night clouds", "cloudy": "night clouds",
    "fog": "fog night", "rainy": "rain night", "pouring": "rain night", "lightning": "lightning night",
    "lightning-rainy": "thunderstorm night", "snowy": "snow night", "snowy-rainy": "snow night", "hail": "storm night",
    "windy": "night clouds", "windy-variant": "night clouds", "exceptional": "storm night",
}
MOTIFS = ("landscape", "sky", "city", "forest")
MOTIF_Q = {"landscape": "landscape", "sky": "sky", "city": "city", "forest": "forest"}
# Motiv muss in den Schlagworten vorkommen (Himmel: keine Pflicht)
MOTIF_WORDS = {
    "landscape": ("landscape", "nature", "mountains", "mountain", "field", "meadow", "hills", "lake", "sea", "coast", "countryside",
                  "valley", "forest", "trees", "tree", "scenery", "rural", "panorama"),
    "city": ("city", "skyline", "town", "buildings", "architecture", "street", "urban", "cityscape"),
    "forest": ("forest", "trees", "woods", "tree", "woodland"),
}
BUILDINGS = ("castle", "mosque", "church", "temple", "cathedral", "building", "buildings", "architecture", "city", "skyline",
             "skyscraper", "tower", "bridge", "street", "town", "urban", "cityscape", "lighthouse")
# ohne klaren Himmel weder Mond, Sterne noch Sonne
CLEAR = ("sunny", "clear-night", "partlycloudy")
MOON = ("moon", "full moon", "moonlight", "supermoon")
SKY_LIGHTS = ("moon", "full moon", "moonlight", "supermoon", "stars", "starry", "starry sky", "milky way", "sun", "sunshine",
              "sunny", "blue sky", "clear sky")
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
    "hail": ("hail", "hailstorm", "storm", "storm clouds", "dark clouds", "thunderclouds"),
    "windy": ("wind", "windy", "storm", "clouds"),
    "windy-variant": ("wind", "windy", "storm", "clouds"),
    "exceptional": ("storm", "dramatic"),
}
PHASE_WORDS = {
    "night": ("night", "moon", "moonlight", "stars", "starry", "night sky", "midnight", "full moon", "at night", "nightscape"),
    "dawn": ("sunrise", "dawn", "morning"),
    "dusk": ("sunset", "dusk", "evening", "twilight"),
    # ab 1.1.0b4: feine Stufen nach Sonnenstand (Dämmerung −6…0°, Sonnenauf-/-untergang 0…8°)
    "twilight_am": ("twilight", "blue hour", "dawn", "daybreak"),
    "sunrise": ("sunrise", "golden hour", "dawn", "morning"),
    "sunset": ("sunset", "golden hour", "evening"),
    "twilight_pm": ("twilight", "blue hour", "dusk"),
}
# feine Stufe → grobe (Fallback, wenn die feine Suche nichts findet)
COARSE = {"twilight_am": "dawn", "sunrise": "dawn", "sunset": "dusk", "twilight_pm": "dusk"}
PHASES = ("day", "dawn", "dusk", "night", *COARSE)
NIGHT_WORDS = PHASE_WORDS["night"] + PHASE_WORDS["dawn"] + PHASE_WORDS["dusk"] + ("blue hour", "golden hour")
STORM_WORDS = ("lightning", "thunder", "thunderstorm", "storm", "tornado", "hurricane")
STORMY = ("lightning", "lightning-rainy", "hail", "windy", "windy-variant", "exceptional")
BAN = ("space", "planet", "galaxy", "universe", "astronomy", "cosmos", "aurora", "northern lights", "aurora borealis",
       "woman", "man", "girl", "boy", "people", "person", "umbrella", "neon", "shop", "store", "halloween", "fantasy",
       "car", "traffic", "food", "animal", "dog", "cat", "bird", "kid", "child", "children", "baby", "kite",
       # ab 0.61.0b9: Montagen und Kitsch (vor allem bei Nachtbildern häufig)
       "surreal", "composing", "photoshop", "manipulation", "digital art", "dream", "fairy tale", "mystical", "magic",
       "romance", "romantic", "elephant", "horse", "carriage", "deer", "animals", "wildlife", "window", "frame",
       "silhouette", "horror", "ghost", "witch", "colorful", "purple",
       # ab 2.4.4b1: Nahaufnahmen, Paare, Deko und Fehlgriffe aus der Sichtung 08.12. (Hochzeitspaar bei Regen, Sonnenblumen bei Sonne)
       "windmill", "windmills", "wind turbine", "wind turbines", "wind power", "wind energy", "wind farm", "wind park",
       "pinwheel", "pinwheels", "feet", "legs", "boots", "rubber boots", "shoes", "paper boat", "energy", "renewable", "hailstones", "hail damage", "ice cubes",
       "wedding", "couple", "bride", "groom", "love", "sunflower", "sunflowers", "flower background", "flower wallpaper", "macro",
       "close-up", "closeup", "dew", "droplet", "droplets", "drop", "drops", "water drops", "drop of water", "bokeh", "christmas",
       "turtle", "ladybug", "insect", "butterfly", "bee", "toy", "texture", "pattern", "abstract", "illustration", "rendering", "3d")
PHASE = {"night": "night", "dawn": "sunrise", "dusk": "sunset", "twilight_am": "twilight", "sunrise": "sunrise",
         "sunset": "sunset", "twilight_pm": "twilight"}
_cache: dict[str, tuple[float, list[dict[str, str]]]] = {}
# Bild-ID → Download-Adresse aus der letzten Suche (für den ersten Abruf)
_src: dict[str, str] = {}


# ab 0.63.0: Quelle „Motiv“ (ersetzt die Zufallsfotos): Pixabay nach Thema, unabhängig vom Wetter
TOPIC_Q = {"nature": "nature landscape", "landscape": "landscape", "mountains": "mountains", "sea": "sea coast",
           "forest": "forest", "flowers": "flowers", "city": "city skyline", "sky": "sky clouds"}
TOPIC_WORDS = {
    "nature": MOTIF_WORDS["landscape"] + ("flowers", "river", "waterfall", "beach"),
    "landscape": MOTIF_WORDS["landscape"],
    "mountains": ("mountains", "mountain", "alps", "peak", "summit", "hills"),
    "sea": ("sea", "ocean", "coast", "beach", "waves", "shore", "bay"),
    "forest": MOTIF_WORDS["forest"],
    "flowers": ("flowers", "flower", "blossom", "bloom", "garden", "meadow", "tulips", "roses"),
    "city": MOTIF_WORDS["city"],
    "sky": ("sky", "clouds", "cloud", "sunset", "sunrise", "blue sky"),
}


# ab 3.1.5rc5 (HP-144): Jahreszeit und Klimazone aus dem Standort von HA (Breitengrad, Hemisphäre). Die Suche fragt zuerst
# mit der Jahreszeit („snow landscape winter“), sonst ohne; Treffer, die einer anderen Jahreszeit oder Klimazone
# widersprechen (Schnee im Sommer, Palmen in Mitteleuropa), fallen in beiden Fällen heraus.
SEASONS = ("spring", "summer", "autumn", "winter")
SEASON_Q = {"spring": "spring", "summer": "summer", "autumn": "autumn", "winter": "winter"}
SEASON_WORDS = {
    "spring": ("spring", "springtime", "blossom", "blossoms", "cherry blossom", "blooming", "fresh green"),
    "summer": ("summer", "summertime", "midsummer"),
    "autumn": ("autumn", "fall", "fall foliage", "autumn leaves", "autumn colors", "autumnal", "fall colors", "october", "november"),
    "winter": ("winter", "wintry", "snow", "snowy", "frost", "frosty", "hoarfrost", "ice", "icy", "snowfall", "winter landscape"),
}
# Wörter, die eine Jahreszeit ausschließen (Schnee-Wörter nur, wenn es gerade nicht schneit)
SNOW_WORDS = ("snow", "snowy", "snowfall", "frost", "frosty", "hoarfrost", "ice", "icy", "winter landscape", "snowflakes")
SEASON_BAN = {
    "spring": SEASON_WORDS["autumn"] + ("winter", "wintry") + SNOW_WORDS,
    "summer": SEASON_WORDS["autumn"] + SEASON_WORDS["spring"][:2] + ("winter", "wintry") + SNOW_WORDS,
    "autumn": SEASON_WORDS["spring"] + ("summer", "summertime", "winter", "wintry") + SNOW_WORDS,
    "winter": SEASON_WORDS["spring"] + SEASON_WORDS["summer"] + SEASON_WORDS["autumn"][:8],
}
TROPIC_WORDS = ("palm", "palms", "palm tree", "palm trees", "tropical", "tropics", "jungle", "rainforest", "savanna", "savannah",
                "safari", "desert", "dunes", "sand dunes", "cactus", "cacti", "baobab", "acacia", "lagoon", "atoll")
ZONES = ("tropical", "subtropical", "temperate", "polar")
ZONE_BAN = {"temperate": TROPIC_WORDS, "polar": TROPIC_WORDS, "subtropical": ("jungle", "rainforest", "atoll"),
            "tropical": ("winter", "wintry") + SNOW_WORDS}


def _tags(tags: str) -> list[str]:
    """Schlagworte klein, Bindestriche wie Leerzeichen (Pixabay schreibt neuerdings „blue-sky“, „winter-landscape“)."""
    return [t.strip().lower().replace("-", " ") for t in tags.split(",") if t.strip()]


def local_context(hass: HomeAssistant, now: Any = None) -> tuple[str | None, str]:
    """Jahreszeit (meteorologisch, Südhalbkugel gespiegelt; in den Tropen keine) und Klimazone nach Breitengrad."""
    from homeassistant.util import dt as dt_util

    lat = float(getattr(hass.config, "latitude", 0) or 0)
    alat = abs(lat)
    zone = "tropical" if alat < 23.5 else "subtropical" if alat < 35 else "temperate" if alat < 60 else "polar"
    if zone == "tropical":
        return None, zone
    month = (now or dt_util.now()).month
    if lat < 0:
        month = (month + 5) % 12 + 1
    season = SEASONS[((month % 12) // 3 + 3) % 4]
    return season, zone


def fits_local(tags: str, condition: str, season: str | None, zone: str | None) -> bool:
    """Widerspricht ein Treffer der Jahreszeit oder Klimazone? Schnee ist bei Schneewetter immer erlaubt."""
    if not season and not zone:
        return True
    tl = _tags(tags)
    words = set(tl) | {w for t in tl for w in t.split()}
    snowing = condition in ("snowy", "snowy-rainy", "hail")
    ban = tuple(SEASON_BAN.get(season or "", ())) + tuple(ZONE_BAN.get(zone or "", ()))
    if snowing:
        ban = tuple(w for w in ban if w not in SNOW_WORDS and w not in ("winter", "wintry"))
    return not any(c in words or c in tl for c in ban)


def _hit(pid: str, h: dict[str, Any], tags: str) -> dict[str, str]:
    """Treffer für Display und Vorschau. ab 3.1.7b1: Schlagworte + kleines Vorschaubild (Pixabay-CDN, nicht gespeichert)."""
    return {"url": f"{URL}/{pid}.jpg", "by": str(h.get("user") or ""), "link": str(h.get("pageURL") or ""),
            "tags": tags, "thumb": str(h.get("webformatURL") or h.get("previewURL") or "")}


def tag_kinds(tags: str, condition: str | None, phase: str | None, season: str | None = None, zone: str | None = None,
              motif: str | None = None, topic: str | None = None) -> list[list[str]]:
    """ab 3.1.7b1 (Vorschau in der Konfigseite): Schlagworte eines Treffers mit dem Grund, warum es zählt –
    weather, phase, season, zone, motif oder other (in Pixabay-Reihenfolge = nach Bedeutung)."""
    cond = COND_WORDS.get(condition or "", ())
    ph = PHASE_WORDS.get(phase or "", ()) if phase in PHASE_WORDS else ()
    se = SEASON_WORDS.get(season or "", ())
    zo = TROPIC_WORDS if zone in ("tropical", "subtropical") else ()
    mo = TOPIC_WORDS.get(topic or "", ()) if topic else MOTIF_WORDS.get(motif or "", ())
    out: list[list[str]] = []
    for t in _tags(tags):
        parts = {t, *t.split()}
        kind = next((k for k, ws in (("weather", cond), ("phase", ph), ("season", se), ("zone", zo), ("motif", mo))
                     if any(w in parts for w in ws)), "other")
        out.append([t, kind])
    return out


REPO = "https://raw.githubusercontent.com/chochb/HA-Panel/main/weather/"
# Fotos mit Tropfen auf Glas – die App lässt sie bei bewegtem Wetter weg (Saver.GLASS_PHOTOS)
GLASS_PHOTOS = ("rainy-3.jpg", "rainy-4.jpg")
_repo: tuple[float, dict[str, list[str]]] | None = None


async def async_repo_photos(hass: HomeAssistant) -> list[dict[str, Any]]:
    """ab 3.1.7b1: HA-Panel-Wetterfotos (weather/index.json im App-Repo, dieselbe Quelle wie die App), je Bild alle
    Schlüssel, unter denen es kommt („rainy“, „rainy@night“, „any@dawn“). Eine Stunde zwischengespeichert."""
    global _repo
    if _repo is None or time.time() - _repo[0] > 3600:
        try:
            async with async_get_clientsession(hass).get(REPO + "index.json", timeout=15) as resp:
                if resp.status != 200:
                    raise PixabayError(f"http_{resp.status}")
                data: dict[str, Any] = await resp.json(content_type=None)
        except PixabayError:
            raise
        except Exception as err:  # noqa: BLE001 – Netzfehler
            raise PixabayError(f"network: {err}") from err
        photo = data.get("photo") if isinstance(data.get("photo"), dict) else {}
        _repo = (time.time(), {str(k): [str(x) for x in v] for k, v in photo.items() if isinstance(v, list)})
    by_file: dict[str, list[str]] = {}
    for key, files in _repo[1].items():
        for f in files:
            by_file.setdefault(f, []).append(key)
    out = []
    for f, keys in by_file.items():
        conds = sorted({k.split("@")[0] for k in keys if not k.startswith("any")})
        phases = sorted({k.split("@")[1] for k in keys if "@" in k})
        out.append({"url": REPO + f, "thumb": REPO + f, "name": f.rsplit("/", 1)[-1], "keys": keys,
                    "glass": f.rsplit("/", 1)[-1] in GLASS_PHOTOS,
                    "conditions": conds, "phases": phases or (["night"] if conds == ["clear-night"] else ["day"])})
    return out


class PixabayError(Exception):
    """Abfrage fehlgeschlagen (Schlüssel, Netz, Limit)."""


def api_key(hass: HomeAssistant) -> str:
    for entry in hub_entries(hass):
        key = str((entry.options or {}).get(CONF_KEY) or "").strip()
        if key:
            return key
    return ""


async def async_set_key(hass: HomeAssistant, key: str) -> None:
    key = key.strip()
    if key:
        await async_search(hass, "sunny", "day", "landscape", key=key, cache=False)
    for entry in hub_entries(hass):
        opts = {k: v for k, v in (entry.options or {}).items() if k != "pexels_key"}
        if key:
            opts[CONF_KEY] = key
        else:
            opts.pop(CONF_KEY, None)
        hass.config_entries.async_update_entry(entry, options=opts)
        break
    _cache.clear()


def query(condition: str, phase: str, motif: str = "landscape") -> str:
    q = (QUERY_NIGHT if phase == "night" else QUERY).get(condition, "clouds")
    # ab 2.4.4b3: „blue sky“ nur bei Tag – bei Sonnenauf-/-untergang wie bisher „clouds sun“
    if condition == "partlycloudy" and phase not in ("day", "night"):
        q = "clouds sun"
    m = MOTIF_Q.get(motif, "landscape")
    p = PHASE.get(phase) if phase != "night" else None
    return " ".join(x for x in (q, m if m not in q else None, p if p and p not in q else None) if x)


# ab 2.4.4b1: Pixabay sortiert die Schlagworte nach Bedeutung – Wetter und Tageszeit müssen vorn stehen, sonst ist es
# nur ein Nebenaspekt (z. B. „rainbow, …, rain“ oder „park, rain, wedding“)
LEAD_COND = 5
LEAD_PHASE = 8


def fits(tags: str, condition: str, phase: str, motif: str = "landscape", lead_cond: int = LEAD_COND) -> bool:
    """Passt ein Treffer nach seinen Schlagworten zu Wetter, Tageszeit und Motiv? (ab 0.61.0b7, Motiv ab 0.61.0b9)"""
    tl = _tags(tags)
    words = set(tl) | {w for t in tl for w in t.split()}

    def has(cands: tuple[str, ...], lead: int = 0) -> bool:
        if lead:
            head = tl[:lead]
            return any(c in head or c in {w for t in head for w in t.split()} for c in cands)
        return any(c in words or c in tl for c in cands)

    if has(BAN):
        return False
    if condition not in STORMY and has(STORM_WORDS):
        return False
    if condition not in CLEAR:
        # bewölkte Nacht: Mond hinter Wolken ist plausibel, Sterne nicht
        lights = tuple(w for w in SKY_LIGHTS if w not in MOON) if phase == "night" and condition in ("cloudy", "windy", "windy-variant") else SKY_LIGHTS
        if has(lights):
            return False
    if motif != "city" and has(BUILDINGS):
        return False
    if motif in MOTIF_WORDS and not has(MOTIF_WORDS[motif]):
        return False
    cond_words = COND_WORDS.get(condition)
    if cond_words and not has(cond_words, lead_cond):
        return False
    if condition not in ("partlycloudy", "sunny") and has(("rainbow",)):
        return False
    # ab 2.4.4b1: Hagel sucht nach Sturmwolken – Blitze und Tornados passen dann nicht
    if condition == "hail" and has(("lightning", "thunder", "thunderstorm", "tornado")):
        return False
    if phase in PHASE_WORDS:
        return has(PHASE_WORDS[phase], LEAD_PHASE)
    return not has(NIGHT_WORDS)


def fits_topic(tags: str, topic: str, phase: str | None = None) -> bool:
    """Passt ein Treffer zum Thema (und ab 0.63.0b2 zur Tageszeit)? Sperrliste wie bei den Wetterfotos, Gebäude nur bei „Stadt“."""
    tl = _tags(tags)
    words = set(tl) | {w for t in tl for w in t.split()}

    def has(cands: tuple[str, ...]) -> bool:
        return any(c in words or c in tl for c in cands)

    if has(BAN) or (topic != "city" and has(BUILDINGS)):
        return False
    if not has(TOPIC_WORDS.get(topic, TOPIC_WORDS["nature"])):
        return False
    if phase in PHASE_WORDS:
        return has(PHASE_WORDS[phase])
    if phase == "day":
        return not has(NIGHT_WORDS)
    return True


async def async_search_topic(hass: HomeAssistant, topic: str, orientation: str = "landscape", phase: str | None = None,
                             local: bool = False) -> list[dict[str, str]]:
    """ab 0.63.0: Fotos zu einem Thema (Quelle „Motiv“), 24 h zwischengespeichert, Sperrliste wie bei den Wetterfotos."""
    key = api_key(hass)
    if not key:
        raise PixabayError("no_key")
    topic = topic if topic in TOPIC_Q else "nature"
    orient = "vertical" if orientation == "portrait" else "horizontal"
    phase = phase if phase in PHASES else None
    season, zone = local_context(hass) if local else (None, None)
    ck = f"topic|{topic}|{orient}|{phase}|{season}|{zone}"
    q = TOPIC_Q[topic] + (f" {PHASE[phase]}" if phase in PHASE else "")
    hit = _cache.get(ck)
    if hit and time.time() - hit[0] < TTL:
        return hit[1]
    session = async_get_clientsession(hass)
    banned = await _banned(hass)
    out: list[dict[str, str]] = []
    for page in (1, 2, 3):
        params = {"key": key, "q": q, "image_type": "photo", "orientation": orient, "safesearch": "true",
                  "per_page": "100", "min_width": "1280", "page": str(page), "order": "popular"}
        try:
            async with session.get(API, params=params, timeout=15, headers={"User-Agent": "HA-Panel"}) as resp:
                if resp.status == 429:
                    raise PixabayError("rate_limit")
                if resp.status == 400 and page > 1:
                    break
                if resp.status != 200:
                    text = (await resp.text())[:120]
                    raise PixabayError("invalid_key" if "key" in text.lower() else f"http_{resp.status}")
                data: dict[str, Any] = await resp.json(content_type=None)
        except PixabayError:
            raise
        except Exception as err:  # noqa: BLE001 – Netzfehler
            raise PixabayError(f"network: {err}") from err
        hits = data.get("hits") or []
        for h in hits:
            pid, src = str(h.get("id") or ""), h.get("largeImageURL") or h.get("webformatURL")
            tags = str(h.get("tags") or "")
            if pid.isdigit() and pid not in banned and src and fits_topic(tags, topic, phase) and fits_local(tags, "", season, zone):
                _src[pid] = src
                out.append(_hit(pid, h, tags))
        if len(out) >= 40 or len(hits) < 100:
            break
    # ab 1.1.0b4: feine Stufe ohne genug Treffer → grobe Stufe (Morgen/Abend)
    if len(out) < 5 and phase in COARSE:
        out += [x for x in await async_search_topic(hass, topic, orientation, COARSE[phase], local) if x not in out]
    _cache[ck] = (time.time(), out)
    return out


async def async_search(hass: HomeAssistant, condition: str, phase: str, orientation: str = "landscape",
                       key: str | None = None, cache: bool = True, motif: str = "landscape", local: bool = False,
                       _season: bool = True) -> list[dict[str, str]]:
    key = key if key is not None else api_key(hass)
    if not key:
        raise PixabayError("no_key")
    orient = "vertical" if orientation == "portrait" else "horizontal"
    motif = motif if motif in MOTIFS else "landscape"
    season, zone = local_context(hass) if local else (None, None)
    q = query(condition, phase, motif)
    # ab 3.1.5rc5 (HP-144): erst mit Jahreszeit suchen; ohne genug Treffer dieselbe Suche ohne (Filter bleibt)
    if season and _season and SEASON_Q[season] not in q:
        q = f"{q} {SEASON_Q[season]}"
    # Jahreszeit-Treffer nennen die Jahreszeit zuerst – das Wetter darf dann weiter hinten stehen
    lead = LEAD_COND + 7 if season and _season else LEAD_COND
    ck = f"{q}|{orient}|{motif}|{condition}|{phase}|{season}|{zone}"
    hit = _cache.get(ck)
    if cache and hit and time.time() - hit[0] < TTL:
        return hit[1]
    session = async_get_clientsession(hass)
    banned = await _banned(hass)
    out: list[dict[str, str]] = []
    # ab 0.61.0b9: bis zu 3 Seiten, solange zu wenig passt (Nachtbilder sind selten)
    for page in (1, 2, 3):
        params = {"key": key, "q": q, "image_type": "photo", "orientation": orient, "safesearch": "true",
                  "per_page": "100", "min_width": "1280", "page": str(page)}
        # ab 2.4.4b1: Natur-Kategorie (ohne Stadt) – weniger Deko, Produkte und Menschen
        if motif != "city":
            params["category"] = "nature"
        try:
            async with session.get(API, params=params, timeout=15, headers={"User-Agent": "HA-Panel"}) as resp:
                if resp.status == 429:
                    raise PixabayError("rate_limit")
                if resp.status == 400 and page > 1:
                    break
                if resp.status != 200:
                    text = (await resp.text())[:120]
                    raise PixabayError("invalid_key" if "key" in text.lower() else f"http_{resp.status}")
                data: dict[str, Any] = await resp.json(content_type=None)
        except PixabayError:
            raise
        except Exception as err:  # noqa: BLE001 – Netzfehler
            raise PixabayError(f"network: {err}") from err
        hits = data.get("hits") or []
        for h in hits:
            pid, src = str(h.get("id") or ""), h.get("largeImageURL") or h.get("webformatURL")
            tags = str(h.get("tags") or "")
            if (pid.isdigit() and pid not in banned and src and fits(tags, condition, phase, motif, lead)
                    and fits_local(tags, condition, season, zone)):
                _src[pid] = src
                out.append(_hit(pid, h, tags))
        # ab 1.2.0b1: bis zu 60 statt 20 Treffer je Suche (weniger Wiederholungen)
        if len(out) >= 60 or len(hits) < 100 or not key or not cache and page == 1:
            break
    if len(out) < 10 and season and _season:
        out += [x for x in await async_search(hass, condition, phase, orientation, key, cache, motif, local, False) if x not in out]
    if len(out) < 5 and phase in COARSE:
        out += [x for x in await async_search(hass, condition, COARSE[phase], orientation, key, cache, motif, local, _season) if x not in out]
    if cache:
        _cache[ck] = (time.time(), out)
    return out


def _dir(hass: HomeAssistant) -> str:
    return hass.config.path("hapanel", "pixabay")


_ban: set[str] | None = None


def _ban_file(hass: HomeAssistant) -> str:
    return hass.config.path("hapanel", "pixabay_banned.json")


async def _banned(hass: HomeAssistant) -> set[str]:
    """ab 0.61.0b9: Bilder, die „passt nicht“ bekommen haben (bleiben ausgeschlossen)."""
    global _ban
    if _ban is None:
        def load() -> set[str]:
            try:
                with open(_ban_file(hass), encoding="utf-8") as f:
                    return {str(x) for x in json.load(f)}
            except (OSError, ValueError):
                return set()
        _ban = await hass.async_add_executor_job(load)
    return _ban


async def async_ban(hass: HomeAssistant, url: str) -> bool:
    """Bild aus der Auswahl nehmen (Adresse /api/hapanel/pixabay/<id>.jpg), Datei löschen.
    ab 3.2.6: auch Videos (/api/hapanel/pixabay/video/<id>_<breite>.mp4, gesperrt als „v<id>“)."""
    if "/video/" in url:
        return await _ban_video(hass, url.rsplit("/", 1)[-1].removesuffix(".mp4").partition("_")[0])
    pid = url.rsplit("/", 1)[-1].removesuffix(".jpg")
    if not pid.isdigit():
        return False
    ban = await _banned(hass)
    ban.add(pid)
    for k, (t, lst) in list(_cache.items()):
        _cache[k] = (t, [x for x in lst if not x["url"].endswith(f"/{pid}.jpg")])

    def save() -> None:
        os.makedirs(os.path.dirname(_ban_file(hass)), exist_ok=True)
        with open(_ban_file(hass), "w", encoding="utf-8") as f:
            json.dump(sorted(ban), f)
        try:
            os.remove(os.path.join(_dir(hass), pid + ".jpg"))
        except OSError:
            pass
    await hass.async_add_executor_job(save)
    return True


async def _ban_video(hass: HomeAssistant, vid: str) -> bool:
    if not vid.isdigit():
        return False
    ban = await _banned(hass)
    ban.add("v" + vid)
    for k, (t, lst) in list(_cache.items()):
        _cache[k] = (t, [x for x in lst if f"/video/{vid}_" not in x["url"]])

    def save() -> None:
        os.makedirs(os.path.dirname(_ban_file(hass)), exist_ok=True)
        with open(_ban_file(hass), "w", encoding="utf-8") as f:
            json.dump(sorted(ban), f)
        folder = _vdir(hass)
        for n in os.listdir(folder) if os.path.isdir(folder) else []:
            if n.startswith(vid + "_"):
                try:
                    os.remove(os.path.join(folder, n))
                except OSError:
                    pass
    await hass.async_add_executor_job(save)
    return True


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


# ab 3.2.6 (HP-153): Quelle „Ambient“ – ruhige Video-Loops (Apple-TV-Stil) und Standbilder von Pixabay. Pixabay-Videos
# stehen unter derselben Lizenz wie die Fotos (frei, ohne Namensnennung); wie bei den Fotos lädt HA eine Datei erst beim
# ersten Abruf, legt sie unter <config>/hapanel/pixabay_video ab und liefert sie selbst aus (mit Range, fürs Streamen).
VIDEO_API = "https://pixabay.com/api/videos/"
VIDEO_URL = URL + "/video"
VIDEO_MAX_BYTES = 1500 * 1024 * 1024
AMBIENT_TOPICS = ("clouds", "sea", "forest", "mountains", "aerial", "waterfall", "night_sky", "space")
AMBIENT_Q = {"clouds": "clouds timelapse", "sea": "ocean waves", "forest": "forest nature", "mountains": "mountains aerial",
             "aerial": "aerial landscape", "waterfall": "waterfall", "night_sky": "starry sky timelapse", "space": "earth from space"}
AMBIENT_WORDS = {
    "clouds": ("clouds", "cloud", "sky", "timelapse", "time lapse", "cloudscape"),
    "sea": ("sea", "ocean", "waves", "wave", "beach", "coast", "water", "surf"),
    "forest": ("forest", "trees", "tree", "woods", "nature", "leaves", "moss"),
    "mountains": ("mountains", "mountain", "alps", "peak", "valley", "hills"),
    "aerial": ("aerial", "drone", "aerial view", "landscape", "nature", "from above"),
    "waterfall": ("waterfall", "river", "stream", "water", "creek"),
    "night_sky": ("stars", "starry", "night sky", "milky way", "night", "astronomy", "timelapse"),
    "space": ("space", "earth", "planet", "globe", "orbit", "satellite"),
}
# Stand-Fotos zum Thema (Quelle Motiv) für „gemischt“/„Standbilder“
AMBIENT_PHOTO_TOPIC = {"clouds": "sky", "sea": "sea", "forest": "forest", "mountains": "mountains", "aerial": "landscape",
                       "waterfall": "nature", "night_sky": "sky", "space": "sky"}
# Wetter → ruhige Szene (kurze Suchbegriffe, Pixabay verlangt alle Wörter)
AMBIENT_WX = {
    "sunny": "sunny sky clouds", "clear-night": "starry sky", "partlycloudy": "clouds timelapse", "cloudy": "overcast clouds",
    "fog": "fog forest", "rainy": "rain", "pouring": "heavy rain", "lightning": "lightning", "lightning-rainy": "thunderstorm",
    "snowy": "snowfall", "snowy-rainy": "snowfall", "hail": "storm clouds", "windy": "wind grass", "windy-variant": "wind clouds",
    "exceptional": "storm clouds",
}
# Menschen, Fahrzeuge, Text und Effekte raus; Weltall/Sterne sind hier erwünscht
VIDEO_BAN = tuple(w for w in BAN if w not in ("space", "planet", "galaxy", "universe", "astronomy", "cosmos", "aurora",
                                              "northern lights", "aurora borealis", "bokeh", "abstract", "drop", "drops",
                                              "droplet", "droplets", "water drops", "drop of water")) + (
    "text", "logo", "intro", "countdown", "green screen", "chroma key", "particles", "loop animation", "animation", "motion graphics",
    "smoke", "fire", "explosion", "glitch", "drone shot city", "traffic")
_vsrc: dict[str, str] = {}
_vlocks: dict[str, Any] = {}


def fits_video(tags: str, words: tuple[str, ...], phase: str | None = None) -> bool:
    tl = _tags(tags)
    ws = set(tl) | {w for t in tl for w in t.split()}

    def has(cands: tuple[str, ...]) -> bool:
        return any(c in ws or c in tl for c in cands)

    if has(VIDEO_BAN) or has(BUILDINGS) or not has(words):
        return False
    if phase == "night":
        return has(PHASE_WORDS["night"])
    if phase == "day":
        return not has(PHASE_WORDS["night"])
    return True


def pick_rendition(videos: dict[str, Any], max_width: int) -> dict[str, Any] | None:
    """Größte Fassung bis max_width (Pixabay: large/medium/small/tiny); sonst die kleinste vorhandene."""
    cands = [v for v in (videos.get(k) or {} for k in ("large", "medium", "small", "tiny")) if v.get("url") and v.get("width")]
    if not cands:
        return None
    fit = [v for v in cands if int(v["width"]) <= max_width]
    return max(fit, key=lambda v: int(v["width"])) if fit else min(cands, key=lambda v: int(v["width"]))


def _vhit(vid: str, h: dict[str, Any], r: dict[str, Any]) -> dict[str, Any]:
    w = int(r.get("width") or 0)
    return {"type": "video", "url": f"{VIDEO_URL}/{vid}_{w}.mp4", "tags": str(h.get("tags") or ""),
            "duration": int(h.get("duration") or 0), "width": w, "height": int(r.get("height") or 0),
            "by": str(h.get("user") or ""), "link": str(h.get("pageURL") or ""), "thumb": str(r.get("thumbnail") or "")}


async def async_search_videos(hass: HomeAssistant, q: str, words: tuple[str, ...], max_width: int = 1280,
                              phase: str | None = None) -> list[dict[str, Any]]:
    """Videos zu einem Suchbegriff, 24 h zwischengespeichert (Pixabay verlangt das), höchstens 30 Treffer."""
    key = api_key(hass)
    if not key:
        raise PixabayError("no_key")
    max_width = max(640, min(3840, int(max_width)))
    ph = "night" if phase in ("night", "twilight_am", "twilight_pm") else "day" if phase == "day" else None
    ck = f"video|{q}|{max_width}|{ph}"
    hit = _cache.get(ck)
    if hit and time.time() - hit[0] < TTL:
        return hit[1]  # type: ignore[return-value]
    session = async_get_clientsession(hass)
    banned = await _banned(hass)
    out: list[dict[str, Any]] = []
    for page in (1, 2):
        params = {"key": key, "q": q, "video_type": "film", "safesearch": "true", "per_page": "100", "page": str(page),
                  "order": "popular", "min_width": "1280"}
        if "space" not in q:
            params["category"] = "nature"
        try:
            async with session.get(VIDEO_API, params=params, timeout=15, headers={"User-Agent": "HA-Panel"}) as resp:
                if resp.status == 429:
                    raise PixabayError("rate_limit")
                if resp.status == 400 and page > 1:
                    break
                if resp.status != 200:
                    text = (await resp.text())[:120]
                    raise PixabayError("invalid_key" if "key" in text.lower() else f"http_{resp.status}")
                data: dict[str, Any] = await resp.json(content_type=None)
        except PixabayError:
            raise
        except Exception as err:  # noqa: BLE001 – Netzfehler
            raise PixabayError(f"network: {err}") from err
        hits = data.get("hits") or []
        for h in hits:
            vid = str(h.get("id") or "")
            # ruhige Loops: 8–60 s, querformatig
            if not vid.isdigit() or "v" + vid in banned or not 8 <= int(h.get("duration") or 0) <= 60:
                continue
            r = pick_rendition(h.get("videos") or {}, max_width)
            if not r or int(r.get("height") or 1) > int(r.get("width") or 0) or not fits_video(str(h.get("tags") or ""), words, ph):
                continue
            _vsrc[f"{vid}_{int(r['width'])}"] = str(r["url"])
            out.append(_vhit(vid, h, r))
        if len(out) >= 30 or len(hits) < 100:
            break
    _cache[ck] = (time.time(), out)  # type: ignore[assignment]
    return out


async def async_ambient(hass: HomeAssistant, topics: list[str], kind: str = "mix", condition: str | None = None,
                        phase: str | None = None, max_width: int = 1280, orientation: str = "landscape",
                        local: bool = False) -> list[dict[str, Any]]:
    """Liste für den Schoner: Videos und/oder Standbilder; mit Wetter (condition) zur Wetterlage, sonst nach Themen."""
    topics = [t for t in topics if t in AMBIENT_TOPICS] or ["clouds", "sea", "forest"]
    out: list[dict[str, Any]] = []
    if kind in ("video", "mix"):
        if condition in AMBIENT_WX:
            out += await async_search_videos(hass, AMBIENT_WX[condition], COND_WORDS.get(condition, ()) + ("clouds", "sky"),
                                             max_width, phase)
        if len(out) < 6:
            for t in topics[:8]:
                p = phase if t != "night_sky" else None
                out += [x for x in await async_search_videos(hass, AMBIENT_Q[t], AMBIENT_WORDS[t], max_width, p) if x not in out]
    if kind in ("photo", "mix"):
        photos: list[dict[str, Any]] = []
        if condition:
            photos += await async_search(hass, condition, phase or "day", orientation, local=local)
        else:
            for t in dict.fromkeys(AMBIENT_PHOTO_TOPIC[t] for t in topics[:8]):
                photos += await async_search_topic(hass, t, orientation, phase, local)
        out += [{**p, "type": "photo"} for p in photos]
    return out


def _vdir(hass: HomeAssistant) -> str:
    return hass.config.path("hapanel", "pixabay_video")


def _trim_videos(folder: str) -> None:
    files = sorted((os.path.join(folder, n) for n in os.listdir(folder) if n.endswith(".mp4")), key=os.path.getmtime)
    total = sum(os.path.getsize(f) for f in files)
    for old in files:
        if total <= VIDEO_MAX_BYTES:
            break
        try:
            total -= os.path.getsize(old)
            os.remove(old)
        except OSError:
            pass


class PixabayVideoView(HomeAssistantView):
    """ab 3.2.6: liefert ein Pixabay-Video aus dem lokalen Speicher (Range für die App), lädt es beim ersten Abruf."""

    url = VIDEO_URL + "/{name}"
    name = "api:hapanel:pixabay_video"
    requires_auth = True

    async def get(self, request: web.Request, name: str) -> web.StreamResponse:
        hass: HomeAssistant = request.app["hass"]
        stem = name.removesuffix(".mp4")
        vid, _, w = stem.partition("_")
        if not vid.isdigit() or not w.isdigit():
            return web.Response(status=404)
        folder = _vdir(hass)
        path = os.path.join(folder, stem + ".mp4")
        lock = _vlocks.setdefault(stem, asyncio.Lock())
        async with lock:
            resp_err = await self._fetch(hass, folder, path, stem)
        _vlocks.pop(stem, None)
        if resp_err:
            return web.Response(status=resp_err)
        return web.FileResponse(path, headers={"Cache-Control": "private, max-age=86400"})

    @staticmethod
    async def _fetch(hass: HomeAssistant, folder: str, path: str, stem: str) -> int:
        """Lädt die Datei, falls sie fehlt; 0 = vorhanden, sonst HTTP-Fehlercode."""
        if not await hass.async_add_executor_job(os.path.isfile, path):
            src = _vsrc.get(stem)
            if not src:
                return 404
            await hass.async_add_executor_job(lambda: os.makedirs(folder, exist_ok=True))
            tmp = path + ".part"
            try:
                async with async_get_clientsession(hass).get(src, timeout=120) as resp:
                    if resp.status != 200:
                        return 502
                    f = await hass.async_add_executor_job(open, tmp, "wb")
                    try:
                        async for chunk in resp.content.iter_chunked(256 * 1024):
                            await hass.async_add_executor_job(f.write, chunk)
                    finally:
                        await hass.async_add_executor_job(f.close)
            except Exception:  # noqa: BLE001
                await hass.async_add_executor_job(lambda: os.path.exists(tmp) and os.remove(tmp))
                return 502
            await hass.async_add_executor_job(os.replace, tmp, path)
            await hass.async_add_executor_job(_trim_videos, folder)
        return 0
