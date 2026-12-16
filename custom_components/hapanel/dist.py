"""Bereitstellung neuer App-Versionen ohne Handschritte (ab 0.27.0, HP-003).

Entscheidung 22.11.2026: Pull. Die Integration holt `hapanel.json` (version, version_code, sha256, summary, notes) und
`hapanel.apk` von einer einstellbaren Quelle (Option „apk_source“, Basis-URL ohne Dateinamen), prüft die Prüfsumme und
legt beides unter /config/hapanel/ ab. Die bisherige Version bleibt als hapanel-prev.apk/.json (Rückweg über den
Update-Eintrag mit Angabe der Version). Vorerst Quelle hapanel-dev auf Jarvis (http://<jarvis>:8790/dist); später
GitHub-Releases (…/releases/latest/download) – gleiche Dateinamen, nur die Quelle wechselt.
Ohne Quelle bleibt es beim Ablegen der Dateien von Hand.

ab 0.57.0: Beta-Kanal. Betas liegen getrennt unter /config/hapanel/beta/ (gleiche Dateinamen). Quelle: Option
„apk_source_beta“ oder, wenn die normale Quelle GitHub (…/releases/latest/download) ist, automatisch das neueste
Release inkl. Pre-Releases (GitHub-API). Displays mit Kanal „Beta“ bekommen die Beta nur, wenn sie neuer als die
stabile Version ist; sonst die stabile.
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
CONF_APK_SOURCE_BETA = "apk_source_beta"
# ab 2.2.3 (#15): without an own source the app comes from the official GitHub releases (nothing to enter on setup)
DEFAULT_APK_SOURCE = "https://github.com/chochb/HA-Panel/releases/latest/download"


def apk_source(options: dict[str, Any]) -> str:
    """App source from the options: never set = official GitHub releases; set empty on purpose = files by hand ("")."""
    if CONF_APK_SOURCE not in options:
        return DEFAULT_APK_SOURCE
    return (options.get(CONF_APK_SOURCE) or "").strip()
BETA_DIR = "beta"
CHANNELS = ("stable", "beta")
GITHUB_LATEST_RE = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)/releases/latest/download")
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


def _store_info(directory: Path, info: dict[str, Any]) -> None:
    tmp = directory / (installer.INFO_NAME + ".tmp")
    tmp.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(directory / installer.INFO_NAME)


def channel_names(channel: str | None) -> tuple[str, str]:
    """(apk_name, info_name) relativ zu /config/hapanel/ für den Kanal."""
    if channel == "beta":
        return f"{BETA_DIR}/{installer.APK_NAME}", f"{BETA_DIR}/{installer.INFO_NAME}"
    return installer.APK_NAME, installer.INFO_NAME


def default_channel(devices: dict[str, dict[str, Any]], exclude: str | None = None) -> str:
    """Update-Kanal für ein neues Display (ab 3.0.0b3): der der übrigen Displays – Beta, wenn mehr Displays auf Beta
    als auf stabil stehen (ohne Auswahl gilt stabil), sonst stabil."""
    chans = [d.get("update_channel") or "stable" for k, d in devices.items() if k != exclude]
    return "beta" if chans.count("beta") > len(chans) - chans.count("beta") else "stable"


def pick(stable: dict[str, Any] | None, beta: dict[str, Any] | None, channel: str | None) -> tuple[dict[str, Any] | None, str]:
    """Bereitgestellte Version für den Kanal: Beta nur, wenn neuer als stabil. Ergebnis (info, kanal der Dateien)."""
    if channel == "beta" and beta and int(beta.get("version_code") or 0) > int((stable or {}).get("version_code") or 0):
        return beta, "beta"
    return stable, "stable"


def _clear(directory: Path) -> None:
    for f in directory.glob("hapanel*"):
        f.unlink(missing_ok=True)


def _release_key(rel: dict[str, Any]) -> tuple[Any, ...]:
    """ab 3.1.3b4: nach Version sortieren (v3.3.4b4 vor v3.3.4b3), auch wenn GitHub b3 nach b4 veröffentlicht hat
    (gleichzeitig gepushte Tags); ohne lesbare Version nach Veröffentlichung wie bisher."""
    when = str(rel.get("published_at") or rel.get("created_at") or "")
    tag = str(rel.get("tag_name") or "")
    m = re.fullmatch(r"v?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:(a|b|rc)(\d+))?", tag)
    if not m:
        return (0, (), when)
    nums = tuple(int(x or 0) for x in m.group(1, 2, 3))
    pre = ({"a": 0, "b": 1, "rc": 2}[m[4]], int(m[5])) if m[4] else (3, 0)
    return (1, nums + pre, when)


async def async_fetch_beta(hass: HomeAssistant, source: str | None, beta_source: str | None) -> dict[str, Any]:
    """Beta holen (ab 0.57.0). Ohne Beta-Quelle oder wenn das neueste Release keine Beta ist: Beta-Ordner leeren."""
    directory = installer.apk_path(hass).parent / BETA_DIR
    base = (beta_source or "").strip()
    if not base:
        m = GITHUB_LATEST_RE.fullmatch((source or "").strip().rstrip("/"))
        if m:
            api = f"https://api.github.com/repos/{m[1]}/{m[2]}/releases?per_page=10"
            try:
                async with async_get_clientsession(hass).get(api, timeout=20,
                                                             headers={"Accept": "application/vnd.github+json"}) as r:
                    if r.status != 200:
                        raise FetchError(f"GitHub-Releases: HTTP {r.status}")
                    releases = json.loads(await r.text())
            except (aiohttp.ClientError, OSError, asyncio.TimeoutError, ValueError) as err:
                raise FetchError(f"GitHub-Releases: {err or type(err).__name__}") from err
            # ab 0.59.0b2: GitHub listet das als „latest“ markierte Release zuerst → nach Veröffentlichung sortieren
            cand = [x for x in releases if isinstance(x, dict) and not x.get("draft")
                    and any(a.get("name") == installer.INFO_NAME for a in x.get("assets") or [])]
            cand.sort(key=_release_key, reverse=True)
            rel = cand[0] if cand else None
            if rel and rel.get("prerelease") and isinstance(rel.get("tag_name"), str):
                base = f"https://github.com/{m[1]}/{m[2]}/releases/download/{rel['tag_name']}"
    if not base:
        await hass.async_add_executor_job(_clear, directory)
        return {"status": "none"}
    return await async_fetch(hass, base, BETA_DIR)


async def async_fetch_all(hass: HomeAssistant, options: dict[str, Any]) -> dict[str, Any]:
    """Stabil und Beta holen; Fehler der Beta beeinträchtigen den stabilen Kanal nicht."""
    source = apk_source(options)
    result = await async_fetch(hass, source)
    try:
        result["beta"] = await async_fetch_beta(hass, source, options.get(CONF_APK_SOURCE_BETA))
    except FetchError as err:
        _LOGGER.warning("HA-Panel-Beta nicht abrufbar: %s", err)
        result["beta"] = {"status": "error", "error": str(err)}
    return result


async def async_fetch(hass: HomeAssistant, source: str, subdir: str = "") -> dict[str, Any]:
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
        info_name = f"{subdir}/{installer.INFO_NAME}" if subdir else installer.INFO_NAME
        local = await installer.async_apk_info(hass, info_name) or {}
        if str(local.get("sha256", "")).lower() == info["sha256"].lower():
            # ab 2.2.1: gleiche APK, aber neue Angaben (z. B. nachgereichte Release-Notizen) → nur hapanel.json ersetzen
            if any(local.get(k) != info.get(k) for k in ("summary", "notes")):
                directory = installer.apk_path(hass).parent / subdir if subdir else installer.apk_path(hass).parent
                await hass.async_add_executor_job(_store_info, directory, info)
                return {"status": "notes", "version": info["version"]}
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
        # Beta-Ordner ohne Vorversion (Rückweg über den stabilen Kanal)
        keep_prev = not subdir and local.get("version_code") not in (None, info["version_code"])
        directory = installer.apk_path(hass).parent / subdir if subdir else installer.apk_path(hass).parent
        await hass.async_add_executor_job(_store, directory, apk, info, keep_prev, extra)
        _LOGGER.info("HA Panel %s%s bereitgestellt (Quelle %s)", info["version"], " (Beta)" if subdir else "", base)
        return {"status": "updated", "version": info["version"], "previous": local.get("version")}
