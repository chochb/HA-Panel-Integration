"""Bereitstellung neuer App-Versionen ohne Handschritte (ab 0.27.0, HP-003).

Entscheidung 22.11.2026: Pull. Die Integration holt `hapanel.json` (version, version_code, sha256, summary, notes) und
`hapanel.apk` von einer einstellbaren Quelle (Option „apk_source“, Basis-URL ohne Dateinamen), prüft die Prüfsumme und
legt beides unter /config/hapanel/ ab. Die bisherige Version bleibt als hapanel-prev.apk/.json (Rückweg über den
Update-Eintrag mit Angabe der Version). Vorerst Quelle hapanel-dev auf Jarvis (http://<jarvis>:8790/dist); später
GitHub-Releases (…/releases/latest/download) – gleiche Dateinamen, nur die Quelle wechselt.
Ohne Quelle bleibt es beim Ablegen der Dateien von Hand.
"""

from __future__ import annotations

import asyncio
from datetime import timedelta
import hashlib
import json
import logging
from pathlib import Path
import re
from typing import Any

import aiohttp

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import installer

_LOGGER = logging.getLogger(__name__)

CONF_APK_SOURCE = "apk_source"
INTERVAL = timedelta(minutes=15)
PREV_APK = "hapanel-prev.apk"
PREV_INFO = "hapanel-prev.json"
MAX_APK = 200 * 1024 * 1024
_LOCK = asyncio.Lock()
# ab 0.56.4: kleinere APK je Prozessorarchitektur (Feld „abis“ in hapanel.json: {abi: sha256}); Datei hapanel-<abi>.apk.
# Nur für die aktuelle Version; Rückweg und Displays ohne passende Datei nehmen die universelle hapanel.apk.
ABI_RE = re.compile(r"[a-z0-9_-]{2,20}")


def abi_apk(abi: str) -> str:
    return f"hapanel-{abi}.apk"


def abis(info: dict[str, Any] | None) -> dict[str, str]:
    raw = (info or {}).get("abis")
    if not isinstance(raw, dict):
        return {}
    return {a: h.lower() for a, h in raw.items() if isinstance(a, str) and ABI_RE.fullmatch(a)
            and isinstance(h, str) and re.fullmatch(r"[0-9a-f]{64}", h.lower())}


class FetchError(Exception):
    """Quelle nicht erreichbar oder Angaben unbrauchbar (Text für Log und Aktion)."""


def _valid(info: Any) -> bool:
    return (isinstance(info, dict) and isinstance(info.get("version"), str) and info["version"]
            and isinstance(info.get("version_code"), int)
            and isinstance(info.get("sha256"), str) and re.fullmatch(r"[0-9a-f]{64}", info["sha256"].lower()) is not None)


def _store(directory: Path, apk: bytes, info: dict[str, Any], keep_prev: bool,
           extra: dict[str, bytes] | None = None) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    # APKs je Architektur der bisherigen Version entfernen, neue ablegen (vor hapanel.json, die sie nennt)
    for old in directory.glob("hapanel-*.apk"):
        if old.name != PREV_APK and old.name not in (extra or {}):
            old.unlink(missing_ok=True)
    for name, data in (extra or {}).items():
        tmp = directory / (name + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(directory / name)
    apk_p, info_p = directory / installer.APK_NAME, directory / installer.INFO_NAME
    if keep_prev and apk_p.is_file() and info_p.is_file():
        apk_p.replace(directory / PREV_APK)
        info_p.replace(directory / PREV_INFO)
    tmp = directory / (installer.APK_NAME + ".tmp")
    tmp.write_bytes(apk)
    tmp.replace(apk_p)
    tmp = directory / (installer.INFO_NAME + ".tmp")
    tmp.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(info_p)


async def async_fetch(hass: HomeAssistant, source: str) -> dict[str, Any]:
    """Neue Version holen. Ergebnis {"status": "current"|"updated", "version": …}; Fehler als FetchError."""
    base = source.strip().rstrip("/")
    if not base.startswith(("http://", "https://")):
        raise FetchError(f"Quelle ist keine URL: {source}")
    session = async_get_clientsession(hass)
    async with _LOCK:
        try:
            async with session.get(f"{base}/{installer.INFO_NAME}", timeout=20) as r:
                if r.status != 200:
                    raise FetchError(f"{installer.INFO_NAME}: HTTP {r.status}")
                info = json.loads(await r.text())
        except (aiohttp.ClientError, OSError, asyncio.TimeoutError, ValueError) as err:
            raise FetchError(f"{installer.INFO_NAME}: {err or type(err).__name__}") from err
        if not _valid(info):
            raise FetchError(f"{installer.INFO_NAME}: Angaben unvollständig")
        local = await installer.async_apk_info(hass) or {}
        if str(local.get("sha256", "")).lower() == info["sha256"].lower():
            return {"status": "current", "version": info["version"]}
        try:
            async with session.get(f"{base}/{installer.APK_NAME}", timeout=300) as r:
                if r.status != 200:
                    raise FetchError(f"{installer.APK_NAME}: HTTP {r.status}")
                if int(r.headers.get("Content-Length") or 0) > MAX_APK:
                    raise FetchError(f"{installer.APK_NAME}: zu groß")
                apk = await r.read()
                if len(apk) > MAX_APK:
                    raise FetchError(f"{installer.APK_NAME}: zu groß")
        except (aiohttp.ClientError, OSError, asyncio.TimeoutError) as err:
            raise FetchError(f"{installer.APK_NAME}: {err or type(err).__name__}") from err
        if hashlib.sha256(apk).hexdigest() != info["sha256"].lower():
            raise FetchError(f"{installer.APK_NAME}: Prüfsumme passt nicht")
        extra: dict[str, bytes] = {}
        for abi, digest in abis(info).items():
            name = abi_apk(abi)
            try:
                async with session.get(f"{base}/{name}", timeout=300) as r:
                    if r.status != 200:
                        raise FetchError(f"{name}: HTTP {r.status}")
                    data = await r.read()
            except (aiohttp.ClientError, OSError, asyncio.TimeoutError) as err:
                raise FetchError(f"{name}: {err or type(err).__name__}") from err
            if len(data) > MAX_APK or hashlib.sha256(data).hexdigest() != digest:
                raise FetchError(f"{name}: Prüfsumme passt nicht")
            extra[name] = data
        # Vorversion nur bei anderer Version behalten (ein Neubau derselben Version ersetzt nur)
        keep_prev = local.get("version_code") not in (None, info["version_code"])
        directory = installer.apk_path(hass).parent
        await hass.async_add_executor_job(_store, directory, apk, info, keep_prev, extra)
        _LOGGER.info("HA Panel %s bereitgestellt (Quelle %s)", info["version"], base)
        return {"status": "updated", "version": info["version"], "previous": local.get("version")}
