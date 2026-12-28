# Functies

Wat het scherm naast het dashboard kan: hardware, spraakassistent, Bluetooth-proxy en camera.

## Instellen

1. Open **HA Panel** in de zijbalk, kies het scherm, sectie **Hardware**.
2. Zet uit wat je niet nodig hebt; de entiteiten verdwijnen.

<!-- help:hardware -->
<a id="hardware"></a>

## Hardware

Uitgeschakelde hardware wordt niet meer uitgelezen en de entiteiten verdwijnen uit HA, wat belasting en rommel vermindert.

Een relais dat door de thermostaat wordt gebruikt, blijft vergrendeld. De Bluetooth-proxy stuurt pakketten via ESPHome door naar HA; voeg het daarna toe onder ontdekte apparaten.

Camera (beweging): de frontcamera herkent beweging op het display zelf, zonder beelden op te slaan of te versturen. HA krijgt alleen beweging ja/nee; ze wekt zoals nadering.

Welke regels verschijnen, hangt af van het apparaat: Shelly-displays hebben relais, ingang en sensoren (de X1 zonder nadering; de X2 heeft één relais, vanaf app 3.4 verschijnt alleen relais 1); NSPanel Pro Gen1 alleen licht en nadering, Gen2 daarnaast 2 relais; tablets licht, nadering en camera.

**Temperatuurcorrectie** (onder Sensoren, vanaf integratie 3.1.1b6 en app 3.3.2b7): het display warmt zichzelf op (elektronica, achtergrondverlichting), daardoor meet de ingebouwde sensor vaak te warm, bij de X2 zo'n 3 tot 4 °C. Vul het verschil met een referentiethermometer in, bijv. −3,5 °C (−10 tot +10 °C, stappen van 0,1). Het display past het zelf toe: de temperatuursensor in HA, het display en een thermostaat met de displaysensor zien dezelfde waarde, ook zonder HA. Als entiteit in het apparaat via het oog-symbool.

**Knop-LED’s** (Wall Display XL, vanaf integratie 3.2.0 en app 3.4): elk van de vier knoppen heeft een LED, van boven naar beneden *Knop-LED 1* … *Knop-LED 4*, als schakelaars in HA. Bijvoorbeeld om te tonen dat een lamp of het alarm aan staat.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Spraakassistent

Het display luistert lokaal naar het activeringswoord en stuurt daarna spraak naar HA Assist (Instellingen › Spraakassistenten). De entiteit Assistent van het display bepaalt welke assistent antwoordt.

**Instellen in Home Assistant**: direct na het inschakelen opent de installatie van Home Assistant voor spraaksatellieten (activeringswoord testen, assistent en stem kiezen), zoals *Spraakassistent instellen* op de apparaatpagina. Later via **Instellen …** in de kaart. Is het venster nog niet geladen, dan opent de apparaatpagina.

Hogere gevoeligheid herkent zachtere of verdere spraak, maar kan vaker per ongeluk activeren.

**Geluid**: een korte toon wanneer het activeringswoord herkend is (meerdere tonen of geen) met eigen volume; **Beluisteren** speelt hem af op het display.

**Visuele aanwijzing** (optioneel, standaard uit): **Lichtrand**, **Bel** of **Beide**, in een kleur naar keuze. Toont luisteren, nadenken, antwoord en fout, ook boven de schermbeveiliging.

**Gepauzeerd**: luistert niet naar het activeringswoord, geen toon, geen lichtrand, zonder de spraakassistent uit te zetten. Satelliet, assistenten en ESPHome-apparaat blijven, bij hervatten start geen installatie; aankondigingen en timers werken door. Bedoeld voor modi zoals *Do not disturb* (zie [Modi](Modes.nl.md)). Als entiteit: schakelaar *Spraak gepauzeerd* (oog-symbool).

Tweede activeringswoord: kies onder **Tweede activeringswoord** een extra woord. Het heeft eigen gevoeligheid, geluid, volume en kleur, en de entiteit **Assistent 2** bepaalt zijn assistent (zoals bij Voice PE). Beide woorden zijn tegelijk actief; vervolgvragen blijven bij het woord waarmee het gesprek begon.

Snelle antwoorden: als de assistent zijn antwoord streamt (LLM-gespreksagent met een TTS-engine die streaming ondersteunt, bijv. Home Assistant Cloud of Piper), begint het display al na de eerste zin te spreken in plaats van op het hele antwoord te wachten. Andere assistenten werken zoals voorheen.

Eigen activeringswoord: vul onder **Eigen activeringswoord** het adres in van een microWakeWord-v2-model, in hetzelfde formaat als ESPHome: het manifest (.json) met het .tflite-model ernaast. Zet beide bestanden bijv. in `/config/www/wakewords/` en vul `/local/wakewords/hey_aether.json` in (een volledig http(s)-adres werkt ook). Het display downloadt en controleert het model één keer; daarna staat het onder de naam uit het manifest bij woord 1 of 2. Laadt het niet, dan luistert het display naar het ingebouwde woord (*Okay Nabu*, woord 2 uit) en toont Home Assistant een reparatie met de reden. Vereist app 3.3.9 of nieuwer. Bij spraak via ESPHome (zie *Via ESPHome* hieronder) komen eigen wekwoorden in plaats daarvan uit `/config/custom_wake_words/`; HA Panel kopieert een bestaand woord daarheen bij de overstap.

**Microfoon** (vanaf integratie 3.2.1b1, elke app-versie): eindigen veel opdrachten met *„Geen tekst herkend”*, dan is de microfoon van het display te zacht voor spraakherkenning. Onder **Microfoon** bewerkt Home Assistant het geluid vóór de herkenning, met dezelfde instellingen als ESPHome-spraaksatellieten: **Automatische versterking** (0–31 dB, versterkt zachte spraak), **Ruisonderdrukking** (uit tot maximaal, filtert ventilatoren of brom) en **Microfoonvolume** (Standaard, 2× tot 10×; in de entiteit als factor 1–10). Is de spraak gewoon te zacht, verhoog dan eerst het microfoonvolume (bijv. 2× tot 4×; dit loste Int#64 op); te veel vervormt het geluid. Automatische versterking en ruisonderdrukking kunnen daarnaast helpen. Alle drie staan standaard uit en gelden voor beide activeringswoorden. Ze bestaan ook als entiteiten van het display (oog-symbool).

**Via ESPHome** (vanaf integratie 3.2.2 en app 3.4.2): met de spraakassistent aan is het display ook een ESPHome-apparaat (hetzelfde als voor de Bluetooth-proxy, via het MAC-adres gekoppeld aan het HA Panel-apparaat). Zodra Home Assistant het heeft toegevoegd onder *Instellingen › Apparaten & diensten › ESPHome*, loopt spraak via de standaard ESPHome-weg, zoals bij Voice PE: het ESPHome-apparaat krijgt de satelliet, **Activeringswoord** 1 en 2, **Assistent** 1 en 2, detectie van einde spraak en de timerlijst. Eigen activeringswoorden komen dan uit `/config/custom_wake_words/` (manifest .json en .tflite met dezelfde naam, gelezen bij het starten van Home Assistant) en zijn net als de ingebouwde te kiezen. HA Panel schakelt zelf om: de eigen satelliet- en assistent-entiteiten vervallen en hun entiteit-ID's gaan naar de ESPHome-entiteiten (automatiseringen blijven werken), assistenten en activeringswoorden worden overgenomen, de ruimte gaat naar het ESPHome-apparaat als dat er geen heeft, en een eigen woord uit `/config/www` wordt gekopieerd naar `/config/custom_wake_words/` (een reparatie vraagt om één herstart). De overige ESPHome-entiteiten (activeringswoorden, detectie van einde spraak, Bluetooth-proxy, timerlijst) krijgen hetzelfde begin van de entiteit-ID als de HA Panel-entiteiten, en de in HA Panel ingestelde activeringswoorden blijven behouden. Toon, weergave en microfoon blijven in deze kaart; **ESPHome-apparaat openen** leidt naar de rest. Het ESPHome-apparaat heeft ook de schakelaar **Bluetooth proxy** en de kaart **Instellen** van Home Assistant; **Configureren** in de apparaatinfo (ook bij het HA Panel-apparaat) opent deze zijbalk met het display. Terug: schakel de ESPHome-vermelding uit – HA Panel neemt satelliet en assistenten weer over onder de oude entiteit-ID's. Doe dit vóór het installeren van een integratie ouder dan 3.2.2.

**Controle van het activeringswoord** (vanaf app 3.4.5 en Home Assistant 2026.12, alleen bij spraak via ESPHome): als Home Assistant het activeringswoord een tweede keer controleert (Instellingen › Systeem › Labs › *Next-generation voice*; HA installeert daarvoor de app *Voice Support*), stuurt het display de laatste 1,5 s geluid mee. Toon en gloed komen pas als HA het woord heeft geaccepteerd (meestal na ongeveer 0,4 s); wijst HA het af, dan luistert het display stil verder. HA controleert alleen als alle gekozen activeringswoorden een controleur hebben (nu *Okay Nabu*, *Hey Jarvis* en *Hey Mycroft*, geen eigen woorden); anders blijft alles zoals het was. Met app 3.4.5 kon Home Assistant na het wisselen van een activeringswoord bij de oude stand blijven (nog geen controle, of **Activeringswoord 2** op "geen woord"); vanaf app 3.4.6 geldt de wissel meteen. Met dank aan @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

**Spraaktimers** (vanaf integratie 3.2.0 en app 3.4): zeg bijv. *„Zet een timer op 10 minuten”*. Lopende timers verschijnen als live-activiteit (vanaf app 3.4.6), net als die van de meldingsdienst: als balk onder de kopregel of als live-badge, afhankelijk van de instelling van het display (ook op de schermbeveiliging), met naam, aftelling en voortgang; wegvegen klapt hem in, de timer loopt door. Als een timer afloopt, toont de integratie een live-melding op dat display (zonder knoppen; tikken of wegvegen bevestigt hem op alle displays); optioneel pulseert de schermrand oranje. Tikken op een lopende timer toont *+5 min*, *Resterende tijd …*, *Pauze*/*Hervatten* en *Stoppen* (app 3.4.6, integratie 3.2.7); het eindgeluid is per display in te stellen (uit, systeemgeluid, wekker, activeringswoordtonen). Meer: [Meldingen › Spraaktimers](Notifications.md#voice-timers).

<!-- /help:voice -->
