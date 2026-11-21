"""Konstanten der Integration HA Panel."""

DOMAIN = "hapanel"
VERSION = "0.5.0"

STATIC_URL = "/hapanel_static"

STORAGE_KEY = f"{DOMAIN}.backups"
STORAGE_VERSION = 1
BACKUPS_PER_DASHBOARD = 10

DATA_STATIC = f"{DOMAIN}_static_registered"
DATA_ICONS_URL = f"{DOMAIN}_icons_url"
DATA_STORE = f"{DOMAIN}_store"
DATA_DEVICES = f"{DOMAIN}_devices"
DEVICES_STORAGE_KEY = f"{DOMAIN}.devices"

# Displays als HA-Geräte
PLATFORMS = ["binary_sensor", "button", "light", "number", "select", "sensor", "switch", "update"]
SIGNAL_NEW_DEVICE = f"{DOMAIN}_new_device"
SIGNAL_DEVICE_UPDATE = f"{DOMAIN}_device_update"
DATA_CHECKER = f"{DOMAIN}_checker"
