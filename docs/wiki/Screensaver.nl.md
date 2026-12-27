# Schermbeveiliging

Als niemand het display aanraakt, toont het in plaats daarvan een klok, foto’s, bewegend weer of een dashboardweergave.

![Schermtoestanden](../images/wiki/screen-states.svg)

## Instellen

1. Open **HA Panel** in de zijbalk, kies het display, sectie **Scherm**, en zet de **Schermbeveiliging** aan.
2. Stel **Tijd tot schermbeveiliging** in (seconden zonder aanraking).
3. Kies de inhoud: **Klok**, **Foto's** of **Dashboardweergave**.
4. Bij *Foto's*: kies de bron (*Weer*, *Thema*, *Eigen*, *Afbeeldingsentiteiten*) en hoe vaak de foto’s wisselen.

> [!TIP]
> Op de schermbeveiliging: veeg links/rechts voor volgende/vorige foto, omhoog om te sluiten, omlaag om het scherm uit te zetten, dubbeltik voor pauze.

## Typische situaties

| Als … | dan … |
|---|---|
| je het weer buiten als beeld wilt | *Foto's* › bron **Weer**, **Bewegend weer** aan |
| je komende afspraken en taken op de schermbeveiliging wilt | kaart *Schermbeveiliging* › **Afspraken en taken**: agenda's, takenlijsten, weergavetijd |
| je een eigen weerstation hebt | kaart *Schermbeveiliging* › Weer › **Weerstation**: temperatuur, luchtvochtigheid, regensensor |
| je van natuur- of stadsfoto’s houdt | bron **Thema** (gratis Pixabay-sleutel) |
| je eigen foto’s in HA, Immich of Google Foto’s hebt | bron **Eigen** › mediamappen |
| je in rust camera’s wilt zien | bron **Afbeeldingsentiteiten** (tot 8, wisselend of raster) |
| foto’s bij het tijdstip moeten passen | fotowissel **Bij wisseling van tijdstip** (eigen foto’s: mappen zoals `Sunset`, `Night`) |
| een automatisering de schermbeveiliging moet tonen | `switch.<display>_screensaver` aan (vastgehouden, geen auto-uit; zie [Schermbediening](Screen.md)) |
| tekst slecht leesbaar is op een lichte foto | de achtergrond achter klok en info past zich vanzelf aan (*Foto's › Leesbaarheid*) |

<!-- help:screensaver -->
<a id="screensaver"></a>

## Schermbeveiliging

![Schermbeveiliging](../images/wiki/help/timeline.nl.svg)

Na de wachttijd vervangt de schermbeveiliging het dashboard door een klok, foto's of een dashboardweergave. Aanraking keert terug naar het dashboard.

Scherm › Timing bepaalt wanneer de schermbeveiliging start en wanneer het scherm daarna uitgaat. Info-entiteiten tonen bijvoorbeeld de volgende afspraak, openstaande taken of sensorwaarden; mediaspelers verschijnen alleen tijdens het afspelen. Met ↑/↓ naast een entiteit wijzig je de volgorde waarin ze verschijnen.

**Gelegenheidsanimaties** (app 3.4.7+, integratie 3.2.8+): af en toe een korte, grappige animatie over de klok of foto's – een sneeuwpop in de winter, vuurwerk op oudejaarsavond, de paashaas, pompoenen en vleermuizen voor Halloween, de kerstman in de advent en met Kerstmis, confetti met carnaval, taart en confetti op verjaardagen met 'Gefeliciteerd, Anna!'. Verjaardagen komen uit de gekozen kalenders: afspraken met 'Verjaardag' of 'Birthday' in de titel. Voorrang: verjaardag, dan feestdag, dan seizoen. *Tussenpoos* bepaalt de minuten tussen twee animaties; 's nachts rusten ze (behalve het vuurwerk op oudejaarsavond) en in de modi *Niet storen* en *Slapen*. *Animatie testen* speelt er meteen een zolang de schermbeveiliging loopt. De animaties komen van LottieFiles (Lottie Simple License) en worden door de integratie geleverd, niet door de app. *Ook over het dashboard* speelt ze af en toe ook over de dashboardpagina als de schermbeveiliging uit is (eigen interval, standaard 60 minuten): alleen figuren in een hoek of dwars over het scherm, geen effecten over het hele scherm, en tikken gaat door naar het dashboard. Loopt er in de schermbeveiliging een weeranimatie, dan vervallen de effecten over het hele scherm ook.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Foto's

![Foto's](../images/wiki/help/phases.nl.svg)

![Foto's](../images/wiki/help/glass.nl.svg)

Foto's komen uit één bron: vrije weerfoto's (HA Panel of Pixabay), eigen mappen uit de media van HA of afbeeldings- en camera-entiteiten.

Bewegend weer (bron Weer) bouwt het beeld in vier lagen: achteraan de foto, daarvoor het weer in de diepte, dan een heldere glasplaat met druppels, strepen of stof, vooraan klok en info. De foto krijgt een tint passend bij het weer. Voorbeeld: Foto's › Voorbeeld › Foto’s bekijken; *Op display bekijken* laat het display het daar tekenen met het gekozen weer.

Fotowissel na tijd, bij wisseling van dagdeel en van weer, vrij te combineren. Het dagdeel volgt de zon in 6 stappen. Eigen foto's wijs je toe via submap of bestandsnaam: morgendaemmerung, sonnenaufgang (of morgen), tag, sonnenuntergang (of abend), abenddaemmerung, nacht. Ontbreekt een stap, dan komt de grovere, daarna foto's zonder zo'n woord.

**Ambient** (app 3.4.6+, integratie 3.2.6+): rustige video’s in een lus in de stijl van een tv-schermbeveiliging – wolken, zee, bos, bergen, luchtbeelden, watervallen, sterrenhemel, ruimte – en/of stilstaande beelden over dezelfde onderwerpen (*Inhoud*: gemengd, video’s, stilstaande beelden). Met *Het weer volgen* kiest het eerst scènes bij het huidige weer en tijdstip. Vereist een gratis Pixabay-API-sleutel; HA downloadt de bestanden één keer, bewaart tot 1,5 GB en levert ze zelf uit, het display buffert ze ook. *Videokwaliteit* Automatisch = 720p op zwakke displays (Shelly X2, NSPanel, Android 8), anders 1080p; *Alleen stilstaande beelden* speelt geen video’s. Bewegend weer werkt ook over video’s, zonder lichtbreking.

<!-- /help:photos -->

<details>
<summary>Inhoud</summary>

| Modus | Toont |
|---|---|
| Klok | digitale of analoge klok met datum, weer en info-entiteiten (agenda, taken, sensorwaarden, nu aan het spelen); zoals de klokkaart: datum in de klok, alle wijzerplaatstijlen, *Achtergrond* = schijf achter de wijzerplaat |
| Foto's | foto’s met klok uit **één bron** |
| Dashboardweergave | één weergave van het toegewezen dashboard |

**Eerste tik schakelt** (alleen dashboardweergave, standaard uit): de weergave blijft zichtbaar, alleen gedimd; een tik op een kaart werkt daarom meteen en beëindigt tegelijk de schermbeveiliging. Uit: de eerste tik beëindigt alleen de schermbeveiliging. Een donker scherm wordt altijd alleen gewekt. Vereist app 3.4.6 of nieuwer.

**Weer op het glas** (alleen dashboardweergave, standaard uit): het bewegende glasweer van de foto-schermbeveiliging (druppels, sneeuw, mist, hagel, bliksem, zon, sterren) ligt over de gedimde weergave en volgt de weerentiteit van de schermbeveiliging en het tijdstip. Tikken gaan nog steeds naar de weergave. Kost wat prestaties op zwakke displays. Vereist app 3.4.6 of nieuwer.

Tikken op het weer of het mediablok opent het bijbehorende meer-info-venster. Live-activiteiten en badges kunnen op de
schermbeveiliging verschijnen ([Meldingen](Notifications.md)).

**Nu speelt** (Media › Weergave): zolang een gekozen speler speelt, toont de schermbeveiliging een grote hoes,

*Positie live-badges*: bovenrand (standaard), onderrand of onder klok en weer; klok, weer en hoes maken plaats. *Radio, afspeellijst, album* (onder *Inhoud*, alleen met ‘Nu aan het afspelen’) toont zender, afspeellijst of album bij de hoes – als badge (icoon + naam) of mini-cover (afbeelding van zender of afspeellijst, alleen als die anders is dan de hoes van het nummer; albums altijd als badge, app 3.4.5+), op een van zes posities, binnen of gecentreerd op de rand. Tikken opent ‘Media bladeren’ precies daar: radiozenders, de spelende afspeellijst met haar nummers of het album. Music Assistant geeft de herkomst van een nummer niet aan HA door; met de HOMEii Flow Engine leest HA Panel die uit de wachtrij, zonder opent tikken de lijst met alle afspeellijsten (app 3.4.5+).

**Inbrandbescherming** (*Indeling*): verschuift de inhoud elke minuut een paar pixels tegen inbranden bij OLED. Standaard uit, omdat klok en weer op lcd-schermen anders alleen verspringen (app 3.4.5+).
titel, artiest, voortgang en knoppen vorige/afspelen/volgende; klok en weer staan
bovenaan. *Achtergrond*: *Hoeskleur* (rustig verloop) of *Schermbeveiligingsfoto* (foto en weeranimatie achter glas, *Glas verdonkeren* 0–90 %). *Hoesverloop* (bij *Schermbeveiligingsfoto*) legt daarnaast het kleurverloop uit de hoes over de foto, 0–100 % (0 = uit). Tikken op de hoes of titel/artiest/album opent de speler zoals *Tikken op media*; ernaast tikken beëindigt de schermbeveiliging; een nieuwe hoes en het verloop vloeien zacht over. *Alleen bij apps*: „Nu aan het afspelen” alleen als een van de gekozen apps op de speler draait (bijv. Apple TV: Muziek, Spotify). Met *Hoeskleur* toont *Zonder hoes: schermbeveiligingsfoto* foto en weer achter glas als het afspelen geen hoes heeft. *Positie klok* en *Positie weer*: boven of onder, links, midden of rechts (zelfde positie = onder elkaar). Optioneel start hij vanzelf zodra het afspelen begint (scherm aan en 10 s niet aangeraakt); standaard uit. Met meerdere spelers kiest *Geactiveerd door* welke het tonen (de andere blijven klein). Inhoud (titel, artiest, album, app) en *Albumhoes tonen* gelden hier ook. *Datum* uit verbergt elke datum, ook in de klok.

**Klokstijlen** (Klok › Inhoud › Soort): digitaal, analoog, flipklok, wandklok, woordklok (Duits of Engels raster, minuten als stippen in de hoeken), M3-klok, Clock-Weather (weersymbool en toestand naast de tijd, vereist een weerentiteit), groot vet met kleurverloop uit de foto, minimaal gestapeld. Onder Weergave: lettertype en kleur (automatisch of vast).

</details>

<details>
<summary>Lokaal weerstation</summary>

Naast de weerentiteit kun je per display sensoren van je eigen weerstation kiezen: kaart *Schermbeveiliging* › Weer › **Weerstation**.

| Sensor | Effect |
|---|---|
| Temperatuur | getoond in plaats van de temperatuur van de weerdienst |
| Luchtvochtigheid | staat naast de temperatuur (alleen met sensor) |
| Regen | corrigeert de toestand: meldt droog terwijl de dienst regen zegt → wolken in plaats van regen (onweer blijft onweer, natte sneeuw wordt sneeuw); meldt regen terwijl de dienst droog zegt → regen. Geldt voor foto, bewegend weer en symbool |

Toestand, verwachting en weerfoto's komen nog steeds van de weerentiteit. Een regensensor kan een binaire sensor zijn (aan = regen) of een sensor met regenintensiteit, bijv. mm/h (boven 0 = regen); een dagtotaal is niet geschikt. Zolang een sensor niet beschikbaar is, geldt de waarde van de weerentiteit. Vereist app 3.3.5 of nieuwer.

</details>

<details>
<summary>Afspraken en taken</summary>

Kaart *Schermbeveiliging* › **Afspraken en taken** toont afspraken uit agenda's en open items uit takenlijsten direct op de schermbeveiliging, elk met symbool, titel en tijd. Per display tot 8 agenda's en 8 takenlijsten. Positie en grootte zoals bij de andere inhoud (*Indeling*).

**Wanneer een item verschijnt** (*Weergavetijd*):

| Instelling | Effect |
|---|---|
| Vooraf tonen | het item verschijnt zo lang vóór het begin (afspraak) of de vervaldatum (taak), bijv. 1 dag; standaard 1 u |
| Achteraf tonen | het blijft zo lang na het einde; standaard uit |
| Tonen tot | *Einde*: tot het einde van de afspraak plus *Achteraf tonen*; *Begin*: vanaf het begin alleen *Achteraf tonen* |
| Achterstallige houden | achterstallige taken blijven (gemarkeerd) zichtbaar tot ze klaar zijn; standaard aan |
| Taken zonder datum | standaard uit; dan alleen met `[show always]` |

**Per item** overschrijft een regel in de beschrijving de tijden: `[show -1d +2h]` (1 dag vooraf, 2 uur achteraf), `[show always]`. Eenheden: `d`, `h`, `m` (ook `HH:MM`). Een taak met alleen een datum geldt de hele dag.

**Per agenda / lijst** (vanaf 3.2.4, app vanaf 3.4.4): elke agenda en takenlijst neemt de waarden van *Weergavetijd* over, maar kan eigen waarden instellen: *Vooraf tonen* (ook **Alle komende**), *Achteraf tonen*, bij agenda's *Tonen tot* en *Dagen vooruit*, bij takenlijsten *Achterstallige houden* en *Taken zonder datum*. Voorbeeld: lijst „Routines” met *Alle komende*, de andere bronnen 1 uur vooraf. *Alle komende* bestaat ook als algemene waarde; afspraken reiken dan tot *Dagen vooruit*. De regel `[show …]` van een item gaat nog steeds voor.

*Weergave*: *Maximaal* 1–10 items (achterstallige eerst, dan op tijd), *Dagen vooruit* = hoe ver afspraken worden geladen. Zonder zichtbaar item verdwijnt het blok. De schermbeveiliging tekent alleen opnieuw als een item verschijnt of verdwijnt (en om middernacht), niet elke minuut. Vereist app 3.4.3 of nieuwer.

*Uiterlijk* (app 3.4.4 of nieuwer): **Lijst per dag** (standaard; dagkop, tijd links, agendakleur als streep), **Tegels** (per item een glazen tegel met gekleurde rand, grote tijd, locatie eronder) of **Tijdlijn** (lijn met punten in de agendakleur en markering *nu*).

*Bij tikken*: **Details** (standaard) opent een pop-up met tijd, agenda, locatie en beschrijving; taken krijgen **Klaar** om af te vinken. **Kaart** opent de agenda- of takenlijstkaart als pop-up. **Niets** beëindigt alleen de schermbeveiliging. Zoals alle pop-ups boven de schermbeveiliging sluiten ze na de ingestelde tijd (standaard 60 s).

</details>

<details>
<summary>Fotobronnen en tijdstip</summary>

De kaart **Foto's** begint met de bron; alleen haar opties worden getoond.

| Bron | Toont | Opties |
|---|---|---|
| Weer | foto’s passend bij het huidige weer (weerentiteit nodig, kaart *Schermbeveiliging* › Weer) | fotobron HA-Panel of Pixabay (+ motief), **Bewegend weer** (zie hieronder) |
| Thema | Pixabay-foto’s over een of meer onderwerpen, los van het weer: natuur, landschap, bergen, zee, bos, bloemen, stad, lucht | onderwerpen (meervoudige keuze); gratis Pixabay-API-sleutel nodig |
| Eigen | HA-mediamappen (ook Immich of Google Foto’s via HA); afbeeldings-URL onder *Meer bronnen* | mappen |
| Afbeeldingsentiteiten | tot 8 `image.`- / `camera.`-entiteiten | wisselend of raster, vernieuwingsinterval (nieuw camerabeeld), vullen of geheel tonen |

De weerbeelden volgen het **tijdstip** naar zonnestand (ochtendschemering, dag, avondschemering, nacht): foto’s voor
schemering en nacht, dagfoto’s in de schemering gekleurd. HA-Panel-foto’s zijn CC0 / publiek domein en komen uit de
[app-repository](https://github.com/chochb/HA-Panel/tree/main/weather)
([bronvermelding](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Pixabay-foto’s worden door Home
Assistant gezocht en geleverd (de sleutel verlaat HA nooit); **Past niet** verbergt de huidige Pixabay-foto voorgoed. **Seizoen en regio** (standaard aan) stemt Pixabay-foto’s af op het huidige seizoen en de klimaatzone van de HA-locatie: geen sneeuw in de zomer, geen palmbomen in Midden-Europa; op het zuidelijk halfrond zijn de seizoenen gespiegeld.

**Tijdstip in 6 stappen** naar zonnestand: nacht (onder −6°), ochtendschemering (−6…0°, stijgend), zonsopkomst (0…8°),
dag, zonsondergang (8…0°, dalend), avondschemering (0…−6°).

**Eigen foto’s per tijdstip:** met de trigger *Bij wisseling van tijdstip* toont de schermbeveiliging alleen foto’s
waarvan de submap of bestandsnaam een tijdstipwoord bevat, bijv. een mediamap `Screensaver` met submappen `Dawn`,
`Sunrise`, `Day`, `Sunset`, `Dusk`, `Night` (woorden in de andere paneeltalen werken ook; *Morning* telt als zonsopkomst,
*Evening* als zonsondergang), of bestandsnamen als `meer_sunset.jpg`. Heeft een stap geen foto’s, dan geldt de grovere
stap (ochtend/avond), dan foto’s zonder zo’n woord, dan dagfoto’s. Er wordt maar één submapniveau gelezen. **Tijdstip
testen** (Weer, Thema, Eigen) toont 2 minuten lang de beelden van een gekozen tijdstip terwijl de schermbeveiliging loopt.

</details>

<details>
<summary>Weer achter glas (animaties)</summary>

Met bron *Weer* en **Bewegend weer** aan bouwt de schermbeveiliging het beeld in vier lagen, geïnspireerd door Apple Weer:

1. **Foto** – per weertype gekleurd (regen donkerder en minder verzadigd, nacht blauwer).
2. **Weer in de diepte** – regen, sneeuw, hagel, bliksem, mist, wind, zon en sterren tussen foto en glas.
3. **Helder glas** – druppels, kristallen, condens of stof die *op* het glas zitten en de foto breken.
4. **Klok en info** vooraan.

| Weer | Wat beweegt | |
|---|---|---|
| **Zonnig** | zonnestralen, lensreflectie, stof in het licht | ![Zonnig: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) |
| **Half bewolkt** | zachtere stralen, drijvende wolkenschaduwen, stof | ![Half bewolkt: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) |
| **Bewolkt** | drijvende wolkenschaduwen, gedempte foto | ![Bewolkt: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) |
| **Regen** | fijne strepen in drie dieptes; druppels op het glas glijden, smelten samen en breken de foto | ![Regen: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) |
| **Stortregen** | dichtere regen met gordijnen, meer en grotere druppels | ![Stortregen: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) |
| **Onweer** | vertakte bliksem die de scène verlicht, regen | ![Onweer: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) |
| **Sneeuw** | vlokken in drie dieptes, kristallen die op het glas smelten, rijp in de hoeken | ![Sneeuw: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) |
| **Hagel** | hagelstenen die van het glas stuiteren | ![Hagel: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) |
| **Mist** | beslagen glas, straaltjes trekken heldere sporen | ![Mist: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) |
| **Winderig** | aanzwellende en afnemende windstoten, wolkenflarden, stof in drie dieptes | ![Winderig: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) |
| **Heldere nacht** | twinkelende sterren alleen in donkere delen van de foto, vallende sterren | ![Heldere nacht: animatie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) |

Opgenomen in de emulator (profiel Shelly Wall Display XL) met de HA-Panel-foto’s. Android 8-apparaten (X2) tekenen de helft van de deeltjes met 20 fps. **Schermbeveiliging › Voorbeeld › Schermbeveiliging bekijken** (vanaf app 3.3.8) laat het display de schermbeveiliging onzichtbaar opbouwen met zijn eigen instellingen en een beeld sturen; inhoud, fotobron, weer en tijd van de dag kun je alleen voor het voorbeeld wisselen, er wordt niets opgeslagen. Draait de schermbeveiliging al, dan blijft die ongewijzigd; het voorbeeld wordt er onzichtbaar naast gebouwd, dus de keuze werkt dan ook (vanaf app 3.3.8). **Foto’s › Voorbeeld** toont per display en met zijn instellingen de foto’s waaruit de schermbeveiliging kiest, elk met trefwoorden gekleurd naar reden (weer, dagdeel, seizoen, regio, onderwerp), plus de animatie van het gekozen weer; ongeschikte Pixabay-foto’s kun je er meteen uitfilteren. Het display hoeft niet te draaien. **Uitproberen › Tijdstip testen** toont 2 minuten lang elk tijdstip terwijl de schermbeveiliging loopt. Repositoryfoto’s die al druppels op glas tonen, worden tijdens de animatie overgeslagen.

</details>

<details>
<summary>Fotowissel en overgang</summary>

| Instelling | Opties |
|---|---|
| Fotowissel | triggers, vrij te combineren: na een tijd, bij wisseling van tijdstip (Weer, Thema, Eigen: foto’s passen dan bij ochtend, dag, avond of nacht), bij weerwissel (Weer); geen = eerste beeld blijft. Afbeeldingsentiteiten: *Wisselen na* plus vernieuwingsinterval |
| Overgang | overvloeien, overvloeien met trage zoom (Ken Burns), harde overgang |
| Overgangsduur | 200–5000 ms (niet bij *harde overgang*) |

</details>
