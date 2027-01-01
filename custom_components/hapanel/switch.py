"""Schalter „Dunkelmodus“: übernimmt auf dem Display die Rolle des System-Dunkelmodus.

Im Browser richtet HA ein Profil auf „Automatisch“ nach dem Hell/Dunkel-Modus des Betriebssystems.
Das Display hat keinen eigenen; diesen Schalter setzt man z. B. per Automation (Sonnenstand).
Bei Theme-Modus „Hell“ oder „Dunkel“ und bei Themes ohne beide Modi hat er keine Wirkung.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import config_entities
from .const import DOMAIN
from .devices import DeviceError, sendspin_settings, webrtc_enabled
from .entity import DisplayEntity, HwEntity, async_setup_display_platform, hw_leds, hw_relays
from .screen import ScreenEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities,
                                       lambda hub, dev_id: [HeaderSwitch(hub, dev_id), AdbSwitch(hub, dev_id), MuteSwitch(hub, dev_id),
                                                                     BtProxySwitch(hub, dev_id), SendspinSwitch(hub, dev_id), WebRtcSwitch(hub, dev_id)]
                                       + [ScreenSwitch(hub, dev_id, *d) for d in SCREEN_SWITCHES]
                                       + ([SaverSwitch(hub, dev_id)] if saver_enabled(hub, dev_id) else [])
                                       + [Relay(hub, dev_id, i) for i in range(hw_relays(hub, dev_id))]
                                       + [ButtonLed(hub, dev_id, i) for i in range(hw_leds(hub, dev_id))]
                                       + [CameraMotion(hub, dev_id)]
                                       + config_entities.entities(hub, dev_id, "switch"))


class CameraMotion(HwEntity, SwitchEntity):
    """Camera as motion sensor on/off (ab 2.1.0, App 2.37b1). Opt-in: off until switched on; only with a camera."""

    _function = "camera"
    _attr_icon = "mdi:cctv"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "camera_motion")

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online and "cam_on" in self._hw

    @property
    def is_on(self) -> bool | None:
        v = self._hw.get("cam_on")
        return None if v is None else bool(v)

    async def _set(self, on: bool) -> None:
        try:
            await self.hub.async_request(self.dev_id, {"type": "set_camera", "enabled": on}, timeout=10)
        except (DeviceError, TimeoutError) as err:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_offline") from err
        self.hub.hw.setdefault(self.dev_id, {})["cam_on"] = on
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class Relay(HwEntity, SwitchEntity):
    """Relais des Displays (ab 0.36.0, HP-040), nur wenn HA Panel Anbieter ist (HP-036)."""

    _function = "relay"
    _attr_icon = "mdi:electric-switch"

    @property
    def feature(self) -> str:
        return f"relay_{self._index + 1}"

    def __init__(self, hub, dev_id: str, index: int) -> None:
        super().__init__(hub, dev_id, f"relay_{index + 1}")
        self._index = index
        self._attr_translation_key = "relay"
        self._attr_translation_placeholders = {"n": str(index + 1)}
        # ab 2.4.5b2 (#16): the X1i's standard base has one output, the optional power base two; the bases can't be
        # told apart (same "relay detect" input), so relay 2 starts disabled there and can be enabled in HA
        dev = hub.devices.get(dev_id) or {}
        if index == 1 and "Cally" in (dev.get("model"), (dev.get("hardware") or {}).get("model")):
            self._attr_entity_registry_enabled_default = False

    @property
    def available(self) -> bool:
        relays = self._hw.get("relays") or []
        return self.dev_id in self.hub.online and len(relays) > self._index and relays[self._index] is not None

    @property
    def is_on(self) -> bool | None:
        relays = self._hw.get("relays") or []
        return bool(relays[self._index]) if len(relays) > self._index and relays[self._index] is not None else None

    async def _set(self, on: bool) -> None:
        try:
            await self.hub.async_set_relay(self.dev_id, self._index, on)
        except (LookupError, TimeoutError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=err.key if isinstance(err, DeviceError) else "device_timeout" if isinstance(err, TimeoutError) else "device_unknown",
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class ButtonLed(HwEntity, SwitchEntity):
    """LED einer Taste am XL (ab 3.2.0b1, App ab 3.4b1), von oben nach unten 1…4."""

    _attr_icon = "mdi:led-on"

    def __init__(self, hub, dev_id: str, index: int) -> None:
        super().__init__(hub, dev_id, f"button_{index + 1}_led")
        self._index = index
        self._attr_translation_key = "button_led"
        self._attr_translation_placeholders = {"n": str(index + 1)}

    @property
    def available(self) -> bool:
        leds = self._hw.get("leds") or []
        return self.dev_id in self.hub.online and len(leds) > self._index and leds[self._index] is not None

    @property
    def is_on(self) -> bool | None:
        leds = self._hw.get("leds") or []
        return bool(leds[self._index]) if len(leds) > self._index and leds[self._index] is not None else None

    async def _set(self, on: bool) -> None:
        try:
            await self.hub.async_set_led(self.dev_id, self._index, on)
        except (LookupError, TimeoutError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key=err.key if isinstance(err, DeviceError) else "device_timeout" if isinstance(err, TimeoutError) else "device_unknown",
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


# (Einstellung der App, Schlüssel, Symbol)
# ab 0.59.0: „enabled“ der App heißt „Automatisch ausschalten“ (auto_off, vorher screen_saver „Bildschirmschoner
# aktiviert“); „Bei Annäherung aufwecken“ entfällt (Auswahl „Bei Annäherung“)
SCREEN_SWITCHES = (
    ("enabled", "auto_off", "mdi:timer-off-outline"),
    ("wake_touch", "wake_on_touch", "mdi:gesture-tap"),
    ("auto_brightness", "auto_brightness", "mdi:brightness-auto"),
    # ab 0.51.0 (HP-090, App ab 2.02): beim Einschalten des Bildschirms zur Startseite
    ("home_on_wake", "home_on_wake", "mdi:home-import-outline"),
    # ab 2.4.7b9 (App ab 2.54b10): Tippton statt Haptik (Displays ohne Vibrationsmotor)
    ("touch_sound", "touch_sound", "mdi:volume-high"),
    # ab 3.0.2b5 (Int#40, App ab 3.2): card_mod-Animationen und animierte Bilder (aus = still, im Schoner immer still)
    ("animations", "animations", "mdi:animation-play-outline"),
    # ab 3.1.5b9 (HP-150, App ab 3.3.6b6): runder Zurück-Knopf auf Unterseiten ohne Kopfzeile abschaltbar
    ("sub_back", "sub_back", "mdi:arrow-left-circle-outline"),
)


class ScreenSwitch(ScreenEntity, SwitchEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str, setting: str, key: str, icon: str) -> None:
        super().__init__(hub, dev_id, key)
        self._setting = setting
        self._attr_icon = icon
        if setting == "auto_brightness":
            self._function = "brightness"

    @property
    def is_on(self) -> bool:
        return bool(self._screen.get(self._setting))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._send(**{self._setting: True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._send(**{self._setting: False})


def saver_enabled(hub, dev_id: str) -> bool:
    """Bildschirmschoner in der Konfiguration eingeschaltet (nur dann gibt es den Schalter „Bildschirmschoner“)."""
    from . import saver  # noqa: PLC0415

    return bool(saver.config(hub.devices.get(dev_id) or {}).get("enabled"))


class SaverSwitch(ScreenEntity, SwitchEntity):
    """Schalter „Bildschirmschoner“ (ab 0.59.0, App ab 2.28): an = Schoner sichtbar.

    Einschalten zeigt den Schoner sofort (weckt bei Bedarf) und hält ihn: kein automatisches Ausschalten, nach einer
    Berührung kehrt er nach „Zeit bis Schoner“ zurück. Das Halten endet mit Ausschalten (Dashboard) oder Licht aus.
    Nur bei eingeschaltetem Bildschirmschoner; Entität optional (Seitenleiste: „auch im Gerät“).
    """

    _trace_kind = "saver"

    _attr_icon = "mdi:monitor-shimmer"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "saver")

    @property
    def is_on(self) -> bool | None:
        s = self._screen
        return bool(s.get("on")) and bool(s.get("saver")) if "on" in s else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        s = self._screen
        return {"gehalten": bool(s.get("saver_hold")), "ausloeser": s.get("cause")}

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._send(saver=True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._send(saver=False)


class NightSwitch(DisplayEntity, SwitchEntity):
    """Dunkelmodus des Displays für Theme-Modus „Automatisch“ (Standard: aus).

    Ab 0.51.2 (HP-042) nicht mehr angelegt: „Automatisch“ richtet sich nach Sonnenstand oder Uhrzeit (daynight.py);
    für eigene Automationen gibt es die Auswahl „Modus“ (optional im Gerät).
    """

    _attr_icon = "mdi:theme-light-dark"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "night_mode")

    @property
    def is_on(self) -> bool:
        return bool(self.dev.get("night", False))

    async def _set(self, dark: bool) -> None:
        try:
            await self.hub.async_set_night(self.dev_id, dark)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class HeaderSwitch(DisplayEntity, SwitchEntity):
    """Titelleiste (Kopfzeile wie HA) auf dem Display (ab App 1.20, Standard: an).

    Aus blendet sie auf diesem Display aus; ein Dashboard mit kiosk_mode.hide_header blendet sie unabhängig davon aus.
    """

    _attr_icon = "mdi:page-layout-header"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "header")

    @property
    def is_on(self) -> bool:
        return bool(self.dev.get("header", True))

    async def _set(self, show: bool) -> None:
        try:
            await self.hub.async_set_header(self.dev_id, show)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class AdbSwitch(DisplayEntity, SwitchEntity):
    """adb am Display (ab 0.32.0, HP-047): Standard aus; Installation/Update schalten es kurz selbst ein.

    Verfügbar, wenn die App (ab 1.54) adb schalten darf. Zustand = was das Display meldet; Schalten setzt den Sollwert.
    """

    _attr_icon = "mdi:console-network"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "adb")

    @property
    def available(self) -> bool:
        st = self.hub.adb.get(self.dev_id) or {}
        return self.dev_id in self.hub.online and bool(st.get("via")) and st.get("listening") is not None

    @property
    def is_on(self) -> bool:
        # an = Port 5555 lauscht
        return bool((self.hub.adb.get(self.dev_id) or {}).get("listening"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        st = self.hub.adb.get(self.dev_id) or {}
        until = self.dev.get("adb_until")
        return {"wanted": bool(self.dev.get("adb_wanted", False)), "held": self.dev_id in self.hub.adb_hold,
                # ab 3.2.6 (Int#71): bleibt an, weil die App ihren Selbststart nach dem Hochfahren nicht nachweist
                "kept_for_restart": self.hub.adb_rescue(self.dev_id),
                "via": st.get("via"), "adb_enabled": st.get("enabled"),
                # ab 3.2.0b1: switched on by hand → closes itself at this time (None = no limit)
                "off_at": dt_util.utc_from_timestamp(until).isoformat() if isinstance(until, (int, float)) else None}

    async def _set(self, on: bool) -> None:
        try:
            await self.hub.async_set_adb_wanted(self.dev_id, on)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class BtProxySwitch(DisplayEntity, SwitchEntity):
    """Bluetooth-Proxy (ab 0.54.0, HP-095, App ab 2.13): das Display meldet sich als ESPHome-Gerät (Port 6053) und leitet
    BLE-Werbepakete an HA weiter (passiv). Nach dem Einschalten findet HA es unter „Entdeckt“ (ESPHome) – einmal
    hinzufügen. Zustand = Einstellung; Attribute zeigen, was die App meldet (Status, Pakete, verbundener HA).
    """

    _attr_icon = "mdi:bluetooth-connect"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "bt_proxy")

    @property
    def is_on(self) -> bool:
        return bool(self.dev.get("bt_proxy", False))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        st = self.hub.bt_proxy.get(self.dev_id) or {}
        return {"status": st.get("status"), "esphome_name": st.get("name"), "port": st.get("port"),
                "advertisements": st.get("ads"), "client": st.get("client")}

    async def _set(self, on: bool) -> None:
        try:
            await self.hub.async_set_bt_proxy(self.dev_id, on)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class MuteSwitch(DisplayEntity, SwitchEntity):
    """Mitteilungen stumm (ab 0.42.0, HP-074): keine Banner, kein Wecken, kein Leuchtbalken.

    Ein am Display für eine Zeit gesetztes Stumm zeigt der Schalter als an (Attribut „bis“); Einschalten in HA gilt bis
    zum Ausschalten.
    """

    _attr_icon = "mdi:bell-off-outline"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "notifications_muted")

    @property
    def is_on(self) -> bool:
        from .notifications import get_notifier

        return get_notifier(self.hass).is_muted(self.dev_id)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        from datetime import datetime, timezone

        from .notifications import MUTE_FOREVER, get_notifier

        v = get_notifier(self.hass).mute_value(self.dev_id)
        return {"bis": datetime.fromtimestamp(v / 1000, timezone.utc).isoformat() if v not in (0, MUTE_FOREVER) else None}

    async def _set(self, on: bool) -> None:
        from .notifications import MUTE_FOREVER, get_notifier

        if self.dev_id not in self.hub.devices:
            raise HomeAssistantError(translation_domain=DOMAIN, translation_key="device_unknown")
        get_notifier(self.hass).set_mute(self.dev_id, MUTE_FOREVER if on else 0)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class SendspinSwitch(DisplayEntity, SwitchEntity):
    """Sendspin-Player (ab 3.3.3b2, App 3.4.11b2): das Display spielt synchron Musik von Music Assistant.
    Zustand = Einstellung; Attribute zeigen, was die App meldet (Status, Server). Das Kopplungs-Token steht nur
    auf der Konfigseite (nicht im Verlauf)."""

    _attr_icon = "mdi:speaker-wireless"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "sendspin")

    @property
    def is_on(self) -> bool:
        return bool(sendspin_settings(self.dev)["enabled"])

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        st = self.hub.sendspin.get(self.dev_id) or {}
        return {"status": st.get("status"), "server": st.get("server")}

    async def _set(self, on: bool) -> None:
        try:
            await self.hub.async_set_sendspin(self.dev_id, enabled=on)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)


class WebRtcSwitch(DisplayEntity, SwitchEntity):
    """Kamera-Livebild über WebRTC (ab 3.3.4b3, App 3.4.12b3). An: die App lädt das Modul von GitHub und bietet WebRTC
    im Vollbild der Kamera an. Aus: nur HLS, das Modul wird gelöscht."""

    _attr_icon = "mdi:cctv"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "webrtc")

    @property
    def is_on(self) -> bool:
        return webrtc_enabled(self.dev)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        st = self.hub.webrtc.get(self.dev_id) or {}
        return {"module": st.get("module"), "size_mb": st.get("size_mb")}

    async def _set(self, on: bool) -> None:
        try:
            await self.hub.async_set_webrtc(self.dev_id, enabled=on)
        except LookupError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key=err.key if isinstance(err, DeviceError) else "device_unknown"
            ) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)
