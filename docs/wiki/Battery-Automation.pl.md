# Automatyka baterii (tablety)

Utrzymuje baterię tabletu między **20 % a 80 %**, aby nie starzała się od ciągłego ładowania.

![Zakres baterii](../images/wiki/battery-range.pl.svg)

## Konfiguracja

1. **HA Panel** › tablet › obszar **Bateria**, karta *Automatyka baterii*: włącz ją.
2. W razie potrzeby zmień progi (ładowanie wł. przy ≤ 20 %, wył. przy ≥ 80 %).
3. Wybierz **Steruj ładowaniem przez**: *Automatycznie*, *Urządzenie* lub *Gniazdko*.
4. Przy *Gniazdku*: wybierz gniazdko, do którego podłączona jest ładowarka.

> [!NOTE]
> Karta pojawia się tylko na wyświetlaczach zgłaszających baterię. Wyświetlacze Shelly jej nie mają.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| tablet ma root | *Urządzenie*: HA Panel zatrzymuje ładowanie Androida, bez dodatkowego sprzętu |
| nie ma roota | *Gniazdko*: HA przełącza inteligentne gniazdko |
| bateria spada poniżej 10 % (Urządzenie) | aplikacja włącza ładowanie, nawet bez Home Assistant |
| wyświetlacz jest offline 10 min (Gniazdko) | gniazdko się włącza (pusta bateria?) |
| wyłączasz automatykę | ładowanie zostaje ponownie włączone |

## Szczegóły

<!-- help:limits -->
<details><summary>Automatyka baterii</summary>
<a id="limits"></a>

![Automatyka baterii](../images/wiki/help/battery.pl.svg)

Dla wyświetlaczy z akumulatorem w pracy ciągłej (tablety). Akumulator waha się między dwiema granicami zamiast stale wisieć na 100 %. Poniżej 10 % wyświetlacz zawsze się ładuje. Karta *Bateria* pokazuje poziom naładowania, progi jako pasek i ostatnie przełączenie.

Urządzenie: HA Panel sam wyłącza ładowanie w urządzeniu. Android pozwala na to tylko z rootem (pełny dostęp do systemu); większość tabletów go nie ma. Gniazdko: przełączane gniazdko odcina zasilacz. Automatycznie: urządzenie, jeśli się da, inaczej gniazdko.

Gdy wyświetlacz się nie zgłasza: jeśli wyświetlacz przestanie się zgłaszać (pusty akumulator?), HA włączy gniazdko po czasie oczekiwania. Wyłączenie automatyki ponownie włącza ładowanie.

</details>
<!-- /help:limits -->

<details>
<summary>Sterowanie przez urządzenie: wymagania</summary>

Android **nie ma publicznego API** do zatrzymania ładowania. HA Panel używa przełącznika ładowania jądra w
`/sys/class/power_supply` (np. `battery/charging_enabled`, `battery/input_suspend`, `battery/store_mode`), jak
*Advanced Charging Controller*. Zapis wymaga **roota** na prawie wszystkich urządzeniach (prośba przez `su`). Bez roota
karta pokazuje *nie (brak roota)*: użyj gniazdka lub limitu ładowania producenta (np. Samsung *Chroń
baterię* 85 %, Pixel *Optymalizacja ładowania* 80 %).

</details>

<details>
<summary>Opcje i encje</summary>

| Opcja | Jak |
|---|---|
| **Automatycznie** (domyślnie) | urządzenie, jeśli się da, w przeciwnym razie gniazdko |
| **Urządzenie** | ładowanie Androida jest zatrzymywane i wznawiane |
| **Gniazdko** | `switch`, `input_boolean`, `light` lub `fan` |

Encje do Twoich automatyzacji: `sensor.<display>_battery`, `binary_sensor.<display>_charging`.

</details>
