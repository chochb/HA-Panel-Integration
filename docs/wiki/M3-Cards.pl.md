# M3 Cards

HA Panel rysuje natywnie **67 kart i plakietkę** z [M3 Cards](https://github.com/j0sp0r/m3-cards): ten sam YAML co w przeglądarce, bez WebView.

![Cztery widoki z kartami M3 na Shelly Wall Display XL: start, energia, stan i urządzenia](../images/screens/m3-overview-light.jpg)

## Konfiguracja

1. Zainstaluj M3 Cards jak zwykle w Home Assistant (HACS/Marketplace). Przeglądarka i edytor nadal tego potrzebują.
2. Zbuduj pulpit z kartami `custom:m3-…` w edytorze HA.
3. Przypisz pulpit do wyświetlacza. Gotowe.

> [!TIP]
> Jasny i ciemny tryb podążają za trybem motywu wyświetlacza; `color`, `accent` i kolory stanów pochodzą z konfiguracji karty, jak w przeglądarce.

## Co zmienia się na wyświetlaczu

| Jeśli … | to … |
|---|---|
| karta szuka swoich encji (bateria, otwarcia, wycieki …) | pyta Home Assistant bezpośrednio, także o encje nieużywane gdzie indziej |
| karta pokazuje energię | używa tych samych dziennych statystyk co pulpit energii HA |
| używasz paska nawigacji | przylega do krawędzi ekranu i zostawia miejsce dla ostatniej karty |
| stukasz hash karty popup | otwiera się jak pop-up Bubble Card |
| stukasz kartę wyszukiwania | otwiera się wyszukiwanie encji w aplikacji |

<details>
<summary>Obsługiwane karty</summary>

| Grupa | Karty |
|---|---|
| Podstawowe | light, button, chip buttons, heading, cover, cover mini, climate, climate mini, **badge** (`m3-badge`) |
| Czas i pogoda | clock (tiles, shapes, lockscreen, scallop, ring), time (presets, compact, wheel), weather |
| Pokój i multimedia | room, media (full, compact, mini, volume only) |
| Stan i pomocniki | gauge, group, progress, battery, counter, status, timer, availability, popup, search |
| Energia | power list, top consumers, power summary, tariff, dynamic tariff, cost, energy, energy flow, energy usage, solar battery, supply, multi graph |
| Bezpieczeństwo i obecność | alarm, lock, openings, leak, occupancy, presence, check-in |
| Klimat i światło | heating, humidifier, climate overview, lights overview |
| Dom i urządzenia | updates, to-do, calendar, waste collection, NAS / system monitor, router, router diagnostics, network devices, vacuum, vacuum maintenance, camera, doorbell, appliance, remote, 3D printer, vehicle, aquarium, plants, pet, public transport departures |
| Szczegóły i nawigacja | detail view, navigation bar (footer, floating, segmented, sheet, header) |

</details>

<details>
<summary>Znane ograniczenia</summary>

- Karta klimatu: style `expressive` i `active_fill` są rysowane jak styl standardowy.
- Karta multimediów: biblioteka otwiera przeglądarkę multimediów aplikacji zamiast wbudowanego panelu.
- Karta pokoju: jeszcze bez obrazu banera i chipów podglądu.
- Przegląd świateł: stuknięcie światła otwiera okno szczegółów.
- Filtry etykiet (`labels`) są na razie ignorowane.
- Karta wyszukiwania: tylko wyszukiwanie encji, bez Assist.
- Pasek nawigacji: względny `path` liczy się jako aktywny we wszystkich widokach.

Coś wygląda inaczej niż w przeglądarce? Otwórz [zgłoszenie](https://github.com/chochb/HA-Panel/issues/new) z
YAML karty i zrzutem ekranu obu.

</details>

<details>
<summary>Podziękowania</summary>

Projekt, opcje i zachowanie kart: [j0sp0r/m3-cards](https://github.com/j0sp0r/m3-cards). HA Panel tylko
rysuje je natywnie; problemy specyficzne dla wyświetlacza zgłaszaj do HA Panel, nie do M3 Cards.

</details>
