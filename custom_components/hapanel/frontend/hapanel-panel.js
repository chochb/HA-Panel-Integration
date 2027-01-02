// ab 3.0.3b2 (Int#39): Übersetzungsmodul mit der Version des Panels laden (?v=…). Ein statischer Import ohne Version
// blieb im Browser-Cache – nach dem Update fehlte Slowakisch in der Sprachwahl, obwohl das Panel neu war.
const { LANGUAGES, hasCatalog, helpBlocks, loadCatalog, resolveLanguage, setVersion, translate } =
  await import(`./hapanel-i18n.js${new URL(import.meta.url).search}`);

try { setVersion(new URL(import.meta.url).searchParams.get("v")); } catch (e) { /* ohne Version */ }

// Seitenleiste „HA Panel“ (Integration ab 0.45.0, HP-084): Konfiguration je Display ohne eigene Entitäten.
// Bereiche: Funktionen (HP-086), Thermostat mit Zeitplan (HP-083), Sprachassistent (HP-085).
// Ab 0.46.1: Aussehen wie ein Dashboard (ha-card, ha-switch, wenn geladen), Reiter nach Bereich.
// Spricht nur über hapanel/config/* (config_api.py). Ohne Build-Schritt, reines DOM, Farben aus dem HA-Theme.
// Ab 0.51.0 (HP-091): auch die Einstellungen der Display-Entitäten (Anzeige, Bildschirm, Wartung, Diagnose als Badges).
// „Nur hier“-Einstellungen (PANEL_ONLY in layout.py) haben ab 0.51.1 keine Entität (hapanel/config/setting); das
// Symbol an der Einstellung legt sie auf Wunsch auch im Gerät an (hapanel/config/on_device).
// HP-042: Quelle für Hell/Dunkel „Automatisch“. Thermostat: Zeitplan und Übernehmen zugeklappt.
// Ab 0.52.0: Hilfetexte als Info-Symbol mit Tooltip (Maus darüber, Antippen auf Touch). Abhängige Einstellungen bleiben
// sichtbar, sind aber gesperrt (Schloss); der Tooltip der Zeile nennt den Grund (_lock).
// Ab 0.53.0 (HP-088): Karte „App“: zu Shelly Stargate/HA Panel umschalten, deinstallieren, Werkseinstellung (switchover.py).
// Ab 0.56.0: Neuordnung: Startseite unter Anzeige, Bluetooth-Proxy unter Funktionen; adb und App-Wechsel/Deinstallieren/
// Werkseinstellung in „Erweitert“ (volle Breite, zugeklappt, ganz unten). Rechts Thermostat, Sprachassistent, Funktionen.
// Schoner-Fotos: Quellen als Liste, Medienordner per Auswahlfenster (media_source/browse_media), Bild-URL nur auf Wunsch.
// Ab 0.60.0: Bereichs-Reiter (AREAS) unter den Display-Reitern: Übersicht, Bildschirm, Schoner, Darstellung, Funktionen,
// System. Seltene Einstellungen je Karte in benannten Untermenü-Kacheln (_tiles, ab 3.0.0b8), Unwirksames ausgeblendet statt gesperrt.

const HELP_URL = "https://github.com/chochb/HA-Panel-Integration/wiki/Home";
// ab 2.4.7b10 (HP-131): Wiki liegt in der Integration (frontend/wiki = docs/wiki), Hilfe-Fenster verlinken die passende Seite
const WIKI_URL = "/hapanel_static/wiki/";
// Standardnamen der Gesten aus gestures.py (DEFAULTS, SAVER_KINDS), siehe _gName()
const GESTURE_DEFAULT_NAMES = new Set(["Notfall-Neustart", "Bildschirmschoner", "Schoner: nach links wischen", "Schoner: nach rechts wischen",
  "Schoner: nach oben wischen", "Schoner: nach unten wischen", "Schoner: doppelt tippen"]);
const WIKI_GH = "https://github.com/chochb/HA-Panel-Integration/wiki/";
const WIKI_RAW = "https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/";
// ab 3.0.0b10: Hilfe = Wiki-Abschnitt (feste Anker <a id="…">, sprachunabhängig; Inhalte aus tools/wiki_help.json)
const WIKI_PAGES = { "Modi": "Modes", "Bildschirm": "Screen", "Ohne Berührung": "Screen#timing", "Aufwecken und wach halten": "Screen#wake", "Helligkeit": "Screen#brightness",
  "Bildschirmschoner": "Screensaver", "Fotos": "Screensaver#photos", "Dashboard-Seite": "Screensaver", "Inhalte": "Screensaver#contents", "Tippen und Wischen im Schoner": "Screensaver#touch", "Thermostat": "Thermostat",
  "Temperaturen": "Thermostat#schedule", "Zeitplan": "Thermostat#schedule", "Zeitplan und Temperaturen": "Thermostat#schedule", "Heizung und Sensor": "Thermostat#thermostat", "Live-Badges": "Notifications#live-badges", "Timer": "Notifications#timers", "Blueprints": "Notifications#blueprint", "Timer starten": "Notifications#timers", "Welche Timer": "Notifications#timers", "Am Ende": "Notifications#timers", "Live-Aktivitäten": "Notifications#live-badges", "Badges im Dashboard": "Notifications#live-badges", "Mitteilungen aus Home Assistant": "Notifications#blueprint", "Anwesenheit": "Presence",
  "Akkuautomatik": "Battery-Automation", "Akku": "Battery-Automation", "Sprachassistent": "Features#voice", "Hardware": "Features#hardware", "Relais und Eingänge": "Features#hardware", "Lokale Steuerung": "Display-Settings#local-controls", "Kamera-Livebild (WebRTC)": "Display-Settings#camera-live-view-webrtc", "Sensoren und Kamera": "Features#hardware", "Bluetooth": "Features#hardware", "Dashboard": "Display-Settings#dashboard", "Aussehen": "Display-Settings#dashboard", "Pop-ups": "Display-Settings#dashboard", "Bedienung": "Display-Settings#dashboard", "Webinhalte": "Display-Settings#dashboard",
  "Gesten": "Display-Settings#gestures", "Gesten und Tasten": "Display-Settings#gestures", "Fernwartung": "Stargate-and-Uninstall#remote-maintenance",
  "Ansicht": "Display-Settings#view", "HA-Panel-Seite": "Display-Settings#view", "Zugriff und Entitäten": "Display-Settings#local-settings-access",
  "Prüfen und Fehler melden": "Troubleshooting", "Gerät verlassen": "Stargate-and-Uninstall",
  // ab 3.3.0a4: Karten von Benutzer und Modi, Tasten, Updates, ESP-Display
  "Benutzer": "Modes#users", "Am Display": "Modes#users", "Umschalten": "Modes#switch", "Tasten": "Display-Settings#gestures",
  "Updates": "Beta-Channel", "ESP-Display": "ESP-Displays" };
// ab 3.2.8b7: mitgelieferte Blueprints (blueprints.py legt sie unter blueprints/<Art>/hapanel/ ab) – Art, Pfad, Name in HA, Satz
const BLUEPRINTS = {
  notify: ["script", "hapanel/notify.yaml", "HA Panel – Mitteilung, Live-Aktivität oder Karte", "Skript, das eine Mitteilung, Live-Aktivität oder Karte an die gewählten Displays schickt, ohne YAML."],
  doorbell: ["automation", "hapanel/doorbell.yaml", "HA Panel – Türklingel auf den Displays", "Wenn es klingelt, wachen die Displays auf und zeigen die Türkamera als Pop-up mit „Öffnen“ und „Fertig“."],
  ask: ["automation", "hapanel/ask.yaml", "HA Panel – Frage an die Displays", "Stellt auf den Displays eine Frage mit bis zu drei Antworten; jede Antwort startet ein Skript."],
  timer: ["automation", "hapanel/timer.yaml", "HA Panel – Timer", "Startet Timer per Taster, Fernbedienung oder Uhrzeit und reagiert auf abgelaufene Timer, z. B. mit einem Ton auf Lautsprechern."],
};
const DAYS = [["mon", "Mo"], ["tue", "Di"], ["wed", "Mi"], ["thu", "Do"], ["fri", "Fr"], ["sat", "Sa"], ["sun", "So"]];
const PRESETS = [["comfort", "Komfort"], ["eco", "Eco"], ["sleep", "Nacht"]];
// ab 0.47.0: Abwesend hat eine eigene Temperatur, ist aber kein Zeitplan-Block
const TEMPS = [...PRESETS, ["away", "Abwesend"]];
const FEATURE_NAMES = {
  relay_1: "Relais 1", relay_2: "Relais 2", input_1: "Eingang 1 (SW-Klemme)", buttons: "Tasten",
  lux: "Lichtsensor", proximity: "Näherungssensor", temperature: "Temperatursensor", humidity: "Feuchtesensor",
  camera: "Kamera (Bewegung)",
};
// Hilfe je Hardware-Funktion (Info-Symbol in der Karte Hardware)
const FEATURE_HELP = {
  relay_1: "Schaltet den angeschlossenen Verbraucher, in HA als Schalter. Das Thermostat kann ein Relais belegen.",
  relay_2: "Schaltet den angeschlossenen Verbraucher, in HA als Schalter. Das Thermostat kann ein Relais belegen.",
  input_1: "Meldet Taster oder Schalter an der SW-Klemme als Sensor „Eingang 1“ und als Ereignis. Schaltet kein Relais von selbst: dafür unter Gesten und Tasten den Eingang belegen (z. B. Relais 1 umschalten).",
  buttons: "Tasten am Rahmen. Melden ihr Ereignis an HA, belegen: Gesten und Tasten.",
  lux: "Für die automatische Helligkeit (Bildschirm › Helligkeit)",
  proximity: "Weckt bei Annäherung (Bildschirm › Aufwecken)",
  temperature: "Raumtemperatur, auch als Sensor für das Thermostat",
  humidity: "Luftfeuchte im Raum",
  camera: "Die Frontkamera erkennt Bewegung direkt auf dem Display. Keine Bilder werden gespeichert oder gesendet, HA bekommt nur Bewegung ja/nein. Weckt wie Annäherung. Experimentell.",
};
// ab 0.60.0: Einstellungen der Display-Entitäten nach Schlüssel: [Bezeichnung, Hilfetext (Info-Symbol)].
// Welche Karte sie zeigt, legt _area* fest (Bereichs-Reiter).
const ROWS = {
  dashboard: ["Dashboard", "Dashboard, das das Display zeigt"],
  sub_back: ["Zurück-Knopf auf Unterseiten", "Vorgabe für den runden Zurück-Knopf oben links auf Unterseiten und vorübergehend gezeigten Dashboards, wenn die Titelleiste aus ist. Unter „Je Unterseite“ abweichend ein- oder ausschalten, etwa wenn eine Seite eigene Zurück-Knöpfe hat. Zurück per Geste oder Taste bleibt."],
  animations: ["Animationen", "Bewegte card_mod-Effekte (z. B. Pulsieren, Blinken, Leuchten) und animierte GIF-Bilder. Im Bildschirmschoner und bei Bildschirm aus immer still."],
  touch_sound: ["Tippton", "Kurzer Klick beim Tippen auf Tasten und Karten. Ersetzt die Haptik (Vibration) von Karten, da Displays keinen Vibrationsmotor haben."],
  home_on_wake: ["Nach dem Aufwachen", "War der Bildschirm länger als 10 s aus, zeigt er nach dem Aufwachen diese Dashboard-Seite"],
  theme: ["Theme"],
  theme_mode: ["Hell/Dunkel", "Hell, Dunkel oder Automatisch (nach Sonnenstand oder Uhrzeit). Nur bei Themes mit Hell- und Dunkel-Variante."],
  header: ["Titelleiste"],
  zoom: ["Zoom", "Vergrößerung der Anzeige"],
  screen: ["Bildschirm", "An, solange etwas zu sehen ist (Dashboard oder Bildschirmschoner). Aus = Bildschirm aus, An = Dashboard. Als Entität: Licht „Bildschirm“ mit Helligkeit, für Automationen."],
  auto_off: ["Bildschirm automatisch aus", "Schaltet den Bildschirm nach „Aus nach“ ohne Berührung aus. Mit Bildschirmschoner zählt die Zeit ab Beginn des Schoners. Aus: nur per Automation."],
  screen_saver_delay: ["Aus nach", "Wartezeit bis zum Ausschalten; mit Bildschirmschoner gezählt ab dessen Beginn"],
  wake_on_touch: ["Berührung", "Berührung schaltet den dunklen Bildschirm ein. Ein Tippen löst dabei nichts aus, Wischen wirkt sofort."],
  proximity_action: ["Annäherung", "Schoner: dunkler Bildschirm zeigt den Schoner, ein laufender Schoner bleibt. Dashboard: beendet auch den Schoner. Wartezeiten beginnen neu."],
  notification_action: ["Mitteilung", "Wie Annäherung. Wichtige Mitteilungen wecken immer ins Dashboard, unwichtige nie."],
  auto_brightness: ["Automatische Helligkeit", "Helligkeit nach dem Lichtsensor zwischen „Minimal bis“ und „Voll ab“"],
  lux_dark: ["Minimal bis", "Lichtwert für die minimale Helligkeit"],
  lux_bright: ["Voll ab", "Lichtwert für volle Helligkeit"],
  temp_offset: ["Temperaturkorrektur", "Wird am Display auf den eingebauten Temperatursensor addiert, z. B. −3,5 °C, wenn das Display durch die eigene Wärme zu warm misst. Gilt für den Sensor in HA, die Anzeige am Display und ein Thermostat mit dem Display-Sensor, auch ohne HA. Braucht App 3.3.2b7."],
  app_update: ["Softwareupdate"],
  update_channel: ["Update-Kanal", "Gilt für die App auf diesem Display. Stabil: nur freigegebene Versionen. Beta: auch Vorabversionen. Betas der Integration: in HACS „Beta-Versionen anzeigen“."],
  restart_app: ["App neu starten", "Zweimal antippen (Sicherheitsabfrage)"],
  reboot: ["Display neu starten", "Zweimal antippen (Sicherheitsabfrage)"],
  android_settings: ["Android-Einstellungen", "Öffnet die Android-Einstellungen auf dem Display (WLAN, Ton, Datum …)"],
  problems: ["Befunde", "Offene Befunde des Dashboards (Details unter Reparaturen)"],
  reset_ignored: ["Ignorierte Befunde zurücksetzen", "Als ignoriert markierte Befunde werden wieder gemeldet"],
  bt_proxy: ["Bluetooth-Proxy", "Display meldet sich als ESPHome-Gerät und leitet Bluetooth-Pakete an HA weiter (passiv). Danach in HA unter Einstellungen → Geräte & Dienste → Entdeckt „ESPHome“ hinzufügen."],
  adb: ["adb (Netzwerk)", "Fernwartung. Installation und Update schalten es kurz selbst ein."],
};
// ab 0.60.0: Bereiche als zweite Reiterzeile (URL-Anker #<bereich>, zuletzt gewählter je Browser gemerkt)
// ab 0.64.0: Bildschirm und Schoner in einem Reiter (Schoner-Karten rechts)
// ab 3.1.0: Liste + Detail statt Reiterzeile; 12 Bereiche in Gruppen (AREA_GROUPS), Symbol je Bereich (AREA_ICON)
// ab 3.3.0a5: Standardnamen von „Kein Benutzer“ (modes.GUEST_NAMES)
const GUEST_DEFAULTS = ["Kein Benutzer", "No user", "Aucun utilisateur", "Ningún usuario", "Nessun utente", "Geen gebruiker", "Brak użytkownika", "Žiadny používateľ"];
const AREAS = [["overview", "Übersicht"], ["dash", "Dashboard und Aussehen"], ["screen", "Bildschirm"], ["saver", "Bildschirmschoner"], ["modes", "Benutzer und Modi"],
  ["timer", "Timer"], ["badges", "Live-Aktivitäten und Badges"], ["voice", "Sprachassistent"], ["gestures", "Gesten und Tasten"], ["thermostat", "Thermostat"],
  ["hardware", "Hardware und Anwesenheit"], ["battery", "Akku"], ["system", "System"]];
const AREA_GROUPS = [["", ["overview"]], ["Anzeige", ["dash", "screen", "saver"]], ["Funktionen", ["modes", "timer", "badges", "voice", "gestures", "thermostat"]],
  ["Gerät", ["hardware", "battery", "system"]]];
const AREA_ICON = { overview: ["mdi:home-variant-outline", "var(--blue-grey-color, #607d8b)"], dash: ["mdi:view-dashboard-outline", "var(--indigo-color, #3f51b5)"],
  screen: ["mdi:monitor", "var(--blue-color, #2196f3)"], saver: ["mdi:image-filter-hdr", "var(--purple-color, #9c27b0)"], modes: ["mdi:tune-variant", "var(--deep-purple-color, #673ab7)"],
  timer: ["mdi:timer-outline", "var(--amber-color, #ffc107)"], badges: ["mdi:bell-badge-outline", "var(--deep-orange-color, #ff5722)"], voice: ["mdi:microphone-outline", "var(--pink-color, #e91e63)"],
  gestures: ["mdi:gesture-tap", "var(--green-color, #4caf50)"], thermostat: ["mdi:thermostat", "var(--orange-color, #ff9800)"],
  hardware: ["mdi:chip", "var(--teal-color, #009688)"], presence: ["mdi:motion-sensor", "var(--cyan-color, #00bcd4)"],
  battery: ["mdi:battery-charging-70", "var(--light-green-color, #8bc34a)"], system: ["mdi:cog-outline", "var(--grey-color, #9e9e9e)"] };
// Karten mit Hilfe-Chip (öffnet den Wiki-Abschnitt)
// ab 0.61.0: Kartenmenü ⋮ (Standard / Übernehmen); Titel → Karte im Backend (cards.py)
// ab 3.1.5b1: Fotos, Infos und Anordnung sind seit 3.1.0 Unterseiten ohne eigenes Menü → das Schoner-Menü übernimmt sie mit
const CARD_MENU = { "Ohne Berührung": "timing", "Aufwecken und wach halten": "wake", "Helligkeit": "light",
  // ab 3.2.9: Schoner in vier eigenen Karten (je Karte ihr Teil)
  "Bildschirmschoner": "saver", "Dashboard-Seite": "saver", "Tippen und Wischen im Schoner": "saver", "Inhalte": ["infos", "layout"], "Fotos": "photos", "Dashboard": "dash", "Aussehen": "look", "Pop-ups": "popup", "Bedienung": "touch", "Webinhalte": "web",
  "Infos und Wiedergabe": "infos", "Live-Badges": "badges", "Live-Aktivitäten": "badges", "Timer": "timer", "Sprachassistent": "voice", "Anordnung": "layout", "Gesten": "gestures", "Gesten und Tasten": "gestures" };
const HELP_CARDS = new Set(Object.keys(WIKI_PAGES));
const AREA_HELP = {
  overview: "Update, Display jetzt ein/aus, Neustarts, Dashboard und Theme, Kurzfassung aller Bereiche",
  screen: "Ohne Berührung (Schoner, Bildschirm aus), Aufwecken und wach halten, Helligkeit",
  thermostat: "Regelung auf dem Display: Relais, Sensor, Temperaturen, Zeitplan",
  features: "Live-Badges, Sprachassistent, Akkuautomatik, Gesten und Tasten, Hardware (Relais, Sensoren, Kamera, Bluetooth-Proxy)",
  system: "Updates, Anwesenheit, Diagnose, Fernwartung, Deinstallieren",
};
// ab 0.61.0 (HP-108): Gesten-Builder – Grundgesten (wie App-Token ohne Fingerzahl) und Aktionen
const G_BASE = [["tap", "Tippen"], ["long", "Lang drücken"], ["left", "Wischen ←"], ["right", "Wischen →"], ["up", "Wischen ↑"], ["down", "Wischen ↓"],
  ["fromleft", "Vom linken Rand"], ["fromright", "Vom rechten Rand"], ["fromtop", "Vom oberen Rand"], ["frombottom", "Vom unteren Rand"]];
const G_ACTIONS = [["ha", "Nur Ereignis an HA (Automation)"], ["entity", "Entität öffnen"], ["toggle", "Entität umschalten"], ["script", "Skript ausführen"],
  ["view", "Ansicht öffnen"], ["dashboard", "Dashboard öffnen"],
  ["saver", "App: Bildschirmschoner"], ["screen", "App: Bildschirm an/aus"], ["screen_off", "App: Bildschirm aus"], ["mode", "App: Modus wählen"], ["person", "App: Benutzer wechseln"], ["timer", "App: Timer starten"], ["home", "App: Startansicht"], ["settings", "App: Einstellungen öffnen"], ["local", "App: Lokale Steuerung öffnen"],
  ["reconnect", "App: Neu verbinden"], ["restart", "App: Neu starten"], ["reboot", "Display: Neu starten"],
  // ab 3.2.9a12: nur im Bildschirmschoner (Gesten mit „Gilt im: Schoner“)
  ["saver_next", "Nächstes Foto"], ["saver_prev", "Voriges Foto"], ["saver_pause", "Diashow anhalten/fortsetzen"], ["saver_close", "Zum Dashboard"]];
const SAVER_ONLY = ["saver_next", "saver_prev", "saver_pause", "saver_close"];
// ab 1.3.0: Hardware-Tasten (Druckarten wie Ereignis „Taste“) und umschaltbare Bereiche für „Entität umschalten“
const K_PRESS = [["short", "Kurz"], ["double", "Doppelt"], ["triple", "Dreifach"], ["long", "Lang"]];
const TOGGLE_DOMAINS = ["light", "switch", "fan", "input_boolean", "cover", "media_player", "automation", "siren", "humidifier", "lock", "climate", "valve", "group"];
const DIAGNOSE = [["connected", "Verbunden"], ["ram", "RAM"], ["app_ram", "App-Speicher"], ["app_cpu", "App-CPU"], ["loadavg", "Systemlast"]];
const LABEL = Object.fromEntries(Object.entries(ROWS).map(([k, [l]]) => [k, l]));
const AUTO_SOURCES = [["sun", "Sonnenstand"], ["times", "Uhrzeit"]];
const MODE_LABEL = { auto: "Automatisch", light: "Hell", dark: "Dunkel" };
const CHANNEL_LABEL = { stable: "Stabil", beta: "Beta" };
const PROX_LABEL = { none: "Nichts", saver: "Schoner", on: "Dashboard" };
// ab 3.1.0: Modi – modusfähige Einstellungen (Schlüssel wie modes.CATALOG) und ihre Gruppen
// ab 3.2.9a17: Gruppen = Bereiche der Konfigseite (gleiche Namen)
const MODE_GROUPS = { dash: "Dashboard und Aussehen", screen: "Bildschirm", saver: "Bildschirmschoner", timer: "Timer", badges: "Live-Aktivitäten und Badges",
  voice: "Sprachassistent", thermostat: "Thermostat", system: "System" };
const MODE_KEYS = { brightness: "Helligkeit", auto_brightness: "Automatische Helligkeit", auto_off: "Bildschirm automatisch aus", screen_saver_delay: "Aus nach",
  wake_on_touch: "Berührung", proximity_action: "Annäherung", home_on_wake: "Nach dem Aufwachen", saver_enabled: "Bildschirmschoner", saver_content: "Schoner-Hintergrund",
  saver_after: "Schoner nach", saver_dim: "Helligkeit im Schoner", saver_photo_interval: "Bildwechsel", saver_weather_fx: "Bewegtes Wetter",
  notification_action: "Mitteilung", notify_mute: "Mitteilungen stumm", live_badges: "Live-Aktivitäten", live_saver: "Live-Badges im Schoner",
  touch_sound: "Tippton", sub_back: "Zurück-Knopf auf Unterseiten", voice_pause: "Sprache pausiert", voice_wake_word: "Aktivwort", voice_sound: "Ton beim Aktivwort", voice_think_tone: "Ton nach dem Sprechen", voice_timer_sound: "Klingelton", voice_timer_ring_at: "Klingelt auf", voice_timer_ring: "Klingeldauer", voice_speaker_ring_volume: "Klingellautstärke",
  theme_mode: "Hell/Dunkel", theme: "Theme", header: "Titelleiste", dashboard: "Dashboard", presence_absent: "Wenn niemand da ist", presence_present: "Solange jemand da ist",
  zoom: "Zoom", tap_assist: "Tippfläche vergrößern", saver_photo_source: "Fotoquelle", saver_view: "Dashboard-Seite", saver_clock: "Uhr", saver_media: "Wiedergabe",
  timer_end: "Meldung am Display", timer_edge: "Leuchtrand", timer_presence: "Nur klingeln, wenn jemand da ist", live_mode: "Zeigen als", live_presence: "Nur zeigen, wenn jemand da ist",
  voice_wake_word_2: "Zweites Aktivwort", voice_sensitivity: "Empfindlichkeit", voice_tone: "Ton", voice_tone_volume: "Lautstärke", voice_visual: "Optischer Hinweis",
  speaker_voice: "Sprachantworten und Ansagen", thermo_preset: "Betrieb", thermo_comfort: "Komfort", settings_access: "Einstellungen am Display",
  voice_pipeline: "Assistent", agenda_calendars: "Kalender im Schoner", agenda_todos: "To-do-Listen im Schoner" };
const MODE_OPT = { clock: "Schwarz", photos: "Fotos", dashboard: "Dashboard-Seite", off: "Aus", none: "Nichts", saver: "Schoner", on: "Dashboard",
  schedule: "Zeitplan", comfort: "Komfort", eco: "Eco", away: "Abwesend", bar: "Leiste", badge: "Badge", never: "Nie", foreign: "Fremde", own: "Eigene", all: "Alle",
  display: "Display", speaker: "Lautsprecher", both: "Beide" };
const MODE_COLORS = ["#7e57c2", "#5e35b1", "#1e88e5", "#00897b", "#43a047", "#fb8c00", "#e53935", "#757575"];
const PRESET_COLOR = { comfort: "var(--state-climate-heat-color, #ff8100)", eco: "var(--state-climate-auto-color, #008000)", sleep: "var(--state-climate-cool-color, #2b9af9)" };

const css = `
.mpicks{display:flex;flex-wrap:wrap;gap:6px;padding:0 0 10px}.mpick{display:inline-flex;align-items:center;gap:6px;border:1px solid var(--divider-color);border-radius:16px;padding:5px 12px;background:none;color:inherit;font:inherit;cursor:pointer}
.mpick i{width:10px;height:10px;border-radius:50%;background:var(--mc,#757575)}.mpick.on{border-color:var(--mc,#757575);background:color-mix(in srgb,var(--mc,#757575) 22%,transparent)}
.mgh{display:flex;align-items:center;width:100%;gap:10px;padding:10px 4px;border:0;border-top:1px solid var(--divider-color);background:none;color:inherit;font:inherit;text-align:left;cursor:pointer}
.mgh .mgt{flex:1;display:flex;flex-direction:column}.mgh small{color:var(--secondary-text-color);font-size:12px}.mgh .car{color:var(--secondary-text-color)}
input.mck{width:18px;height:18px;margin:0 10px 0 0;flex:none;accent-color:var(--primary-color)}
.row.mrow0{display:flex;align-items:center;cursor:pointer;padding:8px 4px}
  .waitbg { position: fixed; inset: 0; z-index: 20; background: rgba(0, 0, 0, .32); display: flex; align-items: center; justify-content: center; }
  .waitbox { background: var(--ha-card-background, var(--card-background-color, #fff)); color: var(--primary-text-color); border-radius: 16px;
             min-width: 240px; max-width: 360px; padding: 24px; display: flex; flex-direction: column; align-items: center; gap: 12px;
             box-shadow: 0 8px 24px rgba(0, 0, 0, .3); text-align: center; }
  .waitbox .wt { font-size: 16px; font-weight: 500; }
  .waitbox .ws { font-size: 13px; color: var(--secondary-text-color); }
  .spin { width: 36px; height: 36px; border-radius: 50%; border: 4px solid rgba(127, 127, 127, .25); border-top-color: var(--primary-color);
          animation: hp-spin .9s linear infinite; }
  @keyframes hp-spin { to { transform: rotate(360deg); } }
  .okmark, .errmark { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 22px;
                      color: #fff; background: var(--success-color, #43a047); }
  .errmark { background: var(--error-color, #db4437); }
  :host { display: block; background: var(--primary-background-color); color: var(--primary-text-color);
          min-height: 100vh; font-family: var(--ha-font-family-body, var(--paper-font-body1_-_font-family, Roboto, sans-serif)); }
  .header { position: sticky; top: 0; z-index: 4; background: var(--app-header-background-color, var(--primary-color));
            color: var(--app-header-text-color, var(--text-primary-color, #fff)); border-bottom: var(--app-header-border-bottom, none); }
  .toolbar { display: flex; align-items: center; height: var(--header-height, 56px); padding: 0 12px; gap: 4px; }
  .toolbar .title { font-size: var(--ha-font-size-xl, 20px); font-weight: 400; margin-left: 12px; white-space: nowrap; }
  .toolbar .spacer { margin-left: auto; }
  .language { margin-left: auto; display: flex; align-items: center; gap: 8px; font-size: 14px; }
  .language select { max-width: 180px; color: var(--primary-text-color); }
  @media (max-width: 600px) { .language > span { display: none; } .language select { max-width: 112px; } }
  .help { margin-left: 0; flex: none; display: inline-flex; align-items: center; justify-content: center; width: 48px; height: 48px;
          border-radius: 50%; color: inherit; text-decoration: none; font-size: 22px; }
  .help:hover, .help:focus-visible { background: rgba(127, 127, 127, 0.2); }
  .menu { background: none; border: 0; color: inherit; font-size: 22px; width: 48px; height: 48px; border-radius: 50%; cursor: pointer; }
  .tabs { display: flex; align-self: stretch; margin-left: 24px; overflow-x: auto; scrollbar-width: none; }
  .tab { display: flex; align-items: center; padding: 0 16px; cursor: pointer; font-size: 14px; font-weight: 500; white-space: nowrap;
         opacity: .7; border-bottom: 2px solid transparent; user-select: none; -webkit-user-select: none; -webkit-touch-callout: none; }
  .tab.on { opacity: 1; border-bottom-color: var(--app-header-selection-bar-color, var(--app-header-text-color, #fff)); }
  .tab.drag { opacity: 1; background: rgba(255, 255, 255, .15); cursor: grabbing; }
  .tab .off { font-weight: 400; opacity: .8; margin-left: 4px; }
  /* ab 3.1.1b4: Display-Reiter in der Kopfzeile (Desktop/Tablet), was nicht passt, kommt von rechts in die Auswahl „Weitere“ */
  .toolbar .tabs.devtabs { flex: 1 1 0; min-width: 0; margin-left: 16px; overflow: hidden; }
  .devtabs .tab { flex: none; } .devtabs .tab[hidden] { display: none; } .tab .dot { margin-right: 8px; }
  .tab.more { position: relative; padding-right: 28px; }
  .tab.more select { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; border: 0; padding: 0; }
  .tab.more .car { position: absolute; right: 10px; }
  .tab.more .n { max-width: 180px; overflow: hidden; text-overflow: ellipsis; }
  .toolbar .devtabs ~ .hsearch { flex: 0 1 280px; min-width: 180px; margin-left: 8px; }
  .wrap { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; padding: 12px 16px 96px; max-width: 1400px; margin: 0 auto; box-sizing: border-box; }
  .col { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
  @media (max-width: 870px) { .wrap { grid-template-columns: minmax(0, 1fr); } .tabs { margin-left: 8px; } }
  /* ab 3.1.0: Liste + Detail. Breit: Bereichsliste links, Bereich rechts. Schmal (HP-147): eine Ebene je Bildschirm. */
  .shell { display: grid; grid-template-columns: 300px minmax(0, 1fr); align-items: start; max-width: 1700px; margin: 0 auto; }
  .side { position: sticky; top: var(--header-height, 56px); max-height: calc(100vh - var(--header-height, 56px)); overflow-y: auto; padding: 8px; box-sizing: border-box; }
  .main { min-width: 0; }
  .main.one .wrap { grid-template-columns: minmax(0, 1fr); max-width: 760px; margin: 0 auto; }
  .navg { font-size: 12px; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; color: var(--secondary-text-color); padding: 14px 12px 6px; }
  .navi { display: flex; align-items: center; gap: 12px; width: 100%; min-height: 56px; padding: 8px 12px; border: 0; border-radius: var(--ha-card-border-radius, 12px);
          background: none; color: inherit; font: inherit; text-align: left; cursor: pointer; box-sizing: border-box; }
  .navi:hover, .navi:focus-visible { background: color-mix(in srgb, var(--primary-color) 8%, transparent); outline: none; }
  .navi.on { background: color-mix(in srgb, var(--primary-color) 14%, transparent); }
  .navi.on .gn { color: var(--primary-color); }
  .navi .gi { width: 36px; height: 36px; flex: none; border-radius: 50%; display: flex; align-items: center; justify-content: center;
              color: var(--gc, var(--primary-color)); background: color-mix(in srgb, var(--gc, var(--primary-color)) 20%, transparent); --mdc-icon-size: 20px; }
  .navi .gt { display: flex; flex-direction: column; min-width: 0; flex: 1; }
  .navi .gn { font-size: 14px; font-weight: 500; }
  .navi .gs { font-size: 12px; color: var(--secondary-text-color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .navi .nb.nml { background: color-mix(in srgb, var(--mc, #8a63c9) 30%, transparent); }
  .navi .nb.nlk { background: none; opacity: .55; padding: 0 4px; }
  .navi .nb { flex: none; font-size: 12px; font-weight: 500; padding: 1px 8px; border-radius: 10px; color: var(--primary-text-color);
              background: color-mix(in srgb, var(--warning-color, #ffa600) 30%, transparent); }
  .navi .car { display: none; flex: none; color: var(--secondary-text-color); font-size: 20px; }
  .pagehead { display: flex; align-items: center; gap: 8px; min-height: 48px; max-width: 760px; margin: 0 auto; box-sizing: border-box; padding: 16px 16px 0; font-size: 22px; }
  .pagehead .back { display: none; margin-left: -12px; }
  .pagehead.deep .back { display: block; }
  .pagehead .back { background: none; border: 0; color: inherit; width: 48px; height: 48px; border-radius: 50%; font-size: 22px; cursor: pointer; }
  .devsel { display: none; min-width: 0; margin-left: 8px; }
  .devsel select { max-width: 100%; color: var(--primary-text-color); }
  .lockwhy { flex: 1 1 100%; display: flex; align-items: center; gap: 8px; font-size: 13px; padding: 6px 6px 6px 10px; border-radius: 8px; cursor: default;
             background: color-mix(in srgb, var(--warning-color, #ffa600) 16%, transparent); color: var(--primary-text-color); }
  .lockwhy > span { flex: 1; min-width: 0; }
  .lockwhy.solo { margin: 8px 0; }
  .lockwhy.info { background: color-mix(in srgb, var(--primary-color) 12%, transparent); }
  /* ab 3.1.0b2: Unterseiten statt Kacheln, Suche über der Bereichsliste */
  .sublist { margin: 12px -12px 0; }
  .sublist .navi { border-radius: 8px; }
  .sublist .navi .car { display: block; }
  .sublist .navi:disabled { cursor: default; color: inherit; } .sublist .navi:disabled:hover { background: none; }
  .crumb { display: inline-flex; align-items: center; gap: 8px; min-width: 0; flex-wrap: wrap; }
  .crumb button { background: none; border: 0; padding: 4px 0; font: inherit; color: var(--secondary-text-color); cursor: pointer; }
  .crumb button:hover, .crumb button:focus-visible { color: var(--primary-color); outline: none; }
  .crumb .sep { color: var(--secondary-text-color); }
  .searchbox { padding: 4px 4px 8px; }
  .searchbox input.search { width: 100%; box-sizing: border-box; height: 44px; padding: 0 14px; border-radius: 22px; border: 1px solid var(--divider-color); background: var(--ha-card-background, var(--card-background-color, #fff));
            color: var(--primary-text-color); font: inherit; outline: none; }
  .searchbox input.search:focus { border-color: var(--primary-color); }
  .nores { padding: 16px 12px; }
  @keyframes hpHit { 0%, 60% { background: color-mix(in srgb, var(--primary-color) 22%, transparent); } 100% { background: transparent; } }
  .row.hit { animation: hpHit 2.4s ease-out; border-radius: 8px; }
  @media (prefers-reduced-motion: reduce) { .row.hit { animation: none; outline: 2px solid var(--primary-color); } }
  .lockwhy > button { background: none; border: 0; color: var(--primary-color); font: inherit; font-weight: 500; cursor: pointer; padding: 6px 10px; border-radius: 6px; white-space: nowrap; }
  @media (max-width: 870px) {
    .shell { grid-template-columns: minmax(0, 1fr); }
    .shell.v-nav .main, .shell.v-page .side { display: none; }
    .side { position: static; max-height: none; }
    .side .navi { background: var(--ha-card-background, var(--card-background-color, #fff)); margin-bottom: 2px; border-radius: 4px; }
    .side .navi.on { background: var(--ha-card-background, var(--card-background-color, #fff)); } .navi.on .gn { color: inherit; }
    .side .navi.first { border-top-left-radius: 12px; border-top-right-radius: 12px; } .side .navi.last { border-bottom-left-radius: 12px; border-bottom-right-radius: 12px; }
    .navi .car { display: block; }
    .pagehead { padding: 4px 12px 0; flex-wrap: wrap; row-gap: 0; } .pagehead .back { display: block; }
    .pagehead .phd > .ct, .pagehead .phd > .ctt, .pagehead .ptitle { min-width: 0; overflow-wrap: anywhere; }
    .main.one .wrap { max-width: none; padding: 8px 12px 96px; }
    .toolbar .title, .toolbar .hsearch { display: none; } .toolbar .devpill { margin-left: 4px; }
    .toolbar .help { margin-left: auto; } .toolbar .hmode:not(:empty) { margin-left: auto; } .toolbar .hmode:not(:empty) + .help { margin-left: 0; }
    .row { min-height: 56px; }
  }
  ha-card, .card { display: block; }
  .card { background: var(--ha-card-background, var(--card-background-color, #fff)); border-radius: var(--ha-card-border-radius, 12px);
          box-shadow: var(--ha-card-box-shadow, none); border: var(--ha-card-border-width, 1px) solid var(--ha-card-border-color, var(--divider-color, #e0e0e0)); }
  /* ab 3.1.0b3: Abschnittsüberschrift klein und in Akzentfarbe, Zeilen mit Trennlinie (wie im Entwurf) */
  .card-header { font-size: 13px; font-weight: 500; color: var(--primary-color); letter-spacing: .02em; line-height: 20px; min-height: 20px; padding: 14px 16px 2px; }
  .card-content > .row:not(.sub) + .row:not(.sub), .card-content > .row.sub + .row:not(.sub) { border-top: 1px solid var(--divider-color); }
  .card-content > .row { padding: 2px 0; }
  .stat { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 1px; margin: 4px -16px 0; background: var(--divider-color); border-top: 1px solid var(--divider-color); border-bottom: 1px solid var(--divider-color); }
  .stat .cell { background: var(--ha-card-background, var(--card-background-color, #fff)); padding: 10px 16px; border: 0; text-align: left; font: inherit; color: inherit; min-width: 0; }
  .stat button.cell { cursor: pointer; } .stat button.cell:hover, .stat button.cell:focus-visible { background: color-mix(in srgb, var(--primary-color) 8%, var(--ha-card-background, var(--card-background-color, #fff))); outline: none; }
  .stat small { display: block; font-size: 12px; color: var(--secondary-text-color); } .stat strong { font-weight: 500; font-size: 15px; overflow-wrap: anywhere; }
  .stat .cell.bad strong { color: var(--error-color, #db4437); }
  .devpill { display: flex; align-items: center; gap: 8px; min-width: 0; height: 36px; margin-left: 16px; padding: 0 10px 0 12px; border: 0; border-radius: 18px; font: inherit; font-size: 14px; font-weight: 500;
             color: inherit; background: color-mix(in srgb, currentColor 14%, transparent); cursor: pointer; }
  .devpill:hover, .devpill:focus-visible { background: color-mix(in srgb, currentColor 22%, transparent); outline: none; }
  .devpill .n { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .dot { width: 9px; height: 9px; flex: none; border-radius: 50%; background: var(--success-color, #43a047); } .dot.off { background: var(--error-color, #db4437); }
  .toolbar .hsearch { flex: 0 1 320px; min-width: 0; margin-left: auto; } .toolbar .hsearch .searchbox { padding: 0; } .toolbar .hsearch input.search { height: 40px; }
  .picklist { display: flex; flex-direction: column; gap: 2px; }
  .pick { display: flex; align-items: center; gap: 4px; border-radius: 10px; } .pick.on { background: color-mix(in srgb, var(--primary-color) 14%, transparent); }
  .pick .pmain { flex: 1; min-width: 0; display: flex; align-items: center; gap: 12px; min-height: 52px; padding: 6px 10px; border: 0; border-radius: 10px; background: none; color: inherit; font: inherit; text-align: left; cursor: pointer; }
  .pick .pmain:hover, .pick .pmain:focus-visible { background: color-mix(in srgb, var(--primary-color) 8%, transparent); outline: none; }
  .pick .gt { display: flex; flex-direction: column; min-width: 0; } .pick .gn { font-weight: 500; } .pick .gs { font-size: 12px; color: var(--secondary-text-color); }
  .pick .pmove { width: 40px; height: 40px; flex: none; border: 0; border-radius: 50%; background: none; color: var(--secondary-text-color); font-size: 18px; cursor: pointer; }
  .pick .pmove:disabled { opacity: .3; cursor: default; }
  .card-sub { color: var(--secondary-text-color); font-size: 13px; padding: 2px 16px 0; }
  .row.widectl { --ctl: 300px; }
  /* ab 3.1.0b4: Bedienelemente bündig – Zeilen ohne Entitäts-Symbol halten dessen Platz frei, wenn die Karte welche hat */
  .wrap.ents .card-content:has(> .row > .eye) > .row:not(:has(> .eye)):not(:has(> .lockwhy:only-child)) { padding-right: 44px; }
  .nohead > .card-content { padding-top: 12px; }
  .pagehead .card-header.phd { display: contents; font-size: inherit; color: inherit; letter-spacing: normal; }
  .pagehead .phd > .ct, .pagehead .phd > .ctt, .pagehead .phd { line-height: 28px; }
  .offnote { padding: 14px 16px; border: 1px dashed var(--divider-color); border-radius: var(--ha-card-border-radius, 12px); color: var(--secondary-text-color); font-size: 14px; }
  .card-content { padding: 8px 16px 16px; }
  h3 { margin: 16px 0 4px; font-size: 16px; font-weight: 500; }
  .row { display: flex; align-items: center; gap: 12px; min-height: 48px; flex-wrap: wrap; }
  .row > label { flex: 1 1 200px; font-size: 14px; line-height: 20px; }
  .row > label .sec { display: block; color: var(--secondary-text-color); font-size: 12px; }
  .muted { color: var(--secondary-text-color); font-size: 14px; line-height: 20px; }
  .state { display: flex; gap: 8px; flex-wrap: wrap; padding: 4px 0 8px; }
  .tbig { display: flex; align-items: baseline; gap: 14px; flex-wrap: wrap; padding: 4px 0 10px; }
  .tbig b { font-size: 30px; font-weight: 400; } .tbig span { color: var(--secondary-text-color); }
  .tdot { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 8px; vertical-align: -1px; }
  .chip { font-size: 13px; padding: 4px 10px; border-radius: 16px; background: var(--secondary-background-color); }
  select, input:not(.sw) { font: inherit; font-size: 14px; color: var(--primary-text-color); height: 40px; box-sizing: border-box;
    background: var(--mdc-text-field-fill-color, var(--secondary-background-color, #f5f5f5)); border: 0;
    border-bottom: 1px solid var(--mdc-text-field-idle-line-color, var(--secondary-text-color)); border-radius: 4px 4px 0 0; padding: 0 12px; outline: none; }
  select:focus, input:not(.sw):focus { border-bottom: 2px solid var(--primary-color); }
  select { max-width: 100%; }
  input[type=number] { width: 88px; } input[type=time] { width: 116px; } input[type=range] { padding: 0; background: none; border: 0; flex: 1 1 160px; accent-color: var(--primary-color); }
  input.sw { appearance: none; -webkit-appearance: none; width: 36px; height: 14px; border-radius: 7px; position: relative; cursor: pointer; margin: 0 6px;
             background: var(--switch-unchecked-track-color, #9e9e9e); opacity: .9; }
  input.sw::after { content: ""; position: absolute; top: -3px; left: -6px; width: 20px; height: 20px; border-radius: 50%;
             background: var(--switch-unchecked-button-color, #fafafa); box-shadow: 0 1px 3px rgba(0,0,0,.4); transition: left .15s; }
  input.sw:checked { background: var(--switch-checked-track-color, var(--primary-color)); opacity: .55; }
  input.sw:checked::after { left: 22px; background: var(--switch-checked-button-color, var(--primary-color)); }
  input.sw:disabled { opacity: .3; cursor: default; }
  .actions { display: flex; align-items: center; gap: 8px; border-top: 1px solid var(--divider-color); margin: 16px -16px -16px; padding: 8px 16px; }
  button.b { font: inherit; font-size: 14px; font-weight: 500; cursor: pointer; border: 0; border-radius: 20px; height: 40px; padding: 0 24px;
             background: var(--primary-color); color: var(--text-primary-color, #fff); }
  button.t { font: inherit; font-size: 14px; font-weight: 500; cursor: pointer; border: 0; border-radius: 20px; background: none; color: var(--primary-color); height: 36px; padding: 0 12px; }
  button.t:hover, button.b:hover { filter: brightness(1.1); }
  .day { display: grid; grid-template-columns: 32px 1fr; gap: 8px; align-items: start; margin: 8px 0; }
  .day strong { line-height: 14px; font-weight: 500; font-size: 14px; }
  .bar { position: relative; height: 14px; border-radius: 7px; overflow: hidden; }
  .bar div { position: absolute; top: 0; bottom: 0; }
  .blocks .row { min-height: 44px; }
  .legend { display: flex; gap: 16px; font-size: 13px; color: var(--secondary-text-color); padding: 4px 0; }
  .legend i { display: inline-block; width: 12px; height: 12px; border-radius: 3px; vertical-align: -1px; margin-right: 4px; }
  .err { color: var(--error-color, #db4437); font-size: 14px; }
  .warn { color: var(--warning-color, #ffa600); border-left: 3px solid var(--warning-color, #ffa600); padding: 4px 8px; margin: 6px 0; font-size: 14px; }
  .ok { color: var(--success-color, #43a047); font-size: 14px; }
  .guide { background: var(--secondary-background-color); border-radius: 8px; padding: 8px 12px; margin: 4px 0 8px; }
  details.multi { position: relative; min-width: 180px; max-width: 260px; }
  details.multi summary { cursor: pointer; padding: 6px 28px 6px 10px; border: 1px solid var(--divider-color); border-radius: 6px; list-style: none;
                          white-space: nowrap; overflow: hidden; text-overflow: ellipsis; position: relative; }
  details.multi summary::-webkit-details-marker { display: none; }
  details.multi summary::after { content: "▾"; position: absolute; right: 10px; top: 50%; transform: translateY(-50%); color: var(--secondary-text-color); }
  details.multi[open] summary::after { content: "▴"; }
  details.multi .list { position: static; margin-top: 4px; min-width: 100%; max-height: 280px; overflow: auto;
                        background: var(--ha-card-background, var(--card-background-color, #fff)); border: 1px solid var(--divider-color);
                        border-radius: 8px; box-shadow: 0 4px 16px rgba(0, 0, 0, .35); padding: 4px 0; }
  details.multi label { display: flex; align-items: center; gap: 8px; padding: 5px 12px; line-height: 1.3; cursor: pointer; white-space: nowrap; }
  details.multi label input { margin: 0; padding: 0; width: 16px; height: 16px; min-height: 0; flex: none; }
  details.multi label.allrow { border-bottom: 1px solid var(--divider-color); }
  .pick { margin: 0 0 8px; }
  .pick-item { display: flex; align-items: center; gap: 16px; padding: 8px 12px; cursor: pointer; border-radius: 8px; min-height: 48px; }
  .pick > .pick-item { background: var(--mdc-text-field-fill-color, var(--secondary-background-color)); border-radius: 4px 4px 0 0;
                       border-bottom: 1px solid var(--mdc-text-field-idle-line-color, var(--secondary-text-color)); }
  .pick-item.empty { color: var(--secondary-text-color); font-size: 14px; }
  .pick-list .pick-item:hover, .pick-list .pick-item.sel { background: var(--secondary-background-color); }
  .pick-icon { width: 24px; text-align: center; font-size: 20px; opacity: .8; }
  .pick-text { flex: 1; min-width: 0; font-size: 14px; line-height: 20px; }
  .pick-sec { color: var(--secondary-text-color); font-size: 12px; line-height: 16px; }
  .pick-id { color: var(--secondary-text-color); font-family: var(--ha-font-family-code, monospace); font-size: 11px; line-height: 16px; overflow-wrap: anywhere; }
  .pick-meta { text-align: right; font-size: 14px; white-space: nowrap; }
  .pick-bar { display: flex; gap: 8px; align-items: center; }
  .pick-bar input { flex: 1; }
  .pick-list { max-height: 320px; overflow-y: auto; margin-top: 4px; border: 1px solid var(--divider-color); border-radius: 8px; padding: 4px; }
  .pick-none { padding: 12px; }
  ol { margin: 4px 0 0; padding-left: 20px; } li { margin: 4px 0; }
  .badges { grid-column: 1 / -1; display: flex; flex-wrap: wrap; gap: 8px; margin: 4px 0; }
  .badge { display: flex; align-items: center; gap: 6px; height: 32px; padding: 0 12px; border-radius: 16px; font-size: 13px; box-sizing: border-box;
           background: var(--ha-card-background, var(--card-background-color, #fff)); box-shadow: var(--ha-card-box-shadow, none);
           border: 1px solid var(--ha-card-border-color, var(--divider-color, #e0e0e0)); }
  .badge .k { color: var(--secondary-text-color); font-size: 12px; }
  .badge.bad { color: var(--error-color, #db4437); }
  button.badge.link { cursor: pointer; font: inherit; font-size: 13px; color: var(--primary-color); border-color: var(--primary-color); margin-left: auto; }
  .badge.bad[title] { cursor: pointer; }
  /* ab 3.0.2b4: Leiste bleibt einzeilig; aufgefächerte Infos scrollen seitlich */
  .badges:has(.infowrap) { flex-wrap: nowrap; min-width: 0; }
  .badges:has(.infowrap) > * { flex: none; white-space: nowrap; }
  .badges > .infowrap { flex: 0 1 auto; min-width: 0; }
  @media (max-width: 870px) { .badges:has(.infowrap) { flex-wrap: wrap; } }
  .infowrap { display: flex; align-items: center; gap: 8px; }
  .infowrap .infos { display: flex; flex-wrap: nowrap; gap: 8px; max-width: 0; min-width: 0; overflow: hidden; opacity: 0; transition: max-width .3s ease, opacity .2s ease; scrollbar-width: none; }
  .infowrap .infos > * { flex: none; white-space: nowrap; }
  .infowrap.open .infos { max-width: 1200px; opacity: 1; overflow-x: auto; }
  @media (hover: hover) { .infowrap:hover .infos { max-width: 1200px; opacity: 1; overflow-x: auto; } .infowrap:hover .infotog .car { transform: rotate(180deg); } }
  button.badge.infotog { cursor: pointer; font: inherit; font-size: 13px; color: inherit; }
  .badge.infotog .car { transition: transform .2s ease; }
  .infowrap.open .infotog .car { transform: rotate(180deg); }
  .badge.infotog .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--error-color, #db4437); }
  /* ab 0.60.0b5 (HP-111): Overlay-Fenster, Grafiken, Wirkung, Auswahlknopf */
  button.help { background: none; border: 0; padding: 0; cursor: pointer; color: inherit; font: inherit; }
  .modalbg { position: fixed; inset: 0; z-index: 20; background: rgba(0,0,0,.6); backdrop-filter: blur(4px); -webkit-backdrop-filter: blur(4px); display: flex; align-items: center; justify-content: center; padding: 16px; box-sizing: border-box; }
  /* deckend auch bei durchscheinenden Themes: Theme-Farbe über festem Grund (hell/dunkel je HA-Modus) */
  .modal { --mbase: #fff; --msurf: var(--ha-dialog-surface-background, var(--mdc-theme-surface, var(--primary-background-color, #fff)));
           background-color: var(--mbase); background-image: linear-gradient(var(--msurf), var(--msurf)); color: var(--primary-text-color); border-radius: 12px;
           width: min(560px, 100%); max-height: calc(100vh - 32px); display: flex; flex-direction: column; box-shadow: 0 8px 32px rgba(0,0,0,.3); }
  .modal:focus { outline: none; } .modal.dark { --mbase: #1c1c1c; }
  .modal.wide { width: min(720px, 100%); }
  .modal-head { display: flex; align-items: center; gap: 8px; padding: 12px 8px 8px 20px; border-bottom: 1px solid var(--divider-color); }
  .modal-title { flex: 1; font-size: 18px; font-weight: 500; }
  .modal .x { background: none; border: 0; width: 40px; height: 40px; border-radius: 50%; cursor: pointer; font-size: 18px; color: var(--secondary-text-color); }
  .modal .x:hover { background: var(--secondary-background-color); }
  .modal-body { padding: 12px 20px 20px; overflow: auto; line-height: 1.5; }
  .modal-body p { margin: 0 0 10px; }
  .modal-body h3 { margin: 18px 0 6px; font-size: 17px; font-weight: 600; } .modal-body h4 { margin: 14px 0 4px; font-size: 15px; font-weight: 600; }
  .wiki-code { overflow-x: auto; margin: 6px 0 12px; padding: 8px 10px; border-radius: 8px; background: rgba(127,127,127,0.10); font-size: 12.5px; line-height: 1.45; }
  .gfx { margin: 8px 0 14px; } .gfx svg { width: 100%; height: auto; display: block; }
  .gfx text { font-family: inherit; }
  .tline { display: flex; align-items: center; margin: 18px 0 10px; }
  .tline .tl-st { padding: 6px 10px; border-radius: 8px; font-size: 12px; text-align: center; min-width: 0; flex: 0 1 auto; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; background: var(--secondary-background-color, #2a2a2a); }
  .tline .tl-st.dash { background: rgba(33,150,243,.18); } .tline .tl-st.saver { background: rgba(156,39,176,.2); }
  .tline .tl-ar { flex: 1; min-width: 24px; height: 2px; background: var(--divider-color, #444); position: relative; }
  @media (max-width: 480px) { .tline .tl-st { padding: 5px 6px; font-size: 11px; } }
  .tline .tl-ar b { position: absolute; top: -18px; left: 50%; transform: translateX(-50%); font-size: 11px; font-weight: 400; color: var(--secondary-text-color); white-space: nowrap; }
  .effect { margin: 4px 0 8px; padding: 8px 12px; border-left: 3px solid var(--info-color, var(--primary-color)); border-radius: 4px;
            background: color-mix(in srgb, var(--info-color, var(--primary-color)) 10%, transparent); font-size: 13px; line-height: 1.4; }
  .htab { width: 100%; border-collapse: collapse; margin: 6px 0 12px; font-size: 14px; }
  .wiki-call { border-left: 4px solid var(--primary-color); background: rgba(127,127,127,0.10); border-radius: 8px; padding: 8px 12px; margin: 8px 0 12px; }
  .wiki-call.warning, .wiki-call.caution { border-left-color: var(--warning-color, #ffa600); }
  .wiki-call.tip { border-left-color: var(--success-color, #43a047); }
  .wiki-slider { position: relative; margin: 8px 0 12px; }
  .wiki-slider .track { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; scroll-behavior: smooth; scrollbar-width: none; border-radius: 12px; background: rgba(127,127,127,0.10); }
  .wiki-slider .track::-webkit-scrollbar { display: none; }
  .wiki-slider figure { flex: 0 0 100%; margin: 0; scroll-snap-align: center; display: flex; flex-direction: column; align-items: center; gap: 6px; padding: 8px 0; }
  .wiki-gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; margin: 8px 0 14px; }
  .wiki-gallery figure { margin: 0; min-width: 0; }
  .wiki-gallery figure img { width: 100%; aspect-ratio: 16 / 10; object-fit: cover; display: block; border-radius: 8px; background: var(--secondary-background-color); }
  .wiki-gallery figcaption { font-size: 13px; margin-top: 4px; color: var(--secondary-text-color); }
  .wiki-slider figure img { max-width: 100%; max-height: 420px; object-fit: contain; border-radius: 8px; }
  .wiki-slider figcaption { font-size: 0.9em; color: var(--secondary-text-color); text-align: center; padding: 0 44px; }
  .wiki-slider .nav { position: absolute; top: 45%; transform: translateY(-50%); border: none; border-radius: 50%; width: 36px; height: 36px; cursor: pointer; background: var(--card-background-color); color: var(--primary-text-color); box-shadow: 0 1px 4px rgba(0,0,0,0.3); font-size: 20px; line-height: 36px; padding: 0; }
  .wiki-slider .nav.prev { left: 6px; } .wiki-slider .nav.next { right: 6px; }
  .wiki-slider .dots { display: flex; justify-content: center; gap: 6px; margin-top: 6px; }
  .wiki-slider .dots span { width: 8px; height: 8px; border-radius: 50%; background: var(--disabled-text-color, #999); cursor: pointer; }
  .wiki-slider .dots span.on { background: var(--primary-color); }
  .wiki-call > b { display: block; font-size: 13px; margin-bottom: 2px; }
  details.wiki-more-box { border: 1px solid var(--divider-color); border-radius: 10px; padding: 4px 12px; margin: 8px 0; }
  details.wiki-more-box > summary { cursor: pointer; font-weight: 500; padding: 6px 0; }
  .wiki-steps { counter-reset: st; list-style: none; padding-left: 0; }
  .wiki-steps > li { counter-increment: st; position: relative; padding: 4px 0 4px 36px; min-height: 28px; }
  .wiki-steps > li::before { content: counter(st); position: absolute; left: 0; top: 2px; width: 26px; height: 26px; border-radius: 50%;
    background: var(--primary-color); color: var(--text-primary-color, #fff); font-weight: 600; font-size: 14px; display: flex; align-items: center; justify-content: center; }
  .htab td { padding: 6px 8px; border-bottom: 1px solid var(--divider-color); vertical-align: top; } .htab td:first-child { font-weight: 500; min-width: 7em; }
  /* ab 3.1.4b9: Wiki-Links als Knöpfe, Linktabellen als Kachelliste, Handy = Vollbild */
  .modal-body a { color: var(--primary-color); text-decoration: none; font-weight: 500; }
  .modal-body a:hover { text-decoration: underline; }
  .modal-body a.wl { display: inline-block; padding: 0 8px; margin: 1px 0; border-radius: 12px; line-height: 1.6;
    background: color-mix(in srgb, var(--primary-color) 14%, transparent); }
  .modal-body a.wl:hover { text-decoration: none; background: color-mix(in srgb, var(--primary-color) 24%, transparent); }
  .modal-body a.ext::after { content: " ↗"; font-size: .85em; }
  .tscroll { overflow-x: auto; margin: 6px 0 12px; } .tscroll > .htab { margin: 0; }
  .wiki-nav { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 8px; margin: 8px 0 14px; }
  .wiki-nav .wn { display: flex; align-items: center; gap: 10px; padding: 10px 12px; border-radius: 12px; cursor: pointer; text-align: left; font: inherit; font-size: 14px;
    border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: var(--card-background-color, transparent); color: var(--primary-text-color); min-height: 52px; box-sizing: border-box; }
  .wiki-nav .wn:hover, .wiki-nav .wn:focus-visible { border-color: var(--primary-color); background: color-mix(in srgb, var(--primary-color) 8%, transparent); }
  .wiki-nav .wn .wt { flex: 1; min-width: 0; } .wiki-nav .wn .ws { display: block; font-size: 12px; font-weight: 500; color: var(--primary-color); margin-top: 2px; }
  .wiki-nav .wn .car { color: var(--secondary-text-color); font-size: 18px; }
  .wiki-nav .wn.multi { cursor: default; flex-direction: column; align-items: stretch; } .wiki-nav .wn.multi .chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
  .wiki-cases { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 8px; margin: 8px 0 14px; }
  .wiki-cases .wc { padding: 10px 12px; border-radius: 12px; border: 1px solid var(--divider-color, rgba(127,127,127,.3)); background: var(--card-background-color, transparent); }
  .wiki-cases .wca { font-weight: 500; } .wiki-cases .wcb { font-size: 13px; color: var(--secondary-text-color); margin-top: 4px; }
  .wiki-foot { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--divider-color, rgba(127,127,127,.3)); }
  .wiki-foot button.t, .wiki-foot a.t { border: 1px solid var(--divider-color, rgba(127,127,127,.3)); height: 36px; display: inline-flex; align-items: center; padding: 0 14px; border-radius: 18px; box-sizing: border-box; font-size: 14px; }
  .wiki-foot a.t:hover { text-decoration: none; filter: brightness(1.1); }
  @media (max-width: 600px) {
    .modalbg.wikibg { padding: 0; } .modalbg.wikibg .modal { width: 100%; height: 100%; max-height: 100dvh; border-radius: 0; }
    .modalbg.wikibg .modal-body { padding: 12px 16px calc(16px + env(safe-area-inset-bottom)); }
    .modalbg.wikibg .htab td:first-child { white-space: normal; }
    .wiki-nav { grid-template-columns: minmax(0, 1fr); }
    .wiki-foot > * { flex: 1 1 auto; justify-content: center; }
  }
  .selbtn { display: flex; align-items: center; gap: 6px; height: 40px; box-sizing: border-box; padding: 0 12px; border-radius: 6px; cursor: pointer; font: inherit;
            border: 1px solid var(--divider-color); background: var(--card-background-color, transparent); color: var(--primary-text-color); text-align: left; }
  .selbtn .sl { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .selbtn .car { color: var(--secondary-text-color); }
  .esearch { width: 100%; box-sizing: border-box; height: 40px; padding: 0 12px; margin-bottom: 8px; border: 1px solid var(--divider-color); border-radius: 6px;
             font: inherit; background: var(--secondary-background-color); color: inherit; }
  .modal-body > button.t { margin-bottom: 8px; }
  /* ab 0.61.0b9: Schoner-Fenster wie der HA-Karteneditor */
  .modal .row > label { flex: 1 1 0; min-width: 0; }
  .erow { display: flex; align-items: center; gap: 8px; margin: 0 0 8px; } .erow > ha-entity-picker, .erow > select { flex: 1; min-width: 0; } ha-selector.target { display: block; margin: 4px 0 10px; }
  .erow > .x { flex: 0 0 40px; } .erow > .x.mv { flex-basis: 32px; width: 32px; }
  button.x { background: none; border: 0; width: 40px; height: 40px; border-radius: 50%; cursor: pointer; font-size: 18px; color: var(--secondary-text-color); }
  button.x:hover { background: var(--secondary-background-color); } button.x:disabled { opacity: .3; cursor: default; background: none; } .row > button.x { flex: 0 0 40px; }
  /* ab 3.2.9: Fenster in flachen Abschnitten (Überschrift mit Symbol, Zeilen mit Trennlinien) statt Klappbereichen */
  .msec + .msec, .modal-body > .row + .msec, .modal-body > .grp + .msec { border-top: 1px solid var(--divider-color); margin-top: 8px; }
  .msec-h { display: flex; align-items: center; gap: 8px; margin: 14px 0 2px; font-size: 13px; font-weight: 600; color: var(--primary-color); }
  .msec-h ha-icon { --mdc-icon-size: 18px; }
  .msec > .row:not(.sub) + .row:not(.sub), .modal-body > .row:not(.sub) + .row:not(.sub) { border-top: 1px solid var(--divider-color); }
  .mtab { margin: 12px 0 2px; } .mtab .seg { width: 100%; } .mtab .seg button { flex: 1; }
  .gl { display: inline-flex; align-items: center; gap: 10px; } .gl ha-icon { --mdc-icon-size: 20px; color: var(--secondary-text-color); }
  details.exp { border: 1px solid var(--divider-color); border-radius: 12px; margin: 12px 0 0; }
  details.exp > summary { list-style: none; display: flex; align-items: center; gap: 12px; padding: 0 16px; min-height: 48px; cursor: pointer; font-weight: 500; }
  details.exp > summary::-webkit-details-marker { display: none; }
  details.exp > summary ha-icon { color: var(--secondary-text-color); --mdc-icon-size: 22px; } details.exp > summary .et { flex: 1; }
  details.exp > summary .car { color: var(--secondary-text-color); transition: transform .2s; } details.exp[open] > summary .car { transform: rotate(180deg); }
  details.exp > .expb { padding: 0 16px 8px; }
  .svsum { color: var(--secondary-text-color); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 220px; }
  .elist { max-height: 50vh; overflow: auto; border: 1px solid var(--divider-color); border-radius: 6px; }
  .eitem { padding: 8px 12px; cursor: pointer; border-bottom: 1px solid var(--divider-color); } .eitem:last-child { border-bottom: 0; }
  .eitem:hover, .eitem:focus { background: var(--secondary-background-color); outline: none; } .eitem.sel { color: var(--primary-color); }
  .eid { font-size: 12px; color: var(--secondary-text-color); overflow-wrap: anywhere; }
  .checks label { display: flex; align-items: center; gap: 10px; padding: 8px 4px; cursor: pointer; }
  .checks label input { width: 18px; height: 18px; margin: 0; } .checks .find { margin: 0 0 8px 32px; font-size: 13px; display: grid; gap: 2px; }
  .checks .find label { padding: 2px 0; gap: 8px; } .checks .find .bad { color: var(--error-color, #db4437); } .checks label.allrow { border-bottom: 1px solid var(--divider-color); }
  .nohelp .ico.info, .nohelp .effect { display: none; }
  .nohelp .card-header .ct:not(:has(.more)) { pointer-events: none; cursor: auto; }
  .wrap:not(.ents) .eye { display: none; }
  .fold { display: flex; align-items: center; gap: 8px; cursor: pointer; user-select: none; min-height: 40px; }
  .fold h3 { margin: 0; flex: 1; }
  .wide { grid-column: 1 / -1; }
  /* ab 0.60.0: Bereichs-Reiter, Erweitert je Karte, Gefahrenzone */
  .areas { display: flex; height: 48px; padding: 0 12px; overflow-x: auto; scrollbar-width: none; }
  .area { display: flex; align-items: center; padding: 0 16px; cursor: pointer; font-size: 14px; font-weight: 500; white-space: nowrap;
          opacity: .7; border-bottom: 2px solid transparent; user-select: none; -webkit-user-select: none; outline: none; }
  .area:hover, .area:focus-visible { opacity: 1; }
  .area.on { opacity: 1; border-bottom-color: var(--app-header-selection-bar-color, var(--app-header-text-color, #fff)); }
  /* ab 3.0.0b7 (HP-135): Untermenüs als Kacheln (wie Tile-Karten) statt „Erweitert“; eins je Karte offen */
  .gtiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 8px; margin: 12px 0 4px; }
  .gtile { display: flex; align-items: center; gap: 10px; min-height: 56px; padding: 8px 12px; border-radius: var(--ha-card-border-radius, 12px);
           background: var(--secondary-background-color); border: 1px solid transparent; cursor: pointer; user-select: none; outline: none; text-align: left;
           font: inherit; color: var(--primary-text-color); }
  .gtile:hover, .gtile:focus-visible { border-color: var(--divider-color); }
  .gtile.on { border-color: var(--primary-color); background: color-mix(in srgb, var(--primary-color) 10%, var(--secondary-background-color)); }
  .gtile .gi { width: 36px; height: 36px; flex: none; border-radius: 50%; display: flex; align-items: center; justify-content: center;
               color: var(--gc, var(--primary-color)); background: color-mix(in srgb, var(--gc, var(--primary-color)) 20%, transparent); --mdc-icon-size: 20px; }
  .gtile .gt { display: flex; flex-direction: column; min-width: 0; }
  .gtile .gn { font-size: 14px; font-weight: 500; }
  .gtile .gs { font-size: 12px; color: var(--secondary-text-color); margin-top: 2px; overflow: hidden; text-overflow: ellipsis; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; }
  /* ab 3.0.0rc2: leichtes Ein-/Ausblenden von Untermenü, Fenster und Wiki-Seite */
  @keyframes hpIn { from { opacity: 0; transform: translateY(-4px); } }
  @keyframes hpOut { to { opacity: 0; transform: translateY(-4px); } }
  @keyframes hpFadeIn { from { opacity: 0; } }
  @keyframes hpFadeOut { to { opacity: 0; } }
  .gpanel.in { animation: hpIn .18s ease-out; }
  .gpanel.out { animation: hpOut .14s ease-in forwards; }
  .modalbg.in { animation: hpFadeIn .18s ease-out; }
  .modalbg.in .modal { animation: hpIn .2s ease-out; }
  .modalbg.out { animation: hpFadeOut .15s ease-in forwards; pointer-events: none; }
  .modal-body.in { animation: hpFadeIn .2s ease-out; }
  @media (prefers-reduced-motion: reduce) { .gpanel.in, .gpanel.out, .modalbg.in, .modalbg.in .modal, .modalbg.out, .modal-body.in { animation: none; } }
  .gpanel { border: 1px solid var(--primary-color); border-radius: var(--ha-card-border-radius, 12px); padding: 0 12px 6px; margin: 4px 0 8px; }
  .gpanel-head { display: flex; align-items: center; gap: 8px; min-height: 40px; font-size: 14px; font-weight: 500; color: var(--primary-color); --mdc-icon-size: 18px; }
  .gpanel-head > .gpt { flex: 1; display: inline-flex; align-items: center; gap: 8px; }
  .gpanel-head button { background: none; border: none; color: var(--secondary-text-color); cursor: pointer; font-size: 16px; padding: 4px 6px; }
  .gpanel > .row:first-of-type { border-top: none; }
  .trybar { margin: 12px 0 4px; }
  .trybar .lbl { font-size: 12px; color: var(--secondary-text-color); margin-bottom: 6px; }
  .trybar .btns { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .trybar .btns select { width: auto; }
  .trybar .tsel { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; color: var(--secondary-text-color); }
  @media (max-width: 600px) { .gtiles { grid-template-columns: minmax(0, 1fr); } }
  .chev { color: var(--secondary-text-color); transition: transform .15s; font-size: 12px; }
  .chev.open { transform: rotate(90deg); }
  .val { font-size: 14px; color: var(--secondary-text-color); }
  .val.bad { color: var(--error-color, #db4437); }
  .row.nav { cursor: pointer; border-radius: 8px; margin: 0 -8px; padding: 0 8px; outline: none; }
  .row.nav:hover, .row.nav:focus-visible { background: var(--secondary-background-color); }
  .danger { border-color: var(--error-color, #db4437) !important; }
  .danger .card-header { color: var(--error-color, #db4437); }
  button.t.danger { color: var(--error-color, #db4437); }
  .card-header.head-sw { display: flex; align-items: center; gap: 4px; padding-right: 16px; }
  .seclbl { display: flex; align-items: center; gap: 8px; font-weight: 500; margin: 14px 0 6px; } .seclbl:first-child { margin-top: 0; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .sp-frame { position: relative; margin-top: 8px; border-radius: 12px; overflow: hidden; background: #000; min-height: 160px; display: flex; align-items: center; justify-content: center; }
  .sp-frame img { width: 100%; display: block; } .sp-frame.busy img { opacity: .55; }
  .sp-frame > .muted { color: #bbb; padding: 40px; }
  .sp-busy { position: absolute; inset: auto 0 0 0; padding: 8px; text-align: center; color: #fff; background: rgba(0,0,0,.45); font-size: 13px; }
  .pv-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; margin-top: 8px; }
  .pv-card { border: 1px solid var(--divider-color); border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }
  .pv-card img { width: 100%; aspect-ratio: 16 / 10; object-fit: cover; display: block; background: var(--secondary-background-color); }
  .pv-tags, .pv-legend, .pv-ctx { display: flex; flex-wrap: wrap; gap: 4px; padding: 8px 8px 0; }
  .pv-legend, .pv-ctx { padding: 4px 0; }
  .pv-foot { display: flex; align-items: center; justify-content: space-between; gap: 6px; padding: 6px 8px 8px; margin-top: auto; font-size: 12px; }
  .pv-foot a { color: inherit; } .pv-foot button.t { font-size: 12px; padding: 2px 10px; white-space: nowrap; }
  .pv-tag { font-size: 12px; line-height: 18px; padding: 0 8px; border-radius: 9px; background: var(--secondary-background-color); color: var(--primary-text-color); }
  .pv-tag.k-weather { background: rgba(33, 150, 243, .22); } .pv-tag.k-phase { background: rgba(156, 39, 176, .22); }
  .pv-tag.k-season { background: rgba(76, 175, 80, .25); } .pv-tag.k-zone { background: rgba(0, 150, 136, .25); }
  .pv-tag.k-motif { background: rgba(255, 152, 0, .25); } .pv-tag.k-other { opacity: .75; }
  .chip { border: 1px solid var(--divider-color); background: none; color: var(--primary-text-color); border-radius: 16px; padding: 6px 12px; cursor: pointer; font: inherit; }
  .chip.on { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); } .chip.on .muted { color: inherit; opacity: .8; }
  .lnk { background: none; border: 0; color: var(--primary-color); cursor: pointer; font: inherit; padding: 2px 4px; }
  .seclist { max-height: 45vh; overflow: auto; } .seclist .secgrp { font-size: 12px; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; color: var(--secondary-text-color); margin: 10px 0 2px; } .seclist .secgrp:first-child { margin-top: 0; } .tag { margin-left: 6px; font-size: 12px; padding: 1px 6px; border-radius: 8px; background: var(--primary-color); color: var(--text-primary-color, #fff); opacity: .85; }
  .secfind { margin: 4px 0 8px; } .secfoot { display: flex; align-items: center; gap: 10px; margin-top: 14px; flex-wrap: wrap; }
  h4.subh { margin: 14px 0 4px; font-size: 14px; font-weight: 500; }
  .modebar { display: flex; align-items: center; gap: 10px; margin: 0 0 12px; flex-wrap: wrap; }
  .row.mainsw { font-weight: 500; } .offrow { padding: 4px 0 2px; }
  .kmenu ha-icon { --mdc-icon-size: 20px; }
  .kmenu { background: none; border: 0; width: 36px; height: 36px; border-radius: 50%; cursor: pointer; font-size: 20px; line-height: 1;
           color: var(--secondary-text-color); flex: none; } .kmenu:hover { background: var(--secondary-background-color); }
  .kcopy { display: inline-flex; align-items: center; justify-content: center; --mdc-icon-size: 20px; }
  /* ab 3.3.0a5: Kopieren direkt hinter der Überschrift, Hilfe rechts */
  .card-header .ctt + .kcopy, .pagehead .ctt + .kcopy, .pagehead .ptitle + .kcopy, .pagehead .crumb + .kcopy { margin: -8px 0 -8px 2px; }
  .card-header .hhelp, .pagehead .hhelp { margin-left: 6px; flex: none; }
  .effect.bad { border-left-color: var(--error-color, #db4437); background: color-mix(in srgb, var(--error-color, #db4437) 10%, transparent); }
  .collapsed .card-header { padding-bottom: 12px; }
  .card-header.fold { min-height: 48px; padding-right: 16px; }
  .fold .chev { color: var(--secondary-text-color); transition: transform .15s; }
  .fold.open .chev { transform: rotate(90deg); }
  .day { cursor: default; }
  .day strong.click { cursor: pointer; }
  .eye { font: inherit; font-size: 12px; border: 1px solid var(--divider-color); border-radius: 12px; background: none; cursor: pointer;
         color: var(--secondary-text-color); height: 24px; padding: 0 8px; white-space: nowrap; }
  .eye.on { color: var(--primary-color); border-color: var(--primary-color); }
  .unit { color: var(--secondary-text-color); font-size: 14px; }
  /* ab 0.60.0: einheitliche Bedienelemente. Jeder Wert steht rechts in gleicher Breite (--ctl): Auswahl, Entität, Zahl
     (Einheit im Feld), Mehrfachauswahl, Text. Jede Aktion ist ein umrandeter Knopf derselben Breite; rot = nicht umkehrbar.
     Schalter bleiben rechtsbündig. Das Entitäts-Symbol hat eine feste Spalte, die Karten mit Symbol für jede Zeile freihalten. */
  :host { --ctl: 200px; }
  .row > select, .row > .selbtn, .row > ha-entity-picker, .row > details.multi, .row > .num, .row > input[type=text], .row > input[type=url],
  .row > button.t, .row > button.b, .row > .ctl { flex: 0 0 var(--ctl); width: var(--ctl); max-width: 100%; box-sizing: border-box; }
  .num { position: relative; display: inline-flex; }
  .num input { width: 100% !important; padding-right: 44px; }
  .num .unit { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); pointer-events: none; font-size: 13px; }
  button.t { border: 1px solid var(--divider-color); padding: 0 16px; }
  button.t:disabled { opacity: .5; cursor: default; }
  button.t.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: var(--primary-color); }
  .spv { display: flex; flex-direction: column; aspect-ratio: 16 / 10; border: 1px solid var(--divider-color); border-radius: 8px; padding: 6px; margin: 8px 0 12px; background: var(--secondary-background-color); gap: 4px; box-sizing: border-box; }
  .spv.photo { background: linear-gradient(135deg, #4a6a8a, #2a3a4a); color: #fff; }
  .spr { display: flex; gap: 4px; min-height: 0; overflow: hidden; }
  .spc { display: flex; flex-direction: column; gap: 3px; min-width: 0; overflow: hidden; border-radius: 4px; }
  .spc.drop { outline: 1px dashed var(--primary-color); min-height: 24px; cursor: pointer; }
  .spc.vt { justify-content: flex-start; } .spc.vm { justify-content: center; } .spc.vb { justify-content: flex-end; }
  .spc.hl { align-items: flex-start; } .spc.hc { align-items: center; } .spc.hr { align-items: flex-end; }
  .spe { border: 1px solid currentColor; border-radius: 10px; padding: 2px 8px; font-size: 12px; white-space: nowrap; cursor: pointer; max-width: 100%; overflow: hidden; text-overflow: ellipsis; }
  .spe.zs { font-size: 10px; } .spe.zl { font-size: 15px; font-weight: 500; }
  .svh { display: flex; align-items: center; gap: 6px; } .svh > button.t { margin-left: auto; }
  .spe.sel { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: var(--primary-color); }
  .pxk { display: flex; gap: 8px; align-items: center; width: var(--ctl); } .pxk input { flex: 1; min-width: 0; }
  .gseq { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 12px; min-height: 32px; align-items: center; }
  .gchip { border: 1px solid var(--divider-color); border-radius: 16px; padding: 4px 10px; font-size: 13px; }
  /* ab 3.2.9a12: Schritte als Symbol-Knöpfe */
  .gbtns { display: grid; grid-template-columns: repeat(auto-fill, minmax(92px, 1fr)); gap: 6px; margin: 4px 0 8px; }
  .gbtns > button { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 8px 4px; border: 1px solid var(--divider-color); border-radius: 8px;
    background: none; color: var(--primary-text-color); font: inherit; font-size: 12px; cursor: pointer; }
  .gbtns > button:hover:not(:disabled) { border-color: var(--primary-color); }
  .gbtns > button:disabled { opacity: .5; cursor: default; }
  .gbtns > button > span { color: var(--secondary-text-color); text-align: center; }
  .row.off > label { opacity: .5; }
  .row > label > .gseq { margin: 6px 0 0; min-height: 0; }
  button.t.danger { border-color: var(--error-color, #db4437); }
  .seg { display: flex; border: 1px solid var(--divider-color); border-radius: 8px; overflow: hidden; margin: 4px 0 8px; }
  .seg > button { flex: 1 1 0; min-width: 0; border: 0; border-left: 1px solid var(--divider-color); background: none; color: var(--secondary-text-color); padding: 8px 4px; font: inherit; font-size: 13px; cursor: pointer; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .seg > button:first-child { border-left: 0; }
  .row.sub.sub2 { margin-left: 32px; }
  .pair { display: flex; gap: 8px; } .pair > button.t { flex: 1 1 auto; min-width: 0; padding: 0 6px; height: 36px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .seg > button.on { background: rgba(var(--rgb-primary-color, 3, 169, 244), .2); color: var(--primary-text-color); font-weight: 500; }
  .row > button.b { height: 36px; }
  .eye { width: 32px; height: 32px; padding: 0; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; flex: none; }
  .ents .card-content:has(.eye) .row:not(:has(.eye)):not(.nav) { padding-right: 44px; }
  /* Klappbereiche (Zeitplan, Übernehmen, Erweitert) gleich: Trennlinie, kleine graue Überschrift, Pfeil rechts */
  .fold { border-top: 1px solid var(--divider-color); margin: 8px -16px 0; padding: 0 16px; min-height: 44px; }
  .fold h3 { font-size: 14px; font-weight: 500; color: var(--secondary-text-color); }
  .fold .muted { font-size: 13px; }
  .card-header.fold { border-top: 0; margin: 0; }
  .savebar { position: sticky; bottom: 0; z-index: 3; display: flex; align-items: center; justify-content: flex-end; gap: 8px; flex-wrap: wrap;
             padding: 8px 16px; background: var(--ha-card-background, var(--card-background-color, #fff)); border-top: 1px solid var(--divider-color);
             box-shadow: 0 -2px 8px rgba(0, 0, 0, .12); }
  .savebar .msg { flex: 1; font-size: 14px; color: var(--secondary-text-color); } .savebar .chips { flex: 1 1 auto; }
  .savebar button.t { min-width: 112px; }
  .sub { margin: 0 0 4px 8px; padding-left: 12px; border-left: 2px solid var(--divider-color); }
  details.multi summary { height: 40px; box-sizing: border-box; display: flex; align-items: center; padding: 0 32px 0 12px; border: 0;
    border-bottom: 1px solid var(--mdc-text-field-idle-line-color, var(--secondary-text-color)); border-radius: 4px 4px 0 0;
    background: var(--mdc-text-field-fill-color, var(--secondary-background-color, #f5f5f5)); font-size: 14px; }
  details.multi { min-width: 0; max-width: none; }
  /* ab 0.64.0: Bedienkonzept – kleines Segment, Gruppenzeile, Uhrzeit, Hinweis unten */
  .row > .seg.sm { flex: 0 0 var(--ctl); width: var(--ctl); max-width: 100%; box-sizing: border-box; margin: 0; border-radius: 6px; }
  .seg.sm > button { padding: 0 10px; height: 36px; overflow: hidden; text-overflow: ellipsis; }
  /* ab 3.2.9a11: kleine Umschalter wachsen mit dem Text statt „Bad…“ */
  .row > .seg.sm { width: auto; min-width: var(--ctl); flex: 0 0 auto; }
  .row > .seg.sm > button { flex: 1 0 auto; text-overflow: clip; }
  .ico.wk { margin-left: 4px; cursor: pointer; } .ico.wk:hover { color: var(--primary-color); }
  .seg > button:disabled { cursor: default; opacity: .6; }
  .grp { display: flex; align-items: center; gap: 4px; font-size: 12px; font-weight: 500; color: var(--secondary-text-color); padding: 12px 0 2px; }
  .grp.areagrp { padding: 18px 4px 0; }
  .bbig { display: flex; align-items: baseline; gap: 14px; padding: 2px 0 10px; } .bbig b { font-size: 30px; font-weight: 400; } .bbig span { color: var(--secondary-text-color); }
  .bbarw { padding: 0 0 10px; } .bbar { position: relative; height: 12px; border-radius: 6px; }
  .bbar i { position: absolute; top: -4px; width: 4px; height: 20px; border-radius: 2px; background: var(--primary-text-color); }
  .bbarl { display: flex; justify-content: space-between; font-size: 11px; color: var(--secondary-text-color); margin-top: 4px; }
  a.donate { display: inline-flex; align-items: center; justify-content: center; height: 36px; padding: 0 10px; border: 1px solid var(--divider-color, #444); border-radius: 18px; color: var(--primary-color); text-decoration: none; font-size: 14px; font-weight: 500; white-space: nowrap; }
  /* ab 3.3.0a5: Unterstützen in der Übersicht, Knöpfe im Stil von Buy Me a Coffee und GitHub Sponsors (lokal, ohne fremde Skripte) */
  .supp { display: flex; gap: 12px; flex-wrap: wrap; align-items: center; padding: 4px 0 2px; }
  a.bmc, a.ghs { display: inline-flex; align-items: center; gap: 8px; height: 44px; box-sizing: border-box; border-radius: 10px; text-decoration: none; white-space: nowrap; }
  a.bmc { padding: 0 18px 0 14px; background: #FFDD00; color: #000; border: 1px solid #000; font-family: Cookie, "Brush Script MT", "Segoe Script", "Dancing Script", cursive; font-size: 25px; line-height: 1; }
  a.bmc svg { width: 26px; height: 26px; flex: none; }
  a.ghs { padding: 0 16px 0 12px; background: #f6f8fa; color: #24292f; border: 1px solid #d0d7de; font: 600 15px -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
  a.ghs svg { width: 20px; height: 20px; flex: none; }
  a.ghs .hrt { fill: #bf3989; }
  a.ghs ha-icon { --mdc-icon-size: 20px; color: #24292f; }
  .grp > span:first-child { letter-spacing: .04em; text-transform: uppercase; }
  .row > .pxk { flex: 0 0 var(--ctl); }
  .num input[type=time] { padding-right: 12px; }
  .toast { position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%); z-index: 30; display: flex; align-items: center; gap: 10px;
           max-width: min(520px, calc(100vw - 32px)); box-sizing: border-box; padding: 8px 8px 8px 14px; border-radius: 10px; font-size: 14px;
           background: #f3f3f3; color: #1c1c1c; box-shadow: 0 4px 16px rgba(0, 0, 0, .35); }
  .toast.dark { background: #2b2d31; color: #e8e8e8; }
  .toast .tm { color: var(--success-color, #43a047); font-weight: 700; } .toast.err .tm { color: var(--error-color, #db4437); }
  .toast .tt { flex: 1; } .toast .x { border: 0; background: none; color: inherit; opacity: .7; cursor: pointer; font-size: 14px; padding: 4px 8px; }
  .guide { background: none; border-left: 2px solid var(--info-color, var(--primary-color)); border-radius: 0; padding: 2px 0 2px 12px; }
  @media (max-width: 600px) { :host { --ctl: 168px; } .row > label { flex-basis: 96px; } .row.sub > label { flex-basis: 64px; } .row.sub { margin-left: 2px; padding-left: 8px; } .row.sub.sub2 { margin-left: 12px; } }
  /* ab 0.52.0: Info-Symbol, Schloss, Tooltip */
  .lt { display: inline-flex; align-items: center; gap: 4px; }
  .ico { display: inline-flex; align-items: center; justify-content: center; width: 20px; height: 20px; border-radius: 50%; flex: none;
         color: var(--secondary-text-color); font-size: 14px; line-height: 1; cursor: help; outline: none; --mdc-icon-size: 16px; }
  .ico:hover, .ico:focus-visible { color: var(--primary-color); }
  .ico.lock { color: var(--warning-color, #ffa600); }
  .card-header .ico { vertical-align: middle; margin-left: 6px; }
  .card-header .ct { cursor: help; outline: none; border-radius: 6px; }
  .card-header .ct:has(.more) { cursor: pointer; }
  .card-header .ct:hover .ico, .card-header .ct:focus-visible .ico { color: var(--primary-color); }
  .card-header .ct:focus-visible { box-shadow: 0 0 0 2px var(--primary-color); }
  .ico.more { color: var(--primary-color); cursor: pointer; --mdc-icon-size: 18px; }
  .ico.more.chip { width: auto; height: 22px; border-radius: 11px; padding: 0 8px 0 6px; gap: 4px; font-size: 12px; font-weight: 500;
                   border: 1px solid var(--primary-color); --mdc-icon-size: 14px; }
  .igrid { display: grid; grid-template-columns: repeat(3, 22px); gap: 4px; }
  .igc { width: 22px; height: 16px; border-radius: 4px; border: 1px solid var(--divider-color); background: none; padding: 0; cursor: pointer; }
  .igc.on { background: var(--mc, var(--primary-color)); border-color: var(--mc, var(--primary-color)); }
  .igc.off { cursor: default; border-style: dashed; opacity: .4; }
  .gi img.pimg { width: 100%; height: 100%; border-radius: 50%; object-fit: cover; }
  img.pthumb { width: 40px; height: 40px; border-radius: 50%; object-fit: cover; flex: none; }
  .row.mlock { cursor: not-allowed; }
  .row.mlock > label { color: var(--secondary-text-color); }
  .row.mlock > :not(label) { opacity: .42; pointer-events: none; }
  .row.mlock > .ico.mlk { opacity: .7; flex: none; }
  /* ab 3.3.2b1 („das Schloss ist verrutscht“): im Namen (.lt) wie Info-Symbol und Schloss gesperrter Zeilen – gleiche Größe, mittig */
  .row.mlock > label .ico.mlk { cursor: help; }
  .mlockb { opacity: .42; pointer-events: none; }
  .row.locked { cursor: not-allowed; }
  .row.locked > label { color: var(--secondary-text-color); }
  .row.locked > :not(label):not(.eye):not(.lockwhy) { opacity: .45; pointer-events: none; }
  .row.mode-ov > label .lt { color: var(--primary-color); }
  .modebtn { font: inherit; font-size: 15px; width: 32px; height: 32px; padding: 0; margin-left: 8px; border-radius: 50%; flex: none; cursor: pointer;
             border: 1px solid var(--divider-color); background: none; color: var(--secondary-text-color); }
  .modebtn.on { color: var(--primary-color); border-color: var(--primary-color); }
  .hmode { display: inline-flex; flex: none; }
  .hmodebtn { position: relative; display: inline-flex; align-items: center; justify-content: center; width: 48px; height: 48px; border-radius: 50%; cursor: pointer; color: inherit; --mdc-icon-size: 24px; }
  .hmodebtn:hover, .hmodebtn:focus-within { background: rgba(127, 127, 127, 0.2); }
  .hmodebtn.on::after { content: ""; position: absolute; inset: 5px; border: 2px solid var(--mc, currentColor); border-radius: 50%; pointer-events: none; }
  .hmodebtn .hpic { width: 30px; height: 30px; border-radius: 50%; object-fit: cover; }
  .hmodebtn select { position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0; cursor: pointer; font-size: 16px; }
  .modebanner { grid-column: 1 / -1; display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding: 10px 14px; border-radius: 12px;
                border: 1px solid var(--mc, var(--primary-color)); border-left-width: 6px; background: var(--ha-card-background, var(--card-background-color, #fff)); }
  .mchips { display: flex; gap: 4px; justify-content: flex-end; }
  .mchip { width: 20px; height: 20px; border-radius: 50%; border: 0; padding: 0; cursor: pointer; }
  .mchip.on { outline: 2px solid var(--primary-text-color); outline-offset: 2px; }
  .mgrp { font-size: 12px; font-weight: 500; letter-spacing: .04em; text-transform: uppercase; color: var(--secondary-text-color); margin: 10px 0 0; }
  .mact { margin-left: 8px; font-size: 11px; padding: 1px 7px; border-radius: 9px; background: var(--success-color, #43a047); color: #fff; vertical-align: 1px; }
  .navi.mrow { cursor: default; }
  .sublist button.navi { background: none; color: inherit; font: inherit; text-align: left; cursor: pointer; }
  .sublist button.navi:hover { background: var(--secondary-background-color); }
  .crumbs { display: flex; flex-wrap: wrap; align-items: center; gap: 2px 6px; margin: 2px 0 10px; font-size: 13px; color: var(--secondary-text-color); }
  .crumbs button { border: 0; background: none; padding: 2px 0; font: inherit; color: var(--primary-color); cursor: pointer; }
  .crumbs b { color: var(--primary-text-color); font-weight: 500; }
  .modebanner .mbt { flex: 1 1 260px; }
  .modebanner > :not(.mbt) { flex: none; white-space: nowrap; }
  .row.mode-ov > label .lt::before { content: "●"; font-size: 9px; margin-right: 6px; vertical-align: middle; }
  .tooltip { position: fixed; z-index: 20; display: none; max-width: min(320px, calc(100vw - 16px)); box-sizing: border-box; padding: 8px 12px;
             border-radius: 8px; font-size: 13px; line-height: 18px; pointer-events: none;
             background: var(--ha-tooltip-background-color, var(--primary-text-color, #212121)); color: var(--ha-tooltip-text-color, var(--primary-background-color, #fff));
             box-shadow: 0 2px 8px rgba(0,0,0,.3); }
  .tooltip b { display: block; margin-bottom: 2px; }
  .tooltip ol { padding-left: 18px; }
  /* ab 3.2.7b2: gegliederte Hilfetexte (helpBlocks): Absätze und Aufzählung „Wahl: Erklärung“ */
  .tooltip.rich { max-width: min(360px, calc(100vw - 16px)); }
  .tooltip .hp { margin: 0; }
  .tooltip .hp + .hp, .tooltip .hp + .hl, .tooltip .hl + .hp, .tooltip .hl + .hl { margin-top: 6px; }
  .tooltip .hl { margin: 0; padding-left: 16px; }
  .tooltip .hl li + li { margin-top: 3px; }
  .tooltip .hl b { display: inline; margin: 0; font-weight: 600; }
  .tooltip .hf { margin-top: 8px; opacity: .75; font-size: 12px; }
  .esppages { display: flex; flex-wrap: wrap; gap: 16px; }
  .esppage { flex: 0 0 auto; }
  .esppage .ept { font-size: 13px; color: var(--secondary-text-color); margin-bottom: 6px; }
  .espscreen { width: 240px; height: 240px; box-sizing: border-box; padding: 6px; border-radius: 10px; background: #111318; display: grid; gap: 5px; }
  .espscreen .et { min-width: 0; overflow: hidden; border: 0; border-radius: 8px; padding: 5px 7px; text-align: left; font: inherit; font-size: 11px; line-height: 14px;
                   background: #1c2028; color: #eef0f4; cursor: pointer; }
  .espscreen .et.on { background: #f2b94b; color: #111318; }
  .espscreen .et.k-heading { background: transparent; color: #9aa0a8; cursor: default; align-self: end; padding-bottom: 0; }
  .espscreen .et .ev { display: block; font-size: 13px; font-weight: 500; opacity: .8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .espscreen .et .en { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .espbtn { margin-left: 16px; }
  .espctl { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; justify-content: flex-end; }
  .espctl select { width: auto; } .espctl .pxk input { width: 150px; }
  /* ab 3.3.2b2: „Zurück zu …“ nach einem Sprung, Einrichtungs-Assistenten */
  .backbar { position: sticky; top: calc(var(--header-height, 56px) + 8px); z-index: 3; max-width: 760px; margin: 0 auto; padding: 8px 16px 0; box-sizing: border-box; pointer-events: none; }
  .backto { pointer-events: auto; display: inline-flex; align-items: center; gap: 8px; font: inherit; font-size: 14px; font-weight: 500; cursor: pointer; height: 36px; padding: 0 16px 0 12px; max-width: 100%;
    border-radius: 18px; border: 1px solid var(--divider-color); background: var(--card-background-color, var(--primary-background-color)); color: var(--primary-color); box-shadow: 0 2px 8px rgba(0,0,0,.25); }
  .backto span:last-child { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .htools { display: inline-flex; align-items: center; flex: none; gap: 2px; padding: 2px; border: 1px solid var(--divider-color); border-radius: 18px; margin-left: 6px; }
  .htools > * { width: 32px; height: 30px; min-width: 0; box-sizing: border-box; padding: 0 !important; margin: 0 !important; border: 0 !important; border-radius: 15px !important; background: none !important;
    display: inline-flex; align-items: center; justify-content: center; font-size: 0 !important; line-height: 1; cursor: pointer; color: var(--primary-color) !important; }
  .htools > * > span { display: none; }
  .htools > .ico { width: 32px !important; height: 30px !important; --mdc-icon-size: 20px; }
  .htools > * ha-icon, .htools > ha-icon { --mdc-icon-size: 20px; width: 20px; height: 20px; }
  .htools > *:hover, .htools > *:focus-visible { background: color-mix(in srgb, var(--primary-color) 14%, transparent) !important; outline: none; }
  .modal.wizm { width: min(880px, 100%); }
  .modal.wizm .modal-body { padding: 0; }
  .modal.wizm .wbody .eye { display: none; }
  .savebar.inwiz { position: static; margin: 12px 0 0; border-radius: 12px; box-shadow: none; border: 1px solid var(--divider-color); }
  .wsteps { display: flex; align-items: center; gap: 4px; padding: 12px 20px; border-bottom: 1px solid var(--divider-color); overflow-x: auto; }
  .wst { display: inline-flex; align-items: center; gap: 6px; background: none; border: 0; font: inherit; font-size: 13px; color: var(--secondary-text-color); cursor: pointer; padding: 2px; white-space: nowrap; }
  .wst b { width: 22px; height: 22px; border-radius: 50%; display: grid; place-items: center; background: var(--divider-color); font-size: 12px; font-weight: 500; flex: none; }
  .wst.done b { background: var(--success-color, #4caf50); color: #fff; }
  .wst.cur { color: var(--primary-text-color); font-weight: 500; } .wst.cur b { background: var(--primary-color); color: var(--text-primary-color, #fff); }
  .wsteps > i { flex: 1 1 12px; min-width: 8px; height: 2px; background: var(--divider-color); }
  .wbody { display: grid; grid-template-columns: minmax(0, 1fr) 280px; align-items: stretch; }
  .wbody.solo { grid-template-columns: minmax(0, 1fr); }
  .wq { padding: 16px 20px 20px; min-width: 0; } .wq h3 { margin: 0 0 4px; font-size: 18px; font-weight: 500; } .wq > p { margin: 0 0 12px; color: var(--secondary-text-color); font-size: 14px; }
  .wintro h4 { margin: 14px 0 4px; font-size: 14px; font-weight: 500; } .wintro ul, .wintro ol { margin: 4px 0 0; padding-left: 22px; font-size: 14px; line-height: 1.45; }
  .wintro .wneed { color: var(--primary-text-color); margin: 0 0 10px; } .wcaps { color: var(--secondary-text-color); }
  .wimg { display: block; max-width: 100%; margin: 4px 0 8px; border-radius: 10px; } img.wimg { max-height: 300px; } .gfx.wimg svg { max-height: 240px; }
  .wflow { display: flex; align-items: stretch; gap: 6px; margin: 6px 0 10px; flex-wrap: wrap; }
  .wfl { flex: 1 1 110px; display: flex; flex-direction: column; align-items: center; gap: 6px; text-align: center; font-size: 13px; padding: 10px 8px; border: 1px solid var(--divider-color); border-radius: 12px; }
  .wfl ha-icon { color: var(--primary-color); --mdc-icon-size: 28px; } .warr { align-self: center; color: var(--secondary-text-color); --mdc-icon-size: 18px; }
  .wwhy { display: flex; gap: 10px; align-items: flex-start; margin: 0 0 10px; padding: 8px 12px; border-radius: 10px; background: rgba(127,127,127,.1); font-size: 13.5px; line-height: 1.45; }
  .wwhy > ha-icon { color: var(--primary-color); --mdc-icon-size: 20px; flex: none; } .wwhy b { font-weight: 500; } .wwiki { font-size: inherit; padding: 0; }
  .wwhyl { margin: -6px 0 10px; font-size: 13.5px; }
  .wpic { margin: 0 0 12px; } .wpic > summary { cursor: pointer; font-size: 13px; color: var(--secondary-text-color); margin-bottom: 4px; } .wpic .gfx.wimg svg { max-height: 180px; } .wpic img.wimg { max-height: 220px; }
  .ctt.hastip { cursor: help; outline: none; } .ctt.hastip:focus-visible { text-decoration: underline dotted; }
  .wpane { border-left: 1px solid var(--divider-color); padding: 16px; display: flex; flex-direction: column; gap: 8px; background: rgba(127,127,127,.07); min-width: 0; }
  .wpane > small, .wvals small { color: var(--secondary-text-color); font-size: 12px; }
  .wpane > button.t { align-self: flex-start; } .wpane .row { padding: 2px 0; --ctl: auto; }
  .wshot { margin-top: 0; min-height: 120px; } .wshot > .muted { padding: 24px 12px; text-align: center; }
  .wlive { font-size: 12px; color: var(--secondary-text-color); }
  .wvals { display: grid; gap: 10px; } .wvals > div { display: flex; flex-direction: column; } .wvals strong { font-weight: 500; overflow-wrap: anywhere; }
  .wopts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin: 4px 0 12px; }
  .wopt { font: inherit; color: inherit; cursor: pointer; text-align: center; background: none; border: 1px solid var(--divider-color); border-radius: 12px; padding: 8px; display: flex; flex-direction: column; gap: 4px; }
  .wopt.on { border-color: var(--primary-color); background: color-mix(in srgb, var(--primary-color) 12%, transparent); }
  .wth { height: 64px; border-radius: 8px; position: relative; overflow: hidden; background: #000; display: block; }
  .wth b { position: absolute; left: 8px; top: 6px; color: #fff; font-size: 20px; font-weight: 300; }
  .wth.photos { background: linear-gradient(180deg, #3d5a80 0%, #7e9cbf 45%, #c7b79a 70%, #4d4a3a 100%); }
  .wth.dashboard { background: #22262e; display: grid; grid-template-columns: 1fr 1fr; gap: 4px; padding: 8px; box-sizing: border-box; } .wth.dashboard i { background: #3a404b; border-radius: 4px; }
  .wopn { font-size: 14px; font-weight: 500; } .wops { font-size: 12px; color: var(--secondary-text-color); }
  .wbig { padding: 20px; border-radius: 12px; border: 1px solid var(--divider-color); font-size: 18px; text-align: center; }
  .wbig.yes { border-color: var(--success-color, #4caf50); background: color-mix(in srgb, var(--success-color, #4caf50) 14%, transparent); }
  .wbig.no { background: rgba(127,127,127,.1); }
  .wfoot { display: flex; align-items: center; gap: 8px; padding: 12px 20px; border-top: 1px solid var(--divider-color); }
  .wfoot button.t { border: 1px solid var(--divider-color); padding: 0 16px; } .wfoot button.b { height: 36px; } .wcancel.danger { color: var(--error-color, #db4437); }
  .wstate { margin-left: 8px; font-size: 12px; font-weight: 400; border-radius: 9px; padding: 1px 8px; background: rgba(127,127,127,.18); color: var(--secondary-text-color); white-space: nowrap; }
  .wstate.ok { background: color-mix(in srgb, var(--success-color, #4caf50) 22%, transparent); color: var(--primary-text-color); }
  .wstate.go { background: color-mix(in srgb, var(--warning-color, #ffa600) 26%, transparent); color: var(--primary-text-color); }
  .wrow > button { flex: 0 0 auto; min-width: 96px; } .wrow > button.b { height: 36px; padding: 0 16px; }
  .wnexthint { margin: 0 0 4px; font-size: 13px; } .wq .wrow { padding-left: 0; padding-right: 0; }
  .wbanner { grid-column: 1 / -1; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; padding: 12px 16px; border-radius: var(--ha-card-border-radius, 12px);
    border: 1px solid color-mix(in srgb, var(--primary-color) 45%, transparent); background: color-mix(in srgb, var(--primary-color) 10%, transparent); }
  .wbanner > span { flex: 1 1 200px; display: flex; flex-direction: column; } .wbanner > span > span { font-size: 13px; color: var(--secondary-text-color); } .wbanner button.b { height: 36px; padding: 0 16px; }
  @media (max-width: 700px) {
    .wbody { grid-template-columns: minmax(0, 1fr); } .wpane { border-left: 0; border-top: 1px solid var(--divider-color); }
    .wst span { display: none; } .wst.cur span { display: inline; } .wopts { grid-template-columns: minmax(0, 1fr); }
    .modalbg:has(.wizm) { padding: 0; } .modal.wizm { width: 100%; height: 100%; max-height: 100dvh; border-radius: 0; }
    .backbar { padding: 6px 12px 0; }
  }
`;

class HaPanelPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._sel = null;
    this._data = null;
    this._draft = null;
    this._msg = "";
    // Tooltip, dessen Element beim Neuzeichnen ersetzt wurde, verbergen, sobald die Maus woanders ist
    this.shadowRoot.addEventListener("mousemove", (ev) => {
      const t = this._tipId && this._tips?.get(this._tipId);
      if (t && !ev.composedPath().includes(t.el)) this._hideTip();
    });
    this.addEventListener("mouseleave", () => this._hideTip());
    // Antippen außerhalb schließt einen per Antippen geöffneten Tooltip
    this.shadowRoot.addEventListener("click", (ev) => { if (this._tipId && !ev.composedPath().some((x) => x.dataset?.tip)) this._hideTip(); });
    this.shadowRoot.addEventListener("keydown", (ev) => { if (ev.key === "Escape" && this._modal) { ev.stopPropagation(); this._closeModal(); } });
  }


  get _language() { return resolveLanguage(this._languagePreference(), this._hass?.locale?.language || this._hass?.language); }

  _languagePreference() {
    const user = this._hass?.user?.id || 'default';
    if (this._languageUser !== user) {
      this._languageUser = user;
      try { this._languageChoice = localStorage.getItem('hapanel.language.' + user) || 'auto'; }
      catch { this._languageChoice = 'auto'; }
    }
    return this._languageChoice === 'auto' || LANGUAGES.some(([code]) => code === this._languageChoice) ? this._languageChoice : 'auto';
  }

  _t(message, ...values) { return translate(this._language, message, ...values); }
  // ab 3.3.4b5: Standardnamen der Gesten (gestures.py, gespeichert auf Deutsch) in der Panel-Sprache zeigen.
  // Nur genau diese Namen, gespeichert bleibt der deutsche Name (Ereignisse und Automationen ändern sich nicht), eigene Namen bleiben wie sie sind.
  _gName(name) { return GESTURE_DEFAULT_NAMES.has(name) ? this._t(name) : name; }

  get _labels() {
    // Neu aufbauen bei anderer Sprache oder sobald ihr Katalog geladen ist
    const language = this._language + (hasCatalog(this._language) ? '' : '?');
    if (this._labelLanguage !== language) {
      const text = (v) => typeof v === 'string' ? this._t(v) : v;
      const pairs = (v) => v.map(([key, label]) => [key, text(label)]);
      const object = (v) => Object.fromEntries(Object.entries(v).map(([k, value]) => [k, text(value)]));
      this._labelCache = {
        DAYS: pairs(DAYS), PRESETS: pairs(PRESETS), TEMPS: pairs(TEMPS), AREAS: pairs(AREAS),
        DIAGNOSE: pairs(DIAGNOSE), AUTO_SOURCES: pairs(AUTO_SOURCES),
        FEATURE_NAMES: object(FEATURE_NAMES), AREA_HELP: object(AREA_HELP), LABEL: object(LABEL),
        MODE_LABEL: object(MODE_LABEL), MODE_GROUPS: object(MODE_GROUPS), MODE_KEYS: object(MODE_KEYS), MODE_OPT: object(MODE_OPT), CHANNEL_LABEL: object(CHANNEL_LABEL), PROX_LABEL: object(PROX_LABEL),
        ROWS: Object.fromEntries(Object.entries(ROWS).map(([key, values]) => [key, values.map(text)])),
        HELP_CARDS: new Set([...HELP_CARDS].map(text)),
        CARD_MENU: Object.fromEntries(Object.entries(CARD_MENU).map(([title, card]) => [text(title), card])),
        G_BASE: pairs(G_BASE), G_ACTIONS: pairs(G_ACTIONS), K_PRESS: pairs(K_PRESS),
      };
      this._labelLanguage = language;
    }
    return this._labelCache;
  }

  _languageControl() {
    const select = this._select(this._languagePreference(), [
      ['auto', this._t('Automatisch (Home Assistant)')], ...LANGUAGES,
    ], (value) => {
      this._languageChoice = value;
      try { localStorage.setItem('hapanel.language.' + this._languageUser, value); } catch { /* private browsing */ }
      this._render();
      this._ensureLanguage();
    });
    select.setAttribute('aria-label', this._t('Sprache'));
    return select;
  }

  // ab 3.0.0b7 (HP-134): Sprachwahl unter System; in der Kopfzeile nur, solange es noch kein Display gibt
  // ab 3.0.0rc3: Ansicht (vorher im „?“-Fenster) + Entitäten je Display: alle im Gerät zeigen bzw. Standard wiederherstellen
  // ab 3.2.9a15: Ansicht-Schalter (gelten für alle Displays) in der Karte „HA-Panel-Seite“
  _viewRows() {
    const o = this._uiOpt();
    return [
      this._row(this._t("Hilfen anzeigen"), { status: this._t("Info-Symbole, ausführliche Hilfen mit Grafik und Hinweise, was eine Einstellung bewirkt") },
        this._toggle(o.help, (v) => this._setUi("help", v))),
      this._row(this._t("Entitäts-Schalter"), { status: this._t("Symbol an den Einstellungen: auch als Entität in HA anlegen, z. B. für Automationen") },
        this._toggle(o.ents, (v) => this._setUi("ents", v))),
      // ab 3.1.5b3: nach einer Änderung anbieten, sie auf andere Displays mit bisher gleichem Wert zu übernehmen
      this._row(this._t("Übernehmen anbieten"), { status: this._t("Nach einer Änderung fragen, ob sie auch auf Displays mit bisher gleichem Wert soll (vorher geprüft)") },
        this._toggle(o.offer, (v) => this._setUi("offer", v)))];
  }

  // ab 3.2.9a15: „Einstellungen als Entität“ gilt nur für dieses Display (Karte „Zugriff und Entitäten“)
  _entitiesRow(d) {
    // Display und Schoner stehen ab Werk im Gerät; gezählt wird, was zusätzlich als Entität angelegt ist
    const keys = (d.panel_only || []).filter((k) => d.settings?.[k] && !["screen", "saver"].includes(k));
    const shown = keys.filter((k) => (d.on_device || []).includes(k)).length;
    const all = (mode) => this._confirmView(d, mode, keys);
    return this._row(this._t("Einstellungen als Entität"), { status: this._t("{0} von {1} als Entität", shown, keys.length) },
      this._el("div", { class: "pair" }, this._el("button", { class: "t", disabled: shown === keys.length, onclick: () => all("all") }, this._t("Alle zeigen")),
        this._el("button", { class: "t", title: this._t("Standard wiederherstellen"), onclick: () => all("default") }, this._t("Standard"))));
  }

  // ab 3.0.1b2: Rückfrage vor „Alle zeigen“/„Standard“; bei „Standard“ mit Automationen, Skripten, Szenen, Gruppen
  // und Helfern, die eine der dann entfernten Entitäten nutzen (HA-Suche search/related). Betrifft nur dieses Display.
  _confirmView(d, mode, keys) {
    const st = this._hass.states;
    const nm = (id) => st[id]?.attributes?.friendly_name || id;
    const ids = mode === "default" ? keys.filter((k) => (d.on_device || []).includes(k)).map((k) => d.entities?.[k]).filter(Boolean) : [];
    const n = mode === "all" ? keys.filter((k) => !(d.on_device || []).includes(k)).length : ids.length;
    const deps = { loading: mode === "default" && ids.length > 0, items: [] };
    const go = async () => { if (await this._call({ type: "hapanel/config/on_device_all", device_id: d.id, mode })) this._closeModal(); };
    if (deps.loading) this._viewDeps(ids).then((items) => { deps.loading = false; deps.items = items; if (this._modal) this._render(); })
      .catch(() => { deps.loading = false; deps.failed = true; if (this._modal) this._render(); });
    this._openModal({ title: mode === "all" ? this._t("Alle zeigen") : this._t("Standard wiederherstellen"), body: () => {
      const out = [this._el("p", {}, mode === "all"
        ? this._t("Legt {0} Einstellungen von {1} als Entitäten im Gerät an (Kategorie Konfiguration). Andere Displays bleiben unverändert.", n, this._dname(d))
        : this._t("Entfernt {0} Entitäten von {1}; die Einstellungen bleiben in dieser Seite. Display und Bildschirmschoner kommen zurück, falls ausgeblendet. Andere Displays bleiben unverändert.", n, this._dname(d)))];
      if (mode === "default" && ids.length) {
        out.push(this._el("h3", {}, this._t("Entfernt")), this._el("ul", {}, ids.map((id) => this._el("li", {}, nm(id)))));
        out.push(this._el("h3", {}, this._t("Davon abhängig")));
        if (deps.loading) out.push(this._el("div", { class: "muted" }, this._t("Prüfe Automationen, Skripte und Helfer …")));
        else if (deps.failed) out.push(this._el("div", { class: "warn" }, this._t("Abhängigkeiten konnten nicht geprüft werden.")));
        else if (!deps.items.length) out.push(this._el("div", { class: "muted" }, this._t("Keine Automationen, Skripte, Szenen, Gruppen oder Helfer gefunden.")));
        else {
          out.push(this._el("div", { class: "warn" }, this._t("Diese funktionieren danach nicht mehr wie bisher:")));
          out.push(this._el("ul", {}, deps.items.map(([kind, label, via]) => this._el("li", {}, `${kind}: ${label}`, this._el("span", { class: "muted" }, ` (${via.join(", ")})`)))));
        }
      }
      out.push(this._el("div", { style: "display:flex;justify-content:flex-end;flex-wrap:wrap;gap:8px;margin-top:12px" },
        this._el("button", { class: "t", onclick: () => this._closeModal() }, this._t("Abbrechen")),
        this._el("button", { class: mode === "all" ? "b" : "t danger", disabled: deps.loading, onclick: go }, mode === "all" ? this._t("Alle zeigen") : this._t("Standard wiederherstellen"))));
      return out;
    } });
  }

  // [Art, Name, [genutzte Entitäten]] je Automation/Skript/Szene/Gruppe/Helfer, die eine der Entitäten verwenden
  async _viewDeps(ids) {
    const st = this._hass.states;
    const nm = (id) => st[id]?.attributes?.friendly_name || id;
    const helpers = new Map();
    try { for (const e of await this._hass.callWS({ type: "config_entries/get", type_filter: ["helper"] })) helpers.set(e.entry_id, e.title); } catch (err) { /* ohne Helferliste */ }
    const kinds = [["automation", this._t("Automation")], ["script", this._t("Skript")], ["scene", this._t("Szene")], ["group", this._t("Gruppe")]];
    const found = new Map();
    const add = (key, kind, label, via) => { const f = found.get(key) || [kind, label, []]; if (!f[2].includes(via)) f[2].push(via); found.set(key, f); };
    for (const id of ids) {
      const r = await this._hass.callWS({ type: "search/related", item_type: "entity", item_id: id });
      for (const [k, kind] of kinds) for (const x of r[k] || []) if (x !== id) add(x, kind, nm(x), nm(id));
      for (const e of r.config_entry || []) if (helpers.has(e)) add(e, this._t("Helfer"), helpers.get(e), nm(id));
    }
    return [...found.values()].sort((a, b) => a[0].localeCompare(b[0]) || a[1].localeCompare(b[1]));
  }

  _languageRow() {
    return this._row(this._t("Sprache"), this._t("Gilt für dein HA-Konto in diesem Browser. „Automatisch“ folgt der Sprache von Home Assistant."), this._languageControl());
  }

  // Katalog der gewählten Sprache nachladen (eine Datei je Sprache), danach neu zeichnen
  async _ensureLanguage() {
    if (await loadCatalog(this._language) && this._data) this._render();
  }

  set hass(h) {
    const previousLanguage = this._language;
    const first = !this._hass;
    this._hass = h;
    for (const p of this.shadowRoot?.querySelectorAll("ha-entity-picker, ha-selector") || []) p.hass = h;
    if (first) { this._loadPicker(); this._load(); return; }
    if (previousLanguage !== this._language) { this._ensureLanguage(); if (this._data) this._render(); return; }
    // ab 0.51.0: Entitäten des gewählten Displays geändert → neu zeichnen, außer während einer Eingabe
    const sig = this._sig();
    if (sig === this._lastSig) return;
    this._lastSig = sig;
    const a = this.shadowRoot.activeElement;
    if (this._dragging || (this._modal && (!this._modal.live || this._pickOpen)) || (a && ["INPUT", "SELECT", "HA-ENTITY-PICKER", "HA-SELECTOR"].includes(a.tagName))) { this._stale = true; return; }
    if (this._data) this._render();
  }

  _sig() {
    const ents = { ...(this._dev?.entities || {}) };
    for (const k of this._dev?.panel_only || []) delete ents[k];
    return Object.values(ents).map((id) => { const st = this._hass.states[id]; return st ? `${st.state}|${st.last_updated}` : ""; }).join(",");
  }
  set narrow(n) { const ch = this._narrow !== n; this._narrow = n; if (ch && this._data) this._render(); }

  async _ensureHa() {
    // ha-card/ha-switch lädt das Frontend erst bei Bedarf; Kartenhelfer anstoßen, sonst eigene Bausteine
    try { (await window.loadCardHelpers?.())?.createCardElement({ type: "entities", entities: [] }); } catch (e) { /* ohne Helfer */ }
    await Promise.race([customElements.whenDefined("ha-card"), new Promise((r) => setTimeout(r, 1500))]);
    if (!customElements.get("ha-switch")) customElements.whenDefined("ha-switch").then(() => this._data && this._render());
  }

  async _load() {
    await Promise.all([this._ensureHa(), loadCatalog(this._language), this._espLoad()]);
    try {
      this._data = await this._hass.callWS({ type: "hapanel/config/list" });
      const ids = this._data.displays.map((d) => d.id);
      if (!ids.includes(this._sel)) this._sel = ids[0] || null;
      this._devFromUrl(false);
      this._resetDraft();
    } catch (e) { this._msg = this._t("Fehler: {0}", e.message || e); }
    this._render();
  }

  // ab 0.51.1: Einstellungen ohne Entität (adb, Befunde …) alle 15 s nachladen, solange sichtbar und nichts bearbeitet wird
  // ab 0.58.0 (HP-099): HA-eigene Entitätsauswahl (ha-entity-picker mit Suche). HA lädt sie erst mit einem Karteneditor;
  // ohne sie bleibt die einfache Auswahlliste.
  async _loadPicker() {
    if (customElements.get("ha-entity-picker")) { this._loadSelector(); return; }
    try {
      const h = await window.loadCardHelpers?.();
      const card = await h?.createCardElement({ type: "entities", entities: [] });
      await card?.constructor?.getConfigElement?.();
      await Promise.race([customElements.whenDefined("ha-entity-picker"), new Promise((r) => setTimeout(r, 5000))]);
      if (customElements.get("ha-entity-picker") && this._data) this._render();
      this._loadSelector(h);
    } catch (e) { /* einfache Auswahl */ }
  }

  // ab 2.4.0b4: ha-selector (Ziel-Auswahl wie in Automationen) kommt mit Karteneditoren, die ha-form nutzen (z. B. Kachel)
  async _loadSelector(helpers) {
    if (customElements.get("ha-selector") || this._selLoading) return;
    this._selLoading = true;
    try {
      const h = helpers || await window.loadCardHelpers?.();
      const card = await h?.createCardElement({ type: "tile", entity: "sun.sun" });
      await card?.constructor?.getConfigElement?.();
      await Promise.race([customElements.whenDefined("ha-selector"), new Promise((r) => setTimeout(r, 5000))]);
      if (customElements.get("ha-selector") && this._data) this._render();
    } catch (e) { /* einfache Auswahl */ }
  }

  // Entität wählen: ha-entity-picker (Suche, Symbole, Bereiche wie in HA), sonst Auswahlliste. domains/filter schränken ein.
  _entityPicker(value, { domains, filter, label, disabled } = {}, onpick) {
    if (customElements.get("ha-entity-picker")) {
      const p = document.createElement("ha-entity-picker");
      p.hass = this._hass;
      p.value = value || "";
      if (domains) p.includeDomains = domains;
      if (filter) p.entityFilter = (st) => filter(st.entity_id);
      if (label) p.label = label;
      p.disabled = !!disabled;
      p.allowCustomEntity = false;
      p.addEventListener("value-changed", (ev) => { const v = ev.detail?.value || ""; if (v !== (value || "")) onpick(v); });
      return p;
    }
    const states = this._hass.states;
    const name = (id) => states[id]?.attributes?.friendly_name || id;
    const opts = Object.keys(states).filter((e) => (!domains || domains.includes(e.split(".")[0])) && (!filter || filter(e)))
      .sort((a, b) => name(a).localeCompare(name(b))).map((e) => [e, domains && domains.length === 1 ? name(e) : `${name(e)} (${e.split(".")[0]})`]);
    const sel = this._select(value || "", [["", label || this._t("– Entität wählen –")], ...opts], (x) => onpick(x));
    sel.disabled = !!disabled;
    return sel;
  }

  // ab 3.2.2b1: /hapanel?device=<Display> (Link „Konfigurieren“ am ESPHome-Gerät) wählt dieses Display
  _devFromUrl(render) {
    const id = new URLSearchParams(location.search).get("device");
    if (!id || !this._data?.displays.some((d) => d.id === id) || id === this._sel) return;
    this._sel = id;
    if (render) { this._resetDraft(); this._msg = ""; this._render(); }
  }

  connectedCallback() {
    // Eigenschaften, die HA vor dem Laden dieses Moduls gesetzt hat, liegen am Element statt am Setter → nachreichen
    for (const k of ["panel", "route", "narrow", "hass"]) {
      if (Object.prototype.hasOwnProperty.call(this, k)) { const v = this[k]; delete this[k]; this[k] = v; }
    }
    // ab 0.60.0: Bereich per URL-Anker (#screen …), z. B. aus dem Wiki verlinkt
    this._onHash = this._onHash || (() => {
      const [h, hs] = (location.hash || "").slice(1).split("/");
      if (this._skipHash || !this._labels.AREAS.some(([a]) => a === h) || !this._data) return;
      const sub = this._subOf(h, hs), cur = this._subp;
      if (h === this._area && this._view === "page" && (sub?.key || "") === (cur?.key || "") && (sub?.id || "") === (cur?.id || "")) return;
      this._area = h; this._subp = sub; this._view = "page"; this._modal = null; this._navReset(); this._modalStack = []; this._render();
    });
    window.addEventListener("hashchange", this._onHash);
    this._onPopB = this._onPopB || ((ev) => this._onPop(ev));
    window.addEventListener("popstate", this._onPopB);
    this._devFromUrl(true);
    if (this._timer) return;
    this._timer = setInterval(() => {
      const a = this.shadowRoot.activeElement;
      if (this._data && document.visibilityState === "visible" && !(a && ["INPUT", "SELECT", "HA-ENTITY-PICKER", "HA-SELECTOR"].includes(a.tagName)) && !this._pickOpen && !this._dragging) this._reload();
    }, 15000);
  }

  disconnectedCallback() { clearInterval(this._timer); this._timer = null; this._tabsRO?.disconnect(); window.removeEventListener("hashchange", this._onHash); window.removeEventListener("popstate", this._onPopB); }

  // ab 0.53.8: Reiter-Reihenfolge per Ziehen (Maus: sofort nach 6 px, Touch: langes Drücken 400 ms), gespeichert in HA
  _dragStart(ev) {
    if (ev.button > 0) return;
    const tab = ev.currentTarget, bar = tab.parentElement, x0 = ev.clientX, y0 = ev.clientY, touch = ev.pointerType !== "mouse";
    this._dragged = false;
    let on = false, timer = null;
    const begin = () => {
      on = true; this._dragged = true; this._dragging = true;
      tab.classList.add("drag");
      try { tab.setPointerCapture(ev.pointerId); } catch (e) { /* egal */ }
    };
    const noScroll = (e) => { if (on) e.preventDefault(); };
    const move = (e) => {
      if (!on) {
        if (Math.hypot(e.clientX - x0, e.clientY - y0) < 6) return;
        if (touch) { clearTimeout(timer); return end(); }
        begin();
      }
      const over = [...bar.querySelectorAll(".tab[data-id]:not([hidden])")].find((t) => t !== tab && (() => { const r = t.getBoundingClientRect(); return e.clientX >= r.left && e.clientX <= r.right; })());
      if (!over) return;
      const r = over.getBoundingClientRect();
      bar.insertBefore(tab, e.clientX < r.left + r.width / 2 ? over : over.nextSibling);
    };
    const end = () => {
      clearTimeout(timer);
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", end);
      window.removeEventListener("pointercancel", end);
      tab.removeEventListener("touchmove", noScroll);
      tab.classList.remove("drag");
      this._dragging = false;
      if (!on && this._stale) this._render();
      if (on) { const vis = [...bar.querySelectorAll(".tab[data-id]:not([hidden])")].map((t) => t.dataset.id);
        this._saveOrder(vis.concat(this._data.displays.map((x) => x.id).filter((i) => !vis.includes(i)))); }
      setTimeout(() => { this._dragged = false; }, 0);
    };
    if (touch) timer = setTimeout(begin, 400);
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", end);
    window.addEventListener("pointercancel", end);
    tab.addEventListener("touchmove", noScroll, { passive: false });
  }

  async _saveOrder(ids) {
    const old = this._data.displays.map((d) => d.id);
    if (ids.join() === old.join()) return;
    const by = Object.fromEntries(this._data.displays.map((d) => [d.id, d]));
    this._data.displays = ids.map((i) => by[i]).filter(Boolean);
    try { await this._hass.callWS({ type: "hapanel/config/order", device_ids: ids }); } catch (e) { this._msg = this._t("Fehler: {0}", e.message || e); }
    this._render();
  }

  get _dev() { return this._data?.displays.find((d) => d.id === this._sel); }

  _resetDraft() { const d = this._dev; this._draft = d ? JSON.parse(JSON.stringify(d.thermostat)) : null; }

  _el(tag, attrs = {}, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else if (k === "class") e.className = v;
      else if (v === true) e.setAttribute(k, "");
      else if (v !== false && v != null) { if (k in e && k !== "list") e[k] = v; else e.setAttribute(k, v); }
    }
    for (const c of kids.flat()) if (c != null && c !== false) e.append(c.nodeType ? c : document.createTextNode(String(c)));
    return e;
  }

  // HA-Bausteine, wenn das Frontend sie geladen hat; sonst gleich aussehende eigene.
  // sub: Text unter dem Titel (Zustand) oder { sub, help } (ab 0.52.0: help als Info-Symbol am Titel)
  _card(title, sub, ...kids) {
    let help = null, wiki;
    // ab 3.3.0a4: wiki = eigener Wiki-Abschnitt (gleicher Titel in mehreren Bereichen, z. B. „Jetzt“)
    if (sub && typeof sub === "object" && !sub.nodeType) ({ sub, help, wiki } = sub);
    const card = this._el(customElements.get("ha-card") ? "ha-card" : "div", { class: customElements.get("ha-card") ? "" : "card" });
    const ref = wiki === undefined ? this._wikiRef(title) : wiki;
    const rich = ref ? () => this._openWiki(ref) : null;
    // ab 3.1.5b6: Zurücksetzen nicht mehr je Karte, sondern einmal im Seitenkopf (Fenster mit Auswahl der Karten)
    if (this._labels.CARD_MENU[title] && this._dev && this._resetTitles && !this._resetTitles.includes(title)) this._resetTitles.push(title);
    // ab 3.3.0a5: Hilfe rechts in der Kopfzeile, Kopieren (_sec) direkt hinter der Überschrift;
    // die Überschrift selbst löst nichts mehr aus (vorher ab 2.4.2b2 Titel + Symbol als Hilfe-Auslöser)
    // ab 3.3.2b2: der Hilfetext hängt als Tooltip an der Überschrift; das Symbol sagt nur „Hilfe – Überschrift“ und öffnet die Hilfe
    const tt = this._el("span", { class: "ctt" }, title);
    const hi = help || rich ? this._headHelp(tt, title, help, rich) : null;
    if (hi) hi.classList.add("hhelp");
    // ab 3.3.2b2: Chip „Einrichten“ (Assistent) vor der Hilfe; nur auf der Seite, nicht in Fenstern oder der Modus-Ebene
    const wk = this._resetTitles && !this._wizAll && !this._modeLayer && this._dev ? this._wizFor(title) : null;
    const wchip = wk ? this._wizChip(wk) : null;
    card.append(this._el("div", { class: `card-header${hi || wchip ? " head-sw" : ""}` }, tt,
      hi || wchip ? this._el("span", { style: "flex:1" }) : null, this._tools(wchip, hi)));
    if (sub) card.append(this._el("div", { class: "card-sub" }, sub));
    const content = this._el("div", { class: "card-content" }, ...kids);
    card.append(content);
    card.content = content;
    return card;
  }

  _headHelp(tt, title, help, rich) {
    const hid = `card:${title}`, iid = `cardh:${title}`;
    if (help) {
      this._tip(tt, typeof help === "string" ? this._helpText(help) : help, hid, tt);
      tt.classList.add("hastip"); tt.tabIndex = 0; tt.dataset.tip = hid;
      tt.addEventListener("click", (ev) => { ev.stopPropagation(); this._tipId === hid ? this._hideTip() : this._showTip(hid); });
    }
    const ico = rich ? this._helpIcon(iid) : this._icon("info", "mdi:information-outline", "ⓘ", iid);
    this._tip(ico, this._t("Hilfe – {0}", title), iid, ico);
    ico.addEventListener("click", (ev) => { ev.stopPropagation(); ev.preventDefault(); this._hideTip(); if (rich) rich(); else if (help) this._showTip(hid); });
    return ico;
  }

  // ab 3.3.2b2: Symbole der Überschrift (Einrichten, Zurücksetzen, Hilfe) in einem Pillenrahmen, nur Symbole in einer Größe; Name als Tooltip
  _tools(...els) {
    const e = els.filter(Boolean);
    return e.length ? this._el("span", { class: "htools" }, ...e) : null;
  }

  // ab 0.56.2: Ein/Aus-Schalter in der Kartenüberschrift; aus = Karte zugeklappt (nur Überschrift)
  _headToggle(card, on, onchange, eye = null, modeKey = null) {
    // ab 3.0.2b3: in der Modus-Ebene ersetzt die Moduszeile den Schalter (Karte bleibt offen)
    const mr = modeKey ? this._modeHook(this._modeCtx?.d, modeKey) : null;
    if (mr) { card.content.prepend(mr); return card; }
    // ab 3.1.5b5: Schalter nicht mehr in der Überschrift, sondern als erste Zeile der Karte (Überschrift: Hilfe, Zurücksetzen)
    const head = card.querySelector(".card-header");
    const label = ((head?.querySelector(":scope > .ctt")?.textContent ?? head?.childNodes[0]?.textContent) || "").trim();
    const row = this._row(label, null, ...(eye ? [eye] : []), this._toggle(on, onchange));
    row.classList.add("mainsw"); row.dataset.ck = "enabled";
    if (!on) { card.content.replaceChildren(row, this._el("div", { class: "muted offrow" }, this._t("{0} ist aus. Die Einstellungen bleiben erhalten.", label))); card.classList.add("isoff"); }
    else card.content.prepend(row);
    return card;
  }

  _toggle(checked, onchange, disabled = false) {
    if (customElements.get("ha-switch")) {
      const sw = document.createElement("ha-switch");
      sw.checked = !!checked;
      sw.disabled = !!disabled;
      sw.addEventListener("change", (ev) => onchange(ev.target.checked));
      return sw;
    }
    return this._el("input", { type: "checkbox", class: "sw", checked: !!checked, disabled, onchange: (ev) => onchange(ev.target.checked) });
  }

  // ab 0.52.0: opts = Hilfetext (String/Knoten → Info-Symbol) oder { help, status, lock }.
  // status bleibt sichtbar unter der Bezeichnung (Zustand, kein Hilfetext). lock: Grund der Sperre → Zeile sichtbar,
  // Bedienelemente gesperrt, Schloss; Tooltip über der ganzen Zeile (gesperrte Elemente melden selbst keine Maus).
  _row(label, opts, ...controls) {
    const o = typeof opts === "string" || opts?.nodeType ? { help: opts } : (opts || {});
    const id = `row:${label}`;
    const lt = this._el("span", { class: "lt" }, label);
    // ab 3.2.9a11: Wiki-Verweis als Buch-Symbol neben dem Namen statt Textlink rechts (Schalter bleiben bündig)
    const wk = controls.filter((c) => c?.dataset?.wiki);
    controls = controls.filter((c) => !c?.dataset?.wiki);
    // ab 3.2.8rc6: kein Hinweis „für alle Modi“ mehr; in der Modus-Ebene zeigen nur modusfähige Zeilen ihren Standardwert
    const row = this._el("div", { class: `row${o.lock ? " locked" : ""}` },
      this._el("label", {}, lt, o.status ? this._el("span", { class: "sec" }, o.status) : null),
      ...controls.filter((c) => c != null && c !== false));  // ab 3.2.8rc2: ausgeblendete Knöpfe (null) nicht als „null“ zeigen
    if (!o.lock) { if (o.help) lt.append(this._info(id, o.help)); lt.append(...wk); return row; }
    const content = this._el("div", {}, this._el("b", {}, this._t("Gesperrt")), o.lock);
    if (o.help) content.append(this._el("div", { style: "margin-top:6px;opacity:.85" }, o.help.nodeType ? o.help.cloneNode(true) : this._helpText(o.help)));
    const ico = this._icon("lock", "mdi:lock-outline", "🔒", id);
    lt.append(ico);
    this._tip(row, content, id, ico);
    for (const c of row.querySelectorAll("input, select, button:not(.eye), ha-switch")) c.disabled = true;
    // ab 3.1.0 (HP-146): Grund sichtbar unter der Zeile (auf dem Handy gibt es keinen Tooltip), „Ändern“ führt zur Ursache
    row.append(this._el("div", { class: "lockwhy" }, this._el("span", {}, typeof o.lock === "string" ? o.lock : o.lock.cloneNode(true)),
      o.lockGo ? this._el("button", { type: "button", onclick: () => this._goTo(o.lockGo) }, this._t("Ändern")) : null));
    return row;
  }

  _wikiIco(anchor) {
    const e = this._el("span", { class: "ico wk", tabindex: "0", role: "button", title: this._t("Im Wiki lesen"), "aria-label": this._t("Im Wiki lesen"), "data-wiki": anchor });
    if (customElements.get("ha-icon")) { const i = document.createElement("ha-icon"); i.icon = "mdi:book-open-page-variant-outline"; e.append(i); } else e.append("📖");
    e.addEventListener("click", (ev) => { ev.stopPropagation(); ev.preventDefault(); this._openWiki(anchor); });
    return e;
  }

  // --- Tooltips (ab 0.52.0): ein gemeinsames, festes Element über allem; nach _render() am neuen Anker wieder zeigen ---
  _icon(kind, mdi, fallback, id) {
    const e = this._el("span", { class: `ico ${kind}`, tabindex: "0", "data-tip": id });
    if (customElements.get("ha-icon")) { const i = document.createElement("ha-icon"); i.icon = mdi; e.append(i); } else e.append(fallback);
    return e;
  }

  // host (ab 2.4.2b2): Element, an dem Tooltip und Antippen hängen (z. B. Kartenüberschrift); Symbol wird angehängt
  _info(id, content, onopen, host) {
    // ab 2.4.1b4: Hilfefenster (mit Grafik) eigenes Symbol, damit man sieht, dass mehr dahinter steckt als ein Tooltip
    const ico = onopen ? this._helpIcon(id) : this._icon("info", "mdi:information-outline", "ⓘ", id);
    const e = host || ico;
    if (host) { ico.removeAttribute("tabindex"); host.append(ico); }
    // ab 3.2.7b2: Hinweis auf die ausführliche Hilfe als eigene Zeile unter dem gegliederten Text
    const text = typeof content === "string" ? this._helpText(content) : content;
    this._tip(e, onopen ? this._el("div", {}, text.nodeType ? text.cloneNode(true) : text, this._el("div", { class: "hf" }, this._t("Antippen: ausführliche Hilfe."))) : text, id, e);
    // Touch: Antippen zeigt/verbirgt; nicht an Klapp-Kopfzeilen weiterreichen. ab 0.60.0b5 (HP-111): mit onopen große Hilfe
    e.addEventListener("click", (ev) => { ev.stopPropagation(); ev.preventDefault(); if (onopen) { this._hideTip(); onopen(); } else this._tipId === id ? this._hideTip() : this._showTip(id); });
    return e;
  }

  // ab 3.2.7b2: Hilfetext gegliedert (Absätze, Aufzählung) statt Fließtext; kurzer Text bleibt reiner Text
  _helpText(text) {
    const blocks = helpBlocks(text);
    if (blocks.length === 1 && blocks[0].p !== undefined) return blocks[0].p;
    return this._el("div", { class: "hb" }, ...blocks.map((b) => b.ul
      ? this._el("ul", { class: "hl" }, ...b.ul.map((li) => this._el("li", {}, ...(li.label ? [this._el("b", {}, `${li.label}${li.sep}`), " "] : []), li.text)))
      : this._el("p", { class: "hp" }, b.p)));
  }

  _helpIcon(id) {
    const e = this._icon("info more chip", "mdi:book-open-page-variant-outline", "📖", id);
    e.append(this._el("span", {}, this._t("Hilfe")));
    return e;
  }

  _tip(el, content, id, anchor) {
    this._tips = this._tips || new Map();
    // gleiche ID mehrfach (z. B. Zeile in zugeklappter Karte): alle merken, gezeigt wird der sichtbare Anker
    const prev = this._tips.get(id);
    const t = { content, anchor, el, alt: prev ? [...prev.alt, prev] : [] };
    this._tips.set(id, t);
    el.addEventListener("mouseenter", () => this._showTip(id));
    el.addEventListener("mouseleave", () => this._hideTip(id));
    if (anchor === el) { el.addEventListener("focus", () => this._showTip(id)); el.addEventListener("blur", () => this._hideTip(id)); }
  }

  _showTip(id, retry) {
    const t = this._tips?.get(id);
    if (!t || !t.anchor.isConnected) return this._hideTip();
    // ab 0.59.0b5: Anker nach Neuzeichnen noch ohne Layout (0×0) -> nicht links oben anzeigen, einen Frame später erneut
    let a = t.anchor.getBoundingClientRect();
    if (!a.width && !a.height) {
      const v = t.alt.find((x) => x.anchor.isConnected && x.anchor.getBoundingClientRect().width);
      if (v) { t.anchor = v.anchor; t.content = v.content; t.el = v.el; a = t.anchor.getBoundingClientRect(); }
    }
    if (!a.width && !a.height) {
      if (this._tipEl) this._tipEl.style.display = "none";
      if (!retry) { this._tipId = id; requestAnimationFrame(() => { if (this._tipId === id) this._showTip(id, true); }); }
      else this._tipId = null;
      return;
    }
    let box = this._tipEl;
    if (!box || !box.isConnected) { box = this._tipEl = this._el("div", { class: "tooltip", role: "tooltip" }); this.shadowRoot.append(box); }
    box.replaceChildren(typeof t.content === "string" ? t.content : t.content.cloneNode(true));
    box.classList.toggle("rich", !!box.querySelector(".hb"));
    box.style.display = "block";
    this._tipId = id;
    const r = a;
    const w = box.offsetWidth, h = box.offsetHeight;
    box.style.left = `${Math.max(8, Math.min(r.left + r.width / 2 - w / 2, innerWidth - w - 8))}px`;
    box.style.top = `${r.top - h - 8 >= 8 ? r.top - h - 8 : r.bottom + 8}px`;
  }

  _hideTip(id) {
    if (id && this._tipId !== id) return;
    this._tipId = null;
    if (this._tipEl) this._tipEl.style.display = "none";
  }

  // --- Abhängigkeiten (ab 0.52.0): Wert einer Einstellung (ohne Entität aus d.settings, sonst Entitätszustand) ---
  _val(d, key) {
    if ((d.panel_only || []).includes(key)) return d.settings?.[key]?.available ? d.settings[key].value : undefined;
    const st = this._st(d, key);
    if (!st || ["unavailable", "unknown"].includes(st.state)) return undefined;
    return st.entity_id.startsWith("switch.") ? st.state === "on" : st.state;
  }

  // Grund, warum key gerade nicht wirkt (null = frei). Unbekannte Werte sperren nicht.
  // ab 0.59.0: Wecken, Startseite und automatische Helligkeit hängen nicht mehr an „Automatisch ausschalten“.
  _lock(d, key) {
    const feat = (f, name) => (d.off || []).includes(f) ? this._t("{0} ist im Bereich Hardware abgewählt.", name) : null;
    switch (key) {
      case "proximity_action": return feat("proximity", this._t("Der Näherungssensor"));
      case "auto_brightness": return feat("lux", this._t("Der Lichtsensor"));
      // ab 3.1.5b9 (HP-150): mit Kopfzeile führt deren Pfeil zurück, der runde Knopf erscheint nie
      case "sub_back": case "sub_back_views":
        return this._val(d, "header") === true ? this._t("Die Titelleiste ist an: Zurück geht über den Pfeil in der Titelleiste.") : null;
      case "lux_dark": case "lux_bright":
        return this._lock(d, "auto_brightness");  // ab 0.64.0 (R3): ohne Auto-Helligkeit ausgeblendet statt gesperrt
      default: return null;
    }
  }

  // Sperrgrund für „nicht verfügbar“
  _offReason(d, key) {
    if (key === "theme_mode") return this._t("Nur bei Themes mit Hell- und Dunkel-Variante.");
    return d.online ? this._t("Gerade nicht verfügbar.") : this._t("Nicht verfügbar: Display getrennt.");
  }

  // ab 0.60.0: Zahlenfeld einheitlich (gleiche Breite wie Auswahlfelder, Einheit im Feld)
  _num(value, { min, max, step, unit, disabled } = {}, onchange) {
    return this._el("span", { class: "num" }, this._el("input", { type: "number", min, max, step, value: value ?? "", disabled: !!disabled,
      onchange: (ev) => { if (ev.target.value !== "") onchange(Number(ev.target.value)); } }), unit ? this._el("span", { class: "unit" }, unit) : null);
  }

  _select(value, options, onchange) {
    return this._el("select", { onchange: (ev) => onchange(ev.target.value) },
      options.map(([v, l]) => this._el("option", { value: v, selected: v === value }, l)));
  }

  // ab 0.63.0b3: Grund der Overlays nach der Textfarbe des Themes statt nach dem HA-Modus – Themes wie visionOS haben
  // auch im Hellmodus hellen Text auf dunklem Glas; heller Grund machte die Fenster dort unlesbar
  _darkText() {
    const c = getComputedStyle(this).getPropertyValue("--primary-text-color").trim();
    const m = c.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
    let rgb = null;
    if (m) { const h = m[1].length === 3 ? m[1].replace(/./g, "$&$&") : m[1]; rgb = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)); }
    else { const r = c.match(/rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)/); if (r) rgb = r.slice(1, 4).map(Number); }
    if (!rgb) return !!this._hass?.themes?.darkMode;
    return (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255 > 0.5;
  }

  // ab 0.63.0b2: Unteroption einer Zeile (eingerückt mit Linie); null bleibt null
  _sub(el) { el?.classList.add("sub"); return el; }

  // ab 0.63.0b2: Mehrfachauswahl (Aufklappliste mit Häkchen, mind. ein Eintrag); offen/zu bleibt beim Neuzeichnen
  _multi(key, values, options, onchange) {
    const open = this._multiOpen || (this._multiOpen = new Set());
    const sel = new Set(values);
    const label = options.filter(([v]) => sel.has(v)).map(([, l]) => l).join(", ") || this._t("– wählen –");
    const det = this._el("details", { class: "multi", ontoggle: () => { det.open ? open.add(key) : open.delete(key); } },
      this._el("summary", { title: label }, label),
      this._el("div", { class: "list" }, options.map(([v, l]) => this._el("label", {}, this._el("input", { type: "checkbox", checked: sel.has(v),
        onchange: (ev) => { const next = options.map(([x]) => x).filter((x) => (x === v ? ev.target.checked : sel.has(x))); if (next.length) onchange(next); else ev.target.checked = true; } }), l))));
    det.open = open.has(key);
    return det;
  }

  // ab 0.63.0: Segmentauswahl (wenige gleichrangige Möglichkeiten oben in einer Karte, z. B. Schoner-Inhalt, Fotoquelle)
  // ab 0.64.0 (Bedienkonzept R2): small = kleine Segmentauswahl in der Zeile (Breite --ctl) statt Hauptwahl über die ganze Karte
  _seg(value, options, onchange, small = false) {
    return this._el("div", { class: `seg${small ? " sm" : ""}`, role: "radiogroup" }, options.map(([v, l]) => this._el("button", { class: v === value ? "on" : "",
      role: "radio", "aria-checked": String(v === value), title: l, onclick: () => { if (v !== value) onchange(v); } }, l)));
  }

  // ab 0.64.0 (R2): 1 aus 2–3 kurzen Werten = kleines Segment, sonst Auswahlfeld
  _pick(value, options, onchange, disabled = false) {
    const short = options.length >= 2 && options.length <= 3 && options.every(([, l]) => String(l).length <= (options.length === 2 ? 14 : 10));
    if (!short || options.every(([v]) => v !== value)) { const s = this._select(value, options, onchange); s.disabled = !!disabled; return s; }
    const seg = this._seg(value, options, onchange, true);
    if (disabled) for (const b of seg.children) b.disabled = true;
    return seg;
  }

  // ab 0.64.0 (R2): Uhrzeit in gleicher Breite wie alle Werte
  _time(value, onchange) {
    return this._el("span", { class: "num" }, this._el("input", { type: "time", value: value || "", onchange: (ev) => { if (ev.target.value) onchange(ev.target.value); } }));
  }

  // ab 0.64.0 (R4): Freitext mit kontextabhängigem Knopf – „Speichern“ (bzw. add) bei geändertem Text, „Löschen“ wenn ein Wert
  // hinterlegt und das Feld geleert ist, sonst kein Knopf. onsave("") löscht.
  _text(value, { placeholder, type = "text", add } = {}, onsave) {
    const cur = value || "";
    const input = this._el("input", { type, value: add ? "" : cur, placeholder: placeholder || "", autocomplete: "off" });
    const btn = this._el("button", { class: "t", onclick: () => { const x = input.value.trim(); onsave(x); } });
    const mode = () => {
      const x = input.value.trim();
      const changed = add ? !!x : x !== cur;
      const del = !add && !x && !!cur;
      btn.textContent = add ? this._t("Hinzufügen") : del ? this._t("Löschen") : this._t("Speichern");
      btn.classList.toggle("danger", del);
      btn.style.display = changed ? "" : "none";
    };
    input.addEventListener("input", mode);
    input.addEventListener("keydown", (ev) => { if (ev.key === "Enter" && btn.style.display !== "none") btn.click(); });
    mode();
    return this._el("div", { class: "pxk" }, input, btn);
  }

  // ab 0.64.0 (R1/R3): Gruppenzeile über zusammengehörigen Schaltern statt einer Zeile ohne Steuerelement
  _group(title, help) {
    const t = this._el("div", { class: "grp" }, this._el("span", {}, title));
    if (help) t.append(this._info(`grp:${title}`, help));
    return t;
  }

  // ab 0.64.0 (R5): eine Rückmeldung für alles – kurzer Hinweis unten, Fehler bleiben länger stehen
  _toast(text, err = false) {
    if (!text) return;
    clearTimeout(this._toastTimer);
    this._toastMsg = { text: String(text), err };
    this._renderToast();
    this._toastTimer = setTimeout(() => { this._toastMsg = null; this._renderToast(); }, err ? 7000 : 2500);
  }

  _renderToast() {
    const r = this.shadowRoot;
    if (!r) return;
    r.querySelector(".toast")?.remove();
    const m = this._toastMsg;
    if (!m) return;
    r.append(this._el("div", { class: `toast${m.err ? " err" : ""}${this._darkText() ? " dark" : ""}`, role: "status" },
      this._el("span", { class: "tm" }, m.err ? "!" : "✓"), this._el("span", { class: "tt" }, m.text),
      this._el("button", { class: "x", title: this._t("Schließen"), "aria-label": this._t("Schließen"), onclick: () => { this._toastMsg = null; this._renderToast(); } }, "✕")));
  }

  // ab 3.0.0b4: Wiki direkt aus der Titelleiste (gleiches Buch-Symbol wie die Hilfe an den Karten)
  _wikiBtn() {
    const a = this._el("button", { class: "help", title: this._t("Wiki"), "aria-label": this._t("Wiki"), onclick: () => this._openWiki("Home") });
    if (customElements.get("ha-icon")) { const i = document.createElement("ha-icon"); i.icon = "mdi:book-open-page-variant-outline"; a.append(i); } else a.append("📖");
    return a;
  }

  // ab 2.2.3 (#22): short label = area; if several displays share the area, the device name (as set in HA) instead
  _dname(d) {
    if (!d) return "";
    const ds = this._data?.displays || [];
    if (d.area && ds.filter((y) => y.area === d.area).length < 2) return d.area;
    return d.name || d.area || d.id;
  }

  // ab 3.2.0: ESP-Displays (Firmware HA Panel ESP). Eigene Seite statt der Android-Bereiche: Dashboard, Vorschau,
  // Anpassungen je Entität (nur fürs ESP-Display, das Dashboard bleibt unverändert) und was nicht übertragen wird.
  async _espLoad() {
    try { this._esp = await this._hass.callWS({ type: "hapanel/esp/list" }); } catch (e) { this._esp = []; }
    if (this._esp.length && !this._esp.some((x) => x.device_id === this._espSel)) this._espSel = this._esp[0].device_id;
    if (!this._esp.length) this._espView = false;
  }

  _espBtn(ds) {
    if (!this._esp?.length || !ds.length) return null;
    const on = !!this._espView;
    return this._el("button", { class: "devpill espbtn", type: "button", title: on ? this._t("Zurück zu den Displays") : this._t("ESP-Displays"),
      onclick: () => { this._espView = !on; this._render(); } }, on ? `← ${this._t("Displays")}` : this._t("ESP-Displays ({0})", this._esp.length));
  }

  _espDashboards() {
    if (this._espDash) return this._espDash;
    this._espDash = [["lovelace", this._t("Übersicht (Standard)")]];
    this._hass.callWS({ type: "lovelace/dashboards/list" }).then((list) => {
      for (const x of list) this._espDash.push([x.url_path, x.title || x.url_path]);
      this._render();
    }).catch(() => { /* nur Standard */ });
    return this._espDash;
  }

  _espViews(dash) {
    this._espViewCache ||= {};
    if (this._espViewCache[dash]) return this._espViewCache[dash];
    this._espViewCache[dash] = [];
    this._hass.callWS({ type: "lovelace/config", url_path: dash === "lovelace" ? null : dash }).then((cfg) => {
      // Kennung wie in der Integration: path, sonst Position
      this._espViewCache[dash] = (cfg.views || []).map((v, i) => [String(v.path || i), v.title || v.path || String(i + 1)]);
      this._render();
    }).catch(() => { /* Strategie-Dashboard o. Ä.: nur „Alle Ansichten“ */ });
    return this._espViewCache[dash];
  }

  async _espCall(msg) {
    try { await this._hass.callWS(msg); await this._espLoad(); } catch (e) { this._toast(this._t("Fehler: {0}", e.message || e), true); }
    this._render();
  }

  _espReason(r) {
    return { unsupported: this._t("Kartentyp wird nicht übertragen"), no_entity: this._t("Karte ohne Entität"),
      strategy_view: this._t("Automatisch erzeugte Ansicht (Strategie)"), too_many_pages: this._t("Mehr als 8 Seiten") }[r] || r;
  }

  _espTileValue(t) {
    const st = this._hass.states[t.e];
    if (!st) return "–";
    if (t.k === "light" && st.state === "on" && st.attributes.brightness != null) return `${Math.round(st.attributes.brightness / 2.55)} %`;
    if (t.k === "light" || t.k === "switch") return st.state === "on" ? this._t("An") : st.state === "off" ? this._t("Aus") : st.state;
    if (t.k === "scene") return "";
    return st.attributes.unit_of_measurement ? `${st.state} ${st.attributes.unit_of_measurement}` : st.state;
  }

  _espPage() {
    const e = this._esp.find((x) => x.device_id === this._espSel) || this._esp[0];
    const dash = this._espDashboards();
    const dashOpts = dash.some(([v]) => v === e.dashboard) ? dash : [...dash, [e.dashboard, e.dashboard]];
    const views = this._espViews(e.dashboard);
    const set = (dashboard, view) => this._espCall({ type: "hapanel/esp/set", device_id: e.device_id, dashboard, view });
    const ov = e.overrides || {};
    const adjust = (entity, change) => {
      const next = { ...(ov[entity] || {}), ...change };
      for (const k of Object.keys(next)) if (next[k] == null || next[k] === false || next[k] === "") delete next[k];
      return this._espCall({ type: "hapanel/esp/override", device_id: e.device_id, entity, value: Object.keys(next).length ? next : null });
    };
    const lay = e.layout || {};
    const cols = lay.cols || 3, rows = lay.rows || 3;
    const out = [];
    out.push(this._card(this._t("ESP-Display"), { sub: e.online ? this._t("verbunden") : this._t("getrennt – das Layout geht raus, sobald es sich meldet"),
      help: this._t("Das Display zeigt ein bestehendes Dashboard. Änderungen am Dashboard kommen von selbst aufs Display. Anpassungen unten gelten nur für das ESP-Display.") },
      this._esp.length > 1 ? this._row(this._t("Display"), null, this._select(e.device_id, this._esp.map((x) => [x.device_id, x.name]), (v) => { this._espSel = v; this._espHit = null; this._render(); })) : null,
      this._row(this._t("Dashboard"), null, this._select(e.dashboard, dashOpts, (v) => set(v, null))),
      this._row(this._t("Ansicht"), this._t("Jede Ansicht wird zu eigenen Seiten, zwischen denen man am Display wischt."),
        this._select(e.view ?? "", [["", this._t("Alle Ansichten")], ...views], (v) => set(e.dashboard, v || null)))));
    const pages = (lay.pages || []).map((p, i) => this._el("div", { class: "esppage" },
      this._el("div", { class: "ept" }, `${i + 1} · ${p.title}`),
      this._el("div", { class: "espscreen", style: `grid-template-columns: repeat(${cols}, 1fr); grid-template-rows: repeat(${rows}, 1fr);` },
        p.tiles.map((t) => this._el("button", { type: "button", class: `et k-${t.k}${(t.k === "light" || t.k === "switch") && this._hass.states[t.e]?.state === "on" ? " on" : ""}`,
          style: `grid-column: ${t.c + 1} / span ${t.w}; grid-row: ${t.r + 1} / span ${t.h};`, title: t.e || t.n, disabled: !t.e,
          onclick: () => { this._espHit = t.e; this._render(); } },
          this._el("span", { class: "en" }, t.n), t.e ? this._el("span", { class: "ev" }, this._espTileValue(t)) : null)))));
    out.push(this._card(this._t("Vorschau"), { help: this._t("So ordnet das Display die Kacheln an. Antippen springt zur Anpassung der Kachel.") },
      pages.length ? this._el("div", { class: "esppages" }, pages) : this._el("div", { class: "muted" }, this._t("Nichts zu zeigen – im gewählten Dashboard gibt es keine übertragbaren Karten."))));
    const tiles = [];
    for (const p of lay.pages || []) for (const t of p.tiles) if (t.e && !tiles.some((x) => x.e === t.e)) tiles.push(t);
    const tileRows = tiles.map((t) => {
      const o = ov[t.e] || {};
      const row = this._row(t.n, { status: t.e }, this._el("div", { class: "espctl" },
        this._select(String(o.w || ""), [["", this._t("Breite automatisch")], ...Array.from({ length: cols }, (_, i) => [String(i + 1), this._t("{0} Spalten", i + 1)])],
          (v) => adjust(t.e, { w: v ? Number(v) : null })),
        this._text(o.n || "", { placeholder: this._t("Name wie im Dashboard") }, (n) => adjust(t.e, { n })),
        this._el("button", { class: "t", type: "button", onclick: () => adjust(t.e, { hide: true }) }, this._t("Ausblenden"))));
      row.dataset.ent = t.e;
      return row;
    });
    out.push(this._card(this._t("Kacheln anpassen"), { help: this._t("Nur für dieses ESP-Display: Breite, Name oder ausblenden. Das Dashboard selbst bleibt unverändert.") },
      ...(tileRows.length ? tileRows : [this._el("div", { class: "muted" }, this._t("Keine Kacheln."))])));
    if ((e.hidden || []).length) {
      out.push(this._card(this._t("Ausgeblendet"), null, ...e.hidden.map((h) => this._row(h.n, { status: `${h.e} · ${h.view}` },
        this._el("button", { class: "t", type: "button", onclick: () => adjust(h.e, { hide: null }) }, this._t("Wieder zeigen"))))));
    }
    out.push(this._card(this._t("Nicht übertragen"), { help: this._t("Diese Karten des Dashboards kann das ESP-Display nicht zeigen. Am Dashboard ändert sich dadurch nichts.") },
      ...((e.skipped || []).length ? e.skipped.map((x) => this._row(x.card, { status: x.view }, this._el("span", { class: "muted" }, this._espReason(x.reason))))
        : [this._el("div", { class: "muted" }, this._t("Alles wird übertragen."))])));
    if (this._espHit) {
      const hit = this._espHit; this._espHit = null;
      queueMicrotask(() => {
        const row = [...this.shadowRoot.querySelectorAll(".row")].find((x) => x.dataset.ent === hit);
        if (row) { row.classList.add("hit"); try { row.scrollIntoView({ block: "center" }); } catch (err) { /* egal */ } }
      });
    }
    return out;
  }

  _render() {
    this.setAttribute("lang", this._language);
    const r = this.shadowRoot;
    const tip = this._tipId;
    this._tips = new Map();
    // ab 3.2.9a5: Bildlauf des offenen Fensters merken (Neuzeichnen desselben Fensters springt sonst nach oben)
    if (!this._modal && this._modalStack?.length) { this._modal = this._modalStack.pop(); this._modalAnim = "page"; }
    const mb = r.querySelector(".modalbg:not(.out) .modal-body");
    if (mb && this._modal && !this._modalAnim) this._modalTop = mb.scrollTop;
    r.innerHTML = "";
    this._tipEl = null;
    queueMicrotask(() => { if (this._waitBox && !this._waitBox.isConnected) r.append(this._waitBox); });
    queueMicrotask(() => { this._tipId = null; if (tip) this._showTip(tip); });
    queueMicrotask(() => this._renderToast());
    r.append(this._el("style", {}, css));
    // Seitenmenü-Knopf nur schmal (Handy), wie in HA; breit bleibt die Seitenleiste ohnehin sichtbar
    const menu = this._narrow ? this._el("button", { class: "menu", title: this._t("Menü"),
      onclick: () => this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true })) }, "☰") : null;
    const ds = this._data?.displays || [];
    r.append(this._el("div", { class: "header" }, this._el("div", { class: "toolbar" }, menu, this._el("div", { class: "title" }, "HA Panel"),
      ds.length && !this._espView ? (ds.length > 1 && !this._phone() ? this._devTabs(ds) : this._devPill(ds)) : null,
      this._espBtn(ds),
      ds.length ? this._el("div", { class: "hsearch" }) : this._el("label", { class: "language" }, this._el("span", {}, this._t("Sprache")), this._languageControl()),
      this._el("span", { class: "hmode" }), this._wikiBtn())));
    const ui = this._uiOpt();
    const w = this._el("div", { class: `wrap${ui.help ? "" : " nohelp"}${ui.ents ? " ents" : ""}` });
    r.append(w);
    queueMicrotask(() => {
      r.querySelectorAll(".modalbg:not(.out)").forEach((x) => x.remove());  // ab 0.64.0: zwei Neuzeichnungen im selben Takt hängten das Fenster doppelt an
      const m = this._modalEl();
      if (!m) return;
      r.append(m);
      const f = m.querySelector("[data-autofocus]");
      ((!this._modalFocused && f) || m.querySelector(".modal")).focus({ preventScroll: true }); this._modalFocused = true;
    });
    if (!this._modal) this._modalFocused = false;
    if (!this._data) { w.append(this._card("HA Panel", null, this._el("div", { class: "muted" }, this._msg || this._t("Lädt …")))); return; }
    if (this._espView || (!ds.length && this._esp?.length)) { w.append(this._el("div", { class: "col" }, ...this._espPage())); return; }
    if (!ds.length) { w.append(this._card("HA Panel", null, this._t("Noch kein Display eingerichtet."))); return; }
    const d = this._dev;
    this._lastSig = this._sig();
    this._stale = false;
    // ab 3.1.0: Liste + Detail statt Bereichs-Reiter; Bereiche, die das Gerät nicht kann, fehlen
    const areas = this._areasFor(d);
    let area = this._areaKey();
    if (!areas.includes(area)) area = this._area = "overview";
    // ab 3.0.2: Modus-Ebene (Pille „Einstellungen für“) – Bereiche zeigen dann die Einstellungen des gewählten Modus
    const ml = this._modeLayerOf(d);
    const build = this._areaBuild(d, area);
    if (this._subp && this._subp.area !== area) this._subp = null;
    this._subCap = null;
    this._resetTitles = [];
    const [left, right] = ml ? this._modeLayerArea(d, ml, area, build) : build();
    const cap = this._subp ? this._subCap : null;
    this._subCap = null;
    if (this._subp && !cap) this._subp = null;  // Gruppe gibt es (auf diesem Gerät) nicht → Bereich zeigen
    // ab 3.1.0b3: eine Spalte wie im Entwurf; kleine Gruppen stehen als eigene Karten auf der Seite, große bleiben Unterseiten
    const lc = cap ? [this._card(cap.g.title, null, ...cap.rows)] : this._hoist([...left, ...right].filter(Boolean));
    const aname = this._labels.AREAS.find(([k]) => k === area)?.[1] || "";
    // ab 3.1.0b4: heißt die erste Karte wie der Bereich, wandert ihr Kopf (Hilfe, Menü, Hauptschalter) in den Seitenkopf; aus = Hinweis statt leerer Karte
    let phead = null;
    const c0 = cap ? null : lc[0];
    const h0 = c0?.querySelector?.(":scope > .card-header");
    if (h0 && (h0.querySelector(":scope > .ctt")?.textContent ?? h0.childNodes[0]?.textContent)?.trim() === aname) {
      phead = h0; h0.remove(); h0.classList.add("phd");
      const body = c0.content && c0.contains(c0.content) ? c0.content : null;
      // ab 3.1.5b4: der Kopierknopf bleibt beim ersten Abschnitt, der dafür die Überschrift „Allgemein“ bekommt
      const cp = h0.querySelector(":scope > .kcopy");
      if (cp) cp.remove();
      if (!body) lc[0] = this._el("div", { class: "offnote" }, this._t("{0} ist aus. Die Einstellungen bleiben erhalten.", aname));
      else if (!body.childElementCount) lc.shift();
      else if (cp) c0.prepend(this._el("div", { class: "card-header head-sw" }, this._el("span", { class: "ctt" }, c0.dataset.gen || this._t("Allgemein")), cp));
      else c0.classList.add("nohead");
    }
    if (cap) lc[0].classList.add("nohead");
    // ab 3.1.5b6: Seitenkopf = Titel, Hilfe, Modus-Auswahl | rechts Kopieren (Unterseite) und Zurücksetzen (Fenster mit Kartenauswahl)
    const mp = cap ? null : this._modePill(d);
    const rt = ml ? [] : this._resetTitles.slice();
    this._resetTitles = null;
    const rbtn = rt.length ? this._el("button", { class: "kmenu kreset", type: "button", title: this._t("Auf Standard zurücksetzen"), "aria-label": this._t("Auf Standard zurücksetzen"),
      onclick: (ev) => { ev.stopPropagation(); this._resetOpen(rt); } }, customElements.get("ha-icon") ? this._el("ha-icon", { icon: "mdi:restore" }) : "↺") : null;
    if (phead) phead.querySelectorAll(":scope > span[style]").forEach((x) => x.remove());
    // ab 3.3.0a5: Hilfe auch im Seitenkopf ganz rechts, Kopieren (Unterseite) direkt hinter dem Titel
    const ptools = phead?.querySelector(":scope > .htools") || null;
    ptools?.remove();
    const phelp = ptools?.querySelector(":scope > .hhelp") || null;
    const pwk = ml || cap ? null : this._wizForArea(d, area);
    const pwiz = pwk ? this._wizChip(pwk) : ptools?.querySelector(":scope > .hwiz") || null;
    // ab 3.3.0a1: Umschalter Modus/Benutzer als Symbol in der Kopfzeile (vor dem Wiki) statt Pille im Seitenkopf
    if (mp) r.querySelector(".toolbar .hmode")?.append(mp);
    const wb = ml ? null : this._wizBanner(d);
    w.append(...(ml ? [this._modeBanner(d, ml)] : []), ...(wb ? [wb] : []), this._el("div", { class: "col" }, ...lc));
    // ab 3.3.2b2: neues Display → Grundeinstellungen öffnen sich einmal von selbst
    if (d.setup_pending && !this._modal && !(this._wizAuto || (this._wizAuto = new Set())).has(d.id)) { this._wizAuto.add(d.id); queueMicrotask(() => { if (!this._modal) this._wizOpen("basic"); }); }
    // ab 3.3.2b2: nach einem Sprung „Zurück zu …“ über dem Seitenkopf (bleibt beim Blättern sichtbar)
    if (this._backSt?.length && this._backSt[this._backSt.length - 1].dev !== this._sel) this._navReset();
    const bk = this._backSt?.length ? this._backSt[this._backSt.length - 1] : null;
    const backbar = bk ? this._el("div", { class: "backbar" }, this._el("button", { type: "button", class: "backto", onclick: () => this._backGo() },
      this._el("span", { class: "ba" }, "←"), this._el("span", {}, this._t("Zurück zu „{0}“", bk.label)))) : null;
    const main = this._el("div", { class: "main one" }, backbar, this._el("div", { class: `pagehead${cap ? " deep" : ""}` },
      this._el("button", { class: "back", type: "button", title: this._t("Zurück"), "aria-label": this._t("Zurück"),
        onclick: () => { if (this._subp) { this._closeSub(); return; } this._view = "nav"; this._modal = null; this._navReset(); this._modalStack = []; this._hideTip(); this._render(); } }, "←"),
      cap ? this._el("span", { class: "crumb" }, this._el("button", { type: "button", onclick: () => this._closeSub() }, aname), this._el("span", { class: "sep" }, "›"), this._el("span", {}, cap.g.title))
        : (phead || this._el("span", { class: "ptitle" }, aname)),
      cap && cap.g.ids ? this._secBtn(cap.g.ids, cap.g.title) : null,
      this._el("span", { class: "phsp", style: "flex:1" }), this._tools(pwiz, rbtn, phelp)), w);
    r.append(this._el("div", { class: `shell v-${this._view === "page" ? "page" : "nav"}` }, this._nav(d, areas, area), main));
    // Suche: breit in der Kopfzeile, schmal über der Bereichsliste
    if (!this._mq) { this._mq = matchMedia("(max-width: 870px)"); this._mq.addEventListener("change", () => this._render()); }
    const slot = r.querySelector(".hsearch"), sb = r.querySelector(".side .searchbox");
    if (slot && sb && !this._mq.matches) slot.append(sb);
    if (this._hit) {
      const hit = this._hit; this._hit = null;
      queueMicrotask(() => {
        const row = [...r.querySelectorAll(".main .row")].find((x) => x.querySelector(":scope > label > .lt")?.childNodes[0]?.textContent?.trim() === hit);
        if (row) { row.classList.add("hit"); try { row.scrollIntoView({ block: "center" }); } catch (e) { /* egal */ } }
      });
    }
    if (this._jump) {
      const j = this._jump;
      queueMicrotask(() => {
        const row = this._jumpEl(r, j);
        if (!row && --this._jumpTries > 0) return;
        this._jump = null;
        if (row) { row.classList.add("hit"); try { row.scrollIntoView({ block: "center" }); } catch (e) { /* egal */ } }
      });
    }
    if (area === "thermostat" && !ml) { const bar = this._saveBar(d); if (bar) { r.append(bar); w.style.paddingBottom = "72px"; } }
    else { const bar = this._offerBar(d); if (bar) { r.append(bar); w.style.paddingBottom = "72px"; } }
    if (!this._focusOut) {
      this._focusOut = true;
      this.shadowRoot.addEventListener("focusout", () => setTimeout(() => { if (this._stale && !this.shadowRoot.activeElement) this._render(); }, 0));
    }
  }

  // Bauer je Bereich: liefert [linke Spalte, rechte Spalte]
  _areaBuild(d, area) {
    return {
      overview: () => this._areaOverview(d), dash: () => this._areaDash(d), screen: () => this._areaScreen(d), saver: () => this._areaSaver(d),
      timer: () => [[...this._timer(d)], []], badges: () => [[...this._liveBadges(d), this._bpCard()], []], voice: () => [[this._voice(d)], []], gestures: () => [[...this._gestures(d)], []],
      thermostat: () => this._thermostat(d), hardware: () => { const [io, sens, bt, music] = this._features(d); return [[this._presence(d), io, this._offlineCard(d)], [sens, this._webrtcCard(d), bt, music]]; },
      battery: () => [this._battery(d) || [], []], system: () => this._areaSystem(d), modes: () => this._areaModes(d),
    }[area];
  }

  // ab 3.1.0b3: Status als Karte in der Übersicht (vorher Pillen über jedem Bereich): Verbindung, Versionen, Diagnose, Befunde, Geräteseite
  _statCard(d) {
    const cell = (k, v, o = {}) => this._el(o.onclick ? "button" : "div", { class: `cell${o.bad ? " bad" : ""}`, type: o.onclick ? "button" : null, title: o.title || null, onclick: o.onclick || null },
      this._el("small", {}, k), this._el("strong", {}, v));
    const box = this._el("div", { class: "stat" });
    box.append(cell(this._t("Verbindung"), d.online ? this._t("verbunden") : this._t("getrennt"), { bad: !d.online }));
    if (d.app_version) box.append(cell("App", d.app_version));
    if (this._data?.version) box.append(cell("Integration", this._data.version));
    for (const [k, l] of this._labels.DIAGNOSE.slice(1)) {
      const st = this._st(d, k);
      if (st && !["unavailable", "unknown"].includes(st.state)) box.append(cell(l, this._fmt(st)));
    }
    const pr = d.settings?.problems;
    // ab 2.2.3b3: automatische Dashboards erzeugen keine Reparatur – Befunde nicht rot, Liste unter System › Diagnose
    const prAuto = !!pr?.attributes?.auto;
    if (pr?.available && pr.value != null) box.append(cell(this._t("Befunde"), String(pr.value), { bad: !!Number(pr.value) && !prAuto,
      title: prAuto ? this._t("Automatisches Dashboard: Karten, die HA Panel nur teilweise zeichnet. Keine Reparatur, Liste unter System › Diagnose") : this._t("Details: System › Diagnose"),
      onclick: () => this._goTo("system", "c:" + this._t("Prüfen und Fehler melden")) }));
    const card = this._card(d.name || this._t("Display"), null, box);
    if (d.ha_device) card.content.append(this._row(d.app === "stargate" && d.is_shelly !== false ? this._t("Shelly-Gerät öffnen") : this._t("Gerät öffnen"), null,
      this._el("button", { class: "t", type: "button", title: this._t("Geräteseite in Home Assistant öffnen"),
        onclick: () => { history.pushState(null, "", `/config/devices/device/${d.ha_device}`); window.dispatchEvent(new CustomEvent("location-changed")); } }, this._t("Öffnen"))));
    // ab 3.2.9a8: Softwareupdate direkt unter „Gerät öffnen“ (vorher eigene Karte „Update“)
    const upd = this._r(d, "app_update");
    if (upd) card.content.append(upd);
    return card;
  }

  // Display-Auswahl in der Kopfzeile (ab 3.1.0b3, vorher Reiter): Pille mit Verbindungspunkt, Antippen öffnet die Liste
  _devPill(ds) {
    const d = ds.find((x) => x.id === this._sel) || ds[0];
    return this._el("button", { class: "devpill", type: "button", title: this._t("Display wählen"), "aria-label": this._t("Display wählen"), onclick: () => this._devPicker() },
      this._el("span", { class: `dot${d.online ? "" : " off"}` }), this._el("span", { class: "n" }, this._dname(d)), this._el("span", { class: "car" }, "▾"));
  }

  // ab 3.1.1b4: Handy (≤ 600 px) behält die Pille; Desktop/Tablet zeigen Reiter
  _phone() {
    if (!this._mqPhone) { this._mqPhone = matchMedia("(max-width: 600px)"); this._mqPhone.addEventListener("change", () => this._render()); }
    return this._mqPhone.matches;
  }

  // Display-Reiter mit Überlauf: alle Reiter zeichnen, dann von rechts nach links einzeln in die Auswahl „Weitere“ legen, bis es passt
  _devTabs(ds) {
    const pick = (id) => { if (this._dragged || id === this._sel) return; this._sel = id; this._resetDraft(); this._msg = ""; this._render(); };
    const bar = this._el("div", { class: "tabs devtabs", role: "tablist" });
    for (const x of ds) {
      const t = this._el("div", { class: `tab${x.id === this._sel ? " on" : ""}`, role: "tab", tabindex: "0", "data-id": x.id,
        title: [x.name !== this._dname(x) ? x.name : null, x.online ? this._t("verbunden") : this._t("getrennt")].filter(Boolean).join(" · "),
        onclick: () => pick(x.id), onkeydown: (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(x.id); } }, onpointerdown: (e) => this._dragStart(e) },
        this._el("span", { class: `dot${x.online ? "" : " off"}` }), this._el("span", {}, this._dname(x)));
      bar.append(t);
    }
    const more = this._el("div", { class: "tab more", hidden: true });
    bar.append(more);
    const fit = () => {
      if (!bar.isConnected || this._dragging) return;
      const tabs = [...bar.querySelectorAll(".tab[data-id]")];
      tabs.forEach((t) => { t.hidden = false; }); more.hidden = true;
      if (bar.scrollWidth <= bar.clientWidth + 1) return;
      more.hidden = false;
      let n = tabs.length;
      const fill = () => {
        const rest = ds.slice(n);
        const cur = rest.find((x) => x.id === this._sel);
        more.className = `tab more${cur ? " on" : ""}`;
        const sel = this._el("select", { "aria-label": this._t("Weitere Displays"), onchange: (e) => {
          const v = e.target.value;
          if (v === "\u0000order") { e.target.value = cur ? cur.id : ""; this._devPicker(); } else pick(v);
        } },
          cur ? null : this._el("option", { value: "", disabled: true, hidden: true }, this._t("Weitere ({0})", rest.length)),
          rest.map((x) => this._el("option", { value: x.id }, `${this._dname(x)}${x.online ? "" : ` (${this._t("getrennt")})`}`)),
          this._el("option", { value: "\u0000order" }, this._t("Reihenfolge ändern …")));
        sel.value = cur ? cur.id : "";
        more.replaceChildren(...[cur ? this._el("span", { class: `dot${cur.online ? "" : " off"}` }) : null,
          this._el("span", { class: "n" }, cur ? this._dname(cur) : this._t("Weitere ({0})", rest.length)), this._el("span", { class: "car" }, "▾"), sel].filter(Boolean));
      };
      while (n > 0) { n -= 1; tabs[n].hidden = true; fill(); if (bar.scrollWidth <= bar.clientWidth + 1) break; }
    };
    requestAnimationFrame(fit);
    if (!this._tabsRO) this._tabsRO = new ResizeObserver(() => { const f = this._tabsFit; if (f) f(); });
    this._tabsRO.disconnect(); this._tabsRO.observe(bar); this._tabsFit = fit;
    return bar;
  }

  _devPicker() {
    const pick = (id) => { this._modal = null; this._sel = id; this._resetDraft(); this._msg = ""; this._render(); };
    const move = (i, by) => { const ids = this._data.displays.map((x) => x.id); const [x] = ids.splice(i, 1); ids.splice(i + by, 0, x); this._saveOrder(ids); };
    this._openModal({ title: this._t("Display wählen"), body: () => { const ds = this._data?.displays || []; return [this._el("div", { class: "picklist" }, ds.map((x, i) => this._el("div", { class: `pick${x.id === this._sel ? " on" : ""}` },
      this._el("button", { class: "pmain", type: "button", onclick: () => pick(x.id) }, this._el("span", { class: `dot${x.online ? "" : " off"}` }),
        this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, this._dname(x)), this._el("span", { class: "gs" }, [x.name !== this._dname(x) ? x.name : null, x.online ? this._t("verbunden") : this._t("getrennt")].filter(Boolean).join(" · ")))),
      ds.length > 1 ? this._el("button", { class: "pmove", type: "button", disabled: i === 0, title: this._t("Nach oben"), "aria-label": this._t("Nach oben"), onclick: () => move(i, -1) }, "↑") : null,
      ds.length > 1 ? this._el("button", { class: "pmove", type: "button", disabled: i === ds.length - 1, title: this._t("Nach unten"), "aria-label": this._t("Nach unten"), onclick: () => move(i, 1) }, "↓") : null)))]; } });
  }

  // Gruppenkarten aus _tiles (.ginl) hinter ihre Karte stellen; eine Karte, die nur Gruppen enthielt, fällt weg (ihr Name steht im Seitenkopf)
  _hoist(nodes) {
    const out = [];
    for (const c of nodes) {
      const gs = c.querySelectorAll ? [...c.querySelectorAll(".ginl")] : [];
      for (const g of gs) g.remove();
      const sl = gs.length ? c.querySelector(".sublist") : null;
      if (sl && !sl.childElementCount) sl.remove();
      const empty = gs.length && c.content && c.contains(c.content) && !c.content.childElementCount && !c.querySelector(".card-header ha-switch, .card-header input.sw, .card-header .kmenu");
      if (!empty) out.push(c);
      for (const g of gs) { g.classList.remove("ginl"); out.push(g); }
    }
    return out;
  }

  // --- Entitäten des Displays (HP-091) ---
  _st(d, key) { const id = d.entities?.[key]; return id ? this._hass.states[id] : undefined; }

  _optionLabel(key, value, state) {
    const labels = key === "theme_mode" ? this._labels.MODE_LABEL
      : key === "update_channel" ? this._labels.CHANNEL_LABEL
      : ["proximity_action", "notification_action"].includes(key) ? this._labels.PROX_LABEL
      : null;
    if (labels?.[value]) return labels[value];
    if (key === "theme" && value === "system") return this._t("Vom Backend gewählt");
    if (key === "theme" && value === "default") return this._t("Standard");
    return state ? this._fmt(state, value) : value;
  }

  _fmt(st, value) {
    try { if (this._hass.formatEntityState) return value === undefined ? this._hass.formatEntityState(st) : this._hass.formatEntityState(st, value); } catch (e) { /* ältere HA */ }
    const v = value === undefined ? st.state : value;
    return st.attributes.unit_of_measurement && value === undefined ? `${v} ${st.attributes.unit_of_measurement}` : v;
  }

  async _svc(domain, service, entity_id, data = {}) {
    const w = entity_id && entity_id.startsWith("button.") && /neu|restart|reboot/.test(entity_id) ? this._wait(this._t("Befehl wird gesendet …"))
      : this._wait(null);
    // ab 3.1.5b3: Einstellungen mit eigener Entität (Theme, Kopfzeile, Zoom …) ebenfalls anbieten; alter Wert vor dem Aufruf
    const old = this._dev && !["button", "update"].includes(domain) ? this._dev : null;
    const ids = old ? this._copyIds({ entity_id }, old) : [];
    const before = Object.fromEntries(ids.map((id) => [id, this._copyVal(old, id)]));
    try { await this._hass.callService(domain, service, { entity_id, ...data }); this._msgEnt = ""; w.ok(); if (ids.length) { this._mark(old.id, ids); this._offerAfter(old, ids, before); } }
    catch (e) { w.fail(e.message || e); this._msgEnt = this._t("Fehler: {0}", e.message || e); this._render(); }
  }

  // --- HP-111 (ab 0.60.0b5): Ansicht-Optionen, Overlay-Fenster, ausführliche Hilfen mit Grafik, Auswirkungen ---
  // Ansicht je Browser: help = Info-Symbole, ausführliche Hilfen und Auswirkungs-Hinweise; ents = Entitäts-Symbole an den Einstellungen
  _uiOpt() {
    if (!this._uiState) {
      let o = {};
      try { o = JSON.parse(localStorage.getItem("hapanel.ui") || "{}") || {}; } catch (e) { /* ohne Speicher */ }
      this._uiState = { help: o.help !== false, ents: o.ents !== false, offer: o.offer !== false };
    }
    return this._uiState;
  }

  _setUi(key, value) {
    const o = this._uiOpt();
    o[key] = value;
    try { localStorage.setItem("hapanel.ui", JSON.stringify(o)); } catch (e) { /* ohne Speicher */ }
    this._render();
  }

  // Overlay-Fenster: { title, body: () => [Knoten], wide }. Schließen: ✕, Klick daneben, Escape.
  // ab 3.3.2b2: öffnet ein Fenster über einem Assistenten (keep), kommt dieser nach dem Schließen zurück
  _openModal(m) {
    if (this._modal?.keep && m !== this._modal) (this._modalStack || (this._modalStack = [])).push(this._modal);
    this._modalAnim = this._modal ? "page" : "open"; this._modal = m; this._hideTip(); this._render();
  }

  _closeModal() {
    if (!this._modal) return;
    if (this._modalStack?.length) { this._modal = this._modalStack.pop(); this._modalAnim = "page"; if (this._media) { this._media = null; this._pickOpen = false; } this._render(); return; }
    const gone = this._modal;
    queueMicrotask(() => gone.onclose?.());
    // ab 3.0.0rc2: altes Fenster blendet aus, während schon neu gezeichnet wird
    const old = this.shadowRoot?.querySelector(".modalbg:not(.out)");
    this._modal = null; if (this._media) { this._media = null; this._pickOpen = false; } this._render();
    if (old && !matchMedia?.("(prefers-reduced-motion: reduce)").matches) {
      old.classList.remove("in"); old.classList.add("out"); this.shadowRoot.append(old); setTimeout(() => old.remove(), 160);
    }
  }

  _modalEl() {
    const m = this._modal;
    if (!m) return null;
    // ab 3.2.9a5: beim Neuzeichnen desselben Fensters (z. B. „Ändern“ klappt etwas auf) Bildlauf behalten statt nach oben springen
    const keepTop = this._modalAnim ? 0 : (this._modalTop || 0);
    this._modalTop = 0;
    const mtitle = typeof m.title === "function" ? m.title() : m.title;
    const foot = m.foot ? m.foot() : null;
    const box = this._el("div", { class: `modal${m.wide ? " wide" : ""}${m.cls ? ` ${m.cls}` : ""}${this._darkText() ? " dark" : ""}`, role: "dialog", "aria-modal": "true", "aria-label": mtitle, tabindex: "-1",
      onclick: (ev) => ev.stopPropagation() },
    this._el("div", { class: "modal-head" }, this._el("span", { class: "modal-title" }, mtitle),
      this._el("button", { class: "x", title: this._t("Schließen"), "aria-label": this._t("Schließen"), onclick: () => this._closeModal() }, "✕")),
    this._el("div", { class: `modal-body${this._modalAnim === "page" ? " in" : ""}` }, ...m.body()), foot);
    const bg = this._el("div", { class: `modalbg${m.wiki ? " wikibg" : ""}${this._modalAnim === "open" ? " in" : ""}`, onclick: () => this._closeModal() }, box);
    this._modalAnim = null;
    if (keepTop) { const body = box.querySelector(".modal-body"); const put = () => { body.scrollTop = keepTop; }; queueMicrotask(put); requestAnimationFrame(put); }
    return bg;
  }

  // Grafik aus eigenem SVG-Text (nur Zahlen und feste Wörter, keine Benutzertexte)
  _svgText(message, ...values) {
    return this._t(message, ...values).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  }

  _svg(markup) { const e = this._el("div", { class: "gfx" }); e.innerHTML = markup; return e; }

  _effect(text) { return text ? this._el("div", { class: "effect" }, text) : null; }

  // Sekunden lesbar: 45 s, 5 min, 1 h 30 min
  _dur(s) {
    s = Number(s);
    if (!Number.isFinite(s)) return "–";
    if (s < 60) return `${s} s`;
    if (s < 3600) return s % 60 ? `${Math.floor(s / 60)} min ${s % 60} s` : `${s / 60} min`;
    const m = Math.round((s % 3600) / 60);
    return `${Math.floor(s / 3600)} h${m ? ` ${m} min` : ""}`;
  }

  _numVal(d, key) { const v = this._val(d, key); return v == null || v === "" ? null : Number(v); }

  // Seitenhilfe (Fragezeichen oben rechts): Aufbau, Bereiche, Ansicht-Schalter, Wiki
  // --- Wiki in der Integration (ab 2.4.7b10, HP-131) ---

  // Wiki-Abschnitt zu einem (übersetzten) Kartentitel, Schlüssel ist der deutsche Titel
  _wikiRef(title) {
    const key = Object.keys(WIKI_PAGES).find((k) => this._t(k) === title);
    return key ? WIKI_PAGES[key] : null;
  }

  // Seite laden und als Fenster zeigen; Links auf andere Wiki-Seiten bleiben im Fenster
  async _openWiki(ref) {
    const [page, anchor] = ref.split("#");
    this._wikiCache = this._wikiCache || {};
    // ab 3.0.0b7: Seite in der Sprache der Oberfläche (Seite.<sprache>.md), sonst Englisch (Seite.md)
    const lang = (this._language || "en").split("-")[0];
    const key = page + "|" + lang;
    let md = this._wikiCache[key];
    if (md === undefined) {
      md = null;
      for (const name of lang === "en" ? [page] : [page + "." + lang, page]) {
        try {
          const r = await fetch(WIKI_URL + encodeURIComponent(name) + ".md");
          if (r.ok) { md = await r.text(); break; }
        } catch (e) { /* nächste */ }
      }
      this._wikiCache[key] = md;
    }
    const back = this._modal && this._modal.wiki ? this._modal : null;
    this._openModal({ title: this._t("Wiki: {0}", page.replace(/-/g, " ")), wide: true, wiki: page, body: () => [
      ...(md === null ? [this._el("p", {}, this._t("Seite nicht gefunden"))] : this._md(md)),
      this._el("div", { class: "wiki-foot" },
        back ? this._el("button", { class: "t", onclick: () => this._openWiki(back.wiki) }, "← " + back.wiki.replace(/-/g, " ")) : null,
        page !== "Home" ? this._el("button", { class: "t", onclick: () => this._openWiki("Home") }, this._t("Übersicht")) : null,
        this._el("a", { class: "t ext", href: WIKI_GH + page, target: "_blank", rel: "noopener noreferrer" }, this._t("Auf GitHub öffnen"))),
    ] });
    if (anchor) requestAnimationFrame(() => this._wikiJump(anchor));
  }

  /** ab 3.3.0a5: zu einem Anker springen und zugeklappte Abschnitte („Im Detail“) darum öffnen. */
  _wikiJump(anchor) {
    const t = this.shadowRoot?.getElementById("wiki-" + anchor);
    for (let e = t?.parentElement; e; e = e.parentElement) if (e.tagName === "DETAILS") e.open = true;
    t?.scrollIntoView({ block: "start" });
  }

  _slug(t) { return t.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu, "").trim().replace(/\s/g, "-"); }

  // Inline: `code`, **fett**, *kursiv*, [Text](Ziel), ![Bild](Quelle) – als DOM, kein innerHTML
  _mdInline(text) {
    // ab 3.2.8b8: HTML-Entitäten aus dem Markdown (&lt;Display&gt;) als Zeichen zeigen
    text = text.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, "\"").replace(/&amp;/g, "&");
    const out = [];
    const re = /(!?)\[([^\]]*)\]\(([^)\s]+)[^)]*\)|`([^`]+)`|\*\*([^*]+)\*\*|\*([^*]+)\*|(?<![\w\\])_([^_\s][^_]*)_(?!\w)/g;
    let last = 0, m;
    while ((m = re.exec(text))) {
      if (m.index > last) out.push(text.slice(last, m.index));
      if (m[3] !== undefined && m[1]) {
        let src = m[3];
        // ab 3.0.0b4: Wiki-Bilder liegen in der Integration (frontend/wiki/images), andere Doku-Bilder auf GitHub
        if (src.startsWith("../images/wiki/")) src = WIKI_URL + "images/" + src.slice(15);
        else if (src.startsWith("../")) src = WIKI_RAW + src.slice(3);
        if (src.startsWith(WIKI_URL) && src.endsWith(".svg")) {
          // ab 3.0.0b9: eigene SVG-Grafiken inline, damit sie die Farben des HA-Themes nutzen
          const box = this._el("span", { class: "gfx", style: "display:block", role: "img", "aria-label": m[2] });
          fetch(src).then((r) => (r.ok ? r.text() : Promise.reject())).then((t) => { box.innerHTML = t; })
            .catch(() => box.append(this._el("img", { src, alt: m[2], style: "max-width:100%" })));
          out.push(box);
        } else out.push(this._el("img", { src, alt: m[2], style: "max-width:100%" }));
      } else if (m[3] !== undefined) {
        const href = m[3];
        const wiki = /^([A-Za-z0-9-]+)(?:\.[a-z]{2})?\.md(#.*)?$/.exec(href) || (href.startsWith(WIKI_GH) ? /^([A-Za-z0-9-]+)(#.*)?$/.exec(href.slice(WIKI_GH.length)) : null);
        out.push(wiki ? this._el("a", { class: "wl", href: "#", onclick: (ev) => { ev.preventDefault(); this._openWiki(wiki[1] + (wiki[2] || "")); } }, ...this._mdInline(m[2]))
          : href.startsWith("#") ? this._el("a", { href: "#", onclick: (ev) => { ev.preventDefault(); this._wikiJump(href.slice(1)); } }, ...this._mdInline(m[2]))
          : this._el("a", { class: "ext", href, target: "_blank", rel: "noopener noreferrer" }, ...this._mdInline(m[2])));
      } else if (m[4] !== undefined) out.push(this._el("code", {}, m[4]));
      else if (m[5] !== undefined) out.push(this._el("b", {}, ...this._mdInline(m[5])));
      else if (m[6] !== undefined || m[7] !== undefined) out.push(this._el("i", {}, ...this._mdInline(m[6] ?? m[7])));
      last = re.lastIndex;
    }
    if (last < text.length) out.push(text.slice(last));
    return out;
  }

  // Blöcke: Überschriften, Absätze, Listen (eine Ebene + eingerückt), Tabellen, Code, Zitate
  _md(src) {
    const lines = src.replace(/\r/g, "").split("\n");
    const out = [];
    let i = 0;
    const isList = (l) => /^\s*([-*+]|\d+\.)\s+/.test(l);
    while (i < lines.length) {
      const l = lines[i];
      if (!l.trim()) { i++; continue; }
      let m;
      // ab 3.0.0b9: HTML-Kommentare überspringen, <a id="x"></a> = fester Anker (sprachunabhängig)
      if (/^<!--.*-->\s*$/.test(l.trim())) { i++; continue; }
      if ((m = /^<a id="([\w-]+)"><\/a>$/.exec(l.trim()))) { out.push(this._el("span", { id: "wiki-" + m[1] })); i++; continue; }
      if (l.startsWith("```")) {
        const code = [];
        for (i++; i < lines.length && !lines[i].startsWith("```"); i++) code.push(lines[i]);
        i++;
        out.push(this._el("pre", { class: "wiki-code" }, this._el("code", {}, code.join("\n"))));
      } else if ((m = /^(#{1,6})\s+(.*)$/.exec(l))) {
        const lvl = Math.min(6, m[1].length + 1);
        out.push(this._el("h" + lvl, { id: "wiki-" + this._slug(m[2]) }, ...this._mdInline(m[2])));
        i++;
      } else if (/^\s*\|/.test(l) && i + 1 < lines.length && /^\s*\|?\s*:?-{2,}/.test(lines[i + 1])) {
        const cells = (r) => r.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim());
        const head = cells(l);
        i += 2;
        const rows = [];
        while (i < lines.length && /^\s*\|/.test(lines[i])) rows.push(cells(lines[i++]));
        // ab 3.0.0b8: Tabelle nur aus einer Bildzeile = Slider (auf GitHub eine Bildreihe)
        const isImg = (c) => /^!\[[^\]]*\]\([^)\s]+\)$/.test(c);
        if (!rows.length && head.length > 1 && head.every(isImg)) { out.push(this._wikiSlider(head.map((c) => this._mdInline(c)[0]))); continue; }
        // ab 3.2.8b8: Bildtabelle (jede Zelle Bild + Beschriftung, z. B. Wetter-Galerie) = gleich große Kacheln mit Text darunter, umbrechend
        const imgCap = /^!\[[^\]]*\]\([^)\s]+\)\s*(.*)$/;
        const gal = [...head, ...rows.flat()].filter((c) => c !== "");
        if (gal.length > 1 && gal.every((c) => imgCap.test(c))) { out.push(this._wikiGallery(gal.map((c) => this._mdInline(c)))); continue; }
        // ab 3.1.4b9: Tabelle, deren letzte Spalte nur Wiki-Links enthält (z. B. „Ich möchte … | Seite“) = Kachelliste
        const onlyLinks = (c) => /^(\s*\[[^\]]+\]\([A-Za-z0-9-]+(\.[a-z]{2})?\.md(#[\w-]*)?\)\s*[·,]?)+\s*$/.test(c);
        if (rows.length > 1 && head.length === 2 && rows.every((r) => r.length === 2 && onlyLinks(r[1]))) { out.push(this._wikiNav(rows)); continue; }
        // ab 3.3.0a5: „Typische Fälle“ (2 Spalten, erste Überschrift endet auf „…“) = Karten: Fall fett, darunter der Weg
        if (head.length === 2 && /(…|\.\.\.)$/.test(head[0]) && rows.length && rows.every((r) => r.length === 2)) {
          out.push(this._el("div", { class: "wiki-cases" }, ...rows.map(([a, b]) => this._el("div", { class: "wc" },
            this._el("div", { class: "wca" }, ...this._mdInline(a.replace(/^\*\*(.*)\*\*$/, "$1"))), this._el("div", { class: "wcb" }, ...this._mdInline(b))))));
          continue;
        }
        out.push(this._el("div", { class: "tscroll" }, this._el("table", { class: "htab" }, this._el("tr", {}, ...head.map((c) => this._el("th", {}, ...this._mdInline(c)))),
          ...rows.map((r) => this._el("tr", {}, ...r.map((c) => this._el("td", {}, ...this._mdInline(c))))))));
      } else if (isList(l)) {
        const ordered = /^\s*\d+\./.test(l);
        const list = this._el(ordered ? "ol" : "ul", ordered ? { class: "wiki-steps" } : {});
        while (i < lines.length && (isList(lines[i]) || (/^\s{2,}\S/.test(lines[i]) && list.lastChild))) {
          const t = lines[i];
          // ab 3.2.8b8: eingerückter Code-Block in einem Listenpunkt (```yaml … ```)
          if (!isList(t) && t.trim().startsWith("```")) {
            const ind = t.length - t.trimStart().length;
            const code = [];
            for (i++; i < lines.length && !lines[i].trim().startsWith("```"); i++) code.push(lines[i].slice(Math.min(ind, lines[i].length - lines[i].trimStart().length)));
            list.lastChild.append(this._el("pre", { class: "wiki-code" }, this._el("code", {}, code.join("\n"))));
            i++;
            continue;
          }
          if (isList(t)) {
            const sub = /^\s{2,}/.test(t) && list.lastChild;
            const li = this._el("li", {}, ...this._mdInline(t.replace(/^\s*([-*+]|\d+\.)\s+/, "")));
            if (sub) { let ul = list.lastChild.querySelector("ul"); if (!ul) { ul = this._el("ul", {}); list.lastChild.append(ul); } ul.append(li); }
            else list.append(li);
          } else list.lastChild.append(" ", ...this._mdInline(t.trim()));
          i++;
        }
        out.push(list);
      } else if (/^<details>/i.test(l.trim())) {
        // ab 3.0.0b6: zuklappbare Bereiche wie auf GitHub (<details><summary>Titel</summary> … </details>)
        const sm = /<summary>(.*?)<\/summary>/i.exec(l) || (i + 1 < lines.length ? /<summary>(.*?)<\/summary>/i.exec(lines[i + 1]) : null);
        if (!/<summary>/i.test(l) && sm) i++;
        const inner = [];
        let depth = 1;
        for (i++; i < lines.length; i++) {
          if (/^<details>/i.test(lines[i].trim())) depth++;
          if (/^<\/details>/i.test(lines[i].trim()) && --depth === 0) break;
          inner.push(lines[i]);
        }
        i++;
        out.push(this._el("details", { class: "wiki-more-box" }, this._el("summary", {}, ...this._mdInline(sm ? sm[1].replace(/<\/?code>/gi, "`") : "…")), ...this._md(inner.join("\n"))));
      } else if (/^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]/i.test(l)) {
        // GitHub-Hinweiskästen (> [!TIP] …)
        const kind = /\[!(\w+)\]/.exec(l)[1].toLowerCase();
        const q = [];
        for (i++; i < lines.length && lines[i].startsWith(">"); i++) q.push(lines[i].replace(/^>\s?/, ""));
        const head = { note: this._t("Hinweis"), tip: this._t("Tipp"), important: this._t("Wichtig"), warning: this._t("Achtung"), caution: this._t("Vorsicht") }[kind];
        out.push(this._el("div", { class: "wiki-call " + kind }, this._el("b", {}, head), ...this._md(q.join("\n"))));
      } else if (l.startsWith(">")) {
        const q = [];
        while (i < lines.length && lines[i].startsWith(">")) q.push(lines[i++].replace(/^>\s?/, ""));
        out.push(this._el("blockquote", { class: "muted" }, ...this._mdInline(q.join(" "))));
      } else {
        const p = [];
        while (i < lines.length && lines[i].trim() && !/^(#{1,6}\s|```|>|\s*\||<\/?details|<!--|<a id=)/i.test(lines[i]) && !isList(lines[i])) p.push(lines[i++].trim());
        const text = p.join(" ");
        const imgs = /^(\s*!\[[^\]]*\]\([^)\s]+\))+\s*$/.test(text) ? this._mdInline(text).filter((n) => n instanceof Element) : [];
        out.push(imgs.length > 1 ? this._wikiSlider(imgs) : this._el("p", {}, ...this._mdInline(text)));
      }
    }
    return out;
  }

  // ab 3.1.4b9: Linktabelle als Knöpfe; eine Seite = ganze Kachel tippbar, mehrere Seiten = Chips in der Kachel
  _wikiNav(rows) {
    return this._el("div", { class: "wiki-nav" }, ...rows.map(([text, cell]) => {
      const links = this._mdInline(cell).filter((n) => n instanceof Element && n.tagName === "A");
      if (links.length === 1) {
        const a = links[0];
        return this._el("button", { class: "wn", onclick: () => a.click() },
          this._el("span", { class: "wt" }, ...this._mdInline(text), this._el("span", { class: "ws" }, a.textContent)), this._el("span", { class: "car" }, "›"));
      }
      return this._el("div", { class: "wn multi" }, this._el("span", { class: "wt" }, ...this._mdInline(text)), this._el("span", { class: "chips" }, ...links));
    }));
  }

  // ab 3.0.0b8: mehrere Bilder in einem Absatz = Slider (auf GitHub stehen sie nebeneinander)
  _wikiGallery(cells) {
    return this._el("div", { class: "wiki-gallery" }, ...cells.map(([img, ...cap]) => this._el("figure", {}, img, this._el("figcaption", {}, ...cap))));
  }

  _wikiSlider(imgs) {
    const track = this._el("div", { class: "track" }, ...imgs.map((img) => this._el("figure", {}, img, this._el("figcaption", {}, img.alt || ""))));
    const dots = this._el("div", { class: "dots" });
    const go = (n) => { const i = (n + imgs.length) % imgs.length; track.scrollTo({ left: i * track.clientWidth }); };
    const cur = () => Math.round(track.scrollLeft / Math.max(1, track.clientWidth));
    imgs.forEach((_, i) => dots.append(this._el("span", { class: i ? "" : "on", onclick: () => go(i) })));
    track.addEventListener("scroll", () => { const c = cur(); [...dots.children].forEach((d, i) => d.classList.toggle("on", i === c)); });
    return this._el("div", { class: "wiki-slider" }, track,
      this._el("button", { class: "nav prev", "aria-label": "‹", onclick: () => go(cur() - 1) }, "‹"),
      this._el("button", { class: "nav next", "aria-label": "›", onclick: () => go(cur() + 1) }, "›"), dots);
  }

  // --- Entitätsauswahl (ab 0.60.0b5): Knopf wie ein Auswahlfeld, Liste mit Suche im Overlay ---
  _entityBtn(value, { domains, filter, label, clear } = {}, onpick) {
    const st = this._hass.states;
    const name = (id) => st[id]?.attributes?.friendly_name || id;
    return this._el("button", { class: "selbtn", title: value || "", onclick: () => this._openModal({ title: label || this._t("Entität wählen"),
      body: () => this._entityList({ domains, filter, value, clear }, (x) => { this._modal = null; this._render(); onpick(x); }) }) },
    this._el("span", { class: "sl" }, value ? name(value) : (label || this._t("– wählen –"))), this._el("span", { class: "car" }, "▾"));
  }

  _entityList({ domains, filter, value, clear }, pick) {
    const st = this._hass.states;
    const name = (id) => st[id]?.attributes?.friendly_name || id;
    const all = Object.keys(st).filter((e) => (!domains || domains.includes(e.split(".")[0])) && (!filter || filter(e)))
      .sort((a, b) => name(a).localeCompare(name(b)));
    const list = this._el("div", { class: "elist", role: "listbox" });
    const draw = (q) => {
      const ql = q.trim().toLowerCase();
      const hits = all.filter((e) => !ql || name(e).toLowerCase().includes(ql) || e.includes(ql)).slice(0, 200);
      list.replaceChildren(...hits.map((e) => this._el("div", { class: `eitem${e === value ? " sel" : ""}`, role: "option", tabindex: "0",
        onclick: () => pick(e), onkeydown: (ev) => { if (ev.key === "Enter") pick(e); } }, this._el("div", {}, name(e)), this._el("div", { class: "eid" }, e))));
      if (!hits.length) list.append(this._el("div", { class: "muted" }, this._t("Keine Treffer")));
    };
    draw("");
    const input = this._el("input", { type: "search", class: "esearch", placeholder: this._t("Suchen in {0} Entitäten …", all.length), "data-autofocus": "1",
      oninput: (ev) => draw(ev.target.value) });
    return [input, clear ? this._el("button", { class: "t", onclick: () => pick("") }, clear) : null, list];
  }

  // --- Bereiche (ab 0.60.0) ---
  _areaKey() {
    if (!this._area) {
      const [h, hs] = (location.hash || "").slice(1).split("/");
      let s = null;
      try { s = localStorage.getItem("hapanel.area"); } catch (e) { /* ohne Speicher */ }
      const ok = (k) => this._labels.AREAS.some(([a]) => a === k);
      const old = (k) => (k === "features" || k === "presence" ? "hardware" : k);  // „features“ (bis 3.0.x) aufgeteilt; ab 3.2.9a14 Anwesenheit bei Hardware
      if (!this._view) this._view = ok(old(h)) ? "page" : "nav";  // schmal: mit Anker direkt in den Bereich, sonst zur Liste
      if (hs && ok(old(h))) this._subp = this._subOf(old(h), hs);
      this._area = ok(old(h)) ? old(h) : ok(old(s)) ? old(s) : "overview";  // „look“ (bis 0.61.0b9) gibt es nicht mehr → Übersicht
    }
    return this._area;
  }

  _go(area) {
    if (area === this._area) return;
    this._area = area;
    this._subp = null;
    this._modal = null;
    try { localStorage.setItem("hapanel.area", area); } catch (e) { /* ohne Speicher */ }
    try { history.replaceState(history.state, "", `${location.pathname}${location.search}#${area}`); } catch (e) { /* egal */ }
    this._hideTip();
    this._render();
  }

  // ab 3.3.2b2: „Zurück“ nach einem Sprung innerhalb der Einstellungen (Link in einer Zeile, einem Fenster oder Assistenten).
  // Gemerkt werden Bereich, Unterseite, offenes Fenster und Bildlauf; höchstens acht Sprünge.
  _scrollEl() {
    let n = this;
    while (n) {
      n = n.parentNode || n.host;
      if (n?.nodeType === 1 && n.scrollHeight > n.clientHeight + 4 && /(auto|scroll)/.test(getComputedStyle(n).overflowY)) return n;
    }
    return document.scrollingElement || document.documentElement;
  }

  _navSnap() {
    const m = this._modal;
    const area = this._areaKey();
    const an = this._labels.AREAS.find(([k]) => k === area)?.[1] || "";
    let top = 0;
    try { top = this._scrollEl().scrollTop; } catch (e) { /* ohne Bildlauf */ }
    return { dev: this._sel, area, subp: this._subp, view: this._view, modal: m, mstack: (this._modalStack || []).slice(), wiz: this._wiz || null, top,
      label: m ? (typeof m.title === "function" ? m.title() : m.title) : an };
  }

  _backPush() {
    const st = this._backSt || (this._backSt = []);
    const e = this._navSnap();
    st.push(e);
    if (st.length > 8) st.shift();
    return e;
  }

  _backGo() {
    // steht der Sprung im Browser-Verlauf, geht „Zurück zu …“ denselben Weg wie der Zurück-Knopf des Browsers
    const hs = history.state;
    if (this._hpos > 0 && hs && hs.hpEp === this._ep && hs.hpNav === this._hpos && this._hist?.[this._hpos - 1]) { history.back(); return; }
    const e = (this._backSt || []).pop();
    if (!e) return;
    this._navRestore(e);
  }

  _navRestore(e) {
    this._area = e.area; this._subp = e.subp; this._view = e.view || "page"; this._jump = null; this._hit = null;
    this._modal = e.modal; this._modalStack = e.mstack || []; this._wiz = e.wiz;
    if (e.modal) { this._modalAnim = "open"; this._modalFocused = false; }
    this._hideTip();
    try { localStorage.setItem("hapanel.area", e.area); } catch (err) { /* ohne Speicher */ }
    try { history.replaceState(history.state, "", `${location.pathname}${location.search}#${e.area}${e.subp ? `/${e.subp.key}.${e.subp.id}` : ""}`); } catch (err) { /* egal */ }
    this._render();
    const put = () => { try { this._scrollEl().scrollTop = e.top; } catch (err) { /* egal */ } };
    queueMicrotask(put); requestAnimationFrame(put);
  }

  // ab 3.3.2b2: Sprungziel eines Links: data-jump, Zeile per Schlüssel (data-ck), „c:Kartentitel“ oder „r:Zeilenname“
  _jumpEl(r, j) {
    const text = (e) => (e?.childNodes[0]?.textContent || e?.textContent || "").trim();
    if (j.startsWith("c:")) return [...r.querySelectorAll(".main ha-card, .main .card")].find((c) => text(c.querySelector(":scope > .card-header > .ctt")) === j.slice(2)) || null;
    if (j.startsWith("r:")) return [...r.querySelectorAll(".main .row")].find((x) => text(x.querySelector(":scope > label > .lt")) === j.slice(2)) || null;
    return r.querySelector(`.main [data-jump="${CSS.escape(j)}"]`) || r.querySelector(`.main .row[data-ck="${CSS.escape(j)}"]`);
  }

  // ab 3.3.2b2: Sprünge über Links stehen auch im Browser-Verlauf: „Zurück“ und „Vor“ des Browsers führen an dieselbe Stelle wie „Zurück zu …“
  _navReset() { this._backSt = []; this._hist = []; this._hpos = 0; this._ep = `${Date.now()}.${Math.random().toString(36).slice(2, 8)}`; }

  _histPush(snap) {
    try {
      if (!this._ep) { this._hist = []; this._hpos = 0; this._ep = `${Date.now()}.${Math.random().toString(36).slice(2, 8)}`; }
      const cur = history.state || {};
      if (cur.hpEp !== this._ep || cur.hpNav !== this._hpos) history.replaceState({ ...cur, hpEp: this._ep, hpNav: this._hpos }, "");
      this._hist[this._hpos] = snap; this._hpos += 1; this._hist.length = this._hpos;
      history.pushState({ ...(history.state || {}), hpEp: this._ep, hpNav: this._hpos }, "");
    } catch (e) { /* ohne Verlauf bleibt „Zurück zu …“ */ }
  }

  _onPop(ev) {
    const st = ev.state;
    if (!st || st.hpEp !== this._ep || typeof st.hpNav !== "number" || st.hpNav === this._hpos || !this._hist) return;
    const e = this._hist[st.hpNav];
    if (!e || e.dev !== this._sel) return;
    this._hist[this._hpos] = this._navSnap();
    this._hpos = st.hpNav;
    this._backSt = this._hist.slice(Math.max(0, this._hpos - 8), this._hpos);
    this._skipHash = true; setTimeout(() => { this._skipHash = false; }, 80);
    this._navRestore(e);
  }

  // Bereich öffnen, auch den gerade gewählten (schmal: von der Liste in den Bereich); area auch als „bereich#ziel“
  _goTo(area, jump, nav = false) {
    if (area.includes("#")) [area, jump] = area.split("#");
    // ab 3.3.2b2: Sprung über einen Link in den Einstellungen merkt die Stelle davor („Zurück zu …“); die Bereichsliste beginnt neu
    if (nav) this._navReset();
    else if (area !== this._area || this._modal || this._subp || jump) this._histPush(this._backPush());
    this._modalStack = []; this._wiz = null;
    this._view = "page";
    // ab 3.3.1a1: Sprung zu einer Zeile (data-jump), die dann aufleuchtet; wartet bis zu 4 Neuzeichnungen (Daten laden nach)
    if (jump) { this._jump = jump; this._jumpTries = 4; }
    if (area === this._area) {
      this._modal = null;
      if (this._subp) { this._closeSub(); return; }
      this._render();
    } else this._go(area);
    try { this.scrollIntoView({ block: "start" }); } catch (e) { /* egal */ }
  }

  // Bereiche, die dieses Gerät hat: Thermostat nur mit Relais, Akkuautomatik nur mit Akku
  _areasFor(d) {
    const no = new Set();
    if (!d.relays && !d.thermostat?.enabled) no.add("thermostat");
    if (!(d.features || []).includes("battery") && d.battery_state?.level == null) no.add("battery");
    // ab 3.2.9a17: Benutzer und Modi wieder eigener Bereich
    if (!this._idx) this._modeLoad(d);
    return AREAS.map(([k]) => k).filter((k) => !no.has(k));
  }

  // Kurzstatus je Bereich für die Bereichsliste
  _areaSum(d) {
    const sv = d.saver || {};
    const on = (x) => (x ? this._t("an") : this._t("aus"));
    const autoOff = this._val(d, "auto_off");
    return {
      dash: this._txt(d, "dashboard"),
      screen: autoOff === false ? this._t("bleibt an") : autoOff ? this._t("aus nach {0}", this._txt(d, "screen_saver_delay") || "–") : null,
      saver: sv.enabled ? [this._t("Schoner nach {0} s", sv.after),
        { clock: this._t("Uhr und Infos"), photos: this._t("Fotos mit Uhr"), dashboard: this._t("Dashboard-Seite") }[sv.content] || sv.content].filter(Boolean).join(" · ") : this._t("aus"),
      timer: ((v) => { const sp = v.speaker_timer || "display"; const off = (v.timer_sound || "default") === "off" || v.timer_end === false;
        return off && sp === "display" ? this._t("klingelt nicht") : this._t("klingelt auf {0}", { display: this._t("Display"), speaker: this._t("Lautsprecher"), both: this._t("Beide") }[sp] || this._t("Display")); })(d.voice || {}),
      badges: on(d.badges?.enabled !== false), voice: on(d.voice?.enabled),
      thermostat: d.thermostat?.enabled ? [d.thermo_state?.current != null ? `${d.thermo_state.current} °C` : null, d.thermo_state?.target != null ? this._t("Soll {0} °C", d.thermo_state.target) : null].filter(Boolean).join(" · ") || this._t("an") : this._t("aus"),
      hardware: [this._t("Anwesenheit {0}", on(d.presence?.enabled)), this._t("Bluetooth-Proxy {0}", this._txt(d, "bt_proxy") || "–"),
        d.sendspin?.supported || d.sendspin?.enabled ? this._t("Musik-Player {0}", on(d.sendspin.enabled)) : null,
        d.webrtc?.supported || d.webrtc?.enabled ? this._t("WebRTC {0}", on(d.webrtc.enabled)) : null].filter(Boolean).join(" · "),
      battery: on(d.battery_auto?.enabled),
      modes: ((md) => (md && md.dev === d.id ? (md.modes.find((m) => m.id === md.states?.[d.id]?.id)?.name || md.standard) : null))(this._modeData),
      system: [this._t("Kanal {0}", this._labels.CHANNEL_LABEL[d.settings?.update_channel?.value] || "–"), `adb ${this._txt(d, "adb") || "–"}`].join(" · "),
    };
  }

  // Bereichsliste (links bzw. schmal als Startseite), nach Gruppen
  _nav(d, areas, area) {
    const nav = this._el("nav", { class: "side", "aria-label": this._t("Bereiche") });
    const box = this._el("div", { class: "navlist" });
    const inp = this._el("input", { class: "search", type: "search", placeholder: this._t("Einstellung suchen"), "aria-label": this._t("Einstellung suchen"), value: this._q || "",
      oninput: (ev) => { const was = (this._q || "").trim(); this._q = ev.target.value; if (!was) this._sidx = null; this._navFill(box, d, areas, area); },
      onkeydown: (ev) => { if (ev.key === "Escape" && this._q) { ev.stopPropagation(); this._q = ""; ev.target.value = ""; this._navFill(box, d, areas, area); } } });
    nav.append(this._el("div", { class: "searchbox" }, inp), box);
    this._navFill(box, d, areas, area);
    return nav;
  }

  // ab 3.1.0 (HP-146): eine Regeltabelle für Einstellungen, die sich brauchen oder ausschließen.
  // Jede Regel: Schlüssel, Bereich der gesperrten Zeile, Bezeichnung, Grund, Bereich der Ursache (Knopf „Ändern“).
  _rules(d) {
    const sv = d.saver || {};
    const feat = (key, f) => { const why = this._lock(d, key); return why && (d.entities?.[key] || d.settings?.[key]) ? { key, area: "screen", label: this._labels.LABEL[key], why, go: "hardware" } : null; };
    const relay = d.thermostat?.enabled ? `relay_${(d.thermostat.relay || 0) + 1}` : null;
    return [
      feat("proximity_action"), feat("auto_brightness"),
      sv.enabled && this._val(d, "proximity_action") === "on" && !this._lock(d, "proximity_action")
        ? { key: "saver_gestures", area: "saver", label: this._t("Gesten"), why: this._t("Annäherung weckt direkt ins Dashboard. Der Schoner endet, bevor eine Geste ankommt."), go: "screen#c:" + this._t("Aufwecken und wach halten"), active: sv.gestures !== false } : null,
      !sv.enabled && d.badges?.enabled !== false
        ? { key: "badges_saver", area: "saver", label: this._t("Live-Aktivitäten"), why: this._t("Der Bildschirmschoner ist aus."), go: "saver", active: false } : null,
      relay && (d.features || []).includes(relay)
        ? { key: relay, area: "hardware", label: this._labels.FEATURE_NAMES[relay] || relay, why: this._t("Schaltet das Thermostat. Erst das Thermostat ausschalten oder ein anderes Relais wählen."), go: "thermostat", active: false } : null,
      // Hinweise ohne Sperre: Einstellungen, die zusammen etwas anderes bewirken als erwartet
      sv.enabled && d.presence?.enabled && d.presence.present === "on"
        ? { key: "hint:saver_presence", area: "saver", label: this._t("Bildschirmschoner"), why: this._t("Solange jemand da ist, bleibt das Dashboard an. Der Schoner startet erst, wenn niemand mehr da ist."), go: "screen" } : null,
      ...["proximity_action", "notification_action"].map((k) => (!sv.enabled && this._val(d, k) === "saver" && !this._lock(d, k)
        ? { key: `hint:${k}_saver`, area: "screen", label: this._labels.LABEL[k] || k, why: this._t("Steht auf Schoner, der Bildschirmschoner ist aber aus."), go: "saver" } : null)),
      !sv.enabled && d.presence?.enabled && (d.presence.absent === "saver" || d.presence.present === "saver")
        ? { key: "hint:presence_saver", area: "screen", label: this._t("Solange jemand da ist"), why: this._t("Steht auf Schoner, der Bildschirmschoner ist aber aus."), go: "saver" } : null,
      this._keysOff(d).length ? { key: "hint:keys_off", area: "gestures", label: this._t("Tasten"), why: this._t("Im Bereich Hardware abgewählt, die Belegung wirkt nicht: {0}.", this._keysOff(d).join(", ")), go: "hardware#c:" + this._t("Relais und Eingänge") } : null,
      this._noWake(d) ? { key: "hint:no_wake", area: "screen", label: this._t("Aufwecken"), why: this._t("Berührung, Annäherung und Mitteilung wecken nicht. Das Display lässt sich nur noch aus Home Assistant einschalten."), go: "screen#c:" + this._t("Aufwecken und wach halten") } : null,
    ].filter(Boolean);
  }

  // Nichts weckt das Display am Gerät (changes: geplante Änderung { Schlüssel: Wert } für die Rückfrage)
  _noWake(d, changes = {}) {
    const v = (k) => (k in changes ? changes[k] : this._val(d, k));
    const has = (k) => !!(d.entities?.[k] || d.settings?.[k]);
    if (!has("wake_on_touch") || v("wake_on_touch") !== false) return false;
    const none = (k) => !has(k) || !!this._lock(d, k) || v(k) === "none";
    return none("proximity_action") && none("notification_action");
  }

  // ab 3.1.0b2 (HP-146): Folgen einer Änderung, die eine Rückfrage verdienen (leer = einfach ändern)
  _ask(d, key, value) {
    const out = [];
    const sv = d.saver || {};
    if (key === "proximity_action" && value === "on" && sv.enabled && sv.gestures !== false)
      out.push(this._t("Gesten im Schoner werden gesperrt: Annäherung weckt dann direkt ins Dashboard, der Schoner endet, bevor eine Geste ankommt."));
    if (["wake_on_touch", "proximity_action", "notification_action"].includes(key) && !this._noWake(d) && this._noWake(d, { [key]: value }))
      out.push(this._t("Danach weckt nichts mehr das Display am Gerät. Es lässt sich nur noch aus Home Assistant einschalten."));
    return out;
  }

  // Hardware-Funktion abwählen (Regel 13): was dadurch nicht mehr wirkt
  _askFeature(d, f) {
    const out = [];
    const set = (k) => !!(d.entities?.[k] || d.settings?.[k]);
    if (f === "proximity" && set("proximity_action") && !["none", undefined, null].includes(this._val(d, "proximity_action")))
      out.push(this._t("„Aufwecken bei Annäherung“ wird gesperrt und wirkt nicht mehr."));
    if (f === "lux" && set("auto_brightness") && this._val(d, "auto_brightness"))
      out.push(this._t("Die automatische Helligkeit wird gesperrt; die Helligkeit bleibt auf dem festen Wert."));
    const ks = (d.keys || []).filter((k) => (k.source === "input_1" ? "input_1" : "buttons") === f);
    if (ks.length) out.push(this._t("Belegte Tasten wirken nicht mehr: {0}.", [...new Set(ks.map((k) => this._kSrc(k.source)))].join(", ")));
    return out;
  }

  _guard(d, key, value, run, q0) {
    const q = q0 || this._ask(d, key, value);
    if (!q.length) { run(); return; }
    this._openModal({ title: this._t("Wirklich ändern?"), body: () => [...q.map((x) => this._el("p", {}, x)),
      this._el("div", { class: "trybar" }, this._el("div", { class: "btns" },
        this._el("button", { class: "t", type: "button", "data-autofocus": "", onclick: () => this._closeModal() }, this._t("Abbrechen")),
        this._el("button", { class: "t danger", type: "button", onclick: () => { this._closeModal(); run(); } }, this._t("Trotzdem ändern"))))] });
  }

  // Zeile, deren Wert der gerade aktive Modus überschreibt: Hinweis darunter, „Ändern“ öffnet den Modus
  _modeNote(d, key, row) {
    const md = this._modeData;
    if (!row || !md || md.dev !== d.id || this._modeCtx) return row;
    // ab 3.3.0a1: auch der aktive Benutzer (Vorrang Standard < Benutzer < Modus)
    const id = md.states?.[d.id]?.id;
    const m = id && id !== "standard" ? md.modes.find((x) => x.id === id) : null;
    const pid = md.person_states?.[d.id]?.id;
    const p = pid && pid !== "guest" ? (md.persons || []).find((x) => x.id === pid) : null;
    let who = null, v;
    if (m && (v = this._modeEff(d, m, key)) !== undefined) who = m;
    else if (p && (v = this._modeEff(d, p, key)) !== undefined) who = p;
    if (!who) return row;
    const isP = who === p;
    const txt = isP ? this._t("Der aktive Benutzer „{0}“ setzt hier: {1}. Eine Änderung hier gilt sofort und bleibt danach als Standard.", who.name, this._modeVal(key, v))
      : this._t("Der aktive Modus „{0}“ setzt hier: {1}. Eine Änderung hier gilt sofort und bleibt danach als Standard.", who.name, this._modeVal(key, v));
    row.append(this._el("div", { class: "lockwhy info" }, this._el("span", {}, txt),
      this._el("button", { type: "button", onclick: () => { this._modeLayer = who.id; this._render(); } }, isP ? this._t("Für Benutzer ändern") : this._t("Für Modus ändern"))));
    return row;
  }

  _rule(d, key) { return this._rules(d).find((x) => x.key === key) || null; }

  // Regeln, die gerade etwas Eingeschaltetes blockieren (Übersicht › Hinweise)
  // ab 3.1.1b3 (#48, App#57): Schoner aus ist eine Entscheidung, kein Konflikt – „Im Bildschirmschoner“ ist nur gesperrt (active: false).
  // Ignorierte Hinweise (je Display gespeichert, ignored_notices) zählen nicht; „Wieder zeigen“ in der Karte Hinweise.
  _conflicts(d) { const ign = d.ignored_notices || []; return this._rules(d).filter((x) => x.active !== false && !ign.includes(x.key)); }

  _hintsCard(d) {
    const list = this._conflicts(d);
    const ign = (d.ignored_notices || []).filter((k) => this._rules(d).some((x) => x.key === k && x.active !== false));
    const setIgn = (key, ignore) => this._call({ type: "hapanel/config/notice_ignore", device_id: d.id, key, ignore });
    return this._card(this._t("Hinweise"), null, ...(list.length
      ? list.map((x) => this._row(x.label, { status: x.why },
        this._el("button", { class: "t", type: "button", title: this._t("Hinweis für dieses Display nicht mehr zählen. Die Einstellung bleibt."), onclick: () => setIgn(x.key, true) }, this._t("Ignorieren")),
        this._el("button", { class: "t", type: "button", onclick: () => this._goTo(x.go) }, this._t("Ändern"))))
      : [this._el("div", { class: "muted" }, this._t("Keine Konflikte. Alle Einstellungen wirken."))]),
    ign.length ? this._row(this._t("Ignoriert: {0}", ign.length), { status: ign.map((k) => this._rule(d, k)?.label).filter(Boolean).join(", ") },
      this._el("button", { class: "t", type: "button", onclick: () => setIgn("*", false) }, this._t("Wieder zeigen"))) : null);
  }

  // Zeile einer Display-Einstellung nach Schlüssel (Bezeichnung und Hilfe aus ROWS)
  _r(d, key, label) { const mr = this._modeHook(d, key); if (mr) return this._cid(mr, `settings.${key}`); const [l, h] = this._labels.ROWS[key] || [key]; return this._cid(this._modeNote(d, key, this._entRow(d, key, label || l, h)), `settings.${key}`); }

  // ab 3.2.9a5: Zeile als übertragbar markieren (Kopiermenü zeigt nur, was in der Karte sichtbar ist, mit dem Namen der Zeile)
  _cid(el, ...ids) { if (el?.dataset) el.dataset.cid = [el.dataset.cid, ...ids].filter(Boolean).join(" "); return el; }
  _ck(el, key, ...more) { if (el?.dataset && !el.dataset.ck) el.dataset.ck = key; if (more.length && el?.dataset) el.dataset.ck2 = more.join(" "); return el; }

  // ab 3.2.9a5: Fenster der Schoner-Inhalte unsichtbar aufbauen, damit das Kopiermenü ihre sichtbaren Zeilen und Namen kennt
  _svHarvest(WT) {
    const wrap = (nodes) => this._el("div", {}, ...nodes.filter((n) => n != null && n !== false));
    const out = [];
    for (const k of ["clock", "weather", "entities", "media", "agenda"]) {
      try {
        if (k !== "media") { out.push([WT[k], [wrap(this._svBody(k))]]); continue; }
        const keep = this._mediaTab;
        this._mediaTab = "both"; out.push([WT.media, [wrap(this._svBody(k))]]);
        this._mediaTab = "widget"; out.push([`${WT.media} · ${this._t("Widget")}`, [wrap(this._svBody(k))]]);
        this._mediaTab = "big"; out.push([`${WT.media} · ${this._t("Große Ansicht")}`, [wrap(this._svBody(k))]]);
        this._mediaTab = keep;
      } catch (e) { /* Fenster ohne Daten: nichts zu übertragen */ }
    }
    return out;
  }

  // Karte aus Zeilen; adv = [Schlüssel, Gruppen] für die Untermenü-Kacheln (_tiles). Ohne Zeilen keine Karte.
  _box(title, help, rows, adv) {
    const items = rows.filter(Boolean);
    const a = adv ? this._tiles(adv[0], adv[1]) : null;
    if (!items.length && !a) return null;
    return this._card(title, help ? { help } : null, ...items, a);
  }

  // ab 3.0.0b7 (HP-135): benannte Untermenüs als Kacheln (Symbol, Name, Kurzfassung der Werte); Antippen öffnet die Gruppe darunter.
  // groups: [{ id, icon (mdi), color (CSS-Farbe), title, sum, rows }]; leere Gruppen fallen weg. Je Karte (key) höchstens eine offen, im Browser gemerkt.
  _tiles(key, groups) {
    // rows darf eine Funktion sein (erst beim Öffnen gebaut, z. B. Schoner-Inhalte mit Entitätsauswahl)
    // ab 3.1.0b2: Liste mit Kurzfassung; Antippen öffnet die Gruppe als Unterseite (statt Kachel + Feld darunter)
    const gs = (groups || []).filter((g) => g && (typeof g.rows === "function" || (g.rows || []).filter(Boolean).length));
    if (!gs.length) return null;
    const rowsOf = (g) => (typeof g.rows === "function" ? g.rows() : g.rows).filter(Boolean);
    // ab 3.1.0b3: kleine Gruppen stehen direkt als Karte auf der Seite (wie im Entwurf); große oder erst beim Öffnen gebaute bleiben Unterseiten
    const inl = (g) => this._wizAll || (Array.isArray(g.rows) && g.rows.filter(Boolean).length <= 8);
    if (this._idx) {
      for (const g of gs) {
        const sub = inl(g) ? null : { key, id: g.id, title: g.title };
        this._idx.out.push({ t: g.title, area: this._idx.area, sub, head: true });
        try { this._idxAdd(rowsOf(g), sub); } catch (e) { /* Gruppe ohne Suchtreffer */ }
      }
    } else {
      const sp = this._subp;
      const open = sp && sp.key === key ? gs.find((g) => g.id === sp.id) : null;
      if (open) this._subCap = { g: open, rows: rowsOf(open) };
    }
    return this._el("div", { class: "sublist" }, gs.map((g) => {
      if (inl(g) && !(this._subp && this._subp.key === key)) { const c = this._sec(this._card(g.title, null, ...rowsOf(g)), g.ids, g.title); c.classList.add("ginl"); return c; }
      const gi = this._el("span", { class: "gi" }); if (g.color) gi.style.setProperty("--gc", g.color);
      if (customElements.get("ha-icon")) { const i = document.createElement("ha-icon"); i.icon = g.icon || "mdi:tune-variant"; gi.append(i); } else gi.append("•");
      return this._el("button", { class: "navi", type: "button", onclick: () => this._openSub(key, g.id) }, gi,
        this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, g.title), g.sum ? this._el("span", { class: "gs" }, g.sum) : null),
        this._el("span", { class: "car" }, "›"));
    }));
  }

  // Unterseite eines Bereichs öffnen bzw. schließen; der Anker (#bereich/gruppe.id) macht „Zurück“ im Browser und Links möglich
  _openSub(key, id) {
    this._subp = { area: this._area, key, id };
    this._modal = null; this._hideTip();
    try { history.pushState(history.state, "", `${location.pathname}${location.search}#${this._area}/${key}.${id}`); } catch (e) { /* egal */ }
    this._render();
    try { this.scrollIntoView({ block: "start" }); } catch (e) { /* egal */ }
  }

  _closeSub() {
    this._subp = null;
    this._modal = null; this._hideTip();
    try { history.replaceState(history.state, "", `${location.pathname}${location.search}#${this._area}`); } catch (e) { /* egal */ }
    this._render();
  }

  _subOf(area, s) {
    const i = (s || "").indexOf(".");
    return i > 0 ? { area, key: s.slice(0, i), id: s.slice(i + 1) } : null;
  }

  // --- Suche (ab 3.1.0b2): alle Einstellungen des Displays mit Bereich und Unterseite ---
  _idxAdd(nodes, sub) {
    for (const n of [].concat(nodes).flat().filter((x) => x && x.querySelectorAll)) {
      const rows = [...(n.matches?.(".row") ? [n] : []), ...n.querySelectorAll(".row")];
      for (const r of rows) {
        if (this._idx.seen.has(r)) continue;
        this._idx.seen.add(r);
        const t = r.querySelector(":scope > label > .lt")?.childNodes[0]?.textContent?.trim();
        if (t) this._idx.out.push({ t, area: this._idx.area, sub });
      }
    }
  }

  _searchIndex(d) {
    const keep = { tips: this._tips, cap: this._subCap, ctx: this._modeCtx };
    const idx = this._idx = { out: [], seen: new WeakSet(), area: null };
    for (const a of this._areasFor(d)) {
      idx.area = a;
      idx.out.push({ t: this._labels.AREAS.find(([k]) => k === a)[1], area: a, sub: null, head: true });
      try { this._idxAdd(this._areaBuild(d, a)().flat().filter(Boolean), null); } catch (e) { /* Bereich ohne Suchtreffer */ }
    }
    this._idx = null;
    this._tips = keep.tips; this._subCap = keep.cap; this._modeCtx = keep.ctx;
    return idx.out;
  }

  _searchHits(d, q) {
    const words = q.toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) return [];
    if (!this._sidx || this._sidx.dev !== d.id) this._sidx = { dev: d.id, list: this._searchIndex(d) };
    const an = (a) => this._labels.AREAS.find(([k]) => k === a)[1];
    const seen = new Set();
    const hits = [];
    for (const e of this._sidx.list) {
      const own = e.t.toLowerCase();
      const all = `${own} ${an(e.area)} ${e.sub?.title || ""}`.toLowerCase();
      if (!words.every((w) => all.includes(w))) continue;
      const id = `${e.area}|${e.sub?.key || ""}|${e.sub?.id || ""}|${e.t}`;
      if (seen.has(id)) continue;
      seen.add(id);
      hits.push({ ...e, rank: words.every((w) => own.includes(w)) ? (e.head ? 1 : 0) : 2 });
    }
    return hits.sort((x, y) => x.rank - y.rank).slice(0, 40);
  }

  _searchGo(e) {
    this._subp = e.sub ? { area: e.area, key: e.sub.key, id: e.sub.id } : null;
    this._navReset(); this._modalStack = [];
    this._hit = e.head ? null : e.t;
    this._view = "page"; this._modal = null; this._hideTip();
    this._area = e.area;
    try { localStorage.setItem("hapanel.area", e.area); } catch (err) { /* ohne Speicher */ }
    try { history.replaceState(history.state, "", `${location.pathname}${location.search}#${e.area}${e.sub ? `/${e.sub.key}.${e.sub.id}` : ""}`); } catch (err) { /* egal */ }
    this._render();
  }

  // Liste links: Bereiche oder, solange gesucht wird, die Treffer
  _navFill(box, d, areas, area) {
    box.replaceChildren();
    const q = (this._q || "").trim();
    const an = (a) => this._labels.AREAS.find(([k]) => k === a)[1];
    const icon = (k) => { const gi = this._el("span", { class: "gi" }); gi.style.setProperty("--gc", AREA_ICON[k][1]);
      if (customElements.get("ha-icon")) { const ic = document.createElement("ha-icon"); ic.icon = AREA_ICON[k][0]; gi.append(ic); } else gi.append("•"); return gi; };
    if (q) {
      const hits = this._searchHits(d, q);
      if (!hits.length) { box.append(this._el("div", { class: "muted nores" }, this._t("Nichts gefunden."))); return; }
      hits.forEach((e, i) => box.append(this._el("button", { class: `navi${i ? "" : " first"}${i === hits.length - 1 ? " last" : ""}`, type: "button", onclick: () => this._searchGo(e) }, icon(e.area),
        this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, e.t),
          this._el("span", { class: "gs" }, [an(e.area), e.sub && e.sub.title !== e.t ? e.sub.title : null].filter((x) => x && x !== e.t).join(" › ") || this._t("Bereich"))),
        this._el("span", { class: "car" }, "›"))));
      return;
    }
    const sum = this._areaSum(d);
    const hints = this._conflicts(d).length;
    // ab 3.1.1b2 (Int#48): Zahl an „Übersicht“ = Einstellungen, die gerade nicht wirken (Karte „Hinweise“); Tooltip erklärt sie
    const hintTip = this._t("{0} Hinweis(e): Einstellungen, die gerade nicht wirken. Details unter Übersicht › Hinweise.", hints);
    // ab 3.2.9a18: in der Modus-/Personen-Ebene Zahl = Einstellungen, die die Ebene anders setzt; 🔒 = Bereich hat nichts, was sie ändern kann
    const ml = this._modeLayerOf(d);
    const lay = ml ? this._layerCounts(d, ml) : null;
    const badge = (k) => {
      if (!lay || ["overview", "modes"].includes(k)) return null;
      if (!lay.has(k)) return this._el("span", { class: "nb nlk", title: String(ml.id || "").startsWith("p_") ? this._t("Gilt für alle Benutzer, änderbar im Standard.") : this._t("Gilt in jedem Modus, änderbar im Standard.") }, "🔒");
      const n = lay.get(k);
      return n ? this._el("span", { class: "nb nml" }, String(n)) : null;
    };
    for (const [g, keys] of AREA_GROUPS) {
      const ks = keys.filter((k) => areas.includes(k));
      if (!ks.length) continue;
      if (g) box.append(this._el("div", { class: "navg" }, this._t(g)));
      ks.forEach((k, i) => box.append(this._el("button", { class: `navi${k === area ? " on" : ""}${i ? "" : " first"}${i === ks.length - 1 ? " last" : ""}`, type: "button",
        "aria-current": k === area ? "page" : null, onclick: () => this._goTo(k, null, true) }, icon(k),
      this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, an(k)), sum[k] ? this._el("span", { class: "gs" }, sum[k]) : null),
      !lay && k === "overview" && hints ? this._el("span", { class: "nb", title: hintTip, "aria-label": hintTip }, String(hints)) : badge(k), this._el("span", { class: "car" }, "›"))));
    }
  }

  // „Ausprobieren“: Testknöpfe in einer Zeile (wirken nur, solange der Schoner läuft)
  // Wert als Text (für Übersicht/Diagnose)
  _txt(d, key) {
    if ((d.panel_only || []).includes(key)) {
      const v = d.settings?.[key];
      if (!v?.available || v.value == null) return null;
      if (typeof v.value === "boolean") return v.value ? this._t("an") : this._t("aus");
      return `${v.value}${v.unit ? ` ${v.unit}` : ""}`;
    }
    const st = this._st(d, key);
    return st && !["unavailable", "unknown"].includes(st.state) ? String(this._fmt(st)) : null;
  }

  // ab 3.0.0b7 (HP-135): Kurzfassung für Untermenü-Kacheln aus [Schlüssel, Bezeichnung?]-Paaren; fehlende Werte fallen weg
  _sum(d, ...pairs) {
    return pairs.map(([k, l]) => { const x = this._txt(d, k); return x == null ? null : l ? `${l} ${x}` : x; }).filter(Boolean).join(" · ") || null;
  }

  _valRow(label, value, help) { return value == null ? null : this._row(label, help ? { help } : null, this._el("span", { class: "val" }, value)); }

  _areaOverview(d) {
    // Verbindung, Versionen, Befunde und Update stehen in der Gerätekarte; ab 3.2.9a8 Modi-Liste hier statt eigenem Bereich
    const now = this._box(this._t("Jetzt"), this._t("Steuerung des Displays. Alles Einstellbare liegt in den Bereichen."), [
      this._r(d, "screen"),
      // ab 3.0.1rc2: Modus schnell umschalten (Bearbeiten über die Modus-Pille, ab 3.0.2b3)
      ...this._modeBuild(() => this._modeNowRows(d)),
      d.saver?.enabled ? this._setRow(d, "saver", this._t("Schoner jetzt"), this._t("An: Schoner sofort zeigen. Von HA (Automation) eingeschaltet wird er gehalten: kein automatisches Ausschalten, nach einer Berührung kehrt er nach „Zeit bis Schoner“ zurück. Aus: Dashboard. Als Entität: Schalter „Bildschirmschoner“ (Symbol rechts).")) : null,
      this._r(d, "restart_app"), this._r(d, "reboot"), this._r(d, "android_settings"),
      this._msgEnt ? this._el("div", { class: "err" }, this._msgEnt) : null]);
    // ab 3.1.0: Bereiche stehen in der Liste links; hier Hinweise zu gesperrten Einstellungen (HP-146)
    // ab 3.3.1a1: Unterstützen ganz oben
    return [[this._donateCard(), this._statCard(d), this._wizOverview(d), this._hintsCard(d), now], []];
  }

  // ab 3.2.9 (Menüs neu): drei flache Karten statt Kacheln – Ohne Berührung (wann geht er aus), Aufwecken und wach halten
  // (was weckt ihn), Helligkeit (wie hell, auch im Schoner). „Schoner nach“ und „Im Schoner“ kommen aus dem Schoner-Bereich,
  // „Nach dem Aufwachen“ (home_on_wake) aus Dashboard. Entitäten und Schlüssel bleiben gleich.
  _areaScreen(d) {
    const sv = d.saver || {};
    const saveSaver = (changes) => this._call({ type: "hapanel/config/saver", device_id: d.id, changes });
    const autoOff = this._val(d, "auto_off");
    const autoBr = this._val(d, "auto_brightness");
    const p = d.presence || {};
    const savePr = (changes) => this._call({ type: "hapanel/config/presence", device_id: d.id, changes });
    const svNum = (key, min, max, step, unit) => this._num(sv[key], { min, max, step, unit }, (x) => saveSaver({ [key]: x }));

    // Ohne Berührung: Zeitleiste Dashboard → Schoner → Bildschirm aus
    const off = this._numVal(d, "screen_saver_delay");
    const step = (label, cls) => this._el("span", { class: `tl-st ${cls}` }, label);
    const arrow = (label) => this._el("span", { class: "tl-ar" }, this._el("b", {}, label));
    const tl = [step(this._t("Dashboard"), "dash")];
    if (sv.enabled) tl.push(arrow(this._dur(sv.after)), step(this._t("Schoner"), "saver"));
    if (autoOff !== false) tl.push(arrow(off != null ? (sv.enabled ? `+${this._dur(off)}` : this._dur(off)) : "–"), step(this._t("Bildschirm aus"), "off"));
    else tl.push(arrow("∞"), step(this._t("bleibt"), "keep"));
    const timing = this._card(this._t("Ohne Berührung"), { help: this._t("Was ohne Berührung passiert: erst der Bildschirmschoner (falls an), dann Bildschirm aus. Jede Berührung, Annäherung oder Mitteilung startet die Zeiten neu.") },
      this._el("div", { class: "tline" }, tl),
      sv.enabled ? this._eyed(this._ck(this._row(this._t("Schoner nach"), { help: this._t("Zeit ohne Berührung bis zum Schoner") }, svNum("after", 5, 3600, 5, "s")), "after"), d, "saver_after") : null,
      this._r(d, "auto_off"),
      autoOff === false ? null : this._sub(this._r(d, "screen_saver_delay")),
      sv.enabled ? null : this._el("div", { class: "muted" }, this._t("Bildschirmschoner aus: Er wird im Bereich Bildschirmschoner eingeschaltet.")),
      d.is_shelly ? this._el("div", { class: "muted" }, this._t("Shelly: Abdunkeln und Bildschirm-aus in Shelly Stargate ausschalten. Stargate läuft im Hintergrund weiter und würde sonst eingreifen. Androids eigenen Bildschirm-Timeout schaltet HA Panel selbst ab.")) : null);

    // Aufwecken und wach halten
    const presRows = p.enabled ? [
      this._eyed(this._ck(this._row(this._t("Solange jemand da ist"), { help: this._t("Weckt den Bildschirm und hält ihn dort, solange jemand da ist: Schoner = geht nicht aus, Dashboard = weder Schoner noch aus") },
        this._pick(p.present || "none", [["none", this._t("Nichts")], ["saver", this._t("Schoner")], ["on", this._t("Dashboard")]], (x) => savePr({ present: x }))), "present"), d, "presence_present"),
      this._eyed(this._ck(this._row(this._t("Wenn niemand da ist"), { help: this._t("Was das Display tut, wenn niemand mehr da ist") },
        this._pick(p.absent || "none", [["none", this._t("Nichts")], ["saver", this._t("Schoner")], ["off", this._t("Aus")]], (x) => savePr({ absent: x }))), "absent"), d, "presence_absent")]
      : [this._el("div", { class: "lockwhy solo" }, this._el("span", {}, this._t("Anwesenheit unter Hardware und Anwesenheit einschalten, dann kann der Bildschirm darauf reagieren.")),
        this._el("button", { type: "button", onclick: () => this._goTo("hardware", "c:" + this._t("Anwesenheit")) }, this._t("Ändern")))];
    const wake = this._card(this._t("Aufwecken und wach halten"), { help: this._t("Was den Bildschirm weckt und wach hält. Schoner = dunkler Bildschirm zeigt den Schoner, Dashboard = beendet auch den Schoner.") },
      this._effect(this._fxWake(d)), this._r(d, "wake_on_touch"), this._r(d, "proximity_action"), this._r(d, "notification_action"),
      ...presRows, this._r(d, "home_on_wake"));

    // Helligkeit: Dashboard (fest/automatisch) und im Schoner
    const lightSt = this._st(d, "screen");
    const lightOn = lightSt?.state === "on";
    const pct = lightOn && lightSt.attributes.brightness != null ? Math.round(lightSt.attributes.brightness / 2.55) : "";
    const fixed = autoBr === false ? this._sub(this._row(this._t("Helligkeit"), { help: this._t("Feste Helligkeit des Dashboards, gleich dem Licht „Bildschirm“. Einstellbar, solange der Bildschirm an ist.") },
      this._num(pct, { min: 1, max: 100, step: 1, unit: "%", disabled: !lightOn }, (x) => this._svc("light", "turn_on", lightSt.entity_id, { brightness_pct: x })))) : null;
    const light = this._card(this._t("Helligkeit"), { help: this._t("Helligkeit im Dashboard (fest oder nach dem Lichtsensor) und im Bildschirmschoner") },
      this._effect(this._fxLight(d)), this._modeHook(d, "brightness"), this._r(d, "auto_brightness"),
      ...(autoBr === false ? [fixed] : [this._sub(this._r(d, "lux_dark")), this._sub(this._r(d, "lux_bright"))]),
      sv.enabled ? this._eyed(this._ck(this._row(this._t("Im Schoner"), { help: this._t("Helligkeit im Bildschirmschoner, 0 = wie im Dashboard") }, svNum("dim", 0, 100, 5, "%")), "dim"), d, "saver_dim") : null);
    // Kopiermenü je Karte (ids = übertragbare Einstellungen, siehe cards.py)
    this._sec(timing, ["saver.after", "settings.auto_off", "settings.screen_saver_delay"], this._t("Ohne Berührung"));
    this._sec(wake, ["settings.wake_on_touch", "settings.proximity_action", "settings.notification_action", "presence.absent", "presence.present", "settings.home_on_wake", "settings.home_view"], this._t("Aufwecken und wach halten"));
    this._sec(light, ["settings.auto_brightness", "settings.lux_dark", "settings.lux_bright", "saver.dim"], this._t("Helligkeit"));
    return [[timing, wake, light], []];
  }

  // --- Auswirkungen (HP-111): was die aktuellen Einstellungen bewirken, in einem Satz ---
  _fxTiming(d) {
    const sv = d.saver || {};
    const auto = this._val(d, "auto_off");
    const off = this._numVal(d, "screen_saver_delay");
    if (sv.enabled && auto !== false) return this._t("Ohne Berührung: nach {0} Schoner, {1} Bildschirm aus.", this._dur(sv.after), off != null ? this._t("{0} später", this._dur(off)) : this._t("danach"));
    if (sv.enabled) return this._t("Ohne Berührung: nach {0} Schoner. Er bleibt, bis jemand das Display berührt oder eine Automation schaltet.", this._dur(sv.after));
    if (auto !== false) return this._t("Ohne Berührung: nach {0} Bildschirm aus.", off != null ? this._dur(off) : this._t("der Wartezeit"));
    return this._t("Der Bildschirm bleibt an, bis eine Automation ihn ausschaltet.");
  }

  _fxWake(d) {
    const what = { none: "nichts", saver: this._t("Schoner"), on: this._t("Dashboard") };
    const touch = this._val(d, "wake_on_touch");
    const prox = (d.off || []).includes("proximity") ? null : this._val(d, "proximity_action");
    const notif = this._val(d, "notification_action");
    return [touch === false ? this._t("Berührung weckt nicht.") : this._t("Berührung weckt ins Dashboard."),
      prox ? this._t("Annäherung: {0}.", what[prox] || prox) : null, notif ? this._t("Mitteilung: {0}.", what[notif] || notif) : null].filter(Boolean).join(" ");
  }

  _fxLight(d) {
    if ((d.off || []).includes("lux")) return this._t("Lichtsensor abgewählt: feste Helligkeit.");
    if (this._val(d, "auto_brightness") === false) return this._t("Feste Helligkeit, einstellbar über das Licht „Bildschirm“.");
    const a = this._numVal(d, "lux_dark"), b = this._numVal(d, "lux_bright");
    return a != null && b != null ? this._t("Helligkeit folgt dem Licht: bis {0} lx minimal, ab {1} lx voll.", a, b) : this._t("Helligkeit folgt dem Lichtsensor.");
  }

  _fxSaver(v) {
    const what = { clock: this._t("Uhr und Infos auf Schwarz"), photos: this._t("Uhr und Infos auf Fotos"), dashboard: this._t("eine Dashboard-Seite") }[v.content] || v.content;
    // ab 0.63.0: eine Quelle je Display
    const src = v.photo_source || "weather";
    const empty = (src === "own" && !(v.photos || "").trim()) || (src === "entities" && !(v.photo_entities || []).length);
    const trig = [v.change_phase ? this._t("Tageszeit") : null, v.change_weather ? this._t("Wetter") : null].filter(Boolean);
    const pc = src === "entities" ? (v.entity_layout === "grid" ? "grid" : "interval") : v.change_timer !== false ? "interval" : trig.length ? "weather" : "off";
    const from = { weather: this._t("Wetterfotos"), motif: this._t("Motiv-Fotos"), own: this._t("eigene Fotos"), entities: this._t("Bildentitäten"), ambient: this._t("Ambient-Szenen") }[src];
    const photos = v.content === "photos" ? (empty ? this._t(", aber noch keine Quelle gewählt")
      : ` (${from}, ${pc === "grid" ? this._t("als Raster") : pc === "off" ? this._t("ohne Wechsel") : pc === "weather" ? this._t("Wechsel bei {0}", trig.join(", ")) : this._t("Wechsel alle {0}", this._dur(v.photo_interval || 30))})`) : "";
    return this._t("Zeigt nach {0} ohne Berührung {1}{2}. Helligkeit {3}.", this._dur(v.after), what, photos, Number(v.dim) ? `${v.dim} %` : this._t("wie im Dashboard"));
  }

  _fxThermo(d, t) {
    if (!t.enabled) return null;
    const f = (x) => (Math.round(x * 10) / 10).toLocaleString(this._language);
    const h = Number(t.hysteresis ?? 0.3);
    const st = d.thermo_state;
    const now = st && st.current != null && st.target != null ? this._t(" Jetzt {0} °C bei Soll {1} °C: {2}.", f(st.current), f(st.target), st.action === "heating" ? this._t("heizt") : this._t("aus")) : "";
    const unsaved = this._dirty && !d.thermostat?.enabled ? this._t(" (gilt nach dem Speichern)") : "";
    return this._t("Schaltet Relais {0} ein, wenn die Temperatur {1} °C unter das Soll fällt, und aus, wenn sie {2} °C darüber liegt{3}.{4}", (t.relay || 0) + 1, f(h), f(h), unsaved, now);
  }

  _fxBadges(d) {
    const b = d.badges || {};
    if (b.enabled === false) return this._t("Weggewischte Live-Aktivitäten bleiben nur als Leuchtbalken am Rand.");
    const pos = { start: this._t("links vor den Badges"), center: this._t("mittig"), end: this._t("rechts nach den Badges") }[b.pos || "center"];
    const views = (b.views || []).length ? this._t("auf {0} Seiten", (b.views || []).length) : this._t("auf allen Seiten");
    const first = b.mode === "badge" ? this._t("Live-Aktivitäten erscheinen gleich {0} in der Badge-Leiste, {1}{2}.", pos, views, b.row !== false ? this._t("; fehlt die Leiste, wird sie eingeblendet") : "")
      : this._t("Weggewischte Live-Aktivitäten erscheinen {0} in der Badge-Leiste, {1}{2}.", pos, views, b.row !== false ? this._t("; fehlt die Leiste, wird sie eingeblendet") : "");
    return b.saver ? `${first} ${this._t("Im Schoner stehen sie oben.")}` : first;
  }

  _areaSaver(d) {
    const v = d.saver || {};
    if (!v.enabled) {
      const card = this._card(this._t("Bildschirmschoner"), { help: this._t("Zeigt nach der Wartezeit Uhr, Fotos oder eine Dashboard-Seite statt des Dashboards.") });
      this._headToggle(card, false, (on) => this._call({ type: "hapanel/config/saver", device_id: d.id, changes: { enabled: on } }), this._eyeFor(d, "saver_enabled"), "saver_enabled");
      return [[card], []];
    }
    return this._saver(d);
  }

  // ab 3.2.9 (Menüs neu): fünf flache Karten statt Kacheln – welches Dashboard und wie aufgebaut, Aussehen, Pop-ups, Bedienung, Webinhalte.
  // Startseite nach dem Aufwachen steht unter Bildschirm › Aufwecken und wach halten.
  _areaDash(d) {
    const dash = this._sec(this._box(this._t("Dashboard"), null, [this._r(d, "dashboard"), this._r(d, "header"), this._r(d, "sub_back"), this._subBackRow(d),
      this._r(d, "zoom"), this._prebuild(d), this._el("div", { class: "muted" }, this._t("Startseite nach dem Aufwachen: Bildschirm › Aufwecken und wach halten."))]),
    ["settings.dashboard", "settings.header", "settings.sub_back", "settings.sub_back_views", "settings.zoom", "settings.prebuild_pages"], this._t("Dashboard"));
    const look = this._sec(this._box(this._t("Aussehen"), null, [this._r(d, "theme"), this._r(d, "theme_mode"), this._r(d, "animations")]),
      ["settings.theme", "settings.theme_mode", "auto_mode.source", "auto_mode.dark", "auto_mode.light", "settings.animations"], this._t("Aussehen"));
    // ab 3.1.5rc3 (HP-151): Pop-ups von HA Panel (Karte beim Tippen im Schoner, Karte einer Mitteilung) – Vorgabe je Display
    const pbox = this._box(this._t("Pop-ups"), null, this._popupRows(d));
    if (pbox) { pbox.dataset.cid = "settings.popup"; pbox.dataset.cl = this._t("Pop-ups"); }
    const popup = this._sec(pbox, ["settings.popup"], this._t("Pop-ups"));
    const touch = this._sec(this._box(this._t("Bedienung"), null, [this._r(d, "touch_sound"), this._tapRow(d)]), ["settings.touch_sound", "settings.tap_assist"], this._t("Bedienung"));
    // ab 3.2.4 (Int#67/#69): web_cards hängt an der Hardware: nie übertragen
    const web = this._sec(this._box(this._t("Webinhalte"), null, this._webRows(d)), ["settings.web_iframe"], this._t("Webinhalte"));
    return [[dash, look, popup, touch, web].filter(Boolean), []];
  }

  // ab 0.61.0b10: Live-Badges unter Funktionen; ab 2.4.0 Akkuautomatik (nur Displays mit Akku)
  _areaFeatures(d) { return [[...this._timer(d), ...this._liveBadges(d), this._voice(d)], [this._battery(d), this._gestures(d), this._features(d)]]; }

  // --- Anwesenheit (ab 2.4.0, HP-118) ---
  _presence(d) {
    const p = d.presence || {};
    const ps = d.presence_state || {};
    const save = (changes) => this._call({ type: "hapanel/config/presence", device_id: d.id, changes });
    const card = this._card(this._t("Anwesenheit"), { help: this._t("Melder, Personen, Geräte oder Bereiche sagen dem Display, ob jemand da ist. Was es dann tut, zeigt die Liste darunter; eingestellt wird es im jeweiligen Bereich.") });
    const c = card.content;
    this._headToggle(card, !!p.enabled, (on) => save({ enabled: on }), this._eyeFor(d, "presence_enabled"));
    this._sec(card, ["presence.enabled", "presence.target", "presence.delay"], this._t("Anwesenheit"));
    if (!p.enabled) return card;
    c.append(this._effect(this._fxPresence(d)));
    const tp = this._targetPicker(p.target || {}, (t) => save({ target: t }));
    if (tp?.dataset) { tp.dataset.cid = "presence.target"; tp.dataset.cl = this._t("Melder"); }
    c.append(tp);
    const st = this._hass.states;
    const t = p.target || {};
    if ((ps.watched || []).length && (t.area_id || t.device_id || t.floor_id || t.label_id))
      c.append(this._sub(this._el("div", { class: "muted" }, this._t("Beobachtet: {0}", ps.watched.map((x) => st[x]?.attributes?.friendly_name || x).join(", ")))));
    c.append(this._eyed(this._ck(this._row(this._t("Abwesend nach"), { help: this._t("So lange muss niemand erkannt werden (Bewegungsmelder fallen oft kurz ab)") },
      this._num(Math.round((p.delay ?? 300) / 60), { min: 0, max: 1440, step: 1, unit: "min" }, (v) => save({ delay: Math.round(v * 60) }))), "delay"), d, "presence_delay"));
    // ab 3.2.9a14: was Anwesenheit steuert, mit Sprung in den Bereich, der es einstellt
    c.append(this._el("div", { class: "grp" }, this._el("span", {}, this._t("Was Anwesenheit steuert"))));
    for (const [label, status, area, jump] of this._presenceUses(d))
      c.append(this._row(label, { status }, this._el("button", { class: "t", onclick: () => this._goTo(area, jump) }, this._t("Ändern"))));
    return card;
  }

  _presenceUses(d) {
    const p = d.presence || {};
    const v = d.voice || {};
    const sv = d.saver || {};
    const nobody = { none: this._t("Nichts"), saver: this._t("Schoner"), off: this._t("Aus") }[p.absent || "none"];
    const some = { none: this._t("Nichts"), saver: this._t("Schoner"), on: this._t("Dashboard") }[p.present || "none"];
    const mp = v.timer_mirror_presence !== false, op = !!v.timer_origin_presence;
    const timer = { all: this._t("alle Timer"), own: this._t("nur eigene Timer"), foreign: this._t("nur Timer anderer Displays"), never: this._t("nie") }[mp && op ? "all" : op ? "own" : mp ? "foreign" : "never"];
    const saver = !sv.enabled ? this._t("aus") : p.present === "on" ? this._t("startet erst, wenn niemand mehr da ist")
      : p.absent === "saver" ? this._t("startet, sobald niemand da ist") : this._t("unabhängig von Anwesenheit");
    return [
      [this._t("Bildschirm"), this._t("niemand da: {0} · jemand da: {1}", nobody, some), "screen", "c:" + this._t("Aufwecken und wach halten")],
      [this._t("Live-Aktivitäten und Badges"), p.live !== false ? this._t("nur wenn jemand da ist") : this._t("immer"), "badges", "r:" + this._t("Nur zeigen, wenn jemand da ist")],
      [this._t("Timer-Ansagen"), this._t("still ohne Anwesenheit: {0}", timer), "timer", "c:" + this._t("Am Ende")],
      [this._t("Bildschirmschoner"), saver, "saver"]];
  }

  // ab 2.4.7b6 (HP-121): Name einer Entität mit HA-eigener Auswahl (Selektor entity_name wie im Kachel-Editor),
  // ohne sie ein Textfeld (eigener Name).
  _nameSel(entity, value, onchange) {
    const label = this._hass?.states?.[entity]?.attributes?.friendly_name || entity;
    if (customElements.get("ha-selector")) {
      const sel = document.createElement("ha-selector");
      sel.hass = this._hass;
      sel.selector = { entity_name: {} };
      sel.context = { entity };
      sel.value = value;
      sel.label = label;
      sel.className = "target";
      sel.style.flex = "1";
      sel.addEventListener("value-changed", (ev) => { ev.stopPropagation(); onchange(ev.detail?.value); });
      return sel;
    }
    return this._row(label, null, this._text(typeof value === "string" ? value : "", { placeholder: label }, (x) => onchange(x)));
  }

  // Ziel wie in Automationen (ab 2.4.0b4): HA-eigene Auswahl (ha-selector target: Suche nach Name, Gerät, Bereich;
  // Bereiche/Geräte aufklappen und einzelne Melder abwählen). Ohne sie: einfache Liste + Bereich.
  _targetPicker(target, onchange) {
    // gleiche Auswahl wie presence.py (_matches): so stimmt die Zahl „n Entitäten“ je Bereich mit dem Beobachteten überein
    const filter = [{ domain: "binary_sensor", device_class: ["occupancy", "presence", "motion"] },
      { domain: ["person"] }];
    if (customElements.get("ha-selector")) {
      const sel = document.createElement("ha-selector");
      sel.hass = this._hass;
      sel.selector = { target: { entity: filter } };
      sel.value = target;
      sel.label = this._t("Melder");
      sel.className = "target";
      sel.addEventListener("value-changed", (ev) => { ev.stopPropagation(); onchange(ev.detail?.value || {}); });
      return sel;
    }
    const st = this._hass.states;
    const ents = target.entity_id || [];
    const box = this._el("div", {});
    ents.forEach((e, i) => box.append(this._row(st[e]?.attributes?.friendly_name || e, { status: `${e} · ${st[e] ? this._fmt(st[e]) : this._t("fehlt")}` },
      this._el("button", { class: "t", onclick: () => onchange({ ...target, entity_id: ents.filter((_, j) => j !== i) }) }, this._t("Entfernen")))));
    box.append(this._row(this._t("Melder hinzufügen"), { help: this._t("Präsenz- oder Bewegungsmelder, Person, Schalter … Jemand ist da, wenn einer davon an bzw. zuhause ist.") },
      this._entityBtn("", { domains: ["binary_sensor", "person", "device_tracker", "input_boolean"], label: this._t("Entität wählen") },
        (x) => { if (x && !ents.includes(x)) onchange({ ...target, entity_id: [...ents, x] }); })));
    const areas = Object.values(this._hass.areas || {}).map((a) => [a.area_id, a.name]).sort((a, b) => a[1].localeCompare(b[1]));
    box.append(this._row(this._t("Bereich"), { help: this._t("Alle Präsenz-, Belegungs- und Bewegungsmelder dieses Bereichs zählen mit") },
      this._select((target.area_id || [])[0] || "", [["", this._t("– keiner –")], ...areas], (x) => onchange({ ...target, area_id: x ? [x] : [] }))));
    return box;
  }

  _fxPresence(d) {
    const p = d.presence || {};
    const ps = d.presence_state || {};
    if (!(ps.watched || []).length) return this._t("Noch kein Melder gewählt.");
    const now = ps.present === true ? this._t("Jetzt: jemand da.") : ps.present === false ? this._t("Jetzt: niemand da.") : ps.waiting ? this._t("Jetzt: niemand erkannt, Wartezeit läuft.") : "";
    if (now) return now;  // ab 3.2.9a14: Wirkungen stehen als Liste in der Karte
    const abs = { saver: this._t("Schoner"), off: this._t("Bildschirm aus") }[p.absent || "none"];
    const live = p.live !== false ? this._t("Live-Aktivitäten und Badges nur bei Anwesenheit.") : "";
    return `${now} ${live}${abs ? ` ${this._t("Nach {0} ohne Anwesenheit: {1}.", this._dur(p.delay ?? 300), abs)}` : ""}`.trim();
  }

  // --- Akkuautomatik (ab 2.4.0, HP-117) ---
  // ab 3.2.9a16 (Menüs neu): Karte Akku (Stand, Balken mit Grenzen, Zuletzt) + Karte Akkuautomatik flach (vorher Kacheln)
  _battery(d) {
    const bs = d.battery_state || {};
    if (!(d.features || []).includes("battery") && bs.level == null) return null;
    const b = d.battery_auto || {};
    const save = (changes) => this._call({ type: "hapanel/config/battery", device_id: d.id, changes });
    const start = b.start ?? 20, stop = b.stop ?? 80, lv = bs.level;
    const method = b.method || "auto";
    const via = bs.via;
    const sw = b.switch ? (this._hass.states[b.switch]?.attributes?.friendly_name || b.switch) : null;
    const swOn = b.switch ? this._hass.states[b.switch]?.state : null;
    // Karte Akku: Stand groß, Balken (rot bis „Laden ein“, grün bis „Laden aus“), Zuletzt mit Uhrzeit
    const now = this._card(this._t("Akku"));
    const n = now.content;
    const info = [bs.charging ? this._t("lädt") : this._t("lädt nicht"),
      b.enabled && via === "switch" && sw && (swOn === "on" || swOn === "off") ? `${sw} ${swOn === "on" ? this._t("eingeschaltet") : this._t("ausgeschaltet")}` : null].filter(Boolean).join(" · ");
    n.append(this._el("div", { class: "bbig" }, this._el("b", {}, lv != null ? `${lv} %` : "–"), this._el("span", {}, lv != null ? info : this._t("Noch kein Wert vom Display"))));
    if (lv != null || b.enabled) {
      const bar = this._el("div", { class: "bbar", style: b.enabled ? `background:linear-gradient(90deg,var(--error-color,#db4437) 0 ${start}%,var(--success-color,#43a047) ${start}% ${stop}%,var(--divider-color,#444) ${stop}% 100%)` : "background:var(--divider-color,#444)" },
        lv != null ? this._el("i", { style: `left:calc(${Math.max(0, Math.min(100, lv))}% - 2px)` }) : null);
      const lab = this._el("div", { class: "bbarl" }, this._el("span", {}, "0 %"),
        b.enabled ? this._el("span", {}, `${this._t("Laden ein")} ${start} % · ${this._t("Laden aus")} ${stop} %`) : this._el("span", {}, this._t("Akkuautomatik aus")), this._el("span", {}, "100 %"));
      n.append(this._el("div", { class: "bbarw" }, bar, lab));
    }
    if (bs.last) {
      const at = bs.last.at ? new Date(bs.last.at) : null;
      const lang = this._hass.locale?.language;
      const when = at ? (at.toDateString() === new Date().toDateString() ? this._t("heute {0}", at.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" }))
        : at.toLocaleString(lang, { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })) : null;
      n.append(this._valRow(this._t("Zuletzt"), [this._t("{0} bei {1} %", bs.last.action === "on" ? this._t("eingeschaltet") : this._t("ausgeschaltet"), bs.last.level ?? "–"), when].filter(Boolean).join(", ")));
    }
    // Karte Akkuautomatik
    const card = this._card(this._t("Akkuautomatik"), { help: this._t("Hält den Akku im Dauerbetrieb zwischen zwei Grenzen: Laden ein, wenn er leer wird, aus, wenn er voll genug ist. Schont den Akku.") });
    const c = card.content;
    this._headToggle(card, !!b.enabled, (on) => save({ enabled: on }), this._eyeFor(d, "battery_auto"));
    this._sec(card, ["battery.enabled", "battery.start", "battery.stop", "battery.method", "battery.switch", "battery.offline_on", "battery.offline_min"], this._t("Akkuautomatik"));
    if (!b.enabled) { c.append(this._effect(this._t("Aus: der Akku lädt, wie Android es vorsieht."))); return [now, card]; }
    c.append(this._effect(via === "device" ? this._t("Das Display schaltet sein Laden selbst: bei {0} % an, bei {1} % aus.", start, stop)
      : via === "switch" ? this._t("Die Steckdose schaltet: bei {0} % an, bei {1} % aus.", start, stop)
      : bs.charge_ctl ? this._t("Noch keine Steckdose gewählt.") : this._t("Dieses Gerät lässt das Laden nicht abschalten (braucht root). Wähle eine Steckdose.")));
    c.append(this._eyed(this._ck(this._row(this._t("Laden ein bei"), null, this._num(start, { min: 5, max: 95, step: 5, unit: "%" }, (v) => save({ start: v }))), "start"), d, "battery_start"));
    c.append(this._eyed(this._ck(this._row(this._t("Laden aus bei"), null, this._num(stop, { min: 10, max: 100, step: 5, unit: "%" }, (v) => save({ stop: v }))), "stop"), d, "battery_stop"));
    c.append(this._ck(this._row(this._t("Laden steuern über"), { help: this._t("Gerät: HA Panel stoppt das Android-eigene Laden. Geht nur mit Kernel-Schalter, meist root. Steckdose: schaltet das Netzteil. Automatisch: Gerät, wenn möglich, sonst Steckdose."),
      status: bs.charge_ctl ? this._t("Am Gerät abschaltbar") : this._t("Am Gerät nicht abschaltbar (kein root), daher Steckdose") },
      this._seg(method, [["auto", this._t("Automatisch")], ["device", this._t("Gerät")], ["switch", this._t("Steckdose")]], (x) => save({ method: x }), true)), "method"));
    if (method !== "device") c.append(this._sub(this._ck(this._row(this._t("Steckdose"), { help: this._t("Optional. Schalter, an dem das Netzteil hängt (switch, input_boolean, light)") },
      this._entityBtn(b.switch || "", { domains: ["switch", "input_boolean", "light", "fan"], label: this._t("Entität wählen") }, (x) => save({ switch: x }))), "switch")));
    if (via === "switch") {
      c.append(this._el("div", { class: "grp" }, this._el("span", {}, this._t("Wenn das Display sich nicht meldet"))));
      c.append(this._ck(this._row(this._t("Steckdose einschalten"), { status: this._t("Akku vermutlich leer"), help: this._t("Meldet sich das Display so lange nicht (Akku leer?), wird die Steckdose eingeschaltet") },
        this._toggle(b.offline_on !== false, (on) => save({ offline_on: on }))), "offline_on"));
      if (b.offline_on !== false) c.append(this._sub(this._ck(this._row(this._t("Nach"), null, this._num(b.offline_min ?? 10, { min: 1, max: 1440, step: 1, unit: "min" }, (v) => save({ offline_min: v }))), "offline_min")));
    }
    return [now, card];
  }

  // ab 2.2.3b3: Befunde automatischer Dashboards (keine Reparatur, weil nicht bearbeitbar) hier als Liste, ab 2.4.2b3 für alle
  _autoFindings(d) {
    const a = d.settings?.problems?.attributes;
    if (!a?.befunde) return null;
    // ab 2.4.2b3: Liste für jedes Dashboard (#15); bei bearbeitbaren zusätzlich der Weg zu den Reparaturen
    const box = this._el("div", { class: "muted" }, a.auto
      ? this._t("Automatisches Dashboard: keine Reparatur, weil es sich nicht bearbeiten lässt. Diese Karten zeichnet HA Panel nur teilweise:")
      : this._t("Diese Karten zeichnet HA Panel nur teilweise oder gar nicht. Beheben oder ignorieren unter Einstellungen › Reparaturen:"));
    if (a.befunde) box.append(this._el("pre", { style: "white-space: pre-wrap; font: inherit; margin: 6px 0 0;" }, a.befunde));
    return box;
  }

  // ab 2.4.7b8 (HP-127): Verlauf – wer oder was hat Bildschirm, Schoner oder Thermostat ausgelöst (auch im Logbuch)
  // ab 3.2.9a15: Zeilen für das Fenster „Verlauf“ (Karte „Prüfen und Fehler melden“); null = lädt noch
  _traceRows(d) {
    this._traces = this._traces || {};
    const list = this._traces[d.id];
    if (list === undefined) {
      this._traces[d.id] = null;
      this._hass.callWS({ type: "hapanel/config/trace", device_id: d.id })
        .then((r) => { this._traces[d.id] = r || []; this._render(); })
        .catch(() => { this._traces[d.id] = []; this._render(); });
    }
    const what = { screen_on: this._t("Bildschirm an"), screen_off: this._t("Bildschirm aus"), saver_on: this._t("Schoner an"), saver_off: this._t("Schoner aus"),
      thermostat_heating: this._t("Heizung ein"), thermostat_idle: this._t("Heizung aus"), thermostat_set: this._t("Thermostat geändert"), setting_set: this._t("Einstellung geändert") };
    const cause = { touch: this._t("Berührung"), proximity: this._t("Annäherung"), gesture: this._t("Geste"), key: this._t("Taste"),
      presence: this._t("Anwesenheit"), motion: this._t("Kamera-Bewegung"), notification: this._t("Mitteilung"), voice: this._t("Sprachassistent"),
      ha: this._t("Home Assistant"), timer: this._t("Wartezeit"), schedule: this._t("Zeitplan"), sensor: this._t("Temperatur"),
      display: this._t("Bedienung am Display"), boot: this._t("Neustart"), app: this._t("App") };
    const rows = (list || []).slice(0, 30).map((e) => {
      const t = new Date(e.t * 1000);
      const time = t.toLocaleTimeString(this._hass.locale?.language || undefined, { hour: "2-digit", minute: "2-digit", second: "2-digit" });
      let by = cause[e.cause] || e.cause;
      if (e.cause === "ha") by += e.automation ? " · " + this._t("Automation/Skript") : e.user ? " · " + e.user : "";
      // ab 3.0.0b5: Einstellung mit Namen der Entität, z. B. „Tippton: aus → an“
      const ent = e.kind === "setting" && e.entity_id ? this._hass.states[e.entity_id]?.attributes?.friendly_name : null;
      const label = ent ? ent + ": " + (e.detail || "").replace(/\bon\b/g, this._t("an")).replace(/\boff\b/g, this._t("aus"))
        : (what[e.kind + "_" + e.state] || e.kind) + (e.detail ? " (" + e.detail + ")" : "");
      return this._el("div", { class: "trace-row", style: "display:grid;grid-template-columns:5.5em 1fr auto;gap:8px;padding:2px 0" },
        this._el("span", { class: "muted" }, time), this._el("span", {}, label), this._el("span", { class: "muted" }, by));
    });
    return list === null ? null : rows;
  }

  _traceOpen(d) {
    this._openModal({ title: this._t("Verlauf"), body: () => {
      const rows = this._traceRows(d);
      return [this._el("p", { class: "muted" }, this._t("Wer oder was hat Bildschirm, Schoner oder Thermostat ausgelöst. Dieselben Einträge stehen im Logbuch von Home Assistant")),
        ...(rows === null ? [this._el("div", { class: "muted" }, this._t("Wird geladen …"))]
          : rows.length ? rows : [this._el("div", { class: "muted" }, this._t("Noch keine Einträge seit dem letzten Start von Home Assistant"))]),
        this._el("div", { style: "margin-top:8px" }, this._el("button", { class: "t", onclick: () => { delete this._traces[d.id]; this._render(); } }, this._t("Aktualisieren")))];
    } });
  }

  // ab 3.2.9a15 (Menüs neu): Diagnose, Selbsttest, Verlauf und Fehler melden in einer Karte
  // ab 3.0.0b2 (HP-128/HP-123): Selbsttest (nur lesend) und „Auf Modell-Standard zurücksetzen“ (Werkseinstellungen je Typ)
  _checkCard(d) {
    this._checks = this._checks || {};
    const r = this._checks[d.id];
    const icon = { ok: "✅", warn: "⚠️", fail: "❌", skip: "➖" };
    const card = this._card(this._t("Prüfen und Fehler melden"), { help: this._t("Prüft, ob das Display richtig eingerichtet ist, mit Hinweis zum Beheben. Modell-Standard: Annäherung, Schoner, Akkuautomatik und Thermostat wie bei der Einrichtung") });
    const c = card.content;
    // Kurzzeile: Messwerte stehen ausführlich in der Übersicht
    const vals = this._labels.DIAGNOSE.slice(1).filter(([k]) => ["ram", "app_cpu"].includes(k)).map(([k, l]) => { const v = this._txt(d, k); return v ? `${l} ${v}` : null; }).filter(Boolean);
    if (vals.length) c.append(this._effect(`${vals.join(" · ")} (${this._t("alle Messwerte in der Übersicht")})`));
    c.append(...[this._r(d, "problems"), this._autoFindings(d), this._r(d, "reset_ignored")].filter(Boolean));
    const run = this._el("button", { class: "t", onclick: () => {
      this._checks[d.id] = null; this._render();
      this._hass.callWS({ type: "hapanel/config/selfcheck", device_id: d.id })
        .then((x) => { this._checks[d.id] = x; this._render(); })
        .catch((e) => { delete this._checks[d.id]; this._toast(this._t("Fehler: {0}", e.message || e), true); this._render(); });
    } }, this._t("Starten"));
    c.append(this._row(this._t("Selbsttest"), { status: this._t("Prüft Verbindung, Zugang, Dashboard, Startbildschirm, adb, Uhrzeit, Bildschirm, Anwesenheit, Relais, Temperatur und App-Version. Schaltet nichts.") }, run));
    if (r === null) c.append(this._el("div", { class: "muted" }, this._t("Wird geprüft …")));
    else if (r) c.append(...r.items.map((it) => this._el("div", { class: "check-row", style: "padding:2px 0" },
      this._el("div", {}, icon[it.state] + " " + it.name + (it.detail ? " (" + it.detail + ")" : "")),
      it.fix ? this._el("div", { class: "muted", style: "margin-left:1.6em" }, it.fix) : null)));
    const armed = this._resetArmed === d.id;
    const reset = this._el("button", { class: "t", onclick: () => {
      if (!armed) { this._resetArmed = d.id; this._render(); setTimeout(() => { if (this._resetArmed === d.id) { this._resetArmed = null; this._render(); } }, 5000); return; }
      this._resetArmed = null;
      this._hass.callWS({ type: "hapanel/config/profile", device_id: d.id })
        .then(() => { this._toast(this._t("Auf Modell-Standard zurückgesetzt")); this._reload && this._reload(); })
        .catch((e) => this._toast(this._t("Fehler: {0}", e.message || e), true));
    } }, armed ? this._t("Wirklich zurücksetzen?") : this._t("Zurücksetzen"));
    c.append(this._row(this._t("Auf Modell-Standard"), { status: this._t("Annäherung, Schoner, Akkuautomatik und Thermostat wie bei der Einrichtung") }, reset));
    const rows = this._traceRows(d);
    // ab 3.3.4b5: Zeit, Ereignis und Auslöser mit Trenner (textContent des Rasters klebte sie aneinander)
    const last = rows && rows.length ? Array.from(rows[0].children).map((x) => x.textContent.replace(/\s+/g, " ").trim()).filter(Boolean).join(" · ") : null;
    c.append(this._row(this._t("Verlauf"), { status: last ? this._t("zuletzt {0}", last) : this._t("Wer oder was hat Bildschirm, Schoner oder Thermostat ausgelöst") },
      this._el("button", { class: "t", onclick: () => this._traceOpen(d) }, this._t("Anzeigen"))));
    // ab 3.0.1b8 (Debug-Strategie Stufe 2): Diagnose-Download (anonymisiert) und GitHub-Formular mit Versionen
    const diagUrls = () => this._hass.callWS({ type: "hapanel/config/diagnostics", device_id: d.id });
    const fail = (e) => this._toast(this._t("Fehler: {0}", e.message || e), true);
    const download = this._el("button", { class: "t", onclick: () => diagUrls().then((x) => {
      const a = document.createElement("a"); a.href = x.download; a.download = ""; document.body.appendChild(a); a.click(); a.remove();
    }).catch(fail) }, this._t("Diagnose"));
    const report = this._el("button", { class: "t", onclick: () => diagUrls().then((x) => window.open(x.report, "_blank", "noopener")).catch(fail) },
      this._t("Fehler melden"));
    c.append(this._row(this._t("Fehler melden"), { status: this._t("Diagnose anonymisiert herunterladen und im GitHub-Formular anhängen") },
      this._el("div", { class: "pair" }, download, report)));
    return card;
  }

  // ab 3.2.9a15 (Menüs neu): fünf Karten für dieses Display, darunter „Für alle Displays“ mit der Karte HA-Panel-Seite
  _areaSystem(d) {
    const upd = this._box(this._t("Updates"), null, [this._r(d, "app_update"), this._r(d, "update_channel"),
      this._msgEnt ? this._el("div", { class: "err" }, this._msgEnt) : null]);
    const [remote, leave] = this._system(d);
    const page = this._box(this._t("HA-Panel-Seite"), this._t("Gilt für alle Displays: wie diese Seite aussieht und welche Schlüssel HA Panel nutzt."),
      [this._languageRow(), ...this._viewRows(), this._pixabayRow(this._t("Pixabay-API-Schlüssel"))]);
    const all = this._el("div", { class: "grp areagrp" }, this._el("span", {}, this._t("Für alle Displays")));
    return [[upd, this._checkCard(d), this._settingsAccessBox(d), remote, leave], [all, page]];
  }

  // ab 3.2.9a15: freiwillige Unterstützung (Links wie in .github/FUNDING.yml), kein Banner, kein Pop-up.
  // ab 3.3.0a5: in der Übersicht, als Knöpfe im Stil von Buy Me a Coffee und GitHub Sponsors; Logos als SVG im Code,
  // keine Skripte von fremden Servern
  _donateCard() {
    const svg = (markup) => { const t = document.createElement("template"); t.innerHTML = markup; return t.content.firstChild; };
    const cup = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M7 11h16l-1.8 15.2A2 2 0 0 1 19.2 28h-8.4a2 2 0 0 1-2-1.8z" fill="#fff" stroke="#000" stroke-width="1.6" stroke-linejoin="round"/>'
      + '<path d="M6 8.5h18a1 1 0 0 1 1 1V11H5V9.5a1 1 0 0 1 1-1z" fill="#fff" stroke="#000" stroke-width="1.6" stroke-linejoin="round"/>'
      + '<path d="M23 14h2.2a2.8 2.8 0 0 1 0 5.6H22.4" fill="none" stroke="#000" stroke-width="1.6"/><path d="M9.6 15.5h10.8l-.6 5H10.2z" fill="#FFDD00"/></svg>';
    const heart = '<svg viewBox="0 0 16 16" aria-hidden="true"><path class="hrt" d="M8 14.25.345 6.75C-.9 5.45-.6 3.2 1 2.2 2.4 1.3 4.2 1.6 5.3 2.8L8 5.6l2.7-2.8c1.1-1.2 2.9-1.5 4.3-.6 1.6 1 1.9 3.25.655 4.55z"/></svg>';
    const gh = customElements.get("ha-icon") ? Object.assign(document.createElement("ha-icon"), { icon: "mdi:github" }) : null;
    const a = (cls, href, ...kids) => this._el("a", { class: cls, href, target: "_blank", rel: "noopener" }, ...kids);
    // Schrift „Cookie“ (Ania Kruk, SIL OFL 1.1, unverändert, fonts/OFL-Cookie.txt) wie im Original-Knopf; @font-face wirkt nur im Dokument, nicht im Shadow-DOM
    if (!document.getElementById("hapanel-cookie-font")) document.head.append(Object.assign(document.createElement("style"), { id: "hapanel-cookie-font",
      textContent: "@font-face{font-family:'Cookie';src:url('/hapanel_static/fonts/cookie.woff2') format('woff2');font-display:swap}" }));
    return this._box(this._t("HA Panel unterstützen"), this._t("Freiwillig. HA Panel bleibt kostenlos."), [
      this._el("div", { class: "supp" },
        a("bmc", "https://buymeacoffee.com/chochb", svg(cup), "Buy me a coffee"),
        a("ghs", "https://github.com/sponsors/chochb", gh, svg(heart), "Sponsor"))]);
  }

  // ab 3.1.1b5 (HA-Panel#56): Zugriff auf die lokalen Einstellungen am Display (App ab 3.3.2b6)
  _settingsAccessBox(d) {
    const a = d.settings?.settings_access;
    if (!a) return this._box(this._t("Zugriff und Entitäten"), null, [this._entitiesRow(d)]);
    const pinSet = !!d.settings?.settings_pin?.value;
    const set = (key, value) => this._call({ type: "hapanel/config/setting", device_id: d.id, key, value });
    // ab 3.1.2 (Int#54): „Immer, mit PIN“; eine Regel „… mit PIN“ ohne gespeicherte PIN wird vorgemerkt, das PIN-Feld
    // erscheint, und die Regel gilt, sobald die PIN gespeichert ist (vorher: nur Hinweis, kein PIN-Feld)
    const PIN_MODES = ["always_pin", "offline_pin"];
    this._pinWant ??= {};
    if (pinSet || PIN_MODES.includes(a.value)) delete this._pinWant[d.id];
    const want = this._pinWant[d.id];
    const shown = want || a.value || "always";
    const opts = [["always", this._t("Immer")], ["always_pin", this._t("Immer, mit PIN")], ["offline", this._t("Nur ohne Verbindung")],
      ["offline_pin", this._t("Nur ohne Verbindung, mit PIN")], ["never", this._t("Nie")]];
    const rows = [this._row(this._t("Einstellungen am Display"), { help: this._t("Wann man am Display die Einstellungen öffnen kann: Wischen von der ersten Ansicht, Zahnrad in der Titelleiste, Gesten und Tasten mit „Einstellungen“ und damit auch die Android-Einstellungen. „Ohne Verbindung“ heißt: das Display erreicht Home Assistant nicht. Ein offenes Einstellungsfenster schließt sich, sobald es nicht mehr erlaubt ist. Die Verwaltung hier bleibt immer möglich. Braucht App 3.3.2b6.") },
      this._select(shown, opts, (v) => {
        if (PIN_MODES.includes(v) && !pinSet) {
          this._pinWant[d.id] = v;
          this._toast(this._t("PIN eingeben und speichern – dann gilt die Regel"));
          this._render();
          return;
        }
        delete this._pinWant[d.id];
        if (v === a.value) { this._render(); return; }
        set("settings_access", v);
      }))];
    this._ck(rows[0], "settings_access");
    if (PIN_MODES.includes(shown) || pinSet) {
      const input = this._el("input", { type: "password", inputmode: "numeric", maxlength: "8", autocomplete: "off",
        placeholder: pinSet ? this._t("gespeichert – neu eingeben zum Ändern") : this._t("4 bis 8 Ziffern") });
      const btn = this._el("button", { class: "t", onclick: async () => {
        const pin = input.value.trim();
        if (pin && !/^[0-9]{4,8}$/.test(pin)) { this._toast(this._t("Die PIN braucht 4 bis 8 Ziffern"), true); return; }
        btn.disabled = true;
        const pending = this._pinWant[d.id];
        if (await set("settings_pin", pin)) {
          if (pin && pending) { delete this._pinWant[d.id]; await set("settings_access", pending); }
          this._toast(pin ? this._t("PIN gespeichert") : this._t("PIN entfernt"));
        }
        btn.disabled = false;
      } });
      const mode = () => {
        const typed = !!input.value.trim();
        btn.textContent = typed || !pinSet ? this._t("Speichern") : this._t("Löschen");
        btn.classList.toggle("danger", !typed && pinSet);
        btn.disabled = !typed && !pinSet;
      };
      input.addEventListener("input", mode);
      mode();
      const sub = this._row(this._t("PIN"), { help: this._t("Für die Regeln „… mit PIN“: Das Display fragt nach dieser PIN, bevor es die Einstellungen zeigt, bei „Nur ohne Verbindung, mit PIN“ nur ohne Verbindung. Auf dem Display liegt nur ein Hash. „Löschen“ entfernt die PIN; aus „… mit PIN“ wird dann dieselbe Regel ohne PIN. „Immer, mit PIN“ braucht App 3.3.3.") },
        this._el("div", { class: "pxk" }, input, btn));
      // ab 3.1.3 (Int#54): normale Zeile statt .sub – die Einrückungslinie (border-left) stand allein als Strich vor „PIN“
      rows.push(sub);
    }
    rows.push(this._entitiesRow(d));
    return this._box(this._t("Zugriff und Entitäten"), this._t("Wer am Display an die Einstellungen kommt, und welche Einstellungen dieses Displays zusätzlich als Entität in HA stehen."), rows);
  }

  // --- ab 3.1.0: Modi (modes.py) – Verwaltung, Abweichungen je Modus, Umschalten je Display ---
  async _modesWS(msg) {
    try {
      this._modeData = { ...(await this._hass.callWS(msg)), dev: msg.device_id || this._modeData?.dev };
      // ab 3.3.0a5: Name von „Kein Benutzer“ kommt in der HA-Sprache → in der Sprache der Konfigseite zeigen (eigener Name bleibt)
      if (GUEST_DEFAULTS.includes(this._modeData.guest)) this._modeData.guest = this._t("Kein Benutzer");
      this._modeErr = "";
    } catch (e) { this._modeErr = this._t("Fehler: {0}", e.message || e); }
    this._render();
  }

  _modeVal(key, v) {
    if (v == null || v === "") return "–";
    if (typeof v === "boolean") return v ? this._t("an") : this._t("aus");
    if (key === "brightness" || key === "saver_dim") return `${v} %`;
    if (key === "theme_mode") return this._labels.MODE_LABEL[v] || v;
    if (key === "theme") return this._optionLabel(key, v);
    // ab 3.2.8b1: Ton bei Timer-Ende (Namen wie in Sprache › Timer)
    // ab 3.2.8rc4: Ton nach dem Sprechen
    if (key === "voice_think_tone") return { off: this._t("Aus"), ack: this._t("Verstanden"), soft: this._t("Sanft"), blip: this._t("Blip"),
      chime: this._t("Zwei-Ton-Gong"), computer: this._t("Computer"), robot: this._t("Roboter"), click: this._t("Klick") }[v] || String(v);
    // ab 3.2.8rc5: „Klingelt auf“ je Modus (Begriffe wie Timer · Klingeln)
    if (key === "voice_timer_ring_at") return { none: this._t("Nirgends"), display: this._t("Display"), speaker: this._t("Lautsprecher"), both: this._t("Beide") }[v] || String(v);
    // ab 3.2.8rc6: Klingeldauer und Klingellautstärke je Modus
    if (key === "voice_timer_ring") return { short: this._t("Kurz (3×)"), "30s": "30 s", "1m": "1 min", "2m": "2 min", "5m": "5 min", until_confirmed: this._t("Bis zur Bestätigung") }[v] || String(v);
    if (key === "voice_speaker_ring_volume") return Number(v) ? `${v} %` : this._t("Wie der Player");
    if (key === "voice_timer_sound") return { off: this._t("Aus"), default: this._t("Systemton"), alarm: this._t("Wecker"), blip: this._t("Blip"),
      chime: this._t("Zwei-Ton-Gong"), computer: this._t("Computer"), robot: this._t("Roboter"), click: this._t("Klick"), voice_pe: "Voice PE",
      custom: this._t("Eigene Tondatei") }[v] || (String(v).charAt(0).toUpperCase() + String(v).slice(1));
    // ab 3.2.9a17
    if (key === "thermo_preset" && v === "sleep") return this._t("Nacht");
    if (key === "thermo_comfort") return `${v} °C`;
    if (key === "voice_sensitivity" || key === "voice_tone_volume") return `${v} %`;
    if (key === "saver_photo_source") return { weather: this._t("Wetter"), motif: this._t("Motiv"), own: this._t("Eigene"), entities: this._t("Bildentitäten"), ambient: "Ambient" }[v] || String(v);
    if (key === "agenda_calendars" || key === "agenda_todos") return (Array.isArray(v) ? v : [v]).map((x) => this._hass?.states?.[x]?.attributes?.friendly_name || x).join(", ") || "–";
    if (key === "saver_media") return (Array.isArray(v) ? v : [v]).map((x) => this._hass?.states?.[x]?.attributes?.friendly_name || x).join(", ") || "–";
    if (key === "settings_access" || key === "zoom" || key === "tap_assist" || key === "voice_visual" || key === "voice_tone" || key === "voice_wake_word_2" || key === "saver_clock") {
      try { const l = this._optionLabel(key, v); if (l && l !== v) return l; } catch (_e) { /* Rückfall unten */ }
    }
    return this._labels.MODE_OPT[v] || String(v);
  }

  _modeCtl(it, value, set) {
    // ab 3.2.8rc6: „Klingelt auf“ im Modus mit derselben Segmentauswahl wie in Standard
    if (it.key === "voice_timer_ring_at") return this._seg(value ?? "", (it.options || []).map((o) => [o, this._modeVal(it.key, o)]), set, true);
    // ab 3.2.8rc6: Klingellautstärke wie in Standard („Wie der Player“ = 0); Klingelton ohne „Aus“ (das regelt „Klingelt auf“)
    if (it.key === "voice_speaker_ring_volume") return this._pick(String(Number(value) || 0), [["0", this._t("Wie der Player")], ...[20, 30, 40, 50, 60, 70, 80, 90, 100].map((x) => [String(x), x + " %"])], (x) => set(Number(x)));
    if (it.key === "voice_timer_sound" && value !== "off") it = { ...it, options: (it.options || []).filter((o) => o !== "off") };
    if (it.domain === "switch" || it.domain === "light") return this._toggle(!!value, set);
    // ab 3.2.9a17: Dashboard-Seite (Pfad/Nummer) und Wiedergabe (Player) im Schoner
    if (it.domain === "text") return this._text(value ?? "", { placeholder: "lights" }, (x) => set(x));
    if (it.domain === "media") return this._entityBtn((Array.isArray(value) ? value[0] : value) || "", { domains: ["media_player"], label: this._t("Player wählen"), clear: true }, (x) => set(x ? [x] : []));
    if (it.domain === "number") return this._num(value, { min: it.min, max: it.max, step: it.step, unit: it.unit }, set);
    // ab 3.2.9a18: Kalender/To-do-Listen je Benutzer (Mehrfachauswahl)
    if (it.domain === "entities") {
      const ed = it.entity_domain || "calendar";
      const opts = Object.keys(this._hass?.states || {}).filter((e) => e.startsWith(`${ed}.`)).sort().map((e) => [e, this._hass.states[e].attributes?.friendly_name || e]);
      return this._multi(`mode-ent:${it.key}`, Array.isArray(value) ? value : [], opts, (ids) => set(ids));
    }
    if (it.domain === "select") {
      const opts = (it.options || []).map((o) => [o, this._modeVal(it.key, o)]);
      return opts.length > 4 ? this._select(value ?? "", opts, set) : this._pick(value ?? "", opts, set);
    }
    return this._el("span", { class: "val" }, this._modeVal(it.key, value));
  }

  /** Modus-Daten laden (einmal je Display); null solange sie fehlen. */
  _modeLoad(d) {
    const md = this._modeData;
    if (md && md.dev === d.id) return md;
    if (this._modeLoading !== d.id) { this._modeLoading = d.id; this._modesWS({ type: "hapanel/modes/get", device_id: d.id }).then(() => { this._modeLoading = null; }); }
    return null;
  }

  /** ab 3.0.1rc2: Schnellauswahl in Übersicht › Jetzt – Modus wählen, optional für eine Zeit. */
  _modeNowRows(d) {
    const md = this._modeLoad(d);
    if (!md) return [];
    const ws = (msg) => this._modesWS({ device_id: d.id, ...msg });
    const st = md.states?.[d.id] || { id: "standard" };
    const opts = [["standard", md.standard], ...md.modes.map((m) => [m.id, m.name])];
    const src0 = { manual: this._t("manuell"), schedule: this._t("Zeitplan"), automation: this._t("Automation"), display: this._t("am Display"), timer: this._t("Zeit abgelaufen") };
    const src = src0[st.source];
    const until = st.until ? new Date(st.until).toLocaleTimeString(this._hass.locale?.language, { hour: "2-digit", minute: "2-digit" }) : null;
    const rows = [this._row(this._t("Aktiver Modus"), { help: this._t("Ein Modus stellt mehrere Einstellungen auf einmal um, z. B. Nicht stören: Mitteilungen stumm, kein Tippton, Sprache pausiert. Zurück zu Standard stellt alles wieder her. Modi bearbeiten: Karte Modi. Als Entität: Auswahl „Modus“."),
      status: [src, until ? this._t("bis {0}", until) : null].filter(Boolean).join(" · ") || null },
      this._select(st.id, opts, (v) => ws({ type: "hapanel/modes/activate", mode_id: v })))];
    if (st.id !== "standard") {
      rows.push(this._sub(this._row(this._t("Zurück zu Standard"), { help: this._t("Danach zurück zu Standard (oder zum Modus eines laufenden Zeitplans)") },
        this._el("span", { style: "display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end" },
          [[60, this._t("in 1 Std.")], [180, this._t("in 3 Std.")], [480, this._t("in 8 Std.")]].map(([min, l]) => this._el("button", { class: "t",
            onclick: () => ws({ type: "hapanel/modes/activate", mode_id: st.id, minutes: min }) }, l))))));
    }
    // ab 3.3.0a2: Benutzer am Display umschalten (Kein Benutzer = Display-Standard), nur wenn es Benutzer gibt
    if (md.persons?.length) {
      const pst = md.person_states?.[d.id] || { id: "guest" };
      const psrc = pst.id !== "guest" ? src0[pst.source] : null;
      rows.push(this._row(this._t("Aktiver Benutzer"), { help: this._t("Der Benutzer stellt seine eigenen Einstellungen ein, z. B. Schoner-Hintergrund, Termine und To-dos. Kein Benutzer = Einstellungen des Displays. Einen Gast legst du als eigenen Benutzer an. Ein Modus hat Vorrang. Benutzer bearbeiten: Bereich Benutzer und Modi. Als Entität: Auswahl „Benutzer“."),
        status: psrc || null },
        this._select(pst.id, [["guest", md.guest], ...md.persons.map((x) => [x.id, x.name])], (v) => ws({ type: "hapanel/persons/set", person_id: v }))));
    }
    return rows;
  }

  /** ab 3.0.2: gewählte Modus-Ebene (null = Standard, also normale Ansicht). */
  _modeLayerOf(d) {
    if (!this._modeLayer) return null;
    const md = this._modeLoad(d);
    return md ? this._modeFind(md, this._modeLayer) : null;
  }

  /** ab 3.2.9a18: Modus oder Benutzer (Kennung „p_…“) aus den Modus-Daten. */
  _modeFind(md, id) {
    if (!md || !id) return null;
    return (String(id).startsWith("p_") ? md.persons : md.modes)?.find((x) => x.id === id) || null;
  }

  /** Darf diese Ebene (Modus oder Benutzer) die Einstellung ändern? */
  _layerAllows(m, it) {
    return String(m?.id || "").startsWith("p_") ? it.p !== false : it.m !== false;
  }

  /**
   * Umschalter „Einstellungen für“: Standard, alle Modi, alle Benutzer. Wählen schaltet NICHT um, es zeigt nur die Werte der Ebene.
   * ab 3.3.0a1: Symbol in der Kopfzeile (Ring in der Farbe der gewählten Ebene), ohne „Neuer Modus“ (das gibt es in der Karte Modi).
   */
  _modePill(d) {
    const md = this._modeLoad(d);
    if (!md) return null;
    const m = this._modeLayerOf(d);
    const opts = [["standard", md.standard], ...md.modes.map((x) => [x.id, x.name]), ...(md.persons || []).map((x) => [x.id, `👤 ${x.name}`])];
    const sel = this._select(m ? m.id : "standard", opts, (v) => {
      this._modeDel = null;
      this._modeLayer = v === "standard" ? null : v;
      this._render();
    });
    const name = m ? m.name : md.standard;
    const tip = this._t("Einstellungen für: {0}", name) + "\n" +
      this._t("Modus oder Benutzer wählen, um seine Einstellungen zu sehen und zu ändern. Das schaltet nicht um; umschalten: Übersicht › Jetzt oder am Display.");
    sel.setAttribute("aria-label", this._t("Einstellungen für: {0}", name));
    const icon = m ? (m.icon || (String(m.id).startsWith("p_") ? "mdi:account-outline" : "mdi:tune-variant")) : "mdi:account-switch-outline";
    // ab 3.3.1a1: Benutzer mit Bild zeigen ihr Bild (wie am Display), sonst Symbol
    const pic = m && String(m.id).startsWith("p_") ? m.picture : null;
    const ico = pic ? this._el("img", { src: pic, alt: "", class: "hpic" })
      : customElements.get("ha-icon") ? Object.assign(document.createElement("ha-icon"), { icon }) : this._el("span", {}, "⇄");
    return this._el("label", { class: `hmodebtn${m ? " on" : ""}`, style: m?.color ? `--mc:${m.color}` : null, title: tip }, ico, sel);
  }

  /** ab 3.2.9a7: Liste der Modi, Bearbeiten öffnet das Fenster des Modus (_modeBody); ab 3.2.9a8 in der Übersicht statt eigenem Bereich. */
  _modeListCard(d) {
    const md = this._modeLoad(d);
    if (!md) return null;
    const st = md.states?.[d.id] || { id: "standard" };
    const item = (m, name, icon, color, sum) => {
      const gi = this._el("span", { class: "gi" }); if (color) gi.style.setProperty("--gc", color);
      if (customElements.get("ha-icon")) gi.append(Object.assign(document.createElement("ha-icon"), { icon: icon || "mdi:tune-variant" })); else gi.append("•");
      return this._el("div", { class: "navi mrow", "data-cid": m ? `modes.${m.id}` : null, "data-cl": name }, gi,
        this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, name, st.id === (m ? m.id : "standard") ? this._el("span", { class: "mact" }, this._t("aktiv")) : null),
          sum ? this._el("span", { class: "gs" }, sum) : null),
        m ? this._el("button", { class: "t", type: "button", onclick: () => this._modeOpen(d, m.id) }, this._t("Bearbeiten")) : null);
    };
    const schedName = (id) => this._hass?.states?.[id]?.attributes?.friendly_name || id;
    const list = this._el("div", { class: "sublist" },
      item(null, md.standard, "mdi:home-outline", null, this._t("Grundeinstellungen – was in den Bereichen eingestellt ist")),
      md.modes.map((m) => item(m, m.name, m.icon, m.color, [this._t("{0} Einstellungen anders", (md.catalog || []).filter((it) => this._modeEff(d, m, it.key) !== undefined).length),
        m.schedule ? this._t("Zeitplan „{0}“", schedName(m.schedule)) : null].filter(Boolean).join(" · "))));
    const add = this._el("div", { class: "trybar" }, this._el("div", { class: "btns" }, this._el("button", { class: "t", onclick: async () => {
      const before = new Set(md.modes.map((x) => x.id));
      await this._modesWS({ device_id: d.id, type: "hapanel/modes/save", name: this._t("Neuer Modus") });
      const id = (this._modeData?.modes || []).find((x) => !before.has(x.id))?.id;
      if (id) this._modeOpen(d, id);
    } }, this._t("＋ Neuer Modus"))));
    return this._sec(this._card(this._t("Modi"), { help: this._t("Ein Modus stellt mehrere Einstellungen auf einmal um. Bearbeiten öffnet sein Fenster: Name, Symbol, Farbe, Zeitplan und alles, was er an diesem Display anders setzt als Standard.") }, list, add),
        md.modes.map((m) => `modes.${m.id}`), this._t("Modi"));
  }

  /** ab 3.2.9a17: Bereich „Benutzer und Modi“: Jetzt (aktiver Modus groß, Umschalten per Chip), Modi, Umschalten. Benutzer kommt mit Multiuser. */
  _areaModes(d) {
    const md = this._modeLoad(d);
    if (!md) return [[this._el("div", { class: "muted" }, this._t("Lädt …"))], []];
    const ws = (msg) => this._modesWS({ device_id: d.id, ...msg });
    const st = md.states?.[d.id] || { id: "standard" };
    const cur = md.modes.find((x) => x.id === st.id);
    const src = { manual: this._t("manuell"), schedule: this._t("Zeitplan"), automation: this._t("Automation"), display: this._t("am Display"), timer: this._t("Zeit abgelaufen") }[st.source];
    const until = st.until ? new Date(st.until).toLocaleTimeString(this._hass.locale?.language, { hour: "2-digit", minute: "2-digit" }) : null;
    const chip = (id, name, color) => this._el("button", { type: "button", class: `mpick${st.id === id ? " on" : ""}`, style: color ? `--mc:${color}` : null,
      onclick: () => ws({ type: "hapanel/modes/activate", mode_id: id }) }, this._el("i", {}), name);
    const now = this._card(this._t("Jetzt"), { wiki: "Modes#switch", help: this._t("Aktiver Modus an diesem Display. Antippen schaltet um; „Zurück zu Standard“ nach einer Zeit oder sofort.") },
      this._el("div", { class: "bbig" }, this._el("b", {}, cur ? cur.name : md.standard), this._el("span", {}, [src, until ? this._t("bis {0}", until) : null].filter(Boolean).join(" · "))),
      this._el("div", { class: "mpicks" }, chip("standard", md.standard, "#757575"), md.modes.map((m) => chip(m.id, m.name, m.color))),
      st.id !== "standard" ? this._row(this._t("Zurück zu Standard"), {}, this._el("span", { style: "display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end" },
        [[60, this._t("in 1 Std.")], [180, this._t("in 3 Std.")], [480, this._t("in 8 Std.")]].map(([min, l]) => this._el("button", { class: "t",
          onclick: () => ws({ type: "hapanel/modes/activate", mode_id: st.id, minutes: min }) }, l)),
        this._el("button", { class: "t", onclick: () => ws({ type: "hapanel/modes/activate", mode_id: "standard" }) }, this._t("jetzt")))) : null);
    // ab 3.2.9a18: Benutzer am Display (Kein Benutzer = Display-Standard)
    const pst = md.person_states?.[d.id] || { id: "guest" };
    const pchip = (id, name, color) => this._el("button", { type: "button", class: `mpick${pst.id === id ? " on" : ""}`, style: color ? `--mc:${color}` : null,
      onclick: () => ws({ type: "hapanel/persons/set", person_id: id }) }, this._el("i", {}), name);
    if (md.persons?.length) {
      now.content.append(this._row(this._t("Benutzer"), { status: pst.id !== "guest" ? this._t("Vorrang: Standard < Benutzer < Modus") : null }, null),
        this._el("div", { class: "mpicks" }, pchip("guest", md.guest, "#757575"), md.persons.map((p) => pchip(p.id, p.name, p.color))));
    }
    const more = (eid) => () => this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: eid } }));
    const ent = (key, label) => { const eid = this._st(d, key)?.entity_id;
      return this._row(label, { status: eid || null }, eid ? this._el("button", { class: "t", onclick: more(eid) }, this._t("Anzeigen")) : this._el("span", { class: "val" }, "–")); };
    const sw = this._card(this._t("Umschalten"), { help: this._t("Wege, Modus oder Benutzer zu wechseln, außer hier und in der Übersicht.") },
      this._row(this._t("Gesten und Tasten"), { status: this._t("Aktionen „Modus setzen“ und „Benutzer wechseln“") }, this._el("button", { class: "t", onclick: () => this._goTo("gestures") }, this._t("Gesten und Tasten ›"))),
      ent("op_mode", this._t("Entität „Modus“")), ent("person", this._t("Entität „Benutzer“")),
      this._row(this._t("In Automationen"), { status: this._t("Aktionen hapanel.set_mode (Modus, Dauer oder Uhrzeit) und hapanel.set_person") }, null));
    return [[now, this._modeListCard(d), this._personListCard(d), this._indicatorCard(d), sw].filter(Boolean), []];
  }

  /** ab 3.2.9a18: Liste der Benutzer (Personen aus Home Assistant oder eigene); Bearbeiten öffnet dasselbe Fenster wie ein Modus. */
  _personListCard(d) {
    const md = this._modeData;
    const pst = md.person_states?.[d.id] || { id: "guest" };
    const cat = md.catalog || [];
    const item = (p) => {
      const gi = this._el("span", { class: "gi" }); if (p?.color) gi.style.setProperty("--gc", p.color);
      if (p?.picture) gi.append(this._el("img", { src: p.picture, alt: "", class: "pimg" }));
      else if (customElements.get("ha-icon")) gi.append(Object.assign(document.createElement("ha-icon"), { icon: p?.icon || "mdi:account-outline" })); else gi.append("•");
      const name = p ? p.name : md.guest;
      const sum = p ? this._t("{0} Einstellungen anders", cat.filter((it) => it.p !== false && this._modeEff(d, p, it.key) !== undefined).length)
        : this._t("Display-Standard, wenn niemand gewählt ist");
      return this._el("div", { class: "navi mrow", "data-cid": p ? `modes.${p.id}` : null, "data-cl": name }, gi,
        this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, name, pst.id === (p ? p.id : "guest") ? this._el("span", { class: "mact" }, this._t("aktiv")) : null),
          this._el("span", { class: "gs" }, sum)),
        p ? this._el("button", { class: "t", type: "button", onclick: () => this._modeOpen(d, p.id) }, this._t("Bearbeiten")) : null);
    };
    const add = this._el("div", { class: "trybar" }, this._el("div", { class: "btns" },
      this._el("button", { class: "t", onclick: () => this._modesWS({ device_id: d.id, type: "hapanel/persons/sync" }) }, this._t("Personen aus Home Assistant")),
      this._el("button", { class: "t", onclick: async () => {
        const before = new Set((md.persons || []).map((x) => x.id));
        await this._modesWS({ device_id: d.id, type: "hapanel/persons/save", name: this._t("Neuer Benutzer") });
        const id = (this._modeData?.persons || []).find((x) => !before.has(x.id))?.id;
        if (id) this._modeOpen(d, id);
      } }, this._t("＋ Neuer Benutzer"))));
    // ab 3.3.0a5: aus „Am Display“ hierher (gehört zu den Benutzern, nicht zur Anzeige)
    const ind = md.indicator || {};
    const reset = md.persons?.length ? this._row(this._t("Benutzer beenden"), { help: this._t("Der Benutzer endet von selbst, danach gilt wieder kein Benutzer (Display-Standard). Nach dem Schoner: Der Schoner zeigt noch Fotos und Termine des Benutzers, beim Aufwachen ist kein Benutzer mehr aktiv. Wenn niemand da ist: sobald die Anwesenheit (Hardware und Anwesenheit) niemanden mehr erkennt.") },
      this._seg(ind.reset || "never", [["never", this._t("Nie")], ["saver", this._t("Nach dem Schoner")], ["absent", this._t("Wenn niemand da ist")]],
        (v) => this._modesWS({ device_id: d.id, type: "hapanel/modes/indicator", values: { reset: v } }), true)) : null;
    return this._card(this._t("Benutzer"), { help: this._t("Wer gerade am Display ist. Ein Benutzer setzt eigene Werte (Dashboard, Theme, Schoner, Sprache …); ein Modus gewinnt darüber. Kein Benutzer = Display-Standard. Einen Gast legst du als eigenen Benutzer an.") },
      this._el("div", { class: "sublist" }, item(null), (md.persons || []).map(item)), add, reset);
  }

  /**
   * ab 3.3.0a2: Benutzerbild – Standard ist das Bild der Person aus Home Assistant; optional ein eigenes (hochgeladen
   * in den Bildspeicher von HA, /api/image/serve/…) oder nur das Symbol. Das eigene Bild bleibt beim Umschalten erhalten.
   */
  _personImgRows(m, save) {
    const haPic = m.entity ? this._hass?.states?.[m.entity]?.attributes?.entity_picture || null : null;
    const cur = m.image === "icon" ? "icon" : m.image === "own" ? "own" : "ha";
    const thumb = (src) => (src ? this._el("img", { src, alt: "", class: "pthumb" }) : this._el("span", { class: "val" }, "–"));
    const input = this._el("input", { type: "file", accept: "image/*", style: "display:none" });
    input.addEventListener("change", async () => {
      const f = input.files?.[0];
      if (!f) return;
      try {
        const fd = new FormData();
        fd.append("file", f);
        const r = await this._hass.fetchWithAuth("/api/image/upload", { method: "POST", body: fd });
        if (!r.ok) throw new Error(String(r.status));
        const it = await r.json();
        const old = String(m.image_url || "").match(/^\/api\/image\/serve\/([^/]+)\//)?.[1];
        await save({ image: "own", image_url: `/api/image/serve/${it.id}/512x512` });
        if (old && old !== it.id) this._hass.callWS({ type: "image/delete", image_id: old }).catch(() => {});
      } catch (e) {
        this._modeErr = this._t("Hochladen fehlgeschlagen: {0}", e?.message || e);
        this._render();
      }
    });
    const rows = [this._row(this._t("Bild"), { help: this._t("Bild des Benutzers am Display (Kreis und Badge) und in den Listen. Aus Home Assistant: das Bild der verknüpften Person. Eigenes: ein hochgeladenes Bild. Symbol: kein Bild, nur Symbol und Farbe.") },
      this._seg(cur, [["ha", this._t("Aus Home Assistant")], ["own", this._t("Eigenes")], ["icon", this._t("Symbol")]], (v) => save({ image: v }), true))];
    if (cur === "ha") {
      rows.push(this._sub(this._row(this._t("Aus Home Assistant"), { status: haPic ? null : (m.entity ? this._t("Die Person hat in Home Assistant kein Bild. Bis dahin: Symbol.") : this._t("Keine Person gewählt. Bis dahin: Symbol.")) }, thumb(haPic))));
    } else if (cur === "own") {
      rows.push(this._sub(this._row(this._t("Eigenes Bild"), { status: m.image_url ? null : this._t("Noch kein Bild hochgeladen. Bis dahin: Bild aus Home Assistant.") },
        this._el("span", { style: "display:flex;gap:8px;align-items:center;justify-content:flex-end" }, m.image_url ? thumb(m.image_url) : null,
          this._el("button", { class: "t", type: "button", onclick: () => input.click() }, m.image_url ? this._t("Anderes Bild") : this._t("Bild hochladen")), input))));
    }
    return rows;
  }

  /**
   * ab 3.2.9a18: Karte „Am Display“ – Modus-/Benutzer-Symbol als Kreis oder Badge, Antippen.
   * ab 3.3.1a1 („lieber zu Modi/User packen und nen Link vom BS dahin“): alle Orte hier; Schoner und Wiedergabe zeigen
   * nur noch den Stand und springen hierher (_whoLink, data-jump).
   * ab 3.3.2a1 („Reiter Dashboard / Bildschirmschoner / Musikschoner, jeweils Anzeigen, Position, Lage, Größe, Antippen“):
   * oben was für alle Orte gilt, darunter Reiter (_indTab). Schoner: Anzeigen/Position/Größe in den Schoner-Einstellungen
   * (who, positions.who, sizes.who); Musikschoner ohne Mitte (dort ist das Cover). Antippen je Ort (tap_<ort>, leer = tap).
   */
  _indicatorCard(d) {
    // ab 3.3.2a2 („Zeigen als, Zeigt, Auch ohne … ebenfalls für die Einzelauswahl und ne Funktion für Übernehmen“):
    // alles je Reiter (show_/mode_/user_/always_<ort>); show bleibt Hauptschalter (aus, sobald kein Ort mehr an ist).
    // „Übernehmen auf“ überträgt die Einstellungen des Reiters auf die anderen Orte.
    const md = this._modeData;
    const ind = md.indicator || {};
    const send = (values) => this._modesWS({ device_id: d.id, type: "hapanel/modes/indicator", values });
    const set = (k, v) => send({ [k]: v });
    const sv = d.saver || {};
    const saveSv = (changes) => this._call({ type: "hapanel/config/saver", device_id: d.id, changes });
    const master = (ind.show || "off") !== "off";
    const jmp = (el, k) => { if (el?.dataset) el.dataset.jump = k; return el; };
    const SIZES = [["s", this._t("Klein")], ["m", this._t("Mittel")], ["l", this._t("Groß")]];
    const SLOTS = ["tl", "tc", "tr", "ml", "c", "mr", "bl", "bc", "br"];
    const PLACES = ["dash", "saver", "music"];
    const NAMES = { dash: this._t("Dashboard"), saver: this._t("Bildschirmschoner"), music: this._t("Musikschoner") };
    const help = this._t("Ob und wo das Display Modus und Benutzer zeigt (Dashboard, Bildschirmschoner, Musikschoner) und was Antippen macht. Braucht App 3.4.9b1 oder neuer.");
    // Stand je Ort (fehlende Ortswerte = gemeinsame Werte)
    const st = (w) => {
      const tabOn = w === "dash" ? ind.dash !== false : w === "saver" ? sv.who !== false : !!sv.music_who;
      return { tabOn, on: master && tabOn,
        shape: ind[`show_${w}`] || (master ? ind.show : "circle"),
        mode: ind[`mode_${w}`] ?? ind.mode !== false,
        user: ind[`user_${w}`] ?? ind.user !== false,
        always: ind[`always_${w}`] ?? !!ind.always,
        pos: w === "dash" ? ind.pos_dash ?? 2 : w === "saver" ? Math.max(0, SLOTS.indexOf((sv.positions || {}).who || "tr")) : ind.pos_music ?? 2,
        place: ind[`place_${w}`] || (w === "saver" ? "image" : "edge"),
        size: w === "saver" ? (sv.sizes || {}).who || "m" : ind[`size_${w}`] || (w === "music" ? "s" : "m"),
        tap: ind[`tap_${w}`] || ind.tap || "pick" };
    };
    // Anzeigen: erster Ort bei ausgeschaltetem Hauptschalter schaltet nur diesen Ort an; letzter Ort aus = Hauptschalter aus
    const setOn = async (w, v) => {
      if (v && !master) {
        await send({ show: st(w).shape, dash: w === "dash" });
        await saveSv({ who: w === "saver", music_who: w === "music" });
        return;
      }
      if (w === "dash") await set("dash", v); else await saveSv(w === "saver" ? { who: v } : { music_who: v });
      if (!v && PLACES.filter((x) => x !== w).every((x) => !st(x).tabOn)) await set("show", "off");
    };
    // Übernehmen: alles außer dem, was am Ziel nicht geht (Musikschoner-Mitte = Cover)
    const copyTo = async (from, targets) => {
      const s = st(from);
      const iv = {}; const svc = {}; let skip = false;
      for (const w of targets) {
        if (w === "dash") iv.dash = s.on; else if (w === "saver") svc.who = s.on; else svc.music_who = s.on;
        Object.assign(iv, { [`show_${w}`]: s.shape, [`mode_${w}`]: s.mode, [`user_${w}`]: s.user, [`always_${w}`]: s.always,
          [`place_${w}`]: s.place, [`tap_${w}`]: s.tap });
        if (w === "saver") { svc.positions = { ...(sv.positions || {}), who: SLOTS[s.pos] }; svc.sizes = { ...(sv.sizes || {}), who: s.size }; }
        else {
          iv[`size_${w}`] = s.size;
          if (w === "music" && s.pos === 4) skip = true; else iv[`pos_${w}`] = s.pos;
        }
      }
      if (s.on && !master) iv.show = s.shape;
      try {
        await send(iv);
        if (Object.keys(svc).length) await saveSv(svc);
        this._toast(skip ? this._t("Übernommen. Im Musikschoner bleibt die Position, die Mitte gehört dem Cover.") : this._t("Übernommen."));
      } catch (e) { this._toast(this._t("Fehler: {0}", e.message || e), true); }
    };
    const tab = PLACES.includes(this._indTab) ? this._indTab : "dash";
    const rows = [this._el("div", { class: "mtab" }, this._seg(tab, PLACES.map((w) => [w, NAMES[w]]), (x) => { this._indTab = x; this._render(); }))];
    const s = st(tab);
    const circle = s.shape === "circle";
    let setPos, setSize, onHelp, posHelp, status = null;
    if (tab === "dash") {
      setPos = (i) => set("pos_dash", i); setSize = (x) => set("size_dash", x);
      onHelp = this._t("Über dem Dashboard. Die Badge-Leiste weicht dem Kreis aus.");
      posHelp = this._t("Ecke oder Rand des Dashboards. Die Badge-Leiste weicht aus.");
    } else if (tab === "saver") {
      setPos = (i) => saveSv({ positions: { ...(sv.positions || {}), who: SLOTS[i] } });
      setSize = (x) => saveSv({ sizes: { ...(sv.sizes || {}), who: x } });
      onHelp = circle ? this._t("Im Bildschirmschoner, wie Uhr und Wetter ein Feld im Raster.") : this._t("Vorn in der Badge-Leiste des Schoners.");
      posHelp = this._t("Raster 3×3. Gleiche Stelle = untereinander; Inhalte überlappen nie, zu große werden verkleinert.");
    } else {
      setPos = (i) => set("pos_music", i); setSize = (x) => set("size_music", x);
      onHelp = this._t("Ansicht „Wiedergabe läuft“ des Schoners (Bildschirmschoner › Wiedergabe › Große Ansicht).");
      posHelp = this._t("Die Mitte gehört dem Cover. Uhr, Wetter und Live-Badges weichen dem Kreis aus.");
      if (!sv.music_view) status = this._t("Die Ansicht „Wiedergabe läuft“ ist aus.");
    }
    rows.push(jmp(this._row(this._t("Anzeigen"), { help: onHelp, status }, this._toggle(s.on, (v) => setOn(tab, v))), `ind_${tab}`));
    if (s.on) {
      const shows = s.mode === false ? "user" : s.user === false ? "mode" : "both";
      rows.push(this._row(this._t("Zeigen als"), { help: this._t("Kreis: Benutzerbild mit Modus-Ring, Position, Lage und Größe frei wählbar. Badge: steht wie ein Live-Badge vorn in der Badge-Leiste.") },
          this._seg(s.shape, [["circle", this._t("Kreis")], ["badge", this._t("Badge")]], (v) => set(`show_${tab}`, v), true)),
        this._row(this._t("Zeigt"), {},
          this._seg(shows, [["mode", this._t("Modus")], ["user", this._t("Benutzer")], ["both", this._t("Beides")]],
            (v) => send({ [`mode_${tab}`]: v !== "user", [`user_${tab}`]: v !== "mode" }), true)),
        this._row(this._t("Auch ohne Modus und Benutzer"), { help: this._t("Aus: Das Symbol erscheint nur, wenn ein Modus oder ein Benutzer gewählt ist.") },
          this._toggle(!!s.always, (v) => set(`always_${tab}`, v))));
      if (circle) {
        const grid = this._el("span", { class: "igrid" }, SLOTS.map((k, i) => {
          const cover = tab === "music" && i === 4;
          return this._el("button", { type: "button", class: `igc${s.pos === i ? " on" : ""}${cover ? " off" : ""}`, disabled: cover,
            title: cover ? this._t("Cover") : null, "aria-label": String(i + 1), onclick: cover ? null : () => setPos(i) });
        }));
        const placeHelp = tab === "saver"
          ? this._t("Im Bild: als Feld im Raster, die anderen Inhalte rücken zusammen. Auf dem Rand: dicht am Bildschirmrand, das Feld im Raster bleibt frei.")
          : this._t("Auf dem Rand: dicht am Bildschirmrand. Im Bild: etwas weiter innen.");
        rows.push(this._row(this._t("Position"), { help: posHelp }, grid),
          this._row(this._t("Lage"), { help: placeHelp }, this._seg(s.place, [["edge", this._t("Auf dem Rand")], ["image", this._t("Im Bild")]], (v) => set(`place_${tab}`, v), true)),
          this._row(this._t("Größe"), {}, this._seg(s.size, SIZES, setSize, true)));
      } else rows.push(this._row(this._t("Lage"), { status: this._t("Vorn in der Badge-Leiste") }));
      rows.push(this._row(this._t("Antippen"), { help: this._t("Auswahl: Liste der Modi und Benutzer. Durchschalten: jedes Tippen der nächste. Zu einem Benutzer mit mehr Rechten (Einstellungszugang) nur mit PIN.") },
        this._seg(s.tap, [["none", this._t("Nichts")], ["pick", this._t("Auswahl")], ["cycle", this._t("Durchschalten")]], (v) => set(`tap_${tab}`, v), true)));
    }
    const others = PLACES.filter((w) => w !== tab);
    rows.push(this._row(this._t("Übernehmen auf"), { help: this._t("Überträgt Anzeigen, Zeigen als, Zeigt, Auch ohne, Position, Lage, Größe und Antippen dieses Reiters auf andere Orte. Im Musikschoner bleibt die Mitte frei, dort ist das Cover.") }),
      this._el("div", { class: "trybar" }, this._el("div", { class: "btns" },
        others.map((w) => this._el("button", { class: "t", type: "button", onclick: () => copyTo(tab, [w]) }, NAMES[w])),
        this._el("button", { class: "t", type: "button", onclick: () => copyTo(tab, others) }, this._t("Beide")))));
    return this._card(this._t("Am Display"), { help }, ...rows);
  }

  /** ab 3.3.1a1: Zeile im Schoner bzw. in der großen Ansicht – nur Stand, „Ändern“ springt zum Reiter in Benutzer und Modi › Am Display. */
  _whoLink(d, w) {
    const ind = this._modeLoad(d)?.indicator || {};
    const v = d.saver || {};
    // ab 3.3.2a2: Form je Ort (show_<ort>), show = Hauptschalter
    const on = (ind.show || "off") !== "off" && (w === "music" ? !!v.music_who : v.who !== false);
    const show = ind[`show_${w}`] || ind.show;
    const SLOT = { tl: "Oben links", tc: "Oben Mitte", tr: "Oben rechts", ml: "Mitte links", c: "Mitte", mr: "Mitte rechts", bl: "Unten links", bc: "Unten Mitte", br: "Unten rechts" };
    const KEYS = ["tl", "tc", "tr", "ml", "c", "mr", "bl", "bc", "br"];
    const slot = w === "music" ? (KEYS[ind.pos_music ?? 2] || "tr") : ((v.positions || {}).who || "tr");
    const how = show === "badge" ? this._t("Badge") : `${this._t("Kreis")}, ${this._t(SLOT[slot] || "Oben rechts")}`;
    const status = on ? `${this._t("An")} · ${how}` : this._t("Aus");
    return this._ck(this._row(this._t("Modus und Benutzer"), { status, help: this._t("Wo und wie das Symbol erscheint (Dashboard, Bildschirmschoner, Musikschoner), stellst du an einer Stelle ein: Benutzer und Modi › Am Display. „Ändern“ springt dorthin.") },
      this._el("button", { class: "t", type: "button", onclick: () => { this._indTab = w; this._goTo("modes", `ind_${w}`); } }, this._t("Ändern"))), w === "music" ? "music_who" : "who");
  }

  /** ab 3.2.9a7: Fenster eines Modus öffnen. */
  _modeOpen(d, id) {
    this._modeDel = null;
    this._openModal({ title: () => this._modeFind(this._modeData, id)?.name || this._t("Modus"), body: () => this._modeBody(d, id) });
  }

  /** ab 3.2.9a7: Fenster eines Modus – Allgemein, Automatisch einschalten, Anders als Standard (+ hinzufügen), Werkzeuge. */
  _modeBody(d, id) {
    const md = this._modeData;
    const m = this._modeFind(md, id);
    if (!m) return [this._el("div", { class: "muted" }, this._t("Diesen Modus gibt es nicht mehr."))];
    const ws = this._modeWs(d);
    const isP = String(id).startsWith("p_");
    const save = (ch) => ws(isP ? { type: "hapanel/persons/save", person_id: m.id, ...ch } : { type: "hapanel/modes/save", mode_id: m.id, ...ch });
    const out = [];
    if (this._modeErr) out.push(this._el("div", { class: "err" }, this._modeErr));
    // Allgemein
    let icon;
    if (customElements.get("ha-icon-picker")) {
      icon = document.createElement("ha-icon-picker");
      icon.hass = this._hass; icon.value = m.icon || ""; icon.style.width = "var(--ctl)";
      icon.addEventListener("value-changed", (e) => { const v = e.detail?.value; if (v && v !== m.icon) save({ icon: v }); });
    } else icon = this._text(m.icon || "", { placeholder: "mdi:power-sleep" }, (v) => v && save({ icon: v }));
    const chips = this._el("span", { class: "mchips" }, MODE_COLORS.map((c) => this._el("button", { type: "button", class: `mchip${m.color === c ? " on" : ""}`, style: `background:${c}`,
      title: c, "aria-label": c, onclick: () => save({ color: c }) })));
    out.push(this._exp("ModusAllg", this._t("Allgemein"), "mdi:pencil-outline", [
      this._row(this._t("Name"), { help: this._t("So heißt der Modus in der Auswahl, am Display und in der Entität „Modus“") }, this._text(m.name, {}, (name) => name && save({ name }))),
      this._row(this._t("Symbol"), { help: this._t("Erscheint in der Schnellwahl am Display und (Option) im Schoner.") }, icon),
      this._row(this._t("Farbe"), { help: this._t("Farbe der Pille und des Rings um das Modus-Symbol im Schoner") }, chips),
      isP ? this._row(this._t("Person in Home Assistant"), { help: this._t("Bild und Name kommen von dieser Person. Ohne Person: Symbol und Farbe.") },
        this._entityBtn(m.entity || "", { domains: ["person"], label: this._t("Person wählen"), clear: true }, (x) => save({ entity: x || null }))) : null,
      ...(isP ? this._personImgRows(m, save) : [])].filter(Boolean)));
    // Automatisch einschalten (nur Modi)
    const others = (this._data?.displays || []).map((x) => [x.id, this._dname(x)]);
    if (!isP) out.push(this._exp("ModusZeit", this._t("Automatisch einschalten"), "mdi:calendar-clock", [
      this._row(this._t("Zeitplan"), { help: this._t("Zeitplan-Helfer (Einstellungen › Geräte & Dienste › Helfer › Zeitplan): Beginnt ein Block, schaltet der Modus ein; endet er, geht es zurück zu Standard. Von Hand umschalten geht trotzdem, der nächste Block schaltet wieder.") },
        this._entityBtn(m.schedule || "", { domains: ["schedule"], label: this._t("Zeitplan wählen"), clear: true }, (x) => save({ schedule: x || null }))),
      m.schedule ? this._sub(this._row(this._t("Für Displays"), { help: this._t("Displays, die der Zeitplan umschaltet. Keins gewählt = der Zeitplan schaltet nichts.") },
        this._multi(`mode-disp:${m.id}`, m.schedule_displays || [], others, (ids) => save({ schedule_displays: ids })))) : null].filter(Boolean)));
    // Anders als Standard, nach Bereich; ab 3.2.9a17 Gruppen zuklappbar mit Anzahl, Haken = Modus setzt es anders
    const cat = md.catalog || [];
    const G = this._labels.MODE_GROUPS || {};
    const rows = [];
    const og = this._modeOpenG || (this._modeOpenG = {});
    for (const g of Object.keys(G)) {
      const its = cat.filter((it) => it.group === g && this._layerAllows(m, it));
      if (!its.length) continue;
      const on = its.filter((it) => this._modeEff(d, m, it.key) !== undefined).length;
      // ab 3.2.9a18: immer nur ein Abschnitt offen; ohne Wahl der erste mit Abweichungen
      if (!(m.id in og)) og[m.id] = Object.keys(G).find((x) => cat.some((it) => it.group === x && this._layerAllows(m, it) && this._modeEff(d, m, it.key) !== undefined)) || null;
      const open = og[m.id] === g;
      rows.push(this._el("button", { type: "button", class: `mgh${open ? " open" : ""}`, "aria-expanded": String(open), onclick: () => { og[m.id] = open ? null : g; this._render(); } },
        this._el("span", { class: "mgt" }, this._el("b", {}, G[g]), this._el("small", {}, this._t("{0} von {1} anders als Standard", on, its.length))),
        this._el("span", { class: "car" }, open ? "▴" : "▾")));
      if (!open) continue;
      for (const it of its) {
        const has = this._modeEff(d, m, it.key) !== undefined;
        const ck = this._el("input", { type: "checkbox", class: "mck", "aria-label": this._labels.MODE_KEYS[it.key] || it.key });
        ck.checked = has;
        ck.addEventListener("change", () => {
          this._mark(d.id, [`modes.${m.id}`]);
          const v = !has ? (it.domain === "switch" || it.domain === "light" ? !it.standard : (it.standard ?? (it.options || [])[0] ?? null)) : null;
          ws({ type: "hapanel/modes/override", mode_id: m.id, key: it.key, value: v, only_device: d.id });
        });
        if (has) {
          const r = this._modeBuild(() => this._modeItemRow(d, m, it, ws));
          r.prepend(ck);
          rows.push(r);
        } else rows.push(this._el("label", { class: "row mrow0" }, ck, this._el("span", { class: "lbl" }, this._labels.MODE_KEYS[it.key] || it.key)));
      }
    }
    out.push(this._exp("ModusAnders", this._t("Anders als Standard"), "mdi:swap-horizontal", rows));
    out.push(this._el("div", { class: "muted", style: "margin-top:6px" }, this._t("Gilt nur an diesem Display. Auf andere Displays übertragen: Kopieren.")));
    // Werkzeuge
    const del = this._el("button", { class: "t danger", onclick: () => {
      if (this._modeDel === m.id) { this._modeDel = null; this._modeLayer = null; this._closeModal(); ws(isP ? { type: "hapanel/persons/delete", person_id: m.id } : { type: "hapanel/modes/delete", mode_id: m.id }); } else { this._modeDel = m.id; this._render(); } } },
    this._modeDel === m.id ? this._t("Wirklich löschen?") : isP ? this._t("Benutzer löschen") : this._t("Modus löschen"));
    out.push(this._el("div", { class: "trybar" }, this._el("div", { class: "btns" },
      this._el("button", { class: "t", onclick: () => { this._closeModal(); this._modeLayer = m.id; this._render(); } }, this._t("In den Bereichen bearbeiten")),
      this._secBtn([`modes.${m.id}`], this._t("Modus „{0}“", m.name), true), del)));
    return out;
  }

  _modeWs(d) { return (msg) => this._modesWS({ device_id: d.id, ...msg }); }

  /** ab 3.1.5b5: Abweichungen eines Modus an diesem Display (ohne eigene: Vorlage des Modus). */
  _modeOwn(d, m) {
    const pd = m.per_display || {};
    return (Object.prototype.hasOwnProperty.call(pd, d.id) ? pd[d.id] : m.overrides) || {};
  }

  /** Hinweisleiste unter den Pillen, solange ein Modus gewählt ist. */
  _modeBanner(d, m) {
    const st = this._modeData?.states?.[d.id] || { id: "standard" };
    return this._el("div", { class: "modebanner", style: m.color ? `--mc:${m.color}` : null },
      this._el("div", { class: "mbt" }, this._t("Du bearbeitest {0}.", m.name), st.id === m.id ? this._t(" (aktiv)") : "", " ",
        this._el("span", { class: "sec" }, this._t("● = eigener Wert."))),
      this._secBtn([`modes.${m.id}`], this._t("Modus „{0}“", m.name), true),
      this._el("button", { class: "t", onclick: () => { this._modeLayer = null; this._modeDel = null; this._render(); } }, this._t("Fertig")));
  }

  /** Moduszeile statt der normalen Zeile, wenn eine Modus-Ebene gebaut wird und key modusfähig ist; sonst null. */
  _modeHook(d, key) {
    const c = this._modeCtx;
    const it = c && d && c.d.id === d.id ? c.cat.get(key) : null;
    if (!it || !this._layerAllows(c.m, it)) return null;
    c.seen.add(key);
    return this._modeBuild(() => this._modeItemRow(d, c.m, it, c.ws));
  }

  _modeBuild(fn) { this._modeBuilding = (this._modeBuilding || 0) + 1; try { return fn(); } finally { this._modeBuilding -= 1; } }

  /** Inhalt eines Bereichs in der Modus-Ebene: normale Karten; modusfähige Zeilen werden Moduszeilen (Standardwert nur bei Abweichung), die übrigen bleiben unverändert. */
  _modeLayerArea(d, m, area, build) {
    const md = this._modeData;
    const ws = this._modeWs(d);
    const cat = md.catalog || [];
    const ctx = { d, m, ws, cat: new Map(cat.map((it) => [it.key, it])), seen: new Set() };
    this._modeCtx = ctx;
    let left, right;
    try { [left, right] = build(); } finally { this._modeCtx = null; }
    // ab 3.3.0a1: änderbare Einstellung mit eigener Zeile (data-ck), die der Bereich ohne Modus-Haken baut → an Ort und Stelle ersetzen
    const MODE_CK = { voice_speaker_ring_volume: "speaker_ring_volume", live_mode: "mode", saver_view: "view" };
    for (const it of cat) {
      if (it.group !== area || ctx.seen.has(it.key) || !this._layerAllows(m, it)) continue;
      const ck = MODE_CK[it.key] || it.key;
      const row = [...left, ...right].map((el) => el?.querySelector?.(`.row[data-ck="${ck}"]`)).find(Boolean);
      if (!row) continue;
      row.replaceWith(this._modeBuild(() => this._modeItemRow(d, m, it, ws)));
      ctx.seen.add(it.key);
    }
    // ab 3.2.9a18: nichts ausblenden, sondern sperren – was kein Modus ändern kann, bleibt sichtbar, blass und gesperrt
    for (const el of [...left, ...right]) if (el?.querySelectorAll) this._modeLock(el, m);
    // änderbare Einstellungen ohne eigene Zeile im Bereich (z. B. in Fenstern wie Wiedergabe/Termine) hier sammeln
    // ab 3.3.2a1: nur, was die Ebene wirklich anders setzt (sonst landeten z. B. die Dashboard-Seite bei Fotos oder Werte aus Fenstern hier)
    const rest = cat.filter((it) => it.group === area && !ctx.seen.has(it.key) && this._layerAllows(m, it) && this._modeEff(d, m, it.key) !== undefined);
    if (rest.length) left = [...left, this._card(this._t("Weitere Einstellungen"), null,
      ...rest.map((it) => this._modeBuild(() => this._modeItemRow(d, m, it, ws))))];
    const err = this._modeErr ? this._el("div", { class: "err" }, this._modeErr) : null;
    return [[err, ...left], right];
  }

  /**
   * ab 3.3.2a1: Fenster eines Schoner-Inhalts (Uhr, Wiedergabe, Termine) in der Benutzer-/Modus-Ebene – dasselbe Fenster wie
   * im Standard; was die Ebene ändern kann (Uhr-Art, Player, Kalender, To-do-Listen), zeigt ihren Wert, der Rest ist gesperrt.
   */
  _svLayerBody(d, kind) {
    const md = this._modeData;
    const m = md ? this._modeFind(md, this._modeLayer) : null;
    if (!m || !d) return this._svBody(kind);
    const ctx = { d, m, ws: this._modeWs(d), cat: new Map((md.catalog || []).map((it) => [it.key, it])), seen: new Set() };
    const keep = this._modeCtx;
    this._modeCtx = ctx;
    let out;
    try { out = this._svBody(kind).filter((x) => x != null && x !== false); } finally { this._modeCtx = keep; }
    const wrap = this._el("div", {}, ...out);
    this._modeLock(wrap, m);
    return [...wrap.childNodes];
  }

  /**
   * ab 3.3.2a1: Wert einer änderbaren Einstellung in einem Fenster der Ebene (_svLayerBody); null = keine Ebene bzw. nicht änderbar.
   * { val (Ebene, sonst Standard), has (Ebene weicht ab), set (Abweichung setzen, null = wie Standard), mark (Zeile als Moduszeile) }
   */
  _layerVal(d, key, std) {
    const c = this._modeCtx;
    const it = c && d && c.d.id === d.id ? c.cat.get(key) : null;
    if (!it || !this._layerAllows(c.m, it)) return null;
    c.seen.add(key);
    const eff = this._modeEff(d, c.m, key);
    const set = (val) => { this._mark(d.id, [`modes.${c.m.id}`]); return c.ws({ type: "hapanel/modes/override", mode_id: c.m.id, key, value: val, only_device: d.id }); };
    const has = eff !== undefined;
    const mark = (row, ...more) => {
      if (!row?.classList) return row;
      row.classList.add("mrow");
      if (has || more.some((x) => x?.has)) {
        row.classList.add("mode-ov");
        row.append(this._el("button", { class: "modebtn on", title: this._t("Wie Standard"), onclick: () => { set(null); more.forEach((x) => x?.set(null)); } }, "↺"));
      }
      return row;
    };
    return { val: has ? eff : std, has, set, mark };
  }

  /** Anzahl Abweichungen je Bereich (Map Bereich → Zahl; fehlt = Bereich nicht änderbar). */
  _layerCounts(d, m) {
    const out = new Map();
    for (const it of this._modeData?.catalog || []) {
      if (!this._layerAllows(m, it)) continue;
      const n = out.get(it.group) || 0;
      out.set(it.group, n + (this._modeEff(d, m, it.key) !== undefined ? 1 : 0));
    }
    return out;
  }

  /** Modus-Ebene: Zeilen und Knöpfe, die kein Modus ändern kann, sperren (🔒 „gilt in jedem Modus“). */
  _modeLock(root, m) {
    // ab 3.3.2a2 („durch die Sperrung ist das offensichtlich“): kein Text „gilt für alle …“ mehr unter dem Namen,
    // der Grund steht als Tooltip am Schloss
    const why = String(m?.id || "").startsWith("p_") ? this._t("Gilt für alle Benutzer, änderbar im Standard.") : this._t("Gilt in jedem Modus, änderbar im Standard.");
    const inMode = (e) => !!e.closest(".mrow") || !!e.querySelector?.(".mrow");
    for (const r of root.querySelectorAll(".row")) {
      if (inMode(r) || r.classList.contains("mlock")) continue;
      if (!r.querySelector("input, select, button, ha-switch, ha-selector, ha-entity-picker, ha-icon-picker, textarea, .seg, .tg")) continue;
      r.classList.add("mlock");
      r.setAttribute("aria-disabled", "true");
      for (const c of r.querySelectorAll("input, select, button, ha-switch, textarea")) c.disabled = true;
      const lab = r.querySelector(":scope > label");
      // ab 3.3.2a2: Zeile schon gesperrt (z. B. Display getrennt) → kein zweites Schloss, der Grund kommt oben in dessen Tooltip
      const old = lab?.querySelector(".ico.lock");
      if (old) {
        for (const t of this._tips?.values() || []) {
          for (const x of [t, ...t.alt]) if (x.anchor === old && x.content?.nodeType) x.content.prepend(this._el("div", { style: "margin-bottom:6px" }, why));
        }
        continue;
      }
      // ab 3.3.2a1: Schloss im Namen statt hinter dem Bedienelement (rutschte sonst in eine eigene Zeile);
      // ab 3.3.2a2 eigene Tooltip-ID je Schloss (bei einer gemeinsamen ID stand der Tooltip am zuletzt angelegten Schloss)
      const tid = `mlk:${this._tips?.size || 0}:${r.dataset.ck || ""}`;
      const lk = this._icon("mlk", "mdi:lock-outline", "🔒", tid);
      this._tip(lk, why, tid, lk);
      const lt = lab?.querySelector(":scope > .lt");
      if (lt) lt.append(lk); else if (lab) lab.append(lk); else r.append(lk);
    }
    for (const b of root.querySelectorAll(".card-content button.t, .card-content .trybar button, .card-content .pair button")) {
      if (inMode(b) || b.closest(".mlock")) continue;
      b.disabled = true; b.classList.add("mlockb");
    }
  }

  /** Wert, den der Modus für key setzt (eigene Ebene zuerst), undefined = wie Standard. */
  _modeEff(d, m, key) {
    const own = this._modeOwn(d, m);
    return Object.prototype.hasOwnProperty.call(own, key) ? own[key] : undefined;
  }

  /** Zeile einer modusfähigen Einstellung: Bedienelement zeigt den Wert im Modus; ändern = Abweichung an diesem Display, ↺ = wie Standard. */
  _modeItemRow(d, m, it, ws) {
    const eff = this._modeEff(d, m, it.key);
    const has = eff !== undefined;
    const value = has ? eff : it.standard;
    const set = (v) => { this._mark(d.id, [`modes.${m.id}`]); return ws({ type: "hapanel/modes/override", mode_id: m.id, key: it.key, value: v, only_device: d.id }); };
    const ctl = this._modeCtl(it, value, set);
    // ab 3.2.8rc6: Standard ohne eigenen Wert (null) bei Auswahlen mit „none“ = „Nichts“ statt „–“
    let std = this._modeVal(it.key, it.standard);
    const sel = it.standard == null || it.standard === "" ? (ctl?.tagName === "SELECT" ? ctl : ctl?.querySelector?.("select")) : null;
    const first = sel && (it.options || [])[0] === "none" ? [...sel.options].find((o) => o.value === "none") : null;
    if (first?.textContent) std = first.textContent;
    // ab 3.2.8rc7: Standardwert nur, wenn der Modus wirklich abweicht (●), sonst nichts unter dem Namen
    const status = has ? this._t("Standard: {0}", std) : null;
    const btn = has ? this._el("button", { class: "modebtn on", title: this._t("Wie Standard"), onclick: () => set(null) }, "↺") : null;
    const row = this._row(this._labels.MODE_KEYS[it.key] || it.key, { status }, ctl, btn);
    row.classList.add("mrow");
    if (has) row.classList.add("mode-ov");
    if (it.key === "voice_timer_ring_at") this._wide(row);
    return row;
  }

  _entRow(d, key, label, help) {
    if ((d.panel_only || []).includes(key)) return this._setRow(d, key, label, help);
    const st = this._st(d, key);
    if (!st) return null;
    const id = st.entity_id;
    const off = st.state === "unavailable";
    const dom = id.split(".")[0];
    let ctl, status = null;
    if (dom === "switch") ctl = this._toggle(st.state === "on", (on) => this._guard(d, key, on, () => this._svc("switch", on ? "turn_on" : "turn_off", id)), off);
    else if (dom === "select") {
      ctl = this._choose(key, st.state, (st.attributes.options || []).map((o) => [o, this._optionLabel(key, o, st)]), (v) => this._guard(d, key, v, () => this._svc("select", "select_option", id, { option: v })), off);
    } else if (dom === "number") {
      const a = st.attributes;
      ctl = this._num(off ? "" : st.state, { min: a.min, max: a.max, step: a.step, unit: a.unit_of_measurement, disabled: off },
        (x) => this._svc("number", "set_value", id, { value: x }));
    } else if (dom === "button") {
      const danger = key === "reboot" || key === "restart_app";
      const armed = this._armed === id;
      ctl = this._el("button", { class: "t", disabled: off, onclick: () => {
        if (danger && !armed) { this._armed = id; this._render(); setTimeout(() => { if (this._armed === id) { this._armed = null; this._render(); } }, 4000); return; }
        this._armed = null; this._svc("button", "press", id);
      } }, armed ? this._t("Wirklich?") : this._btnLabel(key));
      if (danger) ctl.classList.add("danger");
    } else if (dom === "update") {
      const a = st.attributes;
      status = off ? this._t("nicht verfügbar") : this._t("Installiert: {0}", a.installed_version || "–") + (st.state === "on" ? this._t(" · verfügbar {0}", a.latest_version) : this._t(" · aktuell"));
      // ab 0.56.4: Fortschritt in % (Übertragung bis 90 %), Hinweis X2 langsamer
      const pct = typeof a.update_percentage === "number" ? a.update_percentage : null;
      if (st.state === "on" && d.model === "Pegasus") status += this._t(" · X2 installiert langsamer (2–5 min)");
      ctl = st.state === "on" ? this._el("button", { class: "t", disabled: a.in_progress, onclick: () => this._svc("update", "install", id) },
        a.in_progress ? (pct === null ? this._t("Wartet …") : this._t("Wird installiert … {0} %", pct)) : this._t("Installieren")) : null;
      if (a.in_progress && pct !== null) ctl = this._el("span", { style: "display:flex;align-items:center;gap:8px" },
        this._el("progress", { max: "100", value: String(pct), style: "width:90px" }), ctl);
    } else ctl = this._el("span", { class: "val" }, off ? "–" : this._fmt(st));
    const lock = off && dom !== "update" ? this._offReason(d, key) : this._lock(d, key);
    return this._row(label, { help, status, lock, lockGo: off ? null : this._rule(d, key)?.go }, ctl);
  }

  // Feste Wertelisten dürfen Segment werden; Listen aus Benutzerdaten (Dashboards, Themes) bleiben Auswahlfeld
  _choose(key, value, options, onchange, disabled) {
    if (["theme_mode", "update_channel", "proximity_action", "notification_action"].includes(key)) return this._pick(value, options, onchange, disabled);
    const s = this._select(value, options, onchange); s.disabled = !!disabled; return s;
  }

  // Knopftext = Verb des Ergebnisses (ab 0.64.0, R6)
  _btnLabel(key) {
    return { reset_ignored: this._t("Zurücksetzen"), reboot: this._t("Neu starten"), restart_app: this._t("Neu starten"), android_settings: this._t("Öffnen") }[key] || this._t("Ausführen");
  }

  // HP-042: wer bei „Automatisch“ hell/dunkel umschaltet; ab 0.64.0 Zeilen eingerückt (_sub) mit Segment und Uhrzeitfeldern
  _autoMode(d) {
    const a = d.auto_mode || { source: "sun", dark: "21:00", light: "07:00" };
    const save = async (changes) => { if (await this._call({ type: "hapanel/config/auto_mode", device_id: d.id, changes })) this._render(); };
    const sub2 = (row) => { row.classList.add("sub", "sub2"); return row; };
    const out = [this._sub(this._eyed(this._ck(this._row(this._t("Wechseln nach"), null, this._pick(a.source, this._labels.AUTO_SOURCES, (v) => save({ source: v }))), "source"), d, "auto_mode_source"))];
    // ab 3.2.9: Dunkel ab und Hell ab in einer Zeile („Hell ab“ heißt nur noch die Uhrzeit, die Lux-Werte heißen Minimal bis / Voll ab)
    if (a.source === "times") out.push(sub2(this._ck(this._row(`${this._t("Dunkel ab")} · ${this._t("Hell ab")}`, null,
      this._time(a.dark, (x) => save({ dark: x })), this._el("span", { style: "width:8px" }), this._time(a.light, (x) => save({ light: x }))), "dark", "light")));
    if (a.source === "sun" && !this._hass.states["sun.sun"]) out.push(this._el("div", { class: "warn" }, this._t("sun.sun fehlt (Integration „Sonne“).")));
    return out;
  }

  // HP-091 (ab 0.51.1): Einstellung ohne Entität, Wert aus d.settings, setzen über hapanel/config/setting
  _setRow(d, key, label, help) {
    const v = d.settings?.[key];
    if (!v) return null;
    // ab 0.60.0b6: „Ignorierte zurücksetzen“ nur, wenn für das Dashboard etwas ignoriert ist
    if (key === "reset_ignored" && v.value === 0) return null;
    const off = !v.available;
    const set = (value) => this._call({ type: "hapanel/config/setting", device_id: d.id, key, ...(value === undefined ? {} : { value }) });
    let ctl;
    if (v.domain === "switch" || v.domain === "light") ctl = this._toggle(v.value, (on) => this._guard(d, key, on, () => set(on)), off);
    else if (v.domain === "number") ctl = this._num(v.value, { min: v.min, max: v.max, step: v.step, unit: v.unit, disabled: off }, (x) => set(x));
    else if (v.domain === "select") {
      ctl = this._choose(key, v.value, v.options.map((o) => [o, key === "theme_mode" ? (o === "auto" ? this._t("Auto") : this._labels.MODE_LABEL[o] || o) : key === "update_channel" ? this._labels.CHANNEL_LABEL[o] || o : ["proximity_action", "notification_action"].includes(key) ? this._labels.PROX_LABEL[o] || o : o]), (o) => this._guard(d, key, o, () => set(o)), off);
    }
    else if (v.domain === "button") {
      const danger = key === "reboot" || key === "restart_app";
      const armed = this._armed === key;
      ctl = this._el("button", { class: "t", disabled: off, onclick: () => {
        if (danger && !armed) { this._armed = key; this._render(); setTimeout(() => { if (this._armed === key) { this._armed = null; this._render(); } }, 4000); return; }
        this._armed = null; set();
      } }, armed ? this._t("Wirklich?") : this._btnLabel(key));
      if (danger) ctl.classList.add("danger");
    } else ctl = this._el("span", { class: "val" }, v.value == null ? "–" : String(v.value));
    const lock = off ? this._offReason(d, key) : this._lock(d, key);
    const status = key === "reset_ignored" && typeof v.value === "number" ? `${v.value} ignoriert` : null;
    const row = this._row(label, { help, lock, status, lockGo: off ? null : this._rule(d, key)?.go }, ctl, this._deviceIcon(d, key));
    if (key === "home_on_wake" && v.value && !lock) return this._el("div", {}, row, this._homeView(d));
    // HP-042: nur bei „Automatisch“ die Quelle (Sonnenstand oder Uhrzeit); Hell/Dunkel fest ohne weitere Optionen
    if (key === "theme_mode" && !off && v.value === "auto") return this._el("div", {}, row, ...this._autoMode(d));
    return row;
  }

  // ab 3.0.0rc3: Augen-Symbol an eigene Zeilen (Schoner, Anwesenheit, Akku, Sprache, Automatik) bzw. Segmente hängen
  _eyed(el, d, key) {
    if (el?.dataset && !el.dataset.ek) el.dataset.ek = key;
    const mr = el ? this._modeHook(d, key) : null;
    if (mr?.dataset) mr.dataset.ek = key;
    if (mr) {
      // ab 3.2.8rc6: Moduszeile wie Standard – Hilfe-Symbol, Wiki-Link und „Anhören“ der Standardzeile übernehmen
      const ico = el.querySelector?.(":scope > label .lt > .ico.info");
      const lt = mr.querySelector(":scope > label .lt");
      if (ico && lt && !lt.querySelector(".ico.info")) lt.append(ico);
      for (const w of el.querySelectorAll?.(":scope > label .lt > .ico.wk") || []) if (lt && !lt.querySelector(".ico.wk")) lt.append(w);
      const links = [...(el.querySelectorAll?.(":scope > a.wl, :scope > button.carry") || [])];
      if (links.length) { const ref = mr.querySelector(":scope > .modebtn"); for (const l of links) mr.insertBefore(l, ref); }
      return mr;
    }
    if (!el || !(d.panel_only || []).includes(key)) return el;
    if (el.classList.contains("seg")) { el.style.flex = "1"; return this._el("div", { class: "segrow", style: "display:flex;align-items:center;gap:8px" }, el, this._deviceIcon(d, key)); }
    el.append(this._deviceIcon(d, key));
    return el;
  }

  _eyeFor(d, key) { return (d.panel_only || []).includes(key) ? this._deviceIcon(d, key) : null; }

  // Symbol: Einstellung auch im Gerät (als Entität) zeigen – aus = keine Entität, nicht in Automationen
  _deviceIcon(d, key) {
    const on = (d.on_device || []).includes(key);
    const btn = this._el("button", { class: `eye${on ? " on" : ""}`, title: on ? this._t("Auch im Gerät (Entität vorhanden) – antippen: nur hier") : this._t("Nur hier (keine Entität) – antippen: auch im Gerät zeigen"),
      onclick: () => this._call({ type: "hapanel/config/on_device", device_id: d.id, key, show: !on }) });
    if (customElements.get("ha-icon")) { const i = document.createElement("ha-icon"); i.icon = on ? "mdi:devices" : "mdi:monitor-off"; i.style.setProperty("--mdc-icon-size", "18px"); btn.append(i); }
    else btn.append(on ? "◉" : "○");
    return btn;
  }

  // HP-090: Seite beim Einschalten (Standard: Startseite)
  _homeView(d) {
    const v = d.settings?.home_view?.value || "";
    const views = this._viewsOf(d);
    // Standard (leer) = erste Ansicht; bei nur einer Ansicht keine Auswahl
    const opts = (views || []).filter((x) => !x[2]).map(([p, t]) => [p, t]);
    if (opts.length < 2) return null;
    const cur = v && opts.some(([p]) => p === v) ? v : opts[0][0];
    return this._sub(this._ck(this._row(this._t("Seite"), { help: this._t("Seite, auf die das Display zurückspringt") },
      this._select(cur, opts, (p) => this._call({ type: "hapanel/config/setting", device_id: d.id, key: "home_view", value: p === opts[0][0] ? "" : p }))), "home_view"));
  }

  // ab 3.2.6b1 (HP-157): größere Tippfläche um kleine Elemente (Chips, Badges, Knöpfe in Kacheln, Nav-Leiste)
  _tapLevels() { return [["off", this._t("Aus")], ["normal", this._t("Normal")], ["large", this._t("Groß")]]; }

  _touchSum(d) {
    const t = d.settings?.tap_assist;
    const parts = [this._sum(d, ["touch_sound", this._t("Tippton")])];
    if (t) parts.push(this._t("Tippfläche: {0}", (this._tapLevels().find((o) => o[0] === t.value) || [0, t.value])[1]));
    return parts.filter(Boolean).join(" · ") || null;
  }

  _tapRow(d) {
    const t = d.settings?.tap_assist;
    if (!t) return null;
    return this._ck(this._row(this._t("Tippfläche vergrößern"), {
      help: this._t("Tippt man knapp neben ein kleines Element (Chip, Badge, Knopf in einer Kachel, Nav-Leiste), zählt das trotzdem als Tippen auf das Element statt auf die Karte dahinter. Normal: Tippfläche mindestens 48 dp (bis 12 dp um das Element). Groß: mindestens 64 dp (bis 20 dp). Ein eigener Knopf daneben behält immer sein Tippen. Braucht HA Panel App 3.4.6 oder neuer."),
    }, this._select(String(t.value), this._tapLevels(), (o) => this._call({ type: "hapanel/config/setting", device_id: d.id, key: "tap_assist", value: o }))), "tap_assist");
  }

  // ab 3.2.4 (Int#67/#69): Webinhalte. Die App meldet (Fähigkeiten „webview“), ob die Hardware sie trägt.
  _webSum(d) {
    const f = d.settings?.web_iframe, c = d.settings?.web_cards;
    if (!f) return null;
    const m = { off: this._t("Aus"), local: this._t("Heimnetz"), all: this._t("Alle Adressen") };
    return this._t("iframe: {0}", m[f.value] || f.value) + (c?.value && c.available ? " · " + this._t("Webkarten an") : "");
  }

  _webRows(d) {
    const f = d.settings?.web_iframe, c = d.settings?.web_cards;
    if (!f || !c) return [];
    const set = (key, value) => this._call({ type: "hapanel/config/setting", device_id: d.id, key, value });
    const old = f.reason === "app_old" ? this._t("Braucht HA Panel App 3.4.4 oder neuer.") : null;
    const rows = [this._ck(this._row(this._t("iframe-Karten"), {
      help: this._t("Zeigt die iframe-Karte (Webseite) in einer Webansicht. Heimnetz: nur Home Assistant, /local/… und Adressen im Heimnetz. Alle Adressen: auch Seiten aus dem Internet. Die Webansicht läuft nur, solange die Karte zu sehen ist, und braucht dann etwa 60–120 MB Speicher."),
      lock: old || (!f.available ? this._t("Dieses Display hat keine nutzbare WebView.") : null),
    }, this._select(String(f.value), [["off", this._t("Aus")], ["local", this._t("Heimnetz")], ["all", this._t("Alle Adressen")]], (o) => set("web_iframe", o))), "web_iframe")];
    const reasons = {
      app_old: this._t("Braucht HA Panel App 3.4.4 oder neuer."),
      no_webview: this._t("Dieses Display hat keine nutzbare WebView."),
      webview_old: this._t("WebView {0} ist zu alt (ab {1}).", c.webview ?? "?", c.min_webview ?? 100),
      android_old: this._t("Braucht Android 8 oder neuer."),
      ram: this._t("Zu wenig Arbeitsspeicher: {0} MB (ab {1} MB).", c.ram_mb ?? "?", c.min_ram_mb ?? 1536),
    };
    rows.push(this._ck(this._row(this._t("Nicht unterstützte Karten im Web zeigen"), {
      help: this._t("Karten, die HA Panel nicht nativ kann (custom:…), werden im echten Home-Assistant-Frontend in einer Webansicht gezeigt statt als Platzhalter. Jede solche Karte lädt das ganze HA-Frontend: etwa 150–250 MB Speicher und mehrere Sekunden Ladezeit, höchstens 3 gleichzeitig."),
      lock: c.available ? null : this._webLock(c, reasons),
    }, this._toggle(c.value && c.available, (on) => set("web_cards", on), !c.available)), "web_cards"));
    rows.push(this._el("div", { class: "warn" }, this._t("Achtung: Webkarten kosten sehr viel Leistung und Speicher. Seitenwechsel und Bedienung werden spürbar langsamer, auf schwachen Displays kann die App neu starten. Nur einschalten, wenn eine Karte anders nicht geht.")));
    return rows;
  }

  // ab 3.2.4b3: alle Sperrgründe zeigen – die App meldet nur den ersten (WebView vor RAM), RAM steht aber mit in den Zahlen
  _webLock(c, reasons) {
    const out = [reasons[c.reason] || this._t("Die Hardware dieses Displays reicht dafür nicht.")];
    if (c.reason !== "ram" && c.reason !== "app_old" && c.ram_mb != null && c.min_ram_mb != null && c.ram_mb < c.min_ram_mb) out.push(reasons.ram);
    return out.join(" ");
  }

  // ab 1.4.0b8: Anzahl vorgebauter Seiten (verlinkte Unteransichten werden im Leerlauf vorbereitet und öffnen sofort)
  _prebuild(d) {
    const v = d.settings?.prebuild_pages;
    if (!v) return null;
    const opts = v.options.map((o) => [o, o === "auto" ? this._t("Automatisch") : o]);
    return this._ck(this._row(this._t("Vorgeladene Seiten"), { help: this._t("Unteransichten, die im Leerlauf vorbereitet werden und dann sofort öffnen. Mehr Seiten brauchen mehr Speicher. Automatisch: nach Gerätespeicher 2, 4 oder 6.") },
      this._select(String(v.value), opts, (o) => this._call({ type: "hapanel/config/setting", device_id: d.id, key: "prebuild_pages", value: o }))), "prebuild_pages");
  }

  // Ansichten des Dashboards [Pfad, Titel, Unteransicht]; lädt beim ersten Aufruf nach (null = lädt, [] = keine)
  _viewsOf(d) {
    const views = this._views?.[d.target];
    if (views === undefined && d.target) {
      this._views = this._views || {};
      this._views[d.target] = null;
      // ab 3.1.5b9 (HP-150): automatische Dashboards (Strategie) wie die App über die Integration auflösen
      const resolve = () => this._hass.callWS({ type: "hapanel/dashboard/resolve", url_path: d.target, language: this._language || "" }).then((r) => r.config || {});
      this._hass.callWS({ type: "lovelace/config", url_path: d.target })
        .then((cfg) => (cfg.strategy || (cfg.views || []).some((x) => x.strategy) ? resolve().catch(() => cfg) : cfg), () => resolve())
        .then((cfg) => { this._views[d.target] = (cfg.views || []).map((x, i) => [x.path || String(i), x.title || x.path || this._t("Ansicht {0}", i + 1), x.subview]); this._cardTypes(d.target, cfg); this._render(); })
        .catch(() => { this._views[d.target] = []; this._render(); });
    }
    return this._views?.[d.target];
  }

  // ab 3.1.5b9 (HP-150): Zurück-Knopf je Unterseite – Zeile unter der Vorgabe, Fenster mit den Unterseiten
  /** ab 3.1.5rc4 (HP-152): Uhren im Schoner. */
  _clockStyles() {
    return [["digital", this._t("Digital")], ["analog", this._t("Analog")], ["flip", this._t("Klappuhr")], ["wall", this._t("Wanduhr")], ["word", this._t("Wortuhr")],
      ["m3", this._t("M3-Uhr")], ["clock_weather", this._t("Clock-Weather")], ["bold", this._t("Groß fett mit Farbverlauf")], ["stacked", this._t("Minimal gestapelt")]];
  }

  /** ab 3.1.5rc3 (HP-151): Kurzfassung der Pop-up-Vorgabe für die Kachel. */
  _popupSum(d) {
    const v = d.settings?.popup?.value;
    if (!v) return null;
    const col = v.color === "card" ? this._t("Farbe der Karte") : v.color === "theme" ? this._t("Theme") : v.color;
    return `${v.position === "sheet" ? this._t("Blatt von unten") : this._t("Mittig")} · ${col}`;
  }

  /** ab 3.1.5rc3 (HP-151): Aussehen der Pop-ups wie bei Bubble Card; je Karte abweichend mit hapanel_popup im YAML. */
  _popupRows(d) {
    const p = d.settings?.popup;
    if (!p) return [];
    const v = p.value || {};
    const lock = this._lock(d, "popup");
    const save = (ch) => this._call({ type: "hapanel/config/setting", device_id: d.id, key: "popup", value: JSON.stringify({ ...v, ...ch }) });
    const num = (k, min, max, step, unit) => this._num(v[k], { min, max, step, unit, disabled: !!lock }, (x) => save({ [k]: x }));
    const fixed = typeof v.color === "string" && v.color.startsWith("#");
    const rows = [
      this._ck(this._row(this._t("Position"), { lock }, this._pick(v.position || "center", [["center", this._t("Mittig")], ["sheet", this._t("Blatt von unten")]], (x) => save({ position: x }), !!lock)), "position"),
      this._ck(this._row(this._t("Breite"), { help: this._t("In % der Bildschirmbreite, 0 = automatisch") }, num("width", 0, 100, 5, "%")), "width"),
      this._ck(this._row(this._t("Höhe"), { help: this._t("In % der Bildschirmhöhe, 0 = nach Inhalt") }, num("height", 0, 100, 5, "%")), "height"),
      this._ck(this._row(this._t("Ecken"), null, num("radius", 0, 60, 2, "dp")), "radius"),
      this._ck(this._row(this._t("Deckkraft Pop-up"), null, num("opacity", 20, 100, 5, "%")), "opacity"),
      this._ck(this._row(this._t("Farbe"), { help: this._t("Von der Karte: Farbe der Karte oder der Entität (Licht = Lichtfarbe), mit dem Theme gemischt.") },
        this._pick(fixed ? "fixed" : (v.color || "card"), [["card", this._t("Von der Karte")], ["theme", this._t("Theme")], ["fixed", this._t("Fest")]],
          (x) => save({ color: x === "fixed" ? "#3f51b5" : x }), !!lock),
        fixed ? this._el("input", { type: "color", value: v.color, disabled: !!lock, style: "margin-left:8px", onchange: (ev) => save({ color: ev.target.value }) }) : null), "color"),
      // ab 3.2.9: „Hintergrund“ nur noch beim Schoner – hier Dahinter › Abdunkeln/Unschärfe, Schließen › Bei Tipp daneben/Nach
      this._group(this._t("Dahinter")),
      this._sub(this._ck(this._row(this._t("Abdunkeln"), null, num("dim", 0, 90, 5, "%")), "dim")),
      this._sub(this._ck(this._row(this._t("Unschärfe"), { help: this._t("Ab Android 12; ältere Displays dunkeln nur ab.") }, num("blur", 0, 40, 2, "dp")), "blur")),
      this._group(this._t("Schließen")),
      this._sub(this._ck(this._row(this._t("Bei Tipp daneben"), null, this._toggle(v.close_outside !== false, (on) => save({ close_outside: on }), !!lock)), "close_outside")),
      this._sub(this._ck(this._row(this._t("Nach"), { help: this._t("Nach so vielen Sekunden ohne Berührung, 0 = nie") }, num("auto_close", 0, 3600, 5, "s")), "auto_close")),
      this._el("p", { class: "muted" }, this._t("Je Karte abweichend im YAML der Karte mit hapanel_popup, z. B. position: center und blur: 10.")),
    ];
    return rows;
  }

  _subBackRow(d) {
    if (!d.settings?.sub_back_views || !d.settings?.sub_back) return null;
    const lock = this._lock(d, "sub_back_views");
    const dev = Object.keys(d.settings.sub_back_views.value || {}).filter((k) => k === "~temp" || k.startsWith(`${d.target}/`)).length;
    const row = this._row(this._t("Je Unterseite"), { help: this._t("Für einzelne Unterseiten dieses Dashboards abweichend von der Vorgabe festlegen. Neue Unterseiten folgen der Vorgabe."), lock },
      this._el("span", { class: "muted", style: "margin-right:8px" }, dev ? this._t("{0} abweichend", dev) : this._t("alle wie Vorgabe")),
      this._el("button", { class: "t", onclick: () => this._subBackOpen(d) }, this._t("Bearbeiten")));
    return this._sub(this._cid(row, "settings.sub_back_views"));
  }

  _subBackOpen(d) {
    this._openModal({ title: this._t("Zurück-Knopf je Unterseite"), body: () => this._subBackBody() });
  }

  _subBackBody() {
    const d = this._dev;
    if (!d?.settings?.sub_back_views) return [];
    const def = d.settings.sub_back?.value !== false;
    const map = { ...(d.settings.sub_back_views.value || {}) };
    const views = this._viewsOf(d);
    // ab 3.2.9a9: flaches Fenster wie die übrigen – Abschnitte mit Schaltern statt Haken-Liste
    const out = [];
    const lock = this._lock(d, "sub_back_views");
    if (lock) out.push(this._el("div", { class: "effect" }, lock));
    if (views == null) { out.push(this._el("div", { class: "muted" }, this._t("Wird geladen …"))); return out; }
    const subs = views.filter((x) => x[2]);
    const key = (p) => `${d.target}/${p}`;
    const eff = (k) => (k in map ? map[k] : def);
    const save = (changes) => {
      const next = {};
      // Einträge verschwundener Unterseiten dieses Dashboards fallen weg, andere Dashboards bleiben unberührt
      const alive = new Set(subs.map(([p]) => key(p)));
      for (const [k, v] of Object.entries(map)) if (!k.startsWith(`${d.target}/`) || alive.has(k)) next[k] = v;
      for (const [k, v] of Object.entries(changes)) { if (v === def) delete next[k]; else next[k] = v; }
      this._call({ type: "hapanel/config/setting", device_id: d.id, key: "sub_back_views", value: JSON.stringify(next) });
    };
    const line = (k, label, path) => this._row(label, { status: [path, k in map ? this._t("anders als Vorgabe") : null].filter(Boolean).join(" · ") || null },
      this._toggle(eff(k), (on) => save({ [k]: on }), !!lock));
    out.push(this._exp("subs", this._t("Unterseiten von {0}", d.target), "mdi:file-tree-outline",
      subs.length ? subs.map(([p, t]) => line(key(p), t, p)) : [this._el("div", { class: "muted" }, this._t("Dieses Dashboard hat keine Unterseiten."))]));
    out.push(this._exp("more", this._t("Weitere"), "mdi:dots-horizontal", [line("~temp", this._t("Vorübergehend gezeigte Dashboards"), null)]));
    out.push(this._el("p", { class: "muted" }, this._t("An = runder Zurück-Knopf oben links, wenn die Titelleiste aus ist. Vorgabe: {0}. Neue Unterseiten folgen der Vorgabe.", def ? this._t("an") : this._t("aus"))));
    const all = subs.length && subs.every(([p]) => eff(key(p)));
    const own = subs.some(([p]) => key(p) in map) || "~temp" in map;
    if (subs.length > 1 || own) out.push(this._el("div", { class: "trybar" }, this._el("div", { class: "btns" },
      subs.length > 1 ? this._el("button", { class: "t", disabled: !!lock, onclick: () => save(Object.fromEntries(subs.map(([p]) => [key(p), !all]))) }, all ? this._t("Alle aus") : this._t("Alle ein")) : null,
      own ? this._el("button", { class: "t", disabled: !!lock, onclick: () => save(Object.fromEntries([...subs.map(([p]) => [key(p), def]), ["~temp", def]])) }, this._t("Alle wie Vorgabe")) : null)));
    return out;
  }

  // ab 3.1.5b1: Kartentypen des Dashboards je Entitäts-Domäne (für „Tippen öffnet“ – Karte als Pop-up)
  _cardTypes(target, cfg) {
    const out = {};
    const walk = (o) => {
      if (Array.isArray(o)) { o.forEach(walk); return; }
      if (!o || typeof o !== "object") return;
      if (typeof o.type === "string" && typeof o.entity === "string" && o.entity.includes(".")) {
        const dom = o.entity.split(".")[0];
        (out[dom] = out[dom] || new Set()).add(o.type);
      }
      Object.values(o).forEach(walk);
    };
    walk(cfg);
    this._dashCards = this._dashCards || {};
    this._dashCards[target] = out;
  }

  _fold(key, title, extra) {
    this._open = this._open || new Set();
    const open = this._open.has(key);
    return this._el("div", { class: `fold${open ? " open" : ""}`, onclick: () => { open ? this._open.delete(key) : this._open.add(key); this._render(); } },
      this._el("h3", {}, title), extra ? this._el("span", { class: "muted" }, extra) : null, this._el("span", { class: "chev" }, "▶"));
  }

  // --- System (ab 0.60.0): Fernwartung (adb, Geräteseite, App-Wechsel HP-088) und Gefahrenzone (Deinstallieren, Werkseinstellung) ---
  _system(d) {
    const stargate = d.app === "stargate";
    const act = (action, label, warn) => {
      const key = `app:${d.id}:${action}`;
      const armed = this._armed === key;
      return this._el("button", { class: `t${action === "uninstall" || action === "factory_reset" ? " danger" : ""}`, disabled: this._busy === d.id, onclick: async () => {
        if (!armed) { this._armed = key; this._render(); setTimeout(() => { if (this._armed === key) { this._armed = null; this._render(); } }, 4000); return; }
        this._armed = null; this._busy = d.id; this._msgApp = ""; this._render();
        try {
          const res = await this._hass.callWS({ type: "hapanel/device/app", device_id: d.id, action });
          if (res.removed) { this._data = await this._hass.callWS({ type: "hapanel/config/list" }); this._sel = null; }
          else { const i = this._data.displays.findIndex((x) => x.id === res.id); if (i >= 0) this._data.displays[i] = res; }
        } catch (e) { this._msgApp = this._t("Fehler: {0}", e.message || e); }
        this._busy = null; this._render();
      } }, this._busy === d.id ? this._t("Läuft …") : armed ? (warn || this._t("Wirklich?")) : label);
    };
    // ab 1.4.0: Stargate-Wechsel und Werkseinstellung (Shelly-RPC) nur auf Shelly Wall Displays
    const shelly = d.is_shelly !== false;
    // ab 2.2.3b2: auch NSPanel Pro (eWeLink) und Tablets (Android-Startbildschirm, dann HA Companion)
    const orig = d.original_name || "Shelly Stargate";
    // ab 3.2.9a15 (Menüs neu): Fernwartung = nur adb; Umschalten steht mit Deinstallieren und Werkseinstellungen in „Gerät verlassen“
    const remote = this._card(this._t("Fernwartung"), { sub: stargate ? this._t("Läuft mit {0}", orig) : this._t("Läuft mit HA Panel") });
    const c = remote.content;
    const adb = this._r(d, "adb");
    if (adb) c.append(adb);
    // ab 3.1.8b3: adb-Port je Display (Vorgabe 5555; andere Apps wie Glassworks geben Netz-adb nur auf 5556 frei)
    const ap = d.settings?.adb_port;
    if (ap) c.append(this._ck(this._row(this._t("adb-Port"), { help: this._t("Meist 5555. Nur ändern, wenn eine andere App Netzwerk-adb auf einem anderen Port anbietet (z. B. Glassworks: 5556).") },
      this._num(ap.value, { min: ap.min, max: ap.max, step: 1 }, (v) => this._call({ type: "hapanel/config/setting", device_id: d.id, key: "adb_port", value: v }))), "adb_port"));
    const danger = this._card(this._t("Gerät verlassen"), { help: `${shelly ? this._t("Umschalten wechselt den Startbildschirm. HA Panel bleibt installiert; Shelly- bzw. HA-Panel-Eintrag in HA werden passend aktiviert, übernommene Entitäts-IDs wandern mit.")
      : this._t("Umschalten wechselt den Startbildschirm. HA Panel bleibt installiert und ruht, bis du zurückschaltest.")} ${this._t("Deinstallieren und Werkseinstellungen sind nicht rückgängig zu machen. Zweimal antippen (Sicherheitsabfrage).")}` });
    danger.classList.add("danger");
    const lc = danger.content;
    if (shelly) lc.append(this._row(stargate ? this._t("Zu HA Panel wechseln") : this._t("Zu Shelly Stargate wechseln"),
      { help: stargate ? this._t("HA Panel wieder als Startbildschirm, Shelly-Eintrag wird deaktiviert") : this._t("Shelly-App als Startbildschirm; adb bleibt an, damit HA Panel zurückschalten kann") },
      act(stargate ? "hapanel" : "stargate", this._t("Umschalten"))));
    else lc.append(this._row(stargate ? this._t("Zu HA Panel wechseln") : this._t("Zu {0} wechseln", orig),
      { help: stargate ? this._t("HA Panel wieder als Startbildschirm")
        : d.original === "companion" ? this._t("Android-Startbildschirm wie vor HA Panel, danach startet die HA Companion App (falls installiert); adb bleibt an, damit HA Panel zurückschalten kann")
        : this._t("{0} als Startbildschirm; adb bleibt an, damit HA Panel zurückschalten kann", orig) },
      act(stargate ? "hapanel" : "stargate", this._t("Umschalten"))));
    if (d.shelly) lc.append(this._el("div", { class: "muted" }, this._t("Shelly-Integration: {0}", d.shelly)));
    danger.content.append(
      this._row(this._t("HA Panel deinstallieren"), { help: shelly
        ? this._t("Entfernt die App vom Display und das Display aus HA Panel; Shelly Stargate wird Startbildschirm. Einstellungen (Thermostat, Sprachassistent, Funktionen, Anzeige) bleiben gesichert und kommen beim erneuten Einrichten zurück.")
        : this._t("Entfernt die App vom Display und das Display aus HA Panel; Android nutzt danach wieder seinen eigenen Startbildschirm. Einstellungen bleiben gesichert und kommen beim erneuten Einrichten zurück.") },
        act("uninstall", this._t("Deinstallieren"), this._t("Wirklich deinstallieren?"))));
    if (shelly) danger.content.append(
      this._row(this._t("Werkseinstellungen"), { help: this._t("Deinstalliert HA Panel und setzt das Display über Shelly zurück (WLAN, Einstellungen). Danach neu einrichten.") },
        act("factory_reset", this._t("Zurücksetzen"), this._t("Wirklich zurücksetzen?"))));
    if (this._msgApp) danger.content.append(this._el("div", { class: "err" }, this._msgApp));
    return [remote, danger];
  }

  // --- Funktionen (HP-086) ---
  // ab 3.2.9a14 (Menüs neu): drei flache Karten; jede Funktion zeigt, wofür sie gerade genutzt wird
  _features(d) {
    const io = this._card(this._t("Relais und Eingänge"), { help: this._t("Abgewählte Funktionen verlieren ihre Entitäten; das Display liest und meldet sie nicht mehr.") });
    const sens = this._card(this._t("Sensoren und Kamera"), { help: this._t("Abgewählte Funktionen verlieren ihre Entitäten; das Display liest und meldet sie nicht mehr.") });
    const bt = this._card(this._t("Bluetooth"));
    const btRow = this._r(d, "bt_proxy");
    if (btRow) bt.content.append(btRow); else bt.content.append(this._el("div", { class: "muted" }, this._t("Dieses Display meldet keinen Bluetooth-Proxy.")));
    const music = this._sendspinCard(d);
    if (!d.features.length) {
      io.content.append(this._el("div", { class: "muted" }, this._t("Keine abwählbaren Funktionen gemeldet (Display noch nicht verbunden?).")));
      return [io, null, bt, music];
    }
    const relay = d.thermostat.enabled ? `relay_${(d.thermostat.relay || 0) + 1}` : null;
    const ioF = ["relay_1", "relay_2", "input_1", "buttons"];
    const st = this._hass.states;
    const val = (key) => { const e = d.entities?.[key]; return e && st[e] && !["unavailable", "unknown"].includes(st[e].state) ? this._fmt(st[e]) : null; };
    const keysOf = (src) => (d.keys || []).filter((k) => (src === "input_1" ? k.source === "input_1" : k.source !== "input_1")).length;
    const goKeys = () => this._el("button", { class: "t", onclick: () => this._goTo("gestures", "c:" + this._t("Tasten")) }, this._t("Belegen"));
    const prox = d.settings?.proximity_action?.value;
    const autoLux = d.settings?.auto_brightness?.value;
    const why = (f, on) => {
      if (!on) return this._t("aus");
      switch (f) {
        case "relay_1": case "relay_2": return this._t("frei, in HA als Schalter");
        case "input_1": case "buttons": { const n = keysOf(f); return n ? this._t("{0} belegt", n) : this._t("nicht belegt, meldet nur an HA"); }
        case "lux": return [val("illuminance") && this._t("jetzt {0}", val("illuminance")), autoLux === true ? this._t("steuert die Helligkeit") : autoLux === false ? this._t("Helligkeit fest") : null].filter(Boolean).join(" · ");
        case "proximity": return prox && prox !== "none" ? this._t("weckt das Display") : this._t("weckt nicht, meldet nur an HA");
        case "temperature": return val("temperature") ? this._t("jetzt {0}", val("temperature")) : null;
        case "humidity": return val("humidity") ? this._t("jetzt {0}", val("humidity")) : null;
        case "camera": return this._t("experimentell");
        default: return null;
      }
    };
    for (const f of d.features) {
      const used = f === relay;
      const on = !d.off.includes(f);
      const fh = FEATURE_HELP[f] ? this._t(FEATURE_HELP[f]) : null;
      const nsp = d.model === "NSPanelProGen2" && f.startsWith("relay_") ? ` ${this._t("Beim NSPanel Pro Gen2 schaltet die Integration die Relais nach jedem Start des Panels per adb frei.")}` : "";
      const opts = used ? { help: fh ? fh + nsp : null, status: this._t("schaltet das Thermostat"),
        lock: this._t("Schaltet das Thermostat. Erst das Thermostat ausschalten oder ein anderes Relais wählen."), lockGo: "thermostat" } : { help: fh ? fh + nsp : null, status: why(f, on) };
      const tg = this._toggle(on, (x) => {
        const off = new Set(d.off);
        if (x) off.delete(f); else off.add(f);
        const run = () => this._call({ type: "hapanel/config/features", device_id: d.id, off: [...off] });
        const q = x ? [] : this._askFeature(d, f);
        if (q.length) { this._render(); this._guard(d, f, false, run, q); } else run();
      }, used);
      const row = this._row(this._labels.FEATURE_NAMES[f] || f, opts, ...((f === "input_1" || f === "buttons") && on ? [goKeys(), tg] : [tg]));
      (ioF.includes(f) ? io : sens).content.append(row);
      // ab 3.3.4a1: freies Relais als Kachel in der Lokalen Steuerung der App (Gen2: nur die Integration schaltet per adb)
      if (f.startsWith("relay_") && on && !used && d.model !== "NSPanelProGen2") {
        const hidden = new Set(d.local_hidden || []);
        io.content.append(this._sub(this._row(this._t("In Lokaler Steuerung"),
          this._t("Kachel zum Schalten am Display, auch ohne HA. Name und Symbol kommen vom Schalter in HA."),
          this._toggle(!hidden.has(f), (x) => {
            if (x) hidden.delete(f); else hidden.add(f);
            this._call({ type: "hapanel/config/local", device_id: d.id, hidden: [...hidden] });
          }))));
      }
      // ab 3.1.1b6 (HA-Panel#53): Korrektur des eingebauten Temperatursensors direkt unter seinem Schalter
      if (f === "temperature" && on) { const tr = this._r(d, "temp_offset"); if (tr) sens.content.append(this._sub(tr)); }
    }
    return [d.features.some((f) => ioF.includes(f)) ? io : null, d.features.some((f) => !ioF.includes(f)) ? sens : null, bt, music];
  }

  // ab 3.3.4b1 (App 3.4.12b1): „Bei HA-Ausfall“ je Display, unabhängig vom Thermostat (vorher thermostat.offline_front)
  _offlineLabel(d) {
    return (d.offline || {}).mode === "local" ? this._t("Lokale Steuerung zeigen") : this._t("Dashboard zeigen");
  }

  _offlineCard(d) {
    const o = d.offline || { mode: "dashboard", wake: false };
    const set = (x) => this._call({ type: "hapanel/config/local", device_id: d.id, ...x });
    const c = this._card(this._t("Lokale Steuerung"), { help: this._t("Thermostat, Relais und Timer direkt am Display, auch ohne Home Assistant. Öffnen über die Einstellungen am Display oder eine Geste.") });
    c.content.append(this._row(this._t("Bei HA-Ausfall"), { help: this._t("Ist Home Assistant etwa 2 Minuten nicht erreichbar, öffnet das Display die Lokale Steuerung. Kommt HA zurück, geht es zurück zum Dashboard.") },
      this._seg(o.mode === "local" ? "local" : "dashboard", [["dashboard", this._t("Dashboard zeigen")], ["local", this._t("Lokale Steuerung zeigen")]], (x) => set({ offline_mode: x }), true)));
    if (o.mode === "local") c.content.append(this._sub(this._row(this._t("Bildschirm dafür einschalten"),
      { help: this._t("Aus: die Lokale Steuerung erscheint erst, wenn jemand das Display weckt. An: der Bildschirm geht sofort an, auch nachts.") },
      this._toggle(!!o.wake, (x) => set({ offline_wake: x })))));
    return c;
  }

  // ab 3.3.4b3 (App 3.4.12b3): Kamera-Livebild über WebRTC je Display; Modul von GitHub laden/löschen
  _webrtcLabel(d) {
    const w = d.webrtc || {};
    if (!w.enabled) return this._t("aus");
    const st = w.state || {};
    if (!d.online) return this._t("an");
    return { ready: this._t("Modul geladen ({0} MB)", (st.size_mb || 0).toLocaleString(this._language)), loading: this._t("lädt Modul …"),
      error: this._t("Laden fehlgeschlagen"), missing: this._t("Modul lädt bei Bedarf") }[st.module] || this._t("an");
  }

  _webrtcCard(d) {
    const w = d.webrtc || {};
    const st = w.state || {};
    const card = this._card(this._t("Kamera-Livebild (WebRTC)"), { help: this._t("WebRTC zeigt Kameras im Vollbild fast ohne Verzögerung (HLS: 2–3 s). Dafür lädt das Display einmal ein geprüftes Modul (7–12 MB) von GitHub.") });
    if (!w.supported && !w.enabled) {
      card.content.append(this._el("div", { class: "muted" }, this._t("Braucht App 3.4.12b3 oder neuer.")));
      return card;
    }
    const set = (changes) => this._call({ type: "hapanel/config/webrtc", device_id: d.id, ...changes });
    card.content.append(this._row(this._t("WebRTC"), {
      help: this._t("An: das Display lädt das Modul und bietet WebRTC im Vollbild der Kamera an (Verbindungs-Pille oben links). Aus: nur HLS, das Modul wird gelöscht."),
      status: this._webrtcLabel(d) }, this._toggle(!!w.enabled, (x) => set({ enabled: x }))));
    if (st.module === "error" && st.error) card.content.append(this._sub(this._el("div", { class: "err" }, st.error)));
    if (d.online && (w.enabled || st.module === "ready")) {
      const btn = st.module === "ready"
        ? this._el("button", { class: "t", onclick: () => set({ action: "delete" }) }, this._t("Löschen"))
        : this._el("button", { class: "t", disabled: st.module === "loading", onclick: () => set({ action: "download" }) }, this._t("Jetzt laden"));
      card.content.append(this._sub(this._row(this._t("Modul"), {
        help: this._t("Löschen gibt den Speicher frei; bei eingeschaltetem WebRTC lädt das Display es beim nächsten Gebrauch neu. Wirkt ganz nach dem nächsten App-Neustart."),
        status: st.module === "ready" ? `${(st.size_mb || 0).toLocaleString(this._language)} MB` : null }, btn)));
    }
    return card;
  }

  // ab 3.3.3b2 (App 3.4.11b2): Display als Sendspin-Player für Music Assistant (synchrone Wiedergabe)
  _sendspinCard(d) {
    const ss = d.sendspin || {};
    const st = ss.state || {};
    const card = this._card(this._t("Musik-Player (Sendspin)"));
    if (!ss.supported && !ss.enabled) {
      card.content.append(this._el("div", { class: "muted" }, this._t("Braucht App 3.4.11b2 oder neuer.")));
      return card;
    }
    const set = (changes) => this._call({ type: "hapanel/config/sendspin", device_id: d.id, ...changes });
    const status = !ss.enabled ? this._t("aus") : !d.online ? this._t("Display nicht verbunden") : st.status || this._t("startet …");
    card.content.append(this._row(this._t("Musik-Player"), {
      help: this._t("Das Display erscheint in Music Assistant als Sendspin-Player und spielt synchron mit anderen Sendspin-Playern. Während der Sprachassistent zuhört oder antwortet, ist die Musik stumm."),
      status }, this._toggle(ss.enabled, (x) => set({ enabled: x }))));
    if (!ss.enabled) return card;
    card.content.append(this._sub(this._row(this._t("Ohne Kopplung zulassen"), {
      help: this._t("An: jeder Sendspin-Server im Heimnetz darf das Display nutzen. Aus: einmal in Music Assistant mit dem Kopplungs-Token verbinden.") },
      this._toggle(ss.unpaired, (x) => set({ unpaired: x })))));
    if (!ss.unpaired && st.token) {
      const copy = this._el("button", { class: "t", onclick: () => navigator.clipboard?.writeText(st.token).then(() => { copy.textContent = this._t("Kopiert"); }) }, this._t("Kopieren"));
      card.content.append(this._sub(this._row(this._t("Kopplungs-Token"), {
        help: this._t("In Music Assistant beim Player „Koppeln“ wählen und dieses Token eintragen."),
        status: st.token }, copy)));
    }
    card.content.append(this._sub(this._row(this._t("Server"), {
      help: this._t("Leer = automatisch (Music Assistant im Heimnetz finden). Sonst Adresse, z. B. 192.168.1.5:8927."),
      status: st.server ? this._t("verbunden mit {0}", st.server) : null },
      this._text(ss.server || "", { placeholder: this._t("automatisch") }, (x) => set({ server: x })))));
    return card;
  }

  // --- Thermostat (HP-083) ---
  _thermostat(d) {
    const t = this._draft;
    // ab 3.2.9a13 (Menüs neu): Änderungen gelten sofort (Speichern über _saveBar automatisch); nur die Ersteinrichtung sammelt bis „Speichern“
    const set = (k, v) => { t[k] = v; this._dirty = true; this._render(); };
    const f = (x) => (Math.round(Number(x) * 10) / 10).toLocaleString(this._language);
    const card = this._card(this._t("Thermostat"), { help: this._t("Regelt auf dem Display, auch ohne HA. Einschalten: Relais und Sensor wählen, dann Speichern. Ausschalten gilt sofort.") });
    card.dataset.gen = this._t("Jetzt");
    const c = card.content;
    if (!d.relays && !d.thermostat.enabled) {
      c.append(this._el("div", { class: "muted" }, this._t("Dieses Display hat kein Relais. Das Thermostat braucht ein Relais im Display, das die Heizung schaltet.")));
      return [[card], []];
    }
    this._headToggle(card, !!t.enabled, (on) => { t.enabled = on; if (on) { this._dirty = true; this._render(); } else this._saveThermostat(d); });
    if (!t.enabled) return [[card], []];
    const setup = !d.thermostat.enabled;
    const st = d.thermo_state;
    if (setup) c.append(this._el("div", { class: "guide" }, this._guide(d)));
    else if (st) {
      const act = { heating: this._t("heizt"), idle: this._t("heizt nicht (Soll erreicht)"), off: this._t("aus") }[st.action] || "–";
      const src = { ble: "Bluetooth", ha: "HA", display: this._t("Display") }[st.source] || this._t("kein Messwert");
      c.append(this._el("div", { class: "tbig" }, this._el("b", {}, st.current != null ? `${f(st.current)} °C` : "–"),
        this._el("span", {}, [this._t("Soll {0} °C", st.target != null ? f(st.target) : "–"), act, src].join(" · "))));
    }
    // ab 0.48.0: Hinweise der Sensor-Überwachung (auch unter Einstellungen → Reparaturen)
    const pr = d.thermo_problems || {};
    if (pr.ble_missing) c.append(this._el("div", { class: "warn" },
      this._t("Sensor nicht per Bluetooth erreichbar: seit {0} min kein Messwert von {1}, Wert kommt aus {2}.", pr.ble_missing.minutes, pr.ble_missing.mac, pr.ble_missing.source)));
    if (pr.sensor_area) c.append(this._el("div", { class: "warn" },
      this._t("Sensor liegt im Bereich „{0}“, das Display in „{1}“. Umgezogen? Dann hier einen Sensor aus „{2}“ wählen.", pr.sensor_area.sensor_area, pr.sensor_area.display_area, pr.sensor_area.display_area)));
    if (!setup) {
      const live = !!st;
      const modes = [["schedule", this._t("Zeitplan")], ["comfort", this._t("Komfort")], ["eco", "Eco"], ["sleep", this._t("Nacht")], ["away", this._t("Abwesend")]];
      c.append(this._row(this._t("Betrieb"), { help: this._t("Zeitplan folgt dem Wochenplan. Komfort, Eco, Nacht und Abwesend halten ihre Temperatur, bis wieder Zeitplan gewählt wird (auch ohne HA)."),
        status: st?.preset === "schedule" ? this._thermoNow(t) : null, lock: live ? null : this._t("Das Display hat noch keinen Thermostat-Zustand gemeldet.") },
        this._seg(st?.preset || "schedule", modes, (v) => this._preset(v, [d.id]), true)));
      const on = this._data.displays.filter((x) => x.thermostat?.enabled);
      if (on.length > 1) {
        const sched = on.filter((x) => x.thermo_state?.preset === "schedule").length;
        c.append(this._row(this._t("Alle Displays"), { status: this._t("{0} von {1} nach Zeitplan", sched, on.length) },
          this._el("button", { class: "t", onclick: () => this._away(true, null) }, this._t("Alle abwesend")),
          this._el("button", { class: "t", onclick: () => this._away(false, null) }, this._t("Alle auf Zeitplan"))));
      }
    }
    // Karte „Heizung und Sensor“: Relais mit Schaltschwelle, Sensor mit Korrektur, Ohne HA
    const heat = this._card(this._t("Heizung und Sensor"), { help: this._t("Das Display schaltet das Relais selbst nach dem gewählten Sensor, auch ohne HA.") });
    const h = heat.content;
    if (!d.relays) h.append(this._el("div", { class: "err" }, this._t("Das Display meldet kein Relais.")));
    if (!setup) h.append(this._effect(this._fxThermo(d, t)));
    h.append(this._row(this._t("Relais"), null,
      this._pick(String(t.relay), Array.from({ length: Math.max(d.relays, 1) }, (_, i) => [String(i), this._t("Relais {0}", i + 1)]), (v) => set("relay", Number(v)))));
    h.append(this._ck(this._row(this._t("Schaltschwelle ±"), this._t("Abstand zur Soll-Temperatur, ab dem das Relais schaltet; größer = seltener schalten"),
      this._num(t.hysteresis, { step: 0.1, min: 0.1, max: 2, unit: "°C" }, (x) => set("hysteresis", x))), "thermostat.hysteresis"));
    h.append(...[].concat(this._sensorPicker(d, t.sensor, (v) => set("sensor", v))));
    h.append(this._sub(this._row(this._t("Korrektur"), this._t("Wird zum Messwert des gewählten Sensors addiert, z. B. −0,8 °C, wenn er zu warm misst; gilt am Display auch ohne HA. Für den eingebauten Sensor besser die Temperaturkorrektur unter Hardware › Sensoren nutzen: sie gilt auch für den Sensor in HA. Beide zusammen addieren sich."),
      this._num(t.temp_offset ?? 0, { step: 0.1, min: -10, max: 10, unit: "°C" }, (x) => set("temp_offset", x)))));
    // ab 3.3.4b1: „Bei HA-Ausfall“ ist eine eigene Einstellung (Hardware › Lokale Steuerung), hier nur der Verweis
    h.append(this._row(this._t("Bei HA-Ausfall"), { status: this._offlineLabel(d) },
      this._el("button", { type: "button", class: "t", onclick: () => this._goTo("hardware", "c:" + this._t("Lokale Steuerung")) }, this._t("Ändern"))));
    // Karte „Zeitplan und Temperaturen“: Farbpunkte wie die Balken
    const sched = this._card(this._t("Zeitplan und Temperaturen"), { help: this._t("Voreinstellungen, die der Zeitplan und „Abwesend“ verwenden") });
    const sc = sched.content;
    for (const [k, l] of this._labels.TEMPS) {
      const r = this._row(l, k === "away" ? { status: this._t("nur über Betrieb oder „Alle abwesend“") } : null, this._num(t.presets[k], { step: 0.5, min: t.min_temp, max: t.max_temp, unit: "°C" },
        (x) => { t.presets[k] = x; this._dirty = true; this._render(); }));
      r.querySelector(".lt")?.prepend(this._el("i", { class: "tdot", style: `background:${PRESET_COLOR[k] || "var(--secondary-text-color)"}` }));
      sc.append(r);
    }
    sc.append(this._el("div", { class: "grp" }, this._el("span", {}, this._t("Wochenplan"))));
    sc.append(this._row(this._t("Plan aus"), this._t("HA Panel: Wochenplan hier pflegen. Zeitplan-Helfer: Blöcke eines HA-Zeitplans mit Zusatzdaten „preset: comfort|eco|sleep“ (ohne Angabe: Komfort); hier nur Anzeige."),
      this._seg(t.schedule_source, [["own", "HA Panel"], ["helper", this._t("Zeitplan-Helfer")]], (v) => set("schedule_source", v), true)));
    if (t.schedule_source === "helper") {
      sc.append(this._sub(this._row(this._t("Zeitplan-Helfer"), null,
        this._select(t.helper, [["", this._t("– bitte wählen –")], ...this._data.helpers.map((x) => [x.entity_id, x.name])], (v) => set("helper", v)))));
    } else {
      sc.append(this._schedule(t));
    }
    sc.append(this._row(this._t("Zwischen den Blöcken"), null, this._pick(t.default, this._labels.PRESETS, (v) => set("default", v))));
    // ab 3.1.5b6: Übertragen wie überall über den Kopierknopf je Abschnitt (gespeicherter Stand; Relais, Sensor und Korrektur bleiben am Gerät)
    if (!setup) {
      this._sec(heat, ["thermostat.hysteresis", "thermostat.offline_front"], this._t("Heizung und Sensor"));
      this._sec(sched, ["thermostat.schedule", "thermostat.presets", "thermostat.default"], this._t("Zeitplan und Temperaturen"));
    }
    return [[card, heat], [sched]];
  }

  // ab 3.2.9a13: „jetzt Komfort bis 22:00, dann Nacht“ aus dem eigenen Wochenplan
  _thermoNow(t) {
    if (t.schedule_source !== "own") return this._t("Zeitplan-Helfer");
    const name = (p) => (this._labels.PRESETS.find(([k]) => k === p) || [p, p])[1];
    const now = new Date(), day = ["sun", "mon", "tue", "wed", "thu", "fri", "sat"][now.getDay()];
    const hm = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    const blocks = [...(t.schedule?.[day] || [])].sort((x, y) => (x[0] < y[0] ? -1 : 1));
    const cur = blocks.find(([a, b]) => a <= hm && hm < b);
    if (cur) {
      const next = blocks.find(([a]) => a === cur[1]);
      return this._t("jetzt {0} bis {1}, dann {2}", name(cur[2]), cur[1] === "24:00" ? "0:00" : cur[1], name(next ? next[2] : t.default));
    }
    const next = blocks.find(([a]) => a > hm);
    return next ? this._t("jetzt {0} bis {1}, dann {2}", name(t.default), next[0], name(next[2])) : this._t("jetzt {0}", name(t.default));
  }

  async _preset(preset, ids) {
    try {
      const res = await this._hass.callWS({ type: "hapanel/config/away", away: preset === "away", preset, device_ids: ids });
      if (Object.keys(res.failed || {}).length) this._toast(this._t("Fehler: Display nicht erreicht."), true);
      setTimeout(() => this._reload(), 1500);
    } catch (e) { this._toast(this._t("Fehler: {0}", e.message || e), true); }
  }

  // ab 0.61.0: Kartenmenü im kleinen Overlay
  // --- ab 3.1.5b4: Kopieren je Abschnitt ---
  // Jeder Abschnitt (Karte, Kachel, Unterseite) nennt seine Einstellungen (ids "gruppe.schlüssel"). Der Knopf im Kopf öffnet
  // ein Fenster: in dieser Sitzung Geändertes vorgewählt, der Rest des Abschnitts zuwählbar, Prüfung je Ziel wie im Kartenmenü.
  // tests/test_cards.py prüft, dass jede übertragbare Einstellung (cards.universe) hier in einem Abschnitt steht.
  // Markierte Zeilen sammeln: id → { label, parent }. Treffer über data-cid (genaue id), data-ek (Augen-Schlüssel a_b = a.b), data-ck (Schlüssel ohne Bereich)
  _secScan(groups) {
    const out = new Map();
    const textOf = (el) => {
      const row = el.matches?.(".row") ? el : el.querySelector?.(".row");
      const lt = row?.querySelector(":scope > label .lt") || row?.querySelector(":scope > label");
      return (lt ? [...lt.childNodes].filter((n) => n.nodeType === 3 || (n.nodeType === 1 && !n.classList.contains("ico"))).map((n) => n.textContent).join("") : el.dataset.cl || "").trim();
    };
    for (const [prefix, nodes] of groups) {
      for (const root of nodes.filter(Boolean)) {
        const els = [root, ...root.querySelectorAll("[data-cid], [data-ek], [data-ck]")].filter((e) => e.dataset && (e.dataset.cid || e.dataset.ek || e.dataset.ck));
        for (const el of els) {
          const label = el.dataset.cl || textOf(el);
          if (!label) continue;
          let parent = "";
          for (let p = el.previousElementSibling; p && !parent; p = p.previousElementSibling) if (p.matches?.(".row:not(.sub), .grp")) parent = p.matches(".grp") ? p.textContent.trim() : textOf(p);
          const full = prefix ? `${prefix}: ${label}` : label;
          const keys = [...(el.dataset.cid || "").split(" ").filter(Boolean)];
          if (el.dataset.ek) keys.push(`ek:${el.dataset.ek}`);
          if (el.dataset.ck) keys.push(`ck:${el.dataset.ck}`);
          for (const k2 of (el.dataset.ck2 || "").split(" ").filter(Boolean)) keys.push(`ck:${k2}`);
          const hit = { label: full, parent };
          for (const k of keys) if (!out.has(k)) out.set(k, hit);
        }
      }
    }
    // auf echte ids abbilden: a.b ↔ ek:a_b, ns.key ↔ ck:key (erst beim Vergleich mit den ids der Karte)
    return { size: out.size, has: (id) => !!this._secHit(out, id), get: (id) => this._secHit(out, id) };
  }

  _secHit(out, id) { return out.get(id) || out.get(`ek:${id.replace(".", "_")}`) || out.get(`ck:${id.slice(id.indexOf(".") + 1)}`); }

  _secBtn(ids, title, inMode = false, labels = null, card = null) {
    if (!ids?.length || !this._dev || (!inMode && this._modeLayerOf(this._dev)) || this._others(this._dev).length === 0) return null;
    const label = this._t("Auf andere Displays übertragen");
    const icon = customElements.get("ha-icon") ? this._el("ha-icon", { icon: "mdi:content-copy" }) : "⧉";
    return this._el("button", { class: "kmenu kcopy", type: "button", title: label, "aria-label": label,
      onclick: (ev) => {
        ev.stopPropagation();
        const pick = card?._secPick ? card._secPick() : { ids, labels };
        if (!pick.ids.length) { this._toast(this._t("In dieser Karte ist gerade nichts zu übertragen.")); return; }
        this._secOpen(pick.ids, title, pick.labels);
      } }, icon);
  }

  _sec(card, ids, title, extra = []) {
    if (!card) return card;
    // ab 3.2.9a5: nur übertragen, was in der Karte (bzw. in ihren Fenstern, extra = [[Präfix, Knoten]] oder Funktion) zu sehen ist,
    // beschriftet wie dort. Erst beim Antippen ermittelt: dann ist die Karte fertig aufgebaut.
    card._allIds = ids; card._secTitle = title;
    card._secPick = () => this._secPick(card, ids, typeof extra === "function" ? extra() : extra);
    const btn = this._secBtn(ids, title, false, null, card);
    const head = card.querySelector(":scope > .card-header");
    if (!btn || !head) return card;
    head.classList.add("head-sw");
    // ab 3.3.0a5: Kopieren direkt hinter der Überschrift, rechts (nach dem Abstand) die Hilfe
    const t = head.querySelector(":scope > .ctt") || head.firstChild;
    if (t) t.after(btn); else head.prepend(btn);
    if (!head.querySelector(":scope > span[style]")) btn.after(this._el("span", { style: "flex:1" }));
    return card;
  }

  _secPick(card, ids, extra) {
    const found = this._secScan([["", [card]], ...extra]);
    // Karte ohne sichtbare Zeilen (z. B. Gerät offline): nichts zu übertragen; Karten ganz ohne Markierungen behalten alle ids
    if (!found.size && card.querySelector(".row")) return { ids, labels: null };
    let keep = ids.filter((i) => found.has(i) || i.endsWith(".*"));
    // mehrere Schlüssel in einer Zeile (z. B. Lage und Größe): ein Eintrag, der alle mitnimmt
    const alias = new Map(), seen = new Map();
    keep = keep.filter((i) => { const v = found.get(i); if (!v) return true; const o = seen.get(v); if (o) { alias.set(o, [...(alias.get(o) || []), i]); return false; } seen.set(v, i); return true; });
    const lab = new Map(keep.filter((i) => found.has(i)).map((i) => [i, found.get(i)]));
    const cnt = new Map(); for (const v of lab.values()) cnt.set(v.label, (cnt.get(v.label) || 0) + 1);
    const labels = new Map([...lab].map(([i, v]) => [i, cnt.get(v.label) > 1 && v.parent ? `${v.parent}: ${v.label}` : v.label]));
    labels.alias = alias;
    return { ids: keep, labels };
  }

  _mark(devId, ids) {
    if (!devId || !ids?.length) return;
    const s = (this._sess || (this._sess = {}))[devId] || (this._sess[devId] = new Set());
    ids.forEach((i) => s.add(i));
  }

  // gewählte Einträge samt der Schlüssel, die in derselben Zeile stehen
  _secOnly(s) { return [...s.sel].flatMap((i) => [i, ...(s.alias?.get(i) || [])]); }

  _secOpen(ids, title, labels = null) {
    const d = this._dev;
    if (!d) return;
    const ok = new Set(this._data?.copy_ids || []);
    const list = [...new Set(ids)].filter((i) => ok.has(i));
    const changed = this._sess?.[d.id] || new Set();
    this._secSt = { dev: d.id, ids: list, title, labels, alias: labels?.alias || new Map(), sel: new Set(list.filter((i) => changed.has(i))), tg: new Set(), prev: {}, excl: {}, res: null, busy: false };
    this._openModal({ title: this._t("{0} übertragen", title), body: () => this._secBody() });
  }

  _secBody() {
    // ab 3.1.5b6: erst was (eine Liste; in dieser Sitzung Geändertes vorn, markiert, vorgewählt), dann wohin (Chips), dann Prüfung
    const d = this._dev, s = this._secSt;
    if (!d || !s || s.dev !== d.id) return [];
    const changed = this._sess?.[d.id] || new Set();
    const others = this._others(d);
    const out = [];
    if (s.res) out.push(this._el("div", { class: `effect${s.res.err ? " bad" : ""}` }, s.res.text,
      s.res.undo && this._undoLeft(s.res.undo) ? this._el("button", { class: "t", style: "margin-left:8px", onclick: () => this._secUndo(d, s.res.undo) }, this._t("Rückgängig")) : null));
    const reprev = () => { s.prev = {}; s.excl = {}; this._secPreview(); };
    if (this._dirty && s.ids.some((i) => i.startsWith("thermostat."))) out.push(this._el("div", { class: "warn" }, this._t("Übertragen wird der gespeicherte Stand. Erst speichern, dann übertragen.")));
    // ab 3.2.9a5: Namen „Fenster: Einstellung“ unter einer Überschrift je Fenster zusammenfassen
    const lbl = (id) => s.labels?.get(id) || this._idLabel(id);
    const grpOf = (id) => { const l = s.labels?.get(id); const k = l ? l.indexOf(": ") : -1; return k > 0 ? l.slice(0, k) : ""; };
    const byGrp = (list) => { const first = new Map(); list.forEach((i, n) => { const g = grpOf(i); if (!first.has(g)) first.set(g, n); }); return [...list].sort((a, b) => first.get(grpOf(a)) - first.get(grpOf(b))); };
    const ordered = [...byGrp(s.ids.filter((i) => changed.has(i))), ...byGrp(s.ids.filter((i) => !changed.has(i)))];
    const checks = [];
    let lastG = "";
    for (const id of ordered) {
      const g = grpOf(id);
      if (g && g !== lastG) checks.push(this._el("div", { class: "secgrp" }, g));
      lastG = g;
      checks.push(this._el("label", {}, this._el("input", { type: "checkbox", checked: s.sel.has(id), onchange: (ev) => {
        ev.target.checked ? s.sel.add(id) : s.sel.delete(id); reprev();
      } }), g ? lbl(id).slice(g.length + 2) : lbl(id), changed.has(id) ? this._el("span", { class: "tag" }, this._t("geändert")) : null));
    }
    const all = ordered.length && ordered.every((i) => s.sel.has(i));
    out.push(this._el("div", { class: "seclbl" }, this._t("Einstellungen"), this._el("span", { style: "flex:1" }),
      changed.size && ordered.some((i) => changed.has(i)) ? this._el("button", { type: "button", class: "lnk", onclick: () => { s.sel = new Set(ordered.filter((i) => changed.has(i))); reprev(); } }, this._t("Nur geänderte")) : null,
      this._el("button", { type: "button", class: "lnk", onclick: () => { s.sel = all ? new Set() : new Set(ordered); reprev(); } }, all ? this._t("Keine") : this._t("Alle"))),
      this._el("div", { class: "checks seclist" }, ...checks));
    out.push(this._el("div", { class: "seclbl" }, this._t("Auf diese Displays")),
      this._el("div", { class: "chips" }, ...others.map((o) => this._el("button", { type: "button", class: `chip${s.tg.has(o.id) ? " on" : ""}`, "aria-pressed": String(s.tg.has(o.id)),
        onclick: () => { s.tg.has(o.id) ? s.tg.delete(o.id) : s.tg.add(o.id); this._secPreview(); } },
        this._dname(o), o.online ? null : this._el("span", { class: "muted" }, " · " + this._t("getrennt"))))));
    if (s.tg.size && s.sel.size) out.push(this._el("div", { class: "seclbl" }, this._t("Prüfung")),
      ...others.filter((o) => s.tg.has(o.id)).map((o) => this._el("div", { class: "secfind" }, this._el("b", {}, this._dname(o)), this._findings(o.id, { prev: s.prev, excl: s.excl }))));
    const n = s.tg.size;
    out.push(this._el("div", { class: "secfoot" }, this._el("button", { class: "t", disabled: !n || !s.sel.size || s.busy, onclick: () => this._secCopy(d) },
      n ? this._t("Auf {0} Displays übertragen", n) : this._t("Übernehmen")),
      !s.sel.size ? this._el("span", { class: "muted" }, this._t("Wähle mindestens eine Einstellung.")) : !n ? this._el("span", { class: "muted" }, this._t("Wähle mindestens ein Display.")) : null));
    return out;
  }

  async _secPreview() {
    const s = this._secSt, d = this._dev;
    this._render();
    if (!s || !d || !s.sel.size) return;
    const targets = [...s.tg].filter((id) => !s.prev[id]);
    if (!targets.length) return;
    const sel = [...s.sel];
    try {
      const res = await this._hass.callWS({ type: "hapanel/config/card", device_id: d.id, action: "preview", only: this._secOnly(s), targets });
      if (this._secSt !== s || sel.join() !== [...s.sel].join()) return;  // inzwischen anders gewählt
      Object.assign(s.prev, res.preview);
    } catch (e) { s.res = { err: true, text: this._t("Fehler: {0}", e.message || e) }; }
    this._render();
  }

  async _secCopy(d) {
    const s = this._secSt;
    if (!s) return;
    const targets = [...s.tg];
    const w = this._wait(this._t("Wird übernommen …"));
    s.busy = true;
    try {
      const exclude = Object.fromEntries(targets.map((t) => [t, [...(s.excl[t] || [])]]));
      const res = await this._hass.callWS({ type: "hapanel/config/card", device_id: d.id, action: "copy", only: this._secOnly(s), targets, exclude });
      this._data = await this._hass.callWS({ type: "hapanel/config/list" });
      if ([...s.sel].some((i) => i.startsWith("modes."))) await this._modesWS({ type: "hapanel/modes/get", device_id: d.id });
      const nameOf = (id) => { const x = this._data.displays.find((y) => y.id === id); return x ? this._dname(x) : id; };
      const skipped = Object.entries(res.skipped || {}).map(([id, keys]) => `${nameOf(id)}: ${keys.map((k) => this._labels.LABEL[k] || k).join(", ")}`);
      const excluded = Object.entries(res.excluded || {}).map(([id, list]) => `${nameOf(id)}: ${list.map((f) => this._idLabel(f.id)).join(", ")}`);
      s.res = { undo: { targets, until: Date.now() + 600000 }, text: this._t("Übernommen auf {0}.", targets.map(nameOf).join(", "))
        + (excluded.length ? " " + this._t("Ausgelassen: {0}.", excluded.join("; ")) : "") + (skipped.length ? " " + this._t("Übersprungen: {0}.", skipped.join("; ")) : "") };
      s.tg = new Set(); s.prev = {}; s.excl = {};
      w.ok(null);
    } catch (e) { s.res = { err: true, text: this._t("Fehler: {0}", e.message || e) }; w.fail(e.message || e); }
    s.busy = false;
    this._render();
  }

  async _secUndo(d, u) {
    const s = this._secSt;
    await this._undo(d, u);
    if (s) s.res = { text: this._t("Rückgängig gemacht.") };
    this._render();
  }

  // ab 3.1.5b6: Zurücksetzen einmal im Seitenkopf; das Fenster listet die Karten der Seite zum Auswählen
  _resetOpen(titles) {
    this._cardRes = null;
    this._rst = { titles, sel: new Set() };
    this._armed = null;
    this._openModal({ title: this._t("Auf Standard zurücksetzen"), body: () => this._resetBody() });
  }

  _resetBody() {
    const d = this._dev, st = this._rst;
    if (!d || !st) return [];
    const out = [];
    if (this._cardRes) out.push(this._el("div", { class: `effect${this._cardRes.err ? " bad" : ""}` }, this._cardRes.text,
      this._cardRes.undo && this._undoLeft(this._cardRes.undo) ? this._el("button", { class: "t", style: "margin-left:8px", onclick: () => this._undo(d, this._cardRes.undo) }, this._t("Rückgängig")) : null));
    const all = st.titles.every((t) => st.sel.has(t));
    out.push(this._el("p", { class: "muted" }, this._t("Die gewählten Karten auf {0} wieder auf die Werte einer neuen Einrichtung.", this._dname(d))),
      this._el("div", { class: "seclbl" }, this._t("Karten"), this._el("span", { style: "flex:1" }),
        this._el("button", { type: "button", class: "lnk", onclick: () => { st.sel = all ? new Set() : new Set(st.titles); this._armed = null; this._render(); } }, all ? this._t("Keine") : this._t("Alle"))),
      this._el("div", { class: "checks seclist" }, ...st.titles.map((t) => this._el("label", {}, this._el("input", { type: "checkbox", checked: st.sel.has(t),
        onchange: (ev) => { ev.target.checked ? st.sel.add(t) : st.sel.delete(t); this._armed = null; this._render(); } }), t))));
    const armed = this._armed === "reset";
    out.push(this._el("div", { class: "secfoot" }, this._el("button", { class: "t", disabled: !st.sel.size || this._cardBusy, onclick: () => {
      if (!armed) { this._armed = "reset"; this._render(); setTimeout(() => { if (this._armed === "reset") { this._armed = null; this._render(); } }, 4000); return; }
      this._armed = null; this._resetDo(d, [...st.sel]);
    } }, armed ? this._t("Wirklich zurücksetzen?") : this._t("Zurücksetzen")),
      !st.sel.size ? this._el("span", { class: "muted" }, this._t("Wähle mindestens eine Karte.")) : null));
    return out;
  }

  async _resetDo(d, titles) {
    const w = this._wait(this._t("Wird zurückgesetzt …"));
    this._cardBusy = true;
    try {
      const card = [...new Set(titles.flatMap((t) => [].concat(this._labels.CARD_MENU[t])))];
      const res = await this._hass.callWS({ type: "hapanel/config/card", device_id: d.id, card, action: "reset", targets: [] });
      const i = this._data.displays.findIndex((x) => x.id === res.id); if (i >= 0) this._data.displays[i] = res;
      const skipped = Object.values(res.skipped || {}).flat().map((k) => this._labels.LABEL[k] || k);
      this._cardRes = { undo: { targets: [d.id], until: Date.now() + 600000 }, text: this._t("Zurückgesetzt.")
        + (skipped.length ? " " + this._t("Übersprungen (nicht vorhanden oder nicht verfügbar): {0}.", skipped.join(", ")) : "") };
      this._rst.sel = new Set();
      w.ok(null);
    } catch (e) {
      w.fail(e.message || e);
      this._cardRes = { err: true, text: this._t("Fehler: {0}", e.message || e) };
    }
    this._cardBusy = false;
    this._render();
  }

  // Ergebnis der Prüfung für ein Ziel: Sperren/Übersprungenes als Text, Hinweise mit Haken „übernehmen“
  _findings(target, st = { prev: this._cardPrev, excl: this._cardExcl }) {
    const list = st.prev?.[target];
    if (!list) return this._el("div", { class: "muted find" }, this._t("Wird geprüft …"));
    if (!list.length) return this._el("div", { class: "muted find" }, this._t("Passt, alles wird übernommen."));
    const ex = st.excl[target] || (st.excl[target] = new Set(list.filter((f) => f.level === "hint" && f.exclude).map((f) => f.id)));
    return this._el("div", { class: "find" }, ...list.map((f) => {
      const text = `${this._idLabel(f.id)}: ${this._reason(f)}`;
      if (f.level === "hint" && !f.id.endsWith(".*"))
        return this._el("label", {}, this._el("input", { type: "checkbox", checked: !ex.has(f.id),
          onchange: (ev) => { ev.target.checked ? ex.delete(f.id) : ex.add(f.id); this._render(); } }), text);
      return this._el("div", { class: f.level === "block" ? "bad" : "muted" }, (f.level === "block" ? "✕ " : f.level === "skip" ? "– " : "ⓘ ") + text);
    }));
  }

  _idLabel(id) {
    const k = id.split(".")[1];
    if (id.startsWith("modes.")) {  // ab 3.1.5b5: Modus je Display
      const m = (this._modeData?.modes || []).find((x) => x.id === k);
      return `${this._t("Modus")}: ${m ? m.name : k}`;
    }
    const t = (x) => this._t(x), c = (a, b) => `${this._t(a)}: ${this._t(b)}`;
    // ab 3.1.5b4: alle übertragbaren Einstellungen (Bezeichnungen wie an ihren Zeilen; Teile mit „: “ verbunden)
    const own = {
      "auto_mode.source": t("Wechseln nach"), "auto_mode.dark": t("Dunkel ab"), "auto_mode.light": t("Hell ab"),
      "badges.enabled": t("Live-Aktivitäten"), "badges.mode": t("Zeigen als"), "badges.views": t("Auf Seiten"), "badges.row": t("Eigene Leiste"),
      "badges.pos": t("Einsortieren"), "badges.saver": t("Im Bildschirmschoner"), "badges.saver_tap": t("Tippen im Schoner"), "badges.saver_mode": t("Modus-Symbol"), "badges.saver_line": c("Im Bildschirmschoner", "Einzeilig"),
      "badges.badge_tap": t("Tippen auf ein Badge"), "badges.music_tap": t("Tippen auf Wiedergabe"), "badges.music_card": c("Tippen auf Wiedergabe", "Karte"),
      "badges.music_path": c("Tippen auf Wiedergabe", "Seite"), "badges.weather_tap": t("Tippen auf Wetter"), "badges.weather_card": c("Tippen auf Wetter", "Karte"),
      "badges.weather_path": c("Tippen auf Wetter", "Seite"), "badges.timer_tap": t("Tippen auf den Timer"), "badges.timer_card": c("Tippen auf den Timer", "Karte"),
      "badges.timer_path": c("Tippen auf den Timer", "Seite"),
      "thermostat.schedule": t("Zeitplan"), "thermostat.presets": t("Temperaturen"), "thermostat.default": t("Außerhalb der Zeitplan-Blöcke"),
      "thermostat.hysteresis": t("Schaltschwelle ±"), "thermostat.offline_front": t("Bei HA-Ausfall Lokale Steuerung zeigen"), "thermostat.*": t("Thermostat"),
      "battery.enabled": t("Akkuautomatik"), "battery.start": t("Laden ein bei"), "battery.stop": t("Laden aus bei"), "battery.method": t("Laden steuern über"),
      "battery.switch": t("Steckdose"), "battery.offline_on": t("Bei Trennung einschalten"), "battery.offline_min": c("Bei Trennung einschalten", "Nach"),
      "gestures.list": t("Gesten"), "gestures.keys": t("Tasten"),
      "presence.enabled": t("Anwesenheit"), "presence.target": c("Anwesenheit", "Melder"), "presence.delay": t("Abwesend nach"), "presence.absent": t("Bei Abwesenheit"),
      "presence.present": t("Solange jemand da ist"), "presence.live": t("Nur zeigen, wenn jemand da ist"), "presence.*": t("Anwesenheit"),
      "saver.after": t("Zeit bis Schoner"), "saver.content": t("Inhalt"), "saver.view": t("Ansicht im Schoner"), "saver.tap_through": t("Erstes Tippen schaltet"), "saver.page_weather": t("Wetter an der Scheibe"), "saver.clock": c("Uhr", "Art"), "saver.seconds": t("Sekunden"),
      "saver.date": t("Datum"), "saver.time_format": t("Zeitformat"), "saver.face_style": t("Zifferblatt"), "saver.ticks": t("Markierungen"), "saver.border": t("Rand"),
      "saver.seconds_motion": t("Sekundenzeiger"), "saver.clock_backdrop": c("Uhr", "Hintergrund"), "saver.clock_font": c("Uhr", "Schrift"), "saver.clock_color": c("Uhr", "Farbe"), "saver.clock_date": t("Datum in der Uhr"),
      "saver.weather": t("Wetter"), "saver.station_temperature": c("Wetterstation", "Temperatur"), "saver.station_humidity": c("Wetterstation", "Luftfeuchte"),
      "saver.station_rain": c("Wetterstation", "Regen"), "saver.entities": t("Info-Entitäten"), "saver.entity_content": c("Info-Entitäten", "Inhalt"),
      "saver.entity_multiline": t("Mehrzeilig"), "saver.entity_names": t("Namen der Info-Entitäten"),
      "saver.agenda_calendars": c("Termine & To-dos", "Kalender"), "saver.agenda_todos": c("Termine & To-dos", "To-do-Listen"),
      "saver.agenda_before": c("Termine & To-dos", "Vorher anzeigen"), "saver.agenda_after": c("Termine & To-dos", "Nachher anzeigen"),
      "saver.agenda_until": c("Termine & To-dos", "Anzeigen bis"), "saver.agenda_todo_without_due": c("Termine & To-dos", "To-dos ohne Datum"),
      "saver.agenda_keep_overdue": c("Termine & To-dos", "Überfällige behalten"), "saver.agenda_max": c("Termine & To-dos", "Höchstens"),
      "saver.agenda_days_ahead": c("Termine & To-dos", "Tage voraus"), "saver.agenda_style": c("Termine & To-dos", "Aussehen"), "saver.agenda_tap": c("Termine & To-dos", "Beim Antippen"), "saver.agenda_sources": c("Termine & To-dos", "Je Kalender / Liste"), "saver.media": t("Medien"), "saver.media_content": c("Wiedergabe", "Inhalt"),
      "saver.media_cover": t("Cover anzeigen"), "saver.music_view": t("Große Ansicht"), "saver.music_auto": c("Große Ansicht", "Bei Wiedergabe automatisch einschalten"), "saver.music_entities": c("Große Ansicht", "Auslösen durch"), "saver.music_bg": c("Große Ansicht", "Hintergrund"), "saver.music_glass": c("Große Ansicht", "Glas abdunkeln"), "saver.music_photo_tint": c("Große Ansicht", "Cover-Verlauf"), "saver.music_no_cover_photo": c("Große Ansicht", "Ohne Cover: Schoner-Foto"), "saver.music_apps": c("Große Ansicht", "Nur bei Apps"), "saver.music_clock_pos": c("Große Ansicht", "Position Uhr"), "saver.music_weather_pos": c("Große Ansicht", "Position Wetter"), "saver.gestures": t("Gesten im Schoner"),
      "saver.dim": t("Helligkeit im Schoner"), "saver.burn_shift": t("Einbrennschutz"), "saver.music_badges_pos": c("Große Ansicht", "Position Live-Badges"), "saver.music_source": c("Große Ansicht", "Radio, Playlist, Album"), "saver.music_source_style": c("Radio, Playlist, Album", "Anzeigen als"), "saver.music_source_pos": c("Radio, Playlist, Album", "Position am Cover"), "saver.music_source_edge": c("Radio, Playlist, Album", "Auf dem Rand"), "saver.positions": t("Anordnung"), "saver.sizes": c("Anordnung", "Größe"),
      "saver.photo_source": c("Fotos", "Quelle"), "saver.photos": c("Fotos", "Ordner"), "saver.photo_entities": t("Foto-Entitäten"), "saver.entity_layout": c("Bildentitäten", "Anzeige"),
      "saver.entity_refresh": t("Bild aktualisieren"), "saver.photo_fit": t("Bildausschnitt"), "saver.weather_source": t("Fotoquelle"), "saver.photo_motifs": c("Wetter", "Motiv"), "saver.photo_season": t("Jahreszeit und Region"),
      "saver.motif_topics": t("Motiv"), "saver.ambient_topics": c("Ambient", "Themen"), "saver.ambient_kind": c("Ambient", "Inhalt"), "saver.ambient_weather": c("Ambient", "Dem Wetter folgen"), "saver.ambient_quality": c("Ambient", "Videoqualität"), "saver.change_timer": t("Nach Zeit"), "saver.photo_interval": t("Wechsel nach"), "saver.change_phase": t("Bei Tageszeitwechsel"),
      "saver.change_weather": t("Bei Wetterwechsel"), "saver.photo_transition": t("Übergang"), "saver.transition_ms": t("Übergangsdauer"), "saver.backdrop": t("Hinter Uhr und Texten"),
      "saver.backdrop_opacity": t("Deckkraft"), "saver.weather_fx": t("Bewegtes Wetter"), "saver.*": t("Bildschirmschoner"),
      "voice.enabled": t("Sprachassistent"), "voice.wake_word": t("Aktivwort"), "voice.wake_word_2": t("Zweites Aktivwort"), "voice.sensitivity": t("Empfindlichkeit"),
      "voice.sound": t("Ton beim Aktivwort"), "voice.tone": t("Ton"), "voice.tone_volume": t("Lautstärke"), "voice.think_tone": t("Ton nach dem Sprechen"), "voice.think_tone_volume": c("Ton nach dem Sprechen", "Lautstärke"), "voice.visual": t("Optischer Hinweis"), "voice.timer_mirror": t("Timer anderer Displays zeigen"), "voice.timer_mirror_presence": t("Nur bei Anwesenheit klingeln"), "voice.timer_origin_presence": t("Eigene Timer: hier nur bei Anwesenheit klingeln"), "voice.timer_mirror_room": t("Raum ansagen"), "voice.timer_end": t("Mitteilung bei Timer-Ende"),"voice.timer_sound": t("Klingelton"), "voice.timer_ring": t("Klingeldauer"), "voice.timer_sound_url": t("Eigene Tondatei"), "voice.timer_edge": t("Leuchtrand am Timer-Ende"), "voice.color": t("Farbe"),
      "voice.sensitivity_2": c("Zweites Aktivwort", "Empfindlichkeit"), "voice.tone_2": c("Zweites Aktivwort", "Ton"), "voice.tone_volume_2": c("Zweites Aktivwort", "Lautstärke"),
      "voice.color_2": c("Zweites Aktivwort", "Farbe"), "voice.custom_url": c("Eigenes Aktivwort", "Manifest-URL"),
      "voice.auto_gain": c("Mikrofon", "Automatische Verstärkung"), "voice.noise_suppression": c("Mikrofon", "Rauschunterdrückung"),
      "voice.mic_volume": t("Mikrofonlautstärke"),
      "voice.display_gain_db": t("Sprachverstärkung am Display"),
      "voice.speaker": t("Lautsprecher"), "voice.speaker_voice": t("Sprachantworten und Ansagen"), "voice.speaker_timer": t("Klingelt auf"), "voice.speaker_timer_kind": t("Ansagen"), "voice.speaker_chime": t("Music-Assistant-Hinweiston bei Ansagen"), "voice.speaker_timer_chime": t("Gong vor Timer-Ende"), "voice.speaker_ring_volume": t("Klingellautstärke"),
      "settings.home_view": t("Seite nach dem Aufwachen"), "settings.zoom": t("Zoom") };
    return own[id] || this._labels.LABEL[k] || k;
  }


  _reason(f) {
    switch (f.reason) {
      case "missing": return this._t("fehlt an diesem Display");
      case "feature_off": return this._t("Sensor ist dort im Bereich Hardware abgewählt");
      case "no_wake": return this._t("danach würde nichts mehr das Display am Gerät wecken");
      case "other_dashboard": return this._t("gehört zu einem anderen Dashboard");
      case "gestures_proximity": return this._t("wirkt dort nicht, Annäherung weckt direkt ins Dashboard");
      case "gestures_proximity_target": return this._t("sperrt dort die Gesten im Schoner");
      case "saver_off": return this._t("der Bildschirmschoner ist dort aus");
      case "saver_off_ready": return this._t("dort aus; die Einstellungen gelten, sobald er an ist");
      case "saver_presence": return this._t("startet dort erst, wenn niemand mehr da ist");
      case "keys_missing": return this._t("diese Tasten fehlen dort: {0}", (f.detail || []).map((s) => this._kSrc(s)).join(", "));
      case "model": return this._t("anderes Modell, die Stufe passt dort evtl. nicht");
      case "room": return this._t("gehört meist zum Raum");
      case "presence_off": return this._t("dort ist Anwesenheit aus; gilt, sobald sie an ist");
      case "thermo_off": return this._t("dort ist das Thermostat aus; gilt, sobald es an ist");
      default: return f.reason;
    }
  }

  _undoLeft(u) { return u && Date.now() < u.until; }

  async _undo(d, u) {
    const w = this._wait(this._t("Wird zurückgestellt …"));
    try {
      await this._hass.callWS({ type: "hapanel/config/card", device_id: d.id, action: "undo", targets: u.targets });
      this._data = await this._hass.callWS({ type: "hapanel/config/list" });
      this._cardRes = { text: this._t("Rückgängig gemacht.") };
      if (this._offerRes) this._offerRes = { text: this._t("Rückgängig gemacht."), until: Date.now() + 5000 };
      w.ok(null);
    } catch (e) { w.fail(e.message || e); }
    this._render();
  }

  // ab 3.1.5b3 (Stufe 4): nach einer Änderung von Hand anbieten, sie auf Displays mit bisher gleichem Wert zu übernehmen
  _copyVal(d, id) {
    const [g, k] = id.split(".");
    // 3.2.6: Einstellungen ohne Entität, die nur in d.settings stehen (home_view, popup, tap_assist …), dort lesen –
    // _val kannte sie nicht (undefined überall), das Angebot nannte dann auch Displays mit anderem Wert
    if (g === "settings") return d.settings && k in d.settings ? (d.settings[k].available ? d.settings[k].value : undefined) : this._val(d, k);
    if (g === "saver") return d.saver?.[k];
    if (g === "badges") return d.badges?.[k];
    if (g === "voice") return d.voice?.[k];
    if (g === "gestures") return k === "list" ? d.gestures : d.keys;
    if (g === "presence") return d.presence?.[k];
    if (g === "battery") return d.battery_auto?.[k];
    if (g === "auto_mode") return d.auto_mode?.[k];
    if (g === "thermostat") return k === "schedule" ? { schedule_source: d.thermostat?.schedule_source, helper: d.thermostat?.helper, schedule: d.thermostat?.schedule } : d.thermostat?.[k];
    return undefined;
  }

  _copyIds(msg, d) {
    const ok = new Set(this._data?.copy_ids || []);
    let ids = [];
    if (msg.type === "hapanel/config/setting" && "value" in msg) ids = [`settings.${msg.key}`];
    else if (msg.type === "hapanel/config/saver") ids = Object.keys(msg.changes || {}).map((k) => `saver.${k}`);
    else if (msg.type === "hapanel/config/badges") ids = Object.keys(msg.changes || {}).map((k) => `badges.${k}`);
    else if (msg.type === "hapanel/config/voice") ids = Object.keys(msg.changes || {}).map((k) => `voice.${k}`);
    else if (msg.type === "hapanel/config/gestures") ids = ["gestures.list"];
    else if (msg.type === "hapanel/config/keys") ids = ["gestures.keys"];
    else if (["presence", "battery", "auto_mode"].some((g) => msg.type === `hapanel/config/${g}`)) ids = Object.keys(msg.changes || {}).map((k) => `${msg.type.split("/")[2]}.${k}`);
    else if (msg.entity_id && d) { const k = Object.entries(d.entities || {}).find(([, e]) => e === msg.entity_id)?.[0]; if (k) ids = [`settings.${k}`]; }
    return ids.filter((id) => ok.has(id));
  }

  async _offerAfter(old, ids, before = null) {
    if (!old || !ids.length || this._uiOpt().offer === false) return;
    const same = (a, b) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
    const cands = this._others(old).filter((o) => ids.every((id) => same(this._copyVal(o, id), before ? before[id] : this._copyVal(old, id))));
    if (!cands.length) return;
    let pv;
    try { pv = (await this._hass.callWS({ type: "hapanel/config/card", device_id: old.id, action: "preview", only: ids, targets: cands.map((c) => c.id) })).preview; }
    catch (e) { return; }
    const ok = cands.filter((c) => !(pv[c.id] || []).some((f) => ids.includes(f.id) && (f.level !== "hint" || f.exclude)));
    if (!ok.length) return;
    this._offer = { src: old.id, ids, targets: ok.map((c) => c.id), sel: new Set(ok.map((c) => c.id)) };
    this._offerRes = null;
    this._render();
  }

  _offerBar(d) {
    const nameOf = (id) => { const x = this._data.displays.find((y) => y.id === id); return x ? this._dname(x) : id; };
    if (this._offerRes && this._offerRes.src === d.id && Date.now() < this._offerRes.until) {
      return this._el("div", { class: "savebar" }, this._el("span", { class: "msg" }, this._offerRes.text),
        this._undoLeft(this._offerRes.undo) ? this._el("button", { class: "t", onclick: () => this._undo(d, this._offerRes.undo) }, this._t("Rückgängig")) : null,
        this._el("button", { class: "t", onclick: () => { this._offerRes = null; this._render(); } }, this._t("Schließen")));
    }
    const o = this._offer;
    if (!o || o.src !== d.id) return null;
    // ab 3.1.5b7: Ziele als Pillen zum An-/Abwählen (vorgewählt: alle mit bisher gleichem Wert)
    const sel = o.targets.filter((t) => o.sel.has(t));
    return this._el("div", { class: "savebar" },
      this._el("span", { class: "msg" }, this._t("Auch übernehmen auf:")),
      this._el("div", { class: "chips" }, ...o.targets.map((t) => this._el("button", { type: "button", class: `chip${o.sel.has(t) ? " on" : ""}`, "aria-pressed": String(o.sel.has(t)),
        onclick: () => { o.sel.has(t) ? o.sel.delete(t) : o.sel.add(t); this._render(); } }, nameOf(t)))),
      this._el("button", { class: "t", onclick: () => { this._offer = null; this._render(); } }, this._t("Nein")),
      this._el("button", { class: "b", disabled: !sel.length, onclick: async () => {
        this._offer = null;
        const w = this._wait(this._t("Wird übernommen …"));
        try {
          await this._hass.callWS({ type: "hapanel/config/card", device_id: d.id, action: "copy", only: o.ids, targets: sel, exclude: {} });
          this._data = await this._hass.callWS({ type: "hapanel/config/list" });
          this._offerRes = { src: d.id, text: this._t("Übernommen auf {0}.", sel.map(nameOf).join(", ")), undo: { targets: sel, until: Date.now() + 600000 }, until: Date.now() + 600000 };
          w.ok(null);
        } catch (e) { w.fail(e.message || e); }
        this._render();
      } }, this._t("Übernehmen")));
  }

  _others(d) { return (this._data?.displays || []).filter((x) => x.id !== d.id); }

  // ab 0.60.0: Leiste unten wie in HA-Editoren, solange der Thermostat-Entwurf ungespeichert ist (oder eine Meldung zeigt)
  _saveBar(d) {
    // ab 3.2.9a13: eingeschaltetes Thermostat speichert sofort (kurz gesammelt), nur die Ersteinrichtung braucht „Speichern“
    if (this._dirty && d?.thermostat?.enabled && this._draft?.enabled) {
      clearTimeout(this._thSave);
      this._thSave = setTimeout(() => { if (this._dirty) this._saveThermostat(d, true); }, 800);
      return null;
    }
    if (!this._dirty && !this._msg) return null;
    return this._el("div", { class: "savebar" },
      this._el("span", { class: `msg ${this._dirty ? "" : "err"}` }, this._dirty ? this._t("Ungespeicherte Änderungen am Thermostat") : this._msg),
      this._dirty ? this._el("button", { class: "t", onclick: () => { this._resetDraft(); this._dirty = false; this._msg = ""; this._render(); } }, this._t("Verwerfen")) : null,
      this._dirty ? this._el("button", { class: "b", onclick: () => this._saveThermostat(d) }, this._t("Speichern")) : null);
  }

  // Auswahl wie in HA: Suche über Name, Bereich, Gerät, entity_id, MAC; Einträge dreizeilig
  _sensorItem(sn, onclick, selected) {
    const sub = [sn.area, sn.device].filter(Boolean).join(" ▸ ");
    return this._el("div", { class: `pick-item${selected ? " sel" : ""}`, onclick },
      this._el("span", { class: "pick-icon" }, sn.kind === "display" ? "▣" : "🌡"),
      this._el("div", { class: "pick-text" },
        this._el("div", {}, sn.entity_name || sn.name),
        sub ? this._el("div", { class: "pick-sec" }, sub) : null,
        this._el("div", { class: "pick-id" }, sn.kind === "display" ? (sn.note || this._t("misst im Gehäuse, kann durch die Eigenwärme höher liegen")) : sn.entity_id)),
      this._el("div", { class: "pick-meta" }, this._el("div", {}, sn.state || ""),
        this._el("div", { class: "pick-sec" }, sn.kind === "display" ? this._t("im Display") : `Bluetooth ${sn.mac || ""}`)));
  }

  _sensorPicker(d, value, onpick) {
    // ab 0.58.0 (HP-099): HA-Entitätsauswahl, beschränkt auf lesbare BTHome-/SwitchBot-Temperatursensoren
    // ab 3.3.2b3: Texte herstellerneutral („Bluetooth-Temperatursensor“), Formate stehen im Wiki (Thermostat#sensors)
    if (customElements.get("ha-entity-picker")) {
      const ok = new Set(this._data.sensors.map((x) => x.entity_id));
      const own = d.features.includes("temperature");
      // ab 3.1.0b4: als Zeilen (Auswahl rechts in der Bedienspalte) statt eines Blocks unter einer Zwischenüberschrift
      const cur = this._data.sensors.find((x) => x.entity_id === value);
      const help = this._t("Eingebauter Sensor des Displays oder ein Bluetooth-Temperatursensor aus HA");
      const rows = [];
      if (own) rows.push(this._row(this._t("Eingebauter Temperatursensor"), help, this._toggle(value === "display", (on) => onpick(on ? "display" : ""))));
      if (value !== "display") {
        const r = this._row(this._t("Temperatursensor (Bluetooth)"), { help: own ? null : help, status: cur ? ["Bluetooth", cur.mac, cur.state].filter(Boolean).join(" · ") : null },
          this._entityPicker(value, { domains: ["sensor"], filter: (e) => ok.has(e) }, (v) => { if (v) onpick(v); }));
        r.classList.add("widectl");
        rows.push(own ? this._sub(r) : r);
      }
      return rows;
    }
    // ab 0.46.2: eingebauter Sensor („display“), wenn das Display einen meldet (App ab 1.95)
    const own = d.features.includes("temperature") ? [{ entity_id: "display", kind: "display", entity_name: this._t("Eingebauter Temperatursensor"),
      name: this._t("Eingebauter Temperatursensor"), area: d.area || "", device: d.name, mac: "", state: "",
      note: d.off.includes("temperature") ? this._t("wird beim Speichern wieder eingeschaltet") : "" }] : [];
    const sensors = [...own, ...this._data.sensors];
    const cur = sensors.find((x) => x.entity_id === value);
    const box = this._el("div", { class: "pick" });
    if (!this._pickOpen) {
      box.append(cur ? this._sensorItem(cur, () => { this._pickOpen = true; this._pickQuery = ""; this._render(); }, true)
        : this._el("div", { class: "pick-item empty", onclick: () => { this._pickOpen = true; this._pickQuery = ""; this._render(); } },
          value ? this._t("{0} (nicht lesbar)", value) : this._t("Sensor suchen und wählen …")));
      return box;
    }
    const list = this._el("div", { class: "pick-list" });
    const fill = () => {
      const q = (this._pickQuery || "").toLowerCase().split(/\s+/).filter(Boolean);
      const hits = sensors.filter((x) => q.every((w) => [x.name, x.entity_name, x.area, x.device, x.entity_id, x.mac, x.kind]
        .join(" ").toLowerCase().includes(w)));
      list.replaceChildren(...(hits.length ? hits.map((x) => this._sensorItem(x, () => { this._pickOpen = false; onpick(x.entity_id); }, x.entity_id === value))
        : [this._el("div", { class: "muted pick-none" }, sensors.length ? this._t("Kein Treffer.") : this._t("Kein passender Bluetooth-Temperatursensor in HA."))]));
    };
    const input = this._el("input", { class: "pick-search", type: "search", placeholder: this._t("Suchen: Name, Raum, Gerät, MAC …"), value: this._pickQuery || "",
      oninput: (ev) => { this._pickQuery = ev.target.value; fill(); },
      onkeydown: (ev) => { if (ev.key === "Escape") { this._pickOpen = false; this._render(); } } });
    box.append(this._el("div", { class: "pick-bar" }, input,
      this._el("button", { class: "t", onclick: () => { this._pickOpen = false; this._render(); } }, this._t("Abbrechen"))), list);
    fill();
    setTimeout(() => input.focus(), 0);
    return box;
  }

  _guide(d) {
    return this._el("div", {}, this._t("Einrichtung:"), this._el("ol", {},
      this._el("li", {}, this._t("Sensor wählen: den eingebauten des Displays oder einen Bluetooth-Temperatursensor, der in HA eingebunden ist. Die Auswahl zeigt nur Sensoren, die das Display selbst lesen kann; welche das sind, steht im Wiki.")),
      this._el("li", {}, this._t("Einen Bluetooth-Sensor liest das Display selbst, ohne Kopplung; bis zum ersten Funkwert nimmt es den Wert aus HA.")),
      this._el("li", {}, this._t("Relais wählen, an dem die Heizung hängt. Der Schalter dieses Relais verschwindet aus HA, das Display schaltet es selbst.")),
      this._el("li", {}, this._t("Voreinstellungen und Zeitplan pflegen (oder einen Zeitplan-Helfer wählen), einschalten, Speichern.")),
      this._el("li", {}, this._t("HA legt climate.…_thermostat an. Eine bisherige Regelung für dieses Relais (z. B. Generic Thermostat) danach abschalten.")),
      this._el("li", {}, `Das Display braucht das Standort-Recht für Bluetooth; die Integration setzt es beim Einschalten per adb (${d.online ? this._t("Display verbunden") : this._t("Display gerade getrennt")}).`)));
  }

  _schedule(t) {
    const box = this._el("div", {});
    this._open = this._open || new Set();
    box.append(this._el("div", { class: "muted" }, this._t("Tag oder Balken antippen zum Bearbeiten.")));
    // ab 3.2.9a13: Farben stehen an den Temperaturen darüber (keine eigene Legende)
    for (const [day, label] of this._labels.DAYS) {
      const blocks = t.schedule[day] || (t.schedule[day] = []);
      const bar = this._el("div", { class: "bar", style: `background:${PRESET_COLOR[t.default]}` });
      for (const [a, b, p] of blocks) {
        const m = (s) => { const [h, mi] = s.split(":").map(Number); return (h * 60 + mi) / 14.4; };
        bar.append(this._el("div", { style: `left:${m(a)}%;width:${m(b) - m(a)}%;background:${PRESET_COLOR[p]}` }));
      }
      const list = this._el("div", { class: "blocks" }, bar);
      const dayOpen = this._open.has(`day_${day}`);
      const toggleDay = () => { dayOpen ? this._open.delete(`day_${day}`) : this._open.add(`day_${day}`); this._render(); };
      bar.style.cursor = "pointer";
      bar.addEventListener("click", toggleDay);
      if (!dayOpen) { box.append(this._el("div", { class: "day" }, this._el("strong", { class: "click", onclick: toggleDay }, label), list)); continue; }
      blocks.forEach((blk, i) => list.append(this._el("div", { class: "row" },
        this._el("input", { type: "time", step: "900", value: blk[0], onchange: (ev) => { blk[0] = ev.target.value; this._dirty = true; this._render(); } }),
        "–",
        this._el("input", { type: "time", step: "900", value: blk[1] === "24:00" ? "23:59" : blk[1], onchange: (ev) => { blk[1] = ev.target.value === "23:59" ? "24:00" : ev.target.value; this._dirty = true; this._render(); } }),
        this._select(blk[2], this._labels.PRESETS, (v) => { blk[2] = v; this._dirty = true; this._render(); }),
        this._el("button", { class: "x", title: this._t("Block löschen"), "aria-label": this._t("Block löschen"), onclick: () => { blocks.splice(i, 1); this._dirty = true; this._render(); } }, "✕"))));
      list.append(this._el("div", { class: "row" },
        this._el("button", { class: "t", onclick: () => {
          const last = blocks[blocks.length - 1];
          const from = last ? last[1] : "06:00";
          if (from >= "24:00") return;
          const h = Math.min(24, Number(from.slice(0, 2)) + 2);
          blocks.push([from, `${String(h).padStart(2, "0")}:${h === 24 ? "00" : from.slice(3)}`, "comfort"]);
          this._dirty = true; this._render();
        } }, this._t("Hinzufügen")),
        day === "mon" ? this._el("button", { class: "t", onclick: () => {
          for (const [dd] of this._labels.DAYS.slice(1, 5)) t.schedule[dd] = JSON.parse(JSON.stringify(blocks));
          this._dirty = true; this._render();
        } }, this._t("→ Di–Fr übernehmen")) : null,
        day === "sat" ? this._el("button", { class: "t", onclick: () => { t.schedule.sun = JSON.parse(JSON.stringify(blocks)); this._dirty = true; this._render(); } }, this._t("→ So übernehmen")) : null));
      box.append(this._el("div", { class: "day" }, this._el("strong", { class: "click", onclick: toggleDay }, label), list));
    }
    return box;
  }

  _allAway() {
    const on = this._data.displays.filter((x) => x.thermostat?.enabled);
    return on.length > 0 && on.every((x) => x.thermo_state?.preset === "away");
  }

  async _away(away, ids) {
    try {
      const res = await this._hass.callWS({ type: "hapanel/config/away", away, ...(ids ? { device_ids: ids } : {}) });
      const failed = Object.keys(res.failed || {}).map((id) => { const x = this._data.displays.find((y) => y.id === id); return this._dname(x) || id; });
      this._toast(failed.length ? this._t("Fehler: nicht erreicht: {0}", failed.join(", ")) : (away ? this._t("Abwesend gesetzt.") : this._t("Zurück auf Zeitplan.")), !!failed.length);
      // Zustand der Displays kommt mit ihrer nächsten Meldung; Liste kurz danach neu laden
      setTimeout(() => this._reload(), 1500);
    } catch (e) { this._toast(this._t("Fehler: {0}", e.message || e), true); }
    this._render();
  }

  async _reload() {
    try {
      const data = await this._hass.callWS({ type: "hapanel/config/list" });
      this._data.displays = data.displays;
    } catch (e) { /* nächster Versuch beim Neuladen */ }
    await this._espLoad();
    this._render();
  }

  async _saveThermostat(d, quiet = false) {
    const t = this._draft;
    const changes = { enabled: t.enabled, relay: t.relay, sensor: t.sensor, hysteresis: t.hysteresis, temp_offset: t.temp_offset ?? 0, presets: t.presets,
      default: t.default, offline_front: t.offline_front, schedule_source: t.schedule_source, helper: t.helper };
    if (t.schedule_source === "own") changes.schedule = t.schedule;
    if (t.enabled && !t.sensor) { this._toast(this._t("Fehler: bitte einen Sensor wählen."), true); return; }
    // ab 3.1.5b6: Geändertes für das Kopierfenster merken (vorgewählt)
    const was = d.thermostat || {}, same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
    const chg = [["schedule", !same([was.schedule_source, was.helper, was.schedule], [t.schedule_source, t.helper, t.schedule])], ["presets", !same(was.presets, t.presets)],
      ["default", was.default !== t.default], ["hysteresis", was.hysteresis !== t.hysteresis], ["offline_front", was.offline_front !== t.offline_front]].filter(([, x]) => x).map(([k]) => `thermostat.${k}`);
    if (await this._call({ type: "hapanel/config/thermostat", device_id: d.id, changes })) {
      this._mark(d.id, chg);
      this._dirty = false;
      this._resetDraft();
      this._msg = "";
      this._render();
      if (!quiet) this._toast(d.online ? this._t("Gespeichert, ans Display geschickt.") : this._t("Gespeichert; geht beim nächsten Verbinden ans Display."));
    }
  }

  // --- Bildschirmschoner (ab 0.60.0 eigener Bereich, nur bei eingeschaltetem Schoner): Inhalt, Fotos, Infos und Wiedergabe ---
  // Rückgabe: [linke Karten, rechte Karten]. Ein/Aus und „Zeit bis Schoner“ stehen unter Bildschirm › Zeitablauf.
  _saver(d) {
    const v = d.saver || {};
    const save = (changes) => this._call({ type: "hapanel/config/saver", device_id: d.id, changes });
    const states = this._hass?.states || {};
    const name = (id) => states[id]?.attributes?.friendly_name || id;
    const ids = (pred) => Object.keys(states).filter(pred).sort((a, b) => name(a).localeCompare(name(b)));
    const num = (key, min, max, step, unit) => this._num(v[key], { min, max, step, unit }, (x) => save({ [key]: x }));
    const remove = (onclick) => this._el("button", { class: "x", title: this._t("Entfernen"), "aria-label": this._t("Entfernen"), onclick }, "✕");

    // ab 3.2.9 (Menüs neu): vier flache Karten – Bildschirmschoner (Hintergrund, Wetter, Bewegtes Wetter, Vorschau),
    // Fotos bzw. Dashboard-Seite, Inhalte (Zeile je Inhalt + Fenster), Tippen und Wischen im Schoner.
    // „Schoner nach“ und „Im Schoner“ (Helligkeit) stehen im Bereich Bildschirm.
    const src0 = v.photo_source || "weather";
    const fxKey = v.content === "dashboard" ? "page_weather" : "weather_fx";
    const fxOn = v.content === "dashboard" ? !!v.page_weather : v.weather_fx !== false;
    const fxShown = v.content === "dashboard" || (v.content === "photos" && (src0 === "weather" || src0 === "ambient"));
    const pvBtns = [this._el("button", { class: "t", disabled: !d.online, title: d.online ? "" : this._t("Nicht verfügbar: Display getrennt."), onclick: () => this._saverPreview(d) }, this._t("Ansehen"))];
    // Fotos mit Schlagworten (ohne laufenden Schoner) als zweiter Knopf derselben Zeile
    if (v.content === "photos" && (src0 === "weather" || src0 === "motif")) pvBtns.push(this._el("button", { class: "t", onclick: () => this._photoPreview(d) }, this._t("Alle Fotos")));
    const main = [this._effect(this._fxSaver(v)),
      this._eyed(this._wide(this._ck(this._row(this._t("Hintergrund"), { help: this._t("Schwarz: Uhr und Infos auf dunklem Grund. Fotos: Uhr und Infos auf Fotos. Dashboard-Seite: eine gedimmte Seite des Dashboards.") },
        this._seg(v.content, [["clock", this._t("Schwarz")], ["photos", this._t("Fotos")], ["dashboard", this._t("Dashboard-Seite")]], (x) => save({ content: x }), true)), "content")), d, "saver_content"),
      this._wide(this._ck(this._row(this._t("Wetter"), { help: this._t("Eine Wetter-Entität für alles im Schoner: Wetter-Infos, Wetterfotos und bewegtes Wetter") },
        this._entityPicker(v.weather || "", { domains: ["weather"] }, (x) => save({ weather: x }))), "weather")),
      fxShown ? this._eyed(this._row(this._t("Bewegtes Wetter"), { help: v.content === "dashboard"
        ? this._t("Regen, Schnee, Nebel, Sonne und Sterne hinter einer Glasscheibe über der gedimmten Seite. Tippen geht weiter an die Seite. Kostet auf schwachen Displays etwas Leistung.")
        : this._t("Das Wetter spielt hinter einer klaren Glasscheibe: Regen, Schnee, Hagel, Blitze, Nebel, Wind, Sonne und Sterne in der Tiefe, Tropfen und Staub auf dem Glas. Über Videos ohne Lichtbrechung.") },
        this._toggle(fxOn, (on) => save({ [fxKey]: on }))), d, "saver_weather_fx") : null,
      this._row(this._t("Vorschau"), { help: this._t("Das Display baut den Schoner unsichtbar mit seinen Einstellungen auf und schickt ein Bild. Inhalt, Fotoquelle, Wetter und Tageszeit lassen sich zum Ausprobieren wechseln, ohne etwas zu speichern.") },
        pvBtns.length > 1 ? this._el("span", { style: "display:flex;gap:6px" }, ...pvBtns) : pvBtns[0])];
    const content = this._card(this._t("Bildschirmschoner"), { help: this._t("Zeigt nach der Wartezeit Uhr und Infos (auf Schwarz oder Fotos) oder eine Dashboard-Seite statt des Dashboards. Berührung führt zum Dashboard. Wann er kommt und wie hell: Bereich Bildschirm.") }, ...main);
    this._sec(content, ["saver.content", "saver.weather", "saver.weather_fx", "saver.page_weather"], this._t("Bildschirmschoner"));
    // ab 0.64.0 (R9): einziger Ein/Aus-Schalter des Schoners
    this._headToggle(content, true, (on) => save({ enabled: on }), this._eyeFor(d, "saver_enabled"), "saver_enabled");

    // Dashboard-Seite (statt Fotos)
    let page = null;
    if (v.content === "dashboard") {
      const views = (this._viewsOf(d) || []).filter((x) => !x[2]).map(([p, t]) => [p, t]);
      page = this._sec(this._card(this._t("Dashboard-Seite"), null,
        this._ck(this._row(this._t("Seite"), { help: this._t("Seite des Dashboards (Pfad oder Nummer), die der Schoner zeigt") },
          views.length ? this._select(v.view, [["", this._t("– bitte wählen –")], ...views], (x) => save({ view: x }))
            : this._text(v.view, { placeholder: this._t("z. B. uhr oder 2") }, (x) => save({ view: x }))), "view"),
        // ab 3.2.6b4 (#90): Dashboard bleibt sichtbar (nur gedimmt) → erstes Tippen darf gleich schalten
        this._ck(this._row(this._t("Erstes Tippen schaltet"), { help: this._t("Ein Tippen auf eine Karte schaltet sofort und beendet dabei den Schoner. Aus: Das erste Tippen beendet nur den Schoner.") },
          this._toggle(!!v.tap_through, (on) => save({ tap_through: on }))), "tap_through")), ["saver.view", "saver.tap_through"], this._t("Dashboard-Seite"));
    }

    // Inhalte: je Inhalt eine Zeile mit Kurzfassung, „Bearbeiten“ öffnet die Einstellungen im Fenster
    const saveB = (changes) => this._call({ type: "hapanel/config/badges", device_id: d.id, changes });
    const b = d.badges || {};
    const bLock = this._rule(d, "badges_saver");
    let inhalte = null;
    if (v.content !== "dashboard") {
      const n = (a, many, none) => (a || []).length ? ((a || []).length === 1 ? name(a[0]) : `${a.length} ${many}`) : none;
      const sum = {
        clock: [this._clockStyles().find(([k]) => k === (v.clock || "digital"))?.[1] || this._t("Digital"), v.seconds ? this._t("Sekunden") : null, v.date !== false ? this._t("Datum") : null].filter(Boolean).join(" · "),
        weather: v.weather ? name(v.weather) : this._t("Kein Wetter"),
        entities: n(v.entities, this._t("Entitäten"), this._t("Keine")),
        media: n(v.media, this._t("Mediaplayer"), this._t("Keine")),
        agenda: n([...(v.agenda_calendars || []), ...(v.agenda_todos || [])], this._t("Listen"), this._t("Keine")),
      };
      const WT = { clock: this._t("Uhr"), weather: this._t("Wetter"), entities: this._t("Infos"), media: this._t("Wiedergabe"), agenda: this._t("Termine & To-dos") };
      // ab 3.3.0a1: in der Modus-/Benutzer-Ebene änderbar: Uhr-Art, Player, Kalender, To-do-Listen.
      // ab 3.3.2a1 („sieht komisch aus – nicht wie im Standard“): Zeile und Fenster wie im Standard; „Bearbeiten“ öffnet das
      // Fenster der Ebene (_svLayerBody), die Zeile zeigt den Wert der Ebene, ● wenn sie abweicht
      const HOOKS = { clock: ["saver_clock"], media: ["saver_media"], agenda: ["agenda_calendars", "agenda_todos"] };
      const c = this._modeCtx && this._modeCtx.d.id === d.id ? this._modeCtx : null;
      const rows = [];
      for (const k of ["clock", "weather", "entities", "media", "agenda"]) {
        const its = c ? (HOOKS[k] || []).map((key) => c.cat.get(key)).filter((it) => it && this._layerAllows(c.m, it)) : [];
        const eff = (key, std) => { const x = c ? this._modeEff(d, c.m, key) : undefined; return x === undefined ? std : x; };
        let st = sum[k];
        if (its.length) {
          its.forEach((it) => c.seen.add(it.key));
          if (k === "clock") st = this._clockStyles().find(([x]) => x === eff("saver_clock", v.clock || "digital"))?.[1] || st;
          else if (k === "media") st = n(eff("saver_media", v.media), this._t("Mediaplayer"), this._t("Keine"));
          else st = n([...(eff("agenda_calendars", v.agenda_calendars) || []), ...(eff("agenda_todos", v.agenda_todos) || [])], this._t("Listen"), this._t("Keine"));
        }
        const r = this._row(WT[k], { status: st },
          this._el("button", { class: "t", onclick: () => this._openModal({ title: WT[k], body: () => (its.length ? this._svLayerBody(d, k) : this._svBody(k)) }) }, this._t("Bearbeiten")));
        if (its.length) { r.classList.add("mrow"); if (its.some((it) => this._modeEff(d, c.m, it.key) !== undefined)) r.classList.add("mode-ov"); }
        rows.push(r);
      }
      rows.push(this._eyed(this._ck(this._row(this._t("Live-Aktivitäten"), { help: this._t("Laufende Live-Aktivitäten als Badges oben im Bildschirmschoner"), lock: bLock?.why, lockGo: bLock?.go },
        this._toggle(!!b.saver && !bLock, (on) => saveB({ saver: on }))), "saver"), d, "live_saver"));
      if (b.saver && !bLock) rows.push(
        // ab 3.2.5 (App ab 3.4.5, HP-155): Badges im Schoner in einer Zeile
        this._sub(this._ck(this._row(this._t("Einzeilig"), { help: this._t("Alle Live-Badges in einer Zeile. Passen sie mit Text nicht hinein, zeigen sie nur ihr Symbol.") },
          this._toggle(b.saver_line === "single", (on) => saveB({ saver_line: on ? "single" : "wrap" }))), "saver_line")),
        // ab 3.0.1rc1 (App ab 3.1rc2): Modus-Symbol links in der Badge-Leiste des Schoners; ab 3.3.0a5 nur ohne „Am Display“
        // (sonst übernimmt die Zeile „Modus und Benutzer“, die App blendet das alte Symbol dann aus)
        (this._modeLoad(d)?.indicator?.show || "off") !== "off" && v.who !== false ? null : this._sub(this._ck(this._row(this._t("Modus-Symbol"), { help: this._t("Ist ein anderer Modus als Standard aktiv (z. B. Nicht stören), steht sein Symbol links in der Badge-Leiste des Schoners") },
          this._toggle(!!b.saver_mode, (on) => saveB({ saver_mode: on }))), "saver_mode")));
      // ab 3.3.0a5 Symbol „Am Display“ im Schoner; ab 3.3.1a1 hier nur Stand + Sprung, eingestellt in Benutzer und Modi › Am Display
      rows.push(this._whoLink(d, "saver"));
      rows.push(this._ck(this._row(this._t("Lage und Größe"), { help: this._t("Lage und Größe aller Inhalte auf die Vorgabe zurücksetzen"),
        status: Object.keys(v.positions || {}).length || Object.keys(v.sizes || {}).length ? this._t("angepasst") : this._t("Vorgabe") },
        this._el("button", { class: "t", onclick: () => save({ positions: {}, sizes: {} }) }, this._t("Zurücksetzen"))), "positions", "sizes"),
        // ab 3.2.5 (App ab 3.4.5, HP-154): Inhalt wandert nur noch auf Wunsch
        this._ck(this._row(this._t("Einbrennschutz"), { help: this._t("Verschiebt Uhr und Infos jede Minute um einige Pixel. Nur für OLED-Bildschirme nötig; die Shelly-Displays haben LCD.") },
          this._toggle(!!v.burn_shift, (on) => save({ burn_shift: on }))), "burn_shift"));
      inhalte = this._sec(this._card(this._t("Inhalte"), { help: this._t("Was auf dem Schoner steht. „Bearbeiten“ öffnet die Einstellungen des Inhalts; Lage und Größe lassen sich auch am Display verschieben.") }, ...rows),
        ["saver.clock", "saver.seconds", "saver.date", "saver.time_format", "saver.face_style", "saver.ticks", "saver.border", "saver.seconds_motion",
          "saver.clock_backdrop", "saver.clock_date", "saver.clock_font", "saver.clock_color", "saver.station_temperature", "saver.station_humidity", "saver.station_rain",
          "saver.entities", "saver.entity_content", "saver.entity_multiline", "saver.entity_names",
          "saver.media", "saver.media_content", "saver.media_cover", "saver.music_view", "saver.music_auto", "saver.music_entities", "saver.music_bg", "saver.music_glass", "saver.music_photo_tint",
          "saver.music_apps", "saver.music_no_cover_photo", "saver.music_badges_pos", "saver.music_source", "saver.music_source_style", "saver.music_source_pos", "saver.music_source_edge",
          "saver.music_clock_pos", "saver.music_weather_pos",
          "saver.agenda_calendars", "saver.agenda_todos", "saver.agenda_before", "saver.agenda_after", "saver.agenda_until", "saver.agenda_todo_without_due",
          "saver.agenda_keep_overdue", "saver.agenda_max", "saver.agenda_days_ahead", "saver.agenda_style", "saver.agenda_tap", "saver.agenda_sources",
          "badges.saver", "badges.saver_line", "badges.saver_mode", "saver.who", "saver.music_who", "saver.positions", "saver.sizes", "saver.burn_shift"], this._t("Inhalte"), () => this._svHarvest(WT));
    }

    // Tippen und Wischen im Schoner: Gesten, Tippen auf Wetter/Wiedergabe/Live-Aktivität
    // ab 2.4.7b6 (HP-115): Gesten im Schoner (App ab 2.54b5)
    // ab 3.2.9a12: Gesten im Schoner stehen in der gemeinsamen Gestenliste (Bereich Gesten und Tasten)
    const gLock = this._rule(d, "saver_gestures");
    const nSaverG = (d.gestures || []).filter((g) => g.where === "saver" || g.where === "both").length;
    const touch = [this._row(this._t("Wischen und Doppeltippen"), { status: v.gestures === false || gLock ? this._t("aus") : this._t("{0} Gesten im Schoner", nSaverG) },
      this._el("button", { type: "button", class: "lnk", onclick: () => this._goTo("gestures") }, this._t("Gesten und Tasten") + " ›"))];
    // ab 3.1.5b5: „Tippen auf Wetter/Musik“ gilt nur im Schoner; ab 3.2.9 hier statt in den Inhalten
    const tapIds = [];
    if (v.content !== "dashboard") for (const kind of ["weather", "music"]) { const t = this._tapTile(kind, d, b, saveB); touch.push(...t.rows); tapIds.push(...(t.ids || [])); }
    if (b.saver && !bLock && v.content !== "dashboard") touch.push(this._ck(this._row(this._t("Tippen auf Live-Aktivität"), { help: this._t("Schoner bleibt: Tippen auf ein Live-Badge zeigt die Details über dem Schoner. Schoner beenden: wie jede Berührung, danach die Details im Dashboard.") },
      this._pick(b.saver_tap || "keep", [["keep", this._t("Schoner bleibt")], ["close", this._t("Schoner beenden")]], (x) => saveB({ saver_tap: x }))), "saver_tap"));
    const touchCard = this._sec(this._card(this._t("Tippen und Wischen im Schoner"), null, ...touch.filter(Boolean)), [...tapIds, "badges.saver_tap"], this._t("Tippen und Wischen im Schoner"));

    // ab 0.63.0: Fotos mit genau einer Quelle (Wetter, Motiv, Eigene, Bildentitäten); je Quelle nur ihre Optionen
    let photos = null;
    if (v.content === "photos") {
      const src = v.photo_source || "weather";
      const SRC = [["weather", this._t("Wetter")], ["motif", this._t("Motiv")], ["own", this._t("Eigene")], ["entities", this._t("Bildentitäten")], ["ambient", this._t("Ambient")]];
      const rows = [this._eyed(this._seg(src, SRC, (x) => save({ photo_source: x })), d, "saver_photo_source")];
      // ab 3.0.0b7 (HP-135): Untermenü-Kacheln Bildwechsel, Wetter-Darstellung, Lesbarkeit, Zugang; Testknöpfe unter „Ausprobieren“
      const chg = [], wx = [], look = [], access = [], tries = [];
      const pixabay = (src === "weather" && v.weather_source === "pixabay") || src === "motif" || src === "ambient";
      const grid = src === "entities" && v.entity_layout === "grid";
      const sub = (row) => { row.classList.add("sub"); return row; };
      const interval = () => sub(this._eyed(this._ck(this._row(this._t("Wechsel nach"), null, num("photo_interval", 5, 3600, 5, "s")), "photo_interval"), d, "saver_photo_interval"));
      // ab 0.63.0b2: Auslöser kombinierbar – Zeit, Tageszeit (Wetter, Motiv), Wetter (nur Wetter); keiner = erstes Bild bleibt
      const changeRow = () => {
        chg.push(this._el("div", { class: "muted" }, this._t("Auslöser für ein neues Bild, beliebig kombinierbar. Ohne Auslöser bleibt das erste Bild.")));
        const timer = v.change_timer !== false;
        chg.push(this._ck(this._row(this._t("Nach Zeit"), null, this._toggle(timer, (on) => save({ change_timer: on }))), "change_timer"));
        if (timer) chg.push(interval());
        // ab 1.1.0b2: auch eigene Fotos – Tageszeit aus Ordner- oder Dateinamen (App 2.32b2, PhotoPhase)
        const phaseHelp = { motif: this._t("Fotos passen zur Tageszeit (Dämmerung, Sonnenaufgang, Tag, Sonnenuntergang, Nacht) und wechseln mit ihr"),
          own: this._t("Fotos passen zur Tageszeit (6 Stufen nach Sonnenstand): Unterordner oder Dateinamen mit Morgendämmerung, Sonnenaufgang (oder Morgen), Tag, Sonnenuntergang (oder Abend), Abenddämmerung, Nacht. Fehlt eine Stufe, kommt die nächstgröbere, dann Fotos ohne solches Wort.") };
        chg.push((this._ck(this._row(this._t("Bei Tageszeitwechsel"),
          { help: phaseHelp[src] || this._t("Neues Bild bei Morgen, Tag, Abend und Nacht (nach Sonnenstand)") },
          this._toggle(!!v.change_phase, (on) => save({ change_phase: on }))), "change_phase")));
        if (src === "weather" || (src === "ambient" && v.ambient_weather !== false)) chg.push(this._ck(this._row(this._t("Bei Wetterwechsel"), null, this._toggle(!!v.change_weather, (on) => save({ change_weather: on }))), "change_weather"));
      };
        // ab 3.1.5rc5 (HP-144): Jahreszeit und Region des HA-Standorts
        const seasonRow = () => this._ck(this._row(this._t("Jahreszeit und Region"), { help: this._t("Fotos passend zur aktuellen Jahreszeit und zur Klimazone des Home-Assistant-Standorts: kein Schnee im Sommer, keine Palmen in Mitteleuropa. Auf der Südhalbkugel sind die Jahreszeiten gespiegelt, in den Tropen zählt nur die Region.") },
          this._toggle(v.photo_season !== false, (on) => save({ photo_season: on }))), "photo_season");
      if (src === "weather") {
        if (!v.weather) rows.push(this._el("div", { class: "muted" }, this._t("Wetter-Entität fehlt: oben in der Karte Bildschirmschoner wählen.")));
        rows.push(this._ck(this._row(this._t("Fotoquelle"), { help: this._t("HA-Panel: freie Wetterfotos aus dem App-Repository. Pixabay: große Auswahl je Wetter und Tageszeit, braucht einen kostenlosen API-Schlüssel (pixabay.com/api/docs, nach Anmeldung). HA lädt die Bilder selbst und speichert bis zu 300 lokal. Ohne gültigen Schlüssel werden die HA-Panel-Fotos genutzt.") },
          this._pick(v.weather_source || "repo", [["repo", "HA-Panel"], ["pixabay", "Pixabay"]], (x) => save({ weather_source: x }))), "weather_source"));
        if (v.weather_source === "pixabay") rows.push(sub(this._ck(this._row(this._t("Motiv"), { help: this._t("Was auf den Wetterfotos zu sehen ist. Wetter und Tageszeit kommen immer dazu; Montagen, Menschen und Tiere werden aussortiert.") },
          this._multi("wxmotif", v.photo_motifs || ["landscape"], [["landscape", this._t("Landschaft")], ["sky", this._t("Himmel")], ["city", this._t("Stadt")], ["forest", this._t("Wald")]], (x) => save({ photo_motifs: x }))), "photo_motifs")));
        if (v.weather_source === "pixabay") rows.push(sub(seasonRow()));
        // ab 3.2.6b1 (HP-156): Schalter „Vorhersage-Bild“ entfallen
        changeRow();
      } else if (src === "motif") {
        rows.push(this._ck(this._row(this._t("Motiv"), { help: this._t("Fotos von Pixabay zu einem Thema, unabhängig vom Wetter. Menschen, Tiere und Montagen werden aussortiert.") },
          this._multi("motif", v.motif_topics || ["nature"], [["nature", this._t("Natur")], ["landscape", this._t("Landschaft")], ["mountains", this._t("Berge")], ["sea", this._t("Meer")],
            ["forest", this._t("Wald")], ["flowers", this._t("Blumen")], ["city", this._t("Stadt")], ["sky", this._t("Himmel")]], (x) => save({ motif_topics: x }))), "motif_topics"));
        rows.push(seasonRow());
        changeRow();
      } else if (src === "ambient") {
        // ab 3.2.6 (HP-153): ruhige Video-Loops (Apple-TV-Stil) und/oder Standbilder von Pixabay, optional passend zum Wetter
        const kind = v.ambient_kind || "mix";
        rows.push(this._ck(this._row(this._t("Inhalt"), { help: this._t("Videos: ruhige Szenen in Endlosschleife (Wolken, Meer, Wald, Luftaufnahmen). Standbilder: Fotos zu denselben Themen. Gemischt: beides im Wechsel. HA lädt die Dateien von Pixabay und speichert sie lokal, das Display puffert sie zusätzlich.") },
          this._pick(kind, [["mix", this._t("Gemischt")], ["video", this._t("Videos")], ["photo", this._t("Standbilder")]], (x) => save({ ambient_kind: x }))), "ambient_kind"));
        rows.push(this._ck(this._row(this._t("Themen"), { help: this._t("Worum es in den Szenen geht. Menschen, Fahrzeuge, Texte und Effekte werden aussortiert.") },
          this._multi("ambient", v.ambient_topics || ["clouds", "sea", "forest"], [["clouds", this._t("Wolken")], ["sea", this._t("Meer")], ["forest", this._t("Wald")], ["mountains", this._t("Berge")],
            ["aerial", this._t("Luftaufnahmen")], ["waterfall", this._t("Wasserfall")], ["night_sky", this._t("Sternenhimmel")], ["space", this._t("Weltall")]], (x) => save({ ambient_topics: x }))), "ambient_topics"));
        rows.push(this._ck(this._row(this._t("Dem Wetter folgen"), { help: this._t("Zeigt zuerst Szenen zur aktuellen Wetterlage und Tageszeit (Regen, Schnee, Nebel, Sterne …), danach die gewählten Themen. Braucht eine Wetter-Entität.") },
          this._toggle(v.ambient_weather !== false, (on) => save({ ambient_weather: on }))), "ambient_weather"));
        if (v.ambient_weather !== false && !v.weather) rows.push(sub(this._el("div", { class: "muted" }, this._t("Wetter-Entität fehlt: oben in der Karte Bildschirmschoner wählen."))));
        if (kind !== "photo") rows.push(this._ck(this._row(this._t("Videoqualität"), { help: this._t("Automatisch: 720p auf schwachen Displays (Shelly X2, NSPanel, Android 8), sonst 1080p. Nur Standbilder: spielt keine Videos, gut für sehr schwache Geräte.") },
          this._pick(v.ambient_quality || "auto", [["auto", this._t("Automatisch")], ["720", "720p"], ["1080", "1080p"], ["photo", this._t("Nur Standbilder")]], (x) => save({ ambient_quality: x }))), "ambient_quality"));
        if (kind !== "video") rows.push(seasonRow());
        changeRow();
      } else if (src === "own") {
        const lines = (v.photos || "").split("\n").map((l) => l.trim()).filter(Boolean);
        const setLines = (ls) => save({ photos: ls.join("\n") });
        const addLine = (x) => { if (x && !lines.includes(x)) setLines([...lines, x]); };
        const label = (l) => l.startsWith("media-source://") ? this._t("Medienordner {0}", decodeURIComponent(l.replace(/^media-source:\/\/media_source\/?/, "").replace(/^media-source:\/\//, "")) || "(alle)") : l;
        for (const l of lines) rows.push(this._row(label(l), null, remove(() => setLines(lines.filter((x) => x !== l)))));
        if (!lines.length) rows.push(this._el("div", { class: "muted" }, this._t("Noch kein Ordner gewählt.")));
        // ab 0.64.0 (R2/R7): Liste mit ✕, Ordnerwahl im Overlay; neue Zeile liest den aktuellen Stand (Overlay kann länger offen sein)
        const addFresh = (x) => { const cur = (this._dev?.saver?.photos || "").split("\n").map((l) => l.trim()).filter(Boolean); if (x && !cur.includes(x)) save({ photos: [...cur, x].join("\n") }); };
        rows.push(this._row(this._t("Ordner hinzufügen"), { help: this._t("Medienordner von HA, auch Immich oder Google Fotos über HA") },
          this._el("button", { class: "t", onclick: () => { this._mediaBrowse(""); this._openModal({ title: this._t("Medienordner"), body: () => (this._media ? this._mediaPane(addFresh, () => (this._dev?.saver?.photos || "").split("\n").map((l) => l.trim()).filter(Boolean)) : []) }); } }, this._t("Hinzufügen"))));
        changeRow();
        rows.push(this._row(this._t("Bild-URL"), { help: this._t("Einzelnes Bild aus dem Netz, z. B. eine Webcam") }, this._text("", { type: "url", placeholder: "https://…", add: true }, (x) => addLine(x))));
      } else {
        rows.push(this._group(this._t("Entitäten"), this._t("Bild- und Kamera-Entitäten, bis zu 8")));
        rows.push(...this._entList([...(v.photo_entities || [])], 8, ["image", "camera"], (x) => save({ photo_entities: x })));
        rows.push(this._ck(this._row(this._t("Anzeige"), { help: this._t("Im Wechsel: ein Bild nach dem anderen. Raster: alle gleichzeitig.") },
          this._pick(v.entity_layout || "cycle", [["cycle", this._t("Im Wechsel")], ["grid", this._t("Raster")]], (x) => save({ entity_layout: x }))), "entity_layout"));
        if (!grid) rows.push(interval());
        rows.push(this._ck(this._row(this._t("Bild aktualisieren"), { help: this._t("Kameras liefern ein Standbild; so oft wird ein neues geholt") }, num("entity_refresh", 2, 3600, 1, "s")), "entity_refresh"));
        rows.push(this._ck(this._row(this._t("Bildausschnitt"), { help: this._t("Füllen: Bild füllt die Fläche, Ränder werden abgeschnitten. Ganz zeigen: ganzes Bild, ggf. mit Rand.") },
          this._pick(v.photo_fit || "cover", [["cover", this._t("Füllen")], ["contain", this._t("Ganz zeigen")]], (x) => save({ photo_fit: x }))), "photo_fit"));
      }
      look.push(this._ck(this._row(this._t("Hinter Uhr und Texten"), { help: this._t("Damit Uhr und Texte auf hellen Fotos lesbar bleiben: getönte Kacheln hinter den Inhalten, ein weicher Verlauf (passt sich der Bildhelligkeit an) oder nichts") },
        this._pick(v.backdrop || "tiles", [["tiles", this._t("Kacheln")], ["scrim", this._t("Weicher Verlauf")], ["none", this._t("Keine")]], (x) => save({ backdrop: x }))), "backdrop"));
      // ab 2.4.7 (HP-120): Deckkraft fest wählbar (gilt auch für die Scheibe hinter der Analoguhr)
      if ((v.backdrop || "tiles") !== "none" || v.clock_backdrop) look.push(sub(this._ck(this._row(this._t("Deckkraft"), { help: this._t("Wie stark Kacheln, Verlauf und die Scheibe hinter der Uhr abdunkeln. Automatisch richtet sich nach der Helligkeit des Fotos.") },
        this._pick(String(v.backdrop_opacity ?? -1), [["-1", this._t("Automatisch")], ["20", "20 %"], ["40", "40 %"], ["60", "60 %"], ["80", "80 %"], ["100", "100 %"]], (x) => save({ backdrop_opacity: Number(x) }))), "backdrop_opacity")));
      // Bild sofort wechseln; unpassendes Pixabay-Bild dauerhaft aussortieren (wirkt nur bei laufendem Schoner)
      const next = (ban) => this._call({ type: "hapanel/config/saver_next", device_id: d.id, ban });
      // ab 3.1.0b4: Zeilen wie überall (Bezeichnung links, Bedienelement rechts) statt einer Knopfleiste
      if (!grid) tries.push(this._row(this._t("Aktuelles Bild"), null, this._el("button", { class: "t", onclick: () => next(false) }, this._t("Wechseln"))),
        pixabay ? this._row(this._t("Aktuelles Bild passt nicht"), this._t("Zeigt das aktuelle Pixabay-Bild nie wieder"), this._el("button", { class: "t", onclick: () => next(true) }, this._t("Nie wieder zeigen"))) : null);
      if (!grid) {
        chg.push(this._ck(this._row(this._t("Übergang"), { help: this._t("Überblenden, Überblenden mit langsamem Zoom (Ken Burns) oder harter Schnitt") },
          this._pick(v.photo_transition || "fade", [["fade", this._t("Überblenden")], ["kenburns", this._t("Überblenden + langsamer Zoom")], ["cut", this._t("Harter Schnitt")]], (x) => save({ photo_transition: x }))), "photo_transition"));
        if ((v.photo_transition || "fade") !== "cut") chg.push(sub(this._ck(this._row(this._t("Übergangsdauer"), null, num("transition_ms", 200, 5000, 100, "ms")), "transition_ms")));
      }
      // Pixabay-Schlüssel: ohne Schlüssel hier (sonst geht nichts), mit Schlüssel unter System › Zugänge (ab 3.2.9)
      // ab 3.2.9a15: Schlüssel steht unter System › HA-Panel-Seite; hier Eingabe nur, solange keiner hinterlegt ist, sonst Verknüpfung
      if (pixabay) rows.push(this._pixabay === true ? this._sub(this._row(this._t("Pixabay-API-Schlüssel"), { status: this._t("gespeichert, gilt für alle Displays") },
        this._el("button", { class: "t", onclick: () => this._goTo("system", "r:" + this._t("Pixabay-API-Schlüssel")) }, this._t("In System ändern")))) : this._pixabayRow());
      // ab 3.2.9 (Menüs neu): Abschnitte statt Kacheln
      const part = (title, list) => { const l = list.filter(Boolean); return l.length ? [this._el("h4", { class: "subh" }, title), ...l] : []; };
      const flat = [...rows, ...part(this._t("Bildwechsel"), chg), ...part(this._t("Lesbarkeit"), look),
        ...part(this._t("Am Display, solange der Schoner läuft"), tries)];
      photos = this._sec(this._card(this._t("Fotos"), null, ...flat), ["saver.photo_source", "saver.photos", "saver.photo_entities", "saver.entity_layout",
        "saver.entity_refresh", "saver.photo_fit", "saver.weather_source", "saver.photo_motifs", "saver.photo_season", "saver.motif_topics", "saver.ambient_topics", "saver.ambient_kind", "saver.ambient_weather", "saver.ambient_quality",
        "saver.change_timer", "saver.photo_interval", "saver.change_phase", "saver.change_weather", "saver.photo_transition", "saver.transition_ms", "saver.backdrop", "saver.backdrop_opacity"], this._t("Fotos"));
    }

    return [[content, page || photos], [inhalte, touchCard]];
  }

  // ab 0.61.0b8: Einstellungs-Knopf und Fenster je Schoner-Inhalt (ersetzt „Erweitert“ der Infos und die Karte „Anordnung“)

  // ab 3.2.9 (Menüs neu): flacher Abschnitt statt Klappbereich – Überschrift mit Symbol, darunter die Zeilen (wie die Karten der Seite)
  _exp(key, title, icon, rows) {
    const items = rows.filter(Boolean);
    if (!items.length) return null;
    return this._el("div", { class: "msec" }, this._el("div", { class: "msec-h" }, this._el("ha-icon", { icon }), this._el("span", {}, title)), ...items);
  }

  // ab 3.2.9: Gesten im Schoner im eigenen Fenster, je Richtung mit Symbol
  // Liste von Entitäten mit HA-Auswahl je Eintrag (ändern/entfernen) und leerer Auswahl zum Hinzufügen
  _entList(list, max, domains, onset) {
    // ab 3.2.0b3 (Int#63): Reihenfolge per ↑/↓ – die App zeigt die Liste in dieser Reihenfolge
    const move = (i, dir) => { const n = [...list]; [n[i], n[i + dir]] = [n[i + dir], n[i]]; onset(n); };
    const mv = (i, dir, label, sym) => list.length > 1 ? this._el("button", { class: "x mv", type: "button", disabled: i + dir < 0 || i + dir >= list.length,
      title: this._t(label), "aria-label": this._t(label), onclick: () => move(i, dir) }, sym) : null;
    const out = list.map((id, i) => this._el("div", { class: "erow" },
      this._entityPicker(id, { domains }, (x) => onset(x ? list.map((y, j) => (j === i ? x : y)) : list.filter((_, j) => j !== i))),
      mv(i, -1, "Nach oben", "↑"), mv(i, 1, "Nach unten", "↓"),
      this._el("button", { class: "x", title: this._t("Entfernen"), "aria-label": this._t("Entfernen"), onclick: () => onset(list.filter((_, j) => j !== i)) }, "✕")));
    if (list.length < max) out.push(this._el("div", { class: "erow" },
      this._entityPicker("", { domains, filter: (e) => !list.includes(e), label: this._t("Entität hinzufügen") }, (x) => { if (x) onset([...list, x]); })));
    return out;
  }

  _svBody(kind) {
    const d = this._dev;
    if (!d) return [];
    const v = d.saver || {};
    const save = (changes) => this._call({ type: "hapanel/config/saver", device_id: d.id, changes });
    const SLOT = [["tl", this._t("Oben links")], ["tc", this._t("Oben Mitte")], ["tr", this._t("Oben rechts")], ["ml", this._t("Mitte links")], ["c", this._t("Mitte")], ["mr", this._t("Mitte rechts")],
      ["bl", this._t("Unten links")], ["bc", this._t("Unten Mitte")], ["br", this._t("Unten rechts")]];
    const SIZE = [["s", this._t("Klein")], ["m", this._t("Mittel")], ["l", this._t("Groß")]];
    const def = v.content === "photos" ? "bl" : "c";
    const place = (e, label) => [
      this._ck(this._row(label ? this._t("{0}: Position", label) : this._t("Position"), { help: this._t("Raster 3×3. Gleiche Stelle = untereinander; Inhalte überlappen nie, zu große werden verkleinert.") },
        this._pick((v.positions || {})[e] || def, SLOT, (x) => save({ positions: { ...(v.positions || {}), [e]: x } }))), "positions"),
      this._ck(this._row(label ? this._t("{0}: Größe", label) : this._t("Größe"), null, this._pick((v.sizes || {})[e] || "m", SIZE, (x) => save({ sizes: { ...(v.sizes || {}), [e]: x } }))), "sizes")];
    const flags = (key, def2, item) => (v[key] || def2).includes(item);
    const flip = (key, def2, item, on, order) => save({ [key]: order.filter((x) => x === item ? on : (v[key] || def2).includes(x)) });
    const out = [];
    // ab 3.2.9a5: Elemente ohne eigene Zeile fürs Kopiermenü markieren (Schlüssel, Name)
    const tagEl = (el, key, label) => { if (el?.dataset) { el.dataset.ck = key; el.dataset.cl = label; } return el; };
    const clockDateRows = () => {
      const cd = v.clock_date || [];
      const pickOf = (opts) => opts.find((o) => cd.includes(o)) || "";
      const setPart = (opts, x) => save({ clock_date: [...cd.filter((p) => !opts.includes(p)), ...(x ? [x] : [])] });
      const WD = ["weekday-short", "weekday-long"], DY = ["day-numeric", "day-2-digit"], MO = ["month-numeric", "month-2-digit", "month-short", "month-long"], YR = ["year-numeric", "year-2-digit"];
      return [tagEl(this._group(this._t("Datum in der Uhr"), this._t("Wie bei der Uhr-Karte: Teile wählen, Reihenfolge und Trenner kommen aus der Sprache. Analog im Zifferblatt, digital unter der Uhrzeit.")), "clock_date", this._t("Datum in der Uhr")),
        this._row(this._t("Wochentag"), null, this._pick(pickOf(WD), [["", this._t("Aus")], ["weekday-short", this._t("Kurz")], ["weekday-long", this._t("Lang")]], (x) => setPart(WD, x))),
        this._row(this._t("Tag"), null, this._pick(pickOf(DY), [["", this._t("Aus")], ["day-numeric", "5"], ["day-2-digit", "05"]], (x) => setPart(DY, x))),
        this._row(this._t("Monat"), null, this._pick(pickOf(MO), [["", this._t("Aus")], ["month-numeric", "12"], ["month-short", this._t("Kurz")], ["month-long", this._t("Lang")]], (x) => setPart(MO, x))),
        this._row(this._t("Jahr"), null, this._pick(pickOf(YR), [["", this._t("Aus")], ["year-numeric", "2026"], ["year-2-digit", "26"]], (x) => setPart(YR, x)))];
    };
    if (kind === "clock") {
      out.push(this._exp("Inhalt", this._t("Inhalt"), "mdi:text-box-outline", [
        // ab 3.3.2a1: im Fenster der Benutzer-/Modus-Ebene der Wert der Ebene (_layerVal)
        ((lc) => (lc ? lc.mark : (r) => r)(this._ck(this._row(this._t("Art"), { help: v.clock === "clock_weather" && !v.weather ? this._t("Für Clock-Weather unter Wetter eine Wetter-Entität wählen.") : null,
          status: lc?.has ? this._t("Standard: {0}", this._clockStyles().find(([x]) => x === (v.clock || "digital"))?.[1] || v.clock || "digital") : null },
          this._pick(lc ? lc.val : (v.clock || "digital"), this._clockStyles(), (x) => (lc ? lc.set(x) : save({ clock: x })))), "clock")))(this._layerVal(d, "saver_clock", v.clock || "digital")),
        this._ck(this._row(this._t("Sekunden"), null, this._toggle(v.seconds, (on) => save({ seconds: on }))), "seconds"),
        this._ck(this._row(this._t("Datum"), { help: this._t("Aus: kein Datum, auch nicht in der Uhr.") }, this._toggle(v.date !== false, (on) => save({ date: on }))), "date"),
        // ab 1.2.0b2: Datum in der Uhr wie bei der Uhr-Karte (Teile, Reihenfolge nach Sprache); ab 3.1.5rc6 nur mit Datum an
        ...(v.date !== false ? clockDateRows() : [])]));
      // ab 0.64.0: concat gehört an die Zeilenliste, nicht an den Klappbereich (seit 0.63.0b5 öffnete sich das Uhr-Fenster nicht)
      // ab 3.1.5rc4 (HP-152): Schrift und Farbe der gezeichneten Uhren
      const ck = v.clock || "digital";
      const fixedCol = /^#[0-9a-fA-F]{6}$/.test(v.clock_color || "");
      const look = [
        !["analog", "wall", "word"].includes(ck) ? this._ck(this._row(this._t("Schrift"), null, this._select(v.clock_font || "system", [["system", this._t("System")], ["light", this._t("Leicht")], ["serif", this._t("Serifen")], ["mono", this._t("Monospace")], ["condensed", this._t("Schmal")], ["rounded", this._t("Gerundet")]], (x) => save({ clock_font: x }))), "clock_font") : null,
        this._ck(this._row(this._t("Farbe"), { help: ck === "bold" ? this._t("Automatisch: Farbverlauf aus dem Foto.") : null },
          this._pick(fixedCol ? "fixed" : "", [["", this._t("Automatisch")], ["fixed", this._t("Fest")]], (x) => save({ clock_color: x === "fixed" ? "#ffffff" : "" })),
          fixedCol ? this._el("input", { type: "color", value: v.clock_color, style: "margin-left:8px", onchange: (ev) => save({ clock_color: ev.target.value }) }) : null), "clock_color")];
      out.push(this._exp("Darstellung", this._t("Darstellung"), "mdi:palette-outline", (v.clock !== "analog"
        ? [["word", "wall"].includes(ck) ? null : this._ck(this._row(this._t("Zeitformat"), null, this._pick(v.time_format || "language", [["language", this._t("Wie Sprache")], ["24", this._t("24 Stunden")], ["12", this._t("12 Stunden")]], (x) => save({ time_format: x }))), "time_format"), ...look]
        : [this._ck(this._row(this._t("Zifferblatt"), null, this._pick(v.face_style || "numbers_upright", [["markers", this._t("Striche")], ["numbers_upright", this._t("Zahlen")], ["numbers", this._t("Zahlen (gedreht)")], ["roman", this._t("Römische Zahlen")], ["roman_upright", this._t("Römische Zahlen (aufrecht)")]], (x) => save({ face_style: x }))), "face_style"),
          this._ck(this._row(this._t("Markierungen"), null, this._pick(v.ticks || "minute", [["none", this._t("Keine")], ["quarter", this._t("Viertelstunden")], ["hour", this._t("Stunden")], ["minute", this._t("Minuten")]], (x) => save({ ticks: x }))), "ticks"),
          this._ck(this._row(this._t("Rand"), null, this._toggle(v.border !== false, (on) => save({ border: on }))), "border"),
          v.seconds ? this._ck(this._row(this._t("Sekundenzeiger"), null, this._pick(v.seconds_motion || "continuous", [["continuous", this._t("Gleitend")], ["tick", this._t("Springend")]], (x) => save({ seconds_motion: x }))), "seconds_motion") : null, ...look]
        ).concat(v.content === "photos" ? [this._ck(this._row(this._t("Fläche hinter der Uhr"), { help: this._t("Nur auf Fotos: analog eine runde Scheibe nur hinter dem Zifferblatt, digital eine getönte Fläche. Aus: Uhr frei mit Schatten.") },
          this._toggle(!!v.clock_backdrop, (on) => save({ clock_backdrop: on }))), "clock_backdrop")] : [])));
      out.push(this._exp("Anordnung", this._t("Anordnung"), "mdi:view-grid-outline", [...place("clock", this._t("Uhr")), ...(v.date !== false ? place("date", this._t("Datum")) : [])]));
    } else if (kind === "weather") {
      // ab 3.2.9: Wetter-Entität einmal in der Karte Bildschirmschoner
      if (!v.weather) out.push(this._el("div", { class: "muted" }, this._t("Wetter-Entität fehlt: oben in der Karte Bildschirmschoner wählen.")));
      // ab 3.1.4b6 (#58): lokale Wetterstation – eigene Sensoren haben Vorrang, die Wetter-Entität liefert weiter Zustand, Vorhersage und Fotos
      if (v.weather) {
        const st = this._hass.states;
        const dc = (e) => st[e]?.attributes?.device_class;
        const unit = (e) => String(st[e]?.attributes?.unit_of_measurement || "");
        const isTemp = (e) => dc(e) === "temperature" || /^°[CF]$/.test(unit(e));
        const isHum = (e) => dc(e) === "humidity" || (unit(e) === "%" && /humid|feucht/i.test(e));
        const isRain = (e) => e.startsWith("binary_sensor.") || dc(e) === "precipitation_intensity" || /\/h$/.test(unit(e));
        const stPick = (key, domains, filter, label) => tagEl(this._el("div", { class: "erow" },
          this._entityPicker(v[key] || "", { domains, filter, label }, (x) => save({ [key]: x }))), key, `${this._t("Wetterstation")} ${label}`);
        out.push(this._exp("Wetterstation", this._t("Wetterstation"), "mdi:home-thermometer-outline", [
          this._group(this._t("Eigene Sensoren"), this._t("Optional: Werte deiner Wetterstation statt des Wetterdienstes. Meldet der Regensensor trocken, zeigt der Schoner kein Regenwetter (und umgekehrt). Zustand, Vorhersage und Fotos kommen weiter von der Wetter-Entität.")),
          stPick("station_temperature", ["sensor"], isTemp, this._t("Temperatur")),
          stPick("station_humidity", ["sensor"], isHum, this._t("Luftfeuchte")),
          stPick("station_rain", ["binary_sensor", "sensor"], isRain, this._t("Regen"))]));
        out.push(this._exp("Anordnung", this._t("Anordnung"), "mdi:view-grid-outline", place("weather")));
      }
    } else if (kind === "entities") {
      const doms = ["calendar", "todo", "sensor", "binary_sensor", "media_player", "climate", "input_number", "input_boolean", "input_select", "input_text", "switch", "light", "cover", "lock", "person"];
      const list = [...(v.entities || [])];
      const el0 = this._entList(list, 8, doms, (x) => save({ entities: x }));
      tagEl(el0[0], "entities", this._t("Entitäten"));
      out.push(...el0);
      const EC = ["icon", "name", "state", "last_changed"];
      out.push(this._exp("Inhalt", this._t("Inhalt"), "mdi:text-box-outline", [["icon", this._t("Symbol")], ["name", this._t("Name")], ["state", this._t("Zustand")], ["last_changed", this._t("Zuletzt geändert")]].map(([k, l]) =>
        this._ck(this._row(l, null, this._toggle(flags("entity_content", ["name", "state"], k), (on) => flip("entity_content", ["name", "state"], k, on, EC))), "entity_content"))));
      // ab 2.4.7b6 (HP-121): Name je Entität wie bei der Kachelkarte; mehrzeilig
      const names = v.entity_names || {};
      const setName = (e, x) => { const nn = { ...names }; if (x === undefined || x === null || x === "" || (Array.isArray(x) && !x.length)) delete nn[e]; else nn[e] = x; save({ entity_names: nn }); };
      const nameRows = list.map((e) => this._el("div", { class: "erow" }, this._nameSel(e, names[e], (x) => setName(e, x))));
      tagEl(nameRows[0], "entity_names", this._t("Namen"));
      out.push(this._exp("Darstellung", this._t("Darstellung"), "mdi:palette-outline", [
        this._ck(this._row(this._t("Mehrzeilig"), { help: this._t("Name oben, Wert darunter, statt „Name: Wert“ in einer Zeile") }, this._toggle(!!v.entity_multiline, (on) => save({ entity_multiline: on }))), "entity_multiline"),
        ...(list.length ? [this._group(this._t("Namen"), this._t("Wie bei der Kachelkarte: Entität, Gerät, Bereich, Etage oder eigener Text. Leer = Name der Entität."))] : []),
        ...nameRows]));
      out.push(this._exp("Anordnung", this._t("Anordnung"), "mdi:view-grid-outline", place("entities")));
    } else if (kind === "agenda") {
      // ab 3.2.2b5: Termine & To-dos im Schoner (App ab 3.4.2b6); ab 3.2.9a5 entschlackt: Quellen, Anzeigezeit (nur was zu den
      // gewählten Quellen passt), je Quelle eine Zeile (Werte erst nach „Ändern“), Darstellung, Anordnung
      // ab 3.3.2a1: im Fenster der Benutzer-/Modus-Ebene die Listen der Ebene (_layerVal), sonst die des Standards
      const lcal = this._layerVal(d, "agenda_calendars", v.agenda_calendars || []), ltod = this._layerVal(d, "agenda_todos", v.agenda_todos || []);
      const cals = [...((lcal ? lcal.val : v.agenda_calendars) || [])], todos = [...((ltod ? ltod.val : v.agenda_todos) || [])];
      const showCal = cals.length > 0 || !todos.length, showTodo = todos.length > 0 || !cals.length;
      // ab 3.2.9a5: Auswahl zugeklappt (eine Zeile mit Zusammenfassung), „Ändern“ zeigt die Listen; ohne Auswahl gleich offen
      const srcOpen = this._agSrcEdit || (!cals.length && !todos.length);
      const srcSum = [cals.length ? this._t("{0} Kalender", cals.length) : null, todos.length ? this._t("{0} To-do-Listen", todos.length) : null].filter(Boolean).join(" · ") || this._t("Keine");
      const stdN = [(v.agenda_calendars || []).length ? this._t("{0} Kalender", v.agenda_calendars.length) : null,
        (v.agenda_todos || []).length ? this._t("{0} To-do-Listen", v.agenda_todos.length) : null].filter(Boolean).join(" · ") || this._t("Keine");
      const srcHead = this._ck(this._row(this._t("Gewählt"), lcal?.has || ltod?.has ? { status: this._t("Standard: {0}", stdN) } : null, this._el("span", { class: "val" }, srcSum),
        cals.length || todos.length ? this._el("button", { class: "t", type: "button", onclick: () => { this._agSrcEdit = !this._agSrcEdit; this._render(); } }, srcOpen ? this._t("Fertig") : this._t("Ändern")) : null),
        "agenda_calendars", "agenda_todos");
      srcHead.dataset.cl = this._t("Kalender und Listen");
      if (lcal || ltod) (lcal || ltod).mark(srcHead, lcal && ltod ? ltod : null);
      out.push(this._exp("Quellen", this._t("Kalender und Listen"), "mdi:calendar-multiple", [srcHead,
        ...(srcOpen ? [
          this._group(this._t("Kalender"), null),
          ...this._entList(cals, Infinity, ["calendar"], (x) => (lcal ? lcal.set(x) : save({ agenda_calendars: x }))),
          this._group(this._t("To-do-Listen"), null),
          ...this._entList(todos, Infinity, ["todo"], (x) => (ltod ? ltod.set(x) : save({ agenda_todos: x })))] : [])]));
      const dur = (m) => m === "all" ? this._t("Alle anstehenden") : m === 0 ? this._t("Aus") : m < 60 ? this._t("{0} Min.", m) : m < 1440 ? this._t("{0} Std.", m / 60) : m === 1440 ? this._t("1 Tag") : this._t("{0} Tage", m / 1440);
      const opts = (list, cur) => [...new Set([...list, cur])].filter((m) => m !== "all").sort((a, b) => a - b).map((m) => [String(m), dur(m)]);
      const BEFORE = [0, 15, 30, 60, 120, 180, 360, 720, 1440, 2880, 4320, 10080];
      const num = (x) => x === "all" ? "all" : Number(x);
      const before = v.agenda_before ?? 60, after = v.agenda_after ?? 0;
      out.push(this._exp("Anzeigezeit", this._t("Anzeigezeit"), "mdi:clock-start", [
        this._group(this._t("Wann Einträge erscheinen"), this._t("Ein Eintrag erscheint die eingestellte Zeit vor Beginn (Termin) bzw. Fälligkeit (To-do) und verschwindet nach dem Ende. Je Eintrag gilt eine eigene Zeile in der Beschreibung: [anzeige -1d +2h] oder [anzeige immer].")),
        this._ck(this._row(this._t("Vorher anzeigen"), null, this._select(String(before), [...opts(BEFORE, before), ["all", dur("all")]], (x) => save({ agenda_before: num(x) }))), "agenda_before"),
        this._ck(this._row(this._t("Nachher anzeigen"), null, this._select(String(after), opts([0, 15, 30, 60, 120, 360, 720, 1440], after), (x) => save({ agenda_after: Number(x) }))), "agenda_after"),
        ...(showCal ? [
        this._ck(this._row(this._t("Anzeigen bis"), { help: this._t("Ende: bis zum Ende des Termins plus „Nachher anzeigen“. Beginn: ab Beginn nur noch „Nachher anzeigen“.") },
          this._pick(v.agenda_until === "start" ? "start" : "end", [["end", this._t("Ende")], ["start", this._t("Beginn")]], (x) => save({ agenda_until: x }))), "agenda_until"),
        this._ck(this._row(this._t("Tage voraus"), { help: this._t("So weit voraus lädt der Schoner Termine. Mehr Tage nur für lange Vorlaufzeiten nötig.") },
          this._num(v.agenda_days_ahead ?? 7, { min: 1, max: 60, step: 1 }, (x) => save({ agenda_days_ahead: x }))), "agenda_days_ahead")] : []),
        ...(showTodo ? [
        this._ck(this._row(this._t("Überfällige behalten"), { help: this._t("Überfällige To-dos bleiben sichtbar, bis sie erledigt sind.") },
          this._toggle(v.agenda_keep_overdue !== false, (on) => save({ agenda_keep_overdue: on }))), "agenda_keep_overdue"),
        this._ck(this._row(this._t("To-dos ohne Datum"), { help: this._t("Aus: To-dos ohne Fälligkeit nur mit [anzeige immer] in der Beschreibung.") },
          this._toggle(v.agenda_todo_without_due === "show", (on) => save({ agenda_todo_without_due: on ? "show" : "hide" }))), "agenda_todo_without_due")] : [])]));
      const srcs = v.agenda_sources || {};
      const setSrc = (id, key, val) => {
        const all = { ...srcs }, o = { ...(all[id] || {}) };
        if (val === "" || val == null) delete o[key]; else o[key] = val;
        if (Object.keys(o).length) all[id] = o; else delete all[id];
        save({ agenda_sources: all });
      };
      const gen = (label) => ["", this._t("Allgemein ({0})", label)];
      const yes = (b) => b ? this._t("An") : this._t("Aus");
      const srcRows = [];
      for (const id of [...cals, ...todos]) {
        const o = srcs[id] || {}, cal = id.startsWith("calendar.");
        const name = this._hass?.states?.[id]?.attributes?.friendly_name || id;
        const cur = (k) => (o[k] === undefined || o[k] === null ? "" : String(o[k]));
        const bo = o.before ?? before, ao = o.after ?? after;
        const own = Object.keys(o).filter((k) => o[k] !== undefined && o[k] !== null).length;
        const isOpen = this._agOpen === id;
        srcRows.push(this._row(name, null, this._el("span", { class: "val" }, own ? this._t("{0} eigene Werte", own) : this._t("Allgemein")),
          this._el("button", { class: "t", type: "button", onclick: () => { this._agOpen = isOpen ? null : id; this._render(); } }, isOpen ? this._t("Fertig") : this._t("Ändern"))));
        if (!isOpen) continue;
        const at = srcRows.length;
        srcRows.push(
          this._row(this._t("Vorher anzeigen"), null, this._select(cur("before"),
            [gen(dur(before)), ...opts(BEFORE, typeof bo === "number" ? bo : before), ["all", dur("all")]], (x) => setSrc(id, "before", x === "" ? "" : num(x)))),
          this._row(this._t("Nachher anzeigen"), null, this._select(cur("after"),
            [gen(dur(after)), ...opts([0, 15, 30, 60, 120, 360, 720, 1440], ao)], (x) => setSrc(id, "after", x === "" ? "" : Number(x)))));
        if (cal) srcRows.push(
          this._row(this._t("Anzeigen bis"), null, this._select(cur("until"),
            [gen(v.agenda_until === "start" ? this._t("Beginn") : this._t("Ende")), ["end", this._t("Ende")], ["start", this._t("Beginn")]], (x) => setSrc(id, "until", x))),
          this._row(this._t("Tage voraus"), null, this._select(cur("days_ahead"),
            [gen(String(v.agenda_days_ahead ?? 7)), ...[...new Set([1, 3, 7, 14, 30, 60, o.days_ahead].filter(Boolean))].sort((a, b) => a - b).map((n) => [String(n), String(n)])],
            (x) => setSrc(id, "days_ahead", x === "" ? "" : Number(x)))));
        else srcRows.push(
          this._row(this._t("Überfällige behalten"), null, this._select(cur("keep_overdue"),
            [gen(yes(v.agenda_keep_overdue !== false)), ["true", this._t("An")], ["false", this._t("Aus")]], (x) => setSrc(id, "keep_overdue", x === "" ? "" : x === "true"))),
          this._row(this._t("To-dos ohne Datum"), null, this._select(cur("todo_without_due"),
            [gen(yes(v.agenda_todo_without_due === "show")), ["show", this._t("An")], ["hide", this._t("Aus")]], (x) => setSrc(id, "todo_without_due", x))));
        srcRows.slice(at).forEach((r) => this._sub(r));
      }
      if (srcRows.length) {
        srcRows[0].dataset.ck = "agenda_sources"; srcRows[0].dataset.cl = this._t("Je Kalender / Liste");
        out.push(this._exp("Je Kalender / Liste", this._t("Je Kalender / Liste"), "mdi:tune-variant", [
        this._group(this._t("Eigene Werte"), this._t("Jeder Kalender und jede To-do-Liste übernimmt die Werte aus „Anzeigezeit“. Hier kannst du sie je Quelle ändern, z. B. „Alle anstehenden“ für eine Routinen-Liste.")),
          ...srcRows]));
      }
      out.push(this._exp("Darstellung", this._t("Darstellung"), "mdi:palette-outline", [
        this._ck(this._row(this._t("Aussehen"), { help: this._t("Liste nach Tagen: Tagesüberschrift, Uhrzeit links, Kalenderfarbe als Strich. Kacheln: je Eintrag eine eigene Kachel mit Farbkante. Zeitleiste: Linie mit Punkten und Markierung „jetzt“.") },
          this._select(["list", "tiles", "timeline"].includes(v.agenda_style) ? v.agenda_style : "list",
            [["list", this._t("Liste nach Tagen")], ["tiles", this._t("Kacheln")], ["timeline", this._t("Zeitleiste")]], (x) => save({ agenda_style: x }))), "agenda_style"),
        this._ck(this._row(this._t("Höchstens"), { help: this._t("So viele Einträge zeigt der Schoner höchstens, überfällige zuerst, dann nach Zeit.") },
          this._num(v.agenda_max ?? 5, { min: 1, max: 10, step: 1 }, (x) => save({ agenda_max: x }))), "agenda_max"),
        this._ck(this._row(this._t("Beim Antippen"), { help: this._t("Details: Pop-up mit Zeit, Kalender, Ort und Beschreibung, bei To-dos mit „Erledigt“. Karte: Kalender- bzw. To-do-Listen-Karte als Pop-up. Nichts: Antippen beendet nur den Schoner.") },
          this._select(["details", "card", "none"].includes(v.agenda_tap) ? v.agenda_tap : "details",
            [["details", this._t("Details")], ["card", this._t("Karte")], ["none", this._t("Nichts")]], (x) => save({ agenda_tap: x }))), "agenda_tap")]));
      out.push(this._exp("Anordnung", this._t("Anordnung"), "mdi:view-grid-outline", place("agenda")));
    } else if (kind === "media") {
      const list = [...(v.media || [])];
      // ab 3.2.9a3: Umschalter – jede Einstellung genau einer Ansicht zugeordnet; ab 3.2.9a6 drei Reiter:
      // Beide (Player, Inhalt), Widget (Anordnung), Große Ansicht „Wiedergabe läuft“ (Einschalten, Darstellung, Anordnung)
      const tab = ["widget", "big"].includes(this._mediaTab) ? this._mediaTab : "both";
      out.push(this._el("div", { class: "mtab" }, this._seg(tab, [["both", this._t("Beide")], ["widget", this._t("Widget")], ["big", this._t("Große Ansicht")]], (x) => { this._mediaTab = x; this._render(); })));
      const src = [];
      const MC = ["title", "artist", "album", "app"];
      const content = [["title", this._t("Titel")], ["artist", this._t("Künstler")], ["album", this._t("Album")], ["app", this._t("App / Quelle")]].map(([k, l]) =>
        this._ck(this._row(l, null, this._toggle(flags("media_content", ["title", "artist"], k), (on) => flip("media_content", ["title", "artist"], k, on, MC))), "media_content"));
      // ab 3.2.5b2 (App ab 3.4.5b7): Quelle (Radiosender, Playlist, Album) am Cover von „Wiedergabe läuft“ – Art, Position, Rand
      if (v.music_view) {
        src.push(this._ck(this._row(this._t("Radio, Playlist, Album"), { help: this._t("Nur in „Wiedergabe läuft“: Radiosender, Playlist oder Album am Cover. Tippen öffnet „Medien durchsuchen“ genau dort (bei Music Assistant den Sender, die laufende Playlist oder das Album).") },
          this._toggle(!!v.music_source, (on) => save({ music_source: on }))), "music_source"));
        if (v.music_source) {
          // ohne HOMEii Flow Engine kennt HA die laufende Playlist nicht (Music Assistant gibt die Herkunft nicht weiter)
          if (!(this._hass?.config?.components || []).includes("homeii_flow"))
            src.push(this._el("div", { class: "warn" }, this._t("Ohne die HOMEii Flow Engine kann HA Panel die laufende Playlist nicht erkennen: Tippen öffnet dann die Liste aller Playlists. Radiosender und Alben gehen auch ohne.")));
          const pos = [["top_start", this._t("Oben links")], ["top_center", this._t("Oben Mitte")], ["top_end", this._t("Oben rechts")],
            ["bottom_start", this._t("Unten links")], ["bottom_center", this._t("Unten Mitte")], ["bottom_end", this._t("Unten rechts")]];
          src.push(this._ck(this._row(this._t("Anzeigen als"), { help: this._t("Badge: Symbol und Name. Mini-Cover: Bild des Radiosenders oder der Playlist, aber nur, wenn es ein anderes ist als das Cover des Titels. Bei Alben, gleichem Bild oder ohne Bild bleibt das Badge."), status: v.music_source_style === "cover" ? this._t("nur Radio und Playlist") : null },
            this._select(v.music_source_style || "badge", [["badge", this._t("Badge")], ["cover", this._t("Mini-Cover")]], (x) => save({ music_source_style: x }))), "music_source_style"));
          src.push(this._ck(this._row(this._t("Position am Cover"), null,
            this._select(v.music_source_pos || "bottom_start", pos, (x) => save({ music_source_pos: x }))), "music_source_pos"));
          src.push(this._ck(this._row(this._t("Auf dem Rand"), { help: this._t("Mittig auf dem oberen bzw. unteren Rand des Covers statt innen.") },
            this._toggle(!!v.music_source_edge, (on) => save({ music_source_edge: on }))), "music_source_edge"));
        }
      }
      // ab 3.1.5rc2 (HP-149): Ansicht „Wiedergabe läuft“ (großes Cover, Fortschritt, Tasten) und Auto-Ein bei Wiedergabe
      const music = [this._ck(this._row(this._t("Ansicht „Wiedergabe läuft“"), { help: list.length ? this._t("Während der Wiedergabe zeigt der Schoner großes Cover, Titel, Fortschritt und Tasten statt Foto. Uhr und Wetter bleiben klein oben.") : this._t("Erst oben eine Wiedergabe-Entität wählen.") },
        this._toggle(!!v.music_view && list.length > 0, (on) => save({ music_view: on }))), "music_view")];
      if (v.music_view && list.length) music.push(this._ck(this._row(this._t("Bei Wiedergabe automatisch einschalten"), { help: this._t("Startet der Schoner, sobald die Wiedergabe beginnt – nur wenn das Display mindestens 10 s nicht berührt wurde und eingeschaltet ist.") },
        this._toggle(!!v.music_auto, (on) => save({ music_auto: on }))), "music_auto"));
      // ab 3.1.5rc6: welche Wiedergabe-Entitäten „Wiedergabe läuft“ auslösen (leer = alle); die letzte bleibt an
      const me = (v.music_entities || []).filter((e) => list.includes(e));
      const trig = me.length ? me : list;
      if (v.music_view && list.length > 1) {
        music.push(this._group(this._t("Auslösen durch"), this._t("Nur diese Wiedergabe-Entitäten zeigen „Wiedergabe läuft“ und schalten den Schoner automatisch ein. Die übrigen erscheinen weiter klein im Schoner.")));
        for (const e of list) {
          const on = trig.includes(e);
          music.push(this._ck(this._row(this._hass?.states?.[e]?.attributes?.friendly_name || e, null, this._toggle(on, (x) => {
            const next = list.filter((y) => (y === e ? x : trig.includes(y)));
            save({ music_entities: next.length === list.length ? [] : next });
          }, on && trig.length === 1)), "music_entities"));
        }
      }
      // ab 3.1.7b2: nur bei bestimmten Apps (z. B. Apple TV: Musik, Spotify) – Auswahl aus app_name/source/source_list der Player
      if (v.music_view && list.length) {
        const apps = v.music_apps || [];
        const seen = new Map();
        const add = (a) => { const t = String(a || "").trim(); if (t && !seen.has(t.toLowerCase())) seen.set(t.toLowerCase(), t); };
        apps.forEach(add);
        for (const e of trig) {
          const at = this._hass?.states?.[e]?.attributes || {};
          add(at.app_name); add(at.source); (Array.isArray(at.source_list) ? at.source_list : []).forEach(add);
        }
        const opts = [...seen.values()].sort((a, b) => a.localeCompare(b)).map((a) => [a, a]);
        music.push(this._ck(this._row(this._t("Nur bei Apps"), { help: this._t("„Wiedergabe läuft“ erscheint nur, wenn auf dem Player eine dieser Apps läuft (z. B. Apple TV: Musik, Spotify). Aus = bei jeder Wiedergabe.") },
          this._toggle(apps.length > 0, (on) => {
            if (!on) { save({ music_apps: [] }); return; }
            const now = trig.map((e) => this._hass?.states?.[e]?.attributes?.app_name || this._hass?.states?.[e]?.attributes?.source).filter(Boolean);
            const first = now.length ? now : opts.slice(0, 1).map(([a]) => a);
            if (first.length) save({ music_apps: [...new Set(first)] });
          }, !apps.length && !opts.length)), "music_apps"));
        if (apps.length) music.push(this._sub(this._ck(this._row(this._t("Apps"), null, this._multi("music-apps", apps, opts, (x) => save({ music_apps: x }))), "music_apps")));
      }
      const onEnd = music.length; let lookEnd = -1;
      // ab 3.1.6b1: Hintergrund Farbverlauf aus dem Cover oder Foto/Wetteranimation des Schoners hinter Glas
      if (v.music_view && list.length) {
        const bg = v.music_bg === "photo" ? "photo" : "cover";
        music.push(this._ck(this._row(this._t("Hintergrund"), { help: this._t("Cover-Farbe: ruhiger Verlauf aus der Farbe des Covers. Schoner-Foto: Foto und Wetteranimation des Schoners hinter einer Glasscheibe.") },
          this._pick(bg, [["cover", this._t("Cover-Farbe")], ["photo", this._t("Schoner-Foto")]], (x) => save({ music_bg: x }))), "music_bg"));
        // ab 3.1.6b5: ohne Cover wahlweise Schoner-Foto hinter Glas
        if (bg === "cover") music.push(this._sub(this._ck(this._row(this._t("Ohne Cover: Schoner-Foto"), { help: this._t("Hat die Wiedergabe kein Cover, scheinen Foto und Wetteranimation des Schoners hinter Glas durch statt des dunklen Grunds.") },
          this._toggle(!!v.music_no_cover_photo, (on) => save({ music_no_cover_photo: on }))), "music_no_cover_photo")));
        if (bg === "photo" || v.music_no_cover_photo) music.push(this._sub(this._ck(this._row(this._t("Glas abdunkeln"), { help: this._t("Höher = Schrift besser lesbar, Foto dunkler") },
          this._num(v.music_glass ?? 40, { min: 0, max: 90, step: 10, unit: "%" }, (x) => save({ music_glass: x }))), "music_glass")));
        // ab 3.1.7b3: Cover-Farbverlauf zusätzlich über dem Foto
        if (bg === "photo") music.push(this._sub(this._ck(this._row(this._t("Cover-Verlauf"), { help: this._t("Farbverlauf aus dem Cover über dem Foto. 0 % = aus.") },
          this._num(v.music_photo_tint ?? 0, { min: 0, max: 100, step: 10, unit: "%" }, (x) => save({ music_photo_tint: x }))), "music_photo_tint")));
        // ab 3.1.6b5: Uhr und Wetter je an eigener Position (gleiche Position = untereinander)
        const pos = [["top_start", this._t("Oben links")], ["top_center", this._t("Oben Mitte")], ["top_end", this._t("Oben rechts")],
          ["bottom_start", this._t("Unten links")], ["bottom_center", this._t("Unten Mitte")], ["bottom_end", this._t("Unten rechts")]];
        lookEnd = music.length;
        music.push(this._ck(this._row(this._t("Position Uhr"), { help: this._t("Gleiche Position wie das Wetter: Uhr und Wetter stehen untereinander.") },
          this._select(v.music_clock_pos || "top_center", pos, (x) => save({ music_clock_pos: x }))), "music_clock_pos"));
        if (v.weather) music.push(this._ck(this._row(this._t("Position Wetter"), null,
          this._select(v.music_weather_pos || "top_center", pos, (x) => save({ music_weather_pos: x }))), "music_weather_pos"));
        // ab 3.2.5 (App ab 3.4.5, HP-155): Lage der Live-Badges und Quelle (Radiosender/Playlist) am Cover
        music.push(this._ck(this._row(this._t("Position Live-Badges"), { help: this._t("Wo laufende Live-Aktivitäten als Badges stehen, solange „Wiedergabe läuft“ zu sehen ist. Uhr, Wetter und Cover weichen aus.") },
          this._select(v.music_badges_pos || "top", [["top", this._t("Oberer Rand")], ["bottom", this._t("Unterer Rand")], ["below_clock", this._t("Unter Uhr und Wetter")]], (x) => save({ music_badges_pos: x }))), "music_badges_pos"));
        // ab 3.3.0a5: Symbol „Am Display“ auch in der großen Ansicht (Standard aus); ab 3.3.1a1 eingestellt in Benutzer und Modi › Am Display
        music.push(this._whoLink(d, "music"));
      }
      const cover = this._ck(this._row(this._t("Cover anzeigen"), { help: this._t("Gilt für Widget und große Ansicht, ebenso Titel, Künstler, Album und App.") }, this._toggle(v.media_cover !== false, (on) => save({ media_cover: on }))), "media_cover");
      if (tab === "both") {
        const lm = this._layerVal(d, "saver_media", list);
        const ml = this._entList(lm ? [...(lm.val || [])] : list, 4, ["media_player"], (x) => (lm ? lm.set(x) : save({ media: x })));
        tagEl(ml[0], "media", this._t("Entitäten"));
        const pn = (a) => (a || []).map((e) => this._hass?.states?.[e]?.attributes?.friendly_name || e).join(", ") || this._t("Keine");
        if (lm?.has) ml.unshift(lm.mark(this._row(this._t("Anders als Standard"), { status: this._t("Standard: {0}", pn(list)) })));
        out.push(this._exp("Player", this._t("Entitäten"), "mdi:speaker", ml));
        out.push(this._exp("Inhalt", this._t("Inhalt"), "mdi:text-box-outline", [...content, cover]));
      } else if (tab === "widget") {
        // „Wiedergabe läuft“ deckt den ganzen Schoner ab: dann erscheint das Widget nur ohne laufende Wiedergabe – Hinweis, Anordnung bleibt
        if (v.music_view && list.length && trig.length === list.length) out.push(this._el("div", { class: "muted" }, this._t("Alle Player zeigen die große Ansicht. Das Widget erscheint nur, wenn nichts spielt.")));
        out.push(this._exp("Anordnung", this._t("Anordnung"), "mdi:view-grid-outline", place("media")));
      } else {
        // music: [0, onEnd) Einschalten, [onEnd, lookEnd) Darstellung, ab lookEnd Positionen
        const end = lookEnd >= 0 ? lookEnd : music.length;
        const look = music.slice(onEnd, end), posRows = music.slice(end);
        out.push(this._exp("Einschalten", this._t("Einschalten"), "mdi:play-circle-outline", music.slice(0, onEnd)));
        if (v.music_view && list.length) {
          out.push(this._exp("Darstellung", this._t("Darstellung"), "mdi:palette-outline", [...look, ...src]));
          out.push(this._exp("Anordnung", this._t("Anordnung"), "mdi:view-grid-outline", posRows));
        }
      }
    }
    return out;
  }

  /** ab 0.61.0b5: Pixabay-Schlüssel (für alle Displays), Prüfung beim Speichern. */
  // ab 3.1.7b1: Schoner-Vorschau – Bild vom Display mit dessen Werten, Varianten nur für die Vorschau
  _saverPreview(d, preset = {}) {
    this._sp = { dev: d.id, content: "", music: "", photo_source: "", weather_source: "", weather: "", phase: "", img: null, note: null, err: null, loading: false, seq: 0, ...preset };
    this._openModal({ title: this._t("Vorschau des Schoners"), wide: true, body: () => this._spBody() });
    this._spLoad();
  }

  async _spLoad() {
    const sp = this._sp;
    if (!sp) return;
    const seq = ++sp.seq;
    sp.loading = true; sp.err = null; this._render();
    const msg = { type: "hapanel/config/saver_preview", device_id: sp.dev };
    for (const k of ["content", "photo_source", "weather_source", "weather", "phase"]) if (sp[k]) msg[k] = sp[k];
    if (sp.music) msg.music_view = sp.music === "on";
    try { const r = await this._hass.callWS(msg); if (seq !== sp.seq) return; sp.img = r.image; sp.note = r.note; }
    catch (e) { if (seq !== sp.seq) return; sp.err = e.message || String(e); sp.img = null; }
    if (this._sp === sp) { sp.loading = false; this._render(); }
  }

  _spBody() {
    const sp = this._sp;
    if (!sp) return [];
    const d = this._data?.displays.find((x) => x.id === sp.dev);
    const v = d?.saver || {};
    const set = (k, x) => { sp[k] = x; this._spLoad(); };
    const asSet = (cur) => [["", this._t("Wie eingestellt ({0})", cur)]];
    const CN = { clock: this._t("Uhr und Infos"), photos: this._t("Fotos mit Uhr") };
    const SN = { weather: this._t("Wetter"), motif: this._t("Motiv"), own: this._t("Eigene"), entities: this._t("Bildentitäten"), ambient: this._t("Ambient") };
    const content = sp.content || v.content || "clock";
    const src = sp.photo_source || v.photo_source || "weather";
    const rows = [this._el("div", { class: "muted" }, this._t("Bild vom Display, mit dessen Einstellungen. Die Auswahl hier gilt nur für die Vorschau und wird nicht gespeichert."))];
    rows.push(this._row(this._t("Inhalt"), null, this._select(sp.content, [...asSet(CN[v.content] || v.content), ["clock", CN.clock], ["photos", CN.photos]], (x) => set("content", x))));
    // „Wiedergabe läuft“ deckt alles ab, solange etwas spielt – für die Vorschau abschaltbar
    if (v.music_view) rows.push(this._row(this._t("Wiedergabe läuft"), null, this._select(sp.music, [["", this._t("Wie eingestellt ({0})", this._t("an"))], ["off", this._t("Ausblenden")]], (x) => set("music", x))));
    if (content === "photos") {
      rows.push(this._row(this._t("Fotoquelle"), null, this._select(sp.photo_source, [...asSet(SN[v.photo_source || "weather"]), ...Object.entries(SN)], (x) => set("photo_source", x))));
      if (src === "weather") rows.push(this._row(this._t("Wetterfotos"), null, this._select(sp.weather_source, [...asSet(v.weather_source === "pixabay" ? "Pixabay" : "HA-Panel"), ["repo", "HA-Panel"], ["pixabay", "Pixabay"]], (x) => set("weather_source", x))));
    }
    const W = [["", this._t("Echtes Wetter")], ["sunny", this._t("Sonnig")], ["clear-night", this._t("Klare Nacht")], ["partlycloudy", this._t("Teilweise bewölkt")],
      ["cloudy", this._t("Bewölkt")], ["fog", this._t("Nebel")], ["windy", this._t("Windig")], ["rainy", this._t("Regen")], ["pouring", this._t("Starkregen")],
      ["lightning", this._t("Gewitter")], ["lightning-rainy", this._t("Gewitter mit Regen")], ["snowy", this._t("Schnee")], ["snowy-rainy", this._t("Schneeregen")], ["hail", this._t("Hagel")]];
    const P = [["", this._t("Echte Tageszeit")], ["twilight_am", this._t("Morgendämmerung")], ["sunrise", this._t("Sonnenaufgang")], ["day", this._t("Tag")],
      ["sunset", this._t("Sonnenuntergang")], ["twilight_pm", this._t("Abenddämmerung")], ["night", this._t("Nacht")]];
    if (content === "photos" && src === "weather") rows.push(this._row(this._t("Wetter"), null, this._select(sp.weather, W, (x) => set("weather", x))));
    if (content === "photos" && src !== "entities") rows.push(this._row(this._t("Tageszeit der Fotos"), null, this._select(sp.phase, P, (x) => set("phase", x))));
    rows.push(this._row(this._t("Neu zeichnen"), null, this._el("button", { class: "t", disabled: sp.loading, onclick: () => this._spLoad() }, this._t("Aktualisieren"))));
    if (sp.note === "running") rows.push(this._el("div", { class: "muted" }, this._t("Der Schoner läuft gerade am Display. Diese App-Version schickt dann nur ein Bild vom Bildschirm, die Auswahl wirkt nicht – ab App 3.3.8 wirkt sie auch bei laufendem Schoner.")));
    if (sp.note === "timeout") rows.push(this._el("div", { class: "muted" }, this._t("Das Foto war nach 15 Sekunden noch nicht geladen – das Bild zeigt den Stand bis dahin.")));
    if (sp.err) rows.push(this._el("div", { class: "err" }, /timeout|No answer/i.test(sp.err) ? this._t("Keine Antwort vom Display. Die Vorschau braucht App 3.3.8 oder neuer.") : this._t("Fehler: {0}", sp.err)));
    const frame = this._el("div", { class: `sp-frame${sp.loading ? " busy" : ""}` },
      sp.img ? this._el("img", { src: sp.img, alt: this._t("Vorschau des Schoners") }) : this._el("div", { class: "muted" }, sp.loading ? this._t("Display zeichnet …") : "–"),
      sp.loading && sp.img ? this._el("div", { class: "sp-busy" }, this._t("Display zeichnet …")) : null);
    rows.push(frame);
    return rows;
  }

  // ab 3.1.7b1: Vorschau der Schonerfotos (Quelle wie am Display) mit Schlagworten und Wetteranimation
  _photoPreview(d) {
    const v = d.saver || {};
    const src = v.photo_source === "motif" ? "motif" : v.weather_source === "pixabay" ? "pixabay" : "repo";
    const real = v.weather ? this._hass.states[v.weather]?.state : null;
    const sun = this._hass.states["sun.sun"]?.state;
    // Startwert: echtes Wetter und Tageszeit am Display
    this._pv = { dev: d.id, src, cond: real && real !== "unavailable" && real !== "unknown" ? real : src === "repo" ? "" : "sunny",
      phase: sun === "below_horizon" ? "night" : "day", res: null, err: null, loading: false };
    this._openModal({ title: this._t("Vorschau der Fotos"), wide: true, body: () => this._pvBody() });
    this._pvLoad();
  }

  async _pvLoad() {
    const pv = this._pv;
    if (!pv) return;
    const key = `${pv.src}|${pv.cond}|${pv.phase}`;
    if (pv.loaded === key) return;
    pv.loading = true; pv.err = null; pv.loaded = key; this._render();
    try {
      pv.res = await this._hass.callWS({ type: "hapanel/config/photo_preview", device_id: pv.dev, source: pv.src,
        condition: pv.cond || "sunny", phase: pv.phase });
    } catch (e) { pv.err = e.message || String(e); pv.res = null; }
    if (this._pv === pv) { pv.loading = false; this._render(); }
  }

  _pvBody() {
    const pv = this._pv;
    if (!pv) return [];
    const d = this._data?.displays.find((x) => x.id === pv.dev);
    const v = d?.saver || {};
    const W = [["sunny", this._t("Sonnig")], ["clear-night", this._t("Klare Nacht")], ["partlycloudy", this._t("Teilweise bewölkt")],
      ["cloudy", this._t("Bewölkt")], ["fog", this._t("Nebel")], ["windy", this._t("Windig")], ["rainy", this._t("Regen")], ["pouring", this._t("Starkregen")],
      ["lightning", this._t("Gewitter")], ["lightning-rainy", this._t("Gewitter mit Regen")], ["snowy", this._t("Schnee")], ["snowy-rainy", this._t("Schneeregen")], ["hail", this._t("Hagel")]];
    const P = [["twilight_am", this._t("Morgendämmerung")], ["sunrise", this._t("Sonnenaufgang")], ["day", this._t("Tag")],
      ["sunset", this._t("Sonnenuntergang")], ["twilight_pm", this._t("Abenddämmerung")], ["night", this._t("Nacht")]];
    const WN = Object.fromEntries(W), PN = { ...Object.fromEntries(P), dawn: this._t("Morgen"), dusk: this._t("Abend") };
    const set = (k, x) => { pv[k] = x; this._pvLoad(); };
    const filters = [];
    if (pv.src !== "motif") filters.push(this._row(this._t("Wetter"), null, this._select(pv.cond, [...(pv.src === "repo" ? [["", this._t("Alle")]] : []), ...W], (x) => set("cond", x))));
    if (pv.src !== "repo" && (pv.src === "pixabay" || v.change_phase)) filters.push(this._row(this._t("Tageszeit der Fotos"), null, this._select(pv.phase, P, (x) => set("phase", x))));
    const KIND = { weather: this._t("Wetter"), phase: this._t("Tageszeit der Fotos"), season: this._t("Jahreszeit"), zone: this._t("Region"), motif: this._t("Motiv") };
    const SEASON = { spring: this._t("Frühling"), summer: this._t("Sommer"), autumn: this._t("Herbst"), winter: this._t("Winter") };
    const ZONE = { tropical: this._t("Tropen"), subtropical: this._t("Subtropen"), temperate: this._t("Gemäßigte Zone"), polar: this._t("Polargebiet") };
    const SRCN = { repo: this._t("HA-Panel-Fotos"), pixabay: "Pixabay", motif: this._t("Motiv") + " (Pixabay)" };
    const out = [this._el("div", { class: "muted" }, this._t("Quelle: {0}. Dieselbe Auswahl wie am Display; Schlagworte farbig nach dem Grund, warum das Foto passt.", SRCN[pv.src])), ...filters];
    const res = pv.res;
    if (pv.src !== "repo" && res?.local && (res.season || res.zone)) out.push(this._el("div", { class: "pv-ctx" },
      this._el("span", { class: "pv-tag k-season" }, `${this._t("Jahreszeit")}: ${res.season ? SEASON[res.season] : "–"}`),
      this._el("span", { class: "pv-tag k-zone" }, `${this._t("Region")}: ${ZONE[res.zone] || res.zone}`)));
    // ab 3.2.6b1 (HP-156): statt der alten Wiki-Aufnahme der Wetteranimation zeichnet das Display selbst –
    // öffnet die Schoner-Vorschau mit diesem Wetter und dieser Tageszeit (aktueller Stand, eigene Fotos)
    if (d) out.push(this._row(this._t("So sieht es am Display aus"),
      { help: this._t("Das Display zeichnet den Schoner mit diesem Wetter, dieser Tageszeit und einem dieser Fotos, mit bewegtem Wetter und Glasscheibe wie eingestellt.") },
      this._el("button", { class: "t", disabled: !d.online, title: d.online ? "" : this._t("Nicht verfügbar: Display getrennt."), onclick: () => this._pvOnDisplay(d) }, this._t("Am Display ansehen"))));
    if (pv.loading) out.push(this._el("div", { class: "muted" }, this._t("Lädt …")));
    else if (pv.err) out.push(this._el("div", { class: "err" }, this._t("Fehler: {0}", pv.err)));
    if (!res || pv.loading) return out;
    let photos = res.photos || [];
    if (pv.src === "repo" && pv.cond) photos = photos.filter((p) => p.conditions.includes(pv.cond) || (!p.conditions.length));
    out.push(this._el("div", { class: "muted" }, this._t("{0} Fotos", String(photos.length))));
    if (!photos.length) out.push(this._el("div", { class: "muted" }, this._t("Keine passenden Fotos. Am Display kommt dann die nächstgröbere Auswahl.")));
    const tag = (text, kind) => this._el("span", { class: `pv-tag k-${kind}`, title: KIND[kind] || "" }, text);
    const cards = photos.map((p) => {
      let tags;
      if (pv.src === "repo") tags = [...(p.conditions.length ? p.conditions.filter((c) => WN[c]).map((c) => tag(WN[c], "weather")) : [tag(this._t("Jedes Wetter"), "weather")]),
        ...p.phases.map((x) => tag(PN[x] || x, "phase")), ...(p.glass ? [tag(v.weather_fx === false ? this._t("Tropfen auf Glas") : this._t("Nur ohne bewegtes Wetter"), "other")] : [])];
      else tags = (p.tags || []).slice(0, 10).map(([t, k]) => tag(t, k));
      const foot = pv.src === "repo" ? this._el("span", { class: "muted" }, p.name)
        : this._el("span", { class: "muted" }, this._el("a", { href: p.link, target: "_blank", rel: "noopener noreferrer" }, `© ${p.by}`));
      const ban = pv.src === "repo" ? null : this._el("button", { class: "t", title: this._t("Zeigt das Foto nie wieder"), onclick: async () => {
        await this._hass.callWS({ type: "hapanel/config/photo_ban", url: p.url });
        pv.res.photos = pv.res.photos.filter((x) => x.url !== p.url); this._render(); } }, this._t("Nie wieder"));
      return this._el("div", { class: "pv-card" }, this._el("img", { src: p.thumb || p.url, loading: "lazy", alt: "" }),
        this._el("div", { class: "pv-tags" }, ...tags), this._el("div", { class: "pv-foot" }, foot, ban));
    });
    out.push(this._el("div", { class: "pv-legend" }, ...Object.entries(KIND).filter(([k]) => pv.src !== "repo" || k === "weather" || k === "phase")
      .map(([k, l]) => tag(l, k))));
    out.push(this._el("div", { class: "pv-grid" }, ...cards));
    return out;
  }

  // ab 3.2.6b1 (HP-156): von der Foto-Vorschau in die Schoner-Vorschau, Auswahl übernommen (nur für die Vorschau)
  _pvOnDisplay(d) {
    const pv = this._pv;
    if (!pv) return;
    const v = d.saver || {};
    const preset = { content: v.content === "photos" ? "" : "photos", music: v.music_view ? "off" : "" };
    if (pv.src === "motif") preset.photo_source = "motif";
    else Object.assign(preset, { photo_source: "weather", weather_source: pv.src === "pixabay" ? "pixabay" : "repo", weather: pv.cond || "" });
    if (pv.src !== "repo" || v.change_phase) preset.phase = pv.phase || "";
    this._saverPreview(d, preset);
  }

  _pixabayRow(label) {
    if (this._pixabay === undefined) {
      this._pixabay = null;
      this._hass.callWS({ type: "hapanel/config/pixabay" }).then((r) => { this._pixabay = !!r.set; this._render(); }).catch(() => { this._pixabay = false; });
    }
    const set = this._pixabay === true;
    const input = this._el("input", { type: "password", placeholder: set ? this._t("gespeichert – neu eingeben zum Ändern") : this._t("API-Schlüssel"), autocomplete: "off" });
    // Knopf: „Speichern“ bei eingetipptem Schlüssel, „Löschen“ wenn einer hinterlegt und das Feld leer ist
    const btn = this._el("button", { class: "t", onclick: async () => {
      const key = input.value.trim();
      btn.disabled = true;
      try {
        const r = await this._hass.callWS({ type: "hapanel/config/pixabay", key });
        this._pixabay = !!r.set; this._toast(r.set ? this._t("Pixabay-Schlüssel gespeichert") : this._t("Pixabay-Schlüssel entfernt"));
      } catch (e) {
        const m = String(e.message || e);
        this._toast(m.includes("invalid_key") ? this._t("Pixabay: Schlüssel ungültig") : `Pixabay: ${m}`, true);
      }
      btn.disabled = false; this._render();
    } });
    const mode = () => {
      const typed = !!input.value.trim();
      btn.textContent = typed || !set ? this._t("Speichern") : this._t("Löschen");
      btn.classList.toggle("danger", !typed && set);
      btn.disabled = !typed && !set;
    };
    input.addEventListener("input", mode);
    mode();
    const sub = this._row(label || this._t("API-Schlüssel"), { help: this._t("Kostenlos auf pixabay.com/api/docs. Ist ein Schlüssel hinterlegt, entfernt „Löschen“ ihn. Er gilt für alle Displays und verlässt HA nicht.") },
      this._el("div", { class: "pxk" }, input, btn));
    if (!label) sub.classList.add("sub");
    return sub;
  }

  // --- Medienordner wählen (ab 0.56.0): Ordner in HA-Medien durchklicken, „Diesen Ordner nehmen“ ---
  async _mediaBrowse(id) {
    this._media = { id, loading: true, path: this._media?.path || [], names: this._media?.names || [] };
    this._pickOpen = true;
    this._render();
    try {
      const r = await this._hass.callWS({ type: "media_source/browse_media", ...(id ? { media_content_id: id } : {}) });
      this._media = { ...this._media, loading: false, node: r };
    } catch (e) { this._media = { ...this._media, loading: false, err: e.message || String(e) }; }
    this._render();
  }

  // ab 3.2.9a9: flaches Fenster – Pfad oben (antippbar), Ordner als Liste, unten „Ordner nehmen“; Fenster-Kopf schließt
  _mediaPane(onpick, chosen) {
    const m = this._media;
    const close = () => { this._media = null; this._pickOpen = false; this._modal = null; this._render(); };
    const n = m.node;
    const names = m.names || [];
    const go = (i) => { const id = m.path[i]; this._media.path = m.path.slice(0, i); this._media.names = names.slice(0, i); this._mediaBrowse(id); };
    const out = [this._el("div", { class: "crumbs" },
      ...m.path.map((_, i) => [this._el("button", { type: "button", onclick: () => go(i) }, names[i] || this._t("Medien")), this._el("span", {}, "›")]).flat(),
      this._el("b", {}, n?.title || this._t("Medien")))];
    if (m.loading) { out.push(this._el("div", { class: "muted" }, this._t("Lädt …"))); return out; }
    if (m.err) { out.push(this._el("div", { class: "err" }, this._t("Fehler: {0}", m.err))); return out; }
    const icon = (ic) => { const gi = this._el("span", { class: "gi" }); if (customElements.get("ha-icon")) gi.append(Object.assign(document.createElement("ha-icon"), { icon: ic })); else gi.append("•"); return gi; };
    const kids = (n.children || []).filter((k) => k.can_expand);
    const taken = new Set(chosen ? chosen() : []);
    out.push(kids.length ? this._el("div", { class: "sublist" }, ...kids.map((k) => this._el("button", { type: "button", class: "navi", onclick: () => {
      this._media.path = [...m.path, m.id]; this._media.names = [...names, n.title || this._t("Medien")]; this._mediaBrowse(k.media_content_id); } },
      icon(taken.has(k.media_content_id) ? "mdi:folder-check-outline" : "mdi:folder-outline"),
      this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, k.title), taken.has(k.media_content_id) ? this._el("span", { class: "gs" }, this._t("Schon gewählt")) : null),
      this._el("span", { class: "car" }, "›"))))
      : this._el("div", { class: "muted" }, this._t("Keine Unterordner.")));
    const imgs = (n.children || []).filter((k) => !k.can_expand && (k.media_class === "image" || /^image\//.test(k.media_content_type || ""))).length;
    if (!m.id) out.push(this._el("p", { class: "muted" }, this._t("Ordner öffnen, dann „Ordner nehmen“.")));
    else out.push(this._el("div", { class: "trybar" }, this._el("div", { class: "lbl" }, this._t("Dieser Ordner{0}", imgs ? ` · ${this._t(imgs === 1 ? "{0} Bild" : "{0} Bilder", imgs)}` : "")),
      this._el("div", { class: "btns" }, taken.has(m.id) ? this._el("button", { class: "t", disabled: true }, this._t("Schon gewählt"))
        : this._el("button", { class: "b", onclick: () => { const id = m.id; close(); onpick(id); } }, this._t("Ordner nehmen")))));
    return out;
  }

  // --- Dynamic Badges (ab 0.59.0, App ab 2.28) ---
  // ab 3.2.7b3 (App ab 3.4.6rc4): eigene Karte „Timer“ – Sprach-Timer, lokale Timer (Geste, Taste, Einstellungsseite,
  // Aktion hapanel.start_timer) und gespiegelte Timer anderer Displays; Schlüssel bleiben in voice (timer_*)
  // ab 3.2.8b8 (App ab 3.4.7b8): Lautsprecher des Displays für Sprachantworten, Ansagen und Timer-Ende (speaker.py).
  // Gleiche Zeile in Sprachassistent › Ausgabe und in der Karte Timer; Vorschlag = erster Medienplayer des Musik-Schoners.
  _speakerRow(d) {
    const v = d.voice || {};
    const save = (changes) => this._call({ type: "hapanel/config/voice", device_id: d.id, changes });
    const name = (id) => this._hass.states[id]?.attributes?.friendly_name || id;
    const sp = v.speaker || "";
    const test = () => this._hass.callWS({ type: "hapanel/config/speaker_test", device_id: d.id, entity_id: sp })
      .then(() => this._toast(this._t("Abgespielt")))
      .catch((e) => { this._msg = this._t("Fehler: {0}", e.message || e); this._render(); });
    const status = sp && d.speaker_ok === false ? this._t("Nicht erreichbar – das Display spielt selbst.")
      : !sp && d.speaker_suggest ? this._t("Vorschlag aus dem Musik-Schoner: {0}", name(d.speaker_suggest)) : null;
    return this._ck(this._row(this._t("Lautsprecher"), { help: this._t("Medienplayer für Sprachantworten, Ansagen und Timer-Ende dieses Displays, z. B. HomePod, Sonos oder ein Music-Assistant-Player. Gilt für Sprache und Timer. Ohne Lautsprecher spielt alles am Display."), status },
      this._entityPicker(sp, { domains: ["media_player"] }, (x) => save({ speaker: x || "" })),
      !sp && d.speaker_suggest ? this._el("button", { class: "t", onclick: () => save({ speaker: d.speaker_suggest }) }, this._t("Übernehmen")) : null,
      sp ? this._el("button", { class: "t", title: this._t("Gong und kurze Ansage auf dem Lautsprecher"), onclick: test }, this._t("Testen")) : null), "speaker");
  }

  // ab 3.2.8rc4: Timer anderer Dienste – Entitäten wählen; HA Panel erkennt die Form (timer_sources.py)
  // ab 3.2.8rc5: Auswahl nur Timer-Entitäten (wie timer_sources.selectable); Endzeiten nur über den Karten-Import
  _isTimerEntity(eid) {
    const dom = eid.split(".")[0];
    if (dom === "timer" || dom === "timer_list") return true;
    const a = this._hass.states[eid]?.attributes || {};
    return ["timers", "sorted_active", "sorted_paused", "active_timers"].some((k) => {
      let v = a[k];
      if (typeof v === "string" && /^[[{]/.test(v)) { try { v = JSON.parse(v); } catch (e) { return false; } }
      return Array.isArray(v) || (v !== null && typeof v === "object");
    });
  }

  _timerSourceKind(eid) {
    const st = this._hass.states[eid];
    if (!st) return this._t("nicht gefunden");
    const dom = eid.split(".")[0];
    if (dom === "timer" || dom === "timer_list") return this._t("steuerbar");
    const a = st.attributes || {};
    const list = ["timers", "sorted_active", "sorted_paused", "active_timers"].some((k) => a[k] !== undefined);
    return list ? this._t("Timer-Liste, nur Anzeige") : this._t("Endzeit, nur Anzeige");
  }

  _timerSources(d, save) {
    const v = d.voice || {};
    const srcs = Array.isArray(v.timer_sources) ? v.timer_sources : [];
    const name = (id) => this._hass.states[id]?.attributes?.friendly_name || id;
    const put = (list) => save({ timer_sources: list });
    const wiki = () => null;  // ab 3.2.9a11: keine Wiki-Verweise je Zeile, Wiki über „Hilfe“ an der Karte
    const fromCards = () => this._hass.callWS({ type: "hapanel/config/timer_sources", device_id: d.id }).then((r) => {
      const have = new Set(srcs.map((x) => x.entity));
      const add = (r.cards || []).filter((x) => !have.has(x.entity));
      if (!add.length) { this._toast(this._t("Keine neuen Timer in den Dashboard-Karten gefunden")); return; }
      put([...srcs, ...add]);
      this._toast(this._t("{0} übernommen", add.length));
    }).catch((e) => { this._msg = this._t("Fehler: {0}", e.message || e); this._render(); });
    const rows = [this._ck(this._row(this._t("Timer anderer Dienste"), { status: this._t("Geräte wie Geschirrspüler aus den Dashboard-Karten"), help: this._t("Timer, die nicht von HA Panel kommen, erscheinen hier wie eigene: Live-Aktivität, Badge, Meldung und Klingeln nach den Einstellungen dieses Displays. Wählbar sind nur Timer-Entitäten: Timer-Helfer (timer.*) und Timer-Listen (timer_list.*, z. B. Voice PE) sind voll steuerbar (Pause, +5 Min, Restzeit, Stopp); Timer-Listen im Attribut (Google Home „…_timers“, Alexa Media „…_next_timer“, HOMEii) werden angezeigt und klingeln, Google-Timer lassen sich auch stoppen. Endzeiten von Geräten (Geschirrspüler, Backofen, 3D-Drucker …) kommen über „Geräte-Timer suchen“ aus Karten wie der timer-bar-card samt ihren Einstellungen (start_time, end_time …).") },
      this._el("button", { class: "t", onclick: fromCards }, this._t("Geräte-Timer suchen")), wiki("Notifications#timers-of-other-services")), "timer_sources")];
    for (const src of srcs) {
      rows.push(this._sub(this._row(name(src.entity), { status: this._timerSourceKind(src.entity) },
        this._el("button", { class: "t", title: this._t("Entfernen"), onclick: () => put(srcs.filter((x) => x.entity !== src.entity)) }, "✕"))));
    }
    if (srcs.length < 20) {
      rows.push(this._sub(this._row(this._t("Timer hinzufügen"), {},
        this._entityPicker("", { filter: (id) => this._isTimerEntity(id) && !srcs.some((x) => x.entity === id) }, (x) => { if (x) put([...srcs, { entity: x }]); }))));
    }
    return rows;
  }

  // ab 3.2.8rc2: Zeile mit breiterem Bedienelement (z. B. Segment mit vier Werten)
  _wide(row) { if (row) { row.classList.add("widectl"); row.style.setProperty("--ctl", "min(360px, 100%)"); } return row; }

  _speakerTargets() {
    return [["display", this._t("Display")], ["speaker", this._t("Lautsprecher")], ["both", this._t("Beide")]];
  }

  _timer(d) {
    const v = d.voice || {};
    const save = (changes) => this._call({ type: "hapanel/config/voice", device_id: d.id, changes });
    const tones = { blip: this._t("Blip"), chime: this._t("Zwei-Ton-Gong"), computer: this._t("Computer"), robot: this._t("Roboter"), click: this._t("Klick") };
    // Namen der Klingeltöne sind Eigennamen (nicht übersetzt)
    const ringTones = { oxygen: "Oxygen", osmium: "Osmium", cesium: "Cesium", timing: "Timing", scandium: "Scandium", departure: "Departure",
      helium: "Helium", carbon: "Carbon", platinum: "Platinum", argon: "Argon", voice_pe: "Voice PE" };
    const sound = v.timer_sound || "default";
    const preview = (tone) => this._hass.callWS({ type: "hapanel/config/voice_preview", device_id: d.id, tone: tone || "default", volume: 100 })
      .catch((e) => { this._msg = this._t("Fehler: {0}", e.message || e); this._render(); });
    const previewSpeaker = (tone) => this._hass.callWS({ type: "hapanel/config/speaker_test", device_id: d.id, entity_id: v.speaker, tone })
      .then(() => this._toast(this._t("Abgespielt")))
      .catch((e) => { this._msg = this._t("Fehler: {0}", e.message || e); this._render(); });
    const wiki = () => null;  // ab 3.2.9a11: keine Wiki-Verweise je Zeile, Wiki über „Hilfe“ an der Karte
    // ab 3.2.8rc2: drei Karten (Anzeige, Klingeln, Starten), jede Frage genau eine Einstellung.
    // „Klingelt auf“ ersetzt „Ton: Aus“ + „Timer-Ende auf“ (Server: timer_sounds.ring_at/_changes), „Timer-Namen ansagen“
    // ersetzt „Am Lautsprecher“; „Gong vor Timer-Ende“ entfällt (der Klingelton ist der Hinweis).
    const on = v.timer_end !== false;
    const raw = v.speaker_timer || "display";
    const ra = raw === "display" ? (sound === "off" ? "none" : "display") : raw === "both" && sound !== "off" ? "both" : "speaker";
    const spk = ra === "speaker" || ra === "both";
    const modes = !!this._modeCtx;  // Modus-Ebene: Klingelt auf, Klingelton, Klingeldauer, Klingellautstärke als Moduszeilen (ab 3.2.8rc6)
    // ab 3.2.8b3: Tippen auf den Timer je Panel (wie Tippen auf Wiedergabe), Schlüssel in badges (timer_tap/_card/_path)
    const tapT = this._tapTile("timer", d, d.badges || {}, (changes) => this._call({ type: "hapanel/config/badges", device_id: d.id, changes }));
    const srcs = Array.isArray(v.timer_sources) ? v.timer_sources : [];
    const foreign = !!(v.timer_mirror || srcs.length);
    const go = (area, label, jump) => this._el("button", { type: "button", class: "lnk", onclick: () => this._goTo(area, jump) }, label + " ›");
    // ab 3.2.9a10: eigener Bereich Timer mit drei Karten – Timer starten, Welche Timer, Am Ende
    const start = this._card(this._t("Timer starten"), { help: this._t("Alle Timer eines Displays liegen in seiner Timer-Liste in Home Assistant: per Sprache, Geste oder Taste, auf der Einstellungsseite des Displays oder aus Automationen (Aktion timer_list.create_timer oder „Timer starten“). HA Panel zeigt sie nach den Einstellungen hier. Ohne Verbindung zu Home Assistant läuft ein lokaler Timer.") });
    start.content.append(
      this._row(this._t("Per Sprache"), { status: this._t("„Stell einen Timer auf 10 Minuten“") }, go("voice", this._t("Sprachassistent"))),
      this._row(this._t("Per Geste oder Taste"), { status: this._t("Funktion „Timer starten“"), help: this._t("Geste oder Taste: Funktion „Timer starten“ unter Gesten und Tasten. Einstellungsseite des Displays: Timer starten. Automation oder Skript: Aktion timer_list.create_timer mit der Timer-Liste des Displays oder „Timer starten“ von HA Panel. Am Ende kommt das Ereignis hapanel_timer_finished.") }, go("gestures", this._t("Gesten und Tasten"))),
      this._bpRow("timer", this._t("Aus Automationen")));
    const which = this._card(this._t("Welche Timer"), {});
    which.content.append(...[
      this._ck(this._row(this._t("Timer anderer Displays"), { help: this._t("Läuft auf einem anderen Display ein Timer, erscheint er hier mit derselben Live-Aktivität und denselben Tasten. Die Tasten ändern den Timer dort, wo er läuft.") },
        this._toggle(!!v.timer_mirror, (x) => save({ timer_mirror: x }))), "timer_mirror"),
      // ab 3.2.8rc4: Timer anderer Dienste (timer, timer_list, Google/Alexa-Listen, Endzeit-Sensoren) als Quelle wählen
      ...this._timerSources(d, save),
      this._row(this._t("Erscheinen als"), { status: this._t("Live-Aktivität, eingestellt unter Live-Aktivitäten und Badges"), help: this._t("Timer erscheinen von selbst als Live-Aktivität dieses Displays und folgen deren Einstellungen (Leiste oder Badge). Keine Automation nötig; timer.*-Helfer brauchen weiterhin eine eigene Live-Aktivität.") },
        go("badges", (d.badges || {}).mode === "badge" ? this._t("Badge") : this._t("Leiste"), "mode")),
      ...tapT.rows].filter(Boolean));
    const ringCard = this._card(this._t("Am Ende"), { help: this._t("Ob und wo es klingelt, wenn ein Timer abläuft, mit welchem Ton und wie lange. Beenden: Meldung an einem Display antippen oder wegwischen, beim Klingeln das Aktivwort oder „Stopp“ sagen, oder den Lautsprecher anhalten (z. B. „Siri, stopp“ am HomePod). Dann ist überall Ruhe.") });
    const r = ringCard.content;
    // Meldung zuerst: ohne Meldung klingelt nichts
    r.append(this._ck(this._row(this._t("Meldung am Display"), { help: this._t("Läuft ein Timer ab, zeigt dieses Display eine Meldung ohne Tasten. Antippen oder Wegwischen bestätigt sie auf allen Displays. Verlängern geht am laufenden Timer: Antippen zeigt +5 Min, Restzeit und Stopp.") },
      this._toggle(on, (x) => save({ timer_end: x }))), "timer_end"));
    if (on) r.append(this._sub(this._ck(this._row(this._t("Leuchtrand"), { help: this._t("Läuft ein Timer ab, pulsiert der Bildschirmrand orange, bis die Meldung angetippt oder weggewischt wird.") },
      this._toggle(!!v.timer_edge, (x) => save({ timer_edge: x })), wiki("Notifications#timers")), "timer_edge")));
    if (!on) r.append(this._el("div", { class: "muted" }, this._t("Ohne Meldung klingelt nichts.")));
    else {
      const tonePick = this._pick(sound === "off" ? "default" : sound, [["default", this._t("Systemton")], ["alarm", this._t("Wecker")], ...Object.keys(tones).map((x) => [x, tones[x]]),
        ...Object.keys(ringTones).map((x) => [x, ringTones[x]]), ["custom", this._t("Eigene Tondatei")]], (x) => save({ timer_sound: x }));
      // ab 3.2.8rc6: „carry“ = auch in der Moduszeile; spielt den Ton, der in der Zeile gewählt ist (im Modus der Moduswert)
      const listen = this._el("button", { class: "t carry", title: ra === "speaker" ? this._t("Auf dem Lautsprecher abspielen") : this._t("Auf dem Display abspielen"),
        onclick: () => { const cur = listen.parentElement?.querySelector("select")?.value; const s = cur && !["custom", "off"].includes(cur) ? cur : sound; return ra === "speaker" && v.speaker ? previewSpeaker(s) : preview(s); } }, this._t("Anhören"));
      // ab 3.2.9a10: „Timer-Namen ansagen“ + „Raum ansagen“ = eine Zeile „Ansagen“; Anwesenheit (fremde/eigene Timer) = eine Zeile
      const kindOn = (v.speaker_timer_kind || "tone") !== "tone";
      const roomOn = v.timer_mirror_room !== false;
      const ann = !kindOn ? "off" : foreign && roomOn ? "room" : "name";
      const annSave = (x) => save(x === "off" ? { speaker_timer_kind: "tone" } : { speaker_timer_kind: "both", ...(foreign ? { timer_mirror_room: x === "room" } : {}) });
      const mp = v.timer_mirror_presence !== false, op = !!v.timer_origin_presence;
      const pres = mp && op ? "all" : op ? "own" : mp ? "foreign" : "never";
      const presOpts = [["never", this._t("Nie")], ["foreign", this._t("Fremde")], ...(pres === "own" ? [["own", this._t("Eigene")]] : []), ["all", this._t("Alle")]];
      const presHelp = `${this._t("Fremde: Timer anderer Displays und Dienste klingeln hier nur, wenn hier jemand da ist.")} ${this._t("Alle: auch Timer dieses Displays bleiben still, wenn niemand da ist und ein anderes Display klingelt.")}`;
      r.append(...[
        this._eyed(this._wide(this._ck(this._row(this._t("Klingelt auf"), { help: this._t("Nirgends: nur die Meldung, z. B. wenn eine Automation den Ton übernimmt. Display: Ton am Display. Lautsprecher: nur der Lautsprecher klingelt, das Display bleibt still; ist er nicht erreichbar, klingelt das Display. Beide: gleichzeitig. Je Modus einstellbar: oben die Pille „Einstellungen für“ auf den Modus stellen, z. B. Schlafen: Nirgends. Ab Werk klingeln Timer in jedem Modus.") },
          this._seg(ra, [["none", this._t("Nirgends")], ["display", this._t("Display")], ["speaker", this._t("Lautsprecher")], ["both", this._t("Beide")]], (x) => save({ timer_ring_at: x }), true)), "timer_ring_at")), d, "voice_timer_ring_at"),
        spk ? this._sub(this._speakerRow(d)) : null,
        // ab 3.2.8rc3: Lautsprecher klingelt mit eigener Lautstärke, danach wieder wie vorher
        spk && v.speaker ? this._sub(this._eyed(this._ck(this._row(this._t("Klingellautstärke"), { help: this._t("Lautstärke des Lautsprechers, solange er klingelt. Danach stellt HA Panel die vorherige Lautstärke wieder her, auch nach Stopp am Display, per Sprache oder Siri; lief Musik, geht sie danach in der alten Lautstärke weiter. „Wie der Player“ lässt die Lautstärke unverändert.") },
          this._pick(String(v.speaker_ring_volume || 0), [["0", this._t("Wie der Player")], ...[20, 30, 40, 50, 60, 70, 80, 90, 100].map((x) => [String(x), x + " %"])], (x) => save({ speaker_ring_volume: Number(x) }))), "speaker_ring_volume"), d, "voice_speaker_ring_volume")) : null,
        ra !== "none" || modes ? this._eyed(this._row(this._t("Klingelton"), { help: this._t("Ein Ton für Display und Lautsprecher. Die Klingeltöne (Oxygen bis Voice PE) klingen überall gleich; bei den anderen spielt der Lautsprecher einen Gong. Eigene Tondatei: Adresse unter /local/ oder /media/. Per Augen-Symbol auch als Entität im Gerät.") },
          tonePick, listen), d, "voice_timer_sound") : null,
        ra !== "none" && sound === "custom" ? this._sub(this._ck(this._row(this._t("Eigene Tondatei"), { help: this._t("Adresse einer Tondatei in Home Assistant, z. B. /local/sounds/klingel.mp3 (Ordner /config/www/sounds) oder /media/… Am Lautsprecher wird sie einzeln wiederholt.") },
          this._text(v.timer_sound_url || "", { placeholder: "/local/sounds/klingel.mp3" }, (x) => save({ timer_sound_url: x }))), "timer_sound_url")) : null,
        ra !== "none" || modes ? this._eyed(this._ck(this._row(this._t("Klingeldauer"), { help: this._t("Wie lange es klingelt: dreimal kurz, eine feste Dauer oder bis zur Bestätigung (höchstens 10 Minuten). Gilt für Display und Lautsprecher.") },
          this._pick(v.timer_ring || "short", [["short", this._t("Kurz (3×)")], ["30s", "30 s"], ["1m", "1 min"], ["2m", "2 min"], ["5m", "5 min"], ["until_confirmed", this._t("Bis zur Bestätigung")]], (x) => save({ timer_ring: x })),
          wiki("Notifications#timers")), "timer_ring"), d, "voice_timer_ring") : null,
        spk ? this._ck(this._row(this._t("Ansagen"), { help: `${this._t("Der Lautsprecher klingelt und sagt dazu „Der Timer … ist abgelaufen“ mit der Stimme des Assistenten; das Klingeln wird während der Ansage leiser.")}${foreign ? ` ${this._t("Läuft der Timer eines anderen Displays ab, sagt der Lautsprecher dieses Displays an, wo er lief, z. B. „Der Timer Pizza in der Küche ist abgelaufen“. Das Klingeln wird während der Ansage leiser. Raum = Bereich des Displays in Home Assistant, sonst sein Name.")}` : ""}` },
          this._seg(ann, [["off", this._t("Aus")], ["name", this._t("Name")], ...(foreign ? [["room", this._t("Name + Raum")]] : [])], annSave, true)), "speaker_timer_kind") : null,
        foreign ? this._ck(this._row(this._t("Nur klingeln, wenn jemand da ist"), { help: presHelp },
          this._seg(pres, presOpts, (x) => save({ timer_mirror_presence: x === "foreign" || x === "all", timer_origin_presence: x === "own" || x === "all" }), true), wiki("Notifications#timers")), "timer_mirror_presence")
          : this._ck(this._row(this._t("Nur klingeln, wenn jemand da ist"), { help: this._t("Läuft ein Timer ab, der auf diesem Display gestartet wurde, und ist hier laut Anwesenheit niemand da, bleibt dieses Display (und sein Lautsprecher) still – aber nur, wenn mindestens ein anderes Display klingelt, weil dort jemand da ist. Sonst klingelt es hier wie immer. Betritt jemand den Raum, solange es noch klingelt, klingelt es ab dann auch hier. Gilt für Timer aus Sprache, Automationen und Timer-Liste; Timer, die die App ohne Home Assistant startet, klingeln hier immer.") },
            this._toggle(op, (x) => save({ timer_origin_presence: x })), wiki("Notifications#timers")), "timer_origin_presence")].filter(Boolean));
    }
    return [start,
      this._sec(which, ["voice.timer_mirror", "voice.timer_sources", ...tapT.ids], this._t("Welche Timer")),
      this._sec(ringCard, ["voice.timer_end", "voice.timer_edge", "voice.speaker_timer", "voice.speaker", "voice.timer_sound", "voice.timer_sound_url", "voice.timer_ring", "voice.speaker_timer_kind", "voice.timer_mirror_room", "voice.timer_mirror_presence", "voice.timer_origin_presence", "voice.speaker_timer_chime", "voice.speaker_ring_volume"], this._t("Am Ende"))];
  }

  // --- Blueprints (ab 3.2.8b7): je Blueprint eine Zeile dort, wo man ihn braucht; Verwaltung bleibt in HA ---
  // Liste (blueprint/list) und Verwendung (search/related wie HAs Blueprint-Seite); nach 30 s beim nächsten Zeichnen neu
  _bpData() {
    const stale = this._bpAt && Date.now() - this._bpAt > 30000;
    if ((this._bp === undefined || stale) && !this._bpLoading && this._hass) {
      this._bpLoading = true;
      const ws = (msg) => this._hass.callWS(msg);
      Promise.all(["automation", "script"].map((dom) => ws({ type: "blueprint/list", domain: dom }).catch(() => null)))
        .then(async ([automation, script]) => {
          const have = { automation, script };
          const used = {};
          await Promise.all(Object.values(BLUEPRINTS).map(([dom, path]) => (have[dom]?.[path]
            ? ws({ type: "search/related", item_type: `${dom}_blueprint`, item_id: path }).then((r) => { used[path] = (r?.[dom] || []).length; }, () => null) : null)));
          const next = { have, used };
          const changed = JSON.stringify(next) !== JSON.stringify(this._bp || null);
          this._bp = next;
          this._bpAt = Date.now();
          this._bpLoading = false;
          if (changed) this._render();
        });
    }
    return this._bp || null;
  }

  _haGo(path) {
    history.pushState(null, "", path);
    window.dispatchEvent(new CustomEvent("location-changed"));
  }

  _bpRow(key, label) {
    const [dom, path, name, what] = BLUEPRINTS[key];
    const bp = this._bpData();
    const list = bp?.have?.[dom];
    const missing = !!list && !list[path];
    const n = bp?.used?.[path];
    const kind = dom === "script" ? this._t("Skript") : this._t("Automation");
    let status = kind;
    if (missing) status = this._t("{0} · fehlt, Home Assistant neu starten", kind);
    else if (n === 0) status = this._t("{0} · noch nicht verwendet", kind);
    else if (n) status = dom === "script" ? (n === 1 ? this._t("{0} · in 1 Skript", kind) : this._t("{0} · in {1} Skripten", kind, n))
      : (n === 1 ? this._t("{0} · in 1 Automation", kind) : this._t("{0} · in {1} Automationen", kind, n));
    const help = `${this._t(what)}\n\n${this._t("In Home Assistant: „{0}“.", name)}`;
    return this._row(label, { help, status },
      n ? this._el("button", { class: "t", type: "button", title: dom === "script" ? this._t("Skripte mit diesem Blueprint anzeigen") : this._t("Automationen mit diesem Blueprint anzeigen"),
        onclick: () => this._haGo(`/config/${dom}/dashboard?blueprint=${encodeURIComponent(path)}`) }, this._t("Anzeigen")) : null,
      this._el("button", { class: "t", type: "button", title: this._t("Blueprints in Home Assistant öffnen"), onclick: () => this._haGo("/config/blueprint/dashboard") }, this._t("Öffnen")));
  }

  // Mitteilung, Türklingel, Frage: alle drei zeigen etwas auf den Displays (Live-Aktivität, Pop-up) → hier unter Timer & Live-Aktivitäten
  _bpCard() {
    // ab 3.2.9a10: „Blueprints“ → „Mitteilungen aus Home Assistant“ (Vorlagen für Automationen)
    const card = this._card(this._t("Mitteilungen aus Home Assistant"), { help: this._t("Fertige Vorlagen von HA Panel für Automationen und Skripte, ohne YAML: Text, Türklingel mit Kamera oder Frage mit Antwortknöpfen auf die Displays schicken. Die Integration legt sie selbst in Home Assistant ab. Öffnen, die Vorlage wählen und „Automation erstellen“ bzw. „Skript erstellen“. Die Timer-Vorlage steht im Bereich Timer.") });
    card.content.append(this._bpRow("notify", this._t("Mitteilung")), this._bpRow("doorbell", this._t("Türklingel")), this._bpRow("ask", this._t("Frage")));
    return card;
  }

  // ab 3.2.9a10: eigener Bereich „Live-Aktivitäten und Badges“ (a11, vorher „Live und Mitteilungen“) – Karten Live-Aktivitäten und Badges im Dashboard (flach statt Kacheln)
  _liveBadges(d) {
    const b = d.badges || {};
    const save = (changes) => this._call({ type: "hapanel/config/badges", device_id: d.id, changes });
    const card = this._card(this._t("Live-Aktivitäten"), { help: this._t("Laufende Dinge wie Timer, Wiedergabe oder Mitteilungen erscheinen oben am Display: groß als Leiste oder klein als Badge. Weggewischte Leisten werden zu Badges. Aus: nur ein Leuchtbalken am Rand.") });
    const c = card.content;
    this._headToggle(card, b.enabled !== false, (on) => save({ enabled: on }), null, "live_badges");
    // ab 2.4.0b4: Anwesenheit (System) entscheidet, ob Live-Aktivitäten und Badges erscheinen
    const pr = d.presence || {};
    const prRow = this._ck(pr.enabled ? this._row(this._t("Nur zeigen, wenn jemand da ist"), { help: this._t("Ohne Anwesenheit laufen Live-Aktivitäten unsichtbar weiter (keine Leiste, kein Badge, auch nicht im Schoner) und erscheinen, sobald jemand da ist") },
      this._toggle(pr.live !== false, (on) => this._call({ type: "hapanel/config/presence", device_id: d.id, changes: { live: on } })))
      : this._row(this._t("Nur zeigen, wenn jemand da ist"), { help: this._t("Anwesenheit unter Hardware und Anwesenheit einschalten, dann erscheinen Live-Aktivitäten und Badges nur, wenn jemand da ist") }, this._el("span", { class: "val" }, this._t("aus"))), "live");
    if (b.enabled === false) { c.append(prRow); return [this._sec(card, ["badges.enabled", "presence.live"], this._t("Live-Aktivitäten"))]; }
    c.append(this._effect(this._fxBadges(d)));
    // ab 2.4.0 (HP-116): gleich als Badge statt Leiste
    c.append(this._ck(this._row(this._t("Zeigen als"), { help: this._t("Als Leiste: neue Aktivität erscheint groß oben, wegwischen macht sie zum Badge. Als Badge: sie erscheint gleich als Badge in der Badge-Leiste und verschwindet mit dem Ende der Aktivität. Tippen auf das Badge öffnet sie groß.") },
      this._seg(b.mode || "bar", [["bar", this._t("Leiste")], ["badge", this._t("Badge")]], (x) => save({ mode: x }), true)), "mode"));
    c.append(this._sub(this._row(this._t("Timer"), { status: this._t("von selbst, keine Automation nötig"), help: this._t("Per Sprache, Geste oder Taste gestellte Timer erscheinen von selbst als Live-Aktivität dieses Displays und folgen diesen Einstellungen. timer.*-Helfer brauchen weiterhin eine eigene Live-Aktivität.") },
      this._el("button", { type: "button", class: "lnk", onclick: () => this._goTo("timer") }, this._t("Timer") + " ›"))));
    c.append(this._ck(this._row(this._t("Tippen auf ein Badge"), { help: this._t("Aktivität: Tippen klappt die Live-Aktivität auf, Halten oder Tippen auf die Aktivität zeigt die Entität als Pop-up. Entität: Tippen zeigt gleich die Entität, Halten klappt die Aktivität auf.") },
      this._pick(b.badge_tap || "live", [["live", this._t("Aktivität öffnen")], ["entity", this._t("Entität öffnen")]], (x) => save({ badge_tap: x }))), "badge_tap"));
    c.append(prRow);
    // ab 3.2.9: Live-Badges im Schoner (an/aus, einzeilig, Modus-Symbol, Tippen) stehen im Bereich Bildschirmschoner
    const bLock = this._rule(d, "badges_saver");  // ab 3.1.0 (HP-146): ohne Schoner gesperrt
    c.append(this._row(this._t("Im Bildschirmschoner"), { status: this._t("eingestellt unter Bildschirmschoner") },
      this._el("button", { type: "button", class: "lnk", onclick: () => this._goTo("saver", "r:" + this._t("Live-Aktivitäten")) }, (b.saver && !bLock ? this._t("an") : this._t("aus")) + " ›")));
    // Badges im Dashboard: Seiten (Mehrfachauswahl, alle gewählt = leer gespeichert = alle, auch neue Seiten), eigene Leiste, Einsortieren
    const opts = (this._viewsOf(d) || []).filter((x) => !x[2]).map(([p, t]) => [p, t]);
    const sel = (b.views || []).filter((p) => opts.some(([x]) => x === p));
    const multi = this._multi("badgeviews", sel.length ? sel : opts.map(([p]) => p), opts, (next) => save({ views: next.length >= opts.length ? [] : next }));
    if (!sel.length) multi.querySelector("summary").textContent = this._t("Alle Seiten");
    const bc = this._card(this._t("Badges im Dashboard"), {});
    bc.content.append(
      this._ck(this._row(this._t("Auf Seiten"), { help: this._t("Auf welchen Seiten des Dashboards die Live-Badges erscheinen") }, opts.length > 1 ? multi : this._el("span", { class: "val" }, this._t("Alle Seiten"))), "views"),
      this._ck(this._row(this._t("Eigene Leiste"), { help: this._t("Hat eine Ansicht keine Badges, wird für die Live-Badges eine Leiste eingeblendet (ohne laufende Aktivität unsichtbar)") },
        this._toggle(b.row !== false, (on) => save({ row: on }))), "row"),
      this._ck(this._row(this._t("Einsortieren"), { help: this._t("Wo die Live-Badges in der Badge-Leiste stehen: links vor den vorhandenen Badges, mittig dazwischen oder rechts dahinter. Gilt nur für Ansichten mit Badge-Leiste.") }, this._pick(b.pos || "center", [["start", this._t("Links vom ersten Badge")], ["center", this._t("Mittig")], ["end", this._t("Rechts vom letzten Badge")]], (x) => save({ pos: x }))), "pos"));
    return [this._sec(card, ["badges.enabled", "badges.mode", "badges.badge_tap", "presence.live"], this._t("Live-Aktivitäten")),
      this._sec(bc, ["badges.views", "badges.row", "badges.pos"], this._t("Badges im Dashboard"))];
  }

  // ab 3.1.4b3: Kachel „Tippen auf Wiedergabe“ (Live-Badge/-Aktivität eines Mediaplayers, Medien im Bildschirmschoner);
  // ab 3.1.5b1 (App ab 3.3.6b1) auch „Tippen auf Wetter“ und beliebige Karte als Pop-up
  _tapTile(kind, d, b, save) {
    const HOMEII = "custom:homeii-music-flow";
    const music = kind === "music";
    // ab 3.2.8b3 (App ab 3.4.7b5): „Tippen auf den Timer“ (Live-Aktivität/-Badge eines Timers) – live = Tasten wie bisher
    const timer = kind === "timer";
    const tap = b[`${kind}_tap`] || (music ? "homeii" : timer ? "live" : "more_info");
    const mode = tap === "homeii" ? "card" : tap;
    const card = tap === "homeii" ? HOMEII : (b[`${kind}_card`] || "");
    const [, dash = d.target || "", view = ""] = (b[`${kind}_path`] || "").split("/");
    const MODES = { live: this._t("Tasten zeigen"), card: this._t("Karte als Pop-up"), page: this._t("Seite öffnen"), more_info: this._t("Mehr-Infos") };
    const title = music ? this._t("Tippen auf Wiedergabe") : timer ? this._t("Tippen auf den Timer") : this._t("Tippen auf Wetter");
    const help = music
      ? this._t("Gilt nur für die Wiedergabe im Bildschirmschoner (Live-Badges und Live-Aktivitäten öffnen die Karte aus der Mitteilung, sonst Mehr-Infos). Karte: die gewählte Karte mit dem angetippten Player als Pop-up, Einstellungen von der ersten Karte dieses Typs im Dashboard (HOMEii ohne HOMEii Flow Engine: Mehr-Infos). Seite: wechselt auf die gewählte Ansicht.")
      : timer ? this._t("Tasten zeigen: +5 Min, Restzeit und Stopp an der Live-Aktivität. Karte: die gewählte Timer-Karte mit der Timer-Liste des Displays als Pop-up, Einstellungen von der ersten Karte dieses Typs im Dashboard. Seite: wechselt auf die gewählte Ansicht. Mehr-Infos: die Timer-Liste in Home Assistant. Ohne Timer-Liste (lokaler Timer): Tasten.")
      : this._t("Gilt nur für das Wetter im Bildschirmschoner (Live-Badges und Live-Aktivitäten öffnen die Karte aus der Mitteilung, sonst Mehr-Infos). Karte: die gewählte Karte mit der angetippten Wetter-Entität als Pop-up, Einstellungen von der ersten Karte dieses Typs im Dashboard. Seite: wechselt auf die gewählte Ansicht.");
    const defCard = music ? HOMEII : timer ? "timer-list" : "weather-forecast";
    const setCard = (t) => save(music && t === HOMEII ? { music_tap: "homeii", music_card: "" } : { [`${kind}_tap`]: "card", [`${kind}_card`]: t });
    const choices = [...(timer ? [["live", MODES.live]] : []), ["card", MODES.card], ["page", MODES.page], ["more_info", MODES.more_info]];
    const rows = [this._ck(this._row(title, { help }, this._pick(mode, choices,
      (x) => (x === "card" ? setCard(card || defCard) : save({ [`${kind}_tap`]: x })))), `${kind}_tap`, `${kind}_card`, `${kind}_path`)];
    if (mode === "card") {
      this._viewsOf(d);  // lädt das Dashboard und damit seine Kartentypen
      const found = [...(this._dashCards?.[d.target]?.[music ? "media_player" : timer ? "timer_list" : "weather"] || [])];
      const std = music ? [HOMEII, "media-control"] : timer ? ["timer-list", "custom:m3-timer-card"] : ["weather-forecast"];
      const types = [...new Set([...std, ...found, ...(card ? [card] : [])])];
      const name = (t) => (t === HOMEII ? "HOMEii Music Flow" : t.replace(/^custom:/, ""));
      rows.push(this._sub(this._row(this._t("Karte"), { help: this._t("Karten dieses Dashboards mit passender Entität und die Standardkarte. Gibt es die Karte im Dashboard, übernimmt das Pop-up ihre Einstellungen. Kennt das Display die Karte nicht: Mehr-Infos.") },
        this._select(card, types.map((t) => [t, name(t)]), (x) => setCard(x)))));
    }
    if (mode === "page") {
      const dl = this._dashList();
      const set = (a, v) => save({ [`${kind}_path`]: a ? `/${a}/${v || ""}`.replace(/\/$/, "") : "" });
      rows.push(this._sub(this._row(this._t("Dashboard"), null,
        dl ? this._select(dash, [["", this._t("– bitte wählen –")], ...dl], (x) => set(x, "")) : this._el("span", { class: "val" }, this._t("Lädt …")))));
      if (dash) {
        const views = (this._viewsOf({ target: dash }) || []).map(([p, t]) => [p, t]);
        rows.push(this._sub(this._row(this._t("Ansicht"), { help: music ? this._t("Auch Unteransichten, z. B. eine Panel-Ansicht nur mit HOMEii") : timer ? this._t("Auch Unteransichten, z. B. eine Ansicht nur mit Timer-Karten") : this._t("Auch Unteransichten, z. B. eine Panel-Ansicht nur mit dem Wetter") },
          this._select(view, [["", this._t("Erste Ansicht")], ...views], (x) => set(dash, x)))));
      }
    }
    const path = b[`${kind}_path`];
    const sum = mode === "page" ? (path ? `${MODES.page} · ${path}` : this._t("Seite fehlt"))
      : mode === "card" ? `${MODES.card} · ${card === HOMEII ? "HOMEii" : card.replace(/^custom:/, "")}` : MODES[mode];
    const ids = music ? ["badges.music_tap", "badges.music_card", "badges.music_path"] : timer ? ["badges.timer_tap", "badges.timer_card", "badges.timer_path"]
      : ["badges.weather_tap", "badges.weather_card", "badges.weather_path"];
    return music
      ? { id: "music", icon: "mdi:music-circle-outline", color: "var(--deep-orange-color, #ff6f22)", title, sum, rows, ids }
      : timer ? { id: "timerTap", icon: "mdi:timer-outline", color: "var(--orange-color, #ff9800)", title, sum, rows, ids }
      : { id: "weatherTap", icon: "mdi:weather-partly-cloudy", color: "var(--light-blue-color, #03a9f4)", title, sum, rows, ids };
  }

  // --- Sprachassistent (HP-085) ---
  // --- Gesten-Builder (ab 0.61.0, HP-108) ---
  _gTok(t) {
    const m = /^([a-z]+)([1-3])$/.exec(t || "");
    if (!m) return t;
    const b = (this._labels.G_BASE.find(([k]) => k === m[1]) || [m[1], m[1]])[1];
    return m[2] === "1" ? b : this._t("{0} ({1} Finger)", b, m[2]);
  }

  _gLabel(seq) {
    const parts = [];
    for (const t of seq) { const l = parts[parts.length - 1]; if (l && l[0] === t) l[1]++; else parts.push([t, 1]); }
    return parts.map(([t, n]) => (n > 1 ? `${n}× ` : "") + this._gTok(t)).join(" + ") || "–";
  }

  // ab 3.2.9a12: EINE Gestenliste für Dashboard und Bildschirmschoner (gleiche Aktionen überall), Tasten mit
  // einer Zeile je Taste; flache Karten statt Kacheln. Im Schoner weckt einfaches Tippen immer, im Dashboard ist ein Finger allein Bedienung.
  _gestures(d) {
    const list = d.gestures || [];
    const srcs = d.key_sources || [];
    const v = d.saver || {};
    const saveSaver = (changes) => this._call({ type: "hapanel/config/saver", device_id: d.id, changes });
    const card = this._card(this._t("Gesten"), { help: this._t("Eine Liste für Dashboard und Bildschirmschoner. Jede Geste löst eine Aktion aus: App-Funktion, Ansicht oder Dashboard öffnen, Entität öffnen oder umschalten, Skript, Modus, Timer. „Nur Ereignis“ meldet sie an die Entität „Geste“ für Automationen. Im Schoner gibt es zusätzlich Foto-Aktionen.") });
    const c = card.content;
    c.append(this._effect(this._t("Schon belegt: im Dashboard tippen, wischen und scrollen mit einem Finger (Bedienung, Seiten wechseln), im Schoner einfaches Tippen (beendet ihn).")));
    const W = [["dashboard", this._t("Im Dashboard")], ["saver", this._t("Im Bildschirmschoner")], ["both", this._t("Im Dashboard und im Schoner")]];
    const gLock = this._rule(d, "saver_gestures");
    const saverOn = v.gestures !== false && !gLock;
    for (const [w, label] of W) {
      const items = list.map((g, i) => [g, i]).filter(([g]) => (g.where || "dashboard") === w);
      if (!items.length && w !== "saver") continue;
      c.append(this._el("div", { class: "grp" }, this._el("span", {}, label)));
      if (w === "saver") c.append(this._cid(this._row(this._t("Gesten im Schoner"), { help: this._t("Aus: jede Berührung beendet den Schoner, auch Wischen."), lock: gLock?.why, lockGo: gLock?.go },
        this._toggle(saverOn, (on) => saveSaver({ gestures: on }))), "saver.gestures"));
      for (const [g, i] of items) {
        const r = this._row(this._gName(g.name), { status: `${this._gLabel(g.seq.split(","))} · ${this._gAct(g)}` },
          this._el("button", { class: "t", onclick: () => this._gOpen(d, i) }, this._t("Bearbeiten")));
        if (w === "saver" && !saverOn) r.classList.add("off");
        c.append(w === "saver" ? this._sub(r) : r);
      }
    }
    c.append(this._cid(this._el("div", { class: "row" }, this._el("span", { style: "flex:1" }),
      this._el("button", { class: "t", onclick: () => this._gOpen(d, -1) }, this._t("Geste anlegen"))), "gestures.list"));
    const out = [this._sec(card, ["gestures.list", "saver.gestures"], this._t("Gesten"))];
    if (srcs.length) {
      const keys = d.keys || [];
      const kc = this._card(this._t("Tasten"), { help: this._t("Tasten am Rahmen und Schalteingang belegen, je Druckart eine Aktion. Jede Taste meldet ihr Ereignis zusätzlich immer an die Entität „Taste“.") });
      const note = this._keysNote(d);
      if (note) kc.content.append(note);
      for (const s of srcs) {
        const mine = this._labels.K_PRESS.map(([p]) => keys.find((k) => k.source === s && k.press === p)).filter(Boolean);
        kc.content.append(this._row(this._kSrc(s), { status: mine.length ? mine.map((k) => `${this._kPress(k.press)}: ${this._gAct(k)}`).join(" · ") : this._t("frei, meldet nur an HA") },
          this._el("button", { class: "t", onclick: () => this._kOpen(d, s) }, this._t("Bearbeiten"))));
      }
      out.push(this._sec(kc, ["gestures.keys"], this._t("Tasten")));
    }
    return out;
  }

  // Belegte Tasten, deren Hardware im Bereich Hardware abgewählt ist (HP-146): Funktion → Namen der Quellen
  _keysOff(d) {
    const off = d.off || [];
    const feat = (src) => (src === "input_1" ? "input_1" : "buttons");
    return [...new Set((d.keys || []).filter((k) => off.includes(feat(k.source))).map((k) => this._kSrc(k.source)))];
  }

  _keysNote(d) {
    const ks = this._keysOff(d);
    return ks.length ? this._el("div", { class: "lockwhy solo" }, this._el("span", {}, this._t("Im Bereich Hardware abgewählt, die Belegung wirkt nicht: {0}.", ks.join(", "))),
      this._el("button", { type: "button", onclick: () => this._goTo("hardware", "c:" + this._t("Relais und Eingänge")) }, this._t("Ändern"))) : null;
  }

  // Aktion lesbar (ohne „App:“) mit Ziel
  _gAct(c) {
    const st = this._hass?.states || {};
    const l = (this._labels.G_ACTIONS.find(([k]) => k === c.action) || [c.action, c.action])[1].replace(/^App\s?:\s*/, "");
    if (!c.target) return l;
    const t = ["entity", "toggle", "script"].includes(c.action) ? (st[c.target]?.attributes?.friendly_name || c.target) : c.target;
    return `${l}: ${t}`;
  }

  // ab 1.3.0: Ziel je Aktion (Gesten und Tasten gemeinsam); e = Editor-Zustand mit action/target, d = Display
  _actTarget(e, d, upd) {
    const out = [];
    if (e.action === "script") out.push(this._row(this._t("Skript"), null, this._entityPicker(e.target, { domains: ["script"], label: this._t("Skript") }, (x) => upd({ target: x }))));
    if (e.action === "entity") out.push(this._row(this._t("Entität"), { help: this._t("Steht sie auf einer Seite des Dashboards, wechselt das Display dorthin und öffnet die Details; sonst Details als Pop-up") },
      this._entityPicker(e.target, { label: this._t("Entität") }, (x) => upd({ target: x }))));
    if (e.action === "toggle") out.push(this._row(this._t("Entität"), { help: this._t("Schaltet ein oder aus (Licht, Schalter, Abdeckung, Medienplayer …)") },
      this._entityPicker(e.target, { domains: TOGGLE_DOMAINS, label: this._t("Entität") }, (x) => upd({ target: x }))));
    if (e.action === "view") {
      const views = (this._viewsOf(d) || []).map(([p, t]) => [p, t]);
      out.push(this._row(this._t("Ansicht"), { help: this._t("Seite des Dashboards, das das Display zeigt") },
        views.length ? this._select(e.target, [["", this._t("– bitte wählen –")], ...views], (x) => upd({ target: x })) : this._el("span", { class: "val" }, this._t("Lädt …"))));
    }
    if (e.action === "dashboard") {
      const [dash, view = ""] = (e.target || "").split("/");
      const dl = this._dashList();
      const set = (a, v) => upd({ target: a ? (v ? `${a}/${v}` : a) : "" });
      out.push(this._row(this._t("Dashboard"), { help: this._t("Das Display zeigt dieses Dashboard, bis Startansicht, Schoner oder Aufwecken zum eigenen zurückführen") },
        dl ? this._select(dash, [["", this._t("– bitte wählen –")], ...dl], (x) => set(x, "")) : this._el("span", { class: "val" }, this._t("Lädt …"))));
      if (dash) {
        const views = (this._viewsOf({ target: dash }) || []).filter((x) => !x[2]).map(([p, t]) => [p, t]);
        out.push(this._sub(this._row(this._t("Ansicht"), null, this._select(view, [["", this._t("Erste Ansicht")], ...views], (x) => set(dash, x)))));
      }
    }
    return out;
  }

  // ab 1.3.0: Dashboards [url_path, Titel] (null = lädt)
  _dashList() {
    if (this._dashes === undefined) {
      this._dashes = null;
      this._hass.callWS({ type: "lovelace/dashboards/list" })
        .then((l) => { this._dashes = [["home", this._t("Übersicht")], ["lovelace", "Dashboard (lovelace)"], ...(l || []).filter((x) => x.url_path).map((x) => [x.url_path, x.title || x.url_path])]; this._render(); })
        .catch(() => { this._dashes = []; this._render(); });
    }
    return this._dashes;
  }

  _kSrc(src) {
    if (src === "power") return this._t("Ein/Aus-Taste");
    if (src === "input_1") return this._t("Schalteingang");
    return this._t("Taste {0}", (src || "").replace("button_", ""));
  }

  _kPress(p) { return (this._labels.K_PRESS.find(([k]) => k === p) || [p, p])[1]; }

  // ab 3.2.9a12: Fenster je Taste mit allen Druckarten (Kurz, Doppelt, Dreifach, Lang)
  _kOpen(d, src) {
    const map = {};
    for (const k of d.keys || []) if (k.source === src) map[k.press] = { action: k.action, target: k.target || "" };
    this._kEdit = { dev: d.id, src, map, err: "" };
    this._openModal({ title: this._kSrc(src), body: () => this._kBody() });
  }

  _kBody() {
    const e = this._kEdit;
    const d = (this._data?.displays || []).find((x) => x.id === e.dev);
    if (!d) return [];
    const acts = [["", this._t("Nur an HA melden")], ...this._labels.G_ACTIONS.filter(([a]) => a !== "ha" && !SAVER_ONLY.includes(a))];
    const rows = [];
    for (const [p, label] of this._labels.K_PRESS) {
      const cur = e.map[p];
      rows.push(this._row(label, null, this._select(cur?.action || "", acts, (x) => { if (x) e.map[p] = { action: x, target: "" }; else delete e.map[p]; e.err = ""; this._render(); })));
      if (cur) rows.push(...this._actTarget(cur, d, (ch) => { Object.assign(cur, ch); e.err = ""; this._render(); }).map((r) => this._sub(r)));
    }
    const out = [this._exp("keymap", this._t("Belegung"), "mdi:gesture-tap-button", rows),
      this._el("div", { class: "muted", style: "margin-top:8px" }, this._t("Lang = mindestens 1 s gehalten; doppelt und dreifach mit höchstens 0,4 s Pause"))];
    if (e.err) out.push(this._el("div", { class: "err" }, e.err));
    out.push(this._el("div", { class: "row" }, this._el("span", { style: "flex:1" }),
      this._el("button", { class: "t", onclick: () => this._closeModal() }, this._t("Abbrechen")),
      this._el("button", { class: "b", onclick: async () => {
        const mine = Object.entries(e.map).map(([press, a]) => ({ source: e.src, press, action: a.action, ...(a.target ? { target: a.target } : {}) }));
        if (mine.some((k) => ["script", "entity", "toggle", "view", "dashboard"].includes(k.action) && !k.target)) { e.err = this._t("Ziel fehlt"); this._render(); return; }
        const list = [...(d.keys || []).filter((k) => k.source !== e.src), ...mine];
        if (await this._call({ type: "hapanel/config/keys", device_id: d.id, keys: list })) this._closeModal();
      } }, this._t("Speichern"))));
    return out;
  }

  _gOpen(d, idx) {
    const g = idx >= 0 ? d.gestures[idx] : null;
    this._gEdit = { dev: d.id, idx, name: g?.name || "", seq: g ? g.seq.split(",") : [], action: g?.action || "ha", target: g?.target || "",
      where: g?.where || "dashboard", fingers: "1", err: "" };
    this._openModal({ title: idx >= 0 ? this._t("Geste bearbeiten") : this._t("Geste anlegen"), wide: true, body: () => this._gBody() });
  }

  // ab 3.2.9a12: „Gilt im“ Dashboard/Schoner/beide, Schritte als Symbol-Knöpfe, im Schoner nur ein Schritt
  _gBody() {
    const e = this._gEdit;
    const d = (this._data?.displays || []).find((x) => x.id === e.dev);
    if (!d) return [];
    const upd = (ch) => { Object.assign(this._gEdit, ch, { err: "" }); this._render(); };
    const single = e.where !== "dashboard";
    const okFor = (w, seq) => {
      const s = seq.join(",");
      if (w === "saver") return /^((left|right|up|down)[1-3]|tap1,tap1)$/.test(s);
      if (w === "both") return /^(left|right|up|down)[23]$/.test(s);
      return true;
    };
    const head = [
      this._row(this._t("Gilt im"), { help: this._t("Im Schoner gibt es nur einzelnes Wischen (1 bis 3 Finger) und Doppeltippen, denn einfaches Tippen beendet ihn. Für beide nur Wischen mit 2 oder 3 Fingern, weil ein Finger im Dashboard normale Bedienung ist.") },
        this._seg(e.where, [["dashboard", this._t("Dashboard")], ["saver", this._t("Schoner")], ["both", this._t("Beide")]], (x) => upd({
          where: x, seq: okFor(x, e.seq) ? e.seq : [], fingers: x === "both" && e.fingers === "1" ? "2" : e.fingers,
          action: x !== "saver" && SAVER_ONLY.includes(e.action) ? "ha" : x === "saver" || !SAVER_ONLY.includes(e.action) ? e.action : "ha" }), true)),
      this._row(this._t("Name"), { help: this._t("Erscheint als Ereignistyp der Entität „Geste“ (bei „Nur Ereignis“) und im Protokoll") },
        this._el("input", { type: "text", value: e.name, placeholder: this._t("z. B. Licht an"), onchange: (ev) => { e.name = ev.target.value; } }))];
    const seqRow = this._row(this._t("Ablauf"), null,
      single ? null : this._el("button", { class: "t", disabled: !e.seq.length, onclick: () => upd({ seq: e.seq.slice(0, -1) }) }, this._t("Letzten entfernen")));
    seqRow.querySelector("label").append(this._el("div", { class: "gseq" }, e.seq.length ? e.seq.map((t, i) => this._el("span", { class: "gchip" }, `${single ? "" : `${i + 1}. `}${this._gTok(t)}`))
      : this._el("span", { class: "muted" }, single ? this._t("Unten eine Geste wählen.") : this._t("Noch keine Geste – unten Schritte hinzufügen (bis zu 12)."))));
    const ICONS = { tap: "mdi:gesture-tap", long: "mdi:gesture-tap-hold", left: "mdi:gesture-swipe-left", right: "mdi:gesture-swipe-right", up: "mdi:gesture-swipe-up",
      down: "mdi:gesture-swipe-down", fromleft: "mdi:chevron-double-right", fromright: "mdi:chevron-double-left", fromtop: "mdi:chevron-double-down", frombottom: "mdi:chevron-double-up" };
    let bases = this._labels.G_BASE;
    if (single) bases = bases.filter(([b]) => ["left", "right", "up", "down"].includes(b));
    const btns = bases.map(([b, l]) => this._el("button", { type: "button", disabled: !single && e.seq.length >= 12, onclick: () => {
      const f = b.startsWith("from") ? "1" : e.fingers;
      upd({ seq: single ? [b + f] : [...e.seq, b + f] });
    } }, this._el("ha-icon", { icon: ICONS[b] }), this._el("span", {}, l)));
    if (e.where === "saver") btns.push(this._el("button", { type: "button", onclick: () => upd({ seq: ["tap1", "tap1"] }) },
      this._el("ha-icon", { icon: "mdi:gesture-double-tap" }), this._el("span", {}, this._t("Doppelt tippen"))));
    const fingerOpts = [["1", "1"], ["2", "2"], ["3", "3"]].filter(([f]) => e.where !== "both" || f !== "1");
    const steps = [seqRow,
      this._el("div", { class: "gbtns" }, ...btns),
      this._row(this._t("Finger"), { help: this._t("Gilt für Tippen und Wischen; vom Rand immer mit einem Finger. Mehrere Schritte mit höchstens 0,7 s Pause bilden eine Folge.") },
        this._seg(e.fingers, fingerOpts.map(([f, l]) => [f, l]), (x) => upd({ fingers: x }), true))];
    const acts = this._labels.G_ACTIONS.filter(([a]) => (e.where === "saver" ? a !== "saver" : !SAVER_ONLY.includes(a)));
    const act = [this._row(this._t("Aktion"), null, this._select(e.action, acts, (x) => upd({ action: x, target: "" }))), ...this._actTarget(e, d, upd).map((r) => this._sub(r))];
    const out = [this._exp("g", this._t("Geste"), "mdi:gesture", [...head, ...steps]), this._exp("a", this._t("Aktion"), "mdi:play-circle-outline", act)];
    if (e.err) out.push(this._el("div", { class: "err" }, e.err));
    const others = d.gestures.filter((_, i) => i !== e.idx);
    const scopes = (w) => (w === "both" ? ["dashboard", "saver"] : [w || "dashboard"]);
    const save = async (list) => { if (await this._call({ type: "hapanel/config/gestures", device_id: d.id, gestures: list })) this._closeModal(); };
    out.push(this._el("div", { class: "row" },
      // ab 0.64.0 (R6): Löschen zweistufig
      e.idx >= 0 ? this._el("button", { class: "t danger", onclick: () => {
        if (this._armed !== "gesture") { this._armed = "gesture"; this._render(); setTimeout(() => { if (this._armed === "gesture") { this._armed = null; this._render(); } }, 4000); return; }
        this._armed = null; save(others);
      } }, this._armed === "gesture" ? this._t("Wirklich?") : this._t("Löschen")) : null,
      this._el("span", { style: "flex:1" }),
      this._el("button", { class: "t", onclick: () => this._closeModal() }, this._t("Abbrechen")),
      this._el("button", { class: "b", onclick: () => {
        const seq = e.seq.join(",");
        let err = "";
        if (!e.name.trim()) err = this._t("Name fehlt");
        else if (!e.seq.length) err = this._t("Erst Schritte hinzufügen");
        else if (!okFor(e.where, e.seq)) err = this._t("Diese Geste geht dort nicht");
        else if (e.where === "dashboard" && e.seq.length === 1 && /^(tap|long|left|right|up|down)1$/.test(e.seq[0])) err = this._t("Mit einem Finger ist das im Dashboard normale Bedienung: 2 oder 3 Finger, vom Rand oder eine Folge nehmen");
        else if (e.where === "dashboard" && e.seq.every((t) => t === "tap1") && e.seq.length < 3) err = this._t("Zu einfach: Tippen allein braucht mindestens 3 Schritte");
        else if (others.some((g) => g.seq === seq && scopes(g.where).some((s) => scopes(e.where).includes(s)))) err = this._t("Diese Gestenfolge ist schon belegt");
        else if (["script", "entity", "toggle", "view", "dashboard"].includes(e.action) && !e.target) err = this._t("Ziel fehlt");
        if (err) { Object.assign(this._gEdit, { err }); this._render(); return; }
        const g = { name: e.name.trim(), seq, action: e.action, ...(e.target ? { target: e.target } : {}), ...(e.where !== "dashboard" ? { where: e.where } : {}) };
        const list = [...d.gestures];
        if (e.idx >= 0) list[e.idx] = g; else list.push(g);
        save(list);
      } }, this._t("Speichern"))));
    return out;
  }


  // HP-148: Dialog „Sprachassistent einrichten“ von HA (wie auf der Geräteseite); ist er noch nicht geladen, die Geräteseite
  // öffnen – dort steht derselbe Eintrag
  _voiceSetup(d) {
    // ab 3.2.2b1: im ESPHome-Modus gehört der Satellit zum ESPHome-Gerät des Displays
    const dev = d.voice_esp?.mode ? d.voice_esp.device_id : d.ha_device;
    if (!dev) return;
    d = { ...d, ha_device: dev };
    const tag = "ha-voice-assistant-setup-dialog";
    if (customElements.get(tag)) {
      this.dispatchEvent(new CustomEvent("show-dialog", { bubbles: true, composed: true,
        detail: { dialogTag: tag, dialogImport: () => Promise.resolve(), dialogParams: { deviceId: d.ha_device } } }));
      return;
    }
    history.pushState(null, "", `/config/devices/device/${d.ha_device}`);
    window.dispatchEvent(new CustomEvent("location-changed"));
    // die Geräteseite öffnet den Dialog selbst (_voiceAssistantSetup, HA ≥ 2024.12); fehlt die Methode, bleibt die Seite offen
    const find = (root, depth = 0) => {
      if (!root || depth > 12) return null;
      const hit = root.querySelector?.("ha-config-device-page");
      if (hit) return hit;
      for (const el of root.querySelectorAll?.("*") || []) { const r = el.shadowRoot && find(el.shadowRoot, depth + 1); if (r) return r; }
      return null;
    };
    let tries = 0;
    const poll = () => {
      const page = find(document.querySelector("home-assistant")?.shadowRoot);
      if (page?.deviceId === d.ha_device && typeof page._voiceAssistantSetup === "function") { page._voiceAssistantSetup(); return; }
      if (++tries < 20) setTimeout(poll, 400);
    };
    setTimeout(poll, 400);
  }

  _voice(d) {
    const v = d.voice || {};
    const save = (changes) => this._call({ type: "hapanel/config/voice", device_id: d.id, changes });
    const tones = { blip: this._t("Blip"), chime: this._t("Zwei-Ton-Gong"), computer: this._t("Computer"), robot: this._t("Roboter"), click: this._t("Klick"),
      ack: this._t("Verstanden"), soft: this._t("Sanft") };
    const toneName = (x) => tones[x] || x;
    const visuals = { off: this._t("Aus"), edge: this._t("Leuchtrand"), bubble: this._t("Blase"), both: this._t("Beides") };
    const colors = d.voice_colors || {};
    const colorName = { blue: this._t("Blau"), violet: this._t("Violett"), green: this._t("Grün"), orange: this._t("Orange"), red: this._t("Rot"),
      cyan: this._t("Türkis"), pink: this._t("Pink"), white: this._t("Weiß") };
    const preview = (tone, volume) => this._hass.callWS({ type: "hapanel/config/voice_preview", device_id: d.id, tone: tone || "blip", volume: volume ?? 100 })
      .catch((e) => { this._msg = this._t("Fehler: {0}", e.message || e); this._render(); });
    // ab 3.1.8b1 (Int#59): Ladestand des eigenen Aktivworts (meldet das Display)
    const vc = d.voice_custom || {};
    const customStatus = !v.custom_url ? null
      : vc.state === "ok" ? this._t("Geladen: {0}", vc.name || this._t("Eigenes Aktivwort"))
      : vc.state === "error" ? this._t("Lädt nicht: {0}", vc.error || "?")
      : vc.state === "pending" ? this._t("Wird vom Display geladen …")
      : this._t("Bei Aktivwort 1 oder 2 wählen");
    const customSum = v.custom_url ? customStatus : this._t("Aus");
    // ab 3.2.1b1 (Int#64): Mikrofon-Aufbereitung
    // ab 3.2.6b6: Mikrofonlautstärke als Faktor (Standard, 2-fach …); gespeichert bleibt Prozent, krumme Altwerte bleiben wählbar
    const micFactor = (pct) => this._t("{0}-fach", (pct / 100).toLocaleString(this._language));
    const micSteps = [100, 200, 300, 400, 500, 600, 800, 1000];
    const micCur = v.mic_volume ?? 100;
    const micOpts = (micSteps.includes(micCur) ? micSteps : [...micSteps, micCur].sort((a, b) => a - b))
      .map((x) => [String(x), x === 100 ? this._t("Standard") : micFactor(x)]);
    const noise = { off: this._t("Aus"), low: this._t("Niedrig"), medium: this._t("Mittel"), high: this._t("Hoch"), max: this._t("Maximal") };
    const micParts = [(v.auto_gain || 0) > 0 ? this._t("Verstärkung {0} dB", v.auto_gain) : null,
      (v.noise_suppression || "off") !== "off" ? this._t("Rauschunterdrückung {0}", noise[v.noise_suppression] || v.noise_suppression) : null,
      (v.mic_volume ?? 100) !== 100 ? this._t("Lautstärke {0}", micFactor(v.mic_volume)) : null].filter(Boolean);
    const micSum = micParts.length ? micParts.join(" · ") : this._t("Unverändert");
    const card = this._card(this._t("Sprachassistent"), { help: this._t("Aktivwort auf dem Display, Antwort vom Assistenten in HA") });
    const c = card.content;
    // ab 3.1.5rc1 (HP-148): nach dem Einschalten gleich die Einrichtung des Sprachassistenten von HA öffnen
    this._headToggle(card, !!v.enabled, (on) => save({ enabled: on }).then(() => { if (on && !v.enabled) setTimeout(() => this._voiceSetup(d), 1500); }), this._eyeFor(d, "voice_assistant"), "voice_assistant");
    this._sec(card, ["voice.enabled", "voice.wake_word", "voice.wake_word_2"], this._t("Sprachassistent"));
    if (!v.enabled) return card;
    // ab 3.2.2b1 (App 3.4.2b3): Sprache über das ESPHome-Gerät – Aktivwörter, Assistenten und eigene Wörter wählt man dort
    const esp = d.voice_esp?.mode ? d.voice_esp : null;
    const openEsp = () => { history.pushState(null, "", `/config/devices/device/${esp.device_id}`); window.dispatchEvent(new CustomEvent("location-changed")); };
    if (esp) c.append(this._row(this._t("Über ESPHome"), { help: this._t("Aktivwörter, Assistenten und eigene Aktivwörter (Ordner /config/custom_wake_words) wählst du am ESPHome-Gerät des Displays, wie bei Voice PE. Ton, Anzeige und Mikrofon bleiben hier.") },
      this._el("button", { class: "t", onclick: openEsp }, this._t("ESPHome-Gerät öffnen"))));
    if (d.ha_device) c.append(this._row(this._t("In Home Assistant einrichten"), { help: this._t("Assistent von Home Assistant für Sprach-Satelliten: Aktivwort testen, Assistent und Stimme wählen.") },
      this._el("button", { class: "t", onclick: () => this._voiceSetup(d) }, this._t("Einrichten …"))));
    // ab 3.2.4b6: pausieren statt ausschalten – Satellit, Assistenten und ESPHome-Gerät bleiben (App ab 3.4.4b6)
    c.append(this._eyed(this._ck(this._row(this._t("Pausiert"), { help: this._t("Hört nicht auf das Aktivwort, kein Ton und kein Leuchtrand. Anders als Ausschalten bleibt die Einrichtung erhalten. Ansagen und Timer laufen weiter. Gut für den Modus „Nicht stören“.") },
      this._toggle(!!v.paused, (on) => save({ paused: on }))), "paused"), d, "voice_pause"));
    if (!esp) c.append(this._eyed(this._ck(this._row(this._t("Aktivwort"), { help: this._t("Den Assistenten wählt die Entität „Assistent“ des Displays") }, this._pick(v.wake_word, Object.entries(d.wake_words || {}), (w) => save({ wake_word: w }))), "wake_word"), d, "voice_wake_word"));
    // ab 3.0.2b5 (HA-Panel#48): zweites Aktivwort mit eigenem Assistenten (wie Voice PE)
    const ww2 = esp ? "esp" : (v.wake_word_2 || "off");
    if (!esp) c.append(this._eyed(this._ck(this._row(this._t("Zweites Aktivwort"), { help: this._t("Beide Wörter hören gleichzeitig. Den Assistenten dafür wählt die Entität „Assistent 2“ des Displays") },
      this._pick(ww2, [["off", this._t("Aus")], ...Object.entries(d.wake_words || {}).filter(([k]) => k !== v.wake_word)], (w) => save({ wake_word_2: w }))), "wake_word_2"), d, "voice_wake_word_2"));
    // ab 3.0.0b7 (HP-135): Untermenü „Erkennung“ statt „Erweitert“
    c.append(this._tiles("features-voice", [{ id: "detect", icon: "mdi:microphone-settings", color: "var(--blue-color, #2196f3)", title: this._t("Erkennung"),
      ids: ["voice.sensitivity", "voice.sound", "voice.tone", "voice.tone_volume", "voice.think_tone", "voice.think_tone_volume"],
      sum: [this._t("Empfindlichkeit {0} %", v.sensitivity ?? "–"), v.sound ? toneName(v.tone) : this._t("Ton {0}", this._t("aus")),
        (v.think_tone || "off") !== "off" ? this._t("Nach dem Sprechen: {0}", toneName(v.think_tone)) : null].filter(Boolean).join(" · "), rows: [
        this._eyed(this._ck(this._row(this._t("Empfindlichkeit"), { help: this._t("Höher: erkennt leiser und weiter weg, aber öfter versehentlich") },
          this._num(v.sensitivity, { min: 0, max: 100, step: 5, unit: "%" }, (x) => save({ sensitivity: x }))), "sensitivity"), d, "voice_sensitivity"),
        this._eyed(this._ck(this._row(this._t("Ton beim Aktivwort"), null, this._toggle(v.sound, (on) => save({ sound: on }))), "sound"), d, "voice_sound"),
        // ab 3.0.2b1 (HA-Panel#48): Ton und Lautstärke wählbar, Vorhören auf dem Display (App ab 3.2b1)
        v.sound ? this._eyed(this._ck(this._row(this._t("Ton"), null,
          this._pick(v.tone || "blip", (d.voice_tones || []).map((x) => [x, toneName(x)]), (x) => save({ tone: x })),
          this._el("button", { class: "t", title: this._t("Auf dem Display abspielen"), onclick: () => preview(v.tone, v.tone_volume) }, this._t("Anhören"))), "tone"), d, "voice_tone") : null,
        v.sound ? this._eyed(this._ck(this._row(this._t("Lautstärke"), null,
          this._num(v.tone_volume ?? 100, { min: 0, max: 100, step: 5, unit: "%" }, (x) => save({ tone_volume: x }))), "tone_volume"), d, "voice_tone_volume") : null,
        // ab 3.2.8rc4 (App ab 3.4.7rc3): Ton, sobald HA das Satzende erkannt hat – spielt immer am Display, auch wenn die
        // Antwort auf einem Lautsprecher kommt; nie während der Aufnahme (das Mikrofon sendet dann schon nicht mehr)
        this._eyed(this._ck(this._row(this._t("Ton nach dem Sprechen"), { help: this._t("Kurzer Ton am Display, sobald du fertig gesprochen hast und der Assistent arbeitet. Er füllt die Wartezeit bis zur Antwort und kommt immer vom Display, auch wenn die Antwort auf einem Lautsprecher läuft. Unabhängig vom Ton beim Aktivwort.") },
          this._pick(v.think_tone || "off", [["off", this._t("Aus")], ...(d.voice_think_tones || []).filter((x) => x !== "off").map((x) => [x, toneName(x)])], (x) => save({ think_tone: x })),
          (v.think_tone || "off") !== "off" ? this._el("button", { class: "t", title: this._t("Auf dem Display abspielen"), onclick: () => preview(v.think_tone, v.think_tone_volume ?? 70) }, this._t("Anhören")) : null), "think_tone"), d, "voice_think_tone"),
        (v.think_tone || "off") !== "off" ? this._eyed(this._ck(this._row(this._t("Lautstärke"), null,
          this._num(v.think_tone_volume ?? 70, { min: 0, max: 100, step: 5, unit: "%" }, (x) => save({ think_tone_volume: x }))), "think_tone_volume"), d, "voice_think_tone_volume") : null] },
      // ab 3.2.1b1 (Int#64): Mikrofon-Aufbereitung in HA (AudioSettings wie bei ESPHome-Satelliten), für beide Aktivwörter
      { id: "mic", icon: "mdi:microphone", color: "var(--orange-color, #ff9800)", title: this._t("Mikrofon"),
        ids: ["voice.auto_gain", "voice.noise_suppression", "voice.mic_volume"],
        sum: micSum, rows: [
          this._eyed(this._ck(this._row(this._t("Automatische Verstärkung"), { help: this._t("Hebt leise Sprache an, bevor sie zur Spracherkennung geht (0 = aus, bis 31 dB). Hilft, wenn oft „Kein Text erkannt“ kommt.") },
            this._num(v.auto_gain ?? 0, { min: 0, max: 31, step: 1, unit: "dB" }, (x) => save({ auto_gain: x }))), "auto_gain"), d, "voice_auto_gain"),
          this._eyed(this._ck(this._row(this._t("Rauschunterdrückung"), { help: this._t("Filtert gleichmäßige Geräusche wie Lüfter oder Brummen. Hohe Stufen können die Stimme verfärben.") },
            this._pick(v.noise_suppression || "off", Object.entries(noise), (x) => save({ noise_suppression: x }))), "noise_suppression"), d, "voice_noise_suppression"),
          this._eyed(this._ck(this._row(this._t("Mikrofonlautstärke"), { help: this._t("Verstärkt das Mikrofon um einen festen Faktor (Standard = unverändert). Zu hoch übersteuert und verschlechtert die Erkennung.") },
            this._select(String(micCur), micOpts, (x) => save({ mic_volume: Number(x) }))), "mic_volume"), d, "voice_mic_volume")] },
      // ab 3.0.2b2 (HA-Panel#48): optischer Hinweis – Leuchtrand am Bildschirmrand und/oder Blase unten mit Text (App ab 3.2b3)
      { id: "visual", icon: "mdi:television-ambient-light", color: colors[v.color] || "var(--blue-color, #2196f3)", title: this._t("Anzeige"), ids: ["voice.visual", "voice.color"],
        sum: visuals[v.visual || "off"], rows: [
          this._eyed(this._ck(this._row(this._t("Optischer Hinweis"), { help: this._t("Leuchtrand: Bildschirmrand leuchtet beim Zuhören, Lichtbogen beim Verarbeiten, kurz grün bei der Antwort. Blase: Symbol unten mit erkanntem Satz und Antwort.") },
            this._pick(v.visual || "off", Object.entries(visuals), (x) => save({ visual: x }))), "visual"), d, "voice_visual"),
          (v.visual || "off") !== "off" ? this._eyed(this._ck(this._row(this._t("Farbe"), { help: this._t("Farbe beim Zuhören, damit man sieht, welches Aktivwort erkannt wurde") },
            this._pick(v.color || "blue", Object.keys(colors).map((x) => [x, colorName[x] || x]), (x) => save({ color: x }))), "color"), d, "voice_color") : null] },
      // ab 3.2.8b8 (App ab 3.4.7b8): Antworten und Ansagen auf dem Lautsprecher des Displays
      { id: "output", icon: "mdi:speaker", color: "var(--green-color, #4caf50)", title: this._t("Ausgabe"), ids: ["voice.display_gain_db", "voice.speaker", "voice.speaker_voice", "voice.speaker_chime"],
        sum: v.speaker && (v.speaker_voice || "display") !== "display"
          ? this._t("Lautsprecher: {0}", this._hass.states[v.speaker]?.attributes?.friendly_name || v.speaker) : this._t("Display"), rows: [
          this._ck(this._row(this._t("Sprachverstärkung am Display"), { help: this._t("Nur für Sprachantworten und Ansagen am Display. 0 dB = aus. Hohe Werte können verzerren. Erfordert App-Unterstützung.") },
            this._num(v.display_gain_db ?? 0, { min: 0, max: 15, step: 1, unit: "dB" }, (x) => save({ display_gain_db: x }))), "display_gain_db"),
          this._speakerRow(d),
          v.speaker ? this._ck(this._row(this._t("Sprachantworten und Ansagen"), { help: this._t("Display: wie bisher. Lautsprecher: Antworten und Ansagen kommen nur vom Lautsprecher; bei Rückfragen hört das Display danach wieder zu. Beide: gleichzeitig. Ist der Lautsprecher nicht erreichbar, spielt das Display.") },
            this._pick(v.speaker_voice || "display", this._speakerTargets(), (x) => save({ speaker_voice: x }))), "speaker_voice") : null,
          // ab 3.2.8b9: Vorab-Gong von Music Assistant (aus = Antwort beginnt früher)
          v.speaker && d.speaker_ma ? this._ck(this._row(this._t("Music-Assistant-Hinweiston bei Ansagen"), { help: this._t("Music Assistant spielt vor jeder Ansage einen kurzen Gong (gut 2 Sekunden). Immer: wie am Player in Music Assistant eingestellt. Nicht bei Sprachantworten: Antworten kommen ohne Gong und damit früher, Ansagen aus Automationen behalten ihn. Nie: kein Gong. Vor dem Timer-Klingeln kommt kein Gong, der Klingelton ist der Hinweis.") },
            this._pick(v.speaker_chime || "player", [["player", this._t("Immer (Einstellung des Players)")], ["announce", this._t("Nicht bei Sprachantworten")], ["off", this._t("Nie")], ...(v.speaker_chime === "on" ? [["on", this._t("An")]] : [])], (x) => save({ speaker_chime: x }))), "speaker_chime") : null] },
      ww2 !== "off" ? { id: "ww2", icon: "mdi:account-voice", color: colors[v.color_2] || "var(--purple-color, #926bc7)", title: (d.wake_words || {})[ww2] || this._t("Zweites Aktivwort"),
        ids: ["voice.sensitivity_2", "voice.tone_2", "voice.tone_volume_2", "voice.color_2"],
        sum: [this._t("Empfindlichkeit {0} %", v.sensitivity_2 ?? "–"), v.sound ? toneName(v.tone_2) : this._t("Ton {0}", this._t("aus"))].join(" · "), rows: [
          this._eyed(this._ck(this._row(this._t("Empfindlichkeit"), null,
            this._num(v.sensitivity_2 ?? 50, { min: 0, max: 100, step: 5, unit: "%" }, (x) => save({ sensitivity_2: x }))), "sensitivity_2"), d, "voice_sensitivity_2"),
          v.sound ? this._eyed(this._ck(this._row(this._t("Ton"), null,
            this._pick(v.tone_2 || "chime", (d.voice_tones || []).map((x) => [x, toneName(x)]), (x) => save({ tone_2: x })),
            this._el("button", { class: "t", title: this._t("Auf dem Display abspielen"), onclick: () => preview(v.tone_2, v.tone_volume_2) }, this._t("Anhören"))), "tone_2"), d, "voice_tone_2") : null,
          v.sound ? this._eyed(this._ck(this._row(this._t("Lautstärke"), null,
            this._num(v.tone_volume_2 ?? 100, { min: 0, max: 100, step: 5, unit: "%" }, (x) => save({ tone_volume_2: x }))), "tone_volume_2"), d, "voice_tone_volume_2") : null,
          (v.visual || "off") !== "off" ? this._eyed(this._ck(this._row(this._t("Farbe"), null,
            this._pick(v.color_2 || "violet", Object.keys(colors).map((x) => [x, colorName[x] || x]), (x) => save({ color_2: x }))), "color_2"), d, "voice_color_2") : null] } : null,
      // ab 3.1.8b1 (Int#59): eigenes Aktivwort per microWakeWord-Manifest (App ab 3.3.9b2 lädt und prüft es)
      esp ? null : { id: "custom", icon: "mdi:account-voice-outline", color: "var(--teal-color, #009688)", title: this._t("Eigenes Aktivwort"), ids: ["voice.custom_url"],
        sum: customSum, rows: [
          this._ck(this._row(this._t("Manifest-URL"), { help: this._t("microWakeWord-v2-Manifest (.json, wie bei ESPHome); das .tflite-Modell liegt daneben. Dateien z. B. nach /config/www/wakewords/ legen und /local/wakewords/name.json eintragen. Danach ist das Wort bei Aktivwort 1 oder 2 wählbar."), status: customStatus },
            this._text(v.custom_url || "", { placeholder: "/local/wakewords/hey_aether.json" }, (x) => save({ custom_url: x }))), "custom_url")] }]));
    return card;
  }

  // ab 0.58.0 (HP-101): Befehle ans Display mit Warte-Fenster (ab 400 ms), danach „Übernommen“ bzw. Fehler mit OK.
  _wait(label) {
    let box = null, done = false;
    const show = () => {
      if (done) return;
      box = this._el("div", { class: "waitbg" }, this._el("div", { class: "waitbox" },
        this._el("div", { class: "spin" }), this._el("div", { class: "wt" }, label || this._t("Wird an das Display gesendet …")),
        this._el("div", { class: "ws" }, this._t("Warte auf Antwort des Displays"))));
      this.shadowRoot.append(box);
      this._waitBox = box;
    };
    const close = () => { if (box) { box.remove(); if (this._waitBox === box) this._waitBox = null; } };
    // ab 0.64.0 (R5): Fenster erst, wenn das Display länger braucht; sonst nur der Hinweis unten
    const timer = setTimeout(show, 1200);
    return {
      ok: (text) => {
        done = true; clearTimeout(timer);
        if (!box) { this._toast(text || this._t("Übernommen")); return; }
        box.firstChild.replaceChildren(this._el("div", { class: "okmark" }, "✓"), this._el("div", { class: "wt" }, text || this._t("Übernommen")));
        setTimeout(close, 900);
      },
      fail: (err) => {
        done = true; clearTimeout(timer);
        if (!box) { this._toast(this._t("Fehler: {0}", err), true); return; }
        box.firstChild.replaceChildren(this._el("div", { class: "errmark" }, "!"), this._el("div", { class: "wt" }, this._t("Display hat nicht bestätigt")),
          this._el("div", { class: "ws" }, String(err)), this._el("button", { class: "t", onclick: close }, "OK"));
      },
    };
  }

  _waitLabel(msg) {
    const k = msg.key;
    if (k === "restart_app") return this._t("App wird neu gestartet …");
    if (k === "reboot") return this._t("Display wird neu gestartet …");
    if (msg.type === "hapanel/config/thermostat") return this._t("Thermostat wird übertragen …");
    return null;
  }

  // --- Einrichtungs-Assistenten (ab 3.3.2b2) ---
  // Ein Assistent führt Schritt für Schritt durch eine große Funktion. Er baut keine eigenen Steuerelemente: jeder Schritt
  // holt die Zeilen aus den Karten der Bereiche (_wizTake), sie wirken sofort wie dort. Fortschritt und der Stand von vor dem
  // Start (für „Abbrechen“) liegen in der Integration (hapanel/config/wizard).
  _wizNames() {
    return { basic: this._t("Display-Grundeinstellungen"), saver: this._t("Bildschirmschoner"), modes: this._t("Benutzer und Modi"),
      presence: this._t("Anwesenheit"), voice: this._t("Sprachassistent"), thermostat: this._t("Thermostat und Relais"), timer: this._t("Timer"),
      badges: this._t("Live-Aktivitäten und Badges") };
  }

  // Bereich unsichtbar aufbauen (immer Standard, nie Modus-Ebene); je Zeichnen des Fensters höchstens einmal
  _wizArea(d, area) {
    const c = this._wizCache || (this._wizCache = new Map());
    if (c.has(area)) return c.get(area);
    const keep = [this._subp, this._subCap, this._resetTitles, this._modeLayer];
    this._subp = null; this._resetTitles = null; this._modeLayer = null; this._wizAll = true;
    let root;
    try { root = this._el("div", {}, ...this._areaBuild(d, area)().flat().filter(Boolean)); }
    catch (e) { root = this._el("div", {}); }
    finally { [this._subp, this._subCap, this._resetTitles, this._modeLayer] = keep; this._wizAll = false; }
    c.set(area, root);
    return root;
  }

  _wizCard(d, area, title) {
    return [...this._wizArea(d, area).querySelectorAll("ha-card, .card")]
      .find((x) => (x.querySelector(":scope > .card-header > .ctt")?.textContent || "").trim() === title) || null;
  }

  // Zeilen einer Karte: alle oder nur passende (only), ohne ausgeschlossene (not), bis vor (before) bzw. ab nach (after) einem Element.
  // Eingerückte Folgezeilen (.sub) einer gewählten Zeile kommen mit.
  _wizTake(d, area, title, o = {}) {
    const card = this._wizCard(d, area, title);
    if (!card) return [];
    const box = card.content && card.contains(card.content) ? card.content : card.querySelector(":scope > .card-content");
    let kids = [...(box?.children || [])].filter((k) => !k.matches(".effect"));
    const hit = (k, sels) => sels.some((s) => k.matches(s) || !!k.querySelector(s));
    if (o.before) { const i = kids.findIndex((k) => hit(k, [o.before])); if (i >= 0) kids = kids.slice(0, i); }
    if (o.after) { const i = kids.findIndex((k) => hit(k, [o.after])); kids = i >= 0 ? kids.slice(i + 1) : []; }
    if (o.only) {
      const out = [];
      let on = false;
      for (const k of kids) {
        if (hit(k, o.only)) { on = true; out.push(k); }
        else if (on && k.matches(".sub")) out.push(k);
        else on = false;
      }
      kids = out;
    }
    if (o.not) kids = kids.filter((k) => !hit(k, o.not));
    return kids;
  }

  _wizGrp(title, rows) { const r = (rows || []).filter(Boolean); return r.length ? [this._el("div", { class: "grp" }, this._el("span", {}, title)), ...r] : []; }

  _wizNote(text, go, label) {
    return this._el("div", { class: "lockwhy solo" }, this._el("span", {}, text),
      go ? this._el("button", { type: "button", onclick: go }, label || this._t("Ändern")) : null);
  }

  // Schritt „Name und Raum“: Name und Bereich des Geräts in Home Assistant
  _wizDevice(d) {
    const areas = Object.values(this._hass.areas || {}).map((a) => [a.area_id, a.name]).sort((a, b) => a[1].localeCompare(b[1]));
    const upd = async (changes) => {
      const w = this._wait(null);
      try { await this._hass.callWS({ type: "config/device_registry/update", device_id: d.ha_device, ...changes }); w.ok(); await this._reload(); }
      catch (e) { w.fail(e.message || e); }
    };
    if (!d.ha_device) return [this._row(this._t("Name"), null, this._el("span", { class: "val" }, d.name || "–")),
      this._el("div", { class: "muted" }, this._t("Das Gerät ist in Home Assistant noch nicht angelegt. Name und Raum lassen sich später auf der Geräteseite ändern."))];
    const cur = areas.find(([, n]) => n === d.area)?.[0] || "";
    return [
      this._wide(this._row(this._t("Name"), { help: this._t("Name des Geräts in Home Assistant. Er steht in den Reitern oben, in Entitäten und in Automationen.") },
        this._text(d.name || "", { placeholder: this._t("z. B. Display Flur") }, (x) => { if (x) upd({ name_by_user: x }); }))),
      this._row(this._t("Raum"), { help: this._t("Bereich in Home Assistant, in dem das Display hängt. Sprachbefehle wie „Licht an“ gelten dann für diesen Raum.") },
        this._select(cur, [["", this._t("– kein Raum –")], ...areas], (x) => upd({ area_id: x || null }))),
      this._row(this._t("Gerät öffnen"), { status: [d.model, d.app_version ? `App ${d.app_version}` : null].filter(Boolean).join(" · ") || null },
        this._el("button", { class: "t", type: "button", onclick: () => { history.pushState(null, "", `/config/devices/device/${d.ha_device}`); window.dispatchEvent(new CustomEvent("location-changed")); } }, this._t("Öffnen")))];
  }

  // Schritt „Hintergrund“ des Schoners: die drei Möglichkeiten als Bild, darunter die übrigen Zeilen der Karte
  _wizBackground(d) {
    const v = d.saver || {};
    const save = (x) => this._call({ type: "hapanel/config/saver", device_id: d.id, changes: { content: x } });
    const tile = (id, name, sub) => this._el("button", { type: "button", class: `wopt${v.content === id ? " on" : ""}`, role: "radio", "aria-checked": String(v.content === id),
      onclick: () => { if (v.content !== id) save(id); } },
    this._el("span", { class: `wth ${id}` }, id === "dashboard" ? [1, 2, 3, 4].map(() => this._el("i", {})) : this._el("b", {}, "12:41")),
    this._el("span", { class: "wopn" }, name), this._el("span", { class: "wops" }, sub));
    return this._el("div", { class: "wopts", role: "radiogroup", "data-ck": "content" },
      tile("clock", this._t("Schwarz"), this._t("Uhr und Infos auf dunklem Grund")),
      tile("photos", this._t("Fotos"), this._t("passend zu Wetter und Tageszeit")),
      tile("dashboard", this._t("Dashboard-Seite"), this._t("eine Seite, gedimmt")));
  }

  _wizDefs(d) {
    const sv = d.saver || {}, v = d.voice || {}, p = d.presence || {}, ps = d.presence_state || {};
    const on = (x) => (x ? this._t("an") : this._t("aus"));
    const take = (area, title, o) => this._wizTake(d, area, title, o);
    const cid = (k) => `[data-cid~="settings.${k}"]`;
    const ck = (k) => `[data-ck="${k}"]`;
    const txt = (k) => this._txt(d, k);
    const join = (...xs) => xs.filter(Boolean).join(" · ") || "–";
    const md = this._modeData && this._modeData.dev === d.id ? this._modeData : null;
    const N = this._wizNames();
    const sat = Object.values(d.entities || {}).find((id) => String(id).startsWith("assist_satellite."));
    const satSt = sat ? this._hass.states[sat] : null;
    const bg = { clock: this._t("Schwarz"), photos: this._t("Fotos"), dashboard: this._t("Dashboard-Seite") }[sv.content] || sv.content;
    const src = { weather: this._t("Wetter"), motif: this._t("Motiv"), own: this._t("Eigene"), entities: this._t("Bildentitäten"), ambient: this._t("Ambient") }[sv.photo_source || "weather"];
    const nGest = (d.gestures || []).filter((g) => g.where === "saver" || g.where === "both").length;
    const th = d.thermostat || {}, ts = d.thermo_state || {}, dr = this._draft || th, b = d.badges || {};
    const deg = (x) => (Math.round(Number(x) * 10) / 10).toLocaleString(this._language);
    const offNames = (d.off || []).filter((f) => (d.features || []).includes(f)).map((f) => this._labels.FEATURE_NAMES[f] || f);
    const all = [
      { key: "basic", icon: "mdi:tablet-dashboard", color: "var(--blue-color, #2196f3)", title: N.basic, sub: this._t("Name, Dashboard, Aussehen, Bildschirm, Funktionen"),
        cards: [["dash", this._t("Dashboard")], ["dash", this._t("Aussehen")], ["screen", this._t("Ohne Berührung")], ["screen", this._t("Aufwecken und wach halten")], ["screen", this._t("Helligkeit")], ["hardware", this._t("Lokale Steuerung")], ["hardware", this._t("Kamera-Livebild (WebRTC)")]],
        live: () => [[this._t("Verbindung"), d.online ? this._t("verbunden") : this._t("getrennt")], [this._t("Dashboard"), txt("dashboard")], [this._t("Theme"), txt("theme")],
          [this._t("Hell/Dunkel"), this._labels.MODE_LABEL[d.settings?.theme_mode?.value] || txt("theme_mode")], [this._t("Bildschirm"), txt("screen")],
          [this._t("Helligkeit"), (() => { const st = this._st(d, "screen"); return st?.state === "on" && st.attributes.brightness != null ? `${Math.round(st.attributes.brightness / 2.55)} %` : null; })()],
          [this._t("App"), d.app_version]],
        steps: [
          { id: "device", title: this._t("Name und Raum"), q: this._t("Wie heißt das Display und wo hängt es?"), text: this._t("Name und Raum gelten in ganz Home Assistant."),
            rows: () => this._wizDevice(d), sum: () => join(d.name, d.area) },
          { id: "dash", title: this._t("Dashboard"), q: this._t("Was soll das Display zeigen?"), text: this._t("Jedes Dashboard aus Home Assistant geht. Die übrigen Zeilen bestimmen, was drumherum zu sehen ist."),
            rows: () => [...take("dash", this._t("Dashboard"), { not: [".muted"] }), ...take("screen", this._t("Aufwecken und wach halten"), { only: [cid("home_on_wake")] })],
            sum: () => join(txt("dashboard"), d.settings?.header ? this._t("Titelleiste {0}", on(d.settings.header.value)) : null) },
          { id: "look", title: this._t("Aussehen"), q: this._t("Wie soll es aussehen?"), text: this._t("Theme und Hell/Dunkel wie in Home Assistant, aber eigens für dieses Display."),
            rows: () => take("dash", this._t("Aussehen")), sum: () => join(txt("theme"), this._labels.MODE_LABEL[d.settings?.theme_mode?.value] || txt("theme_mode")) },
          { id: "screen", title: this._t("Bildschirm"), q: this._t("Wie hell, und wann geht der Bildschirm aus?"), text: this._t("Der Bildschirmschoner hat seinen eigenen Assistenten. Hier geht es um Helligkeit, Ausschalten und Aufwecken."),
            rows: () => [...this._wizGrp(this._t("Helligkeit"), take("screen", this._t("Helligkeit"), { not: [ck("dim")] })),
              ...this._wizGrp(this._t("Ohne Berührung"), take("screen", this._t("Ohne Berührung"), { only: [cid("auto_off"), cid("screen_saver_delay")] })),
              ...this._wizGrp(this._t("Aufwecken"), take("screen", this._t("Aufwecken und wach halten"), { only: [cid("wake_on_touch"), cid("proximity_action"), cid("notification_action")] }))],
            sum: () => join(d.settings?.auto_brightness ? (d.settings.auto_brightness.value ? this._t("Helligkeit automatisch") : this._t("Helligkeit fest")) : null,
              d.settings?.auto_off?.value === false ? this._t("bleibt an") : txt("screen_saver_delay") ? this._t("aus nach {0}", txt("screen_saver_delay")) : null) },
          { id: "features", title: this._t("Funktionen"), q: this._t("Was soll das Display nicht tun?"), hide: () => !(d.features || []).length,
            text: this._t("Alles ist an. Schalte ab, was du nicht brauchst: abgewählte Funktionen verlieren ihre Entitäten in Home Assistant."),
            rows: () => [...this._wizGrp(this._t("Relais und Eingänge"), take("hardware", this._t("Relais und Eingänge"))),
              ...this._wizGrp(this._t("Sensoren und Kamera"), take("hardware", this._t("Sensoren und Kamera"))), ...this._wizGrp(this._t("Bluetooth"), take("hardware", this._t("Bluetooth")))],
            sum: () => (offNames.length ? this._t("abgewählt: {0}", offNames.join(", ")) : this._t("alles an")) },
          { id: "offline", title: this._t("Ohne HA"), q: this._t("Was zeigt das Display, wenn Home Assistant ausfällt?"),
            text: this._t("Die Lokale Steuerung bedient Thermostat, Relais und Timer direkt am Display. Sie kann sich bei einem Ausfall von selbst öffnen."),
            rows: () => take("hardware", this._t("Lokale Steuerung")), sum: () => this._offlineLabel(d) },
          { id: "webrtc", title: this._t("Kameras"), q: this._t("Sollen Kameras im Vollbild ohne Verzögerung laufen?"),
            text: this._t("Standard ist HLS: läuft überall, aber 2–3 Sekunden verzögert. WebRTC zeigt das Bild fast sofort und braucht dafür ein Modul von GitHub (7–12 MB) und etwas mehr Speicher."),
            rows: () => take("hardware", this._t("Kamera-Livebild (WebRTC)")), sum: () => this._t("WebRTC {0}", this._webrtcLabel(d)) },
          { id: "update", title: this._t("Updates"), q: this._t("Welche Updates soll das Display bekommen?"), text: this._t("Stabil: geprüfte Versionen. Beta: neue Funktionen früher, mit mehr Risiko. Installiert wird immer erst, wenn du es in Home Assistant startest."),
            rows: () => take("system", this._t("Updates")), sum: () => this._t("Kanal {0}", this._labels.CHANNEL_LABEL[d.settings?.update_channel?.value] || "–") }] },
      { key: "saver", icon: "mdi:image-multiple-outline", color: "var(--purple-color, #926bc7)", title: N.saver, sub: this._t("Wann, Hintergrund, Fotos, Inhalte, Gesten"), pane: "saver",
        cards: [["saver", this._t("Bildschirmschoner")], ["saver", this._t("Fotos")], ["saver", this._t("Dashboard-Seite")], ["saver", this._t("Inhalte")], ["saver", this._t("Tippen und Wischen im Schoner")],
          ["screen", this._t("Ohne Berührung")]], ids: ["saver.dim"], on: !!sv.enabled,
        steps: [
          { id: "when", title: this._t("Wann"), q: this._t("Wann soll der Bildschirmschoner kommen?"), text: this._t("Er erscheint nach der Wartezeit ohne Berührung. Jede Berührung führt zurück zum Dashboard."),
            rows: () => [...take("saver", this._t("Bildschirmschoner"), { only: [".mainsw"] }),
              ...(sv.enabled ? [...take("screen", this._t("Ohne Berührung"), { only: [ck("after"), cid("auto_off"), cid("screen_saver_delay")] }), ...take("screen", this._t("Helligkeit"), { only: [ck("dim")] })]
                : [this._el("div", { class: "muted" }, this._t("Schalte den Bildschirmschoner ein, dann geht es weiter."))])],
            sum: () => (sv.enabled ? join(this._t("nach {0}", this._dur(sv.after)), sv.dim ? this._t("Helligkeit {0} %", sv.dim) : null) : this._t("aus")) },
          { id: "bg", title: this._t("Hintergrund"), q: this._t("Was soll im Hintergrund zu sehen sein?"), hide: () => !sv.enabled,
            text: this._t("Uhr und Infos liegen immer obendrauf."),
            rows: () => [this._wizBackground(d), ...take("saver", this._t("Bildschirmschoner"), { only: [ck("weather"), '[data-ek="saver_weather_fx"]'] })],
            sum: () => join(bg, sv.weather ? (this._hass.states[sv.weather]?.attributes?.friendly_name || sv.weather) : null) },
          { id: "photos", title: sv.content === "dashboard" ? this._t("Dashboard-Seite") : this._t("Fotos"), hide: () => !sv.enabled || sv.content === "clock",
            q: sv.content === "dashboard" ? this._t("Welche Seite soll der Schoner zeigen?") : this._t("Woher kommen die Fotos?"),
            text: sv.content === "dashboard" ? this._t("Die Seite wird gedimmt gezeigt. Gut ist eine eigene Seite mit wenigen, großen Karten.") : this._t("Wetterfotos passen sich Wetter und Tageszeit an. Eigene Fotos kommen aus einem Medienordner in Home Assistant."),
            rows: () => (sv.content === "dashboard" ? take("saver", this._t("Dashboard-Seite")) : take("saver", this._t("Fotos"))),
            sum: () => (sv.content === "dashboard" ? (sv.view || "–") : join(src, sv.change_timer !== false && sv.photo_interval ? this._t("Wechsel nach {0}", this._dur(sv.photo_interval)) : null)) },
          { id: "content", title: this._t("Inhalte"), q: this._t("Was soll auf dem Schoner stehen?"), hide: () => !sv.enabled || sv.content === "dashboard",
            text: this._t("„Bearbeiten“ öffnet die Einstellungen eines Inhalts. Lage und Größe lassen sich auch direkt am Display verschieben."),
            rows: () => take("saver", this._t("Inhalte")),
            sum: () => join(this._t("Uhr"), sv.weather ? this._t("Wetter") : null, (sv.entities || []).length ? this._t("{0} Infos", (sv.entities || []).length) : null, (sv.media || []).length ? this._t("Wiedergabe") : null) },
          { id: "touch", title: this._t("Tippen und Wischen"), q: this._t("Was sollen Tippen und Wischen im Schoner tun?"), hide: () => !sv.enabled,
            text: this._t("Einfaches Tippen beendet den Schoner. Wischen und Doppeltippen lassen sich frei belegen."),
            rows: () => take("saver", this._t("Tippen und Wischen im Schoner")), sum: () => this._t("{0} Gesten im Schoner", nGest) }] },
      { key: "modes", icon: "mdi:account-switch-outline", color: "var(--teal-color, #009688)", title: N.modes, sub: this._t("Benutzer, Modi, Anzeige am Display, Umschalten"),
        cards: [["modes", this._t("Modi")]], on: !!(md && (md.modes.length || (md.persons || []).length)),
        live: () => { const st = md?.states?.[d.id], pst = md?.person_states?.[d.id];
          return [[this._t("Aktiver Modus"), md ? (md.modes.find((m) => m.id === st?.id)?.name || md.standard) : null],
            [this._t("Aktiver Benutzer"), md ? ((md.persons || []).find((x) => x.id === pst?.id)?.name || md.guest) : null],
            [this._t("Modi"), md ? String(md.modes.length) : null], [this._t("Benutzer"), md ? String((md.persons || []).length) : null]]; },
        steps: [
          { id: "persons", title: this._t("Benutzer"), q: this._t("Wer nutzt dieses Display?"), text: this._t("Ein Benutzer bringt seine eigenen Einstellungen mit, etwa Dashboard oder Termine. Ohne Benutzer gilt der Standard für alle."),
            rows: () => (md ? take("modes", this._t("Benutzer")) : [this._el("div", { class: "muted" }, this._t("Lädt …"))]), sum: () => (md ? this._t("{0} Benutzer", (md.persons || []).length) : "–") },
          { id: "modes", title: this._t("Modi"), q: this._t("Welche Modi brauchst du?"), text: this._t("Ein Modus stellt mehrere Einstellungen auf einmal um, etwa „Nicht stören“ oder „Schlafen“. „Bearbeiten“ öffnet sein Fenster: Name, Zeitplan und was er anders macht als der Standard."),
            rows: () => (md ? take("modes", this._t("Modi")) : [this._el("div", { class: "muted" }, this._t("Lädt …"))]), sum: () => (md ? (md.modes.map((m) => m.name).join(", ") || this._t("keine")) : "–") },
          { id: "show", title: this._t("Am Display"), q: this._t("Wie zeigt das Display Modus und Benutzer?"), text: this._t("Ein Symbol im Dashboard, im Schoner und in der großen Wiedergabe-Ansicht. Antippen wechselt Modus oder Benutzer."),
            rows: () => (md ? take("modes", this._t("Am Display")) : []), sum: () => (md ? ({ off: this._t("Aus"), circle: this._t("Kreis"), badge: this._t("Badge") }[md.indicator?.show || "off"] || md.indicator?.show) : "–") },
          { id: "switch", title: this._t("Umschalten"), q: this._t("Wie wird umgeschaltet?"), text: this._t("Am Display, per Geste oder Taste, per Sprache oder aus einer Automation."),
            rows: () => (md ? take("modes", this._t("Umschalten")) : []), sum: () => this._t("Gesten, Tasten, Entitäten, Automationen") },
          { id: "try", title: this._t("Ausprobieren"), q: this._t("Probier es aus"), text: this._t("Antippen schaltet das Display sofort um. „Standard“ bzw. „Kein Benutzer“ stellt alles zurück."),
            rows: () => (md ? take("modes", this._t("Jetzt")) : []), sum: () => null }] },
      { key: "presence", icon: "mdi:motion-sensor", color: "var(--orange-color, #ff9800)", title: N.presence, sub: this._t("Melder, was sie steuert, ausprobieren"),
        cards: [["hardware", this._t("Anwesenheit")]], ids: ["presence.present", "presence.absent"], on: !!p.enabled,
        live: () => [[this._t("Jetzt"), ps.present === true ? this._t("jemand da") : ps.present === false ? this._t("niemand da") : ps.waiting ? this._t("Wartezeit läuft") : null],
          ...(ps.watched || []).slice(0, 6).map((id) => { const st = this._hass.states[id]; return [st?.attributes?.friendly_name || id, st ? String(this._fmt(st)) : "–"]; })],
        steps: [
          { id: "source", title: this._t("Melder"), q: this._t("Woran erkennt das Display, ob jemand da ist?"), text: this._t("Bewegungs- oder Präsenzmelder, Personen, Geräte oder ein ganzer Bereich aus Home Assistant. Auch der Näherungssensor des Displays geht."),
            rows: () => take("hardware", this._t("Anwesenheit"), { before: ".grp" }), sum: () => (p.enabled ? join(this._t("{0} Melder", (ps.watched || []).length), this._t("abwesend nach {0}", this._dur(p.delay ?? 300))) : this._t("aus")) },
          { id: "uses", title: this._t("Wirkung"), q: this._t("Was soll Anwesenheit steuern?"), hide: () => !p.enabled, text: this._t("Die ersten beiden Zeilen stellen den Bildschirm ein. „Ändern“ führt in den jeweiligen Bereich, „Zurück“ bringt dich wieder hierher."),
            rows: () => [...take("screen", this._t("Aufwecken und wach halten"), { only: [ck("present"), ck("absent")] }), ...take("hardware", this._t("Anwesenheit"), { after: ".grp" })],
            sum: () => this._presenceUses(d)[0][1] },
          { id: "try", title: this._t("Ausprobieren"), q: this._t("Geh kurz weg und komm zurück"), hide: () => !p.enabled, text: this._t("Rechts steht, was das Display gerade erkennt. Nach der Wartezeit ohne Bewegung gilt: niemand da."),
            rows: () => [this._el("div", { class: `wbig${ps.present === true ? " yes" : ps.present === false ? " no" : ""}` }, this._fxPresence(d))], sum: () => null }] },
      { key: "voice", icon: "mdi:microphone-message", color: "var(--green-color, #4caf50)", title: N.voice, sub: this._t("Assistent, Aktivwort, Mikrofon, Antworten"),
        cards: [["voice", this._t("Sprachassistent")], ["voice", this._t("Erkennung")], ["voice", this._t("Mikrofon")], ["voice", this._t("Anzeige")], ["voice", this._t("Ausgabe")]], on: !!v.enabled,
        live: () => [[this._t("Sprachassistent"), on(v.enabled)], [this._t("Zustand"), satSt ? String(this._fmt(satSt)) : null], [this._t("Aktivwort"), (d.wake_words || {})[v.wake_word] || v.wake_word || null],
          [this._t("Lautsprecher"), v.speaker ? (this._hass.states[v.speaker]?.attributes?.friendly_name || v.speaker) : this._t("Display")]],
        steps: [
          { id: "assistant", title: this._t("Assistent"), q: this._t("Soll das Display auf Sprache hören?"), text: this._t("Das Aktivwort erkennt das Display selbst. Verstehen und Antworten übernimmt der Assistent, den du in Home Assistant wählst."),
            rows: () => take("voice", this._t("Sprachassistent"), { not: [ck("wake_word"), ck("wake_word_2"), ".sublist"] }), sum: () => on(v.enabled) },
          { id: "wake", title: this._t("Aktivwort"), q: this._t("Auf welches Wort soll es hören?"), hide: () => !v.enabled, text: this._t("Ein zweites Aktivwort kann einen anderen Assistenten ansprechen. Höhere Empfindlichkeit erkennt leiser, aber öfter versehentlich."),
            rows: () => [...take("voice", this._t("Sprachassistent"), { only: [ck("wake_word"), ck("wake_word_2")] }), ...this._wizGrp(this._t("Erkennung"), take("voice", this._t("Erkennung")))],
            sum: () => (d.wake_words || {})[v.wake_word] || v.wake_word || "–" },
          { id: "mic", title: this._t("Mikrofon"), q: this._t("Versteht es dich gut?"), hide: () => !v.enabled, text: this._t("Nur ändern, wenn oft „Kein Text erkannt“ kommt oder das Display dich schlecht versteht."),
            rows: () => take("voice", this._t("Mikrofon")), sum: () => this._t("Mikrofonlautstärke {0} %", v.mic_volume ?? 100) },
          { id: "answer", title: this._t("Antworten"), q: this._t("Wo und wie antwortet es?"), hide: () => !v.enabled, text: this._t("Antworten kommen vom Display oder von einem Lautsprecher. Der optische Hinweis zeigt, wann es zuhört."),
            rows: () => [...this._wizGrp(this._t("Ausgabe"), take("voice", this._t("Ausgabe"))), ...this._wizGrp(this._t("Anzeige"), take("voice", this._t("Anzeige")))],
            sum: () => (v.speaker ? (this._hass.states[v.speaker]?.attributes?.friendly_name || v.speaker) : this._t("Display")) },
          { id: "try", title: this._t("Ausprobieren"), q: this._t("Sag dein Aktivwort"), hide: () => !v.enabled, text: this._t("Rechts siehst du, ob das Display zuhört. Ändert sich nichts: Empfindlichkeit erhöhen oder das Mikrofon lauter stellen."),
            rows: () => [this._el("div", { class: `wbig${satSt && !["idle", "unavailable", "unknown"].includes(satSt.state) ? " yes" : ""}` },
              satSt ? this._t("Zustand: {0}", String(this._fmt(satSt))) : this._t("Der Assistent ist in Home Assistant noch nicht eingerichtet (Schritt 1, „Einrichten …“)."))], sum: () => null }] },
      { key: "thermostat", icon: "mdi:thermostat", color: "var(--deep-orange-color, #ff5722)", title: N.thermostat, sub: this._t("Relais, Heizung und Sensor, Temperaturen, Betrieb"),
        avail: !!(d.relays || th.enabled), cards: [["thermostat", this._t("Heizung und Sensor")], ["thermostat", this._t("Zeitplan und Temperaturen")]], on: !!th.enabled,
        live: () => [[this._t("Thermostat"), on(th.enabled)], [this._t("Gemessen"), ts.current != null ? `${deg(ts.current)} °C` : null], [this._t("Soll"), ts.target != null ? `${deg(ts.target)} °C` : null],
          [this._t("Heizung"), { heating: this._t("heizt"), idle: this._t("heizt nicht (Soll erreicht)"), off: this._t("aus") }[ts.action] || null],
          [this._t("Betrieb"), Object.fromEntries([["schedule", this._t("Zeitplan")], ["comfort", this._t("Komfort")], ["eco", "Eco"], ["sleep", this._t("Nacht")], ["away", this._t("Abwesend")]])[ts.preset] || null]],
        steps: [
          { id: "relay", title: this._t("Relais"), q: this._t("Was soll das Relais schalten?"), hide: () => !d.relays,
            text: this._t("Ein Relais ist ein Schalter in Home Assistant, bis du es belegst. Das Thermostat nimmt sich eines davon für die Heizung."),
            rows: () => take("hardware", this._t("Relais und Eingänge")), sum: () => this._t("{0} Relais", d.relays) },
          { id: "heat", title: this._t("Heizung"), q: this._t("Soll das Display die Heizung regeln?"),
            text: this._t("Einschalten, Relais und Sensor wählen, dann speichern. Danach regelt das Display selbst, auch ohne Home Assistant."),
            rows: () => [...take("thermostat", this._t("Thermostat"), { only: [".mainsw"] }), ...(dr.enabled ? take("thermostat", this._t("Heizung und Sensor")) : [])],
            sum: () => (th.enabled ? join(this._t("Relais {0}", Number(th.relay || 0) + 1), this._t("Schaltschwelle ± {0} °C", deg(th.hysteresis))) : this._t("aus")) },
          { id: "temps", title: this._t("Temperaturen"), q: this._t("Wann soll es wie warm sein?"), hide: () => !dr.enabled,
            text: this._t("Der Wochenplan wechselt zwischen Komfort, Eco und Nacht. „Abwesend“ gilt nur, wenn du es wählst."),
            rows: () => take("thermostat", this._t("Zeitplan und Temperaturen")),
            sum: () => (th.presets ? join(...["comfort", "eco", "sleep"].filter((k) => th.presets[k] != null).map((k) => `${deg(th.presets[k])} °C`)) : null) },
          { id: "try", title: this._t("Betrieb"), q: this._t("Regelt es richtig?"), hide: () => !th.enabled,
            text: this._t("Oben stehen Messwert und Soll. Über „Betrieb“ wechselst du sofort zwischen Zeitplan und einer festen Temperatur."),
            rows: () => take("thermostat", this._t("Thermostat"), { not: [".mainsw", ".guide"] }), sum: () => null }] },
      { key: "timer", icon: "mdi:timer-outline", color: "var(--amber-color, #ffc107)", title: N.timer, sub: this._t("Starten, welche Timer, was am Ende passiert"),
        cards: [["timer", this._t("Welche Timer")], ["timer", this._t("Am Ende")]],
        live: () => [[this._t("Verbindung"), d.online ? this._t("verbunden") : this._t("getrennt")], [this._t("Timer anderer Displays"), on(v.timer_mirror)],
          [this._t("Erscheinen als"), b.enabled === false ? this._t("aus") : b.mode === "badge" ? this._t("Badge") : this._t("Leiste")]],
        steps: [
          { id: "start", title: this._t("Starten"), q: this._t("Wie werden Timer gestellt?"), text: this._t("Per Sprache, Geste oder Taste oder aus einer Automation. Alle Timer eines Displays liegen in seiner Timer-Liste in Home Assistant."),
            rows: () => take("timer", this._t("Timer starten")), sum: () => this._t("Sprache, Geste, Taste, Automation") },
          { id: "which", title: this._t("Welche Timer"), q: this._t("Welche Timer soll dieses Display zeigen?"), text: this._t("Die eigenen immer. Dazu auf Wunsch Timer anderer Displays und Timer aus anderen Quellen in Home Assistant."),
            rows: () => take("timer", this._t("Welche Timer")), sum: () => (v.timer_mirror ? this._t("eigene und die anderer Displays") : this._t("nur eigene")) },
          { id: "end", title: this._t("Am Ende"), q: this._t("Was passiert, wenn ein Timer abläuft?"), text: this._t("Meldung am Display, Klingeln am Display oder Lautsprecher, Ton und Dauer."),
            rows: () => take("timer", this._t("Am Ende")), sum: () => this._t("Meldung und Klingeln") }] },
      { key: "badges", icon: "mdi:bell-badge-outline", color: "var(--red-color, #f44336)", title: N.badges, sub: this._t("Leiste oder Badge, Platz im Dashboard, Mitteilungen"),
        cards: [["badges", this._t("Live-Aktivitäten")], ["badges", this._t("Badges im Dashboard")]], on: b.enabled !== false,
        live: () => [[this._t("Live-Aktivitäten"), on(b.enabled !== false)], [this._t("Zeigen als"), b.enabled === false ? null : b.mode === "badge" ? this._t("Badge") : this._t("Leiste")]],
        steps: [
          { id: "live", title: this._t("Live-Aktivitäten"), q: this._t("Sollen laufende Dinge oben am Display erscheinen?"),
            text: this._t("Timer, Wiedergabe oder Mitteilungen: groß als Leiste oder klein als Badge. Wegwischen macht aus der Leiste ein Badge."),
            rows: () => take("badges", this._t("Live-Aktivitäten")), sum: () => (b.enabled === false ? this._t("aus") : b.mode === "badge" ? this._t("Badge") : this._t("Leiste")) },
          { id: "dash", title: this._t("Badges"), q: this._t("Wo stehen die Badges im Dashboard?"), hide: () => b.enabled === false, text: this._t("Auf welchen Seiten sie erscheinen und wo sie sich in die Badge-Leiste einsortieren."),
            rows: () => take("badges", this._t("Badges im Dashboard")), sum: () => null },
          { id: "notify", title: this._t("Mitteilungen"), q: this._t("Wie schickt Home Assistant etwas ans Display?"), text: this._t("Fertige Vorlagen für Automationen und Skripte, ohne YAML: Text, Türklingel mit Kamera oder eine Frage mit Antworten."),
            rows: () => take("badges", this._t("Mitteilungen aus Home Assistant")), sum: () => this._t("Vorlagen für Automationen") }] }
    ];
    // Reihenfolge wie im Menü links
    const order = ["basic", "saver", "modes", "timer", "badges", "voice", "thermostat", "presence"];
    return all.filter((x) => x.avail !== false).sort((x, y) => order.indexOf(x.key) - order.indexOf(y.key));
  }

  // Assistent für eine Kartenüberschrift (Chip „Einrichten“ im Kartenkopf)
  // ab 3.3.2b2: „Wozu?“ je Assistent und „Warum?“ je Schritt, mit den Bildern aus dem Wiki (frontend/wiki/images)
  _wizInfo(key) {
    const all = {
      basic: { img: "a/a-dash.webp", alt: this._t("Dashboard am Display"), wiki: "Display-Settings",
        lead: this._t("Hier legst du fest, was das Display zeigt und wie es sich verhält. Alle anderen Assistenten bauen darauf auf."),
        caps: [this._t("Badges oben, wie in Home Assistant."), this._t("Karten zeichnet HA Panel selbst: Tippen schaltet, langes Drücken öffnet die Details."),
          this._t("Auch große Karten aus HACS laufen ohne Browser."), this._t("Wischen nach links oder rechts wechselt die Ansicht.")],
        points: [this._t("Das Display zeigt dein Dashboard aus Home Assistant, ohne Browser und deshalb flott."),
          this._t("Name und Raum sorgen dafür, dass Entitäten und Sprachbefehle zum richtigen Raum gehören."),
          this._t("Helligkeit und Abschaltzeit schonen Bildschirm und Augen.")],
        need: this._t("Ein Dashboard in Home Assistant, mehr nicht."),
        steps: { device: { why: this._t("Der Raum entscheidet, was „Licht an“ per Sprache schaltet, und er steht im Namen der Entitäten.") },
          screen: { img: "screen-states.svg", alt: this._t("Bildschirmzustände"), wiki: "Screen", why: this._t("Ein Display, das nachts hell leuchtet, stört. Mit Abschaltzeit und automatischer Helligkeit fällt es im Raum kaum auf.") },
          features: { wiki: "Features#hardware", why: this._t("Abgewählte Funktionen verschwinden samt ihren Entitäten aus Home Assistant. Das hält die Geräteseite übersichtlich.") },
          offline: { wiki: "Display-Settings#local-controls", why: this._t("Fällt Home Assistant aus, laufen Thermostat, Relais und Timer am Display weiter. Die Lokale Steuerung zeigt sie dann, statt eines Dashboards ohne Daten.") },
          webrtc: { wiki: "Display-Settings#camera-live-view-webrtc", why: this._t("Klingelt es, siehst du mit WebRTC sofort, wer vor der Tür steht, statt einige Sekunden später. Das Modul kommt nur auf Displays, auf denen du es einschaltest.") } } },
      saver: { short: this._t("Uhr, Fotos oder Wetter, wenn niemand das Display berührt."), img: "a/a-saver.webp", alt: this._t("Bildschirmschoner: Uhr, Fotos, bewegtes Wetter"), wiki: "Screensaver",
        lead: this._t("Wenn niemand das Display berührt, zeigt es statt des Dashboards eine Uhr, Fotos oder eine ruhige Dashboard-Seite. Eine Berührung bringt das Dashboard zurück."),
        points: [this._t("Das Wanddisplay wird zur Uhr oder zum Bilderrahmen, statt dauernd Schalter zu zeigen."),
          this._t("Wetter, Termine, Timer und Wiedergabe bleiben auf einen Blick sichtbar."),
          this._t("Ein dunkler, ruhiger Schoner stört abends nicht und schont den Bildschirm.")],
        need: this._t("Nichts. Für eigene Fotos einen Medienordner in Home Assistant, für das Wetter eine Wetter-Entität."),
        steps: { when: { img: "help/timeline.svg", alt: this._t("Ohne Berührung"), wiki: "Screen#timing", why: this._t("Erst das Dashboard, dann der Schoner, auf Wunsch später ganz aus: So ist das Display nur dann hell, wenn du es brauchst.") },
          bg: { img: "help/glass.svg", alt: this._t("Ebenen von hinten nach vorn"), wiki: "Screensaver#screensaver", why: this._t("Schwarz ist am ruhigsten. Fotos machen das Display zum Bilderrahmen, bewegtes Wetter zeigt, wie es draußen aussieht.") },
          photos: { wiki: "Screensaver#photos" },
          content: { wiki: "Screensaver#contents", why: this._t("Was hier steht, liest du im Vorbeigehen, ohne das Display zu berühren.") },
          touch: { wiki: "Screensaver#touch", why: this._t("So blätterst du Fotos weiter oder startest etwas, ohne den Schoner zu verlassen.") } } },
      modes: { short: this._t("Mehrere Einstellungen mit einem Tipp umstellen, eigene Einstellungen je Person."), img: "a/a-modes.webp", alt: this._t("Modus und Benutzer am Display"), wiki: "Modes",
        lead: this._t("Ein Modus stellt mehrere Einstellungen mit einem Tipp um, ähnlich wie Fokus am Handy. Ein Benutzer bringt seine eigenen Einstellungen mit."),
        caps: [this._t("Der Kreis zeigt den Modus (farbiger Ring) und den Benutzer (Bild in der Mitte)."), this._t("Antippen öffnet die Auswahl: Modus oder Benutzer direkt wählen.")],
        points: [this._t("„Nicht stören“ schaltet Mitteilungen und Töne stumm, „Schlafen“ macht das Display dunkel und leise."),
          this._t("Modi schalten sich auf Wunsch nach Zeitplan ein."),
          this._t("Jeder im Haushalt bekommt sein Dashboard, seine Termine und To-dos."),
          this._t("Zurück zu „Standard“ stellt alles wieder her.")],
        need: this._t("Nichts. Für Benutzer die Personen aus Home Assistant."),
        steps: { persons: { wiki: "Modes#users", why: this._t("Sinnvoll, wenn mehrere Personen das Display nutzen und jede etwas anderes sehen will.") },
          modes: { wiki: "Modes", why: this._t("Ein Modus speichert nur, was von „Standard“ abweicht. Du musst also nichts doppelt einstellen.") },
          switch: { wiki: "Modes#switch" } } },
      timer: { short: this._t("Timer per Sprache, Geste oder Taste, sichtbar am Display."), wiki: "Notifications#timers",
        flow: [["mdi:microphone", this._t("Sprache, Geste, Taste oder Automation")], ["mdi:timer-outline", this._t("Timer-Liste des Displays")],
          ["mdi:tablet", this._t("Restzeit am Display")], ["mdi:bell-ring-outline", this._t("Klingeln am Ende")]],
        lead: this._t("Das Display ist auch ein Küchenwecker: Einen Timer stellst du per Sprache, Geste oder Taste, und er läuft sichtbar am Display mit."),
        points: [this._t("Die Restzeit steht als Leiste oder Badge am Display, auch im Bildschirmschoner."),
          this._t("Am Ende klingelt das Display oder ein Lautsprecher, und der Rand leuchtet."),
          this._t("Timer anderer Displays lassen sich mit anzeigen, etwa der Pizza-Timer aus der Küche im Wohnzimmer."),
          this._t("Es sind normale Timer in Home Assistant: Sie erscheinen auch in Timer-Karten und am Handy.")],
        need: this._t("Home Assistant 2026.12 oder neuer. Für Timer per Sprache den Sprachassistenten."),
        steps: { which: { wiki: "Notifications#timers-of-other-services", why: this._t("So siehst du im Wohnzimmer, wie lange die Pizza in der Küche noch braucht.") },
          end: { wiki: "Notifications#timers", why: this._t("Mit Anwesenheit klingelt kein Display in einem leeren Raum.") } } },
      badges: { short: this._t("Waschmaschine, Timer und Mitteilungen laufen oben am Display mit."), img: "a/a-live.webp", alt: this._t("Live-Aktivitäten am Display"), wiki: "Notifications",
        lead: this._t("Laufende Dinge wie Waschmaschine, Timer oder Wiedergabe erscheinen oben am Display und laufen dort mit, wie Live-Aktivitäten am Handy."),
        caps: [this._t("Live-Aktivität mit Fortschritt, hier die Waschmaschine."), this._t("Mitteilung mit Uhrzeit. Wischen legt sie weg."), this._t("Leuchtrand, zum Beispiel wenn ein Timer abläuft.")],
        points: [this._t("Du siehst im Vorbeigehen, was gerade läuft, ohne ins Dashboard zu tippen."),
          this._t("Weggewischt läuft eine Aktivität als kleines Badge weiter."),
          this._t("Home Assistant kann Texte, Türklingel-Bilder oder Fortschritt an das Display schicken, wie an die Companion-App.")],
        need: this._t("Für eigene Mitteilungen eine Automation in Home Assistant. Vorlagen dafür gibt es im letzten Schritt."),
        steps: { live: { img: "live-badges.svg", alt: this._t("Eine Live-Aktivität wird weggewischt und läuft als Badge weiter"), wiki: "Notifications#live-activities", why: this._t("Eine Leiste fällt sofort auf, ein Badge stört weniger. Wegwischen macht aus der Leiste ein Badge.") },
          dash: { img: "a/a-live-badges.webp", alt: this._t("Live-Aktivität als Badge"), wiki: "Notifications#live-badges", why: this._t("Live-Badges sitzen in der Badge-Leiste deines Dashboards, neben den Badges, die dort schon stehen.") },
          notify: { wiki: "Notifications#blueprint", why: this._t("So meldet sich die Türklingel oder die fertige Waschmaschine direkt am Display im Raum.") } } },
      voice: { short: this._t("Aktivwort sagen, Home Assistant führt den Befehl aus."), wiki: "Features#voice",
        flow: [["mdi:account-voice", this._t("Aktivwort")], ["mdi:microphone", this._t("Display hört zu")],
          ["mdi:home-assistant", this._t("Home Assistant versteht und handelt")], ["mdi:speaker", this._t("Antwort am Display oder Lautsprecher")]],
        lead: this._t("Das Display wird zum Sprachassistenten für den Raum: Aktivwort sagen, Befehl sprechen, Home Assistant führt ihn aus."),
        points: [this._t("Licht, Rollläden und Heizung schalten, ohne etwas anzufassen, etwa beim Kochen."),
          this._t("Timer stellen: „Stell einen Pizza-Timer auf 5 Minuten“."),
          this._t("Das Aktivwort erkennt das Display selbst. Erst danach geht Sprache an Home Assistant."),
          this._t("Antworten kommen vom Display oder von einem besseren Lautsprecher im Raum.")],
        need: this._t("Einen Assistenten in Home Assistant (Assist) mit Spracherkennung und Sprachausgabe. Der erste Schritt öffnet dessen Einrichtung."),
        steps: { wake: { wiki: "Features#voice", why: this._t("Mit zwei Aktivwörtern sprichst du zwei Assistenten an, etwa einen lokalen und einen in der Cloud.") },
          answer: { wiki: "Features#voice", why: this._t("Der Lautsprecher des Displays ist klein. Ein Lautsprecher im Raum klingt besser und ist lauter.") } } },
      thermostat: { short: this._t("Das Display regelt die Heizung über sein Relais."), img: "help/thermo.svg", alt: this._t("Thermostat"), wiki: "Thermostat",
        lead: this._t("Das Display regelt die Heizung selbst: Es misst die Temperatur und schaltet mit seinem Relais die Heizung, auch wenn Home Assistant gerade nicht erreichbar ist."),
        points: [this._t("Es ersetzt den Raumthermostat an der Wand, zum Beispiel bei Fußbodenheizung."),
          this._t("Ein Zeitplan mit Komfort, Eco und Nacht spart Heizkosten."),
          this._t("In Home Assistant erscheint ein normales Thermostat für Karten und Automationen."),
          this._t("Ohne Heizung bleibt das Relais ein Schalter, etwa für eine Lampe.")],
        need: this._t("Ein Display mit Relais, an dem die Heizung angeschlossen ist (Stellantrieb, Ventil oder Heizkreis), und einen Temperatursensor: den eingebauten oder einen Bluetooth-Sensor aus Home Assistant."),
        steps: { relay: { wiki: "Features#hardware" },
          heat: { wiki: "Thermostat#thermostat", why: this._t("Die Schaltschwelle verhindert, dass das Relais ständig klickt: Geheizt wird erst etwas unter dem Soll, aus geht es etwas darüber.") },
          temps: { img: "help/day.svg", alt: this._t("Zeitplan"), wiki: "Thermostat#schedule", why: this._t("Nachts und wenn niemand da ist, darf es kühler sein. Der Zeitplan stellt das von selbst um.") } } },
      presence: { short: this._t("Bildschirm und Mitteilungen richten sich danach, ob jemand da ist."), img: "presence-flow.svg", alt: this._t("Ablauf Anwesenheit"), wiki: "Presence",
        lead: this._t("Das Display kann wissen, ob jemand im Raum ist. Dann bleibt es an, solange jemand da ist, und zeigt Mitteilungen nur, wenn sie auch jemand sieht."),
        points: [this._t("Live-Aktivitäten und Badges erscheinen nur, wenn jemand da ist. Sonst laufen sie unsichtbar weiter."),
          this._t("Der Bildschirm bleibt an, solange jemand da ist, und geht in den Schoner oder aus, wenn niemand mehr da ist."),
          this._t("Timer klingeln nicht in leeren Räumen."),
          this._t("Automationen können einfach an alle Displays senden. Jedes entscheidet selbst, ob es etwas zeigt.")],
        need: this._t("Einen Bewegungs- oder Präsenzmelder im Raum, eine Person aus Home Assistant oder den Näherungssensor des Displays."),
        steps: { source: { img: "help/presence.svg", alt: this._t("Anwesenheit"), wiki: "Presence#sensors", why: this._t("Bewegungsmelder fallen oft kurz ab, wenn du still sitzt. Darum gilt der Raum erst nach „Abwesend nach“ als leer.") },
          uses: { img: "help/presencescreen.svg", alt: this._t("Aufwecken und wach halten"), wiki: "Screen#presence", why: this._t("Ohne diese Zeilen weiß das Display zwar, ob jemand da ist, tut aber nichts damit.") } } },
    };
    return Reflect.get(all, key) || null;
  }

  // Bild aus dem Wiki: SVG in der Sprache der Oberfläche und inline (Farben des Themes), sonst als Bild
  _wizImg(name, alt) {
    const svg = name.endsWith(".svg");
    const lang = (this._language || "en").split("-")[0];
    const base = WIKI_URL + "images/";
    if (!svg) return this._el("img", { class: "wimg", src: base + name, alt });
    const loc = ["de", "es", "fr", "it", "nl", "pl"].includes(lang) ? name.replace(/\.svg$/, `.${lang}.svg`) : name;
    const box = this._el("span", { class: "gfx wimg", role: "img", "aria-label": alt });
    this._wizSvg = this._wizSvg || new Map();
    let hit = this._wizSvg.get(loc);
    if (typeof hit === "string") { box.innerHTML = hit; return box; }
    if (!hit) {
      const get = (u) => fetch(base + u).then((r) => (r.ok ? r.text() : Promise.reject(new Error(String(r.status)))));
      hit = get(loc).catch(() => get(name)).then((t) => { this._wizSvg.set(loc, t); return t; });
      this._wizSvg.set(loc, hit);
      hit.catch(() => this._wizSvg.delete(loc));
    }
    hit.then((t) => { box.innerHTML = t; }).catch(() => { box.hidden = true; });
    return box;
  }

  // Ablauf aus Symbolen, wo das Wiki kein Bild hat
  _wizFlow(items) {
    const kids = items.flatMap(([icon, label], i) => [i ? this._el("ha-icon", { class: "warr", icon: "mdi:arrow-right" }) : null,
      this._el("span", { class: "wfl" }, this._el("ha-icon", { icon }), this._el("span", {}, label))]);
    return this._el("div", { class: "wflow", role: "img", "aria-label": items.map((x) => x[1]).join(" → ") }, ...kids);
  }

  _wizWiki(ref) { return this._el("button", { type: "button", class: "lnk wwiki", onclick: () => this._openWiki(ref) }, this._t("Im Wiki nachlesen")); }

  // Einstieg „Wozu?“: Bild, Nutzen, Voraussetzungen
  _wizIntro(def) {
    const x = this._wizInfo(def.key);
    return this._el("div", { class: "wq wintro" },
      this._el("h3", {}, this._t("Wozu „{0}“?", def.title)), this._el("p", {}, x.lead),
      x.img ? this._wizImg(x.img, x.alt) : x.flow ? this._wizFlow(x.flow) : null,
      x.caps ? this._el("ol", { class: "wcaps" }, ...x.caps.map((c) => this._el("li", {}, c))) : null,
      this._el("h4", {}, this._t("Das bringt es")), this._el("ul", { class: "wpts" }, ...x.points.map((c) => this._el("li", {}, c))),
      this._el("h4", {}, this._t("Das brauchst du")), this._el("p", { class: "wneed" }, x.need),
      this._wizWiki(x.wiki));
  }

  // „Warum?“ unter der Frage eines Schritts, dazu das Bild aus dem Wiki (zuklappbar, merkt sich den Zustand)
  _wizWhy(def, s) {
    const x = this._wizInfo(def.key)?.steps?.[s.id];
    if (!x) return [];
    let open = true;
    try { open = localStorage.getItem("hapanel-wizpic") !== "0"; } catch (e) { /* ohne Speicher: offen */ }
    const pic = x.img ? this._el("details", { class: "wpic", open, ontoggle: (ev) => { try { localStorage.setItem("hapanel-wizpic", ev.target.open ? "1" : "0"); } catch (e) { /* egal */ } } },
      this._el("summary", {}, this._t("Bild dazu")), this._wizImg(x.img, x.alt)) : null;
    if (!x.why) return [x.wiki ? this._el("div", { class: "wwhyl" }, this._wizWiki(x.wiki)) : null, pic];
    return [this._el("div", { class: "wwhy" }, this._el("ha-icon", { icon: "mdi:lightbulb-on-outline" }),
      this._el("div", {}, x.why ? this._el("span", {}, this._el("b", {}, this._t("Warum?")), " ", x.why, " ") : null, x.wiki ? this._wizWiki(x.wiki) : null)), pic];
  }

  _wizFor(title) {
    return title === this._wizNames().presence ? "presence" : null;
  }

  // Assistent eines Bereichs (Symbol „Einrichten“ in der Pille des Seitenkopfs)
  _wizForArea(d, area) {
    // ab 3.3.2b3: auch die Bereiche der Grundeinstellungen, dort gleich beim passenden Schritt („basic:schritt“)
    const k = { overview: "basic", dash: "basic:dash", screen: "basic:screen", system: "basic:update",
      saver: "saver", modes: "modes", timer: "timer", badges: "badges", voice: "voice", thermostat: "thermostat" }[area];
    return k && this._wizDefs(d).some((x) => x.key === k.split(":")[0]) ? k : null;
  }

  _wizChip(ref) {
    const label = this._t("Einrichten");
    const [key, step] = ref.split(":");
    const tip = key === "basic" ? this._t("{0} einrichten", this._wizNames().basic) : this._t("Schritt für Schritt einrichten");
    return this._el("button", { type: "button", class: "hwiz", title: tip, "aria-label": tip,
      onclick: (ev) => { ev.stopPropagation(); this._wizOpen(key, step); } },
    customElements.get("ha-icon") ? this._el("ha-icon", { icon: "mdi:auto-fix" }) : "✨", this._el("span", {}, label));
  }

  _wizSteps(def) { return def.steps.filter((s) => !s.hide?.()); }

  _wizPut(res) {
    if (!res?.id) return;
    const i = this._data.displays.findIndex((x) => x.id === res.id);
    if (i >= 0) this._data.displays[i] = res;
  }

  async _wizWS(action, extra = {}) {
    const w = this._wiz;
    const msg = { type: "hapanel/config/wizard", device_id: extra.device_id || w?.dev, action, ...(w && action !== "dismiss" ? { key: w.key } : {}), ...extra };
    try { const res = await this._hass.callWS(msg); this._wizPut(res); return res; }
    catch (e) { return null; }  // ältere Integration ohne Assistenten-Speicher: der Assistent läuft trotzdem, nur ohne Fortschritt und Abbrechen
  }

  async _wizOpen(key, stepId) {
    const d = this._dev;
    if (!d) return;
    this._wizCache = null;
    const def = this._wizDefs(d).find((x) => x.key === key);
    if (!def) return;
    this._modeLayer = null;
    if (key === "modes") this._modeLoad(d);
    if (key === "thermostat" && (!this._draft || !this._dirty)) this._resetDraft();
    const st = d.wizards?.[key] || {};
    // übertragbare Einstellungen der beteiligten Karten: für „Abbrechen“ und „Auf andere Displays übernehmen“
    const ids = new Set(def.ids || []);
    for (const [area, title] of def.cards || []) for (const i of this._wizCard(d, area, title)?._allIds || []) ids.add(i);
    this._wizCache = null;
    // stepId: Aufruf aus einem Bereich, der zu einem bestimmten Schritt gehört
    const at = stepId ? this._wizSteps(def).findIndex((x) => x.id === stepId) : -1;
    const step0 = at >= 0 ? at : st.done ? 0 : Math.min(st.step || 0, def.steps.length);
    this._wiz = { key, dev: d.id, step: step0, intro: at < 0 && step0 === 0 && !!this._wizInfo(key), ids: [...ids], saver0: d.settings?.saver?.value === true, shot: null, sig: null, armed: false, can: false };
    this._openModal({ title: () => this._t("{0} einrichten", this._wizNames()[key]), cls: "wizm", keep: true, live: true,
      body: () => this._wizBody(), foot: () => this._wizFoot(), onclose: () => this._wizClosed() });
    const w = this._wiz;
    const res = await this._wizWS("start", { ids: w.ids });
    if (this._wiz === w) { w.can = !!res; this._render(); }
  }

  // Fenster ist zu (✕, Klick daneben, Fertig, Abbrechen): Schoner am Display wieder aus, wenn ihn der Assistent eingeschaltet hat
  _wizClosed() {
    const w = this._wiz;
    if (!w || this._modal?.keep) return;
    clearTimeout(w.timer);
    this._wiz = null; this._wizCache = null;
    const d = this._data?.displays.find((x) => x.id === w.dev);
    if (d && w.key === "saver" && !w.saver0 && d.settings?.saver?.value === true) this._call({ type: "hapanel/config/setting", device_id: d.id, key: "saver", value: false });
  }

  _wizGo(n) {
    const w = this._wiz;
    if (!w) return;
    w.step = Math.max(0, n); w.armed = false; w.intro = false;
    this._modalTop = 0; this._modalAnim = "page";
    this._render();
    this._wizWS("step", { step: w.step });
  }

  async _wizDone() {
    const w = this._wiz;
    if (!w) return;
    await this._wizWS("done");
    this._closeModal();
    this._toast(this._t("{0}: eingerichtet", this._wizNames()[w.key]));
  }

  async _wizCancel() {
    const w = this._wiz;
    if (!w) return;
    if (!w.armed) { w.armed = true; this._render(); setTimeout(() => { if (this._wiz === w && w.armed) { w.armed = false; this._render(); } }, 5000); return; }
    const wait = this._wait(this._t("Einstellungen werden zurückgestellt …"));
    const res = await this._wizWS("cancel");
    if (res) wait.ok(res.wizard_failed?.length ? this._t("Zurückgestellt, außer: {0}", res.wizard_failed.join(", ")) : this._t("Einstellungen wie vor dem Assistenten")); else wait.fail(this._t("nicht möglich"));
    this._closeModal();
  }

  _wizBody() {
    const w = this._wiz;
    const d = w && this._data?.displays.find((x) => x.id === w.dev);
    if (!d) return [];
    this._wizCache = new Map();
    const def = this._wizDefs(d).find((x) => x.key === w.key);
    const steps = this._wizSteps(def);
    if (w.step > steps.length) w.step = steps.length;
    const last = w.step === steps.length;
    const dot = (i, s) => this._el("button", { type: "button", class: `wst${w.intro ? "" : i < w.step ? " done" : i === w.step ? " cur" : ""}`, "aria-current": !w.intro && i === w.step ? "step" : null,
      onclick: () => { if (w.intro || i !== w.step) this._wizGo(i); } }, this._el("b", {}, (!w.intro && i < w.step) || !s ? "✓" : String(i + 1)), this._el("span", {}, s ? s.title : this._t("Fertig")));
    const why = this._wizInfo(def.key) ? [this._el("button", { type: "button", class: `wst${w.intro ? " cur" : " done"}`, "aria-current": w.intro ? "step" : null,
      onclick: () => { if (!w.intro) { w.intro = true; w.armed = false; this._modalTop = 0; this._modalAnim = "page"; this._render(); } } }, this._el("b", {}, "?"), this._el("span", {}, this._t("Wozu?"))), this._el("i", {})] : [];
    const bar = this._el("div", { class: "wsteps", role: "list" }, ...why, ...steps.flatMap((s, i) => [dot(i, s), this._el("i", {})]), dot(steps.length, null));
    let main;
    if (w.intro) main = this._wizIntro(def);
    else if (last) main = this._wizSummary(d, def, steps);
    else {
      const s = steps[w.step];
      let rows;
      try { rows = [].concat(s.rows()).flat().filter((x) => x != null && x !== false); }
      catch (e) { rows = [this._el("div", { class: "err" }, this._t("Fehler: {0}", e.message || e))]; }
      if (!rows.length) rows = [this._el("div", { class: "muted" }, this._t("Für dieses Display gibt es hier nichts einzustellen."))];
      main = this._el("div", { class: "wq" }, this._el("h3", {}, s.q), s.text ? this._el("p", {}, s.text) : null, ...this._wizWhy(def, s), ...rows);
    }
    // Thermostat: eingeschaltet speichert es von selbst (_saveBar stößt das an), die Ersteinrichtung zeigt „Speichern“
    const sb = def.key === "thermostat" ? this._saveBar(d) : null;
    if (sb && !last && !w.intro) { sb.classList.add("inwiz"); main.append(sb); }
    const pane = last || w.intro ? null : this._wizPane(d, def);
    this._wizCache = null;
    return [bar, this._el("div", { class: `wbody${pane ? "" : " solo"}` }, main, pane)];
  }

  _wizSummary(d, def, steps) {
    const w = this._wiz;
    const rows = steps.map((s, i) => { const sum = s.sum?.(); return sum == null ? null : this._row(s.title, { status: sum },
      this._el("button", { type: "button", class: "lnk", onclick: () => this._wizGo(i) }, this._t("Schritt {0}", i + 1))); });
    const ok = new Set(this._data?.copy_ids || []);
    const ids = w.ids.filter((i) => ok.has(i));
    const copy = ids.length && this._others(d).length ? this._row(this._t("Auf andere Displays übernehmen"), { status: this._t("nur die Einstellungen dieses Assistenten, Auswahl wie im Kopiermenü") },
      this._el("button", { class: "t", type: "button", onclick: () => this._secOpen(ids, def.title) }, this._t("Übernehmen …"))) : null;
    // ab 3.3.2b3: nach den Grundeinstellungen die passenden Assistenten anbieten, empfohlene zuerst
    const next = def.key === "basic" ? this._wizNext(d) : [];
    const more = next.length ? [this._el("div", { class: "grp" }, this._el("span", {}, this._t("Weiter mit"))),
      this._el("p", { class: "muted wnexthint" }, this._t("Empfohlen ist, was dieses Display kann und noch nicht nutzt. Alles lässt sich auch später über Übersicht › Einrichten starten.")),
      ...next.map(({ x, rec }) => {
        const gi = this._el("span", { class: "gi" }); gi.style.setProperty("--gc", x.color);
        gi.append(customElements.get("ha-icon") ? this._el("ha-icon", { icon: x.icon }) : "•");
        return this._el("div", { class: "navi mrow wrow" }, gi,
          this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, x.title, rec ? this._el("span", { class: "wstate go" }, this._t("Empfohlen")) : x.on ? this._el("span", { class: "wstate" }, this._t("in Benutzung")) : null),
            this._el("span", { class: "gs" }, this._wizInfo(x.key)?.short || x.sub)),
          this._el("button", { class: "t", type: "button", onclick: () => this._wizChain(x.key) }, this._t("Starten")));
      })] : [];
    return this._el("div", { class: "wq" }, this._el("h3", {}, this._t("Fertig – so ist es eingestellt")),
      this._el("p", {}, this._t("Alles gilt bereits. Jede Zeile findest du auch in den Bereichen links, dort mit allen weiteren Einstellungen.")),
      ...rows, copy, ...more);
  }

  // Assistenten, die nach den Grundeinstellungen sinnvoll sind: empfohlen = vorhanden, aber noch aus (Schoner, Anwesenheit, Sprache)
  _wizNext(d) {
    const open = this._wizDefs(d).filter((x) => x.key !== "basic" && !d.wizards?.[x.key]?.done);
    const list = open.map((x) => ({ x, rec: !x.on && ["saver", "presence", "voice"].includes(x.key) }));
    return [...list.filter((e) => e.rec), ...list.filter((e) => !e.rec)];
  }

  // laufenden Assistenten abschließen und den nächsten öffnen
  async _wizChain(key) {
    await this._wizWS("done");
    this._wiz = null; this._modal = null; this._modalStack = [];
    this._wizOpen(key);
  }

  // Rechte Spalte: Bild vom Display (Schoner) bzw. was das Display gerade meldet
  _wizPane(d, def) {
    const w = this._wiz;
    const pane = this._el("div", { class: "wpane" }, this._el("small", {}, this._t("Live vom Display")));
    if (!d.online) { pane.append(this._el("div", { class: "wlive off" }, this._t("Display getrennt. Die Einstellungen gelten, sobald es wieder verbunden ist."))); return pane; }
    if (def.pane === "saver") {
      const sv = d.saver || {};
      if (!sv.enabled) { pane.append(this._el("div", { class: "wlive off" }, this._t("Bildschirmschoner ist aus."))); return pane; }
      const sig = JSON.stringify(sv);
      if (sig !== w.sig) { const first = w.sig == null; w.sig = sig; clearTimeout(w.timer); w.timer = setTimeout(() => this._wizShot(), first ? 50 : 1200); }
      const sh = w.shot || {};
      pane.append(this._el("div", { class: `sp-frame wshot${sh.loading ? " busy" : ""}` },
        sh.img ? this._el("img", { src: sh.img, alt: this._t("Vorschau des Schoners") }) : this._el("div", { class: "muted" }, sh.loading || !sh.err ? this._t("Display zeichnet …") : "–"),
        sh.loading && sh.img ? this._el("div", { class: "sp-busy" }, this._t("Display zeichnet …")) : null));
      if (sh.err) pane.append(this._el("div", { class: "wlive off" }, /timeout|No answer/i.test(sh.err) ? this._t("Keine Antwort vom Display. Die Vorschau braucht App 3.3.8 oder neuer.") : this._t("Fehler: {0}", sh.err)));
      else pane.append(this._el("div", { class: "wlive" }, this._t("Bild vom Display mit deinen Einstellungen. Es zeichnet nach jeder Änderung neu.")));
      const onRow = this._setRow(d, "saver", this._t("Am Display zeigen"), this._t("Zeigt den Schoner jetzt am Display, bis du den Assistenten schließt."));
      if (onRow) pane.append(onRow);
      pane.append(this._el("button", { class: "t", type: "button", disabled: !!sh.loading, onclick: () => this._wizShot() }, this._t("Aktualisieren")));
      return pane;
    }
    const list = (def.live?.() || []).filter(([, val]) => val != null && val !== "");
    pane.append(this._el("div", { class: "wvals" }, list.map(([k, val]) => this._el("div", {}, this._el("small", {}, k), this._el("strong", {}, String(val))))));
    pane.append(this._el("div", { class: "wlive" }, this._t("Was das Display gerade meldet. Änderungen wirken sofort.")));
    return pane;
  }

  async _wizShot() {
    const w = this._wiz;
    if (!w || w.key !== "saver") return;
    const sh = w.shot || (w.shot = { img: null, err: null, loading: false, seq: 0 });
    const seq = ++sh.seq;
    sh.loading = true; sh.err = null;
    const draw = () => { const a = this.shadowRoot.activeElement; if (this._pickOpen || (a && ["INPUT", "SELECT", "HA-ENTITY-PICKER", "HA-SELECTOR"].includes(a.tagName))) this._stale = true; else this._render(); };
    draw();
    try { const r = await this._hass.callWS({ type: "hapanel/config/saver_preview", device_id: w.dev }); if (seq !== sh.seq) return; sh.img = r.image; }
    catch (e) { if (seq !== sh.seq) return; sh.err = e.message || String(e); }
    sh.loading = false;
    if (this._wiz === w && this._modal?.keep) draw();
  }

  _wizFoot() {
    const w = this._wiz;
    const d = w && this._data?.displays.find((x) => x.id === w.dev);
    if (!d) return null;
    const def = this._wizDefs(d).find((x) => x.key === w.key);
    const n = this._wizSteps(def).length;
    const last = w.step >= n;
    const n0 = last && w.key === "basic" ? this._wizNext(d)[0] : null;
    const nx = n0?.rec ? n0 : null;
    return this._el("div", { class: "modal-foot wfoot" },
      w.can ? this._el("button", { type: "button", class: `lnk wcancel${w.armed ? " danger" : ""}`, title: this._t("Stellt die Einstellungen dieses Assistenten auf den Stand von vor dem Start zurück."),
        onclick: () => this._wizCancel() }, w.armed ? this._t("Wirklich alles zurückstellen?") : this._t("Abbrechen")) : null,
      this._el("span", { style: "flex:1" }),
      w.intro ? null : w.step > 0 ? this._el("button", { type: "button", class: "t", onclick: () => this._wizGo(w.step - 1) }, this._t("Zurück"))
        : this._wizInfo(w.key) ? this._el("button", { type: "button", class: "t", onclick: () => { w.intro = true; w.armed = false; this._modalTop = 0; this._modalAnim = "page"; this._render(); } }, this._t("Zurück")) : null,
      w.intro ? this._el("button", { type: "button", class: "b", "data-autofocus": true, onclick: () => this._wizGo(w.step) }, this._t("Los geht’s"))
        : last && nx ? this._el("button", { type: "button", class: "t", onclick: () => this._wizDone() }, this._t("Fertig")) : null,
      w.intro ? null : last && nx ? this._el("button", { type: "button", class: "b", "data-autofocus": true, onclick: () => this._wizChain(nx.x.key) }, this._t("Weiter mit „{0}“", nx.x.title))
        : last ? this._el("button", { type: "button", class: "b", "data-autofocus": true, onclick: () => this._wizDone() }, this._t("Fertig"))
        : this._el("button", { type: "button", class: "b", onclick: () => this._wizGo(w.step + 1) }, this._t("Weiter")));
  }

  // Karte „Einrichten“ in der Übersicht: alle Assistenten mit Stand; neues Display: erst die Grundeinstellungen
  _wizOverview(d) {
    const defs = this._wizDefs(d);
    const st = (k) => d.wizards?.[k] || {};
    const all = defs.every((x) => st(x.key).done);
    const hidden = all && this._uiOpt().wizHide === true;
    const card = this._card(this._t("Einrichten"), { wiki: "Setup-Wizards", help: this._t("Assistenten führen Schritt für Schritt durch die großen Funktionen. Sie zeigen dieselben Zeilen wie die Bereiche, alles wirkt sofort.") });
    if (hidden) { card.content.append(this._row(this._t("Alle Assistenten abgeschlossen"), null, this._el("button", { class: "t", type: "button", onclick: () => this._setUi("wizHide", false) }, this._t("Anzeigen")))); return card; }
    for (const x of defs) {
      const s = st(x.key);
      const n = this._wizSteps(x).length;
      const wait = d.setup_pending && x.key !== "basic";
      const state = s.done ? this._t("eingerichtet") : s.step ? this._t("angefangen, Schritt {0} von {1}", Math.min(s.step + 1, n), n) : wait ? this._t("nach den Grundeinstellungen") : x.on ? this._t("in Benutzung") : this._t("offen");
      const gi = this._el("span", { class: "gi" }); gi.style.setProperty("--gc", x.color);
      gi.append(customElements.get("ha-icon") ? this._el("ha-icon", { icon: x.icon }) : "•");
      card.content.append(this._el("div", { class: "navi mrow wrow" }, gi,
        this._el("span", { class: "gt" }, this._el("span", { class: "gn" }, x.title, this._el("span", { class: `wstate${s.done ? " ok" : s.step ? " go" : ""}` }, state)),
          this._el("span", { class: "gs" }, `${x.sub} · ${this._t("{0} Schritte", x.steps.length)}`)),
        this._el("button", { class: s.step && !s.done ? "b" : "t", type: "button", disabled: wait, onclick: () => this._wizOpen(x.key) }, s.done ? this._t("Ändern") : s.step ? this._t("Weiter") : this._t("Starten"))));
    }
    if (all) card.content.append(this._row(this._t("Alle Assistenten abgeschlossen"), null, this._el("button", { class: "t", type: "button", onclick: () => this._setUi("wizHide", true) }, this._t("Ausblenden"))));
    return card;
  }

  // Hinweis über dem Bereich: neues Display, Grundeinstellungen noch offen
  _wizBanner(d) {
    if (!d.setup_pending) return null;
    return this._el("div", { class: "wbanner" }, customElements.get("ha-icon") ? this._el("ha-icon", { icon: "mdi:auto-fix" }) : "✨",
      this._el("span", {}, this._el("b", {}, this._t("Neues Display: {0}", d.name || this._t("Display"))), this._el("span", {}, this._t("Die Grundeinstellungen dauern zwei Minuten."))),
      this._el("button", { class: "t", type: "button", onclick: async () => { await this._wizWS("dismiss", { device_id: d.id }); this._render(); } }, this._t("Später")),
      this._el("button", { class: "b", type: "button", onclick: () => this._wizOpen("basic") }, this._t("Jetzt einrichten")));
  }

  async _call(msg) {
    const w = msg.type === "hapanel/config/on_device" ? null : this._wait(this._waitLabel(msg));
    // ab 3.1.5b3: Stand vor der Änderung, für das Angebot „Auch auf … übernehmen?“
    const old = this._data?.displays.find((x) => x.id === msg.device_id);
    const ids = old ? this._copyIds(msg, old) : [];
    try {
      const res = await this._hass.callWS(msg);
      if (ids.length) { this._mark(old.id, ids); if (!this._wiz) this._offerAfter(old, ids); }
      w?.ok(msg.key === "reboot" || msg.key === "restart_app" ? this._t("Befehl angenommen") : null);
      const i = this._data.displays.findIndex((x) => x.id === res.id);
      if (i >= 0) this._data.displays[i] = res;
      this._msg = "";
      if (msg.type !== "hapanel/config/thermostat") this._render();
      return true;
    } catch (e) {
      w?.fail(e.message || e);
      this._msg = this._t("Fehler: {0}", e.message || e);
      this._render();
      return false;
    }
  }
}

// Neu geladenes Modul (andere Cache-Kennung nach Neuladen der Integration) im selben Fenster: nicht erneut definieren
if (!customElements.get("hapanel-panel")) customElements.define("hapanel-panel", HaPanelPanel);
