# Meldingen, timers en live-activiteiten

Berichten, voortgangsbalken, aftellers en kaarten naar een display sturen, zoals naar de Home Assistant Companion-app. Timers via spraak, gebaar of automatisering verschijnen op dezelfde manier.

![Live-activiteiten op het display](../images/wiki/a/a-live.webp)

1. **Live-activiteit** met voortgang, bijv. de wasmachine; dezelfde `tag` werkt hem bij.
2. **Melding** met tijd; vegen legt hem weg.
3. **Lichtrand** bovenaan, bijv. als een timer afloopt.

![Een live-activiteit wordt weggeveegd en loopt door als pulserende badge](../images/wiki/live-badges.nl.svg)

<a id="quick-start"></a>

## Instellen

![Gebied Live-activiteiten en badges in HA Panel](../images/wiki/badges-setup.nl.jpg)

1. **HA Panel** › display › gebied **Live-activiteiten en badges**.
2. **Live-activiteiten**: balk of badge, tikken, alleen bij aanwezigheid.
3. **Badges in het dashboard**: op welke weergaven en waar in de balk.
4. **Meldingen uit Home Assistant**: kant-en-klare sjablonen voor melding, deurbel en vraag, zonder YAML ([blueprints](#blueprint)).

Het eerste bericht in YAML gebruikt de actie `notify.hapanel_<display>` (meerdere displays of ruimtes: `hapanel.notify`):

```yaml
action: notify.hapanel_keuken
data:
  title: Voordeur
  message: Er werd aangebeld
  data:
    tag: deurbel
    notification_icon: mdi:doorbell
```

Opnieuw sturen met dezelfde `tag` = bijwerken; `message: clear_notification` (met de `tag`) verwijdert hem. Timers hebben een eigen gebied, zie [Timers](#timers).

Automatiseringen voor `notify.mobile_app_*` werken met weinig of geen aanpassingen.

## Typische situaties

| Ik wil … | Zo |
|---|---|
| de resttijd van de wasmachine | live-activiteit met `progress`, `badge_text: auto` |
| meteen de deurcamera als er wordt aangebeld | `popup: true` + `card` (camera), of blueprint *Türklingel* |
| bij tikken een thermostaatkaart in plaats van Meer info | `entity_id: climate.woonkamer` + `card: thermostat` |
| dat de activiteit het dashboard niet bedekt | `badge: true` (live-badge) |
| dat hij vanzelf eindigt | `end_when` met de eindtoestanden |
| een keukentimer zonder spraak | gebaar/knop *Timer starten*, of `hapanel.start_timer` |
| bij aanbellen een weergave of de deurcamera | `hapanel.navigate` of `hapanel.show_camera`, zie [hieronder](#navigate-camera) |
| even rust | melding vasthouden › dempen, of een [modus](Modes.md) |

## In detail

<details><summary>Een weergave of camera tonen vanuit een automatisering</summary>
<a id="navigate-camera"></a>

Twee acties (integratie 3.2.9, app 3.4.8) voor displays of ruimtes. Beide zetten het scherm aan.

```yaml
# weergave openen, na 2 minuten terug naar waar het display was
action: hapanel.navigate
data:
  device_id: <display>
  path: /dashboard-home/beveiliging   # of alleen "beveiliging" voor een weergave van het dashboard van het display
  return_after: "00:02:00"

# live camerabeeld schermvullend over de huidige weergave
action: hapanel.show_camera
data:
  area_id: hal
  entity_id: camera.deurbel
  duration: "00:02:00"   # optioneel, zonder blijft het beeld tot aantikken
  tag: deur              # optioneel
```

`show_camera` laat het dashboard eronder zoals het is. Op het beeld tikken sluit het. Een nieuwe aanroep vervangt het beeld; `notify` met bericht `clear_notification` en dezelfde `tag` sluit het, bijv. als de deur geopend is. Het beeld komt via HLS zoals in camerakaarten, dus een paar seconden achter live.

</details>

<details><summary>Blueprints: zonder YAML</summary>
<a id="blueprint"></a>

De integratie installeert deze blueprints zelf (*Instellingen › Automatiseringen en scènes › Blueprints*, [openen](https://my.home-assistant.io/redirect/blueprints/)):

| Blueprint | Maakt | Doet |
|---|---|---|
| **HA Panel – Mitteilung, Live-Aktivität oder Karte** | script | melding, live-activiteit of kaart; opnieuw uitvoeren = bijwerken, met *Beenden* = verwijderen |
| **HA Panel – Türklingel auf den Displays** | automatisering | wekt de displays, toont de deurcamera met *Öffnen* en *Fertig* |
| **HA Panel – Frage an die Displays** | automatisering | vraag met tot drie antwoorden, elk start een script |
| **HA Panel – Timer** | automatisering | start timers (knop, afstandsbediening, tijd) en/of reageert op afgelopen timers |

In **HA Panel** staat elk sjabloon ook waar je het nodig hebt: gebied **Live-activiteiten en badges**, kaart **Meldingen uit Home Assistant** (melding, deurbel, vraag), en gebied **Timer**, kaart *Timers starten* (regel *Vanuit automatiseringen*). De regel toont of het al gebruikt wordt; *Openen* gaat naar de blueprints in Home Assistant, *Tonen* toont de automatiseringen of scripts die het al gebruiken.

Tekstvelden accepteren templates, bijv. `{{ states('sensor.wasmachine_rest') }}`. Blueprint ontbreekt? Home Assistant herstarten of [importeren](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

</details>

<details><summary>Live-activiteiten</summary>
<a id="live-activities"></a>

```yaml
action: notify.hapanel_keuken
data:
  title: Wasmachine
  message: nog 40 min
  data:
    tag: wasmachine
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.wasmachine
    end_when: {entity_id: sensor.wasmachine_status, state: [off, idle]}
```

| Veld | Effect |
|---|---|
| `progress` / `progress_max` | voortgangsbalk |
| `chronometer: true` + `when` | aftellen (tijdstip, of seconden met `when_relative: true`) |
| `end_when` | eindigt vanzelf bij een van de toestanden of als de entiteit verdwijnt, ook na een herstart |
| `badge` | `true` = meteen live-badge, `false` = altijd een balk, weggelaten = instelling van het display |
| `badge_text` | `auto` = alleen de waarde (resttijd, anders %), `""` = alleen pictogram, anders de tekst |

Zonder `timeout` en `end_when` eindigt een live-activiteit 8 uur na de laatste update. Naar meerdere displays gestuurd beslist elk zelf over de weergave (badge, schermbeveiliging, [aanwezigheid](Presence.md)).

</details>

<details><summary>Timers</summary>
<a id="voice-timers"></a>
<a id="timers"></a>

Elk display heeft een timerlijst (`timer_list.<display>_timers`, Home Assistant 2026.12+). Alle timers komen daar: spraak (*„Zet een pizzatimer op 5 minuten”*), gebaar of knop *Timer starten*, de instellingenpagina van het display, `timer_list.create_timer` en `hapanel.start_timer`. Ze verschijnen ook in timerkaarten en op telefoons. Zonder timerlijst of verbinding draait de app een lokale timer.

![Gebied Timer in HA Panel](../images/wiki/timer-setup.nl.jpg)

1. **HA Panel** › display › gebied **Timer**.
2. **Timers starten**: met spraak, gebaar, knop of vanuit automatiseringen.
3. **Welke timers**: timers van andere displays en diensten, hoe ze verschijnen, tikken op de timer.
4. **Aan het einde**: melding en lichtrand, beltoon, duur en volume, alleen bellen als er iemand is.

De instellingen in detail:

| Instelling | Effect |
|---|---|
| Tikken op de timer | *Knoppen tonen* (+5 min, resttijd, pauze/hervatten, stop), *Kaart als pop-up*, *Pagina openen* of *Meer info* |
| Timers van andere schermen | dezelfde live-activiteit met de displaynaam; knoppen werken waar de timer loopt |
| Timers van andere diensten | timers die niet van HA Panel komen, bijv. timer-helpers, Google Home- of Alexa-timers, programma-einde van apparaten; zie [hieronder](#timers-of-other-services) |
| Melding op het scherm | eindmelding op het display; bevestigen ruimt hem overal op; Lichtrand: de schermrand pulseert |
| Rinkelt op | *Nergens* (alleen de melding, bijv. als een automatisering het geluid regelt), *Display*, *Speaker* (het display blijft stil; is de speaker niet bereikbaar, dan rinkelt het display) of *Beide*. Bij *Speaker* en *Beide* volgt eronder de **speaker** (voorstel uit de muziek-schermbeveiliging). Per [modus](Modes.md) in te stellen (bijv. *Slapen*: *Nergens*); standaard gaan timers in elke modus af |
| Beltoon | één geluid voor display en speaker: systeemgeluid, wekker, de geluiden van de spraakassistent, de beltonen **Oxygen … Argon** (Android) en **Voice PE** of een **eigen geluidsbestand** (`/local/…`, `/media/…`). De beltonen klinken overal hetzelfde; bij de andere speelt de speaker een gong. *Beluisteren* speelt hem af |
| Belduur | kort (3×), 30 s, 1, 2 of 5 min, of tot bevestiging (hoogstens 10 min); display en speaker |
| Aankondigen | *Naam*: de speaker rinkelt en zegt erbij „De timer … is afgelopen”; het rinkelen wordt zachter tijdens de aankondiging. Geen Music Assistant-gong voor het rinkelen · *Naam + ruimte*: voor timers van andere displays: de speaker van dit display zegt erbij waar de timer liep („De timer Pizza in de ruimte Keuken is afgelopen”); ruimte = ruimte van het display, anders de naam |
| Alleen afgaan als er iemand is | *Andere*: voor timers van andere displays: gaat hier (en op de speaker van dit display) alleen af als de aanwezigheid van het display iemand ziet; anders komt de melding stil en gaat af zodra iemand binnenkomt terwijl het nog afgaat. Zonder aanwezigheid: zoals ingesteld. Het display waarop de timer liep, gaat altijd af · *Alle*: voor timers die op dit display zijn gestart: meldt de aanwezigheid hier niemand, dan blijven display en speaker stil – maar alleen als minstens één ander display rinkelt omdat daar iemand is; anders rinkelt het hier zoals altijd (terugval). Komt iemand binnen terwijl het nog rinkelt, dan rinkelt het ook hier. Timers die de app zonder Home Assistant start, rinkelen hier altijd. Standaard uit |
| Belvolume | volume van de speaker zolang hij belt (20–100 %). Daarna zet HA Panel het vorige volume terug, ook na stoppen op het display, met spraak of met Siri; muziek gaat verder op het oude volume. Standaard: zoals de speler |

**Rinkelen stoppen:** de eindmelding op een display aantikken of wegvegen, tijdens het rinkelen het activeringswoord of **„Stop”** zeggen (zonder activeringswoord, zoals bij de Voice PE), of de luidspreker stoppen – bijv. *„Hé Siri, stop”* op een HomePod. Daarna is het op alle displays en luidsprekers stil.

Voor automatiseringen: gebeurtenissen `hapanel_timer_finished` (`device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id`, `tag`), `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source`: `display`, `voice` of `speaker`), actie `hapanel.start_timer` (displays of ruimtes, `duration`, `name`). Stuur voor een spraaktimer geen extra live-activiteit, anders verschijnt hij dubbel. Timer-helpers (`timer.*`) en timers van andere diensten: zie hieronder.

<a id="timers-of-other-services"></a>

### Timers van andere diensten

Onder **Timers van andere diensten** kies je per display timer-entiteiten (timer-helpers, timerlijsten, sensoren met een timerlijst). Hun timers zien er dan uit en gedragen zich als die van HA Panel zelf (live-activiteit, badge, eindmelding, rinkelen volgens de instellingen van dit display, *Alleen rinkelen bij aanwezigheid*, *Kamer aankondigen*). HA Panel herkent zelf het soort entiteit:

| Entiteit | Voorbeelden | Knoppen |
|---|---|---|
| Timer-helper `timer.*` | helpers, automatiseringen | pauze/hervatten, +5 min, resterende tijd, stop |
| Timerlijst `timer_list.*` | Voice PE, ESPHome-satellieten, andere integraties (HA 2026.12+) | wat de lijst ondersteunt |
| Timerlijst in een attribuut | Google Home `sensor.<kamer>_timers` (`timers`), Alexa Media `sensor.<echo>_next_timer` (`sorted_active`), HOMEii (`timers`) | geen; Google: stop |
| Eindtijd of resterende tijd | tijdstempelsensoren (programma-einde vaatwasser, oven), duursensoren, entiteiten met `end_time`, `finishes_at`, `start_time` + `duration`, `remaining` | geen; optioneel eigen stopactie. Alleen via *Apparaattimers zoeken* |

**Apparaattimers zoeken** haalt deze entiteiten uit je dashboards, inclusief de instellingen van de [timer-bar-card](https://github.com/rianadon/timer-bar-card) (`active_state`, `pause_state`, `start_time`, `end_time`, `duration`, `remain_time`). Een timer is afgelopen als hij op zijn eindtijd verdwijnt of de dienst meldt dat hij rinkelt; verdwijnt hij eerder, dan is hij geannuleerd. Timerlijsten van HA Panel-displays staan hier niet, die komen via *Timers van andere displays tonen*.

</details>

<!-- help:live-badges -->
<details><summary>Live-badges</summary>
<a id="live-badges"></a>

![Live-badges](../images/wiki/help/badges.nl.svg)

![Live-activiteit als badge](../images/wiki/a/a-live-badges.webp)

1. **Als badge**: dezelfde activiteit zit in de badgebalk (procent of resterende tijd).
2. De **badges van het dashboard** blijven ernaast; *Badges in het dashboard* bepaalt waar live-badges zich invoegen.

Live-activiteiten zoals de was of afspelen verschijnen als gloeiende balken aan de rand. Weggeveegd worden ze badges in de badgebalk van de weergave.

*Plaatsing* bepaalt waar live-badges tussen bestaande badges staan: ervoor, in het midden of erna. Alle weergaven of geselecteerde. Op weergaven zonder badges ontstaat een balk die zonder live-activiteit verdwijnt.

| Instelling | Mogelijkheden |
|---|---|
| Tonen als | **Als balk** (groot bovenaan, vegen maakt er een badge van) of **Als badge** |
| Alleen tonen als er iemand is | verbergen zolang niemand in de kamer is ([Aanwezigheid](Presence.md)) |
| In de schermbeveiliging | live-activiteiten als badges op de schermbeveiliging; *Modus-pictogram* toont de actieve modus |
| Badges in het dashboard | weergaven, balk tonen, plaatsing |
| Tikken op een badge | **Activiteit openen** (vasthouden opent kaart/entiteit) of **Entiteit openen** (omgekeerd) |

</details>
<!-- /help:live-badges -->

<details><summary>Tikken, vasthouden en kaarten</summary>
<a id="tap-and-hold"></a>
<a id="cards"></a>

Eén regel voor banners, live-activiteiten en live-badges: **eerst `tap_action` / `hold_action`, dan `card`, dan `entity_id`** (Meer info). Een banner vasthouden zonder `hold_action` opent het dempmenu.

`card` neemt een kaartconfiguratie, een lijst kaarten (als stapel) of alleen het kaarttype; een kaart zonder `entity` krijgt de `entity_id` van de melding:

```yaml
data:
  tag: deur
  importance: high
  popup: true          # opent bij aankomst; met timeout sluit hij met de melding
  card_size: wide      # normal, wide, fullscreen
  card:
    type: picture-entity
    entity: camera.voordeur
```

</details>

<a id="all-fields"></a>
<details>
<summary>Alle <code>data</code>-velden</summary>

| Veld | Effect |
|---|---|
| `tag` | vervangt een melding met dezelfde tag; nodig voor `clear_notification` en live-updates |
| `notification_icon`, `color`, `image` | pictogram, kleur, afbeelding (HA-pad of URL) |
| `actions` | knoppen (`action`, `title`, `uri`); activeren `mobile_app_notification_action` zoals de Companion-app |
| `actions` → `behavior: duration` | de knop opent eerst een duurschuif; de gebeurtenis bevat ook `duration` (s) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | timer `timer_name` starten (duur van knop of schuif; `timer_entity` kiest de lijst) / alleen bevestigen |
| `actions_visible` | `true` toont de knoppen meteen in plaats van bij vasthouden |
| `edge_glow` | `true` of een kleur: de schermrand pulseert zolang de melding open is |
| `sound` | `true` / `false` of een naam: `alarm`, `blip`, `chime`, `computer`, `robot`, `click` |
| `sound_repeat` | geluid _n_ keer (elke 3 s) zolang open |
| `sticky`, `timeout` | blijft tot wegvegen / verdwijnt na _n_ seconden |
| `importance` / `priority` | `high` klinkt ook met geluid op *alleen belangrijke*, wekt altijd naar het dashboard |
| `live_update`, `progress`, `progress_max`, `chronometer`, `when`, `when_relative`, `badge`, `badge_text`, `end_when` | zie [Live-activiteiten](#live-activities) |
| `tap_action`, `hold_action` | zoals in het dashboard; of `clickAction` / `longClickAction` als tekst (pad, `entityId:<id>`, `#pop-up`) |
| `entity_id` | entiteit voor tikken/vasthouden: Meer info, of ingevuld in `card` |
| `card`, `card_size`, `popup` | zie [Kaarten](#cards) |

Speciale berichten: `clear_notification` (met `data.tag`), `command_screen_on`, `command_screen_off`. Wegvegen activeert `mobile_app_notification_cleared`. Is een display offline, dan wachten meldingen in HA. `hapanel.notify` neemt displays (`device_id`) of ruimtes (`area_id`) en dezelfde velden.

</details>

<a id="on-the-display"></a>
<details>
<summary>Op het display: stapel, vegen, dempen</summary>

- Meerdere open banners **stapelen zoals op iOS**; tikken op de stapel klapt hem open.
- **Half naar links vegen** toont *dempen* en *verwijderen*. Live-activiteiten: omhoog, rechts of helemaal links maakt er een badge van.
- **Vasthouden** dempt: deze, alle lopende, of alle voor 15 min, 1 u, 4 u of tot 7 uur. Gedempt = geen banner, geen geluid, geen wekken.
- Met live-badges uit haalt een lichtbalk aan de bovenrand verborgen live-activiteiten terug.

</details>

<a id="settings"></a>
<details>
<summary>Instellingen op het display en entiteiten</summary>

Op het display: instellingenpagina › **Meldingen** (positie, afstand tot de rand, veegrichtingen, geluid, weergaveduur, stijl van de lichtbalk). In HA: schakelaar *Meldingen gedempt*, sensor *Meldingen* (aantal open).

</details>
