# Obecność

Wyświetlacz może wiedzieć, czy ktoś jest w pokoju, i wtedy **pokazywać aktywności na żywo i plakietki tylko, gdy ktoś jest obecny**.

![Jak działa obecność](../images/wiki/presence-flow.svg)

## Konfiguracja

1. Otwórz **HA Panel** na pasku bocznym, wybierz wyświetlacz, sekcję **System › Obecność** i włącz ją.
2. W **Czujniki** wybierz czujniki obecności lub ruchu, osoby, urządzenia albo cały obszar.
3. Ustaw **Nieobecność po** (domyślnie 5 min; czujniki ruchu często na chwilę spadają).
4. Opcjonalnie: w **Ekran › Obecność** wybierz, co robi ekran, gdy ktoś przychodzi lub wychodzi.

> [!TIP]
> Automatyzacje mogą wysyłać aktywności na żywo do **wszystkich** wyświetlaczy. Każdy wyświetlacz sam decyduje, czy je pokaże.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| nikogo nie ma w pokoju | aktywności na żywo działają niewidocznie |
| ktoś wchodzi | pojawiają się od razu (pasek, plakietka, wygaszacz) |
| nikogo nie ma przez *Nieobecność po* | wygaszacz lub ekran wyłączony (*Gdy nikogo nie ma*) |
| ktoś jest | ekran pozostaje włączony (*Obecność*: wygaszacz lub panel) |

<!-- help:sensors -->
<a id="sensors"></a>

## Obecność

![Obecność](../images/wiki/help/presence.pl.svg)

Ktoś jest obecny, gdy tylko zadziała jeden z wybranych czujników: ruchu, obecności lub zajętości (wł.) albo osoba (w domu). Obszary, piętra, urządzenia i etykiety liczą się ze wszystkimi pasującymi czujnikami; pojedyncze można wykluczyć.

Nikogo nie ma oznacza: wszystkie czujniki wyłączone dłużej niż „Nieobecność po”. Czujniki ruchu często krótko się wyłączają, stąd czas oczekiwania.

Co się wtedy dzieje, ustawiasz w dwóch miejscach: Funkcje › Plakietki na żywo („tylko przy obecności”) i Ekran › Przy obecności.

<!-- /help:sensors -->

<details>
<summary>Wszystkie ustawienia</summary>

| Gdzie (pasek boczny *HA Panel* › wyświetlacz) | Ustawienie | Znaczenie |
|---|---|---|
| *System* › **Obecność** | tak/nie | przełącznik w nagłówku karty |
| | Czujniki | selektor celów Home Assistant: encje (`binary_sensor` obecności/ruchu/zajętości, `person`, `device_tracker`, `input_boolean`, `switch`, `zone`), urządzenia, obszary, piętra lub etykiety. Urządzenia, obszary, piętra i etykiety liczą się przez swoje czujniki obecności, zajętości i ruchu (oraz osoby tam; trackery sieciowe i pomocniki obszaru się nie liczą). **Wyklucz cel** usuwa czujniki. Ktoś jest, gdy jeden ma `on` / `home` / `occupied` / `detected` / więcej niż 0 |
| | Nieobecność po | jak długo bez wykrycia (domyślnie 5 min) |
| *Funkcje* › **Plakietki na żywo** | Aktywności i plakietki tylko przy obecności | wł. (domyślnie): bez obecności aktywności trwają niewidocznie i pojawiają się, gdy ktoś jest |
| *Ekran* › **Obecność** | Gdy nikogo nie ma | nic (domyślnie) / wygaszacz / ekran wyłączony (po *Nieobecność po*) |
| | Obecność | nic (domyślnie) / wygaszacz / panel: budzi ekran i trzyma go tam, dopóki ktoś jest |

</details>

<details>
<summary>Reguły</summary>

- Dopóki czujnik nic nie zgłosi, wyświetlacz uznaje się za *obecny* (nic nie jest ukrywane).
- Ręczne włączenie ekranu (dotyk, HA) znosi blokadę obecności, aż ekran się wyłączy.
- Akcje ekranu używają zwykłego [sterowania ekranem](Screen.md); na wyświetlaczach bez sterowania podświetleniem wygaszacz jest po prostu zamykany.
- Od aplikacji 2.47 / integracji 2.4.0.

</details>
