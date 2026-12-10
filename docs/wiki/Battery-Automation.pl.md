# Automatyka baterii (tablety)

Utrzymuje baterię tabletu między **20 % a 80 %**, aby nie starzała się od ciągłego ładowania.

![Zakres baterii](../images/wiki/battery-range.svg)

## Konfiguracja

1. Otwórz **HA Panel** na pasku bocznym, wybierz tablet, sekcję **Funkcje › Automatyka baterii** i włącz ją.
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
Od aplikacji 2.47 / integracji 2.4.0.

</details>
