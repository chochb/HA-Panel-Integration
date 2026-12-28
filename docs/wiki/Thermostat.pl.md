# Termostat

Wyświetlacz sam steruje ogrzewaniem: mierzy czujnikiem i przełącza swój przekaźnik, także bez Home Assistant.

## Konfiguracja

![Obszar Termostat w HA Panel](../images/wiki/thermostat-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › obszar **Termostat**: włącz.
2. Wybierz **czujnik** (czujnik Bluetooth lub wbudowany) i **Przekaźnik ogrzewania**.
3. Ustaw **Temperatury** (Komfort, Eko, Noc, Poza domem).
4. Ustaw **Harmonogram** i zapisz.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| rzadszych kliknięć przekaźnika | większy **Próg przełączania** |
| wbudowany czujnik pokazuje za ciepło | **Korekta temperatury** w *Sprzęt › Czujniki* |
| mniej grzać na urlopie | **Poza domem** do odwołania |
| żeby ogrzewanie działało bez HA | **Samodzielnie bez HA** |
| ten sam harmonogram na kilku wyświetlaczach | ikona kopiowania na karcie |

<!-- help:thermostat -->
<a id="thermostat"></a>

## Termostat

![Termostat](../images/wiki/help/thermo.pl.svg)

Wyświetlacz steruje ogrzewaniem lokalnie, nawet bez HA, korzystając z wybranego sensora i przekaźnika ogrzewania.

Próg przełączania zapobiega częstemu przełączaniu: większa wartość to rzadsze przełączanie, ale większe wahania temperatury. Ogrzewanie włącza się najwyżej raz na minutę, a wyłącza natychmiast.

Poza domem utrzymuje temperaturę nieobecności do czasu anulowania. Tryb samodzielny po minucie bez HA pokazuje tylko termostat.

**Korekta temperatury** (od −10 do +10 °C) dotyczy wybranego czujnika i tylko termostatu. Dla wbudowanego czujnika lepiej użyć [korekty temperatury w Sprzęt › Czujniki](Features.md#hardware): działa też dla czujnika w HA. Obie się sumują.

<!-- /help:thermostat -->

<!-- help:schedule -->
<a id="schedule"></a>

## Harmonogram

![Harmonogram](../images/wiki/help/day.pl.svg)

Harmonogram zawiera okresy dla każdego dnia tygodnia (Komfort, Eko, Noc). Poza tymi okresami obowiązuje wybrane domyślne ustawienie wstępne. Temperatury ustawień wstępnych ustawisz w sekcji Temperatury.

Stuknij dzień lub pasek, aby edytować. Możesz też użyć pomocnika harmonogramu HA z dodatkowymi danymi „preset: comfort|eco|sleep”.

<!-- /help:schedule -->

Ikona kopiowania każdej karty kopiuje harmonogram, temperatury i regulację na inne wyświetlacze (zapisany stan); przekaźnik, czujnik i korekta temperatury zostają przy urządzeniu.
