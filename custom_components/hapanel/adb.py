"""Eigener adb-Zugang der Integration (ab 0.31.0, HP-037, Entscheidung 22.11.2026).

Installation, Update, Rechte und Einstellungen über eine eigene adb-Verbindung (Bibliothek adb-shell) zum Display
(Port 5555, ab 3.1.8b3 je Display einstellbar; IP aus der Anmeldung der App bzw. dem Kandidaten). Der Schlüssel liegt in /config/.storage/hapanel_adbkey(.pub)
und wird beim ersten Bedarf erzeugt. Ein neuer Schlüssel muss am Display einmal bestätigt werden („USB-Debugging
zulassen?“ → „Immer zulassen“); bis dahin weist die Reparatur „adb freigeben“ darauf hin.
"""

from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path
import tempfile
from typing import Any

from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

KEY_FILE = ".storage/hapanel_adbkey"
PORT = 5555  # Vorgabe; ab 3.1.8b3 je Display einstellbar (devices[id]["adb_port"], port_for)
PORT_MIN, PORT_MAX = 1024, 65535
INSTALL_TRANSPORT_TIMEOUT = 30.0  # je Versuch (bis 0.43.0: 60 s, ein Versuch)
INSTALL_ATTEMPTS = 3  # ab 0.56.6: XL bleibt gelegentlich zweimal hintereinander hängen (29.11.2026)
REMOTE_APK = "/data/local/tmp/hapanel.apk"
_KEY_LOCK = asyncio.Lock()
_INSTALL_LOCK = asyncio.Lock()


# ab 3.1.8b3: abweichender adb-Port je IP. Andere Apps können 5555 belegen (z. B. Glassworks: Netz-adb nur auf 5556).
# _DEVICE_PORTS spiegelt devices[id]["adb_port"] (DeviceHub.sync_adb_ports), _SETUP_PORTS kommt aus dem
# Einrichtungsassistenten, solange das Display noch kein Gerät ist.
_DEVICE_PORTS: dict[str, int] = {}
_SETUP_PORTS: dict[str, int] = {}


def valid_port(value: Any) -> int | None:
    """Port aus einer Eingabe; None = leer bzw. Vorgabe 5555. ValueError außerhalb 1024–65535."""
    if value in (None, ""):
        return None
    port = int(float(value))
    if not PORT_MIN <= port <= PORT_MAX:
        raise ValueError(f"adb port must be {PORT_MIN} to {PORT_MAX}")
    return None if port == PORT else port


def set_device_ports(ports: dict[str, int]) -> None:
    """Ports aller bekannten Displays (IP → Port) übernehmen."""
    _DEVICE_PORTS.clear()
    _DEVICE_PORTS.update({h: p for h, p in ports.items() if h and p and p != PORT})


def set_setup_port(host: str, port: int | None) -> None:
    """Port für ein Display im Einrichtungsassistenten (noch ohne Gerät)."""
    if not host:
        return
    if port and port != PORT:
        _SETUP_PORTS[host] = port
    else:
        _SETUP_PORTS.pop(host, None)


def setup_port(host: str | None) -> int | None:
    return _SETUP_PORTS.get(host or "")


def port_for(host: str | None) -> int:
    """adb-Port eines Displays: eingestellt am Gerät, sonst aus der Einrichtung, sonst 5555."""
    return _DEVICE_PORTS.get(host or "") or _SETUP_PORTS.get(host or "") or PORT


class AdbError(Exception):
    """adb nicht erreichbar, nicht freigegeben oder Befehl fehlgeschlagen."""

    def __init__(self, reason: str, detail: str = "") -> None:
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason  # unreachable | unauthorized | failed | stalled (nur intern)


async def async_signer(hass: HomeAssistant) -> Any:
    """Signierer mit dem eigenen Schlüssel (bei Bedarf erzeugt)."""
    try:
        from adb_shell.auth.keygen import keygen
        from adb_shell.auth.sign_pythonrsa import PythonRSASigner
    except ImportError as err:  # Anforderung aus manifest.json nicht installiert
        raise AdbError("unreachable", "adb-shell fehlt") from err

    path = hass.config.path(KEY_FILE)

    def _load() -> Any:
        if not os.path.isfile(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            keygen(path)
            os.chmod(path, 0o600)
        with open(path) as f:
            priv = f.read()
        with open(path + ".pub") as f:
            pub = f.read()
        return PythonRSASigner(pub, priv)

    async with _KEY_LOCK:
        return await hass.async_add_executor_job(_load)


async def async_public_key(hass: HomeAssistant) -> str:
    """Öffentlicher Schlüssel (für das Vorab-Eintragen per root, z. B. am X2)."""
    await async_signer(hass)
    path = hass.config.path(KEY_FILE + ".pub")
    return await hass.async_add_executor_job(lambda: Path(path).read_text().strip())


async def _async_connect(hass: HomeAssistant, host: str, auth_timeout: float) -> Any:
    try:
        from adb_shell.adb_device_async import AdbDeviceTcpAsync
        from adb_shell.exceptions import DeviceAuthError
    except ImportError as err:
        raise AdbError("unreachable", "adb-shell fehlt") from err

    signer = await async_signer(hass)  # AdbError, falls adb-shell fehlt
    device = AdbDeviceTcpAsync(host, port_for(host), default_transport_timeout_s=10.0)
    # ab 3.2.9a16: adb-shell ruft auth_callback, kurz bevor es den Schlüssel schickt und auf „Zulassen“ wartet. Läuft danach
    # die Zeit ab, steht die Abfrage „USB-Debugging zulassen?“ am Display (vorher fälschlich „unreachable“, Timeout-Text ohne „auth“)
    asked: list[bool] = []
    try:
        ok = await device.connect(rsa_keys=[signer], auth_timeout_s=auth_timeout, auth_callback=lambda _dev: asked.append(True))
    except DeviceAuthError as err:
        await device.close()
        raise AdbError("unauthorized", str(err)) from err
    except (OSError, asyncio.TimeoutError) as err:
        await device.close()
        raise AdbError("unauthorized" if asked else "unreachable", str(err) or type(err).__name__) from err
    except Exception as err:  # noqa: BLE001 – adb-shell wirft je nach Lage verschiedene Fehler
        await device.close()
        text = str(err) or type(err).__name__
        raise AdbError("unauthorized" if asked or "auth" in text.lower() else "unreachable", text) from err
    if not ok:
        await device.close()
        raise AdbError("unauthorized")
    return device


async def async_port_open(host: str, timeout: float = 5.0) -> bool:
    """Lauscht adb am Display auf seinem Port (Vorgabe 5555; nur TCP-Verbindung, ohne adb-Anmeldung)."""
    try:
        _reader, writer = await asyncio.wait_for(asyncio.open_connection(host, port_for(host)), timeout)
    except (OSError, asyncio.TimeoutError):
        return False
    writer.close()
    try:
        await writer.wait_closed()
    except Exception:  # noqa: BLE001
        pass
    return True


async def async_check(hass: HomeAssistant, host: str, auth_timeout: float = 1.0) -> str:
    """Zustand des Zugangs: ok | unauthorized | unreachable (mit langem auth_timeout: Freigabe am Display abwarten)."""
    try:
        device = await _async_connect(hass, host, auth_timeout)
    except AdbError as err:
        return err.reason
    await device.close()
    return "ok"


async def async_shell(hass: HomeAssistant, host: str, cmd: str, timeout: float = 30.0) -> str:
    device = await _async_connect(hass, host, 1.0)
    try:
        return str(await device.shell(cmd, read_timeout_s=timeout, timeout_s=timeout) or "")
    except Exception as err:  # noqa: BLE001
        raise AdbError("failed", str(err) or type(err).__name__) from err
    finally:
        await device.close()


async def async_install_apk(hass: HomeAssistant, host: str, apk: bytes, progress: Any = None) -> None:
    """APK übertragen und installieren (-r ersetzen, -g Rechte, -d Rückweg auf ältere Version).

    Ab 0.43.1: Installationen laufen nacheinander (eine gleichzeitige Übertragung an zwei Displays blieb am
    28.11.2026 am X2i 60 s ohne ein Byte hängen), und eine hängende Übertragung wird einmal mit neuer Verbindung
    wiederholt.
    Ab 0.56.4: progress(prozent | None) meldet den Fortschritt (Übertragung 0–90 %, danach pm install).
    """
    async with _INSTALL_LOCK:
        for attempt in range(INSTALL_ATTEMPTS):
            try:
                await _async_install_once(hass, host, apk, progress)
                return
            except AdbError as err:
                if err.reason != "stalled":
                    raise
                if attempt == INSTALL_ATTEMPTS - 1:
                    raise AdbError("failed", str(err)) from err
                _LOGGER.warning("Übertragung an %s hängt (%s) – neuer Versuch", host, err)
                await asyncio.sleep(3)


def _report(progress: Any, value: int | None) -> None:
    if progress is None:
        return
    try:
        progress(value)
    except Exception:  # noqa: BLE001 – Anzeige darf die Installation nicht stören
        _LOGGER.debug("Fortschritt nicht gemeldet", exc_info=True)


async def _async_install_once(hass: HomeAssistant, host: str, apk: bytes, progress: Any = None) -> None:
    sent = 0
    last = -1

    async def _pushed(_path: str, size: int, total: int) -> None:
        nonlocal sent, last
        sent += size
        pct = min(90, int(sent * 90 / total)) if total else 0
        if pct != last:
            last = pct
            _report(progress, pct)

    _report(progress, 0)
    fd, tmp = tempfile.mkstemp(suffix=".apk")
    try:
        await hass.async_add_executor_job(lambda: (os.write(fd, apk), os.close(fd)))
        device = await _async_connect(hass, host, 1.0)
        try:
            # Einzelne Lesevorgänge brauchen auf ausgelasteten Displays (X2) länger als die 10 s Vorgabe (0.31.3)
            try:
                await device.push(tmp, REMOTE_APK, progress_callback=_pushed if progress else None,
                                  read_timeout_s=120, transport_timeout_s=INSTALL_TRANSPORT_TIMEOUT)
            except Exception as err:  # noqa: BLE001 – TcpTimeoutException u. a.: Übertragung hängt
                raise AdbError("stalled", str(err) or type(err).__name__) from err
            _report(progress, 92)
            out = str(await device.shell(f"pm install -r -g -d {REMOTE_APK}", read_timeout_s=180, timeout_s=180,
                                         transport_timeout_s=INSTALL_TRANSPORT_TIMEOUT) or "")
            await device.shell(f"rm -f {REMOTE_APK}")
        except AdbError:
            raise
        except Exception as err:  # noqa: BLE001
            raise AdbError("failed", str(err) or type(err).__name__) from err
        finally:
            await device.close()
        if "Success" not in out:
            raise AdbError("failed", out.strip()[-300:])
    finally:
        await hass.async_add_executor_job(lambda: os.path.exists(tmp) and os.remove(tmp))
