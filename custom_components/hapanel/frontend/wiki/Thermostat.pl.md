# Termostat

Wyświetlacz sam steruje ogrzewaniem: mierzy czujnikiem i przełącza swój przekaźnik, także bez Home Assistant.

## Konfiguracja

![Obszar Termostat w HA Panel](../images/wiki/thermostat-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › obszar **Termostat**: włącz.
2. **Ogrzewanie i czujnik**: wybierz **przekaźnik** ogrzewania i **czujnik** (czujnik Bluetooth lub wbudowany).
3. **Harmonogram i temperatury**: ustaw Komfort, Eko, Noc i Poza domem, potem plan tygodnia. Zmiany działają od razu; zapisuje się tylko pierwsze włączenie.

## Czujniki Bluetooth
<a id="sensors"></a>

Wyświetlacz sam odczytuje czujnik temperatury Bluetooth, bez parowania i bez proxy. Czujnik musi być dodany do Home Assistant i nadawać w jednym z tych formatów:

- **BTHome v2, nieszyfrowany** (integracja HA *BTHome*)
- **Termometry SwitchBot** (integracja HA *SwitchBot*)

Przetestowano z **Shelly BLU H&T** i **SwitchBot Meter**. Inne czujniki Bluetooth w tych formatach również są zgodne, np. termometry z firmware BTHome. Szyfrowanych czujników BTHome (z kluczem) ani innych formatów wyświetlacz nie odczyta, dlatego lista ich nie pokazuje. Do pierwszego odczytu radiowego wyświetlacz używa wartości z HA.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| rzadszych kliknięć przekaźnika | większy **Próg przełączania** |
| wbudowany czujnik pokazuje za ciepło | **Korekta temperatury** w *Sprzęt i obecność › Czujniki i kamera* |
| mniej grzać na urlopie | **Poza domem** do odwołania |
| żeby ogrzewanie działało bez HA | *Sprzęt i obecność › Sterowanie lokalne › Gdy HA nie działa* (ogrzewanie i tak działa dalej) |
| ten sam harmonogram na kilku wyświetlaczach | ikona kopiowania na karcie |

## Szczegóły

<!-- help:thermostat -->
<details><summary>Termostat</summary>
<a id="thermostat"></a>

![Termostat](../images/wiki/help/thermo.pl.svg)

Wyświetlacz steruje ogrzewaniem lokalnie, nawet bez HA, korzystając z wybranego sensora i przekaźnika ogrzewania.

Próg przełączania zapobiega częstemu przełączaniu: większa wartość to rzadsze przełączanie, ale większe wahania temperatury. Ogrzewanie włącza się najwyżej raz na minutę, a wyłącza natychmiast.

**Tryb pracy** (karta *Teraz*): Harmonogram działa wg planu tygodnia; Komfort, Eko, Noc i Poza domem trzymają swoją temperaturę, aż znów wybierzesz Harmonogram. *Wszystkie nieobecne* i *Wszystkie wg harmonogramu* dotyczą wszystkich wyświetlaczy z termostatem. Czy wyświetlacz otwiera [sterowanie lokalne](Display-Settings.pl.md#local-controls), gdy HA nie działa, ustawiasz w *Sprzęt i obecność › Sterowanie lokalne › Gdy HA nie działa*, już nie przy termostacie.

**Korekta temperatury** (od −10 do +10 °C) dotyczy wybranego czujnika i tylko termostatu. Dla wbudowanego czujnika lepiej użyć [korekty temperatury w Sprzęt i obecność › Czujniki i kamera](Features.md#hardware): działa też dla czujnika w HA. Obie się sumują.

</details>
<!-- /help:thermostat -->

<!-- help:schedule -->
<details><summary>Harmonogram</summary>
<a id="schedule"></a>

![Harmonogram](../images/wiki/help/day.pl.svg)

Harmonogram zawiera okresy dla każdego dnia tygodnia (Komfort, Eko, Noc). Poza tymi okresami obowiązuje wybrane domyślne ustawienie wstępne. Temperatury ustawień wstępnych ustawisz w sekcji Temperatury.

Stuknij dzień lub pasek, aby edytować. Możesz też użyć pomocnika harmonogramu HA z dodatkowymi danymi „preset: comfort|eco|sleep”.

Ikona kopiowania każdej karty kopiuje harmonogram, temperatury i regulację na inne wyświetlacze (zapisany stan); przekaźnik, czujnik i korekta temperatury zostają przy urządzeniu.

</details>
<!-- /help:schedule -->
