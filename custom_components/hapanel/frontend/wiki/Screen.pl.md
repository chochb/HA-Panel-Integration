# Sterowanie ekranem

Wyświetlacz sam przechodzi z **Dashboardu** do **Wygaszacza ekranu** i do stanu **Wył.**, a budzi się przy dotyku, zbliżeniu lub powiadomieniach.

![Stany ekranu](../images/wiki/screen-states.pl.svg)

## Konfiguracja

![Obszar Ekran w HA Panel](../images/wiki/screen-setup.pl.jpg)

1. **HA Panel** na pasku bocznym HA › wybierz wyświetlacz › obszar **Ekran**.
2. **Czasy**: po pewnym czasie **wyłączaj ekran automatycznie** (opcjonalnie).
3. **Wybudzanie**: wybierz, co robią dotyk, zbliżenie i powiadomienia.
4. **Obecność** (opcjonalnie): reaguj na osoby w pokoju, zob. [Obecność](Presence.md).
5. **Jasność**: stała lub według czujnika światła.

Wygaszacz ma własny obszar, zob. [Wygaszacz ekranu](Screensaver.md). **System › Historia** pokazuje, co włączyło lub wyłączyło ekran i dlaczego.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| żeby ekran ciemniał, gdy nikt go nie używa | *Czasy* › **Wyłączaj automatycznie** |
| wygaszacz, gdy ktoś przechodzi obok | *Wybudzanie* › **Zbliżenie** = Wygaszacz ekranu |
| dashboard, gdy dzwoni dzwonek | automatyzacja: `light.turn_on` na `light.<wyświetlacz>_screen` |
| wyłączony ekran, gdy pokój jest pusty | *Obecność* lub automatyzacja `light.turn_off` |
| w nocy bez czarnego ekranu, tylko wygaszacz | *Wyłączaj automatycznie* wył., wygaszacz wł. |

<!-- help:timing -->
<a id="timing"></a>

## Czasy

![Czasy](../images/wiki/help/timeline.pl.svg)

W spoczynku wyświetlacz przechodzi przez te etapy. Dotyk, zbliżenie lub powiadomienia uruchamiają czas od nowa zgodnie z *Wybudzaniem*.

*Wyłączaj automatycznie* wyłącza ekran po *Czasie do wyłączenia ekranu*; przy wygaszaczu czas liczy się od jego startu. Automatyzacje mogą zawsze zadziałać: światło *Ekran* wył. = ekran wyłączony, wł. = dashboard; przełącznik *Wygaszacz ekranu* wł. = uruchom i trzymaj wygaszacz.

<!-- /help:timing -->

<!-- help:wake -->
<a id="wake"></a>

## Wybudzanie

![Wybudzanie](../images/wiki/help/wake.pl.svg)

Co budzi ciemny ekran lub kończy wygaszacz. Budzące dotknięcie niczego nie uruchamia; przesunięcia działają od razu.

*Zbliżenie* i *Powiadomienie*: **Wygaszacz ekranu** budzi ciemny ekran do wygaszacza i nie rusza działającego wygaszacza, **Dashboard** kończy też wygaszacz. Ważne powiadomienia zawsze pokazują dashboard, te o niskim priorytecie nigdy nie budzą wyświetlacza.

<!-- /help:wake -->

<!-- help:brightness -->
<a id="brightness"></a>

## Jasność

![Jasność](../images/wiki/help/lux.pl.svg)

Automatyczna jasność podąża za czujnikiem światła: minimum poniżej progu ciemności, pełna powyżej progu jasności, płynnie pomiędzy. Bez niej jasność jest stała; zmienia się ją światłem *Ekran* w Home Assistant lub na wyświetlaczu.

<!-- /help:brightness -->

<!-- help:presence -->
<a id="presence"></a>

## Obecność

![Obecność](../images/wiki/help/presencescreen.pl.svg)

Gdy nikogo nie ma: nic, wygaszacz lub ekran wyłączony. Gdy ktoś jest: *Wygaszacz ekranu* = ekran się nie wyłącza, *Dashboard* = ani wygaszacz, ani wyłączenie. Dotyk i automatyzacje działają dalej.

<!-- /help:presence -->

## Szczegóły

<details>
<summary>Encje do automatyzacji</summary>

| Encja | Stan | Włącz | Wyłącz |
|---|---|---|---|
| Światło *Ekran* (`light.<wyświetlacz>_screen`) | wł. = widoczny dashboard lub wygaszacz; jasność = jasność dashboardu | z wyłączonego: dashboard; działający wygaszacz zostaje | ekran wyłączony |
| Przełącznik *Wygaszacz ekranu* (`switch.<wyświetlacz>_screensaver`) | wł. = widoczny wygaszacz | pokazuje wygaszacz od razu i go **trzyma** | dashboard |

**Trzymanie**: dopóki HA włączył wygaszacz, ekran sam się nie wyłącza. Dotyk pokazuje dashboard, po *Czasie do wygaszacza* wygaszacz wraca. Trzymanie kończy się, gdy HA wyłączy przełącznik lub światło.

Atrybuty: `bildschirmschoner` (światło: widoczny wygaszacz), `gehalten` (przełącznik: trzymany), `ausloeser` (przyczyna ostatniej zmiany: `touch`, `proximity`, `notification`, `ha`, `timer`, `app`).

```yaml
# Łazienka: wygaszacz, gdy ktoś jest, wyłączony, gdy pokój jest pusty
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

</details>

<details>
<summary>Zasady</summary>

| Zdarzenie | Efekt |
|---|---|
| brak dotyku przez *Czas do wygaszacza* | dashboard → wygaszacz (jeśli włączony) |
| brak dotyku przez *Czas do wyłączenia ekranu* | → wyłączony (tylko z *Wyłączaj automatycznie*) |
| dotyk | dashboard (z wyłączonego tylko z włączonym *Dotykiem*) |
| zbliżenie / powiadomienie | budzi do wybranego celu; tylko podnosi stan, nigdy go nie obniża |
| ważne powiadomienie (`importance`/`priority` high lub max) | zawsze dashboard; low/min nigdy nie budzą |

</details>

<details>
<summary>Tablety z Androidem: naprawdę wyłączaj ekran</summary>

Wyświetlacze Shelly i NSPanel Pro same wyłączają ekran. Inne tablety tylko go przyciemniają, dopóki raz na tablecie na to nie zezwolisz:

1. **Ustawienia HA Panel › System › Konserwacja i zaawansowane › Naprawdę wyłączaj ekran** → potwierdź okno Androida (*Blokowanie ekranu*, bez adb i roota).
2. **Optymalizacja baterii** w tym samym miejscu → *Bez ograniczeń*, aby połączenie trwało przy wyłączonym ekranie.

Potem wybudzanie działa przyciskiem zasilania, z Home Assistant i czujnikiem zbliżeniowym, jeśli jest. Wykrywanie ruchu kamerą jest wstrzymane, gdy ekran jest wyłączony.

</details>
