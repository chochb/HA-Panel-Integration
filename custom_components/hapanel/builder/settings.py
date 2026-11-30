"""Builder settings: defaults and normalisation (stored in .storage/hapanel.builder)."""

from __future__ import annotations

import re
from typing import Any

TILE_STYLES = ("standard", "mushroom", "bubble")
ROOM_STYLES = ("subview", "bubble")
URL_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)+$")  # HA requires a hyphen in dashboard url paths

DEFAULTS: dict[str, Any] = {
    "url_path": "hapanel-home",
    "title": "",               # empty: "Home" / "Zuhause" in HA's language
    "tiles": "standard",       # standard | mushroom | bubble
    "rooms": "subview",        # subview (own page per room) | bubble (pop-up per room)
    "hidden_floors": [],       # floor_id
    "hidden_areas": [],        # area_id
    "hidden_entities": [],     # entity_id
    "hidden_platforms": [],    # integrations whose entities are left out
    "hidden_text": [],         # entities whose id or name contains one of these words are left out
    "security": True,          # view "Security"
    "transport": True,         # public transport departures on Home
    "weather": True,
    "persons": True,
    "notices": True,           # derived entities + notices on Home
    "built": False,            # set after the first build: derived entities exist from then on
}


def _strs(v: Any) -> list[str]:
    if isinstance(v, str):
        v = [x.strip() for x in v.replace("\n", ",").split(",")]
    if not isinstance(v, (list, tuple)):
        return []
    out: list[str] = []
    for x in v:
        if isinstance(x, str) and x.strip() and x.strip() not in out:
            out.append(x.strip())
    return out


def normalize(raw: dict[str, Any] | None) -> dict[str, Any]:
    cfg = {**DEFAULTS, **(raw or {})}
    out: dict[str, Any] = {}
    url = str(cfg.get("url_path") or "").strip().lower()
    out["url_path"] = url if URL_RE.match(url) else DEFAULTS["url_path"]
    out["title"] = str(cfg.get("title") or "").strip()[:60]
    out["tiles"] = cfg["tiles"] if cfg.get("tiles") in TILE_STYLES else "standard"
    out["rooms"] = cfg["rooms"] if cfg.get("rooms") in ROOM_STYLES else "subview"
    for k in ("hidden_floors", "hidden_areas", "hidden_entities", "hidden_platforms"):
        out[k] = _strs(cfg.get(k))
    out["hidden_text"] = [x.lower() for x in _strs(cfg.get("hidden_text"))]
    for k in ("security", "transport", "weather", "persons", "notices", "built"):
        out[k] = bool(cfg.get(k))
    return out
