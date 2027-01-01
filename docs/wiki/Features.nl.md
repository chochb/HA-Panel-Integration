# Functies

Wat het display naast het dashboard biedt: hardware (relais, sensoren, knoppen), spraakassistent, Bluetooth-proxy en camera.

## Instellen

![Gebied Hardware in HA Panel](../images/wiki/hardware-setup.nl.jpg)

1. **HA Panel** › display › gebied **Hardware en aanwezigheid**, kaarten *Relais en ingangen*, *Sensoren en camera*, *Bluetooth*.
2. **Relais en ingangen**: zet uit wat niet is aangesloten; de entiteiten verdwijnen.
3. **Sensoren en camera**: licht, nabijheid, temperatuur (met correctie), camera op tablets.
4. **Bluetooth**: Bluetooth-proxy; voeg daarna het ESPHome-apparaat toe dat HA vindt.
5. **Muziekspeler (Sendspin)**: het display wordt een speler in Music Assistant.

![Gebied Spraakassistent in HA Panel](../images/wiki/voice-setup.nl.jpg)

1. **HA Panel** › display › gebied **Spraakassistent**.
2. **Algemeen**: aanzetten; de eigen instelling van Home Assistant opent (assistent, stem, test activeringswoord). Kies het **Activeringswoord** en optioneel een **Tweede activeringswoord**.
3. **Herkenning**: gevoeligheid en het geluid als het activeringswoord gehoord wordt (**Beluisteren** speelt het af). **Toon na het spreken** (standaard uit) geeft een korte toon op het display zodra je klaar bent met spreken, zodat je weet dat de assistent bezig is.

## Typische situaties

| Ik wil … | Instelling |
|---|---|
| dat de ingebouwde temperatuur klopt met mijn thermometer | **Temperatuurcorrectie** onder *Sensoren*, bijv. −3,5 °C |
| dat de SW-ingang relais 1 schakelt | gebied *Gebaren en knoppen* › ingang › *Entiteit schakelen* |
| dat een LED van een XL-knop toont dat het alarm aan staat | *Knop-LED n* schakelen in een automatisering |
| dat spraak 's nachts niet reageert | *Gepauzeerd*, bij voorkeur in de modus *Slapen* |
| antwoorden en timers via een luidspreker (HomePod, Sonos, Music Assistant) | kaart *Uitvoer*: **Luidspreker**, dan *Spraakantwoorden en mededelingen*; kaart *Timer*: *Einde timer op* |
| horen dat mijn zin is aangekomen terwijl het antwoord nog even duurt (vooral met luidspreker) | **Toon na het spreken** (kaart *Herkenning*); hij komt altijd van het display |
| te vaak „geen tekst herkend” | **Microfoonvolume** 2× tot 4× (kaart *Microfoon*) |
| dat antwoorden eerder beginnen | een assistent die streamt (LLM + streaming-TTS, bijv. HA Cloud of Piper) |
| „Zet een pastatimer van 8 minuten” | werkt zodra spraak aan staat, zie [Timers](Notifications.nl.md#timers) |

## In detail

<!-- help:hardware -->
<details><summary>Hardware</summary>
<a id="hardware"></a>

Uitgeschakelde hardware wordt niet meer gelezen en de entiteiten verdwijnen uit HA: minder belasting en rommel. Een relais dat de thermostaat gebruikt, blijft vergrendeld. Elke regel toont waarvoor de functie nu wordt gebruikt (bijv. lichtsensor regelt de helderheid, knoppen toegewezen).

Welke regels er zijn, hangt af van het apparaat: Shelly-displays hebben relais, ingang en sensoren (X1 zonder nabijheid, X2 één relais); NSPanel Pro Gen1 licht en nabijheid, Gen2 ook 2 relais; tablets licht, nabijheid en camera.

**Temperatuurcorrectie**: het display warmt zichzelf op, de ingebouwde sensor meet vaak te warm (X2 ongeveer 3 tot 4 °C). Voer het verschil met een referentiethermometer in; HA, het display en de thermostaat gebruiken de gecorrigeerde waarde.

**Camera (beweging)**: de frontcamera herkent beweging op het display zelf, zonder beelden op te slaan of te versturen. HA krijgt alleen beweging ja/nee; het wekt zoals nabijheid.

</details>
<!-- /help:hardware -->

<!-- help:voice -->
<details><summary>Spraakassistent</summary>
<a id="voice"></a>

Het display luistert lokaal naar het activeringswoord en stuurt de spraak dan naar HA Assist (Instellingen › Spraakassistenten). De entiteit *Assistent* van het display kiest welke assistent antwoordt.

Hogere gevoeligheid hoort zachtere of verdere spraak, maar slaat vaker per ongeluk aan. *Gepauzeerd* stopt luisteren, geluid en gloed zonder spraak uit te zetten; aankondigingen en timers werken door.

**Luidspreker** (kaart *Uitvoer*): spraakantwoorden en mededelingen via een mediaspeler in plaats van, of naast, het display. Vervolgvragen werken: het display luistert weer zodra de luidspreker klaar is. Geldt voor spraak via HA Panel en via ESPHome. Is de luidspreker niet bereikbaar, dan speelt het display het antwoord zelf. Bij Music Assistant-spelers kan het **aankondigingsgeluid** (ruim 2 s) uit, helemaal met *Nooit* of met *Niet bij spraakantwoorden* alleen voor spraakantwoorden: antwoorden beginnen dan eerder, aankondigingen houden hun geluid. Het einde van timers heeft een eigen regel *Geluid voor einde timer* in de kaart *Timer*.

</details>
<!-- /help:voice -->

<details>
<summary>Tweede activeringswoord, eigen woorden</summary>

Het **Tweede activeringswoord** heeft eigen gevoeligheid, geluid, volume en kleur; de entiteit **Assistent 2** kiest de assistent (zoals Voice PE). Beide zijn tegelijk actief; vervolgvragen blijven bij het woord dat begon.

**Eigen activeringswoord**: het adres van een microWakeWord v2-model (manifest `.json` met de `.tflite` ernaast), bijv. bestanden in `/config/www/wakewords/` en het adres `/local/wakewords/hey_aether.json`. Het display downloadt en controleert het één keer. Lukt laden niet, dan gebruikt het display *Okay Nabu* en toont HA een reparatie. Met spraak via ESPHome komen eigen woorden uit `/config/custom_wake_words/`.

</details>

<details>
<summary>Microfoon, visuele aanwijzing</summary>

**Microfoon**: Home Assistant kan het geluid bewerken voor de herkenning, zoals bij ESPHome-satellieten: **Automatische versterking** (0–31 dB), **Ruisonderdrukking** en **Microfoonvolume** (Standaard, 2× … 10×). Is spraak te zacht, verhoog dan eerst het volume (2× tot 4×); te veel vervormt. Alles standaard uit, voor beide activeringswoorden.

**Visuele aanwijzing** (standaard uit): **Lichtrand**, **Bel** of **Beide** in een kleur naar keuze; toont luisteren, denken, antwoord en fout, ook boven de schermbeveiliging.

</details>

<details>
<summary>Spraak via ESPHome</summary>

Met de spraakassistent aan is het display ook een ESPHome-apparaat (hetzelfde als voor de Bluetooth-proxy). Zodra HA het heeft toegevoegd onder *Instellingen › Apparaten & diensten › ESPHome*, werkt spraak op de standaard ESPHome-manier, zoals bij Voice PE: het ESPHome-apparaat krijgt de satelliet, activeringswoorden 1 en 2, assistenten 1 en 2, detectie van einde spraak en de timerlijst.

HA Panel schakelt vanzelf om: de eigen satelliet- en assistent-entiteiten worden verwijderd en hun entiteit-ID's gaan naar de ESPHome-entiteiten (automatiseringen blijven werken), activeringswoorden en assistenten worden overgenomen, en een eigen woord wordt gekopieerd naar `/config/custom_wake_words/` (een reparatie vraagt één herstart). Geluid, aanwijzing en microfoon blijven in HA Panel; **ESPHome-apparaat openen** leidt naar de rest. Terug: de ESPHome-vermelding uitschakelen.

**Verificatie van het activeringswoord** (Home Assistant 2026.12, *Instellingen › Systeem › Labs › Next-generation voice*): het display stuurt de laatste 1,5 s geluid mee; gong en gloed komen pas als HA het woord heeft geaccepteerd. Werkt als elk gekozen woord een verifier heeft (*Okay Nabu*, *Hey Jarvis*, *Hey Mycroft*). Met dank aan @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

</details>

<details>
<summary>Knop-LED's (Wall Display XL)</summary>

Elk van de vier knoppen heeft een LED, *Knop-LED 1* … *Knop-LED 4* (van boven naar beneden), als schakelaars in HA, bijv. om te tonen dat een lamp of het alarm aan is.

</details>

<details><summary>Muziekspeler (Sendspin)</summary>

Vanaf app 3.4.11b2 en integratie 3.3.3b3 kan het display muziek van [Music Assistant](https://www.music-assistant.io/) afspelen als **Sendspin**-speler, synchroon met je andere Sendspin-spelers.

1. **HA Panel** › display › gebied **Hardware en aanwezigheid** › kaart *Muziekspeler (Sendspin)* › **Muziekspeler** aan.
2. Het display vindt Music Assistant zelf. Zo niet, vul het adres in bij **Server**, bijv. `192.168.1.5:8927`.
3. **Koppelen:** kies in Music Assistant bij de nieuwe speler *Koppelen* en vul het **koppeltoken** van de kaart in (knop *Kopiëren*). Of zet **Toestaan zonder koppelen** aan – dan mag elke Sendspin-server in je netwerk het display gebruiken.
4. De speler verschijnt in Music Assistant (en als `media_player` in HA) met de naam van het display.

Terwijl de spraakassistent luistert of antwoordt, is de muziek gedempt en komt daarna terug. De speler gebruikt weinig geheugen (in rust ongeveer 17 MB meer) en houdt geen audiofocus vast zolang er niets speelt. Status op het display: *Instellingen › Verbinding › Muziekspeler*.

</details>
