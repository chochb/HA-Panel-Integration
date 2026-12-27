"""Lustige Anlass-Animationen im Bildschirmschoner (ab 3.2.8, App ab 3.4.7).

Kurze Lottie-Animationen über Foto oder Uhr: Jahreszeit (Schneemann im Winter), Feiertage (Silvester-Feuerwerk,
Ostern, Halloween, Advent, Weihnachten, Karneval) und Geburtstage aus HA-Kalendern (Torte, Konfetti, „Alles Gute, Anna!“).
Die Animationen liegen in fx/ (LottieFiles, Lottie Simple License, siehe fx/README.md) und kommen über die Integration
(/api/hapanel/fx/<id>.json), nicht aus der APK – neue Motive brauchen kein App-Update.

Die Integration rechnet aus, welche Anlässe heute gelten (Plan, nach Vorrang Geburtstag > Feiertag > Jahreszeit);
die App wählt daraus, wann sie spielt (Häufigkeit, nicht nachts, nicht in „Nicht stören“/„Schlafen“).
"""

from __future__ import annotations

import json
import logging
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

DIR = Path(__file__).parent / "fx"
URL = "/api/hapanel/fx"
KINDS = ("season", "holiday", "birthday")
HOLIDAYS = ("newyear", "carnival", "easter", "halloween", "advent", "christmas")
MODES = ("corner", "full", "fly", "walk", "hang")
# Anlass → Animationen aus dem Katalog (Nikolaus und Advent spielen die Weihnachtsmotive, Karneval Konfetti)
SOURCES = {"winter": ("winter",), "newyear": ("newyear",), "carnival": ("carnival", "birthday:confetti"), "easter": ("easter",),
           "halloween": ("halloween",), "advent": ("christmas", "winter"), "christmas": ("christmas",), "birthday": ("birthday",)}
# Wörter im Termintitel, die einen Geburtstag kennzeichnen (7 Sprachen + Slowakisch); der Rest des Titels ist der Name
BIRTHDAY_WORDS = ("geburtstag", "birthday", "bday", "b-day", "anniversaire", "verjaardag", "cumpleaños", "compleanno",
                  "urodziny", "narodeniny", "geb.")
_NAME = re.compile(r"^[A-Za-z0-9_]+$")
_catalog: list[dict[str, Any]] | None = None


def catalog() -> list[dict[str, Any]]:
    """Katalog der mitgelieferten Animationen (fx/catalog.json), einmal gelesen."""
    global _catalog
    if _catalog is None:
        try:
            _catalog = [c for c in json.loads((DIR / "catalog.json").read_text(encoding="utf-8")) if c.get("mode") in MODES]
        except (OSError, ValueError) as err:
            _LOGGER.warning("HA Panel: animation catalog not readable: %s", err)
            _catalog = []
    return _catalog


def anims(source: str) -> list[dict[str, Any]]:
    """Animationen einer Quelle: „occasion“ (alle des Anlasses) oder „occasion:id“ (genau eine)."""
    occ, _, one = source.partition(":")
    return [{"id": c["id"], "url": f"{URL}/{c['id']}.json", "mode": c["mode"], "seconds": c.get("seconds", 3)}
            for c in catalog() if c["occasion"] == occ and (not one or c["id"] == one)]


def easter(year: int) -> date:
    """Ostersonntag (gregorianisch, Meeus/Jones/Butcher)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def holidays_on(day: date) -> list[tuple[str, datetime | None, datetime | None]]:
    """Feiertage an einem Tag: (Anlass, ab, bis) – ab/bis nur, wenn er nicht den ganzen Tag gilt (Silvester)."""
    out: list[tuple[str, datetime | None, datetime | None]] = []
    tz = dt_util.get_default_time_zone()
    md = (day.month, day.day)
    if md == (12, 31):
        out.append(("newyear", datetime(day.year, 12, 31, 18, tzinfo=tz), datetime(day.year + 1, 1, 1, 3, tzinfo=tz)))
    elif md == (1, 1):
        out.append(("newyear", datetime(day.year - 1, 12, 31, 18, tzinfo=tz), datetime(day.year, 1, 1, 3, tzinfo=tz)))
    if (12, 24) <= md <= (12, 26):
        out.append(("christmas", None, None))
    elif (12, 1) <= md <= (12, 23):
        out.append(("advent", None, None))
    if (10, 25) <= md <= (10, 31):
        out.append(("halloween", None, None))
    e = easter(day.year)
    if e - timedelta(days=2) <= day <= e + timedelta(days=1):
        out.append(("easter", None, None))
    if e - timedelta(days=52) <= day <= e - timedelta(days=46):   # Weiberfastnacht bis Aschermittwoch
        out.append(("carnival", None, None))
    return out


def season_on(day: date, latitude: float | None) -> str | None:
    """Jahreszeit mit eigenen Animationen (bisher nur Winter); Südhalbkugel gespiegelt, Tropen ohne Schneemann."""
    lat = latitude or 50.0
    if abs(lat) < 23.5:
        return None
    winter = (6, 7, 8) if lat < 0 else (12, 1, 2)
    return "winter" if day.month in winter else None


def birthday_name(summary: str) -> str | None:
    """Name aus einem Geburtstagstermin („Geburtstag Anna“, „Anna's Birthday“ …), sonst None."""
    s = (summary or "").strip()
    low = s.lower()
    word = next((w for w in BIRTHDAY_WORDS if w in low), None)
    if word is None:
        return None
    i = low.index(word)
    rest = (s[:i] + " " + s[i + len(word):])
    rest = re.sub(r"(?i)\b(von|of|de|di|van|der|des|du|la|el)\b|'s\b|’s\b|[🎂🎉🎈:()\-–]", " ", rest)
    name = " ".join(rest.split()).strip(" ,.")
    return name[:40]


async def async_birthdays(hass: HomeAssistant, calendars: list[str], day: date) -> list[str]:
    """Namen aus Geburtstagsterminen heute in den gewählten Kalendern (calendar.get_events)."""
    cals = [c for c in calendars if c.startswith("calendar.") and hass.states.get(c) is not None]
    if not cals:
        return []
    tz = dt_util.get_default_time_zone()
    start = datetime(day.year, day.month, day.day, tzinfo=tz)
    try:
        res = await hass.services.async_call("calendar", "get_events", {"entity_id": cals, "start_date_time": start.isoformat(),
                                             "end_date_time": (start + timedelta(days=1)).isoformat()}, blocking=True, return_response=True)
    except Exception as err:  # noqa: BLE001 – Kalender darf den Schoner nie stören
        _LOGGER.debug("HA Panel: birthday calendars not readable: %s", err)
        return []
    names: list[str] = []
    for data in (res or {}).values():
        for ev in (data or {}).get("events") or []:
            n = birthday_name(str(ev.get("summary") or ""))
            if n is not None and n not in names:
                names.append(n)
    return names


async def async_plan(hass: HomeAssistant, saver: dict[str, Any], now: datetime | None = None) -> dict[str, Any]:
    """Anlässe heute in Vorrang-Reihenfolge, je mit Animationen; die App spielt den ersten, der gerade gilt."""
    now = now or dt_util.now()
    day = now.date()
    kinds = [k for k in saver.get("fx_kinds") or KINDS if k in KINDS]
    occ: list[dict[str, Any]] = []
    if "birthday" in kinds:
        names = await async_birthdays(hass, list(saver.get("fx_calendars") or []), day)
        if names:
            occ.append({"id": "birthday", "names": names, "anims": anims("birthday")})
    if "holiday" in kinds:
        allowed = [h for h in saver.get("fx_holidays") or HOLIDAYS if h in HOLIDAYS]
        for hid, start, end in holidays_on(day):
            if hid in allowed:
                o: dict[str, Any] = {"id": hid, "anims": [a for s in SOURCES[hid] for a in anims(s)]}
                if start and end:
                    o.update({"from": int(start.timestamp()), "to": int(end.timestamp()), "night": True})
                occ.append(o)
    if "season" in kinds:
        s = season_on(day, hass.config.latitude)
        if s:
            occ.append({"id": s, "anims": anims(s)})
    tomorrow = dt_util.start_of_local_day(now) + timedelta(days=1)
    return {"occasions": [o for o in occ if o["anims"]], "valid_until": int(tomorrow.timestamp())}


def test_occasion(occasion: str, name: str = "") -> dict[str, Any] | None:
    """Anlass zum Ausprobieren (Konfigseite), unabhängig vom Datum."""
    if occasion not in SOURCES:
        return None
    o: dict[str, Any] = {"id": occasion, "anims": [a for s in SOURCES[occasion] for a in anims(s)], "night": True}
    if occasion == "birthday":
        o["names"] = [name or "Anna"]
    return o


class FxView(HomeAssistantView):
    """Liefert eine Animation aus fx/ (nur angemeldete Displays)."""

    url = URL + "/{name}"
    name = "api:hapanel:fx"
    requires_auth = True

    async def get(self, request: web.Request, name: str) -> web.StreamResponse:
        stem = name.removesuffix(".json")
        if not _NAME.match(stem) or not any(c["id"] == stem for c in catalog()):
            return web.Response(status=404)
        return web.FileResponse(DIR / f"{stem}.json", headers={"Cache-Control": "private, max-age=86400", "Content-Type": "application/json"})
