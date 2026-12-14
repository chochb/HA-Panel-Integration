# Sterowanie ekranem

Ekran sam przechodzi z **Panelu** do **Wygaszacza** i do stanu **Wyłączony**, a budzi się po dotknięciu.

![Stany ekranu](../images/wiki/screen-states.svg)

## Konfiguracja

![Strona HA Panel, sekcja Ekran](../images/wiki/screen-setup.jpg)

1. Otwórz **HA Panel** na pasku bocznym, wybierz wyświetlacz i sekcję **Ekran**.
2. W **Czasy** wyłączaj ekran **automatycznie** po pewnym czasie (opcjonalnie).
3. W **Wybudzanie** wybierz, co robią dotyk, zbliżenie i powiadomienia.
4. Otwórz sekcję **Wygaszacz ekranu** i włącz ją przełącznikiem obok tytułu strony.
5. Ustaw **Czas do wygaszacza**, np. 60 s.

> [!TIP]
> W **System › Historia** widać, co włączyło lub wyłączyło ekran i dlaczego.


## Tablety z Androidem: naprawdę wyłączony ekran

Od aplikacji 3.2.1b4. Wyświetlacze Shelly i NSPanel Pro same wyłączają ekran. Na innych tabletach z Androidem HA Panel tylko go przyciemnia, dopóki raz na to nie zezwolisz na tablecie:

1. Na tablecie: **Ustawienia HA Panel › Zaawansowane › Naprawdę wyłączaj ekran** → potwierdź okno Androida (uprawnienie *Blokowanie ekranu*, bez adb i roota).
2. **Optymalizacja baterii** w tym samym miejscu → *Bez ograniczeń*, aby połączenie z Home Assistant trwało przy wyłączonym ekranie.

Wybudzanie: przycisk zasilania, Home Assistant (światło *Ekran*, powiadomienia, automatyzacje) i czujnik zbliżeniowy, jeśli jest. Bez PIN-u/wzoru blokada jest pomijana. Wykrywanie ruchu kamerą jest wstrzymane przy wyłączonym ekranie (Android nie pozwala wtedy na kamerę).

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| nikt nie dotyka ekranu | wygaszacz po ustawionym czasie |
| wygaszacz działa już dłuższy czas | ekran wyłączony (*Wyłączaj automatycznie*) |
| ktoś przechodzi obok | wygaszacz lub panel (*Wybudzanie › Zbliżenie*) |
| dzwoni dzwonek | panel: automatyzacja z `light.turn_on` |
| pokój jest pusty | ekran wyłączony: automatyzacja z `light.turn_off` |

<!-- help:timing -->
<a id="timing"></a>

## Czasy

![Czasy](../images/wiki/help/timeline.pl.svg)

Podczas bezczynności wyświetlacz przechodzi przez te etapy. Dotyk, zbliżenie lub powiadomienia resetują licznik zgodnie z ustawieniami wybudzania.

Wygaszacz: pokazuje zegar, zdjęcia lub stronę dashboardu. Automatyczne wyłączanie: następnie wyłącza ekran; przy wygaszaczu czas liczony jest od jego uruchomienia.

Automatyzacje mogą ingerować w każdej chwili: wyłącz światło Ekran, aby wyłączyć ekran, lub włącz je, aby pokazać dashboard; włącz przełącznik Wygaszacz, aby uruchomić i utrzymać wygaszacz.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Wybudzanie

![Wybudzanie](../images/wiki/help/wake.pl.svg)

Co wybudza ciemny ekran lub kończy wygaszacz. Dotknięcie wybudzające ekran nie wywołuje akcji; przesunięcia działają od razu.

Zbliżenie i powiadomienia: Wygaszacz ekranu wybudza ciemny ekran do wygaszacza i pozostawia działający wygaszacz. Dashboard zamyka również wygaszacz. Ważne powiadomienia zawsze pokazują dashboard; powiadomienia o niskim priorytecie nigdy nie wybudzają wyświetlacza.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Jasność

![Jasność](../images/wiki/help/lux.pl.svg)

Automatyczna jasność podąża za czujnikiem światła: minimalna jasność poniżej progu ciemności, pełna powyżej progu jasności i płynna regulacja pomiędzy nimi.

Bez automatycznego sterowania jasność pozostaje stała. Zmień ją światłem Ekran w Home Assistant lub na wyświetlaczu.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Obecność

![Obecność](../images/wiki/help/presencescreen.pl.svg)

Uzupełnia przebieg czasowy o obecność (Obecność).

Przy nieobecności: nic, wygaszacz lub ekran wył. Dopóki ktoś jest: „Wygaszacz” = ekran się nie wyłącza, „Pulpit” = ani wygaszacz, ani wyłączenie. Dotyk i automatyzacje działają dalej.

<!-- /help:presence -->

<details>
<summary>Automatyzacje: encje i przykład</summary>

Każdy wyświetlacz ma dwa elementy sterujące. Na pasku bocznym (**HA Panel** › wyświetlacz) wybierasz dla każdego, czy jest
też **encją** (ikona urządzenia po prawej stronie wiersza). Domyślnie oba są encjami.

| Encja | Stan | Włącz | Wyłącz |
|---|---|---|---|
| Światło *Ekran* (`light.<display>_screen`) | włączone = coś widać (panel **lub** wygaszacz); jasność = jasność panelu | z wyłączonego: panel; aktywny wygaszacz zostaje | ekran wyłączony |
| Przełącznik *Wygaszacz* (`switch.<display>_screensaver`), tylko gdy wygaszacz jest włączony | włączony = wygaszacz widoczny | pokazuje wygaszacz od razu i go **przytrzymuje** | panel |

**Przytrzymanie:** dopóki HA trzyma wygaszacz włączony, ekran nie wyłącza się sam. Dotknięcie pokazuje panel, a po
*Czasie do wygaszacza* wygaszacz wraca. Przytrzymanie kończy się, gdy HA wyłączy przełącznik lub światło. Wygaszacz
uruchomiony przez lokalny licznik nie jest przytrzymywany.

Atrybuty: `bildschirmschoner` (światło: wygaszacz widoczny), `gehalten` (przełącznik: przytrzymany), `ausloeser` (oba:
przyczyna ostatniej zmiany: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Bathroom: screensaver while someone is there, off when the room is empty
triggers:
  - trigger: state
    entity_id: binary_sensor.bathroom_occupancy
actions:
  - if: "{{ trigger.to_state.state == 'on' }}"
    then:
      - action: switch.turn_on
        target: { entity_id: switch.bathroom_shelly_wall_display_x2i_screensaver }
    else:
      - action: light.turn_off
        target: { entity_id: light.bathroom_shelly_wall_display_x2i_screen }
```

Dzwonek → `light.turn_on` (panel). Nieobecność → `light.turn_off`.

</details>

<details>
<summary>Wszystkie ustawienia</summary>

*Ekran* i *Wygaszacz teraz* (elementy powyżej) są w *Przegląd* › *Bieżąca*.

| Ustawienie | Znaczenie |
|---|---|
| Czas do wygaszacza | karta *Wygaszacz ekranu* (prawa kolumna), z jej przełącznikiem w nagłówku |
| Wyłączaj automatycznie | wyłącza ekran po *Czasie do wyłączenia* bez dotyku |
| Czas do wyłączenia | czekanie; z wygaszaczem liczone od jego startu |
| Wybudzanie dotykiem | dotknięcie włącza ciemny ekran |
| Zbliżenie | nic / wygaszacz / panel |
| Powiadomienie | nic / wygaszacz / panel; ważne zawsze panel |
| Automatyczna jasność, Ciemno do, Jasno od | jasność według czujnika światła (niezależnie od *Wyłączaj automatycznie*) |

Karta *Wygaszacz ekranu* w sekcji *Ekran* (przełącznik w nagłówku; ustawienia tylko gdy włączony): zawartość,
zegar, pogoda, źródła zdjęć, encje informacyjne i odtwarzacze; podstrony *Zegar*, *Pogoda*, *Encje informacyjne* i *Odtwarzanie*; karty *Gesty w wygaszaczu*, *Jasność wygaszacza* (0 = jak panel) i *Układ*. Ze zdjęciami jako treścią: karty *Zmiana obrazu*, *Czytelność*, *Wyświetlanie pogody* i *Wypróbuj*.

</details>

<details>
<summary>Reguły w szczegółach</summary>

| Zdarzenie | Skutek |
|---|---|
| Brak dotyku przez *Czas do wygaszacza* | panel → wygaszacz (jeśli włączony) |
| Brak dotyku przez *Czas do wyłączenia* | wygaszacz (lub panel bez niego) → wyłączony, tylko z *Wyłączaj automatycznie*. Z wygaszaczem czas liczony od jego startu |
| Dotyk | panel (z wyłączonego tylko z *Wybudzanie dotykiem*). Budzący dotyk nie liczy się jako naciśnięcie; przesunięcie działa od razu |
| Zbliżenie / powiadomienie | budzi do wybranego celu: nic, wygaszacz lub panel. Budzenie tylko podnosi stan, nigdy go nie obniża, i restartuje liczniki |
| Ważne powiadomienie (`importance`/`priority` high lub max) | zawsze panel; low/min nigdy nie budzą |

</details>

<details>
<summary>Zmienione w 0.59.0</summary>

| Wcześniej | Teraz |
|---|---|
| Wybór *Stan ekranu* (wył./wygaszacz/wł.) | światło *Ekran* + przełącznik *Wygaszacz* |
| Przyciski *Obudź ekran* / *Uśpij ekran* | `light.turn_on` / `light.turn_off` |
| Przełącznik *Wygaszacz aktywny* (w praktyce auto-wyłączanie) | ustawienie *Wyłączaj automatycznie* na pasku bocznym |
| Przełącznik *Budź przy zbliżeniu* | wybór *Zbliżenie* |
| Zbliżenie *Obudź* / *Obudź i zamknij wygaszacz* | *Wygaszacz* / *Panel* |
| Budzenie powiadomieniem *zawsze/ważne/nigdy* (tylko aplikacja) | *Powiadomienie* nic/wygaszacz/panel (pasek boczny i aplikacja) |

Automatyzacje używające usuniętych encji trzeba dostosować.

</details>
