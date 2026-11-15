"""Konstanten der Integration HA Panel."""

DOMAIN = "hapanel"
VERSION = "0.2.0"

PANEL_URL_PATH = "hapanel-builder"
PANEL_COMPONENT = "hapanel-builder"
PANEL_TITLE = "Panel-Builder"
PANEL_ICON = "mdi:tablet-dashboard"
STATIC_URL = "/hapanel_static"

STORAGE_KEY = f"{DOMAIN}.backups"
STORAGE_VERSION = 1
BACKUPS_PER_DASHBOARD = 10

DATA_CAPS = f"{DOMAIN}_caps"
DATA_STATIC = f"{DOMAIN}_static_registered"
DATA_STORE = f"{DOMAIN}_store"
DATA_DEVICES = f"{DOMAIN}_devices"
DEVICES_STORAGE_KEY = f"{DOMAIN}.devices"
