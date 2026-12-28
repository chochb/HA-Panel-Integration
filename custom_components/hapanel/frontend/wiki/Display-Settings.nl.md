# Display-instellingen, zoom en gebaren

Wat het display toont en hoe het op aanraking reageert: dashboard, thema, zoom, pop-ups, gebaren en knoppen. Alles wordt in Home Assistant ingesteld; het display heeft daarnaast een eigen instellingenpagina voor wijzigingen direct aan de muur.

## Instellen

![Gebied Dashboard en uiterlijk in HA Panel](../images/wiki/dash-setup.nl.jpg)

1. **HA Panel** › display › gebied **Dashboard en uiterlijk**.
2. **Dashboard**: dashboard kiezen, optioneel de **Startweergave**, en hoe pop-ups eruitzien.
3. **Uiterlijk**: licht/donker (thema, titelbalk en zoom verschijnen hier ook als het display ze ondersteunt).
4. **Weergave**, **Prestaties**, **Bediening**: terugknop, animaties, vooraf geladen pagina's, aanraakgeluid, aanraakgebied.
5. Gebaren en de knoppen op de rand: gebied **Gebaren en knoppen**.

Op het display: vanaf de eerste weergave naar rechts vegen of op het **tandwiel** in de titelbalk tikken. Die pagina werkt ook zonder Home Assistant, bijv. om het HA-adres in te voeren.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| grotere of kleinere tekst | **Zoom** in stappen van 5 % |
| geen tabbalk | **Titelbalk** uit; weergaven wisselen door te vegen |
| na het uitschakelen terug naar één weergave | **Startweergave** |
| met twee vingers omhoog het licht uitzetten | automatisering op de gebeurtenis *Vegen* `up_2` (voorbeeld onderaan) |
| een geheim gebaar | instellingenpagina van het display › *Gebaren* › opnemen en toewijzen |
| kleine knoppen makkelijker raken | **Groter aanraakgebied** *Normaal* of *Groot* |
| dat niemand aan de muur iets verstelt | *Systeem* › **Instellingen op het scherm** (zie onder) |

<!-- help:view -->
<a id="view"></a>

## Weergave en entiteiten

Elk display wordt apart ingesteld: bovenaan het display kiezen, dan het gebied. Wijzigingen gelden meteen; alleen de thermostaat wordt als geheel opgeslagen. Welke gebieden verschijnen, hangt van het apparaat af.

**Systeem › Weergaveopties** geldt voor deze browser: *Hulp tonen* toont of verbergt info-pictogrammen en hulpchips. *Entiteitsbediening* toont naast elke instelling een pictogram: tikken maakt er een entiteit van op het apparaat (voor automatiseringen en dashboards), nog eens tikken verwijdert die. De waarde is dezelfde, waar je hem ook verandert.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Dashboard

![Dashboard](../images/wiki/help/style.nl.svg)

Dashboard en startweergave bepalen wat het display toont; thema en licht/donker bepalen de kleuren, zoals in HA.

| Instelling | Effect |
|---|---|
| **Pop-ups** | hoe kaarten als pop-up opengaan: gecentreerd of blad van onderen, grootte, hoeken, vervaging, dimmen, kleur (kaart, thema of vast), sluiten bij tikken ernaast, automatisch sluiten (standaard 60 s). Per kaart in YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Vooraf geladen pagina's** | hoeveel weergaven op de achtergrond worden voorbereid (*Automatisch* past bij het geheugen van het apparaat) |
| **Aanraakgeluid** | klik bij elke tik |
| **Groter aanraakgebied** | een tik vlak naast een klein element (chip, badge, knop) raakt het toch: *Normaal* 48 dp, *Groot* 64 dp, *Uit* |
| **iframe-kaarten** | *Uit*, *Thuisnetwerk* (standaard) of *Alle adressen*; een webweergave draait alleen zolang de kaart zichtbaar is |
| **Niet-ondersteunde kaarten via web tonen** | `custom:`-kaarten die HA Panel niet kan tekenen, verschijnen in de echte HA-frontend; kost geheugen en tijd, alleen op krachtige displays |

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gebaren en knoppen

![Gebied Gebaren en knoppen](../images/wiki/gestures-setup.nl.jpg)

Gebaren maak je op het scherm: tikken, lang drukken, vegen, vanaf de rand, met 1 tot 3 vingers. Knoppen zijn de knoppen op de rand en de schakelingang (SW). De ingang schakelt zelf geen relais: hier toewijzen, bijv. *Entiteit schakelen* met relais 1.

Elke toewijzing start een actie: app-functie (schermbeveiliging, scherm uit, modus, timer starten, instellingen …), weergave of dashboard openen, entiteit openen of schakelen, script. *Alleen gebeurtenis naar HA (automatisering)* meldt alleen, een automatisering beslist. Knoppen melden hun gebeurtenis altijd, ook als ze zijn toegewezen.

De noodherstart (5× tikken, dan omlaag vegen) is vooraf ingesteld en herstart de app als die vastloopt.

<!-- /help:gestures -->

## In detail

<a id="local-settings-access"></a>
<details>
<summary>Instellingen op het scherm (vergrendeling, pincode)</summary>

*Systeem › Instellingen op het scherm* bepaalt wanneer de instellingen aan de muur open kunnen:

| Optie | Verbonden met HA | Zonder verbinding |
|---|---|---|
| Altijd (standaard) | open | open |
| Altijd, met pincode | na pincode | na pincode |
| Alleen zonder verbinding | vergrendeld | open |
| Alleen zonder verbinding, met pincode | vergrendeld | na pincode |
| Nooit | vergrendeld | vergrendeld |

Dit geldt voor elke toegang (vegen, tandwiel, gebaren, knoppen) en voor de Android-instellingen. De optie staat op het display en geldt ook zonder Home Assistant. Zolang vergrendeld worden andere apps die naar voren komen weer gesloten. De pincode (4 tot 8 cijfers) stel je in dezelfde kaart in; het display bewaart alleen een gezouten hash.

</details>

<details>
<summary>Display herstarten</summary>

Instellingenpagina van het display › *Systeem › Onderhoud en geavanceerd › Display herstarten*, of de gebaar-/knopactie *Display herstarten*. Loopt via lokale adb op het display, dus ook zonder verbinding met Home Assistant. **De eerste keer:** Android vraagt *„USB-foutopsporing toestaan?”*: vink *Altijd toestaan vanaf deze computer* aan en tik één keer op *Toestaan*. *App herstarten* herstart alleen HA Panel.

</details>

<details>
<summary>Zoom, vegen, terugknop, animaties</summary>

- **Zoom** is een factor op de Android-systeemdichtheid (100 % = systeem). Hij verandert het aantal kolommen van sectieweergaven zoals een smaller browservenster. X2 en X2i gaan tot 170 %.
- **Vegen tussen weergaven**: de pagina volgt de vinger; loslaten na 18 % van de breedte of snel vegen. Een inkeping bovenaan toont de doelweergave.
- **Terugknop op subweergaven**: zonder titelbalk krijgen subweergaven een ronde terugknop. Uitzetten als het dashboard eigen knoppen heeft (Bubble Card, M3-navigatie); **Subweergaven › Kiezen …** stelt het per pagina in.
- **Animaties**: card_mod-`@keyframes`, button-card `spin`, geanimeerde GIF/WebP. Uit bespaart stroom op zwakke displays; tijdens de schermbeveiliging en bij scherm uit pauzeren ze sowieso.

</details>

<details>
<summary>Onderdelen van de instellingenpagina op het display</summary>

| Onderdeel | Inhoud |
|---|---|
| Scherm | helderheid, automatische helderheid, automatisch uitschakelen, nadering, aanraking, aanraakgeluid, aanraakgebied, animaties |
| Uiterlijk | licht/donker, thema, zoom, titelbalk |
| Thermostaat | presets, schema, sensor, zelfstandig zonder HA |
| Meldingen | open meldingen, dempen, geluid, positie, veegrichtingen, lichtbalk, live-badges |
| Gebaren | gebaren opnemen en toewijzen |
| Systeem | verbinding en HA-adres, update, app herstarten, adb, log, taal |

</details>

<details>
<summary>Gebaargebeurtenissen en een voorbeeld</summary>

| Gebeurtenis-entiteit | Gebeurtenistypes |
|---|---|
| *Vegen* | `from_left`, `from_right`, `from_top`, `from_bottom` (één vinger vanaf de rand), `left_2` … `down_3` (2–3 vingers) |
| *Tikken* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 vingers) |
| *Gebaar* | eigen opgenomen gebaren, op naam |
| *Knop n*, *Aan/uit-knop*, *Ingang n druk* | `short`, `double`, `triple`, `long` |

Vegen met één vinger vanuit het midden van het scherm is gewoon scrollen en wordt niet gemeld. Panels waarvan het touchscreen maar één vinger herkent (bijv. NSPanel Pro) hebben alleen de randvegen.

```yaml
triggers:
  - trigger: state
    entity_id: event.kitchen_shelly_wall_display_x2_swipe
    attribute: event_type
    to: up_2
actions:
  - action: light.turn_off
    target:
      area_id: kitchen
```

</details>
