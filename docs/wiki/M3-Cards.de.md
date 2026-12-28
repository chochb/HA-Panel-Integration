# M3 Cards

HA Panel zeichnet alle **67 Karten und das Badge** von [M3 Cards](https://github.com/j0sp0r/m3-cards) nativ: dasselbe YAML wie im Browser, ohne WebView.

![Vier Ansichten mit M3-Karten auf einem Shelly Wall Display XL: Home, Energie, Status und Geräte](../images/screens/m3-overview-light.jpg)

## Einrichten

1. M3 Cards wie gewohnt in Home Assistant installieren (HACS/Marketplace). Browser und Dashboard-Editor brauchen es weiterhin.
2. Das Dashboard mit `custom:m3-…`-Karten im HA-Editor bauen.
3. Das Dashboard dem Display zuweisen. Fertig.

> [!TIP]
> Hell und dunkel folgen dem Theme-Modus des Displays; `color`, `accent` und Zustandsfarben kommen wie im Browser aus der Kartenkonfiguration.

## Was am Display anders ist

| Wenn … | dann … |
|---|---|
| eine Karte ihre Entitäten selbst sucht (Akku, Öffnungen, Leck …) | fragt sie Home Assistant direkt, auch nach Entitäten, die sonst nirgends genutzt werden |
| eine Karte Energie zeigt | nutzt sie dieselben Tagesstatistiken wie das HA-Energie-Dashboard |
| du die Navigationsleiste nutzt | dockt sie am Bildschirmrand an und hält Platz für die letzte Karte frei |
| du den Hash einer Popup-Karte tippst | öffnet sie wie ein Bubble-Card-Pop-up |
| du die Suchkarte tippst | öffnet die Entitätssuche der App |

<details>
<summary>Unterstützte Karten</summary>

| Gruppe | Karten |
|---|---|
| Grundlagen | light, button, chip buttons, heading, cover, cover mini, climate, climate mini, **badge** (`m3-badge`) |
| Zeit und Wetter | clock (tiles, shapes, lockscreen, scallop, ring), time (presets, compact, wheel), weather |
| Raum und Medien | room, media (full, compact, mini, volume only) |
| Status und Helfer | gauge, group, progress, battery, counter, status, timer, availability, popup, search |
| Energie | power list, top consumers, power summary, tariff, dynamic tariff, cost, energy, energy flow, energy usage, solar battery, supply, multi graph |
| Sicherheit und Anwesenheit | alarm, lock, openings, leak, occupancy, presence, check-in |
| Klima und Licht | heating, humidifier, climate overview, lights overview |
| Haus und Geräte | updates, to-do, calendar, waste collection, NAS / system monitor, router, router diagnostics, network devices, vacuum, vacuum maintenance, camera, doorbell, appliance, remote, 3D printer, vehicle, aquarium, plants, pet, public transport departures |
| Detail und Navigation | detail view, navigation bar (footer, floating, segmented, sheet, header) |

</details>

<details>
<summary>Bekannte Lücken</summary>

- Klimakarte: die Stile `expressive` und `active_fill` werden wie der Standardstil gezeichnet.
- Medienkarte: die Medienbibliothek öffnet den Medienbrowser der App statt des eingebetteten Bereichs.
- Raumkarte: noch kein Bannerbild und keine Peek-Chips.
- Lichtübersicht: Tippen auf ein Licht öffnet den Mehr-Infos-Dialog.
- Label-Filter (`labels`) werden vorerst ignoriert.
- Suchkarte: nur Entitätssuche, kein Assist.
- Navigationsleiste: ein relativer `path` gilt auf jeder Ansicht als aktiv.

Sieht etwas anders aus als im Browser? Ein [Issue](https://github.com/chochb/HA-Panel/issues/new) mit dem Karten-YAML
und einem Screenshot von beiden öffnen.

</details>

<details>
<summary>Dank</summary>

Kartendesign, Optionen und Verhalten: [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards). HA Panel zeichnet sie nur
nativ nach; displayspezifische Probleme bitte an HA Panel melden, nicht an M3 Cards.

</details>
