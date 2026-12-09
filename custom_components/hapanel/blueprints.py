"""Mitgelieferte Blueprints (ab 2.4.7, HP-129/ex HP-076).

Die Integration legt ihre Blueprints unter /config/blueprints/<Art>/hapanel/ ab, damit sie ohne Import unter
Einstellungen › Automationen & Szenen › Blueprints erscheinen. Eine Datei wird nur ersetzt, solange sie noch eine
unveränderte Fassung der Integration ist (Kennzeile „# hapanel-blueprint <sha>“); eigene Änderungen bleiben.
"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from homeassistant.core import HomeAssistant, callback

_LOGGER = logging.getLogger(__name__)

SRC = Path(__file__).parent / "blueprints"
MARK = "# hapanel-blueprint "


def _body_hash(text: str) -> str:
    body = "".join(line for line in text.splitlines(keepends=True) if not line.startswith(MARK))
    return hashlib.sha256(body.encode()).hexdigest()[:16]


def install(config_dir: str) -> list[str]:
    """Blueprints kopieren; Rückgabe: geschriebene Ziele (relativ)."""
    written: list[str] = []
    for src in sorted(SRC.glob("*/*.yaml")):
        kind = src.parent.name
        dst = Path(config_dir) / "blueprints" / kind / "hapanel" / src.name
        new = src.read_text(encoding="utf-8")
        new_text = f"{MARK}{_body_hash(new)}\n{new}"
        if dst.exists():
            old = dst.read_text(encoding="utf-8")
            first = old.splitlines()[0] if old else ""
            if old == new_text:
                continue
            # von Hand geändert (Kennzeile fehlt oder passt nicht mehr zum Inhalt) → nicht anfassen
            if not first.startswith(MARK) or first[len(MARK):].strip() != _body_hash(old):
                continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(new_text, encoding="utf-8")
        written.append(f"{kind}/hapanel/{src.name}")
    return written


@callback
def async_install(hass: HomeAssistant) -> None:
    async def _run() -> None:
        try:
            written = await hass.async_add_executor_job(install, hass.config.config_dir)
        except OSError as err:
            _LOGGER.warning("HA-Panel-Blueprints nicht ablegbar: %s", err)
            return
        if written:
            _LOGGER.info("HA-Panel-Blueprints abgelegt: %s", ", ".join(written))

    hass.async_create_background_task(_run(), "hapanel_blueprints")
