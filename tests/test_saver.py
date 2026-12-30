"""Bildschirmschoner (HP-043, ab 0.55.0)."""

import pytest

pytest.importorskip("homeassistant")

from custom_components.hapanel import saver  # noqa: E402


def test_defaults_and_bounds():
    assert saver.config({}) == saver.DEFAULTS
    cfg = saver.config({"saver": {"enabled": 1, "after": 1, "content": "x", "clock": "analog", "weather": "sensor.t",
                                  "entities": ["calendar.a", "calendar.a", "zone.home", "todo.b"] + [f"sensor.s{i}" for i in range(10)]}})
    assert cfg["enabled"] is True and cfg["after"] == 5 and cfg["content"] == "clock" and cfg["clock"] == "analog"
    assert cfg["weather"] == "" and cfg["entities"][:2] == ["calendar.a", "todo.b"] and len(cfg["entities"]) == saver.MAX_ENTITIES
    assert saver.payload({"saver": {"content": "photos"}}) == {"type": "saver_config", "config": {**saver.DEFAULTS, "content": "photos"}}


def test_entity_order_kept() -> None:
    """ab 3.2.0b3 (Int#63): Info-Entitäten umsortiert – die Reihenfolge bleibt erhalten."""
    cfg = saver.config({"saver": {"entities": ["todo.b", "sensor.c", "calendar.a"]}})
    assert cfg["entities"] == ["todo.b", "sensor.c", "calendar.a"]


def test_layout_options() -> None:
    """ab 0.61.0 (HP-110): Lage, Größe, Uhr- und Inhaltsoptionen."""
    from custom_components.hapanel import saver

    cfg = saver.normalize({"positions": {"clock": "tr", "date": "xx", "foo": "c"}, "sizes": {"clock": "l", "weather": "huge"},
                           "time_format": "12", "face_style": "roman", "ticks": "bad", "border": False,
                           "entity_content": ["state", "icon", "x"], "media_content": "title"})
    assert cfg["positions"] == {"clock": "tr"}
    assert cfg["sizes"] == {"clock": "l"}
    assert cfg["time_format"] == "12" and cfg["face_style"] == "roman" and cfg["ticks"] == "minute" and cfg["border"] is False
    assert cfg["entity_content"] == ["icon", "state"]
    assert cfg["media_content"] == ["title", "artist"]
    assert saver.default_slot("photos") == "bl" and saver.default_slot("clock") == "c"


def test_pixabay_motif_filter():
    from custom_components.hapanel import pixabay
    assert pixabay.query("cloudy", "night", "landscape") == "night clouds landscape"
    assert pixabay.fits("night, clouds, landscape, moon", "cloudy", "night", "landscape")
    assert not pixabay.fits("night, clouds, landscape, stars", "cloudy", "night", "landscape")
    assert not pixabay.fits("rain, landscape, moon, night", "rainy", "night", "landscape")
    assert not pixabay.fits("night, clouds, castle, landscape", "cloudy", "night", "landscape")
    assert pixabay.fits("night, clouds, city, skyline", "cloudy", "night", "city")
    assert not pixabay.fits("moon, night, clouds", "cloudy", "night", "landscape")
    assert saver.normalize({"photo_motifs": ["city", "x"]})["photo_motifs"] == ["city"]
    assert saver.normalize({"photo_motifs": ["x"]})["photo_motifs"] == ["landscape"]
    assert saver.config({"saver": {"photo_source": "weather", "photo_motif": "forest"}})["photo_motifs"] == ["forest"]


def test_backdrop():
    assert saver.normalize({})["backdrop"] == "tiles"
    assert saver.normalize({"backdrop": "scrim"})["backdrop"] == "scrim"
    assert saver.normalize({"backdrop": "x"})["backdrop"] == "tiles"


def test_weather_source_and_pixabay_query():
    from custom_components.hapanel import pixabay, saver
    assert saver.normalize({"weather_source": "pixabay"})["weather_source"] == "pixabay"
    assert saver.normalize({"weather_source": "pexels"})["weather_source"] == "pixabay"
    assert saver.normalize({"weather_source": "x"})["weather_source"] == "repo"
    assert pixabay.query("rainy", "night") == "rain night landscape"
    assert pixabay.query("partlycloudy", "dusk") == "clouds sun landscape sunset"
    assert pixabay.query("clear-night", "night") == "starry night landscape"
    assert pixabay.fits("night, moon, clouds, night sky, landscape", "cloudy", "night")
    assert not pixabay.fits("sky, clouds, blue sky, landscape", "cloudy", "night")
    assert not pixabay.fits("thunderstorm, clouds, night, landscape", "cloudy", "night")
    assert not pixabay.fits("moon, clouds, night, landscape", "cloudy", "day")
    assert pixabay.query("unknown", "day") == "clouds landscape"
    # ab 1.1.0b4: feine Stufen nach Sonnenstand
    assert pixabay.query("sunny", "sunset").endswith("sunset") and "twilight" in pixabay.query("cloudy", "twilight_am")
    assert pixabay.fits_topic("lake, blue hour, mountains", "nature", "twilight_pm")
    assert not pixabay.fits_topic("lake, golden hour, mountains", "nature", "day")


def test_photo_source_migration():
    """ab 0.63.0: gemischte Quellenliste → eine Quelle; Zufallsfotos → Motiv, „Animiert“ → bewegtes Wetter."""
    cfg = saver.config({"saver": {"photos": "wetter\nmedia-source://media_source/local/a", "weather_style": "animated"}})
    assert cfg["photo_source"] == "weather" and cfg["weather_fx"] is True and cfg["photos"] == "media-source://media_source/local/a"
    assert "weather_style" not in cfg
    assert saver.config({"saver": {"photos": "wetter", "weather_style": "photo"}})["weather_fx"] is False
    cfg = saver.config({"saver": {"photos": "zufall", "photo_change": "weather"}})
    assert cfg["photo_source"] == "motif" and cfg["photos"] == ""
    assert cfg["change_timer"] is False and cfg["change_phase"] is True and cfg["change_weather"] is False  # Wetter nur bei Quelle weather
    cfg = saver.config({"saver": {"photo_source": "weather", "photo_change": "off", "motif_topic": "sea"}})
    assert (cfg["change_timer"], cfg["change_phase"], cfg["change_weather"]) == (False, False, False) and cfg["motif_topics"] == ["sea"]
    assert "photo_change" not in cfg and "motif_topic" not in cfg
    cfg = saver.config({"saver": {"photos": "camera.tuer\nimage.karte"}})
    assert cfg["photo_source"] == "entities" and cfg["photo_entities"] == ["camera.tuer", "image.karte"] and cfg["photos"] == ""
    cfg = saver.config({"saver": {"photos": "https://x/y.jpg\ncamera.tuer"}})
    assert cfg["photo_source"] == "own" and cfg["photos"] == "https://x/y.jpg" and cfg["photo_entities"] == ["camera.tuer"]
    # neuer Stand bleibt, Schlüsselwörter fliegen aus „photos“
    cfg = saver.normalize({"photo_source": "own", "photos": "zufall\nhttps://a/b.jpg", "photo_entities": ["sensor.x", "camera.a", "camera.a"],
                           "entity_layout": "grid", "entity_refresh": 1, "photo_fit": "contain", "motif_topics": ["x", "sea", "city"]})
    assert cfg["photos"] == "https://a/b.jpg" and cfg["photo_entities"] == ["camera.a"]
    assert cfg["entity_layout"] == "grid" and cfg["entity_refresh"] == 2 and cfg["photo_fit"] == "contain" and cfg["motif_topics"] == ["sea", "city"]
    assert saver.normalize({"photo_source": "x", "motif_topics": ["y"]})["motif_topics"] == ["nature"]
    # ab 1.1.0b2: Tageszeit auch bei eigenen Fotos (Ordner-/Dateiname), nicht bei Bildentitäten
    assert saver.normalize({"photo_source": "own", "change_phase": True})["change_phase"] is True
    assert saver.normalize({"photo_source": "entities", "change_phase": True})["change_phase"] is False
    # ab 1.2.0b2: Datum in der Uhr (feste Reihenfolge, nur bekannte Teile), Vorhersage-Bild, weitere Zifferblätter
    cfg = saver.normalize({"clock_date": ["month-long", "x", "weekday-short"], "forecast_photo": 1, "face_style": "roman_upright"})
    assert cfg["clock_date"] == ["weekday-short", "month-long"] and "forecast_photo" not in cfg and cfg["face_style"] == "roman_upright"
    assert saver.normalize({})["clock_date"] == [] and "forecast_photo" not in saver.normalize({})


def test_pixabay_topic_filter():
    from custom_components.hapanel import pixabay
    assert pixabay.fits_topic("sea, beach, waves", "sea")
    assert not pixabay.fits_topic("sea, beach, woman", "sea")
    assert not pixabay.fits_topic("mountains, castle", "mountains")
    assert pixabay.fits_topic("city, skyline, night", "city")
    assert not pixabay.fits_topic("flowers, garden", "sea")
    assert pixabay.fits_topic("sea, beach, sunset", "sea", "dusk") and not pixabay.fits_topic("sea, beach", "sea", "dusk")
    assert not pixabay.fits_topic("sea, beach, night", "sea", "day") and pixabay.fits_topic("sea, beach", "sea", None)


def test_backdrop_opacity():
    """ab 2.4.7 (HP-120): Deckkraft 0–100, sonst automatisch (-1)."""
    assert saver.normalize({})["backdrop_opacity"] == -1
    assert saver.normalize({"backdrop_opacity": 40})["backdrop_opacity"] == 40
    assert saver.normalize({"backdrop_opacity": 140})["backdrop_opacity"] == -1
    assert saver.normalize({"backdrop_opacity": "x"})["backdrop_opacity"] == -1


def test_tap_through():
    """ab 3.2.6b4 (#90): erstes Tippen schaltet beim Dashboard-Schoner, ab Werk aus."""
    assert saver.normalize({})["tap_through"] is False
    assert saver.normalize({"content": "dashboard", "tap_through": True})["tap_through"] is True


def test_page_weather():
    """ab 3.2.6b5: Glas-Wetter über dem Dashboard-Schoner, ab Werk aus."""
    assert saver.normalize({})["page_weather"] is False
    assert saver.normalize({"content": "dashboard", "page_weather": True})["page_weather"] is True


def test_gestures_and_entity_names():
    """ab 2.4.7b6 (HP-115/121): Gesten im Schoner, Namen und mehrzeilige Info-Entitäten."""
    cfg = saver.normalize({})
    assert cfg["gestures"] is True and cfg["gesture_actions"]["left"] == "next" and cfg["gesture_actions"]["double"] == "pause"
    cfg = saver.normalize({"gestures": False, "gesture_actions": {"left": "ha", "up": "bogus", "x": "next"}})
    assert cfg["gestures"] is False and cfg["gesture_actions"]["left"] == "ha" and cfg["gesture_actions"]["up"] == "close"
    assert set(cfg["gesture_actions"]) == set(saver.GESTURE_KINDS)
    cfg = saver.normalize({"entities": ["sensor.a", "sensor.b", "sensor.c"], "entity_multiline": 1, "entity_names": {
        "sensor.a": " Küche ", "sensor.b": {"type": "area"}, "sensor.c": [{"type": "device"}, {"type": "text", "text": "x"}, {"type": "bad"}],
        "sensor.gone": "weg"}})
    assert cfg["entity_multiline"] is True
    assert cfg["entity_names"] == {"sensor.a": "Küche", "sensor.b": {"type": "area"},
                                   "sensor.c": [{"type": "device"}, {"type": "text", "text": "x"}]}
    assert saver.normalize({"entities": ["sensor.a"], "entity_names": {"sensor.a": ""}})["entity_names"] == {}


def test_saver_gesture_default_once():
    """ab 2.4.7b6 (HP-115): Schoner-Geste (2 Finger nach unten) einmalig ergänzen, nicht über eigene Belegung."""
    from custom_components.hapanel import gestures

    dev: dict = {"hardware": {"gesture_combos": [{"name": "Notfall-Neustart", "seq": "tap1,tap1,tap1,tap1,tap1,down1", "action": "restart"}]}}
    assert gestures.add_saver_default(dev) is True
    assert [c["seq"] for c in dev["gesture_combos"] if "where" not in c] == ["tap1,tap1,tap1,tap1,tap1,down1", "down2"]
    dev["gesture_combos"] = dev["gesture_combos"][:1]
    assert gestures.add_saver_default(dev) is False and len(dev["gesture_combos"]) == 1
    assert [c["seq"] for c in gestures.config({}) if "where" not in c] == ["tap1,tap1,tap1,tap1,tap1,down1", "down2"]
    taken = {"gesture_combos": [{"name": "Radio", "seq": "down2", "action": "ha"}]}
    assert gestures.add_saver_default(taken) is True and [c for c in taken["gesture_combos"] if "where" not in c] == [{"name": "Radio", "seq": "down2", "action": "ha"}]


def test_gestures_saver_merged():
    """ab 3.2.9a12: eine Gestenliste für Dashboard und Schoner; alte Schoner-Belegung wird übernommen."""
    from custom_components.hapanel import gestures

    dev: dict = {"saver": {"gesture_actions": {"left": "ha", "up": "none"}}, "gesture_combos": []}
    moved = [c for c in gestures.config(dev) if c.get("where") == "saver"]
    assert [(c["seq"], c["action"]) for c in moved] == [("left1", "ha"), ("right1", "saver_prev"), ("down1", "screen_off"), ("tap1,tap1", "saver_pause")]
    assert gestures.move_saver(dev) is True and gestures.move_saver(dev) is False and dev["gesture_saver_moved"] is True
    p = gestures.payload(dev)
    assert all("where" in c for c in p["saver_gestures"]) and not any(c.get("where") == "saver" for c in p["gestures"])
    # Regeln: Schoner nur einzelnes Wischen/Doppeltippen, beide nur mit 2–3 Fingern, Schoner-Aktionen nur im Schoner
    n = gestures.normalize([
        {"name": "a", "seq": "tap1,tap1,tap1", "action": "ha", "where": "saver"},
        {"name": "b", "seq": "left1", "action": "toggle", "target": "light.x", "where": "both"},
        {"name": "c", "seq": "left2", "action": "saver_next", "where": "both"},
        {"name": "d", "seq": "left2", "action": "toggle", "target": "light.x", "where": "both"},
        {"name": "e", "seq": "left2", "action": "ha", "where": "saver"},
        {"name": "f", "seq": "left2", "action": "ha"},
        {"name": "g", "seq": "left1", "action": "saver_next", "where": "saver"},
        {"name": "h", "seq": "left1", "action": "ha"},
    ])
    assert [c["name"] for c in n] == ["d", "g", "h"]


def test_weather_station():
    """ab 3.1.4b6 (#58): Sensoren der Wetterstation, nur passende Domänen."""
    from custom_components.hapanel import saver
    assert saver.config({})["station_rain"] == ""
    cfg = saver.normalize({"station_temperature": "sensor.aussen_temp", "station_humidity": "weather.x",
                           "station_rain": "binary_sensor.regen"})
    assert cfg["station_temperature"] == "sensor.aussen_temp" and cfg["station_humidity"] == "" and cfg["station_rain"] == "binary_sensor.regen"
    assert saver.normalize({"station_rain": "sensor.regen_rate"})["station_rain"] == "sensor.regen_rate"
    assert saver.normalize({"station_rain": "switch.x"})["station_rain"] == ""


def test_pixabay_season_and_region():
    """ab 3.1.5rc5 (HP-144): Jahreszeit nach Monat/Hemisphäre, Klimazone nach Breitengrad, Filter ohne Widersprüche."""
    from datetime import datetime
    from types import SimpleNamespace
    from custom_components.hapanel import pixabay

    def ctx(lat, month):
        return pixabay.local_context(SimpleNamespace(config=SimpleNamespace(latitude=lat)), datetime(2026, month, 15))

    assert ctx(48.1, 12) == ("winter", "temperate")
    assert ctx(48.1, 7) == ("summer", "temperate")
    assert ctx(48.1, 10) == ("autumn", "temperate")
    assert ctx(48.1, 4) == ("spring", "temperate")
    assert ctx(-33.9, 12) == ("summer", "subtropical")
    assert ctx(-37.8, 7) == ("winter", "temperate")
    assert ctx(1.3, 12) == (None, "tropical")
    assert ctx(64.1, 1) == ("winter", "polar")
    # Sommer: kein Schnee, kein Herbstlaub; Schneewetter darf Schnee zeigen
    assert not pixabay.fits_local("landscape, snow, sunny", "sunny", "summer", "temperate")
    assert not pixabay.fits_local("autumn, forest, sunny", "sunny", "summer", "temperate")
    assert pixabay.fits_local("meadow, summer, sunny", "sunny", "summer", "temperate")
    assert pixabay.fits_local("snow, landscape, winter", "snowy", "summer", "temperate")
    # Winter: kein Frühling/Sommer
    assert not pixabay.fits_local("cherry blossom, sunny, sky", "sunny", "winter", "temperate")
    assert pixabay.fits_local("winter, snow, sunny, mountains", "sunny", "winter", "temperate")
    # Klimazone: Palmen nur in warmen Zonen, kein Schnee in den Tropen
    assert not pixabay.fits_local("beach, palm trees, sunny", "sunny", "summer", "temperate")
    assert pixabay.fits_local("beach, palm trees, sunny", "sunny", None, "tropical")
    assert not pixabay.fits_local("snow, mountains", "cloudy", None, "tropical")
    assert pixabay.fits_local("anything", "sunny", None, None)
    # Jahreszeit-Suche: Wetter darf weiter hinten stehen, Bindestriche zählen wie Leerzeichen
    t = "winter, snow, mountain, alpine, forest, fir, evergreen, snowy, landscape, nature, blue-sky, peak"
    assert not pixabay.fits(t, "sunny", "day", "landscape")
    assert pixabay.fits(t, "sunny", "day", "landscape", 12)


def test_preview_tag_kinds():
    """ab 3.1.7b1: Vorschau ordnet Schlagworte dem Grund zu (Wetter, Tageszeit, Jahreszeit, Region, Motiv)."""
    from custom_components.hapanel import pixabay
    kinds = dict(map(tuple, pixabay.tag_kinds("rain, Night, winter-landscape, forest, palm, bench", "rainy", "night", "winter", "subtropical", "forest")))
    assert kinds == {"rain": "weather", "night": "phase", "winter landscape": "season", "forest": "motif", "palm": "zone", "bench": "other"}
    topic = dict(map(tuple, pixabay.tag_kinds("sea, beach, summer", None, None, "summer", "temperate", topic="sea")))
    assert topic == {"sea": "motif", "beach": "motif", "summer": "season"}
    hit = pixabay._hit("123", {"user": "a", "pageURL": "p", "webformatURL": "w"}, "rain, sky")
    assert hit["url"].endswith("/123.jpg") and hit["thumb"] == "w" and hit["tags"] == "rain, sky"


def test_agenda_settings() -> None:
    """ab 3.2.2b5: Termine & To-dos im Schoner – Listen nach Domäne gefiltert, Zeiten begrenzt."""
    cfg = saver.config({"saver": {"agenda_calendars": ["calendar.a", "todo.x", "calendar.a", "calendar.b"],
                                  "agenda_todos": ["todo.x", "calendar.a"], "agenda_before": "1440", "agenda_after": -5,
                                  "agenda_until": "start", "agenda_todo_without_due": "show", "agenda_keep_overdue": False,
                                  "agenda_max": 99, "agenda_days_ahead": "x", "positions": {"agenda": "tr"}}})
    assert cfg["agenda_calendars"] == ["calendar.a", "calendar.b"] and cfg["agenda_todos"] == ["todo.x"]
    assert cfg["agenda_before"] == 1440 and cfg["agenda_after"] == 0 and cfg["agenda_max"] == 10
    assert cfg["agenda_days_ahead"] == saver.DEFAULTS["agenda_days_ahead"]
    assert cfg["agenda_until"] == "start" and cfg["agenda_todo_without_due"] == "show" and cfg["agenda_keep_overdue"] is False
    assert cfg["positions"]["agenda"] == "tr"
    d = saver.config({})
    assert d["agenda_calendars"] == [] and d["agenda_before"] == 60 and d["agenda_keep_overdue"] is True


def test_agenda_style_and_tap() -> None:
    """ab 3.2.4b1: Aussehen list|tiles|timeline und Antippen details|card|none, Unbekanntes = Standard."""
    d = saver.config({})
    assert d["agenda_style"] == "list" and d["agenda_tap"] == "details"
    cfg = saver.config({"saver": {"agenda_style": "timeline", "agenda_tap": "card"}})
    assert cfg["agenda_style"] == "timeline" and cfg["agenda_tap"] == "card"
    cfg = saver.config({"saver": {"agenda_style": "x", "agenda_tap": 3}})
    assert cfg["agenda_style"] == "list" and cfg["agenda_tap"] == "details"
    assert saver.config({"saver": {"agenda_tap": "none"}})["agenda_tap"] == "none"


def test_agenda_sources() -> None:
    """ab 3.2.4b3: eigene Werte je Kalender/To-do-Liste, "all" = alle anstehenden, nur gewählte Quellen, Ungültiges fällt weg."""
    assert saver.config({})["agenda_sources"] == {}
    cfg = saver.config({"saver": {
        "agenda_calendars": ["calendar.a"], "agenda_todos": ["todo.routinen"], "agenda_before": "all",
        "agenda_sources": {
            "todo.routinen": {"before": "all", "keep_overdue": False, "todo_without_due": "show", "until": "start", "days_ahead": 9},
            "calendar.a": {"before": 99999999, "after": "x", "until": "start", "days_ahead": 90, "keep_overdue": True},
            "calendar.weg": {"before": 10},
        }}})
    assert cfg["agenda_before"] == "all"
    assert cfg["agenda_sources"] == {
        "todo.routinen": {"before": "all", "keep_overdue": False, "todo_without_due": "show"},
        "calendar.a": {"before": 60 * 24 * 30, "until": "start", "days_ahead": 60},
    }
    assert saver.config({"saver": {"agenda_before": "x"}})["agenda_before"] == 60


def test_ambient_settings() -> None:
    """ab 3.2.6 (HP-153): Quelle „Ambient“ – Themen, Art, Wetter folgen, Qualität."""
    cfg = saver.config({"saver": {"photo_source": "ambient", "ambient_topics": ["space", "x", "sea"], "ambient_kind": "video",
                                  "ambient_weather": False, "ambient_quality": "720", "change_weather": True, "change_phase": True}})
    assert cfg["photo_source"] == "ambient" and cfg["ambient_topics"] == ["sea", "space"] and cfg["ambient_kind"] == "video"
    assert cfg["ambient_weather"] is False and cfg["ambient_quality"] == "720" and cfg["change_weather"] and cfg["change_phase"]
    d = saver.config({"saver": {"photo_source": "ambient", "ambient_topics": [], "ambient_kind": "?", "ambient_quality": "4k"}})
    assert d["ambient_topics"] == ["clouds", "sea", "forest"] and d["ambient_kind"] == "mix" and d["ambient_quality"] == "auto"


def test_ambient_video_filter_and_rendition() -> None:
    from custom_components.hapanel import pixabay

    assert pixabay.fits_video("ocean, waves, sea, beach", pixabay.AMBIENT_WORDS["sea"])
    assert not pixabay.fits_video("ocean, woman, beach", pixabay.AMBIENT_WORDS["sea"])
    assert not pixabay.fits_video("intro, logo, clouds", pixabay.AMBIENT_WORDS["clouds"])
    assert pixabay.fits_video("earth, space, planet", pixabay.AMBIENT_WORDS["space"])
    assert pixabay.fits_video("stars, night sky, milky way", pixabay.AMBIENT_WORDS["night_sky"], "night")
    assert not pixabay.fits_video("clouds, sky, sunny", pixabay.AMBIENT_WORDS["clouds"], "night")
    v = {"large": {"url": "l", "width": 3840, "height": 2160}, "medium": {"url": "m", "width": 1920, "height": 1080},
         "small": {"url": "s", "width": 1280, "height": 720}, "tiny": {"url": "t", "width": 960, "height": 540}}
    assert pixabay.pick_rendition(v, 1280)["url"] == "s" and pixabay.pick_rendition(v, 1920)["url"] == "m"
    assert pixabay.pick_rendition(v, 640)["url"] == "t" and pixabay.pick_rendition({}, 1280) is None


def test_agenda_lists_without_limit() -> None:
    """Ab 3.3.0b2: beliebig viele Kalender und To-do-Listen (vorher bis 8)."""
    cals = [f"calendar.c{i}" for i in range(15)]
    todos = [f"todo.t{i}" for i in range(12)]
    cfg = saver.config({"saver": {"agenda_calendars": cals, "agenda_todos": todos}})
    assert cfg["agenda_calendars"] == cals and cfg["agenda_todos"] == todos


def test_person_agenda_lists_without_limit() -> None:
    """Benutzer-Ebene kappt Kalender/Listen ab 3.3.0b2 ebenfalls nicht mehr."""
    from custom_components.hapanel import modes

    cals = [f"calendar.c{i}" for i in range(11)]
    assert modes.normalize_value("agenda_calendars", cals + ["calendar.c0"]) == cals
