"""Einstellungen der Konfigseite als optionale Entitäten im Gerät (ab 3.0.0rc3).

Schoner, Anwesenheit, Akkuautomatik, Sprachassistent und die Quelle von „Automatisch“ hatten bis 3.0.0rc2 keine
Entität. Sie sind PANEL_ONLY (layout.py): ohne Entität, bis man sie an der Einstellung per Augen-Symbol „auch im
Gerät“ zeigt. Lesen und Schreiben gehen über dieselben Hub-Methoden wie die Konfigseite (async_set_*_config), damit
beide Wege immer gleich stehen; die Konfigseite liest den Wert über layout.describe.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.components.select import SelectEntity
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTime

from .entity import DisplayEntity


@dataclass(frozen=True)
class Spec:
    key: str             # Übersetzungsschlüssel und Endung der unique_id
    domain: str          # switch | select | number
    section: str         # Konfigurationsbereich (siehe _SECTIONS)
    field: str           # Feld im Bereich
    icon: str
    options: tuple[str, ...] = ()
    min: float = 0
    max: float = 100
    step: float = 1
    unit: str | None = None
    scale: int = 1       # gespeicherter Wert = Entitätswert × scale (Anwesenheit: Minuten ↔ Sekunden)
    function: str | None = None


def _sections() -> dict[str, tuple[Any, str]]:
    from . import assist_satellite, battery, daynight, presence, saver  # noqa: PLC0415 - Importzyklus

    return {
        "saver": (saver.config, "async_set_saver_config"),
        "presence": (presence.config, "async_set_presence_config"),
        "battery": (battery.config, "async_set_battery_config"),
        "voice": (assist_satellite.config, "async_set_voice_config"),
        "auto_mode": (daynight.config, "async_set_auto_mode"),
    }


SPECS: tuple[Spec, ...] = (
    Spec("saver_enabled", "switch", "saver", "enabled", "mdi:monitor-shimmer"),
    Spec("saver_content", "select", "saver", "content", "mdi:monitor-dashboard", options=("clock", "photos", "dashboard")),
    Spec("saver_photo_source", "select", "saver", "photo_source", "mdi:image-multiple-outline",
         options=("weather", "motif", "own", "entities")),
    Spec("saver_after", "number", "saver", "after", "mdi:timer-sand", min=5, max=3600, step=5, unit=UnitOfTime.SECONDS),
    Spec("saver_dim", "number", "saver", "dim", "mdi:brightness-6", min=0, max=100, step=5, unit=PERCENTAGE),
    Spec("saver_photo_interval", "number", "saver", "photo_interval", "mdi:image-sync-outline", min=5, max=3600, step=5,
         unit=UnitOfTime.SECONDS),
    Spec("saver_weather_fx", "switch", "saver", "weather_fx", "mdi:weather-pouring"),
    Spec("presence_enabled", "switch", "presence", "enabled", "mdi:account-eye-outline"),
    Spec("presence_delay", "number", "presence", "delay", "mdi:timer-outline", min=0, max=1440, step=1,
         unit=UnitOfTime.MINUTES, scale=60),
    Spec("presence_absent", "select", "presence", "absent", "mdi:account-off-outline", options=("none", "saver", "off")),
    Spec("presence_present", "select", "presence", "present", "mdi:account-check-outline", options=("none", "saver", "on")),
    Spec("battery_auto", "switch", "battery", "enabled", "mdi:battery-sync-outline", function="battery"),
    Spec("battery_start", "number", "battery", "start", "mdi:battery-charging-20", min=5, max=95, step=5, unit=PERCENTAGE,
         function="battery"),
    Spec("battery_stop", "number", "battery", "stop", "mdi:battery-charging-80", min=10, max=100, step=5, unit=PERCENTAGE,
         function="battery"),
    Spec("voice_assistant", "switch", "voice", "enabled", "mdi:microphone-message"),
    Spec("voice_wake_word", "select", "voice", "wake_word", "mdi:account-voice",
         options=("okay_nabu", "hey_jarvis", "alexa", "hey_mycroft", "custom")),
    Spec("voice_sensitivity", "number", "voice", "sensitivity", "mdi:tune-vertical", min=0, max=100, step=5, unit=PERCENTAGE),
    Spec("voice_sound", "switch", "voice", "sound", "mdi:bell-ring-outline"),
    # ab 3.2.4b6: Sprache pausieren statt ausschalten (Satellit/ESPHome bleiben, App ab 3.4.4b6)
    Spec("voice_pause", "switch", "voice", "paused", "mdi:microphone-off"),
    # ab 3.0.2b1 (HA-Panel#48): welcher Ton und wie laut
    Spec("voice_tone", "select", "voice", "tone", "mdi:music-note-outline", options=("blip", "chime", "computer", "robot", "click")),
    Spec("voice_tone_volume", "number", "voice", "tone_volume", "mdi:volume-medium", min=0, max=100, step=5, unit=PERCENTAGE),
    # ab 3.2.8rc4: Ton nach dem Sprechen (am Display, auch wenn die Antwort auf einem Lautsprecher kommt)
    Spec("voice_think_tone", "select", "voice", "think_tone", "mdi:message-processing-outline",
         options=("off", "ack", "soft", "blip", "chime", "computer", "robot", "click")),
    Spec("voice_think_tone_volume", "number", "voice", "think_tone_volume", "mdi:volume-medium", min=0, max=100, step=5,
         unit=PERCENTAGE),
    # ab 3.0.2b2: optischer Hinweis (Leuchtrand/Blase) und Farbe des Aktivworts
    # ab 3.0.2b5: zweites Aktivwort mit eigenem Ton/Farbe (Assistent 2 = VoicePipelineSelect2)
    Spec("voice_wake_word_2", "select", "voice", "wake_word_2", "mdi:account-voice",
         options=("off", "okay_nabu", "hey_jarvis", "alexa", "hey_mycroft", "custom")),
    Spec("voice_sensitivity_2", "number", "voice", "sensitivity_2", "mdi:tune-vertical", min=0, max=100, step=5, unit=PERCENTAGE),
    Spec("voice_tone_2", "select", "voice", "tone_2", "mdi:music-note-outline", options=("blip", "chime", "computer", "robot", "click")),
    Spec("voice_tone_volume_2", "number", "voice", "tone_volume_2", "mdi:volume-medium", min=0, max=100, step=5, unit=PERCENTAGE),
    Spec("voice_color_2", "select", "voice", "color_2", "mdi:palette-outline",
         options=("blue", "violet", "green", "orange", "red", "cyan", "pink", "white")),
    Spec("voice_visual", "select", "voice", "visual", "mdi:television-ambient-light", options=("off", "edge", "bubble", "both")),
    Spec("voice_color", "select", "voice", "color", "mdi:palette-outline",
         options=("blue", "violet", "green", "orange", "red", "cyan", "pink", "white")),
    # ab 3.2.1b1 (Int#64): Mikrofon-Aufbereitung in HA wie bei ESPHome-Satelliten
    Spec("voice_auto_gain", "number", "voice", "auto_gain", "mdi:microphone-plus", min=0, max=31, step=1, unit="dBFS"),
    Spec("voice_noise_suppression", "select", "voice", "noise_suppression", "mdi:waveform",
         options=("off", "low", "medium", "high", "max")),
    # ab 3.2.6b6: als Faktor (1–10 ×) statt Prozent; gespeichert bleibt Prozent (200 = 2-fach), alte Werte wirken unverändert
    Spec("voice_mic_volume", "number", "voice", "mic_volume", "mdi:volume-plus", min=1, max=10, step=0.25, unit="×", scale=100),
    # ab 3.2.7b1: Ton am Display beim Ablauf eines Sprach-Timers (z. B. per Automation je nach Anwesenheit aus)
    Spec("voice_timer_sound", "select", "voice", "timer_sound", "mdi:timer-music-outline",
         options=("off", "default", "alarm", "blip", "chime", "computer", "robot", "click", "oxygen", "osmium", "cesium",
                  "timing", "scandium", "departure", "helium", "carbon", "platinum", "argon", "voice_pe", "custom")),
    # ab 3.2.8rc2: Klingeldauer 3× kurz, 30 s … 5 min, bis Bestätigung
    Spec("voice_timer_ring", "select", "voice", "timer_ring", "mdi:bell-ring-outline",
         options=("short", "30s", "1m", "2m", "5m", "until_confirmed")),
    # ab 3.2.8rc6: Klingellautstärke des Lautsprechers (0 = wie der Player), auch je Modus
    Spec("voice_speaker_ring_volume", "number", "voice", "speaker_ring_volume", "mdi:volume-high", min=0, max=100, step=10, unit="%"),
    Spec("auto_mode_source", "select", "auto_mode", "source", "mdi:theme-light-dark", options=("sun", "times")),
)
KEYS: tuple[str, ...] = tuple(s.key for s in SPECS)
BY_KEY: dict[str, Spec] = {s.key: s for s in SPECS}


class _ConfigEntity(DisplayEntity):
    """Ein Feld eines Konfigurationsbereichs als Entität (Kategorie Konfiguration)."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, hub, dev_id: str, spec: Spec) -> None:
        super().__init__(hub, dev_id, spec.key)
        self.spec = spec
        self._function = spec.function
        self._attr_icon = spec.icon

    @property
    def _value(self) -> Any:
        read, _ = _sections()[self.spec.section]
        return read(self.dev).get(self.spec.field)

    async def _write(self, value: Any) -> None:
        _, method = _sections()[self.spec.section]
        await getattr(self.hub, method)(self.dev_id, {self.spec.field: value})
        if self.spec.section == "battery" and getattr(self.hub, "battery_auto", None):
            self.hub.battery_auto.async_check(self.dev_id)  # wie WS hapanel/config/battery


class ConfigSwitch(_ConfigEntity, SwitchEntity):
    @property
    def is_on(self) -> bool:
        v = self._value
        return v is not False if self.spec.field == "weather_fx" else bool(v)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._write(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._write(False)


class ConfigSelect(_ConfigEntity, SelectEntity):
    def __init__(self, hub, dev_id: str, spec: Spec) -> None:
        super().__init__(hub, dev_id, spec)
        self._attr_options = list(spec.options)

    @property
    def current_option(self) -> str | None:
        v = self._value
        return v if v in self.spec.options else None

    async def async_select_option(self, option: str) -> None:
        if option not in self.spec.options:
            raise ValueError(f"invalid option {option}")
        await self._write(option)


class ConfigNumber(_ConfigEntity, NumberEntity):
    _attr_mode = NumberMode.BOX

    def __init__(self, hub, dev_id: str, spec: Spec) -> None:
        super().__init__(hub, dev_id, spec)
        self._attr_native_min_value = spec.min
        self._attr_native_max_value = spec.max
        self._attr_native_step = spec.step
        self._attr_native_unit_of_measurement = spec.unit

    @property
    def native_value(self) -> float | None:
        v = self._value
        if v is None:
            return None
        return round(float(v) / self.spec.scale, 2) if self.spec.scale != 1 else v

    async def async_set_native_value(self, value: float) -> None:
        await self._write(int(round(float(value) * self.spec.scale)))


_CLASSES = {"switch": ConfigSwitch, "select": ConfigSelect, "number": ConfigNumber}


def entities(hub, dev_id: str, domain: str) -> list[_ConfigEntity]:
    return [_CLASSES[domain](hub, dev_id, s) for s in SPECS if s.domain == domain]


def entity(hub, dev_id: str, key: str) -> tuple[str, _ConfigEntity] | tuple[None, None]:
    spec = BY_KEY.get(key)
    if spec is None:
        return None, None
    return spec.domain, _CLASSES[spec.domain](hub, dev_id, spec)
