# Display-instellingen, zoom en gebaren

De meeste instellingen staan in Home Assistant; het display heeft een eigen instellingenpagina voor wat je direct aan de muur wilt wijzigen.

## Instellen

1. Veeg op het display vanaf de eerste weergave naar rechts, of tik op het **tandwieltabblad** in de titelbalk.
2. Kies een sectie: *Scherm*, *Weergave*, *Thermostaat*, *Meldingen*, *Gebaren* of *Systeem*.
3. Wijzigingen gaan meteen naar Home Assistant (of bij de volgende inlog, als je offline bent).

> [!TIP]
> De instellingenpagina werkt zonder Home Assistant en vóór de installatie, bijv. om het HA-adres in te vullen.

## Typische situaties

| Als … | dan … |
|---|---|
| tekst te klein of te groot is | **Zoom** in stappen van 5 % (zijbalk *Dashboard en uiterlijk* › *Weergave*, of op het display) |
| je de tabbalk niet wilt | zet de **Titelbalk** uit; veeg om van weergave te wisselen |
| het display naar één weergave moet terugkeren | **Startweergave**: terug nadat het scherm 10 s uit was |
| met twee vingers omhoog vegen het licht moet uitzetten | automatisering op de *Vegen*-gebeurtenis `up_2` (voorbeeld hieronder) |
| je een geheim gebaar wilt | instellingenpagina › *Gebaren* › opnemen en toewijzen |

<!-- help:view -->
<a id="view"></a>

## Weergave en entiteiten

De pagina HA Panel stelt elk display apart in: kies bovenaan het display, daaronder het onderdeel (Overzicht, Dashboard en uiterlijk, Scherm, Schermbeveiliging, Live-badges, Spraakassistent, Gebaren en knoppen, Thermostaat, Hardware, Aanwezigheid, Accu-automatisering, Systeem). Wijzigingen gelden direct; alleen de thermostaat wordt in één keer opgeslagen. Welke kaarten verschijnen, hangt af van het apparaat.

Systeem › Weergave geldt voor deze browser: „Hulp tonen” toont of verbergt info-symbolen, hulpchips en aanwijzingen. „Entiteitsschakelaars” toont bij elke instelling het symbool „ook op het apparaat”.

Ook op het apparaat: veel instellingen bestaan eerst alleen hier, zonder entiteit. Een tik op het symbool maakt ze aan als entiteit (categorie configuratie) op het apparaat, bijv. voor automatiseringen en dashboards; nog een tik verwijdert ze weer. De waarde is altijd dezelfde, waar je ze ook wijzigt.

„Alles op het apparaat tonen” maakt ze allemaal aan voor dit display. „Standaard herstellen” houdt alleen Scherm en Schermbeveiliging als entiteit; de waarden blijven ongewijzigd.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Dashboard

![Dashboard](../images/wiki/help/style.nl.svg)

Dashboard en startpagina bepalen wat het display toont. Thema en modus bepalen de kleuren, zoals in HA.

**Pop-ups** (Dashboard › Pop-ups): hoe HA Panel een kaart als pop-up toont (tikken in de schermbeveiliging, kaart van een melding). Positie midden of blad van onderen, breedte en hoogte in % (0 = automatisch), hoeken, achtergrondvervaging (Android 12+), dimmen, dekking, kleur van de kaart (kaartkleur of kleur van de entiteit, lampen in hun lichtkleur), van het thema of vast, sluiten bij tikken ernaast en automatisch sluiten na enkele seconden zonder aanraking (standaard 60 s, 0 = nooit; ook voor Meer info geopend vanuit de schermbeveiliging). Per kaart in de YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}`. Meer info toont altijd de inhoud van Home Assistant; badges volgen het thema.

**Webinhoud** (Dashboard › Webinhoud): HA Panel tekent alles native; webweergaven alleen waar je ze toestaat. *iframe-kaarten*: Uit, Thuisnetwerk (Home Assistant, `/local/…`, adressen in het thuisnetwerk, standaard) of Alle adressen. De webweergave draait alleen zolang de kaart zichtbaar is (ongeveer 60–120 MB). *Niet-ondersteunde kaarten via web tonen*: kaarten die HA Panel niet native kan (`custom:…`) verschijnen in de echte Home Assistant-frontend in plaats van de plaatshouder „Kaart niet ondersteund“. Elke kaart laadt de hele HA-frontend (ongeveer 150–250 MB, enkele seconden, maximaal 3 tegelijk), paginawissels worden merkbaar trager. Alleen op sterke displays (vanaf 1,5 GB RAM, Android 8, WebView 100); op zwakkere zoals de Shelly Wall Display X2 is de schakelaar vergrendeld. Webkaarten volgen het thema en de licht/donker-modus van de app; stopt een webweergave (weinig geheugen), dan toont alleen die kaart een melding – de app blijft draaien (vanaf app 3.4.4).

**Aanraakgebied** (Dashboard › Bediening › Groter aanraakgebied): tik je net naast een klein element (chip, badge, knop in een tegel, navigatiebalk), dan telt HA Panel dat toch als tik op dat element in plaats van op de kaart erachter. *Normaal* (standaard): aanraakgebied minstens 48 dp, tot 12 dp rond het element. *Groot*: minstens 64 dp, tot 20 dp. *Uit*: alleen het exacte gebied telt. Een eigen knop ernaast houdt altijd zijn eigen tik; vegen en scrollen blijven gelijk. Per display, ook op de instellingenpagina van het display (vanaf app 3.4.6).

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gebaren en knoppen

Gebaren maak je op het scherm: tikken, lang drukken, vegen, vanaf de rand, met 1 tot 3 vingers. Knoppen zijn de knoppen op de rand en de schakelingang (SW). De ingang schakelt zelf geen relais: wijs hem hier toe, bijv. *Entiteit schakelen* met relais 1. In HA verschijnt hij ook als sensor *Ingang 1* en als gebeurtenis *Ingang 1 ingedrukt*.

Elke toewijzing start een actie: app-functie, weergave of dashboard openen, entiteit openen of schakelen, script. „Alleen gebeurtenis naar HA” meldt het gebaar aan de entiteit „Gebaar”, een automatisering beslist. Knoppen melden hun gebeurtenis altijd, ook als ze toegewezen zijn.

De noodherstart (5× tikken, dan omlaag vegen) is vooraf ingesteld en herstart de app als die vastloopt.

<!-- /help:gestures -->

## Toegang tot de instellingen op het scherm

*HA Panel-pagina › Systeem › Instellingen op het scherm* bepaalt wanneer de instellingen op het scherm zelf geopend kunnen worden (vanaf integratie 3.1.1b5 en app 3.3.2b6):

| Optie | Verbonden met HA | Zonder verbinding |
|---|---|---|
| Altijd (standaard) | open | open |
| Altijd, met pincode | na de pincode | na de pincode |
| Alleen zonder verbinding | vergrendeld | open |
| Alleen zonder verbinding, met pincode | vergrendeld | na de pincode |
| Nooit | vergrendeld | vergrendeld |

Dit geldt voor elke weg naar binnen: vegen vanaf de eerste weergave, het tandwiel in de titelbalk, gebaren en knoppen met *Instellingen* en daarmee ook de Android-instellingen. Vegen tussen weergaven blijft werken. De optie staat op het scherm en geldt ook na een herstart of stroomuitval zonder Home Assistant. Geopende instellingen sluiten, en de Android-instellingen worden verlaten, zodra de optie ze niet meer toestaat, bijvoorbeeld als de verbinding terugkomt. Beheer via de HA Panel-pagina blijft altijd mogelijk. Zolang de instellingen vergrendeld zijn, zijn andere apps dat ook: komt een andere app naar voren (bijvoorbeeld de Sonoff-app via de verborgen zwevende knop van het NSPanel Pro), dan komt HA Panel na ongeveer een seconde terug; de andere app blijft op de achtergrond draaien (app 3.3.4).

De pincode (4 tot 8 cijfers) stel je in dezelfde kaart in. Op het scherm staat alleen een gezouten hash. Kies je een optie *met pincode* voordat er een pincode is, dan verschijnt het pincodeveld en geldt de optie zodra de pincode is opgeslagen. Verwijder je de pincode, dan wordt „Altijd, met pincode” „Altijd” en „Alleen zonder verbinding, met pincode” „Alleen zonder verbinding”. „Altijd, met pincode” heeft integratie 3.1.2 en app 3.3.3 nodig. Op het display voer je de pincode in op het cijferblok van het pincodevenster; het Android-toetsenbord gaat niet open (app 3.3.4).

## Display herstarten

*Instellingen › Systeem › Onderhoud en geavanceerd › Display herstarten* herstart het hele apparaat (vanaf app 3.2b6). Ook beschikbaar als actie *Display herstarten* voor gebaren en knoppen.

De herstart draait op het display zelf via lokale adb en werkt daardoor ook zonder verbinding met Home Assistant. Staat adb uit, dan zet de app het kort aan en na de herstart weer uit. Alleen als dat mislukt, vraagt ze het aan de integratie.

> **Eerste keer:** Android vraagt op het display **„USB-foutopsporing toestaan?”**. Vink één keer **„Altijd toestaan vanaf deze computer”** aan en tik op **Toestaan** – daarna loopt elke herstart zonder vraag.

*App herstarten* (zelfde pagina) herstart alleen HA Panel, niet het apparaat.

<details>
<summary>Secties van de instellingenpagina</summary>

| Sectie | Inhoud |
|---|---|
| Scherm | helderheid, automatische helderheid, automatisch uitschakelen, tijd tot uit, nadering, wekken bij aanraking, aanraakgeluid, groter aanraakgebied, animaties |
| Weergave | licht/donker, thema, zoom, titelbalk |
| Thermostaat | voorinstellingen, schema, sensor, zelfstandige modus zonder HA |
| Meldingen | open meldingen, dempen, geluid, positie, veegrichtingen, gloeibalk, live-badges |
| Gebaren | gebaren opnemen en toewijzen |
| Systeem | verbinding en HA-adres, update, app herstarten, cache wissen, zoom/thema terugzetten, adb, log, taal (Engels, Duits, Frans, Nederlands, Spaans, Italiaans, Pools, Slowaaks) |

Zelden gebruikte items staan op subpagina’s met een terugpijl.

</details>

<details>
<summary>Animaties</summary>

Kaarten kunnen bewegen zoals in de browser: card_mod-`@keyframes` met `animation` op `ha-card` (schaduw, randkleur, achtergrond, dekking, transform) en op pictogrammen (`ha-tile-icon`, `ha-state-icon`, `ha-icon`, `mushroom-shape-icon`), button-card `spin`/`rotate` en geanimeerde GIF/WebP-afbeeldingen. Zie [Kaarten](Cards.nl.md) › card_mod.

De schakelaar **Animaties** (Dashboard en uiterlijk › Weergave, entiteit `switch.…_animaties`, standaard aan) zet ze per display uit. Ze pauzeren ook tijdens de schermbeveiliging, met het scherm uit, de app op de achtergrond of Androids animatieschaal op 0. Uit spaart rekenkracht op zwakke displays.

</details>

<details>
<summary>Terugknop op subweergaven</summary>

Zonder kopregel krijgen subweergaven en tijdelijk getoonde dashboards linksboven een ronde terugknop. Heeft je dashboard eigen terugknoppen (bijv. Bubble Card, M3-navigatie), zet dan **Terugknop op subweergaven** (standaard aan) per display uit. Terug via gebaar of toets blijft werken. Met kopregel blijft de terugpijl daarvan.

De schakelaar is de standaard. **Subweergaven › Kiezen …** toont de subweergaven van het dashboard van het display (ook automatische dashboards); per pagina aan- of uitvinken, of *Alle aan/uit*. Alleen afwijkingen worden opgeslagen; nieuwe subweergaven volgen de standaard, verwijderde vervallen. *Tijdelijk getoonde dashboards* geldt voor dashboards die een gebaar of toets opent. Met titelbalk zijn beide grijs.

</details>

<details>
<summary>Zoom</summary>

Zoom is een factor op de Android-systeemdichtheid in **stappen van 5 %** (100 % = systeem). X2 en X2i gaan tot 170 %
(ongeveer een 240 px brede CSS-lay-out). In te stellen via de selectie-entiteit *Zoom*, de zijbalk (*Dashboard en uiterlijk* ›
*Weergave*) of de instellingenpagina. Zoom verandert het aantal kolommen van sectieweergaven zoals een smaller browservenster.

</details>

<details>
<summary>Vegen tussen weergaven</summary>

De pagina volgt je vinger; aangrenzende weergaven worden op de achtergrond voorbereid. Laat los na 18 % van de breedte (of
met een snelle veeg) om te wisselen. Een inkeping bovenaan toont pictogram en titel van de doelweergave; het pictogram
krijgt de primaire kleur zodra loslaten wisselt.

</details>

<details>
<summary>Gebaar-gebeurtenissen en een voorbeeld</summary>

| Gebeurtenis-entiteit | Gebeurtenistypen |
|---|---|
| *Vegen* | `from_left`, `from_right`, `from_top`, `from_bottom` (één vinger vanaf de rand), `left_2` … `down_3` (2–3 vingers) |
| *Tikken* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 vingers) |
| *Gebaar* | je eigen opgenomen gebaren, op naam |
| *Knop n*, *Aan/uit-knop*, *Ingang n druk* | `short`, `double`, `triple`, `long` |

> **Welke veegbewegingen worden gemeld?** Vegen met één vinger dat midden op het scherm begint, wordt *niet* gemeld – dat is gewoon scrollen en schuifregelaars bedienen. Gemeld worden veegbewegingen met één vinger die **aan de schermrand beginnen** en vegen met **2 of 3 vingers** overal, in elke richting. Panelen waarvan het touchscreen maar één vinger herkent (bijv. Sonoff NSPanel Pro) hebben daarom alleen het vegen vanaf de rand.

Eigen gebaren kunnen ook systeemfuncties starten: app herstarten, instellingen openen, startweergave, opnieuw verbinden.
Standaard: **5 × tikken, dan omlaag vegen = app herstarten**.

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
