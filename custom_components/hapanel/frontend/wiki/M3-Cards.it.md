# M3 Cards

HA Panel disegna in modo nativo tutte le **67 card e il badge** di [M3 Cards](https://github.com/j0sp0r/m3-cards): lo stesso YAML del browser, senza WebView.

![Quattro viste con card M3 su uno Shelly Wall Display XL: casa, energia, stato e dispositivi](../images/screens/m3-overview-light.jpg)

## Configurazione

1. Installa M3 Cards come al solito in Home Assistant (HACS/Marketplace). Browser ed editor ne hanno ancora bisogno.
2. Costruisci la plancia con card `custom:m3-…` nell’editor di HA.
3. Assegna la plancia al display. Fatto.

> [!TIP]
> Chiaro e scuro seguono la modalità del tema del display; `color`, `accent` e i colori di stato vengono dalla configurazione della card, come nel browser.

## Cosa cambia sul display

| Se … | allora … |
|---|---|
| una card cerca da sé le entità (batteria, aperture, perdite …) | interroga direttamente Home Assistant, anche per entità non usate altrove |
| una card mostra energia | usa le stesse statistiche giornaliere della plancia energia di HA |
| usi la barra di navigazione | si aggancia al bordo dello schermo e lascia spazio all’ultima card |
| tocchi l’hash di una card popup | si apre come un pop-up di Bubble Card |
| tocchi la card di ricerca | si apre la ricerca entità dell’app |

<details>
<summary>Card supportate</summary>

| Gruppo | Card |
|---|---|
| Base | light, button, chip buttons, heading, cover, cover mini, climate, climate mini, **badge** (`m3-badge`) |
| Ora e meteo | clock (tiles, shapes, lockscreen, scallop, ring), time (presets, compact, wheel), weather |
| Stanza e media | room, media (full, compact, mini, volume only) |
| Stato e aiuti | gauge, group, progress, battery, counter, status, timer, availability, popup, search |
| Energia | power list, top consumers, power summary, tariff, dynamic tariff, cost, energy, energy flow, energy usage, solar battery, supply, multi graph |
| Sicurezza e presenza | alarm, lock, openings, leak, occupancy, presence, check-in |
| Clima e luce | heating, humidifier, climate overview, lights overview |
| Casa e dispositivi | updates, to-do, calendar, waste collection, NAS / system monitor, router, router diagnostics, network devices, vacuum, vacuum maintenance, camera, doorbell, appliance, remote, 3D printer, vehicle, aquarium, plants, pet, public transport departures |
| Dettaglio e navigazione | detail view, navigation bar (footer, floating, segmented, sheet, header) |

</details>

<details>
<summary>Limiti noti</summary>

- Card clima: gli stili `expressive` e `active_fill` sono disegnati come lo stile standard.
- Card media: la libreria apre il browser multimediale dell’app invece del pannello integrato.
- Card stanza: ancora niente immagine banner né chip di anteprima.
- Panoramica luci: toccare una luce apre la finestra di dettaglio.
- I filtri per etichetta (`labels`) sono ignorati per ora.
- Card di ricerca: solo ricerca entità, niente Assist.
- Barra di navigazione: un `path` relativo risulta attivo su ogni vista.

Qualcosa appare diverso dal browser? Apri una [segnalazione](https://github.com/chochb/HA-Panel/issues/new) con lo YAML
della card e uno screenshot di entrambi.

</details>

<details>
<summary>Ringraziamenti</summary>

Design, opzioni e comportamento delle card: [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards). HA Panel le ridisegna
solo in modo nativo; segnala i problemi specifici del display a HA Panel, non a M3 Cards.

</details>
