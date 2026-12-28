# M3 Cards

HA Panel tekent alle **67 kaarten en de badge** van [M3 Cards](https://github.com/j0sp0r/m3-cards) native: dezelfde YAML als in de browser, zonder WebView.

![Vier weergaven met M3-kaarten op een Shelly Wall Display XL: home, energie, status en apparaten](../images/screens/m3-overview-light.jpg)

## Instellen

1. Installeer M3 Cards zoals gewoonlijk in Home Assistant (HACS/Marketplace). Browser en dashboardeditor hebben het nog steeds nodig.
2. Bouw je dashboard met `custom:m3-…`-kaarten in de HA-editor.
3. Wijs het dashboard toe aan het display. Klaar.

> [!TIP]
> Licht en donker volgen de themamodus van het display; `color`, `accent` en statuskleuren komen uit de kaartconfiguratie, zoals in de browser.

## Wat anders is op het display

| Als … | dan … |
|---|---|
| een kaart zelf haar entiteiten zoekt (accu, openingen, lekkage …) | vraagt ze Home Assistant direct, ook naar entiteiten die nergens anders gebruikt worden |
| een kaart energie toont | gebruikt ze dezelfde dagstatistieken als het HA-energiedashboard |
| je de navigatiebalk gebruikt | dokt hij aan de schermrand en houdt ruimte vrij voor de laatste kaart |
| je op de hash van een popupkaart tikt | opent ze als een Bubble Card-pop-up |
| je op de zoekkaart tikt | opent de entiteitszoekfunctie van de app |

<details>
<summary>Ondersteunde kaarten</summary>

| Groep | Kaarten |
|---|---|
| Basis | light, button, chip buttons, heading, cover, cover mini, climate, climate mini, **badge** (`m3-badge`) |
| Tijd en weer | clock (tiles, shapes, lockscreen, scallop, ring), time (presets, compact, wheel), weather |
| Ruimte en media | room, media (full, compact, mini, volume only) |
| Status en hulpmiddelen | gauge, group, progress, battery, counter, status, timer, availability, popup, search |
| Energie | power list, top consumers, power summary, tariff, dynamic tariff, cost, energy, energy flow, energy usage, solar battery, supply, multi graph |
| Beveiliging en aanwezigheid | alarm, lock, openings, leak, occupancy, presence, check-in |
| Klimaat en licht | heating, humidifier, climate overview, lights overview |
| Huis en apparaten | updates, to-do, calendar, waste collection, NAS / system monitor, router, router diagnostics, network devices, vacuum, vacuum maintenance, camera, doorbell, appliance, remote, 3D printer, vehicle, aquarium, plants, pet, public transport departures |
| Detail en navigatie | detail view, navigation bar (footer, floating, segmented, sheet, header) |

</details>

<details>
<summary>Bekende beperkingen</summary>

- Klimaatkaart: de stijlen `expressive` en `active_fill` worden als de standaardstijl getekend.
- Mediakaart: de mediabibliotheek opent de mediabrowser van de app in plaats van het ingebouwde paneel.
- Ruimtekaart: nog geen bannerafbeelding en geen peek-chips.
- Lichtenoverzicht: tikken op een lamp opent het meer-info-venster.
- Labelfilters (`labels`) worden voorlopig genegeerd.
- Zoekkaart: alleen entiteiten zoeken, geen Assist.
- Navigatiebalk: een relatief `path` telt op elke weergave als actief.

Ziet iets er anders uit dan in de browser? Open een [issue](https://github.com/chochb/HA-Panel/issues/new) met de
kaart-YAML en een screenshot van beide.

</details>

<details>
<summary>Dank</summary>

Kaartontwerp, opties en gedrag: [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards). HA Panel tekent ze alleen native
na; meld displayspecifieke problemen bij HA Panel, niet bij M3 Cards.

</details>
