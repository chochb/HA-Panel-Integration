# Schermbeveiliging

Als niemand het display aanraakt, toont het een klok, foto's of een dashboardpagina. Een aanraking brengt het dashboard terug.

![Schermbeveiliging met klok, afspraken, weer en afspelen](../images/wiki/a/a-saver.webp)

1. **Klok**, hier analoog; instellen onder *Inhoud › Klok*.
2. **Afspraken en taken**: afspraken en open taken uit de gekozen agenda's en lijsten.
3. **Weer** met de datum; hetzelfde weer kiest de passende foto.
4. **Afspelen**: wat er nu speelt, met hoes.
5. **Foto's** op de achtergrond, hier een weerfoto. Anders: zwart of een dashboardweergave.

## Instellen

![Gebied Schermbeveiliging in HA Panel](../images/wiki/saver-setup.nl.jpg)

1. **HA Panel** in de HA-zijbalk › display kiezen › gebied **Schermbeveiliging**.
2. **Schermbeveiliging** inschakelen.
3. **Achtergrond** kiezen: **Zwart**, **Foto's** of **Dashboardweergave**. Wanneer ze start en hoe helder ze is: **Scherm**.
4. **Voorbeeld › Bekijken** laat het display de schermbeveiliging onzichtbaar opbouwen en een afbeelding sturen. Er wordt niets opgeslagen.

![Kaart Inhoud in het gebied Schermbeveiliging](../images/wiki/saver-content.nl.jpg)

Wat ze toont, bepaal je in de kaart **Inhoud**: tik bij een regel op **Bewerken** voor **Klok**, **Weer**, **Info**, **Afspelen**, **Afspraken en taken**.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| het weer buiten als beeld | *Foto's* › Foto's › **Weer**, *Bewegend weer* aan |
| rustige videoloops zoals een tv-schermbeveiliging | Foto's › **Ambient** (gratis Pixabay-sleutel) |
| natuur- of stadsfoto's | Foto's › **Onderwerp** (gratis Pixabay-sleutel) |
| mijn eigen foto's (HA-media, Immich, Google Photos) | Foto's › **Eigen** › mediamappen |
| camera's in rust | Foto's › **Afbeeldingsentiteiten** (tot 8, wisselend of als raster) |
| afspraken en taken | Inhoud › **Afspraken en taken** |
| grote hoes en knoppen terwijl muziek speelt | Inhoud › **Afspelen** › *Grote weergave* › *Weergave ‘Nu speelt’* |
| de schermbeveiliging vanuit een automatisering | `switch.<display>_screensaver` aan (vastgehouden, zie [Schermbesturing](Screen.md)) |

Op de schermbeveiliging: links/rechts vegen = volgende/vorige foto, omhoog = dashboard, omlaag = scherm uit, dubbeltik = pauze. Aan te passen onder **Tikken en vegen in de schermbeveiliging**.

## In detail

<!-- help:screensaver -->
<details><summary>Schermbeveiliging</summary>
<a id="screensaver"></a>

Na de wachttijd vervangt de schermbeveiliging het dashboard. *Achtergrond*: **Zwart** (klok en info op zwart), **Foto's** (klok en info op foto's) of een gedimde **Dashboardweergave**. Een aanraking brengt het dashboard terug.

*Weer* geldt voor alles in de schermbeveiliging: weerinfo, weerfoto's en bewegend weer. *Bewegend weer* laat het weer achter een glasplaat spelen. *Voorbeeld › Bekijken* laat het display de schermbeveiliging onzichtbaar opbouwen en een beeld sturen; *Alle foto's* toont de foto's waaruit het kiest.

Wanneer de schermbeveiliging start, hoe helder ze is en wanneer het scherm daarna uitgaat: gebied **Scherm**.

</details>
<!-- /help:screensaver -->

<!-- help:photos -->
<details><summary>Foto's</summary>
<a id="photos"></a>

![Kaart Foto's](../images/wiki/saver-photos.nl.jpg)

Foto's komen uit **één** bron:

| Bron | Toont |
|---|---|
| Weer | foto's passend bij het huidige weer (HA-Panel-foto's of Pixabay), optioneel met bewegend weer |
| Onderwerp | Pixabay-foto's over gekozen thema's: natuur, landschap, bergen, zee, bos, bloemen, stad, lucht |
| Eigen | HA-mediamappen (ook Immich of Google Photos via HA); afbeeldings-URL onder *Foto's* |
| Afbeeldingsentiteiten | tot 8 `image.`- / `camera.`-entiteiten, wisselend of als raster |
| Ambient | videoloops en/of stilstaande beelden (wolken, zee, bos, bergen, luchtopnamen, sterrenhemel, ruimte, waterval) |

**Afbeeldingswissel**: na een tijd, bij wisseling van tijdstip, bij weerswisseling, vrij te combineren. Zonder trigger blijft de eerste foto staan. **Voorbeeld › Alle foto's** toont de foto's waaruit het display kiest, met de reden (weer, tijdstip, seizoen, onderwerp).

</details>
<!-- /help:photos -->

<!-- help:contents -->
<details><summary>Inhoud</summary>
<a id="contents"></a>

Per inhoud een regel met samenvatting; **Bewerken** opent de instellingen: *Klok*, *Weer*, *Info* (info-entiteiten), *Afspelen*, *Afspraken en taken*. Mediaspelers verschijnen alleen terwijl ze spelen.

*Live-activiteiten* toont timers en lopende processen ook in de schermbeveiliging (*Eén regel*, *Modus-pictogram*). *Modus en gebruiker* toont of het symbool uit *Gebruikers en modi › Op het display* in de schermbeveiliging verschijnt; je stelt het daar in (*Wijzigen* opent het tabblad *Schermbeveiliging*: tonen, positie, plaatsing, grootte, tikken). *Positie en grootte › Resetten* herstelt de standaard. *Inbrandbeveiliging* verschuift de inhoud elke minuut (alleen OLED).

</details>
<!-- /help:contents -->

<!-- help:touch -->
<details><summary>Tikken en vegen in de schermbeveiliging</summary>
<a id="touch"></a>

*Gebaren* (standaard): links/rechts vegen = volgende/vorige foto, omhoog = dashboard, omlaag = scherm uit, dubbeltikken = pauze. Ze staan nu in de gezamenlijke gebarenlijst: **Vegen en dubbeltikken › Gebaren en knoppen**. Daar heeft de schermbeveiliging alle acties (ook weergave, entiteit, script) en vegen met 2 of 3 vingers; „Alleen gebeurtenis” meldt het gebaar met zijn naam aan de entiteit *Gebaar*.

*Tikken op weer*, *Tikken op media* en *Tikken op live-activiteit* bepalen wat een tik op die inhoud doet. Ernaast tikken beëindigt de schermbeveiliging.

</details>
<!-- /help:touch -->

<details>
<summary>Bewegend weer achter glas</summary>

![Lagen van achter naar voor](../images/wiki/help/glass.nl.svg)

Met bron *Weer* (ook *Ambient*, zonder breking) bestaat het beeld uit vier lagen: **foto** (getint naar het weer) › **weer in de diepte** (regen, sneeuw, bliksem, mist, zon, sterren) › **glasruit** met druppels, kristallen of stof › **klok en info**.

| | | |
|---|---|---|
| ![Zonnig](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) Zonnig | ![Half bewolkt](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) Half bewolkt | ![Bewolkt](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) Bewolkt |
| ![Regen](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) Regen | ![Stortregen](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) Stortregen | ![Onweer](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) Onweer |
| ![Sneeuw](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) Sneeuw | ![Hagel](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) Hagel | ![Mist](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) Mist |
| ![Winderig](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) Winderig | ![Heldere nacht](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) Heldere nacht |  |

Zwakke displays (Android 8, bijv. Shelly X2) tekenen half zoveel deeltjes. Foto's uit de repository die al druppels op glas tonen, worden overgeslagen zolang de animatie loopt.

</details>

<details>
<summary>Tijdstip en eigen foto's</summary>

![Fases van de dag](../images/wiki/help/phases.nl.svg)

De dag volgt de zon in 6 fases: nacht, dageraad, zonsopkomst, dag, zonsondergang, schemering. Met *Bij wisseling van tijdstip* wisselen de foto's mee.

**Eigen foto's per tijdstip**: in submappen zetten (één niveau) of bestanden een fasewoord geven, bijv. `Sunrise`, `Day`, `Sunset`, `Night` (woorden in de andere paneeltalen werken ook; *Morning* = zonsopkomst, *Evening* = zonsondergang). Ontbrekende fases vallen terug op de grovere, daarna op foto's zonder fasewoord.

**Seizoen en regio** (Pixabay, standaard aan): geen sneeuw in de zomer, geen palmen in Midden-Europa; gespiegeld op het zuidelijk halfrond. **Huidige afbeelding past niet** verbergt een Pixabay-foto voorgoed. HA-Panel-foto's zijn CC0 ([credits](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)).

**Ambient**: *Inhoud* gemengd, video's of stilstaande beelden; *Het weer volgen* kiest scènes bij het huidige weer en tijdstip; *Videokwaliteit* Automatisch = 720p op zwakke displays, anders 1080p. HA downloadt de bestanden één keer (tot 1,5 GB) en levert ze zelf.

</details>

<details>
<summary>Klok</summary>

| Instelling | Opties |
|---|---|
| Stijl | digitaal, analoog, flipklok, wandklok, woordklok (Duits/Engels), M3-klok, clock-weather, groot en vet met kleur uit de foto, minimaal gestapeld |
| Weergave | lettertype (systeem, licht, serif, monospace, smal, afgerond), kleur (automatisch of vast), seconden, datum |

</details>

<details>
<summary>Weer en weerstation</summary>

Inhoud › **Weer**: de weerentiteit voor foto, animatie en verwachting. Optioneel sensoren van je eigen **weerstation**:

| Sensor | Effect |
|---|---|
| Temperatuur | vervangt de temperatuur van de dienst |
| Luchtvochtigheid | ernaast getoond |
| Regen | corrigeert de toestand: droog → wolken in plaats van regen; regen → regen (binaire sensor of regenintensiteit zoals mm/h, geen dagtotaal) |

Zolang een sensor niet beschikbaar is, geldt de weerentiteit.

</details>

<details>
<summary>Afspraken en taken</summary>

Onbeperkt aantal agenda's en takenlijsten per display, elke regel met symbool, titel en tijd.

Het venster heeft vijf delen: *Agenda's en lijsten* (ingeklapt, **Wijzigen** toont de keuze), *Weergavetijd* (alleen de rijen die bij de gekozen bronnen passen), *Per agenda / lijst* (één rij per bron, **Wijzigen** opent de eigen waarden), *Weergave* en *Indeling*.

| Instelling | Effect |
|---|---|
| Vooraf / achteraf tonen | hoe lang voor de start en na het einde een regel verschijnt (standaard 1 u vooraf) |
| Tonen tot | *Einde* of *Begin* van de afspraak |
| Dagen vooruit | hoe ver vooruit afspraken worden geladen (standaard 7) |
| Achterstallige houden | achterstallige taken blijven tot ze klaar zijn (standaard aan) |
| Taken zonder datum | standaard uit |
| Per agenda / lijst | eigen waarden, ook **Alle komende** |
| Weergave | lijst per dag, tegels of tijdlijn |
| Bij tikken | detailvenster (taken met **Klaar**), kaart of niets |

Een regel in de beschrijving past de tijden voor één item aan: `[show -1d +2h]`, `[show always]` (Duits: `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>Weergave ‘Nu speelt’</summary>

Het venster **Afspelen** heeft drie tabbladen: *Beide* (spelers, inhoud en hoes – gelden voor widget en grote weergave), *Widget* (indeling van de kleine regel in de schermbeveiliging) en *Grote weergave* (alles hieronder).

Terwijl een gekozen speler speelt, toont de schermbeveiliging een grote hoes, titel, artiest, voortgang en knoppen.

| Instelling | Effect |
|---|---|
| Achtergrond | *Hoeskleur* (verloop) of *Schermbeveiligingsfoto* (foto en weer achter glas, *Glas verdonkeren*, *Hoesverloop*) |
| Positie klok / weer | boven of onder, links, midden of rechts |
| Modus en gebruiker | alleen de stand; ingesteld in *Gebruikers en modi › Op het display*, tabblad *Muziek-schermbeveiliging* (*Wijzigen* opent het): cirkel op acht plekken (niet in het midden, daar staat de cover), klok, weer, cover en live-badges maken plaats; badge in de badgebalk; standaard uit |
| Automatisch inschakelen bij afspelen | bij de start van het afspelen (display aan en 10 s niet aangeraakt), standaard uit |
| Geactiveerd door / Alleen bij apps | welke spelers of apps (bijv. Spotify op Apple TV) hem tonen |
| Radio, afspeellijst, album | zender, afspeellijst of album bij de hoes als badge of mini-hoes; tikken opent „Media doorzoeken” |

Tikken op de hoes opent de speler; ergens anders tikken beëindigt de schermbeveiliging.

</details>

<details>
<summary>Dashboardweergave als schermbeveiliging</summary>

De gekozen pagina blijft zichtbaar, gedimd.

- **Eerste tik schakelt** (standaard uit): een tik op een kaart werkt meteen en beëindigt de schermbeveiliging. Uit: de eerste tik beëindigt alleen.
- **Weer op het glas** (standaard uit): het bewegende glasweer over de gedimde pagina. Kost wat prestaties op zwakke displays.

</details>

<details>
<summary>Helderheid, indeling, leesbaarheid</summary>

- **Helderheid schermbeveiliging**: 0 = zoals het dashboard.
- **Indeling**: positie en grootte van elke inhoud stel je in de tegel in (*Indeling*); *Inhoud* › **Positie en grootte › Resetten** zet alles terug. **Inbrandbeveiliging** verschuift de inhoud elke minuut (alleen voor OLED).
- **Leesbaarheid**: de achtergrond achter klok en info past zich aan lichte foto's aan.
- **Afbeeldingswissel › Overgang**: overvloeien, overvloeien met langzame zoom, harde snede; 200–5000 ms.

</details>
