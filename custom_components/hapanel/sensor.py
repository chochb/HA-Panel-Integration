"""Sensor „Probleme“: Karten des zugewiesenen Dashboards, die das Display nicht (ganz) darstellen kann."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import LIGHT_LUX, PERCENTAGE, EntityCategory, UnitOfInformation, UnitOfTemperature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .checker import get_checker
from .issues import findings_markdown, problem_entries
from .entity import DisplayEntity, HwEntity, async_setup_display_platform


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    await async_setup_display_platform(hass, entry, async_add_entities, lambda hub, dev_id: [Problems(hub, dev_id), Notifications(hub, dev_id)] + [Stat(hub, dev_id, *d) for d in STATS]
                                       + [HwSensor(hub, dev_id, *d) for d in HW_SENSORS])


# ab 0.36.0 (HP-039): (Wert in „hw“, Funktion, Geräteklasse, Einheit, Nachkommastellen)
HW_SENSORS = (
    ("lux", "lux", SensorDeviceClass.ILLUMINANCE, LIGHT_LUX, 0),
    ("temperature", "temperature", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS, 1),
    ("humidity", "humidity", SensorDeviceClass.HUMIDITY, PERCENTAGE, 0),
    # ab 0.63.0 (GitHub #8): Akku, nur wenn das Gerät einen hat (App meldet „battery“ in provides)
    ("battery", "battery", SensorDeviceClass.BATTERY, PERCENTAGE, 0),
    # ab 2.1.0 (App 2.37b1): brightness estimated from the camera's exposure, only while camera motion is on
    ("cam_lux", "camera", SensorDeviceClass.ILLUMINANCE, LIGHT_LUX, 0),
)


class HwSensor(HwEntity, SensorEntity):
    """Sensor des Displays (Lux, Temperatur, Feuchte, Akku), nur wenn HA Panel Anbieter ist (HP-036)."""

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, hub, dev_id: str, key: str, function: str, device_class, unit: str, precision: int) -> None:
        super().__init__(hub, dev_id, {"lux": "illuminance", "cam_lux": "camera_illuminance"}.get(key, key))
        self._key = key
        self._function = function
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit
        self._attr_suggested_display_precision = precision

    @property
    def available(self) -> bool:
        return self.dev_id in self.hub.online and self._hw.get(self._key) is not None

    @property
    def native_value(self):
        return self._hw.get(self._key)


# (Schlüssel, Einheit, Symbol, Attribute) – Werte meldet die App ab 0.92 alle 60 s per device/state „stats“
STATS = (
    ("loadavg", None, "mdi:speedometer", ("load_5m", "load_15m", "cores")),
    ("ram", PERCENTAGE, "mdi:memory", ("ram_total_mb", "ram_free_mb", "low_memory")),
    ("app_cpu", PERCENTAGE, "mdi:chip", ()),
    ("app_ram", UnitOfInformation.MEGABYTES, "mdi:memory", ("app_heap_mb",)),
    # ab 3.2.0b1 (App ab 3.4b1): free storage and CPU temperature with Android's thermal status
    ("storage_free", UnitOfInformation.GIGABYTES, "mdi:harddisk", ("storage_total_gb",)),
    ("cpu_temp", UnitOfTemperature.CELSIUS, "mdi:thermometer", ("thermal_status",)),
)


class Stat(DisplayEntity, SensorEntity):
    """Messwert des Displays; nicht verfügbar, solange keiner gemeldet wurde oder das Display getrennt ist."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, hub, dev_id: str, key: str, unit: str | None, icon: str, attrs: tuple[str, ...]) -> None:
        super().__init__(hub, dev_id, key)
        self._key = key
        self._attrs = attrs
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon
        if unit in (UnitOfInformation.MEGABYTES, UnitOfInformation.GIGABYTES):
            self._attr_device_class = SensorDeviceClass.DATA_SIZE
        elif unit == UnitOfTemperature.CELSIUS:
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
        self._attr_suggested_display_precision = 0 if unit == UnitOfInformation.MEGABYTES else (2 if unit is None else 1)

    @property
    def _stats(self) -> dict:
        return self.hub.stats.get(self.dev_id) or {}

    @property
    def available(self) -> bool:
        return self._stats.get(self._key) is not None

    @property
    def native_value(self):
        return self._stats.get(self._key)

    @property
    def extra_state_attributes(self) -> dict | None:
        out = {a: self._stats.get(a) for a in self._attrs}
        if "thermal_status" in out:   # ab 3.2.0b1: Android PowerManager.THERMAL_STATUS_* as text
            v = out["thermal_status"]
            out["thermal_status"] = THERMAL.get(int(v), "unknown") if isinstance(v, (int, float)) else None
        return out or None


THERMAL = {0: "none", 1: "light", 2: "moderate", 3: "severe", 4: "critical", 5: "emergency", 6: "shutdown"}


class Problems(DisplayEntity, SensorEntity):
    _attr_icon = "mdi:alert-circle-check-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT
    # ab 2.4.2b3: Befundliste kann lang werden – nicht in den Recorder
    _unrecorded_attributes = frozenset({"befunde"})

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "problems")

    @property
    def _result(self) -> dict:
        return get_checker(self.hass).results.get(self.dev_id) or {}

    @property
    def available(self) -> bool:
        return "analysis" in self._result

    def _open(self) -> list[dict]:
        a = self._result.get("analysis")
        if not a:
            return []
        return problem_entries(a, get_checker(self.hass).ignored.get(self._result.get("dashboard")))

    @property
    def native_value(self) -> int | None:
        if not self._result.get("analysis"):
            return None
        return len(self._open())

    @property
    def extra_state_attributes(self) -> dict:
        r = self._result
        a = r.get("analysis") or {}
        levels = [f["level"] for e in self._open() for f in e["findings"]]
        return {
            "dashboard": r.get("dashboard"),
            "fehler_anzahl": levels.count("unsupported"),
            "warnungen": levels.count("partial"),
            "ignoriert": len(get_checker(self.hass).ignored.get(r.get("dashboard") or "", ())),
            "karten": (a.get("summary") or {}).get("cards", 0),
            "geprueft_gegen": a.get("app_version"),
            "geprueft": r.get("checked"),
            "fehler": r.get("error"),
            # ab 2.2.3b3: automatic dashboards get no repair (not editable) → findings listed here for the sidebar;
            # ab 2.4.2b3 for every dashboard, so the sidebar shows the list too (#15), not only the count
            "auto": bool(r.get("auto")),
            "befunde": findings_markdown(self._open(), self.hass.config.language, r.get("config"))
            if self._open() else None,
        }


class Notifications(DisplayEntity, SensorEntity):
    """Offene Mitteilungen am Display (ab 0.41.0, HP-074); Attribute: Dienstname und Liste."""

    _attr_icon = "mdi:message-badge-outline"

    def __init__(self, hub, dev_id: str) -> None:
        super().__init__(hub, dev_id, "notifications")

    @property
    def _items(self) -> list[dict]:
        from .notifications import get_notifier

        return get_notifier(self.hass).items.get(self.dev_id, [])

    @property
    def native_value(self) -> int:
        return len(self._items)

    @property
    def extra_state_attributes(self) -> dict:
        from .notifications import get_notifier

        svc = get_notifier(self.hass).services.get(self.dev_id)
        return {
            "dienst": f"notify.{svc}" if svc else None,
            "live": sum(1 for n in self._items if (n.get("data") or {}).get("live_update") in (True, "true", 1)),
            "mitteilungen": [{"tag": n.get("tag"), "title": n.get("title"), "message": n.get("message")} for n in self._items[-10:]],
        }
