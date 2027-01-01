# Sterowanie ekranem

Wyświetlacz sam przechodzi z **Dashboardu** do **Wygaszacza ekranu** i do stanu **Wył.**, a budzi się przy dotyku, zbliżeniu lub powiadomieniach.

![Stany ekranu](../images/wiki/screen-states.pl.svg)

## Konfiguracja

![Obszar Ekran w HA Panel](../images/wiki/screen-setup.pl.jpg)

1. **HA Panel** na pasku bocznym HA › wybierz wyświetlacz › obszar **Ekran**.
2. **Bez dotyku**: *Wygaszacz po* i opcjonalnie *Ekran wyłącza się automatycznie*.
3. **Wybudzanie i podtrzymanie**: co robią dotyk, zbliżenie, powiadomienia i obecność, zob. [Obecność](Presence.md).
4. **Jasność**: automatycznie z czujnika światła lub stała.

Wygaszacz ma własny obszar, zob. [Wygaszacz ekranu](Screensaver.md). **System › Historia** pokazuje, co włączyło lub wyłączyło ekran i dlaczego.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| żeby ekran ciemniał, gdy nikt go nie używa | *Bez dotyku* › **Ekran wyłącza się automatycznie** |
| wygaszacz, gdy ktoś przechodzi obok | *Wybudzanie i podtrzymanie* › **Zbliżenie** = Wygaszacz ekranu |
| dashboard, gdy dzwoni dzwonek | automatyzacja: `light.turn_on` na `light.<wyświetlacz>_screen` |
| wyłączony ekran, gdy pokój jest pusty | *Wybudzanie i podtrzymanie* lub automatyzacja `light.turn_off` |
| w nocy bez czarnego ekranu, tylko wygaszacz | *Ekran wyłącza się automatycznie* wył., wygaszacz wł. |

## Szczegóły

<!-- help:timing -->
<details><summary>Bez dotyku</summary>
<a id="timing"></a>

![Bez dotyku](../images/wiki/help/timeline.pl.svg)

Bez obsługi wyświetlacz przechodzi z dashboardu do wygaszacza, a potem się wyłącza. Oś czasu na górze karty pokazuje ustawione czasy.

*Wygaszacz po*: czas do wygaszacza (tylko gdy wygaszacz jest włączony). *Ekran wyłącza się automatycznie* wyłącza go potem; *Wyłącz po* liczy od startu wygaszacza, bez wygaszacza od ostatniego dotyku.

Automatyzacje mogą zawsze zadziałać: światło *Ekran* wył. = ekran wyłączony, wł. = dashboard; przełącznik *Wygaszacz ekranu* wł. = uruchom i podtrzymaj wygaszacz.

</details>
<!-- /help:timing -->

<!-- help:wake -->
<details><summary>Wybudzanie i podtrzymanie</summary>
<a id="wake"></a>
<a id="presence"></a>

![Wybudzanie i podtrzymanie](../images/wiki/help/wake.pl.svg)

![Wybudzanie i podtrzymanie](../images/wiki/help/presencescreen.pl.svg)

Co budzi ciemny ekran lub kończy wygaszacz. Budzące dotknięcie niczego nie uruchamia; przesunięcia działają od razu.

*Zbliżenie* i *Powiadomienie*: **Wygaszacz** budzi ciemny ekran do wygaszacza i nie przerywa działającego, **Dashboard** kończy też wygaszacz. Ważne powiadomienia zawsze pokazują dashboard, mniej ważne nigdy nie budzą.

Z obecnością (obszar **Sprzęt i obecność**): *Dopóki ktoś jest* = nic, wygaszacz (ekran się nie wyłącza) lub dashboard (ani wygaszacz, ani wyłączenie). *Gdy nikogo nie ma* = nic, wygaszacz lub ekran wyłączony.

*Po wybudzeniu*: jeśli ekran był wyłączony dłużej niż 10 s, dashboard pokazuje ten widok.

</details>
<!-- /help:wake -->

<!-- help:brightness -->
<details><summary>Jasność</summary>
<a id="brightness"></a>

![Jasność](../images/wiki/help/lux.pl.svg)

*Automatyczna jasność* podąża za czujnikiem światła: minimum do *Minimum poniżej*, pełna od *Pełna powyżej*, płynnie pomiędzy.

Bez automatyki obowiązuje suwak *Jasność* (1–100 %); ustawia bezpośrednio światło *Ekran*.

*W wygaszaczu*: własna jasność, gdy działa wygaszacz; 0 = jak na dashboardzie.

</details>
<!-- /help:brightness -->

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
| brak dotyku przez *Wygaszacz po* | dashboard → wygaszacz (jeśli włączony) |
| brak dotyku przez *Wyłącz po* | → wyłączony (tylko z *Ekran wyłącza się automatycznie*) |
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
