"""Konstanten der Integration HA Panel."""

DOMAIN = "hapanel"
VERSION = "0.5.0"

STATIC_URL = "/hapanel_static"

# Sicherungen vor Reparaturen bis 0.24.0; ab 0.25.0 entfallen, Datei wird beim Start gelöscht
OLD_BACKUPS_STORAGE_KEY = f"{DOMAIN}.backups"
STORAGE_VERSION = 1

DATA_STATIC = f"{DOMAIN}_static_registered"
DATA_ICONS_URL = f"{DOMAIN}_icons_url"
DATA_AGENDA_URL = f"{DOMAIN}_agenda_url"
DATA_DEVICES = f"{DOMAIN}_devices"
DEVICES_STORAGE_KEY = f"{DOMAIN}.devices"

# Displays als HA-Geräte
PLATFORMS = ["assist_satellite", "binary_sensor", "button", "climate", "event", "light", "number", "select", "sensor", "switch", "update"]
SIGNAL_NEW_DEVICE = f"{DOMAIN}_new_device"
SIGNAL_DEVICE_UPDATE = f"{DOMAIN}_device_update"
# ab 0.30.0: Anbieter je Funktion eines Displays geändert (Entitäten anlegen/entfernen, HP-036)
SIGNAL_PROVIDERS = f"{DOMAIN}_providers"
# ab 0.36.0: Tastendruck eines Displays (dev_id, Quelle, Druckart; HP-040)
SIGNAL_HW_EVENT = f"{DOMAIN}_hw_event"
SIGNAL_GESTURE = f"{DOMAIN}_gesture"  # ab 0.49.0 (HP-068)
DATA_CHECKER = f"{DOMAIN}_checker"

# ab 0.50.1: Android meldet als Modell die Codenamen der Shelly-Displays; im Geräteregister lesbar anzeigen
MODEL_NAMES = {"Pegasus": "Wall Display X2", "Jenna": "Wall Display X2i", "Blake": "Wall Display XL",
               # ab 2.1.3: Wall Display X1i (SAWD-6A1…) and X1 (SAWD-6A0…), GitHub #16
               "Cally": "Wall Display X1i", "Dayna": "Wall Display X1",
               # ab 1.1.0: device profile of the app (2.32) for the Sonoff NSPanel Pro 86 (board name px30_evb)
               # ab 2.2.0: Gen1 86 and 120 as own profiles (app 2.40, both without relays, GitHub HA-Panel#15)
               "NSPanelPro": "NSPanel Pro 86", "NSPanelPro120": "NSPanel Pro 120",
               # ab 2.2.3: 86 Gen2 (app 2.43, Build.MODEL PX30_Android11); relays ab 2.4.1 / app 2.48b2 (st_relay)
               "NSPanelProGen2": "NSPanel Pro 86 Gen2"}
# Manufacturer per model (ab 1.1.0); not listed = Shelly
MODEL_VENDORS = {"NSPanelPro": "Sonoff", "NSPanelPro120": "Sonoff", "NSPanelProGen2": "Sonoff"}
# Models whose proximity sensor reports reflectance (threshold adjustable, ab 1.1.0)
REFLECTANCE_MODELS = frozenset({"NSPanelPro", "NSPanelPro120"})

# ab 1.4.0: Android codenames/SKUs of the Shelly Wall Displays (as in the app's device profiles). Only these have the
# Shelly app Stargate and the Shelly RPC: switching to Stargate and the factory reset are hidden on other devices
# (Android tablets, NSPanel Pro)
SHELLY_MODELS = frozenset({"Stargate", "Atlantis", "Pegasus", "Blake", "Maverick", "Jenna", "Cally", "Dayna"})


def is_shelly(dev: dict | None) -> bool:
    """Shelly Wall Display (Stargate available)? By model, or if the display already runs with Stargate."""
    dev = dev or {}
    model = str(dev.get("model") or "").strip()
    # ab 2.2.3b2: other devices can also run their original app ("app" == "stargate"), they then carry "original_home"
    return (model in SHELLY_MODELS or model.upper().startswith("SAWD-")
            or (dev.get("app") == "stargate" and not dev.get("original_home")))


def model_name(model: str | None) -> str | None:
    """Lesbarer Modellname (Codename → Shelly-Bezeichnung), sonst unverändert."""
    return MODEL_NAMES.get(model or "", model)


def device_label(name: str | None) -> str | None:
    """Gerätename ohne Android-Codename (ab 0.58.0, HP-104): „Pegasus“ → „Shelly Wall Display X2“, sonst unverändert."""
    if name and name.strip() in MODEL_NAMES:
        return f"{MODEL_VENDORS.get(name.strip(), 'Shelly')} {MODEL_NAMES[name.strip()]}"
    return name


HUB_UNIQUE_ID = "hub"


def hub_entries(hass) -> list:  # noqa: ANN001
    """Einträge des Hubs (ab 3.0.0b2): ohne „ignorierte“ Discovery-Einträge einzelner Displays."""
    return [e for e in hass.config_entries.async_entries(DOMAIN) if e.source != "ignore"]
