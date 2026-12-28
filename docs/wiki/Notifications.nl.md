# Meldingen, live-activiteiten en live-badges

Stuur berichten, voortgangsbalken, aftellers en kaarten naar een display, zoals naar de Home Assistant Companion-app.

![Een live-activiteit wordt weggeveegd en loopt door als pulserende badge in de badgerij van de weergave](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

**Op deze pagina:** [Snel starten](#quick-start) · [Blueprint](#blueprint) · [Tikken en vasthouden](#tap-and-hold) ·
[Live-activiteiten](#live-activities) · [Live-badges](#live-badges) · [Kaarten](#cards) · [Alle velden](#all-fields) ·
[Op het display](#on-the-display) · [Instellingen](#settings)

<a id="quick-start"></a>
## Snel starten

1. Elk display heeft de actie `notify.hapanel_<display>` (Companion-app-formaat). Gebruik `hapanel.notify` voor meerdere displays of ruimtes.
2. Een eerste bericht sturen:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Voordeur
     message: Er werd aangebeld
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Opnieuw sturen met dezelfde `tag` werkt hem bij; `message: clear_notification` (met de `tag`) verwijdert hem.
4. Zonder YAML: maak een script van de [blueprint](#blueprint).

> [!TIP]
> Automatiseringen voor `notify.mobile_app_*` werken met weinig of geen aanpassingen.

### Typische gevallen

| Als … | dan … |
|---|---|
| de wasmachine draait | live-activiteit met `progress` van zijn sensor, `badge_text: auto` toont de resttijd in de badge |
| er wordt aangebeld | `popup: true` + `card` (camera) opent meteen een pop-up |
| tikken een thermostaat moet tonen in plaats van Meer info | `entity_id: climate.woonkamer` + `card: thermostat` |
| de activiteit het dashboard niet mag bedekken | `badge: true`: ze verschijnt als live-badge |
| hij klaar is | `end_when` beëindigt hem vanzelf, of `message: clear_notification` met dezelfde `tag` |
| niemand in de ruimte is | live-activiteiten wachten onzichtbaar ([Aanwezigheid](Presence.md)) |
| je rust wilt | melding vasthouden › dempen (deze, alle of een tijdje) |

<a id="blueprint"></a>
## Blueprint: meldingen zonder YAML

De integratie installeert zelf de script-blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte**
(*Instellingen › Automatiseringen & scènes › Blueprints*). Maak er een script van: uitvoeren verstuurt, opnieuw
uitvoeren werkt bij, met *Beenden* aan verdwijnt de melding. Tekstvelden accepteren sjablonen, bv. `{{ states('sensor.wasmachine_rest') }}`.

1. Blueprints openen: [Openen in Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Kies de blueprint en tik op **Script maken**.

| Sectie | Velden | Wordt |
|---|---|---|
| Ziel (doel) | displays of ruimtes, *Kennung* | doel, `tag` |
| Inhalt (inhoud) | titel, tekst, pictogram, kleur, belang, blijft staan, verdwijnt na, afbeelding, geluid | `title`, `message`, `notification_icon`, `color`, `importance`, `sticky`, `timeout`, `image`, `sound` |
| Live-Aktivität | als live-activiteit, voortgang uit entiteit, aftellen tot, weergave (balk/badge), eindigt vanzelf bij status, tekst in de live-badge | `live_update`, `progress`, `chronometer`/`when`, `badge`, `end_when`, `badge_text` |
| Tippen und Halten (tikken en vasthouden) | entiteit, kaarttype, kaart, kaartgrootte, kaart meteen tonen, actie bij tikken, actie bij vasthouden | `entity_id`, `card`, `card_size`, `popup`, `tap_action`, `hold_action` |

De sectie *Tasten und Hervorhebung* (knoppen en markering) voegt timerknoppen voor een timernaam, eigen `actions`, de lichtrand en een herhaald geluid toe.

> [!TIP]
> Blueprint weg (bv. verwijderd)? Start Home Assistant opnieuw of [importeer hem hier](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

**Deurbel en vraag:** er komen twee automatiseringsblueprints mee (zelfde plek, *Automatisering maken*):
**HA Panel – Türklingel auf den Displays** wekt de displays en toont de deurcamera met *Öffnen* (start je script)
en *Fertig*; **HA Panel – Frage an die Displays** stelt een vraag met tot drie antwoorden, elk start een eigen script.
Het eerste antwoord op een display sluit hem overal.

<a id="tap-and-hold"></a>
## Wat tikken en vasthouden openen

Eén regel voor banners, live-activiteiten en live-badges: **eerst `tap_action` / `hold_action`, dan de `card`, dan
de `entity_id`** (Meer info).

| Waar | Tikken | Vasthouden |
|---|---|---|
| Banner | `tap_action`, anders `card`, anders de weergave met `entity_id` | `hold_action`, anders het dempmenu |
| Live-activiteit (groot) | `tap_action`, anders `card`, anders Meer info van `entity_id` | `hold_action`, anders het dempmenu |
| Live-badge (*Tikken op een badge: activiteit*, standaard) | klapt de live-activiteit open | `card`, anders Meer info van `entity_id` |
| Live-badge (*Tikken op een badge: entiteit*) | `card`, anders Meer info van `entity_id` | klapt de live-activiteit open |
| Live-badge in de schermbeveiliging | zoals de live-badge; *Tikken in de schermbeveiliging* bepaalt of die blijft | – |

Een kaart zonder `entity_id` werkt ook (app 3.4.5+); eerder opende vasthouden op een badge alleen Meer info.
Mediaspelers en weerentiteiten: zie *Tikken op media/weer* onder [Live-badges](#live-badges).

<a id="live-activities"></a>
## Live-activiteiten

```yaml
action: notify.hapanel_kitchen
data:
  title: Wasmachine
  message: nog 40 min
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
    end_when: {entity_id: sensor.washer_state, state: [off, idle]}
```

- **Voortgang:** `progress` / `progress_max`. **Aftellen:** `chronometer: true` + `when` (tijdstempel, of seconden met `when_relative: true`).
- **Bijwerken:** opnieuw sturen met dezelfde `tag`. **Beëindigen:** `end_when` beëindigt hem vanzelf zodra de entiteit een van
  de statussen bereikt of niet meer bestaat – ook na een herstart van Home Assistant (integratie 3.1.4+); anders
  `message: clear_notification`. Zonder `timeout` en `end_when` eindigt een live-activiteit 8 uur na de laatste update.
- **Balk of badge:** `badge: true` toont hem meteen als live-badge (zonder balk), `badge: false` altijd als balk;
  weglaten = display-instelling *Live-activiteit tonen*.
- Naar alle displays: `hapanel.notify` met alle displays of ruimtes; elk display beslist zelf hoe het hem toont
  (badgemodus, schermbeveiliging, [aanwezigheid](Presence.md)).

<a id="voice-timers"></a>

### Spraaktimers en timers uit automatiseringen

- **Spraaktimers** (*„Zet een pizzatimer op 5 minuten”*, app 3.4.6+) verschijnen vanzelf als live-activiteit op het display waartegen je sprak – zonder automatisering. Pauzeren, tijd erbij en annuleren komen direct aan. Ze volgen dezelfde instellingen (balk of badge, schermbeveiliging, aanwezigheid).
- **Als een spraaktimer afloopt**, stuurt de integratie een live-melding naar het display waarop hij is gezet – alleen ter info, zonder knoppen: afgelopen is klaar (verlengen kan zolang hij loopt). Tikken of wegvegen bevestigt hem; hij verdwijnt dan op alle displays en `mobile_app_notification_cleared` komt één keer met `tag: timer_<laatste 8 tekens van de timer-ID>` – bijv. om een belscript op HomePods of de tv te stoppen. Instellingen: *Timers en live-activiteiten › Timer › Melding bij einde timer* (aan), *Geluid bij einde timer*, *Rinkelen* en *Lichtrand bij einde timer* (uit). Meldt je eigen automatisering afgelopen timers ook, laat daar het display van de timer weg, anders verschijnt hij dubbel.
- **Lopende spraaktimer wijzigen** (app 3.4.6+, integratie 3.2.7+): tik op zijn live-activiteit (balk, uitgeklapte badge of op de schermbeveiliging) voor *+5 min*, *Resterende tijd …* (schuifregelaar, zet de resterende tijd), *Pauze*/*Hervatten* en *Stoppen*. Deze knoppen wijzigen de timer zelf; het event `mobile_app_notification_action` komt zoals gewoonlijk met `tag: voice_timer:<id>`. *Pauze*/*Hervatten* vanaf app 3.4.7, integratie 3.2.8 (ook voor gespiegelde timers van andere displays).
- **Geluid bij einde timer:** *Timers en live-activiteiten › Timer › Geluid bij einde timer* – *Uit*, *Systeemgeluid*, *Wekker* of een van de activeringswoordtonen – drie keer of tot bevestiging. Via het oogpictogram ook als selectie-entiteit van het apparaat, bijv. om het per automatisering uit te zetten als niemand thuis is. Timers gaan ook af bij stille meldingen (*Do not disturb*, *Sleep*); stil per modus: zet het geluid in die modus op *Uit* (integratie 3.2.8, app 3.4.7, zie [Modi](Modes.nl.md)).
- **Timer-helpers** (`timer.*`) die automatiseringen of scripts starten, verschijnen niet vanzelf. Stuur daarvoor een live-activiteit met een eigen `tag` (aftelling met `chronometer: true` + `when`), naar één of meer displays.
- Stuur voor een spraaktimer niet ook nog een live-activiteit – hij staat er dan dubbel.
- Een spraaktimer die op een andere satelliet wordt gezet (bijv. een speaker in een andere kamer), verschijnt niet op het paneel.

<a id="timers"></a>

### Timers zonder spraak, op andere displays en vanuit automatiseringen

Integratie 3.2.7+, app 3.4.6+. Alle timerinstellingen staan in het gebied *Timers en live-activiteiten*, kaart *Timer* (eerder: *Spraak › Weergave*).

- **Eén timerlijst per display (integratie 3.2.8b3+, app 3.4.7b5+, Home Assistant 2026.12+):** elk display heeft een timerlijst (`timer_list.<display>_timers`; in ESPHome-modus die van het ESPHome-apparaat). Dat is de centrale plek voor alle timers: spraak, automatiseringen en scripts (`timer_list.create_timer` met de timerlijst van het display, of `hapanel.start_timer`), gebaar, knop en instellingenpagina zetten hun timers daar, en HA Panel toont ze volgens de instellingen van deze kaart. Timers van het display verschijnen zo ook in timerkaarten en op de telefoon. Net als ESPHome-timers staan ze in het geheugen van Home Assistant (weg na een herstart). Alleen zonder timerlijst of zonder verbinding start de app een lokale timer.
- **Tikken op de timer** (per display): *Knoppen tonen* (standaard: *+5 min*, *Resterende tijd …*, *Pauze*/*Hervatten*, *Stop*), *Kaart als pop-up* (`timer-list`, `custom:m3-timer-card` of een andere kaart van het dashboard met een timerlijst – instellingen van de eerste kaart van dit type), *Pagina openen* of *Meer info* (de timerlijst).
- **Starten zonder spraak:** gebaar- of toetsfunctie *Timer starten* (*Gebaren en toetsen*), of *Timer starten* op de instellingenpagina van het display. Een schuifregelaar kiest de duur.
- **Lokale timers lopen in de app:** ook zonder verbinding met Home Assistant, ze overleven een herstart van de app en zien er precies zo uit als spraaktimers – live-activiteit met *+5 min*, *Resterende tijd …*, *Pauze*/*Hervatten* en *Stop*. De eindmelding volgt de timerinstellingen van het display (melding, geluid, rinkelen, lichtrand).
- **Timers van andere displays tonen:** met deze optie toont een display ook de timers die op andere displays lopen – dezelfde live-activiteit, dezelfde knoppen, met de naam van het display eronder. De knoppen wijzigen de timer waar hij loopt. Bij het einde toont elk display de melding volgens zijn eigen instellingen; bevestigen op één display verwijdert hem overal.
- **Vanuit automatiseringen en scripts:** de actie `hapanel.start_timer` (*Timer starten*) met displays of ruimtes, `duration` en optioneel `name` start dezelfde lokale timer. Sinds integratie 3.2.8b3 komt hij in de timerlijst van het display (zie boven).
- **Gebeurtenis `hapanel_timer_finished`:** volgt wanneer een displaytimer afloopt (lokaal of spraak) met `device_id`, `display`, `timer_name`, `duration` (s), `source` (`local` of `voice`), `timer_id` en `tag` (tag van de eindmelding, voor `clear_notification`).
- **Blueprint *HA Panel – Timer*:** beide delen zijn optioneel. *Timer starten*: een willekeurige trigger (knop, Zigbee-afstandsbediening, tijd) start een timer op de gekozen displays. *Timer afgelopen*: eigen acties (bijv. geluid op speakers), optioneel alleen voor bepaalde displays of timersoorten, daarna de eindmelding na enkele seconden verwijderen.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Live-badges

![Live-badges](../images/wiki/help/badges.nl.svg)

Live-activiteiten zoals de was of afspelen verschijnen als gloeiende balken aan de rand. Weggeveegd worden ze badges in de badgerij van de weergave.

Plaatsing bepaalt waar live-badges tussen bestaande badges verschijnen: ervoor, gecentreerd of erna. Kies alle weergaven of geselecteerde weergaven. Indien ingeschakeld wordt op weergaven zonder badgerij er een aangemaakt, die verborgen is zonder live-activiteit.

<!-- /help:live-badges -->

- **Omhoog, naar rechts of helemaal naar links vegen** maakt van een live-activiteit een badge (half naar links toont nog
  *dempen* en *verwijderen*). Heeft de weergave geen badges, dan verschijnt een badgerij alleen voor de live-badges.
- De rand pulseert zacht in de `color` van de melding. Updates met dezelfde `tag` wijzigen de badge;
  `clear_notification` verwijdert hem.
- **Tekst in de badge** (`badge_text`, app 3.4.5+):

  | `badge_text` | Badge toont | Voorbeeld |
  |---|---|---|
  | niet gezet | pictogram, titel en voortgang | pictogram, „Wasmachine · 60 %” |
  | `auto` | alleen de waarde: resttijd van het aftellen, anders voortgang, anders alleen het pictogram | pictogram, „42 min” / „1:05 h” / „60 %” |
  | `""` (leeg) | alleen het pictogram | pictogram |
  | willekeurige tekst | die tekst | pictogram, „180 °C” |

- **Media en weer:** is `entity_id` een mediaspeler of weerentiteit, dan bepalen `card` (met `popup`) of `clickAction`
  wat tikken opent; zonder hen Meer info. *Tikken op media* en *Tikken op weer* (*Schermbeveiliging* › *Afspelen* /
  *Weer*: kaart als pop-up, pagina of Meer info) gelden alleen in de schermbeveiliging.

Per display in Home Assistant (zijbalk *HA Panel* › display › **Live-badges**):

| Instelling | Opties |
|---|---|
| Live-activiteit tonen | **als balk** (standaard: groot bovenaan, vegen maakt er een badge van) / **als badge** (meteen als badge, verdwijnt als de activiteit eindigt) |
| In de schermbeveiliging | aan (standaard) / uit – lopende live-activiteiten verschijnen als badges bovenaan de schermbeveiliging |
| Tikken in de schermbeveiliging | **schermbeveiliging blijft** (details erboven) / **schermbeveiliging sluiten** (dan details op het dashboard) |
| Eén regel (schermbeveiliging) | uit (standaard) / aan – alle badges op één regel; passen ze niet met tekst, dan alleen pictogrammen (app 3.4.5+) |
| Moduspictogram | pictogram van de actieve modus (bv. Niet storen) links in de badgerij van de schermbeveiliging |
| Badgerij | weergaven, rij op weergaven zonder badges, positie (links / midden / rechts) |
| Tikken op een badge | **activiteit** (standaard: tikken klapt open, vasthouden opent kaart/entiteit) / **entiteit** (omgekeerd) |

In *Schermbeveiliging › Afspelen › Weergave „Speelt nu”* kies je waar live-badges staan terwijl er muziek speelt:
**bovenrand** (standaard), **onderrand** of **onder klok en weer**; klok, weer en hoes maken plaats (app 3.4.5+).
Met [aanwezigheid](Presence.md) kan een display live-activiteiten en badges verbergen zolang er niemand is.

<a id="cards"></a>
## Kaarten in meldingen

`card` neemt een kaart zoals in het dashboard, een lijst kaarten (als stapel) of – app 3.4.5+ – **alleen het
kaarttype**. Een kaart zonder `entity` krijgt de `entity_id` van de melding; zo opent de entiteit als
thermostaatkaart in plaats van Meer info:

```yaml
data:
  tag: heating
  entity_id: climate.living_room
  card: thermostat          # of custom:mushroom-climate-card, tile, …
```

Volledige kaart met camera die meteen opent:

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Voordeur
  message: Er staat iemand aan de deur
  data:
    tag: door
    importance: high
    popup: true             # opent bij aankomst; met timeout sluit hij samen met de melding
    card_size: wide         # normal (standaard), wide, fullscreen
    card:
      type: picture-entity
      entity: camera.front_door
```

<a id="all-fields"></a>
<details>
<summary>Alle <code>data</code>-velden</summary>

| Veld | Effect |
|---|---|
| `tag` | vervangt een melding met dezelfde tag; nodig voor `clear_notification` en live-updates |
| `notification_icon`, `color` | pictogram en kleur van de banner |
| `image` | afbeelding in de banner (HA-pad of URL) |
| `actions` | knoppen (`action`, `title`, `uri`); drukken vuurt `mobile_app_notification_action` zoals de Companion-app |
| `actions` → `behavior: duration` | de knop opent eerst een kleine kaart met een schuifregelaar voor de duur; het event bevat dan ook `duration` (seconden) (app 3.4.6+) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | timerknoppen: nieuwe timer met naam `timer_name` op de `timer_list` van het display (duur uit `duration` van de knop of de schuifregelaar) / alleen bevestigen; de melding verdwijnt op alle displays met dezelfde `tag`, het event komt zoals altijd. Optioneel kiest `timer_entity` de `timer_list` (integratie 3.2.7+) |
| `actions_visible` | `true` toont de knoppen meteen in plaats van bij vasthouden |
| `edge_glow` | `true` of een kleur: de schermrand pulseert zolang de melding open is (niet ingeklapt) |
| `sound_repeat` | geluid _n_ keer (elke 3 s) zolang de melding open is |
| `sticky`, `timeout` | blijft tot wegvegen / verdwijnt na _n_ seconden |
| `importance` / `priority` | `high` klinkt ook als geluid op *alleen belangrijke* staat |
| `sound` | `true` / `false` per melding |
| `sound` | ook een naam: `alarm` (wekker, ca. 3 s) of `blip` / `chime` / `computer` / `robot` / `click` (activeringswoordtonen; app 3.4.6+) |
| `live_update`, `progress`, `progress_max` | live-activiteit met voortgangsbalk |
| `chronometer`, `when`, `when_relative` | live-activiteit met aftellen |
| `badge` | `true` = meteen als live-badge, `false` = altijd als balk; weglaten = display-instelling |
| `badge_text` | tekst in de live-badge: `auto` = alleen de waarde (resttijd, anders %), `""` = alleen pictogram, anders deze tekst; weglaten = titel en voortgang (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.wasmachine, state: [off, idle]}` beëindigt de live-activiteit bij een van deze statussen of als de entiteit weg is, ook na een herstart (integratie 3.1.4+) |
| `tap_action`, `hold_action` | zoals in het dashboard: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; of `clickAction` / `longClickAction` als tekst (pad, `entityId:<id>`, `#pop-up`) |
| `entity_id` (of `clickAction: entityId:<id>`) | entiteit voor tikken/vasthouden: Meer info, of ingevuld in de `card` |
| `card` | kaart, lijst kaarten of alleen het kaarttype (app 3.4.5+); zie [Kaarten](#cards) |
| `card_size` | grootte van de pop-up: `normal` (standaard), `wide`, `fullscreen` |
| `popup` | `true` opent de kaart-pop-up zodra de melding binnenkomt – met `timeout` sluit hij samen met de melding (app 3.3.2b2+) |

Speciale berichten: `clear_notification` (met `data.tag`), `command_screen_on`, `command_screen_off`.
Een melding wegvegen vuurt `mobile_app_notification_cleared`.
Is een display offline, dan bewaart HA de meldingen en levert ze bij het opnieuw verbinden.

`hapanel.notify` neemt displays (`device_id`) of ruimtes (`area_id`) en dezelfde `message`, `title` en `data` als
`notify.hapanel_*`.

</details>

<a id="on-the-display"></a>
<details>
<summary>Op het display: stapel, vegen, dempen</summary>

- Banners verschijnen bovenaan in je thema. Meerdere open **stapelen zoals op iOS**; tik op de stapel om hem uit te
  klappen (aantal, *minder*, *alles wissen*).
- Verborgen live-activiteiten worden live-badges. Met live-badges uit licht bovenaan een **gloeibalk** op (puls, gloed,
  lijn of uit); tik erop of veeg omlaag om ze weer te tonen.
- **Half naar links vegen** voor *dempen* en *verwijderen*. Gewone meldingen: helemaal naar links verwijdert,
  omhoog/omlaag/rechts verbergt alleen. Live-activiteiten: omhoog, rechts of helemaal links klapt ze in tot badge.
- **Houd** een melding (zonder `hold_action`) vast om te dempen: deze, alle lopende, of alle voor 15 min, 1 u, 4 u of tot
  7 uur. Gedempt = geen banner, geen geluid, niet wekken.

</details>

<a id="settings"></a>
<details>
<summary>Instellingen</summary>

Op het display: instellingenpagina › **Meldingen** (positie boven/midden/onder, afstand tot de rand, veegrichtingen,
geluid uit/belangrijk/altijd, bij melding (niets/schermbeveiliging/dashboard, belangrijke wekken altijd), weergaveduur,
stijl van de gloeibalk, testgeluid, live-badges aan/uit, alle weergaven of startweergave, positie).
In HA: schakelaar *Meldingen dempen*, sensor *Meldingen* (aantal open meldingen).

</details>
