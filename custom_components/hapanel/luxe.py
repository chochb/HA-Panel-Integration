"""Versioned native Luxe presentation metadata; no dashboard or entity state mutation."""

from __future__ import annotations

import re
from copy import deepcopy
from typing import Any
from urllib.parse import urlsplit

DEFAULTS = {"version": 1, "mode": "classic", "dashboard": "", "rooms": {}}
ENTITY = re.compile(r"[a-z_][a-z0-9_]*\.[a-z0-9_]+\Z")
ROOM_KEYS = {"image", "image_on", "image_night", "light", "shortcuts", "tiles"}
TILE_KEYS = {"entity", "name", "icon", "image", "image_on", "brightness"}


def _text(value: Any, limit: int = 2048) -> str:
    if not isinstance(value, str) or len(value) > limit or any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in value):
        raise ValueError("Invalid Luxe text")
    return value.strip()


def _image(value: Any) -> str:
    text = _text(value)
    url = urlsplit(text)
    if not text:
        return text
    if "\\" in text or text.startswith("//") or url.username or url.password:
        raise ValueError("Invalid image URL")
    if text.startswith("/") and not url.netloc:
        return text
    if url.scheme in ("http", "https") and url.hostname:
        _ = url.port  # Validate a numeric, in-range port before the Android parser receives it.
        return text
    raise ValueError("Images must use a /local/ path or HTTP(S) URL")


def _entity(value: Any) -> str:
    text = _text(value, 255)
    if not ENTITY.fullmatch(text):
        raise ValueError("Invalid entity ID")
    return text


def normalize(value: Any) -> dict[str, Any]:
    """Reject invalid configs before persisting; bound the number of native views/images."""
    if not isinstance(value, dict) or set(value) - DEFAULTS.keys():
        raise ValueError("Invalid Luxe configuration keys")
    cfg = {**deepcopy(DEFAULTS), **deepcopy(value)}
    if type(cfg["version"]) is not int or cfg["version"] != 1 or cfg["mode"] not in ("classic", "luxe"):
        raise ValueError("Unsupported Luxe configuration version or mode")
    dashboard = _text(cfg["dashboard"], 100)
    if "/" in dashboard:
        raise ValueError("Use a dashboard path without a leading slash")
    cfg["dashboard"] = dashboard
    rooms = cfg["rooms"]
    if not isinstance(rooms, dict) or len(rooms) > 24:
        raise ValueError("Luxe supports up to 24 rooms")
    for path, room in rooms.items():
        if not _text(path, 100) or "/" in path or not isinstance(room, dict) or set(room) - ROOM_KEYS:
            raise ValueError("Invalid room path or options")
        for key in ("image", "image_on", "image_night"):
            if key in room:
                room[key] = _image(room[key])
        if "light" in room and room["light"] != "":
            room["light"] = _entity(room["light"])
        shortcuts = room.get("shortcuts", [])
        if not isinstance(shortcuts, list) or len(shortcuts) > 4:
            raise ValueError("Use up to four shortcuts per room")
        room["shortcuts"] = [_entity(x) for x in shortcuts]
        if "tiles" not in room:
            continue  # Derive entities and actions from the selected dashboard.
        tiles = room["tiles"]
        if not isinstance(tiles, list) or len(tiles) > 48:
            raise ValueError("Use up to 48 tiles per room")
        for tile in tiles:
            if not isinstance(tile, dict) or set(tile) - TILE_KEYS:
                raise ValueError("Invalid tile options")
            tile["entity"] = _entity(tile.get("entity"))
            for key in ("image", "image_on"):
                if key in tile:
                    tile[key] = _image(tile[key])
            for key in ("name", "icon"):
                if key in tile:
                    tile[key] = _text(tile[key], 120)
            if "brightness" in tile and type(tile["brightness"]) is not bool:
                raise ValueError("Brightness must be a boolean")
    return cfg


def config(dev: dict[str, Any]) -> dict[str, Any]:
    try:
        return normalize(dev.get("luxe") or {})
    except (TypeError, ValueError):
        return deepcopy(DEFAULTS)


def supported(dev: dict[str, Any]) -> bool:
    value = dev
    for key in ("capabilities", "presentation", "luxe"):
        value = value.get(key) if isinstance(value, dict) else None
    return isinstance(value, dict) and type(value.get("version")) is int and value["version"] == 1


def payload(dev: dict[str, Any]) -> dict[str, Any]:
    return {"type": "luxe_config", "config": config(dev)}
