# Changelog – HA Panel integration

App changes: [HA-Panel › CHANGELOG](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md).

## 3.3.4

*Local controls without Home Assistant, the display as a music player and live camera pictures.*

Stable release of 3.3.3b1–3.3.4b5. Goes with app 3.4.12 – please update both: local controls, the music player and the WebRTC switch need the new app. Older apps keep working with the previous functions.

### New features

- **Local controls on the display:** the app's new view for thermostat, relays and local timers works without Home Assistant. Relay names and icons from HA are sent to the display, relays can be hidden from the view. New gesture action *Local controls*.
- **When HA is down** (per display, *Hardware and presence › Local controls*): the dashboard stays, or the local controls open after about 2 minutes without Home Assistant – no longer tied to the thermostat, so it also works for displays with only relays or timers. *Turn the screen on for it* is off by default, so a long HA restart no longer wakes the display at night. The old thermostat option is carried over. Also a new step in the *Basic display settings* wizard.
- **Display as music player (Sendspin):** new card *Music player (Sendspin)* under *Hardware and presence*. The display joins Music Assistant as a Sendspin player and plays in sync with your other Sendspin players. Music Assistant is found automatically (or enter an address); pair with the token shown on the card or allow it without pairing. Status on the card and as attributes of the new switch. While the voice assistant listens or replies, the music is muted. Thanks to swglitch (HA-Panel#108).
- **Camera live view (WebRTC) per display:** new switch under *Hardware* (entity in the device, off by default). Turning it on loads the checked module on the display, turning it off deletes it; *Load now* and *Delete* handle the module on its own. Displays that already use WebRTC stay on. The *Basic display settings* wizard has a new step *Cameras*.

### Improvements

- **Connection analysis, roaming:** the app reports Wi-Fi band, link speed and access point before and after every drop. A drop with a different access point afterwards counts as *roaming*; the repair names it and says what to check (two access points with a similar signal, transmit power, fast roaming/band steering). The list of drops shows the band.
- **Wiki:** new structure of the settings on the display, local controls, music player, WebRTC and roaming (7 languages).

### Bug fixes

- **Settings on the display locked although HA showed “Always”:** the integration now sends the access rule (and whether a PIN is set) every time the display connects.
- **Connection analysis:** restarts right after an app install or update no longer count as connection drops (no more false *Connection drops often* repair).
- **Xiaomi Vacuum Map Card:** the card's own `conditions` no longer cause a false repair “option „value“ unknown” (HA-Panel#99).
- **Navigation to the default dashboard:** *Navigate* to `/lovelace/…` or `/map` is no longer reported as “outside the dashboard” (HA-Panel#109). The dashboard check knows the new native `custom:streamline-card` (HA-Panel#111).
- **Gesture names in your language:** the default gestures showed their German names in every language. Stored names stay, so events and automations keep working.
- **History:** the last entry under *System* no longer runs together. The thermostat's *Change* button has its button style again. The wiki copy in HA was out of sync with the wiki pages.

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.4b5

Beta. Based on 3.3.4b4. Goes with app 3.4.12b4.

### Bug fixes

- **Gesture names in your language:** the default gestures (*Emergency restart*, *Screensaver*, *Screensaver: swipe left* …) showed their German names in every language. The settings page now shows them in the page language. The stored name stays the same, so events and automations keep working, and names you gave yourself are shown as they are.
- **History, last entry:** under System the last entry no longer runs together (time, event and cause now separated by “·”).
- **Thermostat, “When HA is down”:** the *Change* button had no button style.

## 3.3.4b4

Beta. Based on 3.3.4b3. Goes with app 3.4.12b4.

### Bug fixes

- **Xiaomi Vacuum Map Card, false repair:** the card's own `conditions` (entity with `value` / `value_not`) were checked like dashboard conditions and reported “option „value“ unknown”. They are the card's options and no longer reported (HA-Panel#99).
- **Navigation to the default dashboard:** a *Navigate* action to `/lovelace/…` or `/map` is no longer reported as “outside the dashboard” for app 3.4.12b4 or newer, which opens these dashboards (HA-Panel#109).
- Dashboard check knows the new native card `custom:streamline-card` from app 3.4.12b4 (HA-Panel#111).

## 3.3.4b3

Beta. Based on 3.3.4b2. Goes with app 3.4.12b3.

### New features

- **WebRTC per display:** new switch *Camera live view (WebRTC)* (config page › Hardware, entity in the device, off by default). Turning it off deletes the module on the display; *Load now* and *Delete* handle the module on its own. Displays that already use WebRTC report it and stay on.
- **Basic settings wizard:** new step *Cameras* asks whether the display should use WebRTC.
- **Wiki:** *Display settings › Camera live view (WebRTC)*, wizard step and camera card page in all languages.

## 3.3.4b2

Beta. Based on 3.3.4b1. Goes with app 3.4.12b2.

### Bug fixes

- **Settings on the display locked although HA showed “Always”:** if the access to the settings was never changed in HA, the display kept an old access rule with PIN stored on the display. The integration now always sends the access rule (and whether a PIN is set) when the display connects, so the display does what HA shows.

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.4b1

Beta. Based on 3.3.3b3. The local controls need app 3.4.12b1; older apps ignore the new settings.

### New features

- **Local controls on the display:** the app's new view for thermostat, relays and local timers (works without Home Assistant). Relay names and icons from HA are sent to the display, and relays can be hidden from the view. New gesture action *Local controls*.
- **When HA is down (new setting per display):** under *Hardware and presence › Local controls* choose whether the dashboard stays or the local controls open after about 2 minutes without Home Assistant – no longer tied to the thermostat, so it also works for displays with only relays or timers. *Turn the screen on for it* is off by default, so a long HA restart no longer wakes the display at night. The old thermostat option is carried over. Also a new step in the *Basic display settings* assistant; the thermostat card links to it.
- Wiki *Display settings*: new structure of the settings on the display and the local controls (7 languages); *Thermostat*, *Setup wizards*, *Modes* and *Notifications* updated; help chip on the new card.

### Bug fixes

- Wiki copy in HA (*Cards*) was out of sync with the wiki pages.

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.3b3

Beta. Based on 3.3.3b2. The music player needs app 3.4.11b2; older apps show a note instead.

### New features

- **Display as music player (Sendspin):** new card *Music player (Sendspin)* under display › *Hardware and presence*. Switch it on and the display joins Music Assistant as a Sendspin player and plays in sync with your other Sendspin players. Music Assistant is found automatically (or enter a server address); pair with the pairing token shown on the card (*Copy*), or allow it without pairing. Status is shown on the card and as attributes of the new switch *Music player (Sendspin)* (only in HA Panel by default, can be shown on the device). While the voice assistant listens or replies, the music is muted. Thanks to swglitch for the idea (HA-Panel#108).
- Wiki *Features*: music player (7 languages).

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.3b2

Beta. Based on 3.3.3b1.

### Bug fixes

- **Connection analysis, app installs:** restarts right after an app install or update (already with the new app version) no longer count as connection drops. Before, one install with several restarts could trigger a false *Connection drops often* repair.

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.3b1

Beta. Based on 3.3.2. The Wi-Fi details need app 3.4.11b1; with older apps everything works as in 3.3.2.

### Improvements

- **Connection analysis, roaming:** the app (3.4.11b1 or newer) reports the Wi-Fi band, link speed and access point before and after every drop. If the display was connected to a different access point afterwards, the drop counts as *roaming*; the repair then names it as the cause and recommends what to check (two access points with a similar signal, transmit power, fast roaming/band steering). The list of drops in the repair also shows the band.
- Wiki *Connection drops*: new row for roaming (7 languages).

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.2

**Happy New Year!** – *Users and modes on every display, setup wizards, a rebuilt settings page and a connection check.*

Stable release of 3.3.0b1–3.3.2b2 plus the connection analysis. Needs app 3.4.10 – please update both: users, the circle on the display and the shared gesture list only work together. Older apps keep working with the previous functions.

### New features

- **Users** (*Users and modes › User*): a display can know who is using it. Take people over from Home Assistant (with their picture, or your own picture or an icon) or add your own, e.g. *Guest* or the kids. A user can have their own dashboard, start page, theme, zoom, screensaver background and photo source, player, calendars and to-do lists, timer ringtone, voice pipeline, wake words, sounds and speaker, comfort temperature and settings access. *End the user*: never, after the screensaver or when nobody is there. Switching to a user with more rights asks for the PIN.
- **Switching users and modes**: entity `select.<display>_user`, action `hapanel.set_person`, and the gesture and button actions *Set mode* and *Switch user*. `hapanel.set_mode` works as before.
- **On the display** (*Users and modes › On the display*): mode and user as a circle (coloured ring with the mode icon, user picture in the middle) or as a badge at the front of the badge row – with its own tab each for *Dashboard*, *Screensaver* and *Music screensaver* (show, show as, position, placement *In the image*/*On the edge*, size, tap). *Apply to* copies a tab's settings to the others.
- **Setup wizards** (*Overview › Set up*, wand icon in the head of an area): eight wizards lead step by step through *Basic display settings*, *Screensaver*, *Users and modes*, *Timer*, *Live activities and badges*, *Voice assistant*, *Thermostat and relay* and *Presence*. Each opens with *What for?* (picture, what you get, what you need), every step explains *Why?* with the matching wiki picture. Changes take effect at once, *Cancel* restores the state from before, *Done* can copy the settings to other displays. The basic settings end with *Continue with* and recommend what the display can do and does not use yet. New displays offer the basic settings on their own.
- **Connection analysis:** HA Panel keeps the connection drops of every display for 7 days and guesses the cause from the pattern: shortly after "screen on" (Wi-Fi power saving), several displays at once (network or busy Home Assistant), weak Wi-Fi, app crash/restart, or no pattern. From 5 drops in 24 hours a **repair** appears that names the pattern, the latest drops (time, duration, cause) and recommendations; it disappears below 3. An app or display restart counts as its own cause. *System › Diagnostics › Self-check* shows the drops of the last 24 hours with their pattern and warns from the repair threshold. Home Assistant restarts and app installs/updates do not count. Diagnostics get a section *connections*, the sensor *Connected* the attributes *disconnects_24h* and *disconnect_cause*.

### Improvements

- **Settings page rebuilt:** every area as flat cards with the same terms everywhere, wider detail windows, copy icon after each card title and *Help* that explains the card and opens the wiki. Areas regrouped (Screen, Screensaver, Dashboard and appearance, Timer, Live activities and badges, Voice assistant, Gestures and buttons, Thermostat, Hardware and presence, Battery, Users and modes, System). With a mode or user selected, settings that layer cannot change are locked, not hidden; the lock shows where to change them as a tooltip.
- **Modes reworked:** each mode opens in a window with name, icon, colour, schedule and displays; what it changes is picked area by area, and many more settings can follow a mode. Order: default < user < mode.
- **One gesture list** (*Gestures and buttons*): each gesture applies in the dashboard, the screensaver or both, with the same actions everywhere. Buttons get one row each with short, double, triple and long press.
- **Back after a link:** *← Back to "…"* returns to where you came from, including scroll position and an open window or wizard; the browser's back and forward buttons do the same. Links such as *Change in System* jump straight to the card or row they mean.
- **Head of a page:** *Set up*, *Reset* and *Help* in one pill, icons only; the help text appears on the heading.
- **Events & to-dos on the screensaver:** any number of calendars and to-do lists per display and user (the limit of 8 is gone).
- **Thermostat temperature sensor:** texts no longer name manufacturers – simply "Bluetooth temperature sensor"; the list keeps showing only sensors the display can read.
- **adb:** an approval waiting on the display is recognised, updates wait 60 s for *Allow*.

### Optimizations

- *Support HA Panel* is the first card of the overview; the switcher in the page header shows the user's picture or the mode icon.

### Fixes

- **Home Assistant 2027.1:** remaining device lookups no longer use the deprecated registry call and the light no longer uses a deprecated constant (no deprecation warnings in the log).

### Wiki

- All pages follow the new settings page in 7 languages, with pictures of every card. New pages *Setup wizards* and *Connection drops*; *Thermostat* explains which Bluetooth sensors work. `custom:xiaomi-vacuum-map-card` is stable with app 3.4.10.

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.2b2

Beta. Based on 3.3.2b1.

### New

- **Setup wizards** (*Overview › Set up*, wand icon in the head of an area): eight wizards lead step by step through *Basic display settings*, *Screensaver*, *Users and modes*, *Timer*, *Live activities and badges*, *Voice assistant*, *Thermostat and relay* (displays with a relay) and *Presence*. They show the same rows as the areas, every change takes effect at once. On the right: live from the display (the screensaver wizard shows a picture drawn by the display). *Done* lists all steps and can copy the settings to other displays; *Cancel* restores the state from before the wizard.
- **Wizards explain what a function is for:** every wizard opens with a page *What for?* (picture from the wiki or a small flow, what you get, what you need). Steps show *Why?* below the question, the matching wiki picture (can be folded away) and *Read more in the wiki*, which opens the section in the wiki window; closing it returns to the step.
- **New displays** offer the basic settings on their own (*Later* dismisses the note).
- **Back after a link:** when a link inside the settings leads to another area or window, *← Back to “…”* at the top returns to where you came from, including scroll position and an open window or wizard. The browser's back and forward buttons do the same.

### Improvements

- **Icons in the head:** *Set up*, *Reset* and *Help* sit in one pill frame at the top right, icons only in one size and style; the name appears as a tooltip. Card heads use the same pill.
- **Help tooltip on the heading:** the help text of a card or page appears when hovering (or tapping) the heading; the help icon only says *Help – heading* and opens the detailed help.
- **Links jump to their target:** links such as *Change in System* (Pixabay API key), *Assign* (buttons) or the list *What presence controls* scroll to the card or row they mean and highlight it, instead of stopping at the top of the page.

### Wiki

- New page *Setup wizards* (7 languages).

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.2b1

Beta. Based on 3.3.1b1, needs app 3.4.10b1 for the new display settings (older apps use the *Dashboard* tab's values everywhere).

### Improvements

- **On the display with tabs** (*Users and modes › On the display*): the tabs *Dashboard*, *Screensaver* and *Music screensaver* each have their own *Show*, *Show as*, *Shows*, *Also without mode and user*, *Position*, *Placement*, *Size* and *Tap* – e.g. a circle in the dashboard and a badge in the screensaver. Existing settings carry over to all three tabs. *Change* in the screensaver area opens the matching tab.
- **Apply to:** copies the open tab's settings to another tab or to both. The music screensaver keeps its own position if the copied one is the middle.
- **Music screensaver:** eight positions – the middle belongs to the cover. Clock, weather and cover make room for the circle.
- **Screensaver placement:** *In the image* = a field in the grid like clock and weather (as before), *On the edge* = close to the screen edge, the grid field stays free.
- **Users and modes look like the standard settings:** in a user's or mode's view, *Clock*, *Playback* and *Events & to-dos* are the same rows with *Edit* as in the standard view; the window shows the user's or mode's calendars, lists, players or clock style, everything else is locked. *More settings* only lists values the user or mode really changes.
- **Locked rows in a user or mode:** the note "applies to all users" or "applies in every mode" is no longer written under each row. The lock next to the name shows it as a tooltip, with where to change it.

Support HA Panel: [GitHub Sponsors](https://github.com/sponsors/chochb) · [Buy Me a Coffee](https://buymeacoffee.com/chochb)

## 3.3.1b1

Beta. Based on 3.3.0b1, works with app 3.4.9b1 or newer (no app update needed).

### Improvements

- **On the display in one place** (*Users and modes › On the display*): every setting for the mode and user icon is now in this card, one group per place – *In the dashboard* (position, placement, size), *In the screensaver* (on/off, position, size) and *In the music screensaver* (on/off). *Tap* moved up next to *Shows*. In the screensaver area the rows *Contents › Mode and user* and *Playback › Large view › Mode and user* only show the state; *Change* jumps straight to the matching group and highlights it.
- **Switcher in the page header**: with a user selected it shows the user's picture, with a mode the mode's icon in its colour ring.
- **Support HA Panel** is now the first card of the overview.
- **Events & to-dos on the screensaver**: any number of calendars and to-do lists per display and per user – the limit of 8 each is gone.

## 3.3.0b1

**Make yourself at home** – *Users and modes on every display, a rebuilt settings page and a wiki with pictures.*

Beta. Based on stable 3.2.9. Needs app 3.4.9b1 – please update both: the users, the circle on the display and the shared gesture list only work together.

### New features

- **Users** (*Users and modes › User*): a display can now know who is using it. Take people over from Home Assistant (*People from Home Assistant*, with their picture – or your own picture or an icon) or add your own, e.g. *Guest* or the kids. A user can have their own dashboard, start page after waking, theme and light/dark, zoom, back button and larger tap area, screensaver background, photo source, dashboard page and player, calendars and to-do lists in the screensaver, timer ringtone, voice pipeline, wake words, sounds and speaker, comfort temperature and settings access. The default is *No user* – the display's own settings. *End the user*: never, after the screensaver or when nobody is there. Switching to a user with more rights asks for the PIN.
- **Switching users and modes**: entity `select.<display>_user`, action `hapanel.set_person`, and the gesture and button actions *Set mode* and *Switch user*. `hapanel.set_mode` works as before.
- **On the display** (*Users and modes › On the display*): mode and user as a circle – a coloured ring with the mode's icon, the user's picture in the middle – or as a badge at the front of the badge row. Position and size in the dashboard; in the screensaver the circle is a field of the layout (*Screensaver › Contents*) and optionally shown in the music screensaver's large view. *Tap* opens the choice or cycles through. With the default mode and no user nothing is shown, unless *Also without mode and user* is on. Badge rows make room for the circle.
- **Modes reworked** (*Users and modes › Modes*): each mode opens in a window with name, icon, colour, schedule and displays. What a mode changes is picked area by area in collapsible groups, and many more settings can now follow a mode (screen, screensaver, timer, live activities, voice, thermostat, settings access). Order: default < user < mode. Changing a default setting while a mode is active is kept when the mode ends.
- **One gesture list** (*Gestures and buttons*): each gesture applies in the dashboard, the screensaver or both, with the same actions everywhere (photo actions only in the screensaver). Screensaver gestures are moved over once. Buttons get one row each and a window for short, double, triple and long press.

### Improvements

- **Settings page rebuilt**: every area as flat cards instead of tiles, the same terms everywhere and wider detail windows with flat sections. The overview shows displays, status, notes, *Current* (screen, active mode and user, screensaver now, restarts) and *Support HA Panel*. Each card has the copy icon right after its title and *Help* at the right edge, which explains the card and opens the wiki; the copy menu lists only what the card shows. With a mode or user selected the page stays as usual – settings the layer cannot change are locked, not hidden.
- **Areas regrouped**: Screen, Screensaver, Dashboard and appearance, Timer, Live activities and badges, Voice assistant, Gestures and buttons, Thermostat (three cards, saves immediately), Hardware and presence (with a list of what presence controls), Battery, Users and modes, System (Updates, Check and report issues, Access and entities, Remote maintenance, Leave device, plus a page for all displays with language and the Pixabay key).
- **adb**: an approval waiting on the display is recognised, and updates wait 60 s for *Allow*.
- **Wiki and help**: all pages follow the new settings page in 7 languages, with collapsible sections, new pictures of every settings card, a numbered legend for the overview and the mode circle on the display. Help chips added for User, On the display, Switch, Current, Buttons, Updates and ESP display.

### Changes

- The mode pill in the page title is replaced by the switcher icon in the header.
- *Presence* is now part of *Hardware and presence*, *Modes* part of *Users and modes*, and *Timer* and *Live activities and badges* are separate areas. Old links to *Presence* still lead to the right place.

## 3.2.9

**Who's at the door?** – *Camera and views on command, louder answers, compass and horizon.*

Stable release of 3.2.9b1. Works with app 3.3.4 and later; the two new actions and the speech gain need app 3.4.8, app 3.4.8 recommended.

### New features

- **Action `hapanel.show_camera`** ([#73](https://github.com/chochb/HA-Panel-Integration/issues/73)): live camera picture full screen over the current view on displays or areas, screen on – e.g. the door camera when someone rings. Optional `duration` and `tag`; tapping closes it, and `notify` with `clear_notification` and the same tag closes it too.
- **Action `hapanel.navigate`** ([#72](https://github.com/chochb/HA-Panel-Integration/issues/72)): opens a view on displays or areas from an automation; optional `return_after` goes back to where the display was.

### Improvements

- **Louder voice replies per display** ([#74](https://github.com/chochb/HA-Panel-Integration/pull/74), thanks @swglitch): *Voice assistant › Output*, 0–15 dB per display for voice replies and announcements, sent to the app as `display_gain_db`; also copied with the display's settings.
- Wiki *Supported cards*: `custom:compass-card` and `custom:horizon-card` added; *Notifications* explains both new actions with an example.

### Changes

- **simon42 M3 variant no longer supported:** the private test fork `custom:simon42-m3-dashboard` (cards `simon42-m3-*`) is no longer recognised. The original simon42 Dashboard Strategy works as before.

## 3.2.9b1

Beta. Based on stable 3.2.8. The new actions and the speech gain need app 3.4.8b3.

### New features

- **Action `hapanel.navigate`** ([#72](https://github.com/chochb/HA-Panel-Integration/issues/72)): opens a view on displays or areas from an automation; optional `return_after` goes back to where the display was.
- **Action `hapanel.show_camera`** ([#73](https://github.com/chochb/HA-Panel-Integration/issues/73)): live camera full screen over the current view, with `duration` and `tag`. Tapping closes it; `notify` with `clear_notification` and the same tag closes it too.
- **Display speech gain** ([#74](https://github.com/chochb/HA-Panel-Integration/pull/74), thanks @swglitch): Voice Assistant › Output, 0–15 dB per display for voice replies and announcements, sent to the app as `display_gain_db`; also copied with the display's settings.

### Changes

- **simon42 M3 variant no longer supported:** the private test fork `custom:simon42-m3-dashboard` (cards `simon42-m3-*`) is no longer recognised. The original simon42 Dashboard Strategy works as before.

## 3.2.8

**Who set that timer?** – *Timers on every display, voice on every speaker.*

Stable release of 3.2.8b1–3.2.8rc7. Works with app 3.3.4 and later; the new timer, speaker and voice options need app 3.4.7, app 3.4.7 recommended. The timer list per display needs Home Assistant 2026.12 or later.

### New features

- **Voice replies, announcements and timer ends on a speaker:** pick a media player per display (HomePod, Sonos, Music Assistant …; suggested from the music screensaver). *Voice assistant › Output*: display, speaker or both; follow-up questions keep working, for voice via HA Panel and via ESPHome. A speaker shared by several displays rings only once. *Test* plays a chime and a short announcement. If the speaker is not available, the display plays and rings itself.
- **Timer settings in three cards:** *Timer · Display*, *Timer · Ringing*, *Timer · Starting*, one setting per question. Existing settings carry over.
  - **Rings on:** *Nowhere*, *Display*, *Speaker* or *Both*.
  - **Ringtone** for display and speaker with *Listen*: ten AOSP tones (Apache 2.0), the Voice PE timer sound (CC BY 4.0) or your own file (`/local/…`, `/media/…`).
  - **Ring duration** (short, 30 s, 1, 2, 5 min, until confirmed) and **ring volume** for speakers (20–100 %, restored afterwards).
  - **Announce timer name:** the announcement comes over the ringing, which gets quieter while it speaks, and names the room – “The Pizza timer in the Kitchen is done”, in German with the right preposition (“im Bad”, “in der Küche”).
- **Stop the ringing from anywhere:** tapping or swiping the end message, *Stop* or the wake word at a display, or stopping the speaker (e.g. “Siri, stop” on a HomePod) ends it on every display and speaker. New event `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source`).
- **Ring only where someone is:** timers of other displays ring only on displays whose presence reports someone (on by default), and with *Ring here only when someone is present* (per display, off by default) even the display a timer started on stays silent while nobody is there – as long as another display rings. Someone entering while it still rings hears it.
- **Ringing per mode:** *Rings on*, ringtone, ring duration and ring volume can be set per mode, e.g. *Sleep: Nowhere* silences display and speaker. Modes that use *Timer end sound: Off* keep working.
- **Timers of other services** (*Timer · Display*, per display): timer helpers, other timer lists (e.g. Voice PE), Google Home, Alexa Media and HOMEii timers show up and ring like HA Panel's own. *Take over from dashboard cards* also brings in end-time sensors of appliances (dishwasher, oven, 3D printer …) with their card settings.
- **One timer list per display** (`timer_list.<display>_timers`, HA 2026.12+), the central place for timers: voice, automations (`timer_list.create_timer`, `hapanel.start_timer`), gestures, keys and the display's settings page all put their timers there, so they show in timer cards and on phones. A reconnecting display gets the current timers. New websocket op `create` on `hapanel/device/timer`.
- **Tap on the timer** (per display): *Show buttons*, *Card as pop-up*, *Open page* or *More info*.
- **Pause and resume** a running timer from its live activity (`HAPANEL_TIMER_PAUSE` / `HAPANEL_TIMER_RESUME`), on the original for mirrored timers.
- **Tone after speaking** (*Voice assistant › Detection*, per display, off by default): a short tone on the display as soon as HA has detected the end of your sentence. Own tone and volume, adjustable per mode, also as entities.
- **Blueprints on the settings page:** card *Blueprints* (notification, doorbell, question) and a row in *Timer · Starting*, with what each does, whether it is used, *Open* and *Show*.
- **Music Assistant chime before announcements:** *Always*, *Not for voice replies* (replies ~2 s sooner, announcements keep the chime) or *Never*.

### Improvements

- **Illustrated guides reworked** (wiki and help window, all 7 languages): one sentence and a picture, numbered setup screenshots, *Typical setups*, details collapsed; diagrams and mode screenshots in every language.
- **adb on the Shelly Wall Display:** wiki, setup assistant and repair dialogs name the exact labels the display shows (firmware 2.8.7).
- **Setup wizard and mode presets** now translated in French, Dutch, Spanish, Italian and Polish.
- **Mode view:** “Standard: …” only appears below rows the mode actually changes.
- **Voice timers:** names like “den” or “meinen” count as a timer without a name.
- Wiki *Supported cards*: iframe, `custom:m3-tasks-card`, `custom:apple-hasync-reminders-card` and section `background` added.

### Optimizations

- On a speaker, all ring repeats and the announcement go out as one stream, so music is interrupted only once.
- No more blocking file access in Home Assistant's event loop when mixing ringing and announcement.

### Bug fixes

- **HA Panel does not start by itself after a reboot** ([Int#71](https://github.com/chochb/HA-Panel-Integration/issues/71), Shelly X2): when the app can't show that it starts itself, the integration checks and repairs the home screen and the vendor's autostart list on connect (at most every 6 hours, `start_check` in the diagnostics). The watchdog stays as fallback.
- **Timer buttons on Assist timers without a timer list** (HA 2026.12) now use the new TimerManager API instead of failing silently.
- **Stopping a timer ringing on a Music Assistant speaker** takes effect right away (ringing plays in the queue, music resumes afterwards).
- **Help window layout:** weather gallery, tables, code blocks and headings; wiki review fixes in all languages.
- Configuration page: a hidden button no longer shows as “null”.

## 3.2.8rc7

Beta. Contains 3.2.8rc6. Works with app 3.4.7rc3.

### Changes

- Mode view: "Standard: …" now only appears below rows the mode actually sets differently (●). Rows the mode leaves alone look exactly like in *Standard*.

## 3.2.8rc6

Beta. Contains 3.2.8rc5. Works with app 3.4.7rc3.

### New

- **Ringtone, ring duration and ring volume per mode** (*Timer · Ringing*, with the "Settings for" pill on a mode), e.g. *Sleep*: quieter and short. When the mode ends, the *Standard* values come back.

### Changes

- Mode view: the hint "for all modes" is gone. Only rows a mode can change show their Standard value below the name ("Standard: …"); all other rows show nothing.
- In a mode, *Rings on* now looks the same as in *Standard* (same name, same four buttons, plus ● and ↺) instead of a drop-down named "Timers ring on".

## 3.2.8rc5

Beta. Contains 3.2.8rc4. Works with app 3.4.7rc3.

### New

- **Timers ring on, per mode** (*Timer · Ringing* › *Rings on*, with the "Settings for" pill on a mode): *Nowhere*, *Display*, *Speaker* or *Both*, in the same terms as the card. The old mode setting *Timer end sound* only silenced the display, so a speaker kept ringing in *Do not disturb* or *Sleep*. Now e.g. *Sleep: Nowhere* silences both. When the mode ends, the *Standard* setting and the chosen ringtone come back. Default unchanged: timers ring in every mode. Modes that already use *Timer end sound: Off* keep working.
- **Own timers: ring here only when someone is present** (*Timer · Display*, per display, off by default): when a timer started on this display ends and its presence reports nobody, the display and its speaker stay silent – but only if at least one other display rings because someone is there. Otherwise (fallback) it rings as usual. If someone enters while it still rings, it rings here too. Applies to timers in the display's timer list (voice, automations, gestures with Home Assistant); timers the app starts without Home Assistant always ring.

### Changes

- **Timers of other services – only timers can be selected:** *Add timer* now offers only timer entities: timer helpers (`timer.*`), timer lists (`timer_list.*`) and sensors with a timer list (Google Home, Alexa Media, HOMEii). End-time and remaining-time sensors of appliances (dishwasher, oven, 3D printer …) come in only via *Take over from dashboard cards*, together with their card settings. The integration checks this on saving too; sources already added stay.

## 3.2.8rc4

Beta. Contains 3.2.8rc3. Best together with app 3.4.7rc3.

### New

- **Tone after speaking** (*Voice assistant* › *Detection*, per display, off by default): a short tone on the display as soon as Home Assistant has detected the end of your sentence and the assistant starts working. It fills the wait until the answer and always comes from the display, also when answers play on a speaker. Separate from the wake-word sound, with its own tone (two new ones: *Got it*, *Soft*) and volume, and adjustable per mode (e.g. off in *Sleep*). It never plays while the microphone is still sending. Also as entities *Tone after speaking* and its volume.
- **Timers of other services** (*Timer · Display* › *Timers of other services*, per display): timers that don't come from HA Panel show up like its own – live activity, badge, end message and ringing by this display's settings. Works with any entity: timer helpers (`timer.*`) and other timer lists (`timer_list.*`, e.g. Voice PE) are fully controllable (pause, +5 min, set, stop); lists in an attribute (Google Home `…_timers`, Alexa Media `…_next_timer`, HOMEii) and sensors with an end or remaining time (dishwasher, oven, washer, 3D printer …) are shown and ring, Google timers can also be stopped. *Take over from dashboard cards* collects timers from cards like the timer-bar-card including their settings (`start_time`, `end_time`, `duration`, `remain_time` …). The live activity shows only the buttons the source supports (app 3.4.7rc3).

## 3.2.8rc3

Beta. Contains 3.2.8rc2. Best together with app 3.4.7rc2.

### Bug fixes

- **Stopping a timer that rings on a Music Assistant speaker:** the ringing now plays in the player's queue instead of as an announcement. A Music Assistant announcement holds the player until it ends, so *Stop* on the display, by voice or via Siri on the HomePod/Apple TV only took effect afterwards. Music that was playing before starts again after the ringing. Unless a ring volume is set, the ringing uses the player's current volume.
- **Stop by voice when only the speaker rings:** the timer-end notification tells the app how long the speaker rings (`speaker_ring_s`), so the display listens for *Stop* and the wake word even when it stays silent itself (app 3.4.7rc2).
- **Room in the announcement:** the room is now part of the sentence – “The Pizza timer in the Kitchen is done”, in German with the right preposition (“im Bad”, “in der Küche”, “auf der Terrasse”), otherwise a neutral form (“im Raum …”); also for timers without a name.
- No more blocking file access in the event loop while mixing ringing and announcement.

### New features

- **Ring volume** (card *Timer · Ringing*): the speaker rings at its own volume (20–100 %) and returns to the previous volume afterwards – however the ringing ends (rang out, confirmed on a display, by voice, Siri stop), before music resumes, and only after the last of several timers on the same player. Default: same as player (unchanged).

## 3.2.8rc2

Beta. Contains 3.2.8rc1. Best together with app 3.4.7rc1 (older apps keep their 3 s ringing with the known sounds).

### New

- **Timer settings rearranged:** the *Timer* card is now three cards – *Timer · Display*, *Timer · Ringing*, *Timer · Starting* – with one setting per question. **Rings on** (*Nowhere*, *Display*, *Speaker*, *Both*) replaces *Timer end sound: Off* plus *Timer end on*; one **Ringtone** for display and speaker with *Listen*; **Announce timer name** replaces *On the speaker*. Existing settings carry over: sound *Off* with speaker or both becomes *Speaker*, only *Off* with display becomes *Nowhere*. A mode with *Timer end sound: Off* still only silences the display.
- **Timer ringtones:** Oxygen, Osmium, Cesium, Timing, Scandium, Departure, Helium, Carbon, Platinum, Argon (Android Open Source Project, Apache 2.0) and the Voice PE timer sound (CC BY 4.0, see `frontend/sounds/LICENSES.md`) sound the same on the display and on the speaker, or your own sound file (`/local/…`, `/media/…`).
- **Ring duration:** short (3×), 30 s, 1, 2 or 5 min, or until confirmed – for the display and the speaker. The speaker gets the repeats as one stream, so music is interrupted only once.
- **Announcement over the ringing:** with *Announce timer name* the speaker starts ringing and the announcement comes on top, the ringing gets quieter while it speaks (one stream, so “Siri, stop” ends both). Needs ffmpeg in Home Assistant (standard); otherwise announcement, then ringing as before.
- **Stop the ringing from anywhere:** tapping or swiping away the end message, the wake word or “Stop” at the display (app 3.4.7rc1), or stopping the speaker (e.g. “Siri, stop” on a HomePod) ends the ringing on every display and speaker. New event `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source`: `display`, `voice`, `speaker`).
- **Timers of other displays on their speaker, only where someone is:** with *Show timers of other displays*, a timer end now also follows that display's speaker setting (a speaker shared by several displays rings only once). *Ring only when someone is present* (on by default): a display whose presence reports nobody gets the end message silently and starts ringing if someone enters while it still rings. Without presence nothing changes; the display the timer ran on always rings.
- **Announce the room:** for timers of other displays the speaker says where the timer ran (“The Pizza timer in the Kitchen is done”), on by default.

### Changes

- **No chime before timer ringing:** the row *Chime before timer end* (3.2.8rc1) is gone; the ringtone is the alert. *Pre-announce chime* is now called *Music Assistant chime before announcements*.

### Bug fixes

- Configuration page: a hidden button no longer shows as the text “null” (e.g. under the timer sound).

## 3.2.8rc1

Beta. Contains 3.2.8b9. Works with app 3.3.4 and later; best together with app 3.4.7b9.

### Improvements

- **Pre-announce chime clearer:** *Voice assistant › Output › Pre-announce chime* now offers *Always (player setting)*, *Not for voice replies* and *Never*. *Not for voice replies* plays replies without Music Assistant's chime (sooner), while announcements (`assist_satellite.announce`, start conversation) keep it. Works for voice via HA Panel and via ESPHome.
- **Chime before timer end:** own row in the *Timer* card (same as announcement chime, on, off) when timer ends go to a Music Assistant speaker.

## 3.2.8b9

Beta. Contains 3.2.8b8. Works with app 3.3.4 and later; best together with app 3.4.7b9.

### Improvements

- **Faster voice replies on Music Assistant speakers:** new row *Voice assistant › Output › Pre-announce chime* (same as player, off, on). Off skips Music Assistant's ~2 s chime before each reply, announcement and timer announcement. Output then goes through `music_assistant.play_announcement`; if Music Assistant refuses, it falls back to the previous way. Other players are unchanged.

## 3.2.8b8

Beta. Contains 3.2.8b7. Works with app 3.3.4 and later; best together with app 3.4.7b8.

### New

- **Voice replies, announcements and timer ends on a speaker:** pick a media player per display (HomePod, Sonos, Music Assistant …; suggested from the music screensaver). *Voice assistant › Output › Voice replies and announcements*: display, speaker or both; follow-up questions keep working (the display listens again once the speaker has finished), for voice via HA Panel and via ESPHome. Card *Timer › Timer end on*: display, speaker or both, on the speaker a chime, the announcement “The … timer is done” in the assistant's voice, or both. If the speaker is not available, the display plays and rings itself. Button *Test* plays a chime and a short announcement. Needs app 3.4.7b8.

### Fixes

- **Help window, weather gallery on the Screensaver page:** the captions of the first column stood next to the picture in bold and covered the second column, and the pictures had different sizes. Picture tables now show as a grid of equally sized tiles with the caption below, wrapping to two columns in a narrow window.
- **Help window, layout:** tables no longer push their second column out of view, code blocks scroll on their own instead of the whole page, code inside numbered steps is shown as code, headings are clearer, and `<code>` in fold-out titles and `&lt;…&gt;` show as text.
- **Wiki diagrams in every language:** the flow diagrams (install wizard, screen states, presence, security, beta channel, strategy, switch back, battery range, live badges) were English on all language pages; they now exist in DE, FR, NL, ES, IT and PL. The battery-range labels no longer overlap; the live-badges diagram had tap and hold swapped.
- **Wiki review, all languages:** broken link to the local-settings section (Security), self-check path (Troubleshooting), the Shelly-dimming answer described the opposite of what HA Panel does (FR/NL/ES/IT/PL), shortened diagnostic-sensor note, steps now match the markers in the screenshots (Original app and uninstall, Notifications), missing sentences (adb *off_at*, HOMEii pins, card-contribution ways), M3 Cards list now includes pet and departures, outdated version notes and stable version on Supported cards, UI names aligned with the settings page (presence, proximity threshold, adb action, display-off path).
- **Setup wizard in French, Dutch, Spanish, Italian and Polish:** 50 texts of the display setup (pick display, adb, dashboard, functions, Shelly take-over, self-check) were missing and showed in English; they are now translated.
- **Mode presets in every language:** new installations in French, Dutch, Spanish, Italian and Polish get *Do not disturb*, *Focus* and *Sleep* in their language (existing modes keep their names). The self-check hint in the wizard now points to System › Self-check.
- **Wiki screenshots:** modes (setup, mode layer, mode pill) in all 7 languages with localized mode names; the home-page picture of the settings on the display shows the current app.

## 3.2.8b7

Beta. Contains 3.2.8b6. Works with app 3.3.4 and later.

### Changes

- **Blueprints on the settings page:** the four blueprints the integration installs now show up where they are needed. Area *Timers & live activities* has a new card *Blueprints* (notification, doorbell, question), the card *Timer* a row *Blueprint*. Each row explains in one sentence what the blueprint does and its name in Home Assistant, shows whether it is already used (or missing), *Open* goes to the blueprints in Home Assistant and *Show* lists the automations or scripts that use it. Wiki page *Notifications* updated in all 7 languages.

## 3.2.8b6

Beta. Contains 3.2.8b5. Works with app 3.3.4 and later; best together with app 3.4.7b7.

### Changes

- **Wiki and help window, illustrated guides reworked:** every page now starts with one sentence and a picture, then *Set it up* with a numbered screenshot of the matching area and at most five steps, a *Typical setups* table (“I want … | Setting”), short help blocks and everything else once, collapsed under *In detail*. New screenshots for every setup area in all 7 languages, current paths and names everywhere, version notes up to the current stable removed. The settings page picture in the README and wiki gallery is new as well.

## 3.2.8b5

Beta. Contains 3.2.8b4. Works with app 3.3.4 and later; the *Pause*/*Resume* button needs app 3.4.7b7.

### New features

- **Pause and resume a running timer from its live activity:** the timer buttons (*+5 min*, *Time left …*, *Stop*) get *Pause* / *Resume* (`HAPANEL_TIMER_PAUSE` / `HAPANEL_TIMER_RESUME`). They act on the timer in its timer list, so all displays, timer cards and phones follow; for timers mirrored from another display they act on the original. A paused local timer of the app shows as paused on the mirroring displays too.

### Changes

- **Wiki *Installation*, adb on a Shelly Wall Display:** the steps now name the exact labels the display shows (firmware 2.8.7): *Settings › General › About Device*, the rows *FW Version* (F) and *Hardware Revision* (H), the Shelly *Developer Options* (English only) with *Open Android settings* and *Enable ADB*, and Android's *Developer options › USB debugging*, in the display's language where the display translates them. In all wiki languages.
- **Setup assistant and adb repair dialogs:** the same exact labels in the adb help (Shelly Wall Display): *About Device*, *FW Version* / *Hardware Revision*, *Enable ADB* (was “Enable ADB over WiFi”) in the Shelly *Developer Options*, Android's *USB debugging* by its translated name. Dutch and Slovak name the English Shelly labels, as the display shows them.
- **Voice timers:** names like “den” or “meinen” (Assist misrecognition of “den Timer auf 3 Minuten”) are shown like a timer without a name – running timer, end notification and the `hapanel_timer_finished` event. Real names stay.

### Bug fixes

- **Timer buttons on Assist timers without a timer list (Home Assistant 2026.12):** *+5 min*, *Time left …* and *Stop* now also use the new timer API of Home Assistant 2026.12 instead of failing silently.
- Wiki *Notifications* and *Features* in all languages.

## 3.2.8b4

Beta. Contains 3.2.8b3. Works with app 3.3.4 and later; best together with app 3.4.7b6.

### Changes

- **Occasion animations removed for now:** the tile *Occasion animations*, its settings, the Lottie files and the wiki section from 3.2.8b2 are taken out again. The focus is now on improving existing features, fixing bugs and usability; the animations may come back later. Settings saved with 3.2.8b2 or 3.2.8b3 are ignored.

### Bug fixes

- **HA Panel does not start by itself after the display boots (Int#71, Shelly Wall Display X2):** if the app cannot show that it starts by itself after booting, the integration now checks the display's home screen and the chip vendor's autostart list each time the display connects (at most every 6 hours), records what it found (`start_check` in the diagnostics file) and sets HA Panel as home screen and on the autostart list again. Until then the watchdog keeps bringing HA Panel back a few minutes after a boot.
- Wiki *Troubleshooting* in all languages.

## 3.2.8b3

Beta. Contains 3.2.8b2. Works with app 3.3.4 and later; starting timers through the timer list and *Tap on the timer* need app 3.4.7b5. The timer list per display needs Home Assistant 2026.12 or later.

### New features

- **One timer list per display – the central place for all timers:** every display now has a timer list entity (`timer_list.<display>_timers`) in Home Assistant 2026.12 and later; in ESPHome mode the ESPHome device's timer list is used as before. Voice timers, automations and scripts (`timer_list.create_timer`, also `hapanel.start_timer`), and – with app 3.4.7b5 – gesture, key and the display's settings page all put their timers there. HA Panel then shows them according to the display's timer settings (live activity, end notification, sound, ringing, edge glow, other displays). Timers set on the display are now visible everywhere a timer list is shown, e.g. in timer cards and on phones. Like ESPHome timers they are kept in Home Assistant's memory and are gone after a restart. Without a timer list (Home Assistant before 2026.12) or without a connection, the app starts a local timer as before.
- **Tap on the timer (per display):** new option in *Timers & live activities › Timer*, like *Tap on playback*: *Show buttons* (default, +5 min, time left, stop), *Card as pop-up* (`timer-list`, `custom:m3-timer-card` or another card of the dashboard with a timer list, settings taken from the first card of this type), *Open page* or *More info* (the timer list).

### Changes

- **Action `hapanel.start_timer`** now creates the timer in the display's timer list (same as `timer_list.create_timer`); only without a timer list it sends a local timer to the app.
- **Reconnect:** a display that reconnects gets the current timers of its timer list (event `sync`), so timers that ended while it was offline disappear there (app 3.4.7b5).
- **Websocket `hapanel/device/timer`:** new op `create` (`duration`, `name`); answers `no_timer_list` when the display has no reachable timer list.
- Wiki *Notifications* (timers) in all languages.
## 3.2.8b2

Beta. Works with app 3.3.4 and later; *Occasion animations* need app 3.4.7b4. Contains 3.2.8b1.

### New features

- **Occasion animations in the screensaver:** new tile *Occasion animations* under Screensaver. Now and then a short, funny animation plays over the clock or photos: a snowman in winter, fireworks on New Year's Eve (18:00 to 03:00), the Easter bunny (Good Friday to Easter Monday), pumpkins, bats and a spider for Halloween (25 to 31 October), Santa Claus in Advent and at Christmas, confetti at carnival, cake and confetti on birthdays with the name from the chosen birthday calendars (events with “Birthday”, “Geburtstag” and the like in the title). Choose occasions and holidays, the interval in minutes and whether they also play at night; *Test animation* plays one right away (over the dashboard if the screensaver is off). *Also over the dashboard* (default off, own interval, default 60 min) plays them over the dashboard page too: only characters in a corner or across the screen, no full-screen effects, taps go through. While a weather animation runs, full-screen effects are skipped. Priority: birthday, holiday, season; winter is mirrored in the southern hemisphere and skipped in the tropics. 19 animations from LottieFiles (Lottie Simple License, list with creators in `fx/README.md`), delivered by the integration at `/api/hapanel/fx/`. Wiki *Screensaver* in all languages.


## 3.2.8b1

Beta. Works with app 3.3.4 and later; timers ringing in *Do not disturb* and *Sleep* need app 3.4.7b2.

### New features

- **Timer end sound per mode:** *Timer end sound* can now be changed in a mode (area *Timers & live activities*, card *Timer*, while editing a mode). Together with app 3.4.7b2 timers ring like an alarm clock in every mode, also while notifications are muted (*Do not disturb*, *Sleep*); set the sound to *Off* in a mode to keep timers quiet there. Displays with the timer end sound off stay silent as before. Wiki *Modes* and *Notifications* in all languages.


## 3.2.7

Stable release of 3.2.6b1–3.2.7b3 (3.2.6 had no stable release). Works with app 3.3.4 and later; the new options need app 3.4.6, app 3.4.6 recommended.

### New features

- **Timers & live activities:** the area *Live badges* is now *Timers & live activities* with its own card *Timer*. The timer settings moved there from *Voice › Display* (same values, nothing to set again) and now also apply to timers started without voice: *Notification when a timer ends*, *Timer end sound* (off, system sound, alarm or a wake word tone, with *Listen*), *Timer end ringing* (short or until confirmed) and *Edge glow*. Sound and ringing are also available as select entities via the eye icon.
- **Voice timers as live activities with buttons:** a running timer can be changed on the display (*+5 min*, *Time left …*, *Stop*); the integration changes the running HA timer directly. The end comes as a notification on the display the timer was set on; confirming it on one display clears it everywhere and fires `mobile_app_notification_cleared` once (`tag: timer_<last 8 characters of the timer ID>`).
- **Local timers:** gesture/key function *Start timer*, also on the display's settings page. The timer runs in the app, also without HA.
- **Show timers of other displays:** option per display; a timer running on another display appears with the same live activity and buttons, which change it where it runs.
- **Action `hapanel.start_timer`** (displays or areas, `duration`, optional `name`) and **event `hapanel_timer_finished`** (`device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id`, `tag`).
- **Blueprint *HA Panel – Timer*:** start timers from any trigger and/or react to the end (own actions, filter by display and timer type, clear the end notification after X seconds).
- **Timer buttons for every notification:** actions `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE`, `behavior: duration` (slider card), `actions_visible`, `edge_glow`, `sound_repeat`, `sound` by name (`alarm`, `blip`, `chime`, `computer`, `robot`, `click`). The blueprint *HA Panel – Mitteilung* got a section *Tasten und Hervorhebung*.
- **Screensaver › Photos › Source › Ambient** (HP-153): calm Pixabay scenes as video loops and/or still images, topics, *Follow the weather*, *Video quality* (automatic, 720p, 1080p, still images only). HA downloads each video once and serves it to the displays (up to 1.5 GB). Needs the Pixabay API key.
- **Screensaver › Dashboard page › First tap switches** ([#90](https://github.com/chochb/HA-Panel/issues/90)) and **Weather on the glass**, both off by default.
- **Dashboard › Controls › Larger touch area** (HP-157, per display): *Normal* (default), *Large* or *Off*; copied with „Apply to other displays“.

### Improvements

- **Structured help tooltips:** the ⓘ tooltips are split into paragraphs, choices become a bullet list; *Tap for detailed help* is a separate line. All languages, no text changes.
- **Microphone volume as a factor** (*Default, 2× … 10×*) instead of percent. Saved values keep their effect (200 % = 2×). The entity `number.…_voice_mic_volume` now takes 1–10 – **automations that set it must use the factor** (2 instead of 200).
- **Photos › Preview** (HP-156): *View on display* opens the screensaver preview with the chosen weather and time of day. The forecast photo and its switch are gone.
- Wiki in all languages: timers, notifications, ambient, dashboard page options, touch area, `custom:timer-bar-card` ([#91](https://github.com/chochb/HA-Panel/issues/91)), troubleshooting app start.

### Optimizations

- None in the integration.

### Bug fixes

- **App did not come back after an app update or a power cut** ([Int#71](https://github.com/chochb/HA-Panel-Integration/issues/71)): the integration starts the app after every app update, the watchdog brings HA Panel to the front if it only runs in the background, and network adb stays on as long as the app cannot show that it starts by itself after boot (attribute `kept_for_restart` on the adb switch).
- **Wake words 1 and 2 swapped after a Home Assistant restart** (ESPHome voice).
- **Notification script blueprint** was rejected by Home Assistant (`Unknown selector type ui_action`) since 3.2.5.
- **Dashboard check with stack-in-card `mode`** ([#86](https://github.com/chochb/HA-Panel/issues/86)) no longer fails with `'list' object has no attribute 'get'`.
- **Copy offer after a change** only lists displays that really have a different value.

## 3.2.7b3

Beta. Works with app 3.3.4 and later; local timers, mirroring and *Start timer* need app 3.4.6rc4. Contains 3.2.7b2.

### New features

- **Timers & live activities:** the area *Live badges* is now *Timers & live activities* with its own card *Timer*. The timer settings (notification, sound, ringing and edge glow at the timer end) moved there from *Voice › Display* – same values, nothing to set again. They now also apply to timers started without voice.
- **Local timers:** new gesture/key function *Start timer*; the display's settings page has *Start timer* too. The timer runs in the app, also without HA, with the same live activity and buttons as a voice timer.
- **Show timers of other displays:** new option per display. A timer running on another display (voice or local) appears with the same live activity and buttons; the buttons change the timer where it runs. At the end each display shows the end notification with its own settings, confirming it on one clears it everywhere.
- **Action `hapanel.start_timer`:** starts that local timer on displays or areas from automations and scripts (`duration`, optional `name`).
- **Event `hapanel_timer_finished`:** fires when a display timer ends (local or voice) with `device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id` and `tag`.
- **Blueprint *HA Panel – Timer*:** start timers from any trigger and/or react to the end (own actions, filter by display and timer type, clear the end notification after X seconds). Both parts optional.
- Wiki *Notifications › Timers* in all languages.

## 3.2.7b2

Beta. Works with app 3.3.4 and later. Contains 3.2.7b1.

### Changes

- **Structured help tooltips:** the ⓘ tooltips on the settings page are no longer one block of running text. Each sentence gets its own paragraph, and options explained as *Choice: explanation* become a bullet list with the choice in bold. Works in all 8 languages without changing any text; the hint *Tap for detailed help* is now a separate line.

## 3.2.7b1

Beta. Works with app 3.3.4 and later; the buttons in a running timer and the timer end sound/ringing options need app 3.4.6rc3. Contains 3.2.6b9.

### New features

- **Change a running voice timer:** the running timer's live activity on the display now has *+5 min*, *Time left …* (slider, sets the remaining time) and *Stop* (tap the activity to show them). The integration changes the running HA timer directly (no new timer); `mobile_app_notification_action` fires as usual with `tag: voice_timer:<timer id>` and actions `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_SET` / `HAPANEL_TIMER_CANCEL`.
- **Timer end sound and ringing per display:** Settings › Voice › Display › *Timer end sound* (off = display only, system sound, alarm or one of the wake word tones; *Listen* plays it on the display) and *Timer end ringing* (short = 3×, or until confirmed = every 3 s, at most 10 min). Via the eye icon both also as select entities on the device, e.g. to switch the sound off by automation depending on presence.
- **Notification sound by name:** `data.sound` also accepts `alarm` and the wake word tones `blip`, `chime`, `computer`, `robot`, `click` (app 3.4.6rc3).

### Changes

- **Timer end without buttons:** an ended timer is done – the end notification only informs, without *+5 min / Duration / Done* (extend while the timer is running). Tapping or swiping it confirms it: it disappears on every display and `mobile_app_notification_cleared` fires once with `tag: timer_<last 8 characters of the timer ID>`, e.g. to stop a ringing script on HomePods or the TV. The timer buttons `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` keep working in your own notifications.

### Bug fixes

- **Copy offer after a change:** settings stored without an entity (home view, pop-up, tap area, prebuilt pages, web content) are now compared by their real value. Before, the offer also listed displays that had a different value.

### Documentation (wiki, 7 languages)

- Notifications › Voice timers and Features: buttons in a running timer, timer end without buttons, confirmation event, sound and ringing, `sound` names.

## 3.2.6b9

Beta. Works with app 3.3.4 and later; voice timers as live activities and the timer end notification need app 3.4.6rc2. Contains 3.2.6b8.

### New features

- **Timer end as notification with buttons:** when a voice timer ends (the display's `timer_list`, HA Panel or ESPHome voice), the integration sends a live notification to the display it was set on, with *+5 min*, *Duration …* (slider card on the display) and *Done*. Settings › Voice › Display: *Notification when a timer ends* (on by default) and *Edge glow when a timer ends* (off by default).
- **Timer buttons for every notification:** actions `HAPANEL_TIMER_ADD` (new timer named `timer_name` on the display's `timer_list` or `timer_entity`, duration from the button or the slider) and `HAPANEL_TIMER_DONE`. The integration runs them itself; `mobile_app_notification_action` fires as usual, now with `duration` for `behavior: duration` buttons. After a timer button the notification disappears on every display that shows it (same `tag`), also sticky and live ones.
- **Blueprint *HA Panel – Mitteilung*:** new section *Tasten und Hervorhebung* – timer buttons for a timer name, own buttons, edge glow, repeated sound.

### Improvements

- **Settings › Live badges:** new row *Voice timers* explains that timers set by voice show up by themselves as a live activity of this display (no automation needed) and links to the wiki.

### Documentation (wiki, 7 languages)

- **Features › Voice timers:** running timers as live activities; the end as a notification with buttons.
- **Notifications:** voice timers and timers from automations (no automation needed; leave out the source display in your own end automation), new fields `behavior: duration`, timer actions, `actions_visible`, `edge_glow`, `sound_repeat`; blueprint section.

## 3.2.6b8

Beta. Works with app 3.3.4 and later. Contains 3.2.6b7.

### Bugfixes

- **Wake words 1 and 2 swapped after a Home Assistant restart** (ESPHome voice): after wake word 1 was briefly set to "No wake word", the app kept the words in a different order than the two selects, and at the next start the integration copied that order onto the selects. Selects that already show a word the app listens to now stay; only empty or wrong selects are filled.

## 3.2.6b7

Beta. Works with app 3.3.4 and later; the Timer Bar Card needs app 3.4.6b9. Contains 3.2.6b6.

### Documentation (wiki, 7 languages)

- **Supported cards:** `custom:timer-bar-card` (HA-Panel#91) with its options and what is not drawn yet (`mushroom`, `modifications`, `header_entity`, `bar_icon` …). The dashboard check takes the options from the app, so findings for this card appear from app 3.4.6b9.

## 3.2.6b6

Beta. Works with app 3.3.4 and later. Contains 3.2.6b5.

### Improvements

- **Voice assistant › Microphone › Microphone volume** as a factor instead of percent: *Default, 2×, 3×, 4×, 5×, 6×, 8×, 10×*. Saved values keep their effect (200 % = 2×); an in-between value such as 250 % stays selectable as 2.5×.
- Entity **Microphone volume** (`number.…_voice_mic_volume`) now takes the factor 1–10 (step 0.25) instead of 100–1000 %. Automations that set it must use the factor (2 instead of 200).

### Documentation (wiki, 7 languages)

- Features › Microphone: volume as a factor.

## 3.2.6b5

Beta. Works with app 3.3.4 and later; *Weather on the glass* needs app 3.4.6b7. Contains 3.2.6b4.

### New features

- **Screensaver › Dashboard page › Weather on the glass** (off by default): the moving glass weather of the photo screensaver lies over the dimmed page, following the screensaver's weather entity (picker appears with the switch) and the time of day. Taps still reach the page.

### Documentation (wiki, 7 languages)

- Screensaver: *Weather on the glass*.

## 3.2.6b4

Beta. Works with app 3.3.4 and later; *First tap switches* needs app 3.4.6b6. Contains 3.2.6b3.

### New features

- **Screensaver › Dashboard page › First tap switches** (#90, off by default): the page stays visible while dimmed, so the first tap on a card acts right away and ends the screensaver at the same time. Clock and photo screensavers keep the first tap as wake-up only.

### Bugfixes

- **App did not come back after an app update** (Int#71): after an update on an X2 the screen stayed on Android settings and, after a power cycle, on Shelly Stargate. The integration now starts the app after every app update, and the watchdog brings HA Panel to the front if it only runs in the background while another app is in front.
- **App did not come back after a power cut** (Int#71): network adb now stays on as long as the app cannot show that it starts by itself after the display boots (some displays, e.g. the X2, block this); otherwise nothing could bring HA Panel back. The adb switch shows this in its attribute `kept_for_restart`.

### Documentation (wiki, 7 languages)

- Screensaver: *First tap switches*. Troubleshooting: app start after updates and power cuts (Int#71).

## 3.2.6b3

Beta. Works with app 3.3.4 and later; *Ambient* needs app 3.4.6b4. Contains 3.2.6b2.

### Bugfixes

- **Dashboard check with stack-in-card** (#86 in the app repo): a `custom:stack-in-card` that sets `mode` no longer makes the whole dashboard check fail with `'list' object has no attribute 'get'` (and its Repairs entry no longer disappears). A value rule given as a plain list is read as the list of allowed values; app 3.4.6b5 also sends the usual format.
- **Notification script blueprint**: Home Assistant no longer rejects the notification script blueprint (`Invalid blueprint: Unknown selector type ui_action`); tap and hold actions now use an object selector.

## 3.2.6b2

Beta. Works with app 3.3.4 and later; *Ambient* needs app 3.4.6b4.

### New features

- **Screensaver › Photos › Source › Ambient** (HP-153): calm scenes from Pixabay – **video loops** (clouds, sea, forest, mountains, aerial views, waterfall, starry sky, space) and/or **still images** on the same topics. **Content** mixed, videos or still images; **Topics** (multiple); **Follow the weather** shows scenes for the current weather and time of day first (needs a weather entity); **Video quality** automatic (720p on weak displays such as Shelly X2, NSPanel, Android 8, otherwise 1080p), 720p, 1080p or still images only. **Animated weather** can also run over videos (without refraction). Needs the Pixabay API key. HA downloads each video once, stores it locally (up to 1.5 GB, oldest removed first) and serves it to the displays; hiding a video works like hiding a photo.
- Video playback on the Shelly X2 has only been tested in the emulator so far, not measured on the device (CPU, heat). If a weak display struggles, choose *Still images only*.

### Documentation (wiki, 7 languages)

- Screensaver: Ambient source.


## 3.2.6b1

Beta. Works with app 3.3.4 and later; *Larger touch area* needs app 3.4.6b3.

### New features

- **Dashboard › Controls › Larger touch area** (HP-157, per display): a tap just next to a small element (chip, badge, button in a tile, navigation bar) counts as a tap on that element instead of the card behind it. *Normal* (default, at least 48 dp), *Large* (at least 64 dp) or *Off*. Copied with „Apply to other displays“ (Appearance).

### Improvements

- **Photos › Preview** (HP-156): the old weather recording is replaced by **View on display**, which opens the screensaver preview with the chosen weather and time of day.
- **Screensaver**: the forecast photo (today/tomorrow) and its switch are gone – weather photos always show the current weather.

### Documentation (wiki, 7 languages)

- Display settings: touch area. Screensaver: preview on the display, no forecast photo. Features: wake word verification follows a wake word change right away from app 3.4.6.


## 3.2.5

Stable release of 3.2.5b1–3.2.5b3. Works with app 3.3.4 and later; the new options need app 3.4.5, app 3.4.5 recommended.

### New features

- **Screensaver › Playback › Content › Radio, playlist, album** (only with *Now playing*): shows the radio station, playlist or album of the playing track at the cover. **Show as** badge (icon and name) or mini cover (picture of the station or playlist – only when it differs from the track cover; albums always as badge), **Position at the cover** (top/bottom, left/center/right) and **On the edge**. With the app a tap opens the station list, the **playing playlist with its tracks** or the album. The playing playlist needs the HOMEii Flow Engine (Music Assistant does not pass it to Home Assistant); without it the settings show a hint and a tap opens the list of all playlists.
- **Screensaver › Playback › Now playing › Position of live badges**: top edge (default), bottom edge or below clock and weather.
- **Live badges › In the screensaver › Single row**: all badges of the screensaver in one row, icons only if they don't fit.
- **Blueprint covers everything**: the script blueprint *HA Panel – Mitteilung, Live-Aktivität oder Karte* gets picture, sound, display as bar or badge, *ends by itself at state* (`end_when`), *text in the live badge* (`badge_text`, [#84](https://github.com/chochb/HA-Panel/pull/84)) and a section *Tap and hold* with entity, card type, card, card size, show card right away, tap action and hold action. Only action buttons still need YAML.

### Improvements

- **Screensaver › Layout › Burn-in protection**: moving clock and info every minute is now an option, off by default (the screensaver no longer jumps). Useful only for OLED displays.
- `notify` action: `card` may be only the card type (e.g. `thermostat`); the notification's `entity_id` is filled in.

### Optimizations

- None in the integration.

### Bug fixes

- None in the integration; the app fixes are listed in its changelog.

### Documentation (wiki, 7 languages)

- [Notifications](https://github.com/chochb/HA-Panel-Integration/wiki/Notifications) restructured: quick start, blueprint fields, one table for what tap and hold open, live badges with `badge_text`, cards, all fields.
- [Features](https://github.com/chochb/HA-Panel-Integration/wiki/Features): **wake word verification** (app 3.4.5, Home Assistant 2026.12, voice over ESPHome, [#85](https://github.com/chochb/HA-Panel/pull/85)) – which wake words HA can verify, that HA only asks again after the next connection when a wake word changes (restart the display), and the known issue that reloading the ESPHome entry resets wake word 2.
- [Cards](https://github.com/chochb/HA-Panel-Integration/wiki/Cards): `custom:stack-in-card` drawn natively ([#86](https://github.com/chochb/HA-Panel/issues/86)).
- [Reporting issues](https://github.com/chochb/HA-Panel-Integration/wiki/Reporting-Issues): memory report for growing memory ([#88](https://github.com/chochb/HA-Panel/issues/88)).
- [Screensaver](https://github.com/chochb/HA-Panel-Integration/wiki/Screensaver): source at the cover, live badge position, single row, burn-in protection.
- Version notes in the wiki point to 3.4.5 / 3.2.5 instead of the betas.

## 3.2.5b3

Beta. Works with app 3.3.4 and later; the mini cover rule needs app 3.4.5b8.

### Improvements

- **Mini cover only for radio and playlist** (Screensaver › Now playing › Content › Radio, playlist, album): the option explains that the mini cover appears only when the picture of the station or playlist differs from the track cover; albums always show the badge. Wiki Screensaver updated in 7 languages.

## 3.2.5b2

Beta. Works with app 3.3.4 and later; the new options need app 3.4.5b7.

### Improvements

- **Screensaver › Playback › Content › Radio, playlist, album** (replaces *Source at the cover*, only with *Now playing*): when on, **Show as** (badge or mini cover with the picture of the station, playlist or album), **Position at the cover** (top/bottom, left/center/right) and **On the edge** (centered on the cover edge) appear below it. With app 3.4.5b7 a tap opens the playing playlist with its tracks or the album directly. The playing playlist needs the HOMEii Flow Engine (Music Assistant does not pass it to HA); without it the settings show a hint and a tap opens the list of all playlists.
- **Wiki**: *Cards* – `custom:stack-in-card` drawn natively (app 3.4.5b4, [#86](https://github.com/chochb/HA-Panel/issues/86)); *Reporting issues* – memory report when memory keeps growing (app 3.4.5b6, [#88](https://github.com/chochb/HA-Panel/issues/88)); *Screensaver* – the new source options.

## 3.2.5b1

Beta. Works with app 3.3.4 and later; the new options need app 3.4.5b1.

### New features

- **Blueprint covers everything**: the script blueprint *HA Panel – Mitteilung, Live-Aktivität oder Karte* gets picture, sound, display as bar or badge, *ends by itself at state* (`end_when`), *text in the live badge* (`badge_text`) and a section *Tap and hold* with entity, card type, card, card size, show card right away, tap action and hold action. Only action buttons still need YAML.
- **Live badges › In the screensaver › Single row**: all badges of the screensaver in one row, icons only if they don't fit.
- **Screensaver › Playback › Now playing**: *Position of live badges* (top edge, bottom edge, below clock and weather) and *Source at the cover* (radio station or playlist, tap opens the media browser; like every live badge it follows *Live badges › Tap in the screensaver*).
- **Screensaver › Layout › Burn-in protection**: moving the content every minute is now an option, off by default.

### Improvements

- `notify` action: `card` may be only the card type (e.g. `thermostat`), the notification's `entity_id` is filled in.
- **Wiki *Notifications* restructured** in all languages: quick start, blueprint fields, one table for what tap and hold open, live badges with `badge_text`, cards, all fields.

## 3.2.4

Stable release of 3.2.4b1–3.2.4b6. Works with app 3.3.4 and later; the new options need app 3.4.4, app 3.4.4 recommended.

### New features

- **Voice paused instead of off**: new setting **Paused** in the *Voice assistant* card, also as mode setting and as switch *Voice paused* (eye icon). The display stops listening for the wake word, plays no sound and shows no glow, but satellite, assistants and ESPHome device stay – resuming starts no new setup. Announcements and timers keep working. *Do not disturb* and *Sleep* use it by default; stored presets are switched once (*Sleep* replaces *Voice assistant off*), own modes stay as they are.
- **Web content per display** (*Dashboard › Web content*, [#67](https://github.com/chochb/HA-Panel-Integration/issues/67), [#69](https://github.com/chochb/HA-Panel-Integration/issues/69)): **iframe cards** off, home network (default: Home Assistant, `/local/…`, LAN addresses) or all addresses; **Show unsupported cards on the web** (off by default) shows `custom:` cards HA Panel cannot draw in the real Home Assistant frontend. The switch is locked with the reason when the display is too weak (from 1.5 GB RAM, Android 8, WebView 100) and always warns that it costs a lot of performance. The iframe mode is copied to other displays, the web-card switch is not (depends on the hardware).
- **Events & to-dos on the screensaver, look and tap**: *Screensaver* › *Events & to-dos* › *Appearance* gets **Look** – *List by day* (default), *Tiles* or *Timeline* – and **On tap** – *Details* (default; pop-up with time, calendar, location and description, to-dos with *Done*), *Card* (calendar or to-do list card as a pop-up) or *Nothing*.
- **Events & to-dos, own values per calendar and to-do list** (*Per calendar / list*): each calendar and to-do list uses the values from *Display time* but can set its own *Show before* (also **All upcoming**, also as general value), *Show after*, *Show until* and *Days ahead* (calendars), *Keep overdue* and *To-dos without date* (to-do lists).

### Improvements

- **Dashboard check and UIX/card_mod** ([HA-Panel#83](https://github.com/chochb/HA-Panel/issues/83)): nested style paths the display takes over – into tile features and the tile/icon shadow parts – are no longer reported as *outside the style standard*. Other nested paths keep the hint, now with the full path. The app names the supported paths itself, older apps keep the previous check.
- **Web cards**: the settings page lists every lock reason (e.g. too little RAM next to an old WebView).

### Documentation (wiki, 7 languages)

- [Modes](https://github.com/chochb/HA-Panel-Integration/wiki/Modes) and [Features](https://github.com/chochb/HA-Panel-Integration/wiki/Features): *Voice paused*.
- [Screensaver](https://github.com/chochb/HA-Panel-Integration/wiki/Screensaver): looks, tap action and values per calendar/list.
- Display settings: web content; web cards follow the app theme, a stopped web view only affects its card.
- Cards: feature styles, UIX Forge cards, picture-elements with SVG images ([#68](https://github.com/chochb/HA-Panel-Integration/issues/68)), new element styles, `vw`/`vh`/`clamp()` units and icon sizes ([#70](https://github.com/chochb/HA-Panel-Integration/issues/70)).

## 3.2.4b6

Works with app 3.3.4 and later; *Voice paused* needs app 3.4.4b6.

### New features

- **Voice paused instead of off**: new setting **Paused** in the *Voice assistant* card, also as mode setting and as switch *Voice paused* (eye icon). The display stops listening for the wake word, plays no sound and shows no glow, but satellite, assistants and ESPHome device stay – resuming starts no new setup. Announcements and timers keep working. *Do not disturb* and *Sleep* use it by default; stored presets are switched once (*Sleep* replaces *Voice assistant off*), own modes stay as they are. Texts in 7 languages, wiki [Modes](https://github.com/chochb/HA-Panel-Integration/wiki/Modes) and [Features](https://github.com/chochb/HA-Panel-Integration/wiki/Features) in 7 languages.

## 3.2.4b5

Works with app 3.3.4 and later; values per calendar or list need app 3.4.4b5.

### New features

- **Events & to-dos on the screensaver, own values per calendar and to-do list**: card *Screensaver* > *Events & to-dos* > **Per calendar / list** – each calendar and to-do list uses the values from *Display time* but can set its own *Show before* (also **All upcoming**, also available as the general value), *Show after*, *Show until* and *Days ahead* (calendars), *Keep overdue* and *To-dos without date* (to-do lists). Example: a "Routines" list with *All upcoming*. Texts in 7 languages, wiki [Screensaver](https://github.com/chochb/HA-Panel-Integration/wiki/Screensaver) in 7 languages.

## 3.2.4b4

Works with app 3.3.4 and later; the supported nested styles need app 3.4.4b4.

### Improvements

- **Dashboard check and UIX/card_mod** (HA-Panel#83): nested style paths the display takes over – into tile features (`hui-card-features $` › `hui-card-feature $` › feature `$`, with `ha-control-button $`/`ha-control-select $`) and the tile/icon shadow parts (`ha-tile-info$`, `ha-tile-icon$` …) – are no longer reported as *outside the style standard*. Other nested paths keep the hint, now with the full path. The app names the supported paths itself (style standard), older apps keep the previous check.
- **Wiki**: Cards explains feature styles and UIX Forge cards (7 languages).
## 3.2.4b3

Works with app 3.3.4 and later; web content needs app 3.4.4b2, SVG and the new picture-elements styles need app 3.4.4b3.

### Improvements

- **Web cards:** the settings page lists every lock reason (e.g. too little RAM next to an old WebView).

### Documentation

- **Supported cards (wiki):** picture-elements lists SVG images (Int#68) and the new element styles, `vw`/`vh`/`clamp()` units and icon sizes (Int#70).

## 3.2.4b2

Works with app 3.3.4 and later; web content needs app 3.4.4b2.

### New features

- **Web content per display** (*Dashboard › Web content*, Int#67/#69): **iframe cards** off, home network (default: Home Assistant, `/local/…`, LAN addresses) or all addresses; **Show unsupported cards on the web** (off by default) shows `custom:` cards HA Panel cannot draw in the real Home Assistant frontend. The switch is locked with the reason when the display is too weak (from 1.5 GB RAM, Android 8, WebView 100) and always shows a warning that it costs a lot of performance. iframe mode is copied to other displays, the web-card switch is not (depends on the hardware).
- **Wiki**: display settings explain web content (7 languages).

## 3.2.4b1

Works with app 3.3.4 and later; the new options need app 3.4.4b1.

### New features

- **Events & to-dos on the screensaver, look and tap**: card *Screensaver* › *Events & to-dos* › *Appearance* gets **Look** – *List by day* (default; day heading, time on the left, calendar colour as a bar), *Tiles* (one tile per entry with a coloured edge) or *Timeline* (line with dots and a *now* marker) – and **On tap** – *Details* (default; pop-up with time, calendar, location and description, to-dos with *Done*), *Card* (calendar or to-do list card as a pop-up) or *Nothing*. Texts in 7 languages, wiki [Screensaver](https://github.com/chochb/HA-Panel-Integration/wiki/Screensaver) in 7 languages.

## 3.2.3

Stable release of 3.2.3b1–3.2.3b3, includes hotfix 3.2.2.1. Works with app 3.3.4 and later; events & to-dos on the screensaver need app 3.4.3, app 3.4.3 recommended.

### New features

- **Events & to-dos on the screensaver**: new screensaver content *Events & to-dos* (card *Screensaver*). Pick up to 8 calendars and 8 to-do lists; entries show from *Show before* their start or due time until *Show after* their end (*Show until*: end or start). A line like `[show -1d +2h]` or `[show always]` in an entry's description overrides the times. Overdue to-dos stay, to-dos without a date are hidden by default, at most 1–10 entries, position and size like the other contents. Wiki: [Screensaver](https://github.com/chochb/HA-Panel-Integration/wiki/Screensaver).

### Improvements

- **HA Panel restarts itself after being stopped from outside**: on a Shelly Wall Display XL, Shelly Stargate stopped HA Panel after an update from the Shelly cloud, and Android did not start it again – the display stayed on Stargate. If a display now stays disconnected and the app is no longer running, the integration starts it again via network adb (after 2, 7 and 22 minutes) and shows the repair *HA Panel restarted*. If adb is not reachable, the repair *HA Panel is not running* explains what to do. A running app (for example during a Wi-Fi dropout) is never touched.
- **Wiki** (7 languages): *Troubleshooting* – display shows Stargate instead of HA Panel; *Features* – custom wake word folder hint and troubleshooting for the ESPHome connection; version notes now name the stable releases.

### Bug fixes

- **App update without USB debugging permission** ([#65](https://github.com/chochb/HA-Panel-Integration/issues/65)): when a display has forgotten the “Allow USB debugging?” permission (e.g. after a firmware update), the update now says so and what to do, instead of failing with “Invalid JSON”.
- **Voice via ESPHome: dead satellite after the next app restart** (as hotfix 3.2.2.1): HA Panel renames the ESPHome entities only while the ESPHome entry is unloaded, so an app restart no longer leaves an old copy of the voice satellite behind. If you are affected, restart Home Assistant once.
- **“Set up voice assistant” dialog stuck at “Checking for updates”** (as hotfix 3.2.2.1): the display's *App* update entity is briefly unavailable after an installation, so the dialog continues.

## 3.2.3b3

Beta, contains 3.2.3b2. Use with app 3.4.3b2.

### Improvements

- **HA Panel restarts itself after being stopped from outside**: on a Shelly Wall Display XL, Shelly Stargate stopped HA Panel after an update from the Shelly cloud, and Android did not start it again – the display stayed on Stargate. If a display now stays disconnected and the app is no longer running, the integration starts it again via network adb (after 2, 7 and 22 minutes) and shows the repair *HA Panel restarted*. If adb is not reachable, the repair *HA Panel is not running* explains what to do. A running app (for example during a Wi-Fi dropout) is never touched.
- **Wiki** (7 languages): *Troubleshooting* – display shows Stargate instead of HA Panel.

## 3.2.3b2

Beta, contains 3.2.3b1. Use with app 3.4.3b1. Same fix as hotfix 3.2.2.1.

### Bug fixes

- **Voice via ESPHome: dead satellite after the next app restart**: after the move to ESPHome, the next app restart (for example an app update) could leave an old copy of the voice satellite behind (log: “…-assist_satellite already exists - ignoring”). The display heard the wake word, but Home Assistant started nothing and announcements did not arrive until Home Assistant was restarted. HA Panel now renames the ESPHome entities only while the ESPHome entry is unloaded. If you are affected, restart Home Assistant once.
- **“Set up voice assistant” dialog stuck at “Checking for updates”**: Home Assistant's dialog installs a pending app update by itself and then waits for the device to restart. The display's *App* update entity is now briefly unavailable after an installation, so the dialog continues.

### Improvements

- **Wiki** (7 languages): *Features* – custom wake word folder hint and troubleshooting for the ESPHome connection.

## 3.2.3b1

Use with app 3.4.3b1. Builds on 3.2.2 and contains the screensaver content of 3.2.2b5 (not part of 3.2.2).

### New features

- **Events & to-dos on the screensaver**: new screensaver content *Events & to-dos* (card *Screensaver*). Pick up to 8 calendars and 8 to-do lists; entries show from *Show before* their start or due time until *Show after* their end (*Show until*: end or start). A line like `[show -1d +2h]` or `[show always]` in an entry's description overrides the times. Overdue to-dos stay, to-dos without a date are hidden by default, at most 1–10 entries, position and size like the other contents. Wiki: [Screensaver](https://github.com/chochb/HA-Panel-Integration/wiki/Screensaver).

### Bug fixes

- **App update without USB debugging permission** ([#65](https://github.com/chochb/HA-Panel-Integration/issues/65)): when a display has forgotten the “Allow USB debugging?” permission (e.g. after a firmware update), the update now says so and what to do, instead of failing with “Invalid JSON”.

## 3.2.2.1

Hotfix for 3.2.2. Works with app 3.3.4 and later (voice via ESPHome: app 3.4.2).

### Bug fixes

- **Voice via ESPHome: dead satellite after the next app restart**: after the move to ESPHome, the next app restart (for example an app update) could leave an old copy of the voice satellite behind (log: “…-assist_satellite already exists - ignoring”). The display heard the wake word, but Home Assistant started nothing and announcements did not arrive until Home Assistant was restarted. HA Panel now renames the ESPHome entities only while the ESPHome entry is unloaded. If you are affected, restart Home Assistant once.
- **“Set up voice assistant” dialog stuck at “Checking for updates”**: Home Assistant's dialog installs a pending app update by itself and then waits for the device to restart. The display's *App* update entity is now briefly unavailable after an installation, so the dialog continues.

## 3.2.2

Stable release of 3.2.2b1–3.2.2b3. Works with app 3.3.4 and later; the voice assistant via ESPHome needs app 3.4.2 (older apps keep the voice path of the integration), app 3.4.2 recommended.

### New features

- **Voice assistant via ESPHome**: with the voice assistant on, the display (app 3.4.2) is also an ESPHome voice satellite – the same ESPHome device the Bluetooth proxy already uses, linked to the HA Panel device by its MAC. Once Home Assistant has added it under *ESPHome*, voice runs the standard ESPHome way, like on Voice PE: satellite, *Wake word* 1/2, *Assistant* 1/2, *Finished speaking detection* and timer list sit on the ESPHome device, and custom wake words come from `/config/custom_wake_words/`. HA Panel switches over by itself: its own satellite and assistant entities are removed and their entity IDs move to the ESPHome entities (automations keep working), assistants and wake words set in HA Panel are taken over, the other ESPHome entities get the HA Panel entity ID prefix, the area goes to the ESPHome device if it has none, and a custom wake word from `/config/www` is copied to `/config/custom_wake_words/` (a repair asks for one restart). Sound, display hint and microphone stay in the *Voice assistant* card, which links to the ESPHome device. To go back, disable the ESPHome entry: HA Panel takes its entities back under the old entity IDs (do this before installing an older integration).
- **Bluetooth proxy switch on the ESPHome device**: the ESPHome device has a *Bluetooth proxy* switch and Home Assistant's *Set up* card; switching it there is taken over as the display's setting. Its ESPHome name stays as it was when first switched on, so a later area change does not break the ESPHome entry. *Configure* in its device info – and in the HA Panel device's – opens the HA Panel sidebar with this display.

### Improvements

- **Pop-ups close by themselves**: *Dashboard › Pop-ups › Close automatically* now defaults to 60 s (was 0 = never); 0 keeps pop-ups open. Needs app 3.4.2 (older apps keep their previous default).
- **Wiki** (7 languages): *Features* explains voice via ESPHome and the Bluetooth proxy switch; version notes now name the stable releases.

### Bug fixes

- **Diagnostics showed the display name**: since 3.2.2b1 the stored ESPHome name of a display (made from its name) was part of the diagnostics download. It is now left out like the display name itself.
- **Voice via ESPHome kept new entity IDs** (fixed during the beta): when the switch happened during a Home Assistant start, the ESPHome entities could keep names like `…_assist_satellit`; the old entity IDs are now taken from Home Assistant's record of removed entities.
- **Voice via ESPHome dropped the second wake word** (fixed during the beta): ESPHome's default selection no longer overrides the wake words set in HA Panel while switching over.

## 3.2.2b3

Use with app 3.4.2b4.

### Improvements

- **Pop-ups close by themselves**: *Dashboard › Pop-ups › Close automatically* now defaults to 60 s (was 0 = never); 0 keeps pop-ups open. Needs app 3.4.2b4 (older apps keep their previous default).

### Bugfixes

- **Voice via ESPHome dropped the second wake word**: when the ESPHome entry was added, ESPHome sent its default selection (*No wake word* for wake word 2) to the display before HA Panel could set its own. HA Panel then kept that and the second wake word was lost. The wake words set in HA Panel now win while switching over; afterwards the selection follows what the display hears, as before.
- **Voice via ESPHome: uneven entity IDs**: ESPHome builds the IDs of its other entities (wake words, finished speaking detection, Bluetooth proxy, timer list) from the device name and area, so they came out without the room or with the room twice. They now get the same prefix as the HA Panel entities when switching over (IDs that are already taken are left alone).

## 3.2.2b2

### Bugfixes

- **Voice via ESPHome kept new entity IDs**: when the switch to ESPHome happened during a Home Assistant start, HA Panel removed its own satellite and assistant entities before it could note their entity IDs, so the ESPHome entities kept names like `…_assist_satellit` and `…_assistant_3`. The old entity IDs are now taken from Home Assistant's record of removed entities, and displays already switched by 3.2.2b1 get their old entity IDs on the next start.

## 3.2.2b1

Needs app 3.4.2b3 for the new voice path; older apps keep working as before.

### New features

- **Voice assistant via ESPHome**: with the voice assistant on, the display (app 3.4.2b3) is also an ESPHome voice satellite – the same ESPHome device the Bluetooth proxy already uses, linked to the HA Panel device by its MAC. Once Home Assistant has added it under *ESPHome*, voice runs the standard ESPHome way, like on Voice PE: satellite, *Wake word* 1/2, *Assistant* 1/2, *Finished speaking detection* and timer list sit on the ESPHome device, and custom wake words come from `/config/custom_wake_words/`. HA Panel switches over by itself: its own satellite and assistant entities are removed and their entity IDs move to the ESPHome entities (automations keep working), assistants and wake words are taken over, the area goes to the ESPHome device if it has none, and a custom wake word from `/config/www` is copied to `/config/custom_wake_words/` (a repair asks for one restart). Sound, display hint and microphone stay in the *Voice assistant* card, which links to the ESPHome device. To go back, disable the ESPHome entry: HA Panel takes its entities back under the old entity IDs (do this before installing an older integration).
- **Bluetooth proxy switch on the ESPHome device**: the ESPHome device has a *Bluetooth proxy* switch and Home Assistant's *Set up* card; switching it there is taken over as the display's setting. Its ESPHome name stays as it was when first switched on, so a later area change does not break the ESPHome entry. *Configure* in its device info – and now also in the HA Panel device's – opens the HA Panel sidebar with this display.

## 3.2.1

Stable release of 3.2.1b1. Works with app 3.3.4 and later (any app version for the new microphone settings); app 3.4.1 recommended.

### New features

- **Voice assistant – microphone** (Int#64): if many commands end in “No text recognized”, the new *Microphone* tile under *Voice assistant* lets Home Assistant process the display's audio before speech-to-text, like ESPHome voice satellites: *Auto gain* (0–31 dB), *Noise suppression* (off to maximum) and *Microphone volume* (100–1000 %). Off by default, applies to both wake words, also available as entities of the display.

### Improvements

- **Wiki** (7 languages): *Features* explains the microphone settings and recommends raising the microphone volume first (confirmed in Int#64).

## 3.2.1b1

Beta, based on 3.2.0. Works with app 3.3.4 and later (any app version for the new microphone settings).

- **Voice assistant – microphone** (Int#64): if many commands end in “No text recognized”, the new *Microphone* tile under *Voice assistant* lets Home Assistant process the display's audio before speech-to-text, like ESPHome voice satellites: *Auto gain* (0–31 dB), *Noise suppression* (off to maximum) and *Microphone volume* (100–1000 %). Off by default, applies to both wake words, also available as entities of the display.
- **Wiki** (7 languages): *Features* explains the microphone settings.

## 3.2.0

Stable release of 3.2.0b1–3.2.0b3. Works with app 3.3.4 and later; voice timers, button LEDs and the new diagnostic sensors need app 3.4 – older apps ignore them.

### New features

- **Voice timers**: the display registers as a timer device, so “Set a timer for 10 minutes” works with its voice assistant; start, pause, add time, cancel and end go to the display, running timers are sent again after a reconnect.
- **Button LEDs** (Wall Display XL): new switches *Button 1 LED* … *Button 4 LED*.
- **Blueprints**: *HA Panel – Türklingel auf den Displays* (doorbell with camera pop-up, “Öffnen” runs a script, an answer closes it on all displays) and *HA Panel – Frage an die Displays* (question with up to three answers, each runs a script, the first answer closes it everywhere). Installed automatically next to the notification blueprint.
- **ESP displays (experimental, not yet tested on real hardware)**: ESP32 touch displays with the HA Panel ESPHome firmware ([HA-Panel-ESP](https://github.com/chochb/HA-Panel-ESP), first board Guition ESP32-S3-4848S040) are found automatically. On the HA Panel page, *ESP displays* lets you pick an existing dashboard and view; the integration turns its cards into tiles and sends them to the display at runtime, so dashboard changes show up without rebuilding the firmware. *Adjust tiles* changes width and name or hides a tile on the ESP display only; *Not transferred* lists cards the display can't show, with the reason. The ESPHome entry needs *Allow the device to perform Home Assistant actions*. Testers with this board are welcome.

### Improvements

- **Screensaver – order of info entities** (Int#63): ↑/↓ next to each info entity changes the order in which the screensaver shows them; the same buttons are there for photo entities and media players.
- **adb with a time limit**: adb switched on by hand (or from outside) closes again after *adb closes after* (number entity, default 60 minutes, 0 = stays on). Installs and updates are not affected; displays with their own adb port (another app such as Glassworks controls it) have no limit. The adb switch shows the time in the attribute *off_at*.
- **Diagnostics**: sensors *Storage free* (GB, total as attribute) and *CPU temperature* (thermal status as attribute).
- **Wiki** (7 languages): new page *ESP displays*; voice timers, button LEDs, blueprints, screensaver order; *Features* notes that the X2 has one relay (Int#60).

### Bug fixes

- **hassfest**: `intent` added to the dependencies in the manifest (needed by the voice timers).

## 3.2.0b3

Beta, contains 3.2.0b2. Works with app 3.3.4 and later.

- **Screensaver – order of info entities** (Int#63): ↑/↓ next to each info entity changes the order in which the screensaver shows them. The same buttons are there for photo entities and media players.
- **Wiki** (7 languages): *Screensaver* mentions the new buttons; *Features* notes that the X2 has one relay (Int#60, app 3.4b2 shows only relay 1).

## 3.2.0b2

Beta, contains 3.2.0b1. Works with app 3.3.4 and later. ESP displays need the HA Panel ESPHome firmware (repository HA-Panel-ESP, first version 0.1.0b1).

- **ESP displays (experimental)**: ESP32 touch displays with the HA Panel ESPHome firmware (first board: Guition ESP32-S3-4848S040) are found automatically. On the HA Panel page, *ESP displays* lets you pick an existing dashboard and view. The integration turns its cards into tiles and sends them to the display at runtime, so changes to the dashboard show up without rebuilding the firmware. *Adjust tiles* changes width and name or hides a tile on the ESP display only; *Not transferred* lists cards the display can't show, with the reason. After a restart of the display the layout is sent again. The ESPHome entry needs *Allow the device to perform Home Assistant actions*.
- **Wiki** (7 languages): new page *ESP displays*.
- **hassfest**: `intent` added to the dependencies in the manifest (needed by the voice timers of 3.2.0b1).

## 3.2.0b1

Beta. Works with app 3.3.4 and later; voice timers, button LEDs and the new diagnostic sensors need app 3.4b1 – older apps ignore them.

- **Voice timers**: the display registers as a timer device, so “Set a timer for 10 minutes” works with its voice assistant; start, pause, add time, cancel and end go to the display, running timers again after a reconnect.
- **Button LEDs** (Wall Display XL): new switches *Button 1 LED* … *Button 4 LED*.
- **Blueprints**: *HA Panel – Türklingel auf den Displays* (doorbell with camera pop-up, “Öffnen” runs a script, an answer closes it on all displays) and *HA Panel – Frage an die Displays* (question with up to three answers, each runs a script, first answer closes it everywhere). Installed automatically next to the notification blueprint.
- **adb with a time limit**: adb switched on by hand (or from outside) closes again after *adb closes after* (number entity, default 60 minutes, 0 = stays on). Installs and updates are not affected. Displays with their own adb port (another app such as Glassworks controls it) have no limit. The adb switch shows the time in the attribute *off_at*.
- **Diagnostics**: sensors *Storage free* (GB, total as attribute) and *CPU temperature* (thermal status as attribute).

## 3.1.8

Stable release of 3.1.8b1–3.1.8b3. Works with app 3.3.4 and later; streamed answers and the custom wake word need app 3.3.9 – older apps keep the previous behaviour.

### New features

- **Voice assistant – custom wake word per display** (Int#59): under *Voice assistant › Custom wake word* enter the address of a microWakeWord v2 manifest (.json + .tflite, the same format as ESPHome), e.g. `/local/wakewords/hey_aether.json`. The display downloads and checks the model and reports its name; it can then be chosen as wake word 1 or 2 (also in Home Assistant's voice settings). If it does not load, the display falls back to the built-in word and a repair shows the reason.
- **adb port per display** (*System › Remote maintenance › adb port*, default 5555): for apps that block 5555 and offer network adb on another port, e.g. Glassworks (5556). Installation, updates, restart and the adb switch use it; the setup wizard asks for it.

### Improvements

- **Voice assistant – streamed answers** (Int#62): with an LLM agent and a streaming TTS engine the display gets the audio address as soon as the first sentence is ready and starts speaking about 1–1.5 s earlier. Partial text updates are no longer forwarded to the display.
- **Wiki** (7 languages): custom wake word, streamed answers and the adb port.

### Bug fixes

- **hassfest**: repair text of the custom wake word without an HTML-like placeholder.

## 3.1.8b3

Beta. Works with app 3.3.4 and later.

- **adb port per display**: under *System › Remote maintenance › adb port* (default 5555). Needed when another app blocks 5555 and offers network adb on a different port, e.g. Glassworks (5556, switch on under *Security* on its manage page). Installation, updates, restart and the adb switch use the port; installing keeps it after reboots. The setup wizard asks for it in the adb step.

## 3.1.8b2

Beta. Works with app 3.3.4 and later; the custom wake word needs app 3.3.9b3 – older apps keep listening for the built-in word.

- **Voice assistant**: custom wake word per display (Int#59). Under *Voice assistant › Custom wake word* enter the address of a microWakeWord v2 manifest (.json with the .tflite model next to it, the same format as ESPHome), e.g. `/local/wakewords/hey_aether.json`. The display downloads and checks the model and reports its name; it can then be chosen as wake word 1 or 2 (also in Home Assistant's voice settings and the *Wake word* entities). If the model does not load, the display falls back to the built-in word and a repair shows the reason.

## 3.1.8b1

Beta. Works with app 3.3.4 and later; fast voice answers need app 3.3.9b2 – older apps play the answer at the end as before.

- **Voice assistant**: streamed answers start right away (Int#62). If the assistant streams its answer (LLM conversation agent with a streaming TTS engine), the TTS address known at the start of the run is sent to the display as soon as Home Assistant signals that audio is ready (usually after the first sentence); the later address is skipped. Partial text updates are no longer forwarded to the display.

## 3.1.7

Stable release of 3.1.7b1–3.1.7b6. Works with app 3.3.4 and later; the screensaver preview and the new “Now playing” settings need app 3.3.8 – older apps ignore them.

### New features

- **Screensaver preview** (*Screensaver › Preview › View screensaver*): the display builds the screensaver invisibly with its own settings and sends an image; content, photo source, weather, time of day and “Now playing” can be switched just for the preview, nothing is saved. Works while the screensaver is running, too.
- **Photo preview** (*Photos › Preview*): per display and with its settings, the photos the screensaver picks from, each with its tags coloured by reason (weather, time of day, season, region, subject), plus the weather animation for the chosen weather; unsuitable Pixabay photos can be sorted out right there. The display does not need to be running.
- **“Now playing” only for certain apps** (*Media › Only for apps*): the view and turning the screensaver on by itself only react while one of the chosen apps runs on the player (e.g. Apple TV: Music, Spotify); the list is taken from the players' apps and sources. Off = any playback.
- **Cover gradient over the photo** (*Media › Appearance › Cover gradient*, only with the *Screensaver photo* background): lays the colour gradient from the cover over the photo, 0–100 %, default 0 (off).

### Improvements

- **“Now playing” wording**: the screensaver shows any playing media player (music, TV, podcasts, video), so the labels say *Now playing* / *Tap on media* instead of *music* (German *Wiedergabe läuft* / *Tippen auf Wiedergabe*). Settings keys are unchanged.
- **Wiki** (7 languages): Screensaver describes the screensaver and photo previews, *Only for apps*, the cover gradient, tapping cover/title to open the player and the smooth cover change; Notifications uses the new wording. Cards and M3 Cards list the new M3 Cards 2.20 options and cards (dynamic tariff, plant, `energy_untracked`, `add_entities`; 67 M3 cards).

### Optimizations

- **Testing moved into the preview**: the *Test weather* / *Test time of day* buttons on the display are gone – weather and time of day are tried out in the preview instead, per display and without touching the running screensaver.

## 3.1.7b6

Beta. Works with app 3.3.8b5.

- **Wiki – M3 Cards 2.20 (HA-Panel#74)**: new native cards `custom:m3-dynamic-tariff-card` and `custom:m3-plant-card`, power list option `energy_untracked`, room card `categories[].add_entities`; M3 Cards page now lists 67 cards. 7 languages.

## 3.1.7b5

Beta. Works with app 3.3.8b4 (no app change).

- **“Now playing” instead of “music”**: the screensaver shows any playing media player (music, TV, podcasts, video), so the German labels now say *Wiedergabe läuft* and *Tippen auf Wiedergabe* instead of *Musik läuft* / *Tippen auf Musik*; the other languages say *media*/*playback* instead of *music* (e.g. *Tap on media*). Settings keys are unchanged, existing settings stay. Wiki (Screensaver, Notifications) updated in 7 languages.

## 3.1.7b4

Beta. Needs app 3.3.8b4 for the new behaviour.

- **Now playing – cover gradient over the photo**: with the *Screensaver photo* background, *Cover gradient* (0–100 %, 0 = off) also lays the colour gradient from the cover over the photo (Media › Appearance).
- **Wiki**: Screensaver page describes the gradient, tapping cover/title to open the player and the smooth cover change (app 3.3.8b4).

## 3.1.7b3

Beta. Needs app 3.3.8b3.

- **Screensaver preview while the screensaver runs**: the preview text explains that the display builds the preview invisibly next to a running screensaver, so the choices apply then too (app 3.3.8b3). Wiki updated in 7 languages.

## 3.1.7b2

Needs app 3.3.8b2 for the new option (older apps ignore it).

### Function improvements

- **“Now playing” only for certain apps** (Media › Appearance, *Only for apps*): the view appears only while one of the chosen apps runs on the player – e.g. Apple Music or Spotify on an Apple TV, not YouTube. The choice lists the apps and sources the players report (`app_name`, `source`, `source_list`); off = any playback, as before.

## 3.1.7b1

Beta. The screensaver preview needs app 3.3.8b1.

- **Screensaver › Preview › View screensaver**: the display builds the screensaver invisibly with its own settings and sends an image; content, photo source, weather and time of day can be switched just for the preview, nothing is saved.
- **Photos › Preview**: per display and with its settings, the photos the screensaver picks from, each with its tags coloured by reason (weather, time of day, season, region, subject), plus the weather animation for the chosen weather.
- **Removed**: *Test weather* / *Test time of day* buttons on the display – testing now happens in the preview.

## 3.1.6

Stable release of 3.1.6b1–3.1.6b5. Works with app 3.3.4 and later; the new “Now playing” settings need app 3.3.7 – older apps ignore them.

### New features

- **“Now playing” background** (Media › Appearance): *Cover colour* (calm gradient from the cover, default) or *Screensaver photo* – the screensaver's photo and weather animation behind glass, with *Darken glass* 0–90 %. With *Cover colour*, *Without cover: screensaver photo* uses the photo whenever the playback has no cover.
- **“Now playing” clock and weather position**: *Clock position* and *Weather position* place each of them top or bottom, left, centre or right; the same position stacks them.

### Improvements

- **Switch input explained** ([#60](https://github.com/chochb/HA-Panel-Integration/issues/60)): the help for *Input 1* under Functions and the wiki say that the input is reported as the sensor *Input 1* plus the event *Input 1 press* and does not switch a relay by itself – assign it under *Gestures and buttons*.
- **Wiki**: *Cards* describes the Spook action buttons tile feature ([HA-Panel#73](https://github.com/chochb/HA-Panel/issues/73)); *Screensaver* describes the new “Now playing” settings in 7 languages.

### Bug fixes

- **Settings page background**: the HA Panel settings page no longer shows the theme's dashboard background (`lovelace-background`, e.g. a wallpaper); it uses the normal page background like the other HA settings pages.

## 3.1.6b5

Needs app 3.3.7b5 for the new options (older apps ignore them).

### Function improvements

- **Screensaver “Now playing” clock and weather**: *Clock position* and *Weather position* (Media › Appearance) place each of them top or bottom, left, centre or right; the same position stacks them. In German with 24 h the time reads “11:15 Uhr”.
- **“Now playing” without cover**: with *Cover colour*, the new switch *Without cover: screensaver photo* shows the screensaver's photo and weather animation behind glass (with *Darken glass*) when the playback has no cover.

## 3.1.6b4

### Documentation

- **Spook action buttons** (HA-Panel#73): wiki *Supported cards* describes the tile feature `custom:spook-action-buttons-feature`, drawn natively from app 3.3.7b3.

## 3.1.6b3

### Bugfixes

- **Settings page background**: the HA Panel settings page no longer shows the theme's dashboard background (`lovelace-background`, e.g. a wallpaper). It uses the normal page background like the other HA settings pages.

## 3.1.6b2

Needs app 3.3.7b2 for the new options (older apps ignore them).

### Function improvements

- **Screensaver “Now playing” background**: *Cover colour* (calm gradient from the cover, default) or *Screensaver photo* – the screensaver's photo and weather animation behind glass, with *Darken glass* 0–90 % (Media › Appearance).

## 3.1.6b1

### Function improvements

- **Switch input explained**: the help for *Input 1* under Functions and the wiki (Display settings › Gestures and buttons) now say that the input is reported as the sensor *Input 1* plus the event *Input 1 press* and does not switch a relay by itself – assign it under *Gestures and buttons* (e.g. *Toggle entity* with relay 1). Refs #60.


## 3.1.5

Stable release of 3.1.5b1–3.1.5rc6. Works with app 3.3.4 and later; the new screensaver, pop-up and back-button features need app 3.3.6 – older apps ignore the new settings.

### New features

- **Copy settings to other displays, per section**: every card, tile and sub-page has a copy button; the window shows what is copied first (settings changed in this session preselected, the rest of the section selectable), then the target displays. A check per target never breaks waking or dashboard views and hints at room and model differences; undo for 10 minutes. Dashboard and appearance, presence, battery, day/night and all screensaver and badge settings are copyable. After a manual change HA Panel offers to apply it to displays with the same value (target displays as pills, can be turned off).
- **Modes per display**: modes can differ per display (only differences are stored) and are copied per mode; the mode picker sits in the page title.
- **Screensaver clocks** (HP-152): flip, wall, word, M3, Clock-Weather, big bold and stacked besides digital and analog, plus font and colour.
- **Screensaver “Now playing”** (HP-149): large cover, title, progress and buttons while a chosen media player plays; with several players *Triggered by* picks which ones show it; optionally turns on by itself when playback starts.
- **Pop-ups in one look, set per display** (HP-151): *Dashboard › Pop-ups* – position, size, corners, blur, dimming, opacity, colour from the card, close on tap outside or automatically; per card via `hapanel_popup:`.
- **Back button on subviews** (HP-150): switch per display, and per subview in *Subviews › Choose …* (automatic dashboards too, line for dashboards shown for now).
- **Voice satellite setup right away** (HP-148): turning on the voice assistant opens Home Assistant's own setup for voice satellites; later via *Set up …* in the voice card.
- **Photos by season and region** (HP-144): Pixabay weather and theme photos follow the season and the climate zone of the HA location, with fallback to the plain search; switch *Season and region* per display.
- **Tap on music and weather in the screensaver**: card as pop-up, page or more info (screensaver card).

### Improvements

- **Reset once in the page title** with a choice of cards, instead of a menu per card; the thermostat uses the copy window too (schedule, presets, default, hysteresis – never relay, sensor or correction).
- **Clock › Date off hides every date**, also the date in the clock; *Media › Arrangement* is hidden while “Now playing” covers all players.
- **Card style Standard/M3 removed**: more-info always shows Home Assistant's content, badges follow the theme; the select entity *Card style* disappears.
- **Wiki**: *Cards* lists power-flow-card-plus; *Screensaver*, *Display settings*, *Features* and *Notifications* describe the new settings in 7 languages.

### Optimizations

- **Repairs ready for Home Assistant 2027.12** (HP-142): repair flows keep their issue id themselves instead of setting the deprecated `RepairsFlow.issue_id`.

### Bug fixes

- **No browser error after reloading the integration**: the HA Panel page no longer registers itself twice (*the name "hapanel-panel" has already been used*).
- **Screensaver card menu copies the whole screensaver again** (photos, infos, layout were left out since 3.1.0).

## 3.1.5rc6

- **Now playing: choose the trigger players** (needs app 3.3.6rc4): with several media players on the screensaver, Media › Appearance lists them with a switch each; only the ticked ones show *Now playing* and start the screensaver automatically (all ticked = all, as before). Copyable with the screensaver settings.
- **Media › Arrangement hidden while *Now playing* covers all players**: the view fills the screen, a position would have no effect. Title/artist/album/app and *Show cover* now also apply to *Now playing* (app 3.3.6rc4).
- **Clock › Date off hides every date**: the *Date in the clock* rows are hidden and the app (3.3.6rc4) also drops the date in the clock face and of the M3 and stacked clocks.

## 3.1.5rc5

- **Weather and theme photos by season and region** (HP-144, no app update needed): Pixabay photos now follow the current season and the climate zone of the HA location (latitude; seasons mirrored in the southern hemisphere, none in the tropics). The search asks for the season first and falls back to the plain search; photos tagged with another season (snow in summer, blossoms in autumn) or a foreign climate (palm trees, desert in Central Europe) are left out. Snow stays allowed while it snows. Switch *Season and region* per display (on by default), copyable with the screensaver settings. Wiki *Screensaver*.

## 3.1.5rc4

- **New screensaver clocks** (needs app 3.3.6rc2, HP-152): Clock › Style now offers flip clock, wall clock, word clock, M3 clock, Clock-Weather, big bold with a gradient from the photo and minimal stacked besides digital and analog; Appearance adds font and colour. Copyable with the screensaver settings. Wiki *Screensaver*.

## 3.1.5rc3

- **Pop-ups in one look, set per display** (needs app 3.3.6b9, HP-151): new section *Dashboard › Pop-ups* for cards HA Panel shows as pop-up (tap in the screensaver, card of a notification): position centred or sheet from the bottom, width/height, corners, background blur (Android 12+), dimming, opacity, colour from the card (card or entity colour, lights in their light colour), the theme or fixed, close on tap outside, close automatically. Per card via `hapanel_popup:` in the card YAML. Copyable with the dashboard settings.
- **Card style Standard/M3 removed**: more-info always shows Home Assistant's content and badges follow the theme; what a card sets itself (e.g. `detail_mode: sheet` of M3 Cards) still applies. The select entity *Card style* disappears. Wiki *Display settings*.

## 3.1.5rc2

- **Screensaver “Now playing”** (needs app 3.3.6b9, HP-149): Media › Appearance › *“Now playing” view* shows a large cover, the cover as soft background, title, artist, progress and previous/play/next buttons while a chosen media player plays; clock and weather stay small at the top. *Turn on automatically when playback starts* (default off) starts the screensaver when playback begins and the display is on and untouched for 10 s. Copyable with the screensaver settings. Wiki *Screensaver*.

## 3.1.5rc1

- **Voice satellite setup right away** (HP-148): turning on the voice assistant of a display opens Home Assistant's own setup for voice satellites (test the wake word, choose assistant and voice), like *Set up voice assistant* on the device page. Later via *Set up …* in the voice card. Wiki *Features*.

## 3.1.5b9

- **Back button on subviews can be turned off** (needs app 3.3.6b6, HP-150): new switch *Back button on subviews* per display (Dashboard and appearance › Display, default on). Without a title bar, subviews and dashboards shown for now get a round back button top left; turn it off if your dashboard has its own back buttons. Going back by gesture or key still works. **Per subview**: the switch is the default; *Subviews › Choose …* lists the subviews of the display's dashboard (automatic dashboards too) with a tick per page, *All on/off* and a line for dashboards shown for now. Only differences are stored, new subviews follow the default. Greyed out while the title bar is on. Wiki *Display settings*.

## 3.1.5b8

- **No browser error after reloading the integration**: the HA Panel page in the sidebar no longer tries to register itself a second time when the integration was reloaded while a browser tab stayed open. Home Assistant logged this as *the name "hapanel-panel" has already been used*.
- **Repairs ready for Home Assistant 2027.12**: repair flows keep their issue id themselves instead of setting `RepairsFlow.issue_id` (deprecated since HA 2026.12).
- **Wiki**: *Cards* lists power-flow-card-plus (native since app 3.3.5b6, [#67](https://github.com/chochb/HA-Panel/issues/67)).

## 3.1.5b1

- **Tap on music and weather opens any card** (needs app 3.3.6b1): card *Live badges* › *Tap on music* and new *Tap on weather* – **Card as pop-up**, **Open page** or **More info**. For the card you pick from the cards of the display's dashboard that show a media player or weather entity, plus `media-control` / `weather-forecast`; the pop-up takes the settings of the first card of this type in the dashboard and shows the tapped entity. Music stays HOMEii Music Flow by default, weather stays more info. Wiki *Notifications*.

## 3.1.4

Stable release of 3.1.4b1–3.1.4rc1. Works with app 3.3.4 and later; some features need app 3.3.5 (currently in beta) and are noted below – older apps ignore the new settings.

### New features

- **Local weather station in the screensaver** ([#58](https://github.com/chochb/HA-Panel-Integration/issues/58)): card *Screensaver* › Weather › **Weather station** – pick your own sensors for temperature, humidity and rain, per display. Where a sensor is set, the screensaver shows its value instead of the weather service's; the weather entity still provides the condition, forecast and photos. If the rain sensor reports dry while the service says rain, the screensaver shows clouds instead of rain, and vice versa. Rain sensor: binary sensor (on = rain) or a rain rate such as mm/h (above 0 = rain). Needs app 3.3.5.
- **Tap on music** (*Live badges* › *Tap on music*): when a live badge or live activity belongs to a media player, or music is shown in the screensaver, a tap opens **HOMEii Music Flow as a pop-up** with that player (default; settings come from the HOMEii card on the dashboard, without the HOMEii Flow Engine it falls back to more info), **a page** of any dashboard (subviews too), or **more info** as before. `data.card` or `clickAction` in the notification still take precedence. Needs app 3.3.5.
- **Live activities end by themselves**: new `data.end_when` (`entity_id` + `state`, one value or a list) ends the activity as soon as the entity reaches one of these states – also checked right after Home Assistant has started, so an activity whose washing machine finished during a restart is gone too.

### Improvements

- **Android's screen timeout is changed only once** (HACS review): Shelly Wall Displays and NSPanel Pro get `screen_off_timeout` and `stay_on_while_plugged_in` set once – on install and when switching to HA Panel – instead of on every connect. The previous values are kept with the display and written back when switching back to Stargate / the original launcher or uninstalling. Displays set up before keep their current values as the ones to restore.
- **Findings say when a newer app already solves them**: if another display already runs a newer app (for example a beta) that knows the option, card or value, the finding ends with "HA Panel 3.3.5 already supports this" – under *Repairs* and in the diagnostics.
- **Confirmation options known**: `confirm_text`, `dismiss_text` ([HA-Panel#66](https://github.com/chochb/HA-Panel/issues/66)) and `exemptions` in an action's `confirmation` are no longer reported as unknown options on displays with app 3.3.5.
- **Wiki window looks better, also on phones**: links to other wiki pages are buttons, the "I want to …" table on the start page is a list of tappable tiles, external links carry ↗. On phones the wiki opens full screen, wide tables scroll sideways, and the footer has buttons for back, overview and "Open on GitHub".

### Optimizations

- A live activity without `timeout` and without `end_when` now ends 8 hours after its last update (like live activities on iOS), instead of staying up to 7 days. Normal notifications keep the 7 days.

### Bug fixes

- False finding for entity-filter conditions: `conditions: [{state: "on"}]` on an `entity-filter` badge or card was reported as "visibility condition in the old format". Home Assistant applies these conditions to each listed entity, and so does the display.
- False finding for button-card icon templates: `icon: "[[[ … ]]]"` was reported as an icon set "not yet transferred". The app evaluates the template (app 3.3.5).
- Wiki links that name a translated page (e.g. `Modes.de.md`) open inside the wiki window instead of a broken link.

### Wiki

- *Screensaver*: local weather station.
- *Notifications*: tap on music, `end_when`, 8 h default for live activities.
- *Supported cards*: Grafit 0.2.0 options, masonry views, more-info dialog (date/time fields, controls), confirmation labels and exemptions, `timer_list` more info, tile features `time-set` and `timer-progress`, findings with "newer app".
- *HOMEii Music Flow*: `shortcut_scope` (card 6.3.1, Engine 1.3.1) – the display shares the pinned radio stations with the card.
- *Troubleshooting*: Android's screen timeout.
- All languages, also in the built-in wiki.

## 3.1.4rc1

Release candidate on top of 3.1.4b9. No app update needed.

- Android's screen timeout (3.1.4b8): the previous values were not saved on displays where the app reports its adb
  state only after connecting. Now read via the integration's own adb access, also when the adb state arrives; a
  timeout of a few seconds (the app's own while the screen is off) is never taken as the value to restore.

## 3.1.4b9

Beta on top of 3.1.4b8. No app update needed.

- **Wiki window looks better, also on phones**: links to other wiki pages are buttons, the "I want to …" table on the
  start page is a list of tappable tiles (two columns on wide screens), external links carry ↗. On phones the wiki
  opens full screen, wide tables scroll sideways instead of overflowing, and the footer has buttons for back,
  overview and "Open on GitHub".
- Wiki links that name a translated page (e.g. `Modes.de.md`) now open inside the wiki window instead of a broken link.

## 3.1.4b8

Beta on top of 3.1.4b7. No app update needed.

- **Android's screen timeout is changed only once** (HACS review): Shelly Wall Displays and NSPanel Pro get
  `screen_off_timeout` and `stay_on_while_plugged_in` set once – on install and when switching to HA Panel – instead
  of on every connect. The previous values are kept with the display and written back when switching back to
  Stargate / the original launcher or uninstalling (like Stargate's own display settings since 3.0.1). Displays set
  up before keep their current values as the ones to restore.
- Wiki *Troubleshooting*: wording.

## 3.1.4b7

Beta on top of 3.1.4b6. Pairs with app 3.3.5b8 (Spotify in the M3 media library, confirmation exemptions, timer_list more info, tile features time-set and timer-progress); works with app 3.3.4 and later.

- **Confirmation exemptions**: `exemptions` in an action's `confirmation` is no longer reported as an unknown option when the display runs app 3.3.5b8 or later.
- Wiki *Supported cards*: confirmation exemptions, `timer_list` more info, tile features `time-set` and `timer-progress`.

## 3.1.4b6

Beta on top of 3.1.4b5. Pairs with app 3.3.5b7 (weather station in the screensaver); works with app 3.3.4 and later (older apps ignore the new settings).

- **Local weather station in the screensaver** ([#58](https://github.com/chochb/HA-Panel-Integration/issues/58)): card *Screensaver* › Weather › **Weather station** – pick your own sensors for temperature, humidity and rain, per display. Where a sensor is set, the screensaver shows its value instead of the weather service's; the weather entity still provides the condition, forecast and photos. If the rain sensor reports dry while the service says rain, the screensaver shows clouds instead of rain, and vice versa. Rain sensor: binary sensor (on = rain) or a rain rate such as mm/h (above 0 = rain).
- Wiki *Screensaver*: local weather station.

## 3.1.4b5

Beta on top of 3.1.4b4. Pairs with app 3.3.5b4 (more-info date/time fields and controls, #66); works with app 3.3.4 and later.

- **Confirmation labels**: `confirm_text` and `dismiss_text` in an action's `confirmation` are no longer reported as unknown options when the display runs app 3.3.5b4 or later ([HA-Panel#66](https://github.com/chochb/HA-Panel/issues/66)).
- Wiki *Supported cards*: more-info dialog (date/time fields, controls) and confirmation labels.

## 3.1.4b4

Beta on top of 3.1.4b3. Pairs with app 3.3.5b3 (masonry views in columns, Grafit 0.2.0 options); works with app 3.3.4 and later.

- **Findings say when a newer app already solves them**: if another display already runs a newer app (for example a beta) that knows the option, card or value, the finding ends with "HA Panel 3.3.5b1 already supports this" – under *Repairs* and in the diagnostics. Example: `shortcut_scope` of HOMEii Music Flow on a display with stable 3.3.4.
- **Fix: false finding for entity-filter conditions** – `conditions: [{state: "on"}]` on an `entity-filter` badge or card was reported as "visibility condition in the old format, always visible". Home Assistant applies these conditions to each listed entity (the short form without `entity` is correct), and so does the display.
- **Fix: false finding for button-card icon templates** – `icon: "[[[ return … ? 'mdi:counter' : 'mdi:alert'; ]]]"` was reported as an icon set "not yet transferred". The app evaluates the template (JavaScript from app 3.3.5b1).
- Wiki *Supported cards*: all Grafit 0.2.0 options, masonry views, findings with "newer app".

## 3.1.4b3

Beta on top of 3.1.4b2. Pairs with app 3.3.5b2.

- **Tap on music** (*Live badges* › *Tap on music*): when a live badge or live activity belongs to a media player, or music is shown in the screensaver, a tap opens **HOMEii Music Flow as a pop-up** with that player (default; settings come from the HOMEii card on the dashboard, so the same card ID and shared radio shortcuts apply; without the HOMEii Flow Engine it falls back to more info), **a page** of any dashboard (subviews too), or **more info** as before. `data.card` or `clickAction` in the notification still take precedence. Wiki *Notifications* updated, 7 languages.

## 3.1.4b2

Beta on top of 3.1.4b1. Pairs with app 3.3.5b1 (no app change needed).

- **Live activities no longer get stuck** when the `clear_notification` never comes, for example because Home Assistant restarted while the automation was waiting:
  - New `data.end_when` (`entity_id` + `state`, one value or a list): the activity ends by itself as soon as the entity reaches one of these states. The integration also checks it right after Home Assistant has started, so an activity whose washing machine finished during a restart is gone too. If the entity no longer exists after the start, the activity ends as well.
  - A live activity without `timeout` and without `end_when` now ends 8 hours after its last update (like live activities on iOS), instead of staying up to 7 days. Normal notifications keep the 7 days.

## 3.1.4b1

Beta on top of stable 3.1.3 (continues the former beta 3.1.3b7). Pairs with app 3.3.5b1.

- Wiki *HOMEii Music Flow* and *Supported cards*: `shortcut_scope` (card 6.3.1, Engine 1.3.1) – the display shares the pinned radio stations with the card in the browser.

## 3.1.3

Stable release of 3.1.3b1–3.1.3b6. Pairs with app 3.3.4; with app 3.3.3 everything works except the new repairs and Grafit cards in normal dashboards.

### New features

- **Crashes, safe mode and broken cards show up as repairs** ([#56](https://github.com/chochb/HA-Panel-Integration/issues/56)): app 3.3.4 reports when it crashed, when it runs in safe mode (no dashboard after three crashes within five minutes, display stays connected) and which cards failed and show an error card instead. Each appears under *Settings › Repairs* with the error, and in the display's diagnostics (`health`). Until now a crash was invisible in Home Assistant: the display was simply disconnected.
- **Grafit cards placed by hand in a normal dashboard are drawn on the display** ([#55](https://github.com/chochb/HA-Panel-Integration/issues/55)): `hapanel/dashboard/resolve` now also computes the content of Grafit cards (`grafit-room`, `-card`, `-glance`, `-media`, `-key`, `-cameras`, at any depth, also in stacks and `grafit-columns`) in a dashboard without strategies, with the card code from the Grafit resource and live updates like in the Grafit dashboard. Without the resource, or if the cards cannot be computed, the stored config is returned unchanged. Needs app 3.3.4; older apps keep loading such dashboards directly.

### Improvements

- **Dashboard check without false findings** for things the display does not differ on: `kiosk_mode` (on the dashboard and on views) is no longer reported – on the dashboard it was even marked as removable, although the app reads `kiosk_mode.hide_header`. Other keys at dashboard level (for example a backup copy of views kept in the config) are no longer reported either: Home Assistant ignores them, so the display shows the same as the browser.
- **Card styles the app draws are no longer reported**: card specs can now extend the style standard, so `card_mod` rules on the entries of the m3-nav-card (`.item`, `:first-child`, `:last-child`, `:nth-child(n)` with linear gradients) count as supported (app 3.3.4).
- **HOMEii Music Flow** options that the app now draws natively (sleep timer, lyrics incl. `lrclib_lyrics_enabled`, Queue Flow, track radio, history, `volume_wheel`, `radio_shortcuts_enabled`) are no longer listed as unsupported; the studio shortcut and theme toggle (no effect on a wall display) are not reported either.

### Optimizations

- **Beta channel picks the newest version by version number**, not by publish time. Before, HA offered app 3.3.4b3 instead of 3.3.4b4 because 3.3.4b3 was published a few seconds later.

### Bug fixes

- The PIN field under *System › Settings on the display* showed a stray line before “PIN” (browser and phone) ([#54](https://github.com/chochb/HA-Panel-Integration/issues/54)).

### Wiki

- *Display settings*: the PIN is typed on the number pad of the PIN window on the display; while the settings are locked, other apps are locked too.
- *HOMEii Music Flow* and *Supported cards*: sleep timer, lyrics, Queue Flow, track radio, history, volume wheel and radio shortcuts are native.
- *Automatic dashboards*: Grafit cards in normal dashboards.
- *Supported cards*: m3-nav-card with `card_mod` on its entries.
- *Reporting issues*: what the new repairs mean and what to attach.
- All languages, also in the built-in wiki.

## 3.1.2

Stable release of 3.1.2b1. Pairs with app 3.3.3.

### New features

- **Settings on the display**: new option *Always, with PIN* – the display asks for the PIN before it opens the settings, connected or not. Needs app 3.3.3 ([#54](https://github.com/chochb/HA-Panel-Integration/issues/54)).

### Improvements

- **Shelly firmware and adb** corrected for firmware 2.8.7: 2.8.7 contains the same adb unlock as 2.8.5 (`H F H H F F F F` under *About device*, all models, at most 2 s between taps; if debug mode is already on, the sequence switches it off). The setup step *adb* now only gives a hint on 2.8.6 (update to 2.8.7), and the repair notice only warns when the Shelly integration offers 2.8.6. The adb guides in setup and wiki name the sequence for all models from 2.8.4 ([#46](https://github.com/chochb/HA-Panel-Integration/issues/46), [#49](https://github.com/chochb/HA-Panel-Integration/issues/49)).
- **Shelly Wall Display X1** is listed as supported in README and wiki (confirmed by users; the X1 has no proximity sensor) ([#46](https://github.com/chochb/HA-Panel-Integration/issues/46), [#53](https://github.com/chochb/HA-Panel-Integration/issues/53)).
- Deleting the PIN turns *Always, with PIN* into *Always* (and, as before, *Only without connection, with PIN* into *Only without connection*).

### Bug fixes

- Choosing *Only without connection, with PIN* (or *Always, with PIN*) before a PIN existed only showed “Set a PIN first” and no PIN field. Now the PIN field appears and the option applies once the PIN is saved. Without a PIN-based option and without a PIN, the PIN field is hidden ([#54](https://github.com/chochb/HA-Panel-Integration/issues/54)).

## 3.1.1

Stable release of 3.1.1b1–3.1.1b8. Pairs with app 3.3.2.

### New features

- **Settings on the display** (System): decides when the settings can be opened on the display itself: *Always* (default), *Only without connection*, *Only without connection, with PIN* or *Never*. Enforced and stored on the display, sent again on every connect; managing the display from the HA Panel page always stays possible. The PIN (4–8 digits) is stored only as a salted SHA-256 hash and left out of diagnostics. Needs app 3.3.2 ([HA-Panel#56](https://github.com/chochb/HA-Panel/issues/56)).
- **Temperature correction** (Hardware › Sensors): static offset for the built-in temperature sensor, −10 to +10 °C in 0.1 °C steps (the X2 typically reads 3 to 4 °C too warm). Applied on the display, so the sensor in HA, the display and the thermostat see the same value; available as a number entity via the eye icon. Needs app 3.3.2 ([HA-Panel#53](https://github.com/chochb/HA-Panel/issues/53)).
- **Shelly firmware and adb** ([#49](https://github.com/chochb/HA-Panel-Integration/issues/49)): from firmware 2.8.6 the adb unlock under *About device* no longer works. The setup step *adb* reads the firmware over the Shelly API and warns before updating past 2.8.5; a repair notice warns when the Shelly integration offers such an update for a Wall Display without HA Panel.
- **Ignore notices** (Overview › Notices): each notice has an *Ignore* button, stored per display; *Show again* brings them back ([HA-Panel#57](https://github.com/chochb/HA-Panel/issues/57)).

### Improvements

- **Display tabs**: on desktop and tablet the displays are tabs in the header again; tabs that do not fit move into *More* from the right. Reorder by dragging a tab or with *Change order …* (arrows). Phones keep the drop-down.
- Thermostat › **Temperature correction**: range widened to −10 to +10 °C (was ±5); it adds to the sensor correction.
- The number next to **Overview** explains itself on hover ([#48](https://github.com/chochb/HA-Panel-Integration/issues/48)).
- Wiki: dates and times follow the HA profile (Cards), Installation › adb on firmware 2.8.4/2.8.5 (`H F H H F F F F`) and the way back from 2.8.6, Notifications › `popup` with `timeout`, Cards: Bubble horizontal-buttons-stack and clock-weather v2 options, M3 Pet card and M3 2.18 options. All languages, also in the built-in wiki.

### Optimisations

- Weekly schedule: the ✕ that deletes a time block sits at the end of its row instead of a full-width button.

### Bug fixes

- A switched-off screensaver no longer counts as a notice ("The screensaver is off") ([#48](https://github.com/chochb/HA-Panel-Integration/issues/48), [HA-Panel#57](https://github.com/chochb/HA-Panel/issues/57)).

## 3.1.0

Stable release of 3.1.0b1–3.1.0b5. Pairs with app 3.3.1. Settings, entities and storage are unchanged.

### New features

- **Settings page restructured** as list + detail: sections on the left in the groups Display, Features and Device, each with a short status, the chosen section on the right. Twelve sections instead of five tabs: Dashboard and appearance, Screen, Screensaver, Live badges, Voice assistant, Gestures and buttons, Thermostat, Hardware, Presence, Battery automation, System, plus the Overview. Sections a device cannot use are not shown.
- **One header bar**: the display is chosen from a pill with a connection dot (arrows change the order); the search field sits in the header on wide screens. One centred column with a page title; small groups are cards on the page, large groups are subpages with a path line (Section › Group). Links such as `/hapanel#screen/screen.wake` and the browser's back button work.
- **Search** finds every setting of the display and shows its section and subpage; a hit opens the page and highlights the row.
- **Section Modes**: active mode, all modes with their overrides and schedule, New mode. A row whose value the active mode overrides says so and leads to the mode.
- **Conflict rules**: one rule table for settings that need or exclude each other. A locked row shows its reason and “Change” leads to the cause; the Overview lists active conflicts and notices (e.g. nothing wakes the display, screensaver does not start while presence keeps the dashboard on). Confirmation before changes with side effects (approach to Dashboard with screensaver gestures, switching off the last way to wake, deselecting hardware that something depends on).
- **Mobile layout**: on narrow screens the section list comes first, then one section per screen with a back arrow.
- **UIX** (successor of card-mod, #45): the dashboard check treats `uix:` like `card_mod:` when the app reads it (app 3.3.1 and later) instead of reporting an unknown option.

### Improvements

- The page title carries the help link, card menu and main switch of a section (e.g. Screensaver, Voice assistant, Thermostat); a switched-off section shows a short note.
- Status card in the Overview (connection, versions, diagnostics, findings, device page link) instead of status chips above every section; the mode pill sits next to the page title.
- Gestures and Buttons are two cards on one page. Thermostat: “Standalone without HA” is in the first card, the temperature sensor is a normal row. Screensaver photos: “Try out” uses rows.
- Controls line up: rows without an entity symbol keep its space when other rows in the card have one.

### Optimisations

- Wiki (7 languages) and the in-HA wiki copy use the new section names, paths and screenshots; Wiki › Cards describes UIX support.

### Bugfixes

- Settings page could stay black or empty on some page loads when Home Assistant handed over its data before the page module had loaded (#44).
- Locks for approach and automatic brightness show their reason and “Change” also where these are panel settings.
- A link to a section opens it on narrow screens too.

## 3.0.4

Stable release, docs and help only. Pairs with app 3.3.

### Improvements

- Wiki: new page **HOMEii Music Flow** (what works natively, which extras are missing and cause a finding), Weather Forecast Card listed as native; the in-HA wiki copy is updated.
- Help link in the panel opens the wiki home page; wiki page links work on GitHub without `.md` (published with `tools/publish_wiki.py`).
- README and wiki home/installation: any Android device can be a wall panel, not only Shelly.

## 3.0.3

Stable release of 3.0.3b1–3.0.3b4. Pairs with app 3.2.1.

### Improvements

- Card check understands rules for sub-options (e.g. `show.points`), so mini-graph-card only reports *hover* when it is used ([#42](https://github.com/chochb/HA-Panel-Integration/issues/42)).
- Wiki: Android tablets (turning the display really off), Card Style Studio support; the in-HA wiki copy is updated.

### Bugfixes

- Style check skips `@keyframes`/`@media` blocks, so card_mod animations no longer cause findings ([#40](https://github.com/chochb/HA-Panel-Integration/issues/40)).
- Language list: the translation module is loaded with the panel version, so a cached copy can no longer hide new languages such as Slovak ([#39](https://github.com/chochb/HA-Panel-Integration/issues/39)).

## 3.0.2

Stable release of 3.0.2b1–3.0.2b7. Needs app 3.2 for the features marked *(app 3.2)*.

### New features

- **Second wake word** *(app 3.2)*: *Second wake word* on the voice page with its own sensitivity, sound, volume and colour, and the new select **Assistant 2** for its pipeline – the same pattern as Voice PE. The satellite reports both wake words to HA and starts the pipeline of the word that was heard ([#48](https://github.com/chochb/HA-Panel/issues/48)).
- **Wake word sound** *(app 3.2)*: sound and volume per wake word, *Listen* plays it on the display. New entities for sound and volume (opt-in via the eye icon).
- **Visual cue for the voice assistant** *(app 3.2)*: *Off*, *Edge glow*, *Bubble* or *Both*, with a colour per wake word (8 colours).
- **Restart display** *(app 3.2)*: the display asks the integration to restart it when local adb is not available; new gesture/key action *Display: Restart*.
- **Modes as a layer**: the *Settings for* pill in the status bar shows and edits a mode's settings directly in Screen and Features; rows that do not depend on the mode are marked *all modes*. The mode card has left System.
- **Animations switch** per display for card_mod animations ([#40](https://github.com/chochb/HA-Panel-Integration/issues/40)).
- **Slovak** (sidebar, entity names, messages) – 8 languages.

### Improvements

- Status pills: folded to one line, info pills fan out on hover/tap, the mode pill looks like the device link (icon and mode name).
- Wiki: new page *Modes*; voice (sound, visual cue, second wake word), restart display, Alarmo, mini graph, card_mod animations, 8 languages; the in-HA wiki copy is updated.
- X2i developer-mode sequence in the docs.

### Bugfixes

- Mode banner: scope switch no longer truncated.
- Overview › Now: no "all modes" marker on the mode switch.

## 3.0.1

Stable release of 3.0.1b1–3.0.1rc3. Needs app 3.1 for the features marked *(app 3.1)*.

### New features

- **Modes** *(app 3.1)*: sets of settings per display, like Focus on iOS. Presets *Do not disturb*, *Focus* and *Sleep*, plus your own modes. A mode stores only what differs from *Standard*; switching back restores everything.
  - A mode can change screen (brightness, auto-off, touch/proximity wake, start page), screensaver (on/off, content, timing, dimming, weather effects), notifications (action, mute, live badges), touch sound and voice assistant, light/dark, theme, title bar, dashboard and presence actions.
  - Switch per display with the new select **Mode**, the action `hapanel.set_mode` (displays or areas, optional duration or end time), a schedule helper per mode, or the quick selection in Overview › Now (mode plus 1/3/8 hours). System › Modes is for editing and explains every field.
  - Optional *Mode icon* in the screensaver's badge bar (Notifications › Live badges).
- **Diagnostics for bug reports** *(app 3.1)*: *Download diagnostics* holds everything for an issue in one anonymised file (versions, settings, self-check, history, findings, hardware, app log, crash reports). Buttons *Download diagnostics* and *Report a problem* (GitHub form with versions filled in) under System › Self-check. New wiki page *Reporting issues*.
- **Verbose logging** *(app 3.1)*: *Enable debug logging* on the integration also switches all displays to verbose logging; their lines appear in the Home Assistant log under `custom_components.hapanel.app`.
- **Grafit Cards 0.1.2**: camera card and low-battery list prepared for the app ([HA-Panel#45](https://github.com/chochb/HA-Panel/issues/45)).

### Improvements

- System › View: *Show all* and *Default* ask first; *Default* lists the entities it removes and the automations, scripts, scenes, groups and helpers that use them.
- Shelly Wall Displays: Stargate's own brightness automation (lux, dim after 5 s, radar wake) is switched off while HA Panel runs and restored when switching back or uninstalling – it made the XL flash and show the dashboard faintly while "off".
- Sonoff NSPanel Pro proximity sensor: attributes `raw`, `range`, `far_level`, `resting_level`, `threshold` for diagnosis ([#38](https://github.com/chochb/HA-Panel-Integration/issues/38)).
- The former *Mode* select (light/dark/automatic) is now called **Light/Dark**; entities are renamed and a repair lists automations and scripts that still use the old ID.
- Wiki: notification blueprint section, which swipes are reported, *Reporting issues*, in all seven languages.

### Optimizations

- Ready for Home Assistant 2027.11: the thermostat uses the new `native_*` temperature properties (older HA keeps the old names).
- Start-up jobs use Home Assistant's `async_at_started`; the modes start-up no longer runs outside the event loop.
- App update: device name read the way Home Assistant now expects (no deprecation warning).

### Bugfixes

- A display approved via the repair got no HA device and no entities until the integration was reloaded, when its MAC was still registered on another HA Panel device (e.g. after a factory reset). Deleting a merged device now forgets every display on it, and a known display whose HA device is missing gets it back when it connects.
- Reloading the integration logged "Unable to remove unknown job listener".
- Diagnostics no longer contain the display's Android ID or the app's login user name.

## 3.0.1rc3 (beta)

- Fix: a display approved via the repair (known display, new key) got no HA device and no entities until the
  integration was reloaded. Cause: its MAC was still registered on another HA Panel device (e.g. after a factory reset
  with a new device ID, or emulators sharing a MAC), so HA refused the device. The MAC is now only attached when no
  other HA Panel device holds it. Deleting such a merged device in HA now forgets every display on it, and a known
  display whose HA device is missing gets its device and entities back when it connects.
- Fix: reloading the integration logged "Unable to remove unknown job listener" (start-up jobs now use HA's
  `async_at_started`). The modes start-up job also no longer runs outside the event loop.
- HA 2026.12: the thermostat entity uses the new `native_*` temperature properties (old names stop working in HA
  2027.11); older HA versions keep the previous names.

## 3.0.1rc2 (beta)

- Modes: quick selection moved to Overview › Now (mode plus 1/3/8 hours); System › Modes is for editing only and explains every field (what a mode is, ＋/↺, schedule, scope all displays vs. this display).

## 3.0.1rc1 (beta)

- Modes: new option *Mode icon* (Notifications › Live badges › In the screensaver, default off): while a mode other than Standard is active, its icon sits on the left of the screensaver's badge bar. App 3.1rc2.

## 3.0.1b10 (beta)

- Modes: after a temporary mode runs out, the source is now *timer* (was *schedule*). App 3.1b10: "until HH:MM" in the settings, *Light/Dark* label.

## 3.0.1b9 (beta)

- **Modes** (new): sets of settings per display, like Focus on iOS. Presets *Do not disturb*, *Focus* and *Sleep*, plus
  your own modes. A mode stores only what differs from *Standard*; switching back restores everything.
  - Modes can change: screen (brightness, auto-off, touch/proximity wake, start page), screensaver (on/off, content,
    timing, dimming, weather effects), notifications (action, mute, live badges), touch sound and voice assistant,
    light/dark, theme, title bar, dashboard and presence actions. Keys and gestures follow later.
  - Switch per display: new select **Mode** (`select.<display>_modus` / `_mode`), action `hapanel.set_mode` (displays
    or areas, optional duration or end time), a schedule helper per mode, or the sidebar.
  - Sidebar › System › **Modes**: active mode, temporary mode (1/3/8 h), create, rename, delete, schedule and the
    deviations of each mode, for all displays or this display only.
  - Changes made by entities or automations to a setting the active mode overrides last until the next mode change.
- The former **Mode** select (light/dark/automatic) is now called **Light/Dark**; existing entities `…_modus` / `…_mode`
  are renamed to `…_hell_dunkel` / `…_light_dark` and a repair lists automations and scripts that still use them.

## 3.0.1b8 (beta)

- Verbose logging for bug reports: *Enable debug logging* on the HA Panel integration now also switches all displays
  (app 3.1b7) to verbose logging. Their anonymised log lines, sensor values and brightness changes appear in the Home
  Assistant log under `custom_components.hapanel.app`; *Disable debug logging* downloads the file and switches the
  displays back.
- Sidebar › System › Self-check: buttons **Download diagnostics** and **Report a problem** (opens the GitHub form with
  app, integration and Home Assistant version filled in).
- Wiki *Reporting issues* updated.

## 3.0.1b7 (beta)

- Diagnostics: the display's Android ID and the app's login user name are removed from the download as well.

## 3.0.1b6 (beta)

- Diagnostics for bug reports: the display's **Download diagnostics** now holds everything needed for an issue in one
  file – versions (integration, Home Assistant, app), display settings, self-check, history, dashboard findings, the
  hardware report and, from app 3.1b6, the app log, crash reports with stack trace and screen/hardware state. If the
  display is offline, the last app report received is included. Everything is anonymised (no IP/MAC addresses, e-mail
  addresses, host names, keys, tokens or display names), so the file can be attached to a public GitHub issue.
- GitHub: bug report form that asks for the diagnostics file; new wiki page *Reporting issues* (7 languages), linked
  from Home and Troubleshooting.

## 3.0.1b5 (beta)

- Shelly Wall Displays: Shelly Stargate keeps running in the background as a protected system app and kept changing the
  brightness with its own automation (by lux, dim after 5 s, radar wakes the screen) – the XL showed the dashboard
  faintly while "off" and flashed. HA Panel now switches these Stargate settings off via Shelly RPC whenever the
  display connects and restores them when switching back to Stargate or uninstalling. Pairs with app 3.1b4.

## 3.0.1b4 (beta)

- Proximity sensor (Sonoff NSPanel Pro, #38): attributes `raw`, `range`, `far_level`, `resting_level`, `threshold` show what the panel measures (not recorded). Needs app 3.1b3, which also fixes the state in HA.

## 3.0.1b3 (beta)

- Wiki: the notification blueprint has its own section on *Notifications* (steps, link to the blueprints page,
  import link if it was deleted), linked from the home page and the README feature overview, in all seven languages.

## 3.0.1b2 (beta)

- System › View: "Show all" and "Default" ask first. "Default" lists the entities it removes and the automations,
  scripts, scenes, groups and helpers that use them. Both only change the selected display.
## 3.0.1b1 (beta)

- Grafit Cards 0.1.2: the new camera card (`custom:grafit-cameras`, with `cameras: true` in the Grafit strategy) and the
  low-battery list behind "N batteries low" are prepared for the app (from app 3.1b1)
  ([HA-Panel#45](https://github.com/chochb/HA-Panel/issues/45)).

## 3.0.0

Major release: everything since 2.4.6. Needs app 3.0 for the features marked *(app 3.0)*.

### New features

- **Setup wizard via discovery**: new displays appear under *Settings › Devices & services › Discovered* (Shelly Wall Displays from the Shelly integration, and apps waiting for approval) instead of repairs. *Add device* starts the same wizard for any display: model card, adb guide for this model, approval, dashboard, app install, functions, Shelly takeover, self-check.
- **Shelly takeover**: take over the Shelly entity IDs (recommended), run both in parallel, or only disable the Shelly entry; lists the affected automations, scripts and helpers.
- **Factory settings per model type**: the wizard suggests proximity wake, screensaver, battery automation and the local thermostat only where the display has them. *Reset to model default* under *System › Self-check*.
- **Self-check**: connection, key and access, dashboard findings, home screen, adb, clock and time zone, screen, presence sensors, relays, temperature and app version, each with a hint how to fix it. Card *Self-check* under *System*.
- **History of a display** *(app 3.0)*: what switched the screen, the screensaver, the local thermostat or a setting, and why (touch, proximity, gesture, key, presence, camera motion, notification, timeout, schedule, temperature, Home Assistant). Shown in the logbook and in the new card *History* (last 50 per display).
- **The display is named in Home Assistant** *(app 3.0)*: an entity switched on a display shows "triggered by <display>" in the logbook and in *Activity › What happened*. Screen or screensaver switched by presence names the presence sensor.
- **Settings as entities on the device**: screensaver (on, content, photo source, timing, brightness, animated weather), presence (on, delay, when present), battery automation (on, limits), voice assistant (on, wake word, sensitivity, sound) and the light/dark source. The eye icon next to a setting creates the entity; *System › View* has *Show all* / *Default*.
- **Wiki inside Home Assistant**: book button in the title bar, every *Help* chip opens the matching wiki section. All pages in a compact layout with diagrams, in seven languages (EN, DE, FR, NL, ES, IT, PL), shown in the language of the HA Panel page. New pages *Thermostat* and *Features*.
- **Cards in notifications**: `data.card` (one card or a list) opens as a pop-up when the notification is tapped; `card_size` normal/wide/fullscreen, `popup: true` opens it at once.
- **Action `hapanel.notify`** with displays or areas as target, and the blueprint *HA Panel – notification, live activity or card* (placed under Blueprints automatically).
- **Screensaver gestures** *(app 3.0)*: swipe left/right for the next/previous photo, up to the dashboard, down to turn the screen off, double tap pauses; each gesture can be reassigned, including *Send to HA*. Two-finger swipe down starts the screensaver.
- **Touch sound** *(app 3.0)*: short click when tapping controls, switch in the *Dashboard* card.
- **Automatic dashboards**: the simon42 climate group card is drawn natively.

### Improvements

- **Settings page reorganised**: every card uses the same sub-menu tiles instead of one *Advanced* block; areas as tiles in the overview; *Try it* as a tile of *Photos*; gentle fade for sub-menus, windows and wiki pages (off with *reduce motion*). Language selection moved into *System › Language*.
- **Screensaver readability**: new setting *Backdrop opacity* (automatic or 20–100 %).
- **Screensaver info entities**: optional multi-line layout and a name per entity like the tile card.
- **Live badges**: *In the screensaver* is on by default; new setting *Tapping a badge* (default: expand the live activity).
- A new display takes the update channel of the other displays.
- The approval message names the device and model instead of the Android codename.
- README (EN/DE) much shorter, all device types on equal footing, screenshots as a slideshow.
- Card packages removed; Home Connect is built into the app.

### Optimisations

- Grafit dashboard: live cards answer faster (only changed states, shorter delay) while running sensor values update at most once per second.
- Haptic/vibration options count as known on all cards (no findings; the displays have no vibration motor).
- Ready for upcoming Home Assistant device registry changes (2027.8–2027.10), with fallback for older versions.

### Bug fixes

- `hapanel.notify` failed on Home Assistant 2026.12; fields now pass hassfest.
- A display removed and set up again without restarting Home Assistant got no entities until the next restart.
- Presence and thermostat sensors on child devices without an own area now use the parent device's area (HA 2026.9+).
- The timing summary showed the German word "danach" in other languages.

## 3.0.0rc6 (beta)

- "What happened" now names the display instead of the HA Panel user when an entity is switched on a display
  (unless the app user is restricted, e.g. read-only, or the action is admin-only; then HA keeps showing the user).
- Screen and screensaver switched by presence: "What happened" shows the presence sensor that changed.
- Display reports (screen, screensaver, thermostat, settings) no longer appear as an extra row without a cause in
  the entity's activity; they show up as the cause of the state change instead.

## 3.0.0rc5 (beta)

- "When present" (absent / while someone is present) can also be shown as entities on the device (eye icon).

## 3.0.0rc3 (beta)

- Settings as optional entities on the device: screensaver (on, content, photo source, timing, brightness, animated
  weather), presence (on, delay), battery automation (on, limits), voice assistant (on, wake word, sensitivity,
  sound) and the light/dark source. Tap the eye icon next to a setting to create the entity (category
  configuration) for automations and dashboards; values stay in sync with the settings page.
- System › View: "Show help", "Entity switches" and, per display, "Show all" / "Default" for the entities.
- The "?" help window is gone; its content is in the wiki ("View and entities").

## 3.0.0rc4 (beta)

- Logbook and "What happened" name the display: when an entity is switched on a display (app 3.0rc1 or later),
  HA shows "triggered by <display> used on the display" instead of only the user.

## 3.0.0rc2 (beta)

- Settings page: "Try it" (new image, test weather, test time of day) is now a tile of the Photos card.
- Sub-menus, windows and wiki pages fade in and out gently (off with the system setting "reduce motion").

## 3.0.0rc1 (beta)

Same content as 3.0.0b10 (the update list sorts b10 before b9, so it was renumbered).

- Settings page: every card now uses the same sub-menu tiles (icon, name, short summary; tap opens the group below).
  Screen is one card with the tiles Timing, Wake, When present and Brightness. Screensaver widgets (clock, weather,
  info entities, media), Hardware (relays and inputs, sensors, camera, more), Thermostat (relay and sensor, control,
  without HA), Battery automation (charging via, on disconnect) and Gestures/Keys follow the same pattern.
- Help and wiki merged: the "Help" chip opens the matching wiki section directly (fixed anchors, in the page
  language). The separate help windows are gone; their texts and diagrams live in the wiki since 3.0.0b9.

## 3.0.0b9 (beta)

- Wiki: the contents of the help windows (texts and diagrams: timing, wake, brightness, presence, thermostat,
  schedule, live badges, battery, card style, photos and weather layers, gestures, hardware, voice, remote
  maintenance) are now sections of the wiki in all seven languages, each with a fixed anchor. New pages
  *Thermostat* and *Features*. Diagrams are SVG files generated from the panel and follow the HA theme colours in the
  wiki window (`tools/wiki_help.py`).
- Wiki window: jumps to a section (and opens a folded one), ignores HTML comments.

## 3.0.0b8 (beta)

- README (EN/DE) rewritten: much shorter, all device types on equal footing, screenshots as a slideshow instead of a
  long column of pictures (`tools/gallery.py` builds it).
- Wiki in HA: a row of pictures (table with one image row) shows as a slider with arrows and dots; the wiki home page
  starts with such a gallery. Screen control names entities neutrally (`light.<display>_screen`).

## 3.0.0b7 (beta)

- Wiki: all pages in the compact layout (picture or diagram, numbered steps, tip box, "if … then" table, reference
  folded away), with seven new diagrams (presence, setup wizard, security, switching back, battery range, beta
  channel, automatic dashboards). The setup page describes the new 3.0 wizard (Discovered › Add, take over Shelly
  entities, self-check).
- Wiki in all seven languages (EN, DE, FR, NL, ES, IT, PL). The book button opens the page in the language of the HA
  Panel page, English when a page is missing. *Supported cards* is generated per language with folded card groups.
- Language selection moved from the title bar into *System* (card *Language*) (HP-134).
- Settings: rarely used options open as sub-menu tiles at the foot of each card instead of one *Advanced* block
  (e.g. *Dashboard › Appearance / Display / Performance / Interaction*, *Photos › Readability / More sources* with a
  *Try it* bar); areas show as tiles in the overview (HP-135).

## 3.0.0b6 (beta)

- Wiki: new compact page layout (picture first, numbered steps, "if … then" table, details folded away). The wiki
  window in HA shows GitHub-style collapsible sections, tip/warning boxes and numbered step badges. *Screen control*
  is the first page in this layout, with an annotated screenshot of the HA Panel page.
- Fix: the timing summary on the HA Panel page showed the German word "danach" in other languages.

## 3.0.0b5 (beta)

- History (HP-127): settings that have an entity and are changed on the display itself (app settings page) now
  appear in the History card and the logbook ("Minimum brightness: 10 → 25 by use on the display"), and Home
  Assistant's *Activity › What happened* names that cause. Changes from Home Assistant (services, automations) keep
  their own cause; changes from the HA Panel page are shown as Home Assistant with the user.

## 3.0.0b4 (beta)

- Wiki (HP-131): book button in the title bar of the HA Panel page opens the wiki directly (same symbol as the card
  help). Wiki pictures ship with the integration, so they show in Home Assistant without internet access.
- Wiki page *Screen control* reworked as a template for the other pages: what it does, a state diagram, "when do I
  need what", setup steps and "if … then …" examples, with the reference tables below.

## 3.0.0b3 (beta)

- A newly set up display takes the update channel of the other displays (beta when more of them are on beta than on
  stable) and the wizard installs that channel's app right away. Settings of a previously uninstalled display still
  win.
- History (HP-127): the state change of screen, screensaver and thermostat now carries the context of the display's
  report, so the Home Assistant activity details ("What happened") name the cause (e.g. "screensaver on by timeout")
  instead of "No reason was recorded".

## 3.0.0b2 (beta)

- Setup wizard (HP-122): new displays appear in Home Assistant under Settings › Devices & services as "Discovered"
  (Shelly Wall Displays of the Shelly integration, and apps that signed in and wait for approval) instead of repairs.
  "Add device" on the HA Panel integration starts the same wizard for any display (pick or type an IP). Steps: model
  card (what HA Panel replaces on this model, what stays, the way back, limits) → adb guide for this model only →
  approval on the display → dashboard → install (or approve a signed-in app) → wait until connected → functions →
  Shelly takeover → self-check. The repairs "Set up HA Panel" and "New display" are gone; "Ignore" in Home Assistant
  remembers a display.
- Factory settings per model type (HP-123): the wizard suggests proximity wake, screensaver (photos, clock on NSPanel),
  battery automation (tablets with battery) and the local thermostat (off by default, it switches relay 1), only for
  functions the display has. "Reset to model default" in the sidebar under System › Self-check.
- Shelly takeover in the wizard: take over the entity IDs (recommended, Shelly entry disabled), run both in parallel or
  only disable the Shelly entry, with the list of affected automations, scripts and helpers.
- Self-check (HP-128): connection and response time, key and access, dashboard findings, home screen, adb off, clock
  and time zone (app 3.0b4), screen, presence sensors, relays, temperature and app version – each with a hint how to
  fix it. At the end of the wizard and any time with the new "Self-check" card under System (reads only).
- The integration can now have discovery flows: HA Panel itself stays a single entry (fixed ID "hub").

## 3.0.0b1 (beta)

- History of a display (HP-127, app 3.0b1): who or what switched the screen, the screensaver or the local thermostat
  (touch, proximity, gesture, key, presence, camera motion, notification, timeout, schedule, temperature, Home
  Assistant). Entries appear in the Home Assistant logbook of the entity, with the user or automation/script when the
  change came from Home Assistant, and as a new "History" card under System in the sidebar (last 50 per display).
- Wiki inside Home Assistant (HP-131): the help windows of the sidebar link to the matching wiki page, which opens in
  the sidebar itself (no GitHub needed), with a link to GitHub. The wiki ships with the integration.
- Fix: a display removed in Home Assistant and set up again without restarting Home Assistant got no screen,
  screensaver and other entities until the next restart (found by an onboarding simulation of all device types).
- The approval message for a new display shows the device name and model (e.g. "Shelly Wall Display XL") instead of
  the Android codename ("Blake").

## 2.4.7b8 (beta)

- Grafit dashboard: running sensor values update live cards at most once per second again (2.4.7b7 sent up to three
  updates per second, which kept the displays busy); a change someone made, such as a tapped key, still answers
  within a few tenths of a second.

## 2.4.7b7 (beta)

- Grafit dashboard, faster response: live cards render again 0.1 s after a change (was 0.5 s, at most every 0.3 s
  instead of every 1 s) and only receive the states that changed instead of all states. Debug log shows the render
  time per dashboard.

## 2.4.7b6 (beta)

- Screensaver gestures (HP-115, app 2.54b5): new switch "Gestures in screensaver" (on by default). Swiping left/right
  shows the next/previous photo, up goes to the dashboard, down turns the screen off, a double tap pauses the
  slideshow; a single tap closes the screensaver as before. Each gesture can be reassigned under Advanced, including
  "Send to HA" (new event types on the Swipe/Tap entities). Swiping down with two fingers now starts the
  screensaver (added once to existing gesture lists if that sequence is free).
- Screensaver info entities (HP-121): optional multi-line layout (name above, value below) and a name per entity
  like the tile card (entity, device, area, floor or own text).

## 2.4.7b5 (beta)

- `hapanel.notify`: displays and areas are now fields with a device/area picker instead of a filtered target, as
  hassfest requires (validation failed since 2.4.7b3). Calls with `target:` keep working.

## 2.4.7b4 (beta)

- Automatic dashboards: the climate view of the next simon42 release (`custom:simon42-climate-group-card`, regroups
  thermostats live by heating / cooling / idle / off) is drawn natively (app 2.54b3).

## 2.4.7b3 (beta)

- `hapanel.notify` (and the blueprint) failed on Home Assistant 2026.12 ("cannot import name
  async_extract_referenced_entity_ids"); the target (displays or areas) is now resolved by the integration itself.

## 2.4.7b2 (beta)

- Notifications: `data.card` (a card config like in the dashboard, or a list of cards) is shown as a pop-up on the
  display when the notification is tapped; `card_size` normal/wide/fullscreen, `popup: true` opens it right away
  (HP-129, app 2.54b2).
- New action `hapanel.notify` with displays or areas as target (same data as `notify.hapanel_*`).
- Blueprint "HA Panel – notification, live activity or card": create notifications, live activities (progress from
  a sensor, countdown to a timestamp) and card pop-ups from a form. It is placed under Blueprints automatically
  (ex HP-076).
- Live badges: new setting "Tapping a badge". Default now: tap opens the live activity, holding the badge or tapping
  the activity shows the entity as a pop-up; "Open entity" keeps the previous behaviour (HP-130).

## 2.4.7b1 (beta)

- Screensaver: new setting "Backdrop opacity" (automatic or 20–100 %) for the tiles, gradient and the disc behind the
  clock on photos (HP-120).
- Live badges: "In the screensaver" is now on by default. Displays that never changed the setting show live badges
  in the screensaver from now on (HP-132).

## 2.4.6 (2026-12-09)

Stable release of 2.4.6b1–2.4.6b2:

- Thermostat: new setting "Temperature correction" (−5 … +5 °C) for sensors that read too warm or too cold
  ([#34](https://github.com/chochb/HA-Panel-Integration/issues/34)).
- Shelly displays: Android's own screen timeout is switched off when the display connects; hint to turn off Stargate's
  display settings ([#32](https://github.com/chochb/HA-Panel-Integration/issues/32)).
- Automatic dashboards: strategies and section strategies that use `Intl` work again on Home Assistant OS
  ([#36](https://github.com/chochb/HA-Panel-Integration/issues/36)).

## 2.4.6b2 (beta)

- Automatic dashboards: strategies and section strategies that use `Intl` (number/date formatting, sorting) work
  again on Home Assistant OS. Since 2.4.3 they run in QuickJS there, which has no `Intl`; a small stand-in fills the gap
  ([#36](https://github.com/chochb/HA-Panel-Integration/issues/36)).

## 2.4.6b1 (beta)

- Thermostat: new setting "Temperature correction" (−5 … +5 °C in 0.1 steps) for sensors that read too warm or too
  cold; applied on the display, also while Home Assistant is offline (needs app 2.53b1 or later)
  ([#34](https://github.com/chochb/HA-Panel-Integration/issues/34)).
- Shelly displays: HA Panel switches off Android's own screen timeout whenever the display connects (only while the
  screen is on and adb is on), so only HA Panel dims or turns off the screen. Hint in Screen › Timing and in the README:
  turn off the display settings in Shelly Stargate, which keeps running in the background
  ([#32](https://github.com/chochb/HA-Panel-Integration/issues/32)).

## 2.4.5 (2026-12-09)

Stable release of 2.4.5b1–2.4.5b2:

- Automatic dashboards: the Grafit dashboard loads again (dates in live cards, [#29](https://github.com/chochb/HA-Panel-Integration/issues/29)).
- Setup: from firmware 2.8.5 "Enable ADB over WiFi" in the developer options replaces the USB step
  ([#28](https://github.com/chochb/HA-Panel-Integration/issues/28)).
- Shelly Wall Display X1i: relay 2 starts disabled (standard base has one output)
  ([#16](https://github.com/chochb/HA-Panel-Integration/issues/16)).

## 2.4.5b2 (beta)

- Setup: from firmware 2.8.5 (X2i and others) "Enable ADB over WiFi" in the developer options replaces the USB step
  ([#28](https://github.com/chochb/HA-Panel-Integration/issues/28)).
- Shelly Wall Display X1i: relay 2 starts disabled, because the standard base has only one output; enable it in HA for
  the 2-output power base ([#16](https://github.com/chochb/HA-Panel-Integration/issues/16)).

## 2.4.5b1 (beta)

- Automatic dashboards: the Grafit dashboard failed with "Object of type datetime is not JSON serializable" when a live
  card asked for data with dates (to-do items, calendars, forecasts). Answers are now converted like Home Assistant does
  ([#29](https://github.com/chochb/HA-Panel-Integration/issues/29)).

## 2.4.4 (2026-12-08)

Stable release of 2.4.4b1–2.4.4b2:

- Screensaver: help and graphic for the new **weather behind glass** of app 2.51 (card *Photos*, four layers: photo,
  weather in depth, glass pane, clock and infos).
- Weather photos from Pixabay fit the weather much better (new searches for partly cloudy, windy and hail; weather and
  time of day must be among the leading tags; close-ups, drops, couples, wind turbines and similar are filtered out).
- Config page: "Test weather" and "Test time of day" moved under "Advanced".
- Dashboard selection: Home Assistant's built-in dashboards (Energy and, from HA 2026.12, Lights, Climate, Security,
  Maintenance) can be chosen for a display ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15)).
- Findings: a dashboard with a single view at the top level gets one clear finding.
- Sonoff NSPanel Pro (Gen1 86/120, 86 Gen2) are now listed as supported; Gen2 relays stay experimental.

## 2.4.4b2 (beta)

- Dashboard selection: Home Assistant's built-in dashboards (Energy and, from HA 2026.12, Lights, Climate, Security,
  Maintenance) can be chosen for a display, in the select entity and during setup. Needs app 2.35b4 or later (#15).
- Findings: a dashboard whose configuration is a single view at the top level (type/cards/sections without "views")
  now gets one clear finding instead of "option type/cards/sections unknown"; Home Assistant shows such a dashboard
  empty as well (#15).

## 2.4.4b1 (beta)

- Weather photos from Pixabay fit the weather much better: new searches for partly cloudy ("clouds blue sky"),
  windy ("windy") and hail ("storm clouds"); weather and time of day must be among the leading tags; close-ups,
  drops, couples, wind turbines, pinwheels, feet/boots and rainbows (except sun/partly cloudy) are filtered out;
  nature category for all motifs except city.
- Config page: "Test weather" and "Test time of day" moved under "Advanced".

## 2.4.3 (2026-12-08)

Stable release of 2.4.3b1–2.4.3b3:

- Automatic dashboards: nothing is downloaded or installed at runtime any more; on Home Assistant OS / container the
  strategies run in QuickJS (`quickjs-ng` requirement), V8 (`mini-racer`) where it loads. (HACS review)
- All modules are imported with the package, none on the event loop. (HACS review)
- Sonoff NSPanel Pro: screen off by touch sleeps right away (adb, device admin with only force-lock, given up again
  before uninstalling; needs app 2.50, in beta). ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Energy dashboard without energy sources shows a hint; saving the energy settings refreshes the dashboards.

## 2.4.3b3 (beta)

- Automatic dashboards: nothing is downloaded or installed at runtime any more. On Home Assistant OS / container
  (musl) the strategies now run in QuickJS (`quickjs-ng`, a regular requirement with musl wheels) instead of a
  mini-racer build fetched from PyPI plus `libatomic` copied into the container. V8 (`mini-racer`) is still used where
  it loads (glibc). Same results, the first computation takes a little longer; the old `/config/.hapanel_engine`
  folder is removed. (HACS review)
- All modules are imported with the package (in the executor), none on the event loop any more. (HACS review)

## 2.4.3b2 (beta)

- Sonoff NSPanel Pro: HA Panel gets Android's "lock screen" right (device admin with only the force-lock policy) via adb,
  so app 2.50b2 can turn the screen off instantly by touch. Before uninstalling, the app gives the right up again
  (an active device admin would block the uninstall). Applied with the next app install/update on the panel.
  ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.4.3b1 (beta)

- Displays without permission to sleep (e.g. Sonoff NSPanel Pro 120): when the screen is turned off by touch, the
  integration puts it to sleep right away via adb (if adb is on). Before, the picture stayed black with the backlight
  on until Android's own timeout (at least 10 s after the last touch). Goes with app 2.50b1. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Energy dashboard without any energy source: a hint card ("Energy not set up") instead of an error; Home Assistant
  shows its setup page there.
- Saving the energy settings recomputes the energy dashboard on the displays right away (before: only with the next
  periodic refresh).

## 2.4.2 (2026-12-08)

Stable release of 2.4.2b1–2.4.2b3 (goes with app 2.49):

- Sidebar › System › Diagnostics: findings listed for every dashboard, not only as a count. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Automatic dashboards: the placeholder card `starting` is no longer a finding; the dashboard is computed again 30 s later.
- Sidebar: card help hangs on the whole card title (tooltip on hover, help dialog on tap).
- Wiki: [Supported cards](https://github.com/chochb/HA-Panel-Integration/wiki/Cards), generated from the app.

## 2.4.2b3 (beta)

- Sidebar › System › Diagnostics: the findings are now listed for every dashboard, not only for automatic ones
  ([#15](https://github.com/chochb/HA-Panel/issues/15)). Editable dashboards still get the repair with the fix; the
  list is kept out of the recorder.

## 2.4.2b2 (beta)

- Sidebar: card help hangs on the whole card title. Hovering the title shows the tooltip, tapping it opens the help
  dialog (the "Help" chip stays as a hint).

## 2.4.2b1 (beta)

- Automatic dashboards: the placeholder card `starting` (Home Assistant was still starting when the dashboard was
  computed) is no longer a finding, and the dashboard is computed again 30 s later. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Goes with app 2.49b1 (new cards, `masonry` not reported on narrow displays, `resources` accepted).

## 2.4.1 (2026-12-08)

Stable release of 2.4.1b1–2.4.1b6 (goes with app 2.48):

- The default dashboard (`/lovelace`) can be chosen as a display's dashboard. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Sidebar help: new help dialogs with graphics (own "Help" button) for presence, battery automation, card style,
  gestures and buttons, photos and remote maintenance; info tooltips on every hardware row; adb instructions per device
  type in "Set up display". All in 7 languages.
- Displays without a relay (NSPanel Pro Gen1, tablets): the thermostat card says so instead of offering a switch.
- Switch to the original interface (eWeLink, tablet launcher): HA Panel no longer comes back on its own.
- Sonoff NSPanel Pro: installing or updating the app turns Android's own screen sleep off; after every boot eWeLink is
  brought to the front once so Zigbee/Matter start. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Sonoff NSPanel Pro 86 Gen2 (**experimental**, not yet confirmed on real hardware): both relays as switches, switched
  as root via adb; they can be turned off per display under *Features*. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.4.1b6 (beta)

- The default dashboard (`/lovelace`) can now be chosen as a display's dashboard (select, setup, findings). Until now
  only the Overview and dashboards with their own address were offered. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Sonoff NSPanel Pro: installing or updating the app turns Android's own screen sleep off (HA Panel switches the screen
  itself) – a Gen1 could not be woken by touch once Android had turned the screen off. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.4.1b5 (beta)

- Sonoff NSPanel Pro: eWeLink is brought to the front once after every boot, even if its process already runs – after
  a boot the process exists but Zigbee/Matter and the app connection only start once its launcher was in front.
  ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.4.1b4 (beta)

- Sidebar: help dialogs with graphics now have their own button (book + "Help") so they are easy to tell apart from
  simple info tooltips (ⓘ).

## 2.4.1b3 (beta)

- Sonoff NSPanel Pro 86 Gen2: the relays are now switched as root via adb (in 2.4.1b1 the switches appeared but the
  app could not switch the driver node). The app still reports their state.
- Sonoff NSPanel Pro: after a boot, the eWeLink launcher (Zigbee/Matter, eWeLink app connection) is started once in
  the background when it isn't running, then HA Panel comes back to the front.
  ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.4.1b2 (beta)

- Sidebar help: new help dialogs (with graphics) for Presence, When present, Battery automation, Dashboard/card style,
  Gestures and buttons, Photos (time of day) and Remote maintenance; Hardware help covers the camera and which rows
  each device type has; every hardware row has an info tooltip (NSPanel Pro Gen2: relays unlocked via adb).
- Displays without a relay (NSPanel Pro Gen1, tablets): the thermostat card says so instead of offering a switch.
- Page help lists presence, battery automation and the camera and explains that cards depend on the device.
- Set up display: adb instructions for Shelly Wall Display, Sonoff NSPanel Pro Gen1/Gen2 and Android tablets.
- All new texts in 7 languages.

## 2.4.1b1 (beta)

- Sonoff NSPanel Pro 86 Gen2: both relays as switches (with app 2.48b2). Their nodes (`/sys/class/st_relay/relay1|2`)
  are root-only after every boot; the integration makes them writable via adb at setup and whenever the panel
  connects. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Switch to the original interface (eWeLink, tablet launcher): HA Panel no longer comes back on its own. The app
  (2.48b2) now knows the original home screen and hands over to it when Android starts HA Panel as home (e.g. while
  the eWeLink launcher restarts). Switch once more after updating. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.4.0 (2026-12-07)

Stable release of 2.4.0b1–2.4.0b5 plus the card style (with app 2.47):

- Card style per display (Display › Dashboard › Card style): *Standard* as in Home Assistant or *M3* (entity badges
  in the `m3-badge` look, more-info as the M3 detail sheet). Offered only when M3 Cards are installed as a dashboard
  resource; also available as a select entity.
- Presence (HP-118): per display, presence/occupancy/motion sensors, people, devices, areas, floors or labels picked
  with Home Assistant's target picker (with "Exclude target"). Main purpose: live activities and badges only while
  someone is there; screen actions on absence/return are optional (default "nothing"). Device trackers/helpers in an
  area no longer count (router trackers are always home); the screen setting now applies "while someone is there".
- Battery automation (HP-117): control charging via Automatic / Device / Outlet. Device = the display stops and starts
  Android's own charging (needs a writable kernel charging switch, usually root); the outlet is optional.
- Live badges (HP-116): "show live activity as badge right away" and "live badges in the screensaver".
- Automatic dashboards: the *simon42 M3* strategy works on the display.
- Dashboard check: `custom:m3-popup-card` hashes count as pop-up targets.
- App 2.47: HA frontend 2026.12 cards/options (#31) and clock-weather-card 3.2.0 (#32).

## 2.4.0b5 (beta)

- Presence (HP-118): the card moved to *System*; "live activities and badges only when present" is now in the *Live
  badges* card, the screen actions (absence/return) are under *Screen*. Sensors are picked with Home Assistant's own
  target picker (like triggers/conditions in automations): search by name, device, area in any order; devices,
  areas, floors and labels count with their presence/occupancy/motion sensors, and single sensors can be removed by
  excluding them ("Exclude target", HA 2026.12). Existing settings (entities + area) are taken over.

## 2.4.0b4 (beta)

- Dashboard check: hashes of `custom:m3-popup-card` count as pop-up targets, so links to them are no longer reported
  as missing.
- App 2.47b3: HA frontend 2026.12 cards and options (timer-list, gas-sankey, gas-flow-sankey, combine_sources, gauge
  color, bar-gauge segments/severity, fan-speed buttons) and clock-weather-card 3.2.0 (weather_animation).

## 2.4.0b3 (beta)

- Battery automation (HP-117): new "control charging via" Automatic / Device / Outlet. Device = the display stops and
  starts Android's own charging (app 2.47b2; needs a kernel charging switch, usually root). The sidebar shows whether
  the display can do it. The outlet is optional. Turning the automation off re-enables charging on the device.
- Presence (HP-118): main purpose is now "live activities and badges only when someone is there"; screensaver/screen
  actions on absence/return default to "nothing".

## 2.4.0b2 (beta)

- Presence (HP-118): per display, pick presence/motion sensors, people or an area. When nobody is there the display
  shows the screensaver or turns the screen off (after a delay), and wakes again when someone returns. Live activities
  can be limited to presence: automations just send them to all displays, each display decides (app 2.47).
- Battery automation (HP-117): displays with a battery switch a plug (switch, input_boolean, light) on at ≤ 20 % and
  off at ≥ 80 % (adjustable); if the display stays disconnected for 10 min, the plug is turned on.
- Live badges (HP-116): new options "show live activity as badge right away" and "live badges in the screensaver"
  (tap keeps the screensaver or ends it).

## 2.4.0b1 (beta)

- Automatic dashboards: the *simon42 M3* strategy (simon42 dashboard rendered with M3 Cards) works on the display;
  its summary cards are drawn like the original simon42 ones.

## 2.3.0 (2026-12-07)

Stable release of 2.3.0b1 (with app 2.44):

- Automatic dashboards (Grafit): calendars, to-do lists and the weather forecast reach the cards on the display
  (agenda, *Termine* view, home card); the media card lists every player.
- The Grafit cards no longer show up as "cannot display" findings (app 2.44).

## 2.3.0b1 (beta)

- Automatic dashboards (Grafit): calendars, to-do lists and the weather forecast now reach the cards while they
  render (agenda, *Termine* view, home card); requests of one round run in parallel. Needs app 2.44b1 for the rest
  of the Grafit look.
- Grafit media card lists every player.

## 2.2.3 (2026-12-07)

Stable release of 2.2.3b1–2.2.3b3:

- New action **Android settings** per display (sidebar *Now*, optionally a button entity). ([HA-Panel#28](https://github.com/chochb/HA-Panel/issues/28))
- Switch back to the original interface also outside Shelly: NSPanel Pro → eWeLink, Android tablets → previous home
  screen / HA Companion (System › Remote maintenance). ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Findings of automatic dashboards are listed under *System › Diagnostics*; the *Issues* badge is no longer red for them.
- Display tabs show the area only if it is unique. ([#22](https://github.com/chochb/HA-Panel-Integration/issues/22))
- App source defaults to the official GitHub releases.
- Sonoff NSPanel Pro 86 Gen2: name and manufacturer in the device registry.

## 2.2.3b3 (beta)

- Automatic dashboards (Overview, strategies): their findings were only a number. The sidebar now lists them under
  *System › Diagnostics* and explains why there is no repair (the dashboard can't be edited); the *Issues* badge is no
  longer red for them. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.2.3b2 (beta)

- Switch back to the original interface now also outside Shelly: **Sonoff NSPanel Pro** → eWeLink, **Android
  tablets** → the Android home screen used before HA Panel, then the HA Companion app (if installed). Sidebar HA Panel
  › System › Remote maintenance › *Switch to …*; HA Panel stays installed and rests until you switch back.
  ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.2.3b1 (beta)

- New action **Android settings** per display (sidebar HA Panel › *Now*, optionally also as a button entity): opens the
  standard Android settings on the display (via the app from 2.43b1, otherwise via adb). ([HA-Panel#28](https://github.com/chochb/HA-Panel/issues/28))
- Configuration page: the display tabs show the area only if it is unique; with several displays in one area the
  device name as set in Home Assistant. ([#22](https://github.com/chochb/HA-Panel-Integration/issues/22))
- App source: without an own setting the app comes from the official GitHub releases, the options show that URL
  prefilled. A source cleared on purpose still means "files by hand". ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))
- Sonoff NSPanel Pro 86 Gen2: name and manufacturer in the device registry (app 2.43b1 profile), same setup rights
  as Gen1. ([HA-Panel#15](https://github.com/chochb/HA-Panel/issues/15))

## 2.2.2 (2026-12-07)

Stable release of 2.2.2b1.

## 2.2.2b1 (beta)

- Dashboard repairs only count displays that are connected or were seen within the last hour. An old, no longer
  connected display entry (e.g. a replaced device or a test emulator) no longer keeps a repair with findings for its
  outdated app version.

## 2.2.1 (2026-12-07)

Stable release of 2.2.1b1: app updates show release notes that were added to a release later.

## 2.2.1b1 (beta)

- App updates: release notes that were added to a release later (same APK) now reach Home Assistant – the update
  dialog no longer stays without a changelog. App 2.43 and later fill the notes from the app CHANGELOG.

## 2.2.0 (2026-12-06)

Stable release of 2.2.0b1 (app 2.40 recommended); docs: NSPanel Pro Gen1 without relays.

## 2.2.0b1 (beta)

- Sonoff NSPanel Pro (app 2.40b1, HA-Panel#15): device names „Sonoff NSPanel Pro 86“ and new „Sonoff NSPanel Pro 120“
  (Gen1, both without relays: the relay switches of earlier betas disappear), proximity threshold also on the 120.
  NSPanel Pro 86 Gen2 runs as a generic display until a hardware report gives its relays.

## 2.1.3 (2026-12-06)

Stable release of 2.1.3b1.

## 2.1.3b1 (beta)

- Device names: Wall Display X1i (Cally) and X1 (Dayna) now show their Shelly names in Home Assistant instead of the
  Android code name (GitHub #16). Found with the new emulator test environment.

## 2.1.2 (2026-12-06)

Stable release of 2.1.2b1 (app 2.38 recommended).

## 2.1.2b1 (beta)

- Dashboard check: a panel view with a single card is no longer a warning (HA shows only that card, the display looks
  the same). With app 2.38b2 the Overview's sidebar and the `view_columns` condition count as supported, so the
  Overview has no findings anymore.

## 2.1.1 (2026-12-06)

- Camera motion: no camera entities on Shelly Wall Displays (the X2 reports a camera to Android although it has none
  usable); existing ones are removed. On tablets the camera can be deselected like the sensors (sidebar › functions).

## 2.1.0 (2026-12-06)

Stable release of 2.1.0b1 (needs app 2.37). Camera motion is **experimental**: not yet tested on a tablet with a camera,
reports welcome.

## 2.1.0b1 (beta)

Needs app 2.37b1 for the new entities.
- **Camera as motion sensor** (tablets with a camera; step 1 of replacing Fully Kiosk): switch „Camera motion“
  (off by default, opt-in per display), binary sensor „Motion“, number „Motion sensitivity“ (1–100) and sensor
  „Illuminance (camera)“ from the exposure. Detection runs on the tablet, no image is sent to HA. Created only when the
  app reports a camera; Shelly displays get nothing new.
- Install/update grants the camera permission (the camera still stays off until switched on).

## 2.0.1 (2026-12-06)

Stable release of 2.0.1b1 (app 2.36 recommended for the X1i).

## 2.0.1b1 (beta)

- Shelly Wall Display X1 / X1i (Android 11): the Shelly navigation (back arrow and logo) no longer stays on top of
  HA Panel. Installing or updating the app takes away Stargate's permission to draw over other apps; switching back to
  Stargate or uninstalling restores it (#15, cause and fix found by @deichy).

## 2.0.0 (2026-12-06)

Stable release of 1.4.0b1–1.4.0rc1 (needs app 2.35). The version jumps to 2.0 for the size of the change:
- **Automatic dashboards:** the HA Overview, Areas, Map, simon42, Grafit and other strategy dashboards. The
  integration runs the strategy's own code in an embedded V8 (`mini-racer`; on Home Assistant OS a matching build is
  fetched once) and sends the finished views to the displays; recomputed in the background on registry changes, pushed
  only on real changes. View and section strategies inside normal dashboards are expanded too.
- *Overview* can be chosen as the dashboard of a display; its summary tiles open the HA pages Lights, Climate,
  Security, Maintenance and Energy.
- simon42 and Grafit custom cards are handed to the app as data (entities, tiles, headings, HTML regions) and drawn
  natively, with live updates.
- Sidebar: *Preloaded pages* per display (Dashboard › Advanced; automatic or 0–16).
- Dashboard check: automatic dashboards raise no repairs (they cannot be edited); links to HA settings pages, relative
  links, HA pages and HA-internal buttons are judged correctly.
- Switch to Shelly Stargate and Factory reset only on Shelly Wall Displays (hidden and refused on Android tablets and
  the NSPanel Pro); uninstall there just removes the app.
- Docs: automatic dashboards with compatibility list; device table with Android tablets.

## 1.4.0rc1 (beta)

- Check of automatic dashboards: links to HA settings pages (e.g. device pages, automations) and HA-internal buttons
  ("assign device") are no longer counted; they cannot be changed and the display shows the cards anyway. The
  Overview went from about 200 findings to 3.
- Switch to Shelly Stargate and Factory reset only on Shelly Wall Displays: hidden (and refused) on Android tablets
  and the Sonoff NSPanel Pro. Uninstall there just removes the app; it no longer tries to make Stargate the home
  screen.
- Docs: device table lists Android tablets (reported working, battery sensor) and the NSPanel Pro as experimental.

## 1.4.0b9 (beta)

- Preloaded pages: up to 16 (app 2.35b8; older apps cap at 8).
- Automatic dashboards (Overview, strategies) no longer raise repairs: they cannot be edited, the findings stay in
  the sidebar check.
- Check: relative links ("areas-kitchen"), links with "?…" and links to HA pages (Lights, Climate, Security,
  Maintenance, Energy, Overview) or other dashboards count as supported from app 2.35b4; the internal "hp" data of
  automatic cards is no longer reported as an unknown option.

## 1.4.0b8 (beta)

- Sidebar: new setting "Preloaded pages" (Dashboard › Advanced): how many sub pages the display builds ahead
  while idle (Automatic or 0–8). Needs app 2.35b7.

## 1.4.0b7 (beta)

Needs app 2.35b4:
- Overview: the summary tiles open their pages (Lights, Climate, Security, Maintenance, Energy). The integration
  computes these HA pages like dashboards.
- Dashboard check: an automatic dashboard that could not be computed is no longer reported as "strategy dashboards
  are not supported".

## 1.4.0b6 (beta)

- Fix: automatic dashboards failed with `Error: missing chunk 93513.undefined.js`. The strategy module is in several
  frontend chunks, one of them belongs to another entry point; the integration picked one at random. It now only uses
  chunks the frontend runtime can load.

## 1.4.0b5 (beta)

- Fix attempt: automatic dashboards failed with `Error: missing chunk` on some installations. A chunk the frontend
  runtime asks for is now also found with a path or query around its name, and the log names the chunk and the
  frontend folder when it is really missing.

## 1.4.0b4 (beta)

Needs app 2.35b3 for the new cards:
- Grafit: the cards run in the engine and send their regions, actions and watched entities to the panel, which draws
  them natively.
- Live cards: the engine keeps its context and pushes only the changed cards (`dashboard_live`) when a watched entity
  changes (debounced, at most once a second, plus a tick every minute for clocks).
- State words like the browser (backend translations, units, number format).
- Automatic sections: normal dashboards with view or section strategies (common controls, device, entities) are
  expanded too.

## 1.4.0b3 (beta)

- Fix: automatic dashboards did not load on Home Assistant OS (`Error loading shared library ld-linux-x86-64.so.2`):
  the JavaScript engine is the glibc build there. The integration now fetches a real musl build once
  (mini-racer 0.12.4 plus `libatomic`, stored in `/config/.hapanel_engine`).

## 1.4.0b2 (beta)

- Fix: automatic dashboards failed on HA 2026.12 (internal connection needs the new `remote` argument).
- Dashboard check: automatic dashboards (Overview, strategies) are checked with their computed views instead of
  being reported as unsupported.
- *Overview* is only offered to displays with app 2.35 or newer.
- Fix: dashboard check failed with `'superfluous'` when the app sent a card spec without that key.

## 1.4.0b1 (beta)

Automatic dashboards (needs app 2.35b1):
- The Overview (`home`) and strategy dashboards (Areas, Map, original states, custom strategies such as simon42) now
  work on the panels. The integration runs the dashboard's own strategy code in an embedded JavaScript engine
  (no browser) with the display user's rights and sends ready views to the panel.
- Background refresh: after changes to devices, areas, entities, labels or dashboards (and every 15 minutes) the
  dashboards are computed again; panels reload only when the result really changed.
- Custom cards of simon42 (summary, lights group, covers group): the integration takes their entity lists, tiles and
  texts from simon42's own code, the app draws them natively.
- *Overview* can be chosen as the dashboard of a display.
- New requirement: `mini-racer` (embedded V8).

## 1.3.0 (2026-12-05)

Stable release of 1.3.0b1 (needs app 2.34):
- Buttons and gestures freely assignable per display: open a view, open another dashboard temporarily (back on
  start page, screensaver or wake), toggle an entity, app functions, scripts; the event to HA is always sent too.
- Hardware buttons (Blake/Cally), the power button (short press = screen on/off) and the Shelly input (`input_1`)
  can be assigned in the sidebar.

## 1.2.0 (2026-12-05)

Stable release of 1.2.0b1–1.2.0b2 (needs app 2.33):
- Screensaver clock like the clock card: date inside the clock (weekday, day, month, year), more dial styles, round
  background for analog clocks.
- Weather photos: switch *Forecast image* (off by default); Pixabay up to 60 photos per search.

## 1.2.0b2 (beta)

- Screensaver clock like the clock card: date inside the clock (weekday, day, month, year; order from the language),
  more dial styles (numbers rotated, Roman upright). *Background* on an analog clock is now a round disc behind the dial
  only, without the square tile (needs app 2.33b3).
- Weather photos: new switch *Forecast image* (off by default). The forecast photo used to rotate in automatically
  with *After a time*.

## 1.2.0b1 (beta)

- Pixabay weather photos: up to 60 instead of 20 matching photos per search (more variety, fewer repeats).

## 1.1.0 (2026-12-05)

Stable release of 1.1.0b1–1.1.0b4 (needs app 2.32):
- Screensaver time of day in 6 steps by sun elevation; *On time-of-day change* now also for own photos (subfolder or
  file names), Pixabay searched per step with fallback to morning/evening; *Test time of day*.
- Experimental Sonoff NSPanel Pro 86 (Gen1): device name, proximity threshold, install rights; diagnostics download
  with hardware report (no addresses or keys).

## 1.1.0b4 (beta)

- Screensaver time of day in 6 steps by sun elevation: dawn twilight (−6…0°), sunrise (0…8°), day, sunset, dusk
  twilight, night (needs app 2.32b4). Applies to own photos (folder/file names), Theme and Pixabay weather photos;
  if a fine step has no photos, the coarser morning/evening is used. *Test time of day* offers all 6 steps.

## 1.1.0b3 (beta)

- Screensaver › Photos (Weather, Theme, Own): new *Test time of day* (morning, day, evening, night) – the display shows
  the images for that time of day for 2 minutes while the screensaver runs, like *Test weather* (needs app 2.32b3).

## 1.1.0b2 (beta)

- Screensaver › Own photos: the trigger *On time-of-day change* is now offered here too. Photos then match the time
  of day at your location (sun elevation): subfolders or file names with morning, day, evening or night (needs app
  2.32b2). See the wiki page *Screensaver*.

## 1.1.0b1 (beta)

- Experimental support for the Sonoff NSPanel Pro 86 (Gen1, needs app 2.32b1). Not yet tested on a real unit –
  device reports welcome:
  - Device name "Sonoff NSPanel Pro", relays, light sensor and proximity like on the Shelly displays.
  - New number *Proximity threshold* (5–500): how far the reflectance must rise above the learned resting level.
  - Installation sets the rights the panel needs (system brightness) and disables NSPanel Pro Tools if installed.
- Diagnostics download (device page › *Download diagnostics*) with a hardware report of the display: sensors,
  backlight/LED/GPIO/input nodes, home apps. No IP/MAC addresses, keys or tokens – safe to attach to an issue.

## 1.0.0 (2026-12-05)

First stable major release – HA Panel is no longer a pre-release on Shelly Wall Displays (X2, X2i, XL).
Same code as 0.64.0; new documentation:
- READMEs (EN/DE) with real screenshots from our displays: themes light/dark, live activities and live badges,
  pop-ups, screensaver with moving weather, settings on the display and in the sidebar, overview of the cards.
- Supported devices table: X2, X2i, XL tested; X1 and X1i compatible but not tested yet (device reports
  welcome); Sonoff NSPanel Pro coming soon.
- Voice typing with the keyboard microphone key documented.

## 0.64.0 (2026-12-05)

Stable release of 0.63.0b1–0.64.0b1:
- Screensaver photos restructured: one source (Weather, Theme, Own, Image entities), Pixabay themes with
  multi-select, combinable image-change triggers (time, time of day, weather), moving weather effects as a switch,
  "Test weather"; drawn "Animated" style and random picsum photos removed.
- Settings panel with one consistent way of operating: segment buttons for short choices, indented dependent
  options, one feedback notice at the bottom, red confirmed restart buttons, lists with ✕ / Add. *Screen* and
  *Screensaver* merged into one section; *Time until screensaver* is in the *Screensaver* card.
- Battery sensor and charging binary sensor for devices with a battery (needs app 2.30).
- Fixes: screensaver clock settings open again; Pixabay key messages visible. Details in the beta entries below.

## 0.64.0b1 (beta)

- Settings panel: *Screen* and *Screensaver* are now one section *Screen* – timing, wake-up and brightness on the
  left, screensaver and photos on the right. *Time until screensaver* moved into the *Screensaver* card (with its
  on/off switch); the card menu of *Screensaver* now resets/copies this time, *Timing* no longer touches the
  screensaver. Old links to `#saver` open *Screen*.
- Fixed: the screensaver clock settings did not open (since 0.63.0b5).

## 0.63.0b9 (beta)

- Settings panel: one consistent way of operating every card. Short choices with 2–3 values (theme mode,
  light/dark source, update channel, photo source, layout, fit, clock type …) are small segment buttons; long
  lists stay drop-downs. Dependent options are indented directly below their parent.
- Feedback for every action as a short notice at the bottom of the page (errors stay longer); the waiting window
  only appears when the display takes longer than about a second. The Pixabay key message is now visible.
- Screensaver on/off only in the header of the *Screensaver* card (no longer duplicated under *Screen › Timing*).
- Restart buttons read "Restart", are red and ask for confirmation; deleting a gesture asks for confirmation.
- Lists use ✕ to remove and "Add" to add (media folders now open in a dialog); live badge pages use the same
  multi-select as photo motifs; time fields and free-text fields (image URL, dashboard page) match the other
  controls, text fields get a Save/Delete button.

## 0.63.0b8 (beta)

- Battery sensor and charging binary sensor for devices with a battery, e.g. Android tablets (needs app 2.30b7).
  Displays without a battery (Shelly Wall Displays) get no battery entities
  ([HA-Panel #8](https://github.com/chochb/HA-Panel/issues/8)).

## 0.63.0b7 (beta)

- Screensaver weather photos: "Test weather" shows photo and weather animation for a chosen condition for two
  minutes while the screensaver is running (needs app 2.30b6).

## 0.63.0b6 (beta)

- Pixabay API key: the button shows "Save" once a new key is typed and "Delete" when a key is stored.

## 0.63.0b5 (beta)

- Screensaver clock on photos: no background by default; new option "Background" in the clock editor turns the
  tinted area back on (needs app 2.30b5).
- App 2.30b5: the configured home page is shown again while the screensaver is running.

## 0.63.0b4 (beta)

- Sidebar windows (card menu, help, editors) were unreadable with themes that use light text in light mode (e.g.
  visionOS): the window background now follows the theme's text colour instead of the HA dark mode.

## 0.63.0b3 (beta)

- Weather photos from Pixabay: several motifs at once (multi-select; needs app 2.30b4).

## 0.63.0b2 (beta)

Needs app 2.30b3.
- Theme: several topics at once (multi-select).
- Photo change triggers combine freely: after a time, on a time-of-day change (Weather, Theme) and on a weather
  change (Weather). With Theme, "on time-of-day change" also picks photos that match morning, day, evening or night.
- Existing "on weather or time-of-day change" becomes both triggers without timer; "no change" becomes no trigger.
- Sidebar layout rule: a card's main choice is a segmented control at the top, below it only the options of that
  choice; dependent values sit indented directly under their switch. Applied to Screensaver, Photos, Thermostat ›
  Schedule (source), Screen › Timing and Brightness (light thresholds no longer under Advanced).

## 0.63.0b1 (beta)

Screensaver photos restructured (needs app 2.30b2):
- One photo source per display, chosen at the top of the Photos card: Weather, Theme, Own or Image entities.
- Theme (new): Pixabay photos on a topic (nature, landscape, mountains, sea, forest, flowers, city, sky), independent
  of the weather, with the same filters and "Doesn't fit" as the weather photos. Replaces "Random photos (Internet)"
  (picsum.photos).
- Image entities as their own source: up to 8 image/camera entities, rotating or as a grid, refresh interval, fill or
  show whole.
- Weather: "Moving weather" is a switch; the drawn "Animated" style is removed.
- Existing settings are migrated automatically (random photos → Theme, Animated → photos with moving weather).

## 0.62.0 (2026-12-05)

Stable release of 0.61.0b1–0.62.0b3:
- Sidebar and Home Assistant dialogs in English, Deutsch, Français, Nederlands, Español, Italiano and Polski, with a
  Language selector in the sidebar. Contributed by @jf2020 (#12); translations generated with AI, corrections welcome.
  One translation file per language, see README › Settings language.
- Card menu (reset to defaults, apply to other displays), screensaver editor windows like HA card editors, Pixabay
  weather photos, gesture builder, Overview with dashboard and theme. Details in the beta entries below.

## 0.62.0b3 (beta)

- Sidebar and Home Assistant dialogs (setup, options, entity names, repairs, dashboard check) now also in Dutch,
  Spanish, Italian and Polish; setup/repairs also in French. AI translations, corrections welcome.

## 0.62.0b2 (beta)

- Sidebar settings in English, French or German: new **Language** selector (Automatic follows the Home Assistant
  profile, fallback English), saved per browser and HA user. Contributed by @jf2020 (PR #12); translations were
  generated with AI and are open for corrections.
- One translation file per language (`custom_components/hapanel/frontend/i18n/<code>.json`), loaded on demand. New
  languages can be added with a single file, see README › Settings language.

## 0.62.0b1 (beta)

- Same as 0.61.0b10. New version number because HACS sorted 0.61.0b10 below 0.61.0b9.

## 0.61.0b10 (beta)

- Settings page: the "Appearance" area is merged into "Overview" (dashboard and theme card); Live badges moved to
  "Features".

## 0.61.0b9 (beta)

- Screensaver settings windows rebuilt like the card editors: Home Assistant entity pickers, collapsible sections
  (content, appearance, layout); one row per content with a summary in the main card.
- Pixabay weather photos: motif choice (landscape, sky, city, forest); stricter filtering (no composites, animals,
  buildings outside "city", no moon/stars/sun when it is overcast or raining); up to 3 result pages for rare cases
  such as cloudy nights.
- "New photo" and "Doesn't fit" buttons; a photo marked as not fitting is never shown again.

## 0.61.0b8 (beta)

- Screensaver settings: clock, weather, info entities and media players each have a "Settings" window (content,
  appearance, position and size); the large layout preview card is gone.
- Screensaver photos: new option "Backdrop" – tinted tiles behind clock and texts (default), soft gradient, or none.

## 0.61.0b7 (beta)

- Pixabay weather photos match better: separate searches for night, and results are filtered by their tags (weather
  and time of day must fit; no people, space, aurora or storm photos unless it storms).

## 0.61.0b6 (beta)

- Repairs: badge options the app marks as without effect are reported as such instead of "unknown"; button-card
  `protect` in actions and button-card `styles` objects are no longer reported (with app 2.29b6).

## 0.61.0b5 (beta)

Needs app **2.29b5**.
- Weather photos: **Pixabay replaces Pexels** as optional source. Enter your own free Pixabay API key (checked on
  saving, kept in HA). As Pixabay requires, search results are cached for 24 h and images are not hotlinked: HA
  downloads each photo on first use, keeps up to 300 locally (`<config>/hapanel/pixabay`) and serves them to the
  displays. The photographer is credited in the caption. A saved Pexels choice switches to Pixabay.

## 0.61.0b4 (beta)

Needs app **2.29b4** for Pexels photos.
- Screensaver weather photos can come from Pexels (screensaver › Photos › advanced › Photo source). Enter your own
  free Pexels API key; it is checked on saving, kept in HA and only used by the integration. Results are cached for
  12 h per search; without a valid key the HA Panel photos are used. The photographer is credited in the caption.

## 0.61.0b3 (beta)

- Gestures: script and entity are picked with the HA entity picker inside the editor; picking no longer closes the
  editor without saving. The action *service* is removed (existing ones are dropped).

## 0.61.0b2 (beta)

Needs app **2.29b1** for the new features.

### Gesture builder (HP-108)
- New card *Gestures* under Features: create gestures and combinations step by step (tap, long press, swipe,
  from an edge; 1–3 fingers; up to 12 steps) and assign an action: event only (entity *Gesture* for
  automations), open entity (like notifications: its page if it is on the dashboard, otherwise a pop-up),
  run a script, call a service with data, or an app function (screensaver, screen off, home, settings,
  reconnect, restart).
- Stored per display, sent to the app (`set_gestures`); changes made in the app come back
  (`hapanel/device/gestures`). Card menu: reset and copy to other displays.

### Screensaver layout (HP-110)
- New card *Layout*: position (3×3 grid) and size for clock, date, weather, infos and playback, with a
  schematic preview (tap an item, then its new place). Same position stacks; nothing overlaps.
- Clock options like the HA clock card: time format; analog face, ticks, border, second hand motion.
- Infos and playback (advanced): which parts to show (icon, name, state, last changed; title, artist,
  album, app).

### Dictation (HP-106)
- WebSocket `hapanel/device/dictate`: the display streams microphone audio, the preferred Assist pipeline
  runs speech-to-text only and the text goes back as `dictate_event`.

## 0.61.0b1 (beta)

### Sidebar: card menu
- *⋮* on the cards Timing, Wake, Brightness, Screensaver, Photos, Infos and playback, Live badges and Voice assistant.
- *Reset to defaults*: the card's settings go back to the values of a new setup (with confirmation).
- *Copy to other displays*: pick displays; settings a display does not have or that are unavailable are skipped and listed.
- WebSocket `hapanel/config/card` (`reset` / `copy`).

## 0.60.0

Sidebar redesign, stable release of 0.60.0b2–b8:
- Section tabs (Overview, Screen, Screensaver, Thermostat, Appearance, Functions, System), *Advanced* per card, uniform controls.
- Thermostat in its own section with a save bar.
- Status pills above every section with *Open device*.
- Help overlays with diagrams, effect hints per card, view options (help icons, entity switches).
- Entity pickers and live-badge page selection as overlays.
- *Reset ignored findings* only when something is ignored; also restores repairs ignored in HA.

## 0.60.0b8 (beta)

- Fix: overlay background was transparent in b7 (invalid CSS); now solid base plus theme colour.

## 0.60.0b7 (beta)

- Overlays stay opaque with translucent themes (theme colour over a solid light/dark base, blurred backdrop).

## 0.60.0b6 (beta)

- *Reset ignored findings* also shows repairs again that were ignored in HA under *Repairs*.
- The sidebar shows the button only when something is ignored for the display's dashboard, with the count.
- Overlays (entity search, help) use the opaque dialog background instead of the card background (unreadable with translucent themes).

## 0.60.0b5 (beta)

### Sidebar: help, effects and pickers (HP-111)
- Status pills are back above every section (connection, versions, memory, CPU, findings); *Open device* jumps to the HA device page.
- *?* in the header opens a help overlay: page overview with a diagram, section list and view options
  (*Help at the settings* on/off, *Entity switches* on/off), link to the wiki.
- Tapping a card's info icon opens a large help overlay with diagrams (timeline, wake sources, brightness curve,
  thermostat hysteresis, schedule, badge position).
- Cards show what the current settings do (screen timing, wake, brightness, saver, thermostat, live badges).
- Entity selection (saver weather, info entities, media players) is a button opening an overlay with search.
- Live badges: *Show on* opens a small overlay instead of expanding the card; *Sort in* has a help text.
- Overview: the *Status* card is reduced to *Update* (the rest is in the pills).

## 0.60.0b4 (beta)

### Sidebar: thermostat section
- Own section *Thermostat* (`#thermostat`) with the cards *Thermostat* (relay, sensor, away, switching threshold),
  *Temperatures* (presets, default outside blocks), *Schedule* (always open) and *Copy to other displays*.
- *Save* / *Discard* sit in a bar at the bottom while thermostat changes are unsaved, as in HA editors.
- *Functions* keeps voice assistant and hardware.

## 0.60.0b3 (beta)

### Sidebar: consistent controls
- Every value sits right-aligned in the same width: selects, entity pickers, page list, numbers (unit inside the
  field, also thermostat presets and voice sensitivity).
- Every action is an outlined button of the same width (*Install*, *Run*, *Open*, *Remove* …); red = cannot be
  undone. Only card footers (thermostat *Save*) use a filled button.
- The *entity* symbol is a round icon in its own column; cards that use it keep that column free in every row.
- Sub-options (start page, light/dark source) are indented rows instead of grey boxes; *Schedule*, *Copy to other
  displays* and *Advanced* use the same fold style.

## 0.60.0b2 (beta)

### Sidebar settings page
- Sections as a second tab row: *Overview*, *Screen*, *Screensaver*, *Appearance*, *Functions*, *System*
  instead of all cards on one page. The last section is remembered; `#screen`, `#saver` … link directly.
- *Overview*: status (connection, versions, update, findings), *Now* (display, screensaver now, restarts) and a
  short summary per section.
- *Screen*: cards *Timing* (screensaver on/off and time, turn off automatically, time until off), *Wake* and
  *Brightness*. *Screensaver*: content, photos, info and media as separate cards.
- Rarely used settings under *Advanced* at the bottom of each card (lux thresholds, seconds/date, transitions,
  title bar/zoom, badge row/position, voice sensitivity/sound).
- Settings that have no effect are hidden instead of locked (e.g. *Time until off* without auto-off).
- *System*: updates, diagnostics (was the badge row), remote maintenance (adb, device page, Stargate) and a red
  danger zone (uninstall, factory reset). The status badges at the top are gone.

## 0.59.0 (2026-12-01)

Changes since 0.58.0, including the betas 0.59.0b1–b6.
New screen logic, needs app **2.28**. See [Screen control](docs/wiki/Screen.md).

### Breaking
- Removed: select *Screen state*, buttons *Wake screen* / *Put screen to sleep*, switches *Screen saver enabled*
  and *Wake on proximity*. Automations using them must switch to the light *Screen* and the switch
  *Screensaver*.

### Screen
- Light *Screen* = display: on while dashboard or screensaver is visible; on from off shows the dashboard, off
  turns the screen off.
- New switch *Screensaver* (only when the screensaver is enabled): on shows and holds it (no auto-off, comes
  back after a touch), off shows the dashboard.
- Both controls are entities by default; the sidebar can turn the entity off per display.
- Sidebar: *Turn off automatically* (was *Screen saver enabled*), *Time until off*, *Proximity* and new
  *Notification*: nothing / screensaver / dashboard. Help texts for every setting.
- Attributes `ausloeser` (cause of the last change), `gehalten`, `bildschirmschoner`.

### Dynamic badges
- Sidebar card *Live badges* per display: on/off, add a badge row, pages (dropdown, all or selected), position;
  needs app 2.28 (b2, b4–b6).

### Fixes
- Beta channel: the newest pre-release is found even when GitHub lists the latest stable release first (b3).
- Sidebar: info tooltips no longer jump to the top-left corner after the page refreshes (b5).

## 0.58.0 (2026-12-01)

Changes since 0.57.1, including the betas 0.58.0b1–b5. The new display settings need app **2.27**.

### Sidebar page HA Panel
- **Proximity** select (*nothing* / *wake* / *wake and end screensaver*) replaces the *wake on proximity*
  switch; also available as the select entity *Proximity* of the display (b1).
- **Wait dialog:** commands sent to a display (restart app, reboot …) show *sending …* and a success or error
  message (b1).
- **Entity search:** sensors, weather, info entities and media players are picked with Home Assistant's own
  entity picker (search, icons, areas) instead of a long list (b1).
- **Screensaver:** weather image style (photos, photos with moving weather, animated), photo change (after a
  time, on weather or time-of-day change, off), transition (fade, Ken Burns, cut) and its duration (b1, b5).

### Device names and repairs
- Devices still named after the Android codename (Pegasus, Jenna, Blake) are renamed to the Shelly model
  name (b2).
- Repairs and notifications name the display by device name **and area**, e.g. *Living room Shelly Wall
  Display XL*; the thermostat Bluetooth repair uses the HA device name (b1, b3).

### Updates
- Update entities compare beta versions themselves, so 2.27b4 is offered as newer than 2.27b1 (b4).

### Docs
- README: *Add to Home Assistant* buttons (Marketplace/HACS and config flow).
- README and wiki updated for app 2.27 / integration 0.58.0: dynamic badges, weather images, proximity
  action, Bluetooth, cards.

## 0.57.1 (2026-11-30)

- HACS validation without ignored checks; brand images in `custom_components/hapanel/brand/`; weekly run.

## 0.57.0 (2026-11-30)

- Beta channel: **Update channel** (Stable/Beta) per display; app pre-releases found automatically.
