"""Zugang je Display (ab 0.18.0): Refresh-Token für den gemeinsamen Display-Benutzer.

Ab 0.29.0 (HP-037, Entscheidung 22.11.2026): eigener HA-Benutzer „HA Panel“ (normaler Benutzer, nur lokal), von dieser
Integration angelegt und verwaltet – unabhängig von ShellyElevate, ein Benutzer für alle Displays. Die ID steht in den
Daten des Konfigurationseintrags (login_user_id); fehlt der Benutzer, wird er neu angelegt. Bis 0.28.x war es der Benutzer
„Shelly Elevate“ der Shelly-Elevate-Integration; vorhandene Displays wechseln bei der nächsten Anmeldung automatisch
(async_ensure: Token passt nicht zum Benutzer → neuer Token, Ereignis „set_login“, alter Token widerrufen).
Je Display gibt es einen Refresh-Token („HA Panel: <Display>“); die App holt sich damit kurzlebige Zugangstoken über
/auth/token.
"""

from __future__ import annotations

import asyncio
import hashlib
import inspect
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

CLIENT_ID = "https://github.com/chochb/hapanel"
CLIENT_NAME = "HA Panel"


class LoginError(HomeAssistantError):
    """Zugang nicht möglich (z. B. Shelly-Elevate-Integration fehlt)."""


USER_NAME = "HA Panel"
CONF_USER_ID = "login_user_id"
_USER_LOCK = asyncio.Lock()


async def async_user(hass: HomeAssistant) -> Any:
    """Der gemeinsame Display-Benutzer „HA Panel“ (bei Bedarf angelegt)."""
    from homeassistant.auth.const import GROUP_ID_USER

    async with _USER_LOCK:
        entries = hass.config_entries.async_entries(DOMAIN)
        if not entries:
            raise LoginError(translation_domain=DOMAIN, translation_key="login_no_entry")
        entry = entries[0]
        user_id = entry.data.get(CONF_USER_ID)
        user = await hass.auth.async_get_user(user_id) if user_id else None
        if user is not None and user.is_active and not user.system_generated:
            return user
        user = await hass.auth.async_create_user(USER_NAME, group_ids=[GROUP_ID_USER], local_only=True)
        hass.config_entries.async_update_entry(entry, data={**entry.data, CONF_USER_ID: user.id})
        _LOGGER.info("Display-Benutzer %s angelegt", USER_NAME)
        return user


async def _get(hass: HomeAssistant, token_id: str | None) -> Any:
    if not token_id:
        return None
    res = hass.auth.async_get_refresh_token(token_id)
    return await res if inspect.isawaitable(res) else res


def _remove(hass: HomeAssistant, token: Any) -> None:
    try:
        hass.auth.async_remove_refresh_token(token)
    except Exception as err:  # noqa: BLE001 – schon entfernt
        _LOGGER.debug("Refresh-Token nicht entfernbar: %s", err)


def token_hash(token: str) -> str:
    """Kurzer Hash eines Refresh-Tokens – die App meldet ihn, damit die Integration weiß, welchen Token sie hat."""
    return hashlib.sha256(token.encode()).hexdigest()[:16]


async def async_issue_new(hass: HomeAssistant, title: str) -> tuple[str, str]:
    """Refresh-Token ohne Zuordnung (Installation): (Token, Token-ID)."""
    user = await async_user(hass)
    token = await hass.auth.async_create_refresh_token(user, client_id=CLIENT_ID, client_name=f"{CLIENT_NAME}: {title}")
    return str(token.token), token.id


def remove(hass: HomeAssistant, token_id: str | None) -> None:
    """Token widerrufen (z. B. verfallene Einrichtung)."""
    if not token_id:
        return
    tok = hass.auth.async_get_refresh_token(token_id)
    if tok is not None and not inspect.isawaitable(tok):
        _remove(hass, tok)


async def async_issue(hass: HomeAssistant, hub: Any, dev_id: str, title: str) -> str:
    """Neuen Refresh-Token für ein Display ausstellen (alter wird erst nach Bestätigung bzw. hier sofort widerrufen)."""
    user = await async_user(hass)
    token = await hass.auth.async_create_refresh_token(user, client_id=CLIENT_ID, client_name=f"{CLIENT_NAME}: {title}")
    old = await _get(hass, hub.logins.get(dev_id))
    hub.set_login(dev_id, token.id)
    if old is not None and old.id != token.id:
        _remove(hass, old)
    return str(token.token)


async def async_ensure(hass: HomeAssistant, hub: Any, dev_id: str, login: dict[str, Any] | None, title: str) -> None:
    """Nach der Anmeldung: Zugang des Displays prüfen und bei Bedarf neu ausstellen (Ereignis „set_login“ an die App)."""
    if not isinstance(login, dict):
        return  # App vor 1.05
    try:
        user = await async_user(hass)
    except LoginError as err:
        _LOGGER.warning("Zugang für %s nicht möglich: %s", title, err)
        return
    current = await _get(hass, hub.logins.get(dev_id))
    if (
        login.get("type") == "refresh"
        and current is not None
        and current.user.id == user.id
        and current.client_id == login.get("client_id")
        # ab App 1.07: Hash des Tokens, den die App hat – muss der gespeicherte sein
        and login.get("hash", token_hash(str(current.token))) == token_hash(str(current.token))
    ):
        return
    new = await hass.auth.async_create_refresh_token(user, client_id=CLIENT_ID, client_name=f"{CLIENT_NAME}: {title}")
    try:
        result = await hub.async_request(dev_id, {"type": "set_login", "refresh_token": new.token, "client_id": CLIENT_ID}, timeout=15)
    except Exception as err:  # noqa: BLE001 – Display weg oder alt
        _remove(hass, new)
        _LOGGER.warning("Zugang für %s nicht übergeben: %s", title, err)
        return
    if not result.get("ok"):
        _remove(hass, new)
        _LOGGER.warning("Zugang für %s von der App nicht angenommen", title)
        return
    hub.set_login(dev_id, new.id)
    if current is not None and current.id != new.id:
        _remove(hass, current)
    _LOGGER.info("Zugang für %s als %s ausgestellt", title, user.name)
