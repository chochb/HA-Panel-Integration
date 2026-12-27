"""Anlass-Animationen im Schoner (ab 3.2.8)."""

from datetime import date, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

pytest.importorskip("homeassistant")

from homeassistant.util import dt as dt_util  # noqa: E402

from custom_components.hapanel import fx, saver  # noqa: E402


def test_catalog_files_exist() -> None:
    cat = fx.catalog()
    assert len(cat) >= 15
    for c in cat:
        assert (fx.DIR / f"{c['id']}.json").is_file(), c["id"]
        assert c["mode"] in fx.MODES
    # jede Quelle eines Anlasses hat Animationen
    for occ, sources in fx.SOURCES.items():
        assert [a for s in sources for a in fx.anims(s)], occ
    readme = (fx.DIR / "README.md").read_text(encoding="utf-8")
    assert all(f"{c['id']}.json" in readme for c in cat)
    assert (fx.DIR / "LICENSE").is_file()


def test_easter() -> None:
    assert fx.easter(2026) == date(2026, 4, 5)
    assert fx.easter(2027) == date(2027, 3, 28)
    assert fx.easter(2030) == date(2030, 4, 21)


def test_holidays() -> None:
    ids = lambda d: [h[0] for h in fx.holidays_on(d)]  # noqa: E731
    assert ids(date(2026, 12, 24)) == ["christmas"]
    assert ids(date(2026, 12, 6)) == ["advent"]
    assert ids(date(2026, 10, 31)) == ["halloween"]
    assert ids(date(2027, 3, 26)) == ["easter"]       # Karfreitag
    assert ids(date(2027, 2, 8)) == ["carnival"]      # Rosenmontag 2027
    assert ids(date(2026, 7, 1)) == []
    (hid, start, end), = fx.holidays_on(date(2026, 12, 31))
    assert hid == "newyear" and start.hour == 18 and end.year == 2027 and end.hour == 3
    (hid, start, _), = fx.holidays_on(date(2027, 1, 1))
    assert hid == "newyear" and start.year == 2026


def test_season() -> None:
    assert fx.season_on(date(2026, 12, 27), 50.0) == "winter"
    assert fx.season_on(date(2026, 7, 1), 50.0) is None
    assert fx.season_on(date(2026, 7, 1), -35.0) == "winter"
    assert fx.season_on(date(2026, 12, 27), 10.0) is None


@pytest.mark.parametrize(("title", "name"), [
    ("Geburtstag Anna", "Anna"), ("Anna Geburtstag", "Anna"), ("Geburtstag von Max Muster", "Max Muster"),
    ("Anna's Birthday", "Anna"), ("🎂 Paul", None), ("Birthday: Lisa", "Lisa"), ("Anniversaire de Léa", "Léa"),
    ("Zahnarzt", None), ("Geburtstag", ""),
])
def test_birthday_name(title: str, name: str | None) -> None:
    assert fx.birthday_name(title) == name


def test_saver_keys() -> None:
    cfg = saver.config({})
    assert cfg["fx"] is False and cfg["fx_kinds"] == ["season", "holiday", "birthday"] and cfg["fx_interval"] == 15
    cfg = saver.config({"saver": {"fx": 1, "fx_kinds": ["birthday", "x"], "fx_holidays": ["halloween", "foo"],
                                  "fx_calendars": ["calendar.a", "sensor.b"], "fx_interval": 999, "fx_night": 1,
                                  "fx_dash": 1, "fx_dash_interval": 0}})
    assert cfg["fx"] is True and cfg["fx_kinds"] == ["birthday"] and cfg["fx_holidays"] == ["halloween"]
    assert cfg["fx_calendars"] == ["calendar.a"] and cfg["fx_interval"] == 240 and cfg["fx_night"] is True
    assert cfg["fx_dash"] is True and cfg["fx_dash_interval"] == 60


async def test_plan() -> None:
    tz = dt_util.get_default_time_zone()
    events = {"calendar.geb": {"events": [{"summary": "Geburtstag Anna"}, {"summary": "Müll"}]}}
    hass = SimpleNamespace(config=SimpleNamespace(latitude=48.0), states=SimpleNamespace(get=lambda e: object()),
                           services=SimpleNamespace(async_call=AsyncMock(return_value=events)))
    cfg = saver.config({"saver": {"fx": True, "fx_calendars": ["calendar.geb"]}})
    plan = await fx.async_plan(hass, cfg, datetime(2026, 12, 31, 12, tzinfo=tz))
    ids = [o["id"] for o in plan["occasions"]]
    assert ids == ["birthday", "newyear", "winter"]
    assert plan["occasions"][0]["names"] == ["Anna"]
    ny = plan["occasions"][1]
    assert ny["night"] is True and ny["to"] - ny["from"] == 9 * 3600
    assert all(a["url"].startswith("/api/hapanel/fx/") for o in plan["occasions"] for a in o["anims"])
    # nur Feiertage, Halloween abgewählt
    cfg = saver.config({"saver": {"fx_kinds": ["holiday"], "fx_holidays": ["christmas"]}})
    plan = await fx.async_plan(hass, cfg, datetime(2026, 10, 31, 12, tzinfo=tz))
    assert plan["occasions"] == []


def test_test_occasion() -> None:
    o = fx.test_occasion("birthday", "Max")
    assert o["names"] == ["Max"] and o["anims"]
    assert fx.test_occasion("nope") is None
