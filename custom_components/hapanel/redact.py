"""Anonymisierung für den Diagnose-Download (ab 3.0.1b6, Debug-Strategie Stufe 1).

Der Download soll ohne Nacharbeit an ein öffentliches GitHub-Issue gehängt werden können. Deshalb zwei Schichten:
1. bekannte Felder mit Adressen, Schlüsseln oder Namen ganz entfernen (``KEYS``, wie HAs ``async_redact_data``),
2. jeden Text nach IP-/MAC-Adressen, E-Mail, Hostnamen in URLs und Tokens durchsuchen (``text``).
Dieselben Muster nutzt die App für ihr Log (Redact.kt), die Integration prüft trotzdem noch einmal.
"""

from __future__ import annotations

import re
from typing import Any

REDACTED = "**REDACTED**"

# Felder, die nie im Download stehen (Adressen, Schlüssel, Konten); den Gerätenamen entfernt diagnostics.py
KEYS = frozenset({
    "network", "mac", "ip", "host", "address", "ssid", "bssid", "token", "access_token", "refresh_token",
    "password", "user_id", "user_name", "device_id", "serial", "android_id", "login", "pixabay_key", "api_key",
    "settings_pin_hash", "settings_pin_salt",  # ab 3.1.1b5 (HA-Panel#56)
})

_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+\b"), "<email>"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"), "<token>"),
    (re.compile(r"\b(https?|wss?)://[^\s/\"'<>]+"), r"\1://<host>"),
    (re.compile(r"\b([0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b"), "<mac>"),
    (re.compile(r"\b(?:[0-9A-Fa-f]{1,4}:){4,7}[0-9A-Fa-f]{1,4}\b"), "<ip>"),
    (re.compile(r"(?<![\w:])(?:[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4})*)?::(?:[0-9A-Fa-f]{1,4}(?::[0-9A-Fa-f]{1,4})*)?(?![\w:])"), "<ip>"),
    (re.compile(r"(?<![\w.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\w.])"), "<ip>"),
    (re.compile(r"\b[A-Za-z0-9_+/=-]{32,}\b"), "<secret>"),
)


def text(value: str) -> str:
    for pattern, repl in _RULES:
        value = pattern.sub(repl, value)
    return value


def data(value: Any) -> Any:
    """Rekursiv: Felder aus ``KEYS`` ersetzen, alle Texte (auch Schlüsselnamen) anonymisieren."""
    if isinstance(value, dict):
        return {text(str(k)): (REDACTED if str(k).lower() in KEYS and v not in (None, "", [], {}) else data(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [data(v) for v in value]
    if isinstance(value, str):
        return text(value)
    return value
