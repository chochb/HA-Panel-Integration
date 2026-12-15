# Installatie

Installeer de integratie één keer; daarna stel je elk display in met een wizard in Home Assistant.

![Installatiewizard](../images/wiki/install-wizard.svg)

## Instellen

1. Instellingen › **Marketplace** (HA 2026.11+) of **HACS** › repository `https://github.com/chochb/HA-Panel-Integration` toevoegen, **HA Panel** installeren, Home Assistant herstarten.
2. Instellingen › Apparaten en diensten › **Integratie toevoegen** › *HA Panel*. Zo komt de pagina **HA Panel** in de zijbalk.
3. Zet op het display één keer **adb via wifi** aan (zie hieronder).
4. Het display verschijnt onder Instellingen › Apparaten en diensten › **Ontdekt**. Klik **Toevoegen** (of *Apparaat toevoegen* › IP-adres).
5. Volg de wizard: wat HA Panel vervangt → adb → dashboard → functies → Shelly-entiteiten → zelftest.

> [!TIP]
> Shelly Wall Displays die al in de Shelly-integratie zitten, worden vanzelf ontdekt. Kies **Overnemen** in de wizard; je automatiseringen werken dan verder met dezelfde entiteit-ID’s.

## Typische situaties

| Als … | dan … |
|---|---|
| het een Shelly Wall Display in de Shelly-integratie is | verschijnt het onder *Ontdekt* |
| het een NSPanel Pro of tablet is | *Apparaat toevoegen* › IP-adres, of installeer de app zelf |
| je de app zelf installeerde en het HA-adres invulde | wacht het display onder *Ontdekt* op goedkeuring |
| poort 5555 niet antwoordt | toont de wizard de adb-handleiding voor dit model |
| het display vraagt „USB-foutopsporing toestaan?” | vink **Altijd toestaan vanaf deze computer** aan en tik **Toestaan** |
| de zelftest rode punten toont | los ze op en klik **Opnieuw controleren** (ook later onder *Systeem › Diagnose*) |

<details>
<summary>Vereisten</summary>

- Home Assistant 2025.1 of nieuwer (Marketplace vanaf 2026.11, daarvoor HACS)
- Elk apparaat met Android 7.0 of nieuwer in hetzelfde netwerk, bijv. een tablet of een wandpaneel. Extra
  hardware-ondersteuning voor Shelly Wall Display (X1, X1i, X2, X2i, XL) en Sonoff NSPanel Pro (Gen1, Gen2)
- adb via wifi één keer aangezet; op sommige apparaten heb je daarvoor een computer met `adb` en een USB-kabel nodig

</details>

<details>
<summary>adb op een Shelly Wall Display</summary>

1. Display: Instellingen › Algemeen › Over het apparaat. Tik op de regels **Firmware (F)** en **Hardware (H)**:
   - firmware 2.8.4 en 2.8.5, alle modellen: `H F H H F F F F`
   - firmware t/m 2.8.3: `F H F F H F H H`
2. De Shelly-ontwikkelaarsopties openen. Tik **Android-instellingen openen** › Ontwikkelaarsopties › **USB-foutopsporing** aan.
3. Vanaf firmware 2.8.5: zet **Enable ADB over WiFi** aan. Oudere firmware: sluit een computer via USB aan, voer
   `adb devices` uit (bevestig op het display) en `adb tcpip 5555`, koppel los. Poort 5555 blijft open na herstarts.

**Firmware 2.8.6:** de tikvolgorde opent de ontwikkelaarsopties niet meer ([ShellyElevate #125](https://github.com/RapierXbox/ShellyElevate/issues/125)). Terugweg
zonder het display te openen: stuur `curl -X POST http://<IP>/rpc/Shelly.UninstallAllUpdates` vanaf een computer in hetzelfde netwerk (met apparaatwachtwoord voeg
`--digest -u admin:<wachtwoord>` toe). Het display gaat terug naar de fabrieksfirmware. **Het wordt daarbij teruggezet naar
fabrieksinstellingen**: wifi blijft, Shelly-instellingen en scènes gaan verloren. Zet daarna adb aan zoals hierboven en
installeer HA Panel. Blijf op die firmware of werk hooguit bij naar 2.8.5; of adb een update naar 2.8.6 overleeft, is nog
niet bekend.

</details>

<details>
<summary>Firmware 2.8.6 en adb</summary>

- Tot firmware **2.8.5** werkt de ontgrendeling hierboven. Vanaf **2.8.6** heeft Shelly die verwijderd: tikken doet niets.
- Zet daarom **adb aan vóór elke firmware-update**. adb bleef aan bij updates tot 2.8.5; of het een update naar 2.8.6
  overleeft, is nog niet bekend, dus voorlopig hoogstens 2.8.5.
- De installatiewizard leest de firmware van het display en waarschuwt passend. Zolang HA Panel niet is geïnstalleerd,
  waarschuwt ook een reparatiemelding wanneer de Shelly-integratie een update na 2.8.5 aanbiedt.
- Al op 2.8.6: zie de terugweg hierboven.

</details>

<details>
<summary>adb op een NSPanel Pro, tablet of ander paneel</summary>

- **NSPanel Pro:** zie [NSPanel Pro](NSPanel-Pro.md). Het accepteert adb zonder vraag.
- **Tablets:** Android-instellingen › Over › tik 7 × op **Buildnummer** › Ontwikkelaarsopties › **USB-foutopsporing** aan.
  Android 11+: **Draadloze foutopsporing** aan; ouder: één keer via USB, `adb devices`, bevestigen, `adb tcpip 5555`.
  Sommige panelen hebben adb al aan op poort 5555.
- **Zonder adb:** installeer `hapanel.apk` zelf en vul in de app het Home Assistant-adres in. Het display wacht dan onder
  *Ontdekt* op goedkeuring. Updates en onderhoud op afstand hebben toch adb nodig.

</details>

<details>
<summary>Wat de wizard stap voor stap doet</summary>

1. **Modelkaart:** wat HA Panel op dit model vervangt, wat blijft, de weg terug.
2. **adb:** controleert poort 5555 en verbindt met de eigen adb-sleutel van de integratie (bevestigen op het display, tot 60 s).
3. **Dashboard:** voorstel = ruimtenaam van het display.
4. **Installeren:** de app wordt startscherm; HA-gebruiker, token en sleutel worden ingesteld (geen extra goedkeuring).
5. **Functies:** fabrieksinstellingen voor het modeltype (nadering, schermbeveiliging, accu-automatisering, lokale thermostaat).
   Alles kan later in de zijbalk worden gewijzigd.
6. **Shelly-entiteiten** (alleen Shelly): **Overnemen** (aanbevolen: HA Panel-entiteiten krijgen de oude ID’s,
   Shelly-entiteiten `_shelly`, de Shelly-vermelding wordt uitgeschakeld), **Parallel** of **Alleen uitschakelen**.
7. **Zelftest:** verbinding, app-versie, toegang, adb, startscherm, dashboard, scherm, klok, temperatuur, relais en
   aanwezigheid. Rode punten zeggen wat je moet doen.

Het apparaattype bepaalt wat wordt aangeboden: relais, knoppen en Stargate bij Shelly, Android-slaapstand uit en
vergrendelrecht bij de NSPanel Pro, accu en camera bij tablets.

</details>

<details>
<summary>De pagina HA Panel in de zijbalk</summary>

Kies bovenaan het display. Links staat de lijst met secties in de groepen *Weergave*, *Functies* en *Apparaat*, elk met een korte status; rechts de gekozen sectie. Op een telefoon verschijnt eerst de lijst, dan de sectie met een terugpijl. Vergrendelde instellingen tonen hun reden en leiden met *Wijzigen* naar de oorzaak; het *Overzicht* verzamelt ze onder *Meldingen*; het getal naast *Overzicht* telt ze. *Negeren* telt een bewust geaccepteerde melding niet meer (de instelling blijft), *Weer tonen* haalt genegeerde meldingen terug. Elke sectie is één kolom met kaarten (bijv. *Tijdsverloop*, *Wekken*); alleen grote groepen openen als subpagina vanuit een lijst, de padregel erboven leidt terug. Het zoekveld in de kopbalk (op de telefoon boven de lijst met secties) vindt elke instelling met haar sectie. Op desktop en tablet staan de displays als tabbladen in de kopbalk; wat niet meer past, schuift van rechts in het menu *Meer*. De volgorde wijzig je door een tabblad te slepen (met de muis, of lang drukken op een tablet) of met de pijlen onder *Volgorde wijzigen …* in *Meer*. Op een telefoon kies je het display met de pil in de kopbalk; de pijlen in die lijst wijzigen de volgorde. Verbinding, versies en bevindingen staan in de statuskaart van het *Overzicht*. De paginatitel draagt de hulp, het kaartmenu en de hoofdschakelaar van een sectie. Vóór een wijziging waardoor iets anders niet meer werkt, vraagt de pagina om bevestiging. De sectie *Modi* toont alle modi. Een sectie kan direct gelinkt worden, bijv. `/hapanel#screen`.
Statuschips tonen verbinding, versies en belasting. *?* legt de pagina uit; het boekpictogram opent deze wiki; het
info-pictogram van een kaart opent uitgebreide hulp. Het kaartmenu *⋮* zet een kaart terug of kopieert de instellingen
naar andere displays.

</details>

<details>
<summary>App-bron en updates</summary>

Integratie › **Configureren** › **Bron voor app-updates**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

Elke 15 minuten leest de integratie `hapanel.json` (versie, SHA-256, notities) en downloadt `hapanel.apk` als die nieuw
is. De vorige versie blijft bewaard (`hapanel-prev.apk`) om terug te gaan. APK’s per architectuur (`abis`) worden
gebruikt waar ze passen. Laat het veld leeg om `hapanel.apk` en `hapanel.json` zelf in `/config/hapanel/` te zetten.

Nieuwe app-versies verschijnen als `update.<display>_app`; installeren behoudt toegang, sleutel en instellingen.
Integratie-updates komen via de Marketplace (of HACS). Zie ook [Bètakanaal](Beta-Channel.md).

</details>
