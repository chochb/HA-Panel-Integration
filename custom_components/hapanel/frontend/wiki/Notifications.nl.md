# Meldingen, live-activiteiten en live-badges

Stuur berichten, voortgangsbalken, aftellers en kaarten naar een display, zoals naar de Home Assistant Companion-app.

![Een live-activiteit wordt weggeveegd en loopt door als pulserende badge in de badgerij van de weergave](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

## Instellen

1. Elk display heeft de actie `notify.hapanel_<display>` (Companion-app-formaat). Gebruik `hapanel.notify` voor meerdere displays of ruimtes.
2. Stuur een eerste bericht:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Voordeur
     message: Er werd aangebeld
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Voor een **live-activiteit** voeg je `live_update: true` en `progress` (of een afteller) toe; stuur opnieuw met dezelfde `tag` om bij te werken.
4. Geen YAML? Maak een script van de blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** ([Blueprint](Notifications.md#blueprint)).

> [!TIP]
> Automatiseringen voor `notify.mobile_app_*` werken met weinig of geen aanpassingen.

<a id="blueprint"></a>
## Blueprint: meldingen zonder YAML

De integratie installeert de script-blueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** zelf. Je vindt hem onder *Instellingen › Automatiseringen & scènes › Blueprints*.

1. Blueprints openen: [Openen in Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Kies de blueprint en tik op **Script maken**.
3. Kies displays of ruimtes en vul titel, tekst, pictogram en kleur in. Optioneel: live-activiteit (voortgang uit een %-sensor of aftellen naar een tijdstip), een entiteit of een kaart als pop-up.
4. Opslaan en het script uitvoeren. Opnieuw uitvoeren werkt de melding bij; met *Beenden* aan verdwijnt hij.

Gebruik het script in automatiseringen zoals elke andere actie. Tekstvelden accepteren sjablonen, bijv. `{{ states('sensor.wasmachine_rest') }}`.

> [!TIP]
> Blueprint weg (bijv. verwijderd)? Herstart Home Assistant of [importeer hem hier](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

## Blueprints: deurbel en vraag aan de displays

Vanaf integratie 3.2.0 komen twee automatiseringsblueprints mee (zelfde plek, *Automatisering maken*):

- **HA Panel – Türklingel auf den Displays** (deurbel): als er wordt aangebeld, gaan de gekozen displays aan, spelen een toon en tonen de deurcamera als pop-up met **Öffnen** (openen, start een script) en **Fertig** (klaar). Een antwoord op één display sluit het op alle.
- **HA Panel – Frage an die Displays** (vraag): bij elke trigger een vraag met tot drie antwoorden; elk antwoord start zijn script. Het eerste antwoord sluit de vraag overal.

## Typische situaties

| Als … | dan … |
|---|---|
| de wasmachine draait | live-activiteit met `progress` uit haar sensor, `entity_id` voor tikken |
| er wordt aangebeld | `popup: true` + `card` (camera) opent meteen een pop-up |
| de activiteit het dashboard niet mag bedekken | `badge: true`: ze verschijnt als live-badge |
| het klaar is | `message: clear_notification` met dezelfde `tag` |
| er niemand in de kamer is | live-activiteiten wachten onzichtbaar ([Aanwezigheid](Presence.md)) |
| je een live-activiteit wegveegt | loopt ze door als badge; tik de badge om haar weer te tonen |
| je rust wilt | houd een melding vast › dempen (deze, alle of een tijdje) |

<!-- help:live-badges -->
<a id="live-badges"></a>

## Live-badges

![Live-badges](../images/wiki/help/badges.nl.svg)

Live-activiteiten zoals de was of afspelen verschijnen als gloeiende balken aan de rand. Weggeveegd worden ze badges in de badgerij van de weergave.

Plaatsing bepaalt waar live-badges tussen bestaande badges verschijnen: ervoor, gecentreerd of erna. Kies alle weergaven of geselecteerde weergaven. Indien ingeschakeld wordt op weergaven zonder badgerij er een aangemaakt, die verborgen is zonder live-activiteit.

<!-- /help:live-badges -->

<details>
<summary>Alle <code>data</code>-velden</summary>

| Veld | Effect |
|---|---|
| `tag` | vervangt een melding met dezelfde tag; nodig voor `clear_notification` en live-updates |
| `notification_icon`, `color` | pictogram en kleur van de banner |
| `image` | afbeelding in de banner (HA-pad of URL) |
| `actions` | knoppen (`action`, `title`, `uri`); drukken vuurt `mobile_app_notification_action` af zoals de Companion-app |
| `sticky`, `timeout` | blijft tot wegvegen / verdwijnt na _n_ seconden |
| `importance` / `priority` | `high`-meldingen klinken ook als het geluid op *alleen belangrijke* staat |
| `sound` | `true` / `false` per melding |
| `live_update`, `progress`, `progress_max` | live-activiteit met voortgangsbalk |
| `chronometer`, `when`, `when_relative` | live-activiteit met afteller |
| `badge_text` | tekst van de live-badge naast het pictogram: `auto` = alleen de waarde (resterende tijd van de afteller zoals `42 min` / `1:05 h`, anders voortgang in %), leeg (`""`) = alleen pictogram, elke andere tekst zoals opgegeven (bijv. `180 °C`); weglaten = titel en voortgang (app 3.4.5+) |
| `end_when` | `{entity_id: sensor.wasmachine, state: [off, idle]}` beëindigt de live-activiteit vanzelf zodra de entiteit een van deze toestanden bereikt of niet meer bestaat – ook na een herstart van Home Assistant, als de automatisering die `clear_notification` zou sturen werd afgebroken (integratie 3.1.4+). Zonder `timeout` en zonder `end_when` eindigt een live-activiteit 8 uur na de laatste update |
| `tap_action`, `hold_action` | zoals in het dashboard: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; of `clickAction` / `longClickAction` als tekst (pad, `entityId:<id>`, `#pop-up`) |
| `entity_id` (of `clickAction: entityId:<id>`) | tikken opent de weergave met de entiteit en haar meer-info-venster |
| `card` | een kaartconfiguratie zoals in het dashboard, of een lijst kaarten: tikken op de melding toont ze als pop-up |
| `card_size` | grootte van die pop-up: `normal` (standaard), `wide`, `fullscreen` |
| `popup` | `true` opent de kaart-pop-up zodra de melding binnenkomt – met `timeout` sluit hij samen met de melding (app 3.3.2b2+) |

Speciale berichten: `clear_notification` (met `data.tag`), `command_screen_on`, `command_screen_off`.
Een melding wegvegen vuurt `mobile_app_notification_cleared` af.

Is een display offline, dan blijven meldingen in HA en worden ze bij het opnieuw verbinden afgeleverd.

</details>

<details>
<summary>Voorbeelden live-activiteit</summary>

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
```

Opnieuw sturen met dezelfde `tag` werkt haar bij; `message: clear_notification` beëindigt haar.

Voeg `entity_id` toe (bijv. `switch.washing_machine`) zodat tikken op de live-badge die entiteit opent.

Live-activiteit die **meteen als badge** verschijnt (zonder balk), los van de display-instelling:

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    badge: true          # true = badge right away, false = always as bar; omit = display setting
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
```

Naar alle displays sturen: `hapanel.notify` met alle displays of ruimtes; elk display beslist zelf hoe het haar toont
(badgemodus, schermbeveiliging, [aanwezigheid](Presence.md)).

</details>

<details>
<summary>Voorbeeld kaart-pop-up</summary>

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Front door
  message: Someone is at the door
  data:
    tag: door
    importance: high
    popup: true
    card:
      type: picture-entity
      entity: camera.front_door
```

</details>

<details>
<summary>Actie <code>hapanel.notify</code> en blueprint</summary>

`hapanel.notify` neemt displays (`device_id`) of ruimtes (`area_id`) als doel en dezelfde `message`, `title` en `data` als
`notify.hapanel_*`: handig voor meerdere displays tegelijk.

De integratie zet ook de scriptblueprint **HA Panel – Mitteilung, Live-Aktivität oder Karte** onder *Instellingen ›
Automatiseringen en scènes › Blueprints*. Maak er een script van, kies de displays en vul titel, tekst, pictogram, kleur,
live-activiteit (voortgang uit een sensor in %, afteller naar een tijdstempelsensor), entiteit en kaart in. Het script
opnieuw uitvoeren werkt de melding bij; met het veld *Beenden* wordt ze verwijderd. Tekstvelden accepteren templates.

</details>

<details>
<summary>Live-badges</summary>

Een weggeveegde live-activiteit verdwijnt niet: ze loopt door als **live-badge** in de badgerij bovenaan de weergave,
naast je gewone badges:

- **Omhoog, naar rechts of helemaal naar links** vegen maakt er een badge van. (Half naar links toont nog steeds *dempen*
  en *verwijderen*.)
- De badge toont pictogram, titel en voortgang in %; de rand pulseert zacht in de `color` van de melding. Met `data.badge_text` toont hij alleen de waarde (`auto`), alleen het pictogram (`""`) of je eigen tekst. Heeft de melding `data.card`, dan opent ingedrukt houden op de badge (of tikken bij *tikken = entiteit*) die kaart in plaats van Meer info.
- Heeft de weergave geen badges, dan wordt de badgerij alleen voor live-badges getoond en na afloop weer verborgen.
- **Tikken:** toont de live-activiteit opnieuw. **Vasthouden**, of tikken op de activiteit zelf, opent het meer-info-venster
  van `data.entity_id` als pop-up. In HA (*Live-badges* › *Tikken op een badge*) kun je dit omdraaien: tikken = entiteit,
  vasthouden = activiteit.
- **Media en weer** (app 3.3.6 / integratie 3.1.5): is `data.entity_id` een mediaspeler of weerentiteit, dan bepalen `data.card` (met `popup`) of `clickAction` in de melding wat tikken opent; zonder opent tikken Meer info. *Tikken op media* en *Tikken op weer* (*Schermbeveiliging* › *Afspelen* / *Weer*: kaart als pop-up, pagina of Meer info) gelden alleen in de schermbeveiliging.
- Updates met dezelfde `tag` werken de badge bij; `clear_notification` verwijdert hem.

Op het display (instellingenpagina › *Meldingen*):

| Instelling | Opties |
|---|---|
| Live-badges | aan (standaard) / uit – uit: verborgen activiteiten toont de gloeibalk zoals vroeger |
| Tonen op | alle weergaven (standaard) / alleen startweergave |
| Positie | midden (standaard) / links van de eerste badge / rechts van de laatste |

Per display in Home Assistant (zijbalk *HA Panel* › display › **Live-badges**):

| Instelling | Opties |
|---|---|
| Live-activiteit tonen | **Als balk** (standaard: verschijnt groot bovenaan, vegen maakt er een badge van) / **Als badge** (verschijnt meteen als badge en verdwijnt als de activiteit eindigt; tikken opent haar groot) |
| In de schermbeveiliging | uit (standaard) / aan – lopende live-activiteiten verschijnen als badges bovenaan de schermbeveiliging |
| Tikken in beveiliging | **Blijft staan** (details over de schermbeveiliging) / **Beëindigen** (zoals elke aanraking, dan details op het dashboard) |

`data.badge` in een melding overschrijft *Live-activiteit tonen* voor die ene activiteit. Met
[aanwezigheid](Presence.md) kan een display live-activiteiten en badges ook verbergen zolang er niemand is.

</details>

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

<details>
<summary>Instellingen</summary>

Op het display: instellingenpagina › **Meldingen** (positie boven/midden/onder, afstand tot de rand, veegrichtingen,
geluid uit/belangrijk/altijd, bij melding (niets/schermbeveiliging/dashboard, belangrijke wekken altijd), weergaveduur,
stijl van de gloeibalk, testgeluid, live-badges aan/uit, alle weergaven of startweergave, positie).
In HA: schakelaar *Meldingen dempen*, sensor *Meldingen* (aantal open meldingen).

</details>
