# Display-instellingen, zoom en gebaren

Wat het display toont en hoe het op aanraking reageert: dashboard, thema, zoom, pop-ups, gebaren en knoppen. Alles wordt in Home Assistant ingesteld; het display heeft daarnaast een eigen instellingenpagina voor wijzigingen direct aan de muur.

![Dashboard op het display](../images/wiki/a/a-dash.webp)

1. **Badges** bovenaan, zoals in HA; live-activiteiten voegen zich hier in.
2. **Kaarten** tekent HA Panel zelf: tikken schakelt, lang drukken opent de details.
3. **Grote kaarten** uit HACS (hier media) draaien ook native.
4. **Vegen** naar links of rechts wisselt de weergave.

## Instellen

![Gebied Dashboard en uiterlijk in HA Panel](../images/wiki/dash-setup.nl.jpg)

1. **HA Panel** › display › gebied **Dashboard en uiterlijk**.
2. **Dashboard**: dashboard, titelbalk, terugknop (per subweergave indien nodig), zoom en vooraf geladen pagina's.
3. **Uiterlijk**: thema, licht/donker (bij *Automatisch* op basis van zon of tijd) en animaties.

Daaronder volgen de kaarten **Pop-ups**, **Bediening** en **Webinhoud**: hoe pop-ups eruitzien en sluiten, aanraakgeluid en aanraakgebied, iframe- en webkaarten. De startweergave na het wekken staat onder **Scherm** › *Wekken en wakker houden*, gebaren en de knoppen op de rand in het gebied **Gebaren en knoppen**.

Op het display: vanaf de eerste weergave naar rechts vegen of op het **tandwiel** in de titelbalk tikken. Die pagina werkt ook zonder Home Assistant, bijv. om het HA-adres in te voeren.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| grotere of kleinere tekst | **Zoom** in stappen van 5 % |
| geen tabbalk | **Titelbalk** uit; weergaven wisselen door te vegen |
| na het uitschakelen terug naar één weergave | **Na het wekken** (Scherm › *Wekken en wakker houden*) |
| met twee vingers omhoog het licht uitzetten | automatisering op de gebeurtenis *Vegen* `up_2` (voorbeeld onderaan) |
| een geheim gebaar | instellingenpagina van het display › *Gebaren* › opnemen en toewijzen |
| kleine knoppen makkelijker raken | **Groter aanraakgebied** *Normaal* of *Groot* |
| dat niemand aan de muur iets verstelt | *Systeem* › *Toegang en entiteiten* › **Instellingen op het scherm** (zie onder) |

## In detail

<!-- help:view -->
<details><summary>Weergave en entiteiten</summary>
<a id="view"></a>

Elk display wordt apart ingesteld: bovenaan het display kiezen, dan het gebied. Wijzigingen gelden meteen; alleen de thermostaat wordt als geheel opgeslagen. Welke gebieden verschijnen, hangt van het apparaat af.

**Systeem › HA Panel-pagina** geldt voor deze browser: *Hulp tonen* toont of verbergt info-pictogrammen en hulpchips. *Entiteitsbediening* toont naast elke instelling een pictogram: tikken maakt er een entiteit van op het apparaat (voor automatiseringen en dashboards), nog eens tikken verwijdert die. De waarde is dezelfde, waar je hem ook verandert. *Aanbieden elders toe te passen* vraagt na een wijziging of die ook naar displays met dezelfde waarde moet. *Taal* stelt de taal van deze pagina in (standaard: zoals Home Assistant). De *Pixabay-API-sleutel* geldt voor alle displays en haalt de foto's voor de schermbeveiliging van Pixabay. *HA Panel steunen* linkt naar GitHub Sponsors en Buy Me a Coffee (vrijwillig).

</details>
<!-- /help:view -->

<!-- help:dashboard -->
<details><summary>Dashboard</summary>
<a id="dashboard"></a>

![Dashboard](../images/wiki/help/style.nl.svg)

Dashboard en startweergave bepalen wat het display toont; thema en licht/donker bepalen de kleuren, zoals in HA.

| Instelling | Effect |
|---|---|
| **Pop-ups** | hoe kaarten als pop-up opengaan: gecentreerd of blad van onderen, grootte, hoeken, vervaging, dimmen, kleur (kaart, thema of vast), *Erachter* gedimd en vervaagd, *Sluiten* bij tikken ernaast en na een tijd (standaard 60 s). Per kaart in YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Vooraf geladen pagina's** | hoeveel weergaven op de achtergrond worden voorbereid (*Automatisch* past bij het geheugen van het apparaat) |
| **Aanraakgeluid** | klik bij elke tik |
| **Groter aanraakgebied** | een tik vlak naast een klein element (chip, badge, knop) raakt het toch: *Normaal* 48 dp, *Groot* 64 dp, *Uit* |
| **iframe-kaarten** | *Uit*, *Thuisnetwerk* (standaard) of *Alle adressen*; een webweergave draait alleen zolang de kaart zichtbaar is |
| **Niet-ondersteunde kaarten via web tonen** | `custom:`-kaarten die HA Panel niet kan tekenen, verschijnen in de echte HA-frontend; kost geheugen en tijd, alleen op krachtige displays |

</details>
<!-- /help:dashboard -->

<!-- help:gestures -->
<details><summary>Gebaren en knoppen</summary>
<a id="gestures"></a>

![Gebied Gebaren en knoppen](../images/wiki/gestures-setup.nl.jpg)

Gebaren maak je op het scherm: tikken, lang drukken, vegen, vanaf de rand, met 1 tot 3 vingers. Knoppen zijn de knoppen op de rand en de schakelingang (SW). De ingang schakelt zelf geen relais: hier toewijzen, bijv. *Entiteit schakelen* met relais 1.

**Eén lijst voor dashboard en schermbeveiliging:** elk gebaar heeft *Geldt in* Dashboard, Schermbeveiliging of Beide en kan overal dezelfde acties starten. In het dashboard is één vinger normale bediening; gebaren hebben daar 2 of 3 vingers, de rand of een reeks nodig. In de schermbeveiliging beëindigt een enkele tik hem; gebaren zijn daar één veeg (1 tot 3 vingers) en dubbeltikken, met daarnaast de acties *Volgende/vorige foto*, *Diavoorstelling pauzeren/hervatten* en *Naar dashboard*. De schakelaar *Gebaren in de schermbeveiliging* zet ze allemaal uit. Knoppen: één regel per knop, **Bewerken** wijst kort, dubbel, driedubbel en lang drukken toe. Gebaren in de schermbeveiliging vragen app 3.4.8 of nieuwer.

Elke toewijzing start een actie: app-functie (schermbeveiliging, scherm uit, modus, gebruiker, timer starten, instellingen …), weergave of dashboard openen, entiteit openen of schakelen, script. *Alleen gebeurtenis naar HA (automatisering)* meldt alleen, een automatisering beslist. Knoppen melden hun gebeurtenis altijd, ook als ze zijn toegewezen.

De noodherstart (5× tikken, dan omlaag vegen) is vooraf ingesteld en herstart de app als die vastloopt.

</details>
<!-- /help:gestures -->

<a id="local-settings-access"></a>
<details>
<summary>Instellingen op het scherm (vergrendeling, pincode)</summary>

*Systeem › Toegang en entiteiten › Instellingen op het scherm* bepaalt wanneer de instellingen aan de muur open kunnen:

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
- **Terugknop op subweergaven**: zonder titelbalk krijgen subweergaven een ronde terugknop. Uitzetten als het dashboard eigen knoppen heeft (Bubble Card, M3-navigatie); **Per subweergave › Bewerken** stelt het per pagina in.
- **Animaties**: card_mod-`@keyframes`, button-card `spin`, geanimeerde GIF/WebP. Uit bespaart stroom op zwakke displays; tijdens de schermbeveiliging en bij scherm uit pauzeren ze sowieso.

</details>

<details>
<summary>Onderdelen van de instellingenpagina op het display</summary>

| Onderdeel | Inhoud |
|---|---|
| Lokale bediening (boven) | eigen weergave: thermostaat, relais schakelen, lokale timers – werkt zonder HA |
| Dashboard en uiterlijk | *Uiterlijk*: licht/donker, thema, nachtmodus, zoom, titelbalk · *Bediening*: tikgeluid, volume, tikvlak, animaties, terugknop |
| Scherm | *Zonder aanraking*: automatisch uit, uit na · *Wekken en wakker houden*: aanraking, nabijheid · *Helderheid* |
| Schermbeveiliging | schermbeveiliging nu tonen |
| Gebruikers en modi | modus en gebruiker kiezen (indien ingesteld) |
| Live-activiteiten en badges | open meldingen, dempen, geluid, positie, veegrichtingen, lichtbalk, live-badges |
| Gebaren en knoppen | gebaren opnemen en toewijzen, knoptoewijzing |
| Systeem | verbinding en info, update, taal, onderhoud (opnieuw verbinden, herstarts, cache), geavanceerd (Android, adb, logboek) |

Dezelfde onderdelen en namen als HA Panel in Home Assistant. Brede displays tonen de lijst links en het onderdeel rechts, kleine eerst de lijst.

</details>

<a id="local-controls"></a>
<details>
<summary>Lokale bediening (thermostaat, relais, timers)</summary>

Eigen weergave voor alles wat zonder Home Assistant op het display draait: **thermostaat** (als die in HA aan staat), vrije **relais** om te schakelen (naam en pictogram van de schakelaar in HA; verbergen onder *Hardware en aanwezigheid › Relais en ingangen › In lokale bediening*; het relais van de thermostaat staat er als *Verwarming*) en lokale **timers** (+1 min, Stop, snelstart 1–30 min). Te openen via de bovenste regel van de instellingen, de gebaar-/knopactie *Lokale bediening openen*, het navigatiepad `/<dashboard>/__local`, of vanzelf na ongeveer 2 minuten zonder HA als *Hardware en aanwezigheid › Lokale bediening › Als HA uitvalt* op *Lokale bediening tonen* staat (met of zonder thermostaat; *Scherm daarvoor aanzetten*, standaard uit, zet het scherm meteen aan). Ook een stap in de assistent *Basisinstellingen van het display*. Het tandwiel en *Schema* volgen de vergrendeling van *Instellingen op het display*.

</details>

<a id="camera-live-view-webrtc"></a>
<details>
<summary>Live camerabeeld (WebRTC)</summary>

Camera's spelen standaard via HLS: werkt op elk display en netwerk, maar het beeld loopt 2–3 seconden achter. Met **WebRTC** is het vrijwel live (app 3.4.12b3 en nieuwer).

- Inschakelen per display onder *Hardware en aanwezigheid › Live camerabeeld (WebRTC)*, in de app onder *Instellingen › Hardware*, met de schakelaar-entiteit *Live camerabeeld (WebRTC)* of in de assistent *Basisinstellingen van het display* (stap *Camera's*). Standaard uit.
- Bij inschakelen downloadt het display eenmalig een gecontroleerde module uit de GitHub-release (7–12 MB, gecontroleerd met de checksum in de app). *Nu downloaden* haalt hem meteen op, anders komt hij bij het eerste gebruik.
- Open daarna een camera schermvullend, tik op de verbindingspil linksboven en kies *WebRTC* (of *WebRTC-compatibiliteitsmodus* bij een vervormd beeld). De keuze geldt per camera en display. HLS blijft standaard; lukt WebRTC niet, dan gaat het verder met HLS.
- Uitschakelen verwijdert de module; *Verwijderen* maakt opslag vrij zonder WebRTC uit te zetten (hij laadt opnieuw wanneer nodig). Beide werken volledig na de volgende herstart van de app.
- Camera's die alleen WebRTC aanbieden (bijv. sommige deurbellen) hebben het nodig. Gebruikt ongeveer 50–100 MB meer geheugen zolang een WebRTC-beeld loopt; geen intercom.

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
