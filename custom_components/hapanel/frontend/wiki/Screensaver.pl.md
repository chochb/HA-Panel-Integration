# Wygaszacz ekranu

Gdy nikt nie dotyka wyświetlacza, pokazuje on zegar, zdjęcia albo stronę dashboardu. Dotknięcie przywraca dashboard.

![Wygaszacz: zegar, zdjęcia, pogoda za szybą](../images/screens/screensaver.jpg)

## Konfiguracja

![Obszar Wygaszacz ekranu w HA Panel](../images/wiki/saver-setup.pl.jpg)

1. **HA Panel** na pasku bocznym HA › wybierz wyświetlacz › obszar **Wygaszacz ekranu**.
2. Włącz **Wygaszacz ekranu**.
3. Ustaw **Czas do wygaszacza** i wybierz zawartość: **Zegar i informacje**, **Zdjęcia z zegarem** lub **Widok dashboardu**.
4. Dotknij kafelka, aby wybrać, co ma się pojawić: **Zegar**, **Pogoda**, **Encje informacyjne**, **Odtwarzanie**, **Wydarzenia i zadania**.

**Podgląd › Pokaż wygaszacz** każe wyświetlaczowi zbudować wygaszacz w tle i odesłać obraz. Nic nie jest zapisywane.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| pogodę za oknem jako obraz | *Zdjęcia z zegarem* › Zdjęcia › **Pogoda**, *Ruchoma pogoda* włączona |
| spokojne pętle wideo jak wygaszacz telewizora | Zdjęcia › **Ambient** (darmowy klucz Pixabay) |
| zdjęcia przyrody lub miasta | Zdjęcia › **Motyw zdjęć** (darmowy klucz Pixabay) |
| własne zdjęcia (media HA, Immich, Google Photos) | Zdjęcia › **Własne** › foldery multimediów |
| kamery w spoczynku | Zdjęcia › **Encje obrazu** (do 8, na zmianę lub w siatce) |
| terminy i zadania | kafelek **Wydarzenia i zadania** |
| dużą okładkę i przyciski podczas muzyki | kafelek **Odtwarzanie** › *Widok „Teraz gra”* |
| wygaszacz z automatyzacji | `switch.<wyświetlacz>_screensaver` włączony (trzymany, zob. [Sterowanie ekranem](Screen.md)) |

Na wygaszaczu: przesunięcie w lewo/prawo = następne/poprzednie zdjęcie, w górę = dashboard, w dół = ekran wyłączony, podwójne dotknięcie = pauza. Zmiana w **Gesty w wygaszaczu**.

<!-- help:screensaver -->
<a id="screensaver"></a>

## Wygaszacz ekranu

![Wygaszacz ekranu](../images/wiki/help/timeline.pl.svg)

Po *Czasie do wygaszacza* bez dotyku wygaszacz zastępuje dashboard. Kiedy ekran się wyłącza, ustawia się w **Ekran › Czasy**. Encje informacyjne pokazują np. najbliższy termin lub wartości czujników; odtwarzacze pojawiają się tylko podczas odtwarzania. ↑/↓ obok encji zmienia kolejność.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Zdjęcia

![Karta Zdjęcia](../images/wiki/saver-photos.pl.jpg)

Zdjęcia pochodzą z **jednego** źródła:

| Źródło | Pokazuje |
|---|---|
| Pogoda | zdjęcia pasujące do bieżącej pogody (zdjęcia HA Panel lub Pixabay), opcjonalnie z ruchomą pogodą |
| Motyw zdjęć | zdjęcia Pixabay na wybrane tematy: natura, krajobraz, góry, morze, las, kwiaty, miasto, niebo |
| Własne | foldery multimediów HA (także Immich lub Google Photos przez HA); adres URL obrazu w *Więcej źródeł* |
| Encje obrazu | do 8 encji `image.` / `camera.`, na zmianę lub w siatce |
| Ambient | pętle wideo i/lub obrazy statyczne (chmury, morze, las, góry, ujęcia z lotu ptaka, gwiaździste niebo, kosmos, wodospad) |

**Zmiana obrazu**: po czasie, przy zmianie pory dnia, przy zmianie pogody, dowolnie łączone. Bez wyzwalacza zostaje pierwsze zdjęcie. **Podgląd › Pokaż zdjęcia** pokazuje zdjęcia, spośród których wybiera wyświetlacz, z powodem (pogoda, pora dnia, pora roku, temat).

<!-- /help:photos -->

## Szczegóły

<details>
<summary>Ruchoma pogoda za szybą</summary>

![Warstwy od tyłu do przodu](../images/wiki/help/glass.pl.svg)

Przy źródle *Pogoda* (także *Ambient*, bez załamania światła) obraz składa się z czterech warstw: **zdjęcie** (zabarwione według pogody) › **pogoda w głębi** (deszcz, śnieg, błyskawice, mgła, słońce, gwiazdy) › **szyba** z kroplami, kryształkami lub kurzem › **zegar i informacje**.

| | | |
|---|---|---|
| ![Słonecznie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) Słonecznie | ![Częściowe zachmurzenie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) Częściowe zachmurzenie | ![Pochmurno](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) Pochmurno |
| ![Deszcz](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) Deszcz | ![Ulewa](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) Ulewa | ![Burza](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) Burza |
| ![Śnieg](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) Śnieg | ![Grad](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) Grad | ![Mgła](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) Mgła |
| ![Wietrznie](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) Wietrznie | ![Pogodna noc](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) Pogodna noc |  |

Słabe wyświetlacze (Android 8, np. Shelly X2) rysują połowę cząsteczek. Zdjęcia z repozytorium, które już pokazują krople na szybie, są pomijane, gdy działa animacja.

</details>

<details>
<summary>Pora dnia i własne zdjęcia</summary>

![Fazy dnia](../images/wiki/help/phases.pl.svg)

Dzień podąża za słońcem w 6 fazach: noc, świt, wschód słońca, dzień, zachód słońca, zmierzch. Z *Przy zmianie pory dnia* zdjęcia zmieniają się z fazą.

**Własne zdjęcia według pory dnia**: umieść je w podfolderach (jeden poziom) lub nazwij pliki słowem fazy, np. `Sunrise`, `Day`, `Sunset`, `Night` (działają też słowa w pozostałych językach panelu; *Morning* = wschód, *Evening* = zachód). Brakujące fazy przechodzą na ogólniejszą, potem na zdjęcia bez słowa fazy.

**Pora roku i region** (Pixabay, domyślnie włączone): bez śniegu latem, bez palm w Europie Środkowej; odwrócone na półkuli południowej. **Bieżący obraz nie pasuje** ukrywa zdjęcie Pixabay na stałe. Zdjęcia HA Panel są na licencji CC0 ([autorzy](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)).

**Ambient**: *Zawartość* mieszana, wideo lub obrazy statyczne; *Podążaj za pogodą* wybiera sceny dla bieżącej pogody i pory dnia; *Jakość wideo* Automatyczna = 720p na słabych wyświetlaczach, inaczej 1080p. HA pobiera pliki jednorazowo (do 1,5 GB) i sam je udostępnia.

</details>

<details>
<summary>Zegar</summary>

| Ustawienie | Opcje |
|---|---|
| Styl | cyfrowy, analogowy, klapkowy, ścienny, zegar słowny (niemiecki/angielski), zegar M3, clock-weather, duży i pogrubiony w kolorze zdjęcia, minimalny piętrowy |
| Wygląd | czcionka (systemowa, cienka, szeryfowa, o stałej szerokości, wąska, zaokrąglona), kolor (automatyczny lub stały), sekundy, data |

</details>

<details>
<summary>Pogoda i stacja pogodowa</summary>

Kafelek **Pogoda**: encja pogody dla zdjęcia, animacji i prognozy. Opcjonalnie czujniki własnej **stacji pogodowej**:

| Czujnik | Efekt |
|---|---|
| Temperatura | zastępuje temperaturę z serwisu |
| Wilgotność | pokazywana obok |
| Deszcz | koryguje stan: sucho → chmury zamiast deszczu; deszcz → deszcz (czujnik binarny lub natężenie jak mm/h, nie suma dzienna) |

Dopóki czujnik jest niedostępny, obowiązuje encja pogody.

</details>

<details>
<summary>Wydarzenia i zadania</summary>

Do 8 kalendarzy i 8 list zadań na wyświetlacz, każdy wpis z symbolem, tytułem i godziną.

| Ustawienie | Efekt |
|---|---|
| Pokaż przed / po | jak długo przed początkiem i po końcu wpis jest widoczny (domyślnie 1 h przed) |
| Pokaż do | *Koniec* lub *Początek* wydarzenia |
| Zachowaj zaległe | zaległe zadania zostają, aż zostaną wykonane (domyślnie włączone) |
| Zadania bez daty | domyślnie wyłączone |
| Dla kalendarza / listy | własne wartości, także **Wszystkie nadchodzące** |
| Wygląd | lista według dni, kafelki lub oś czasu |
| Po dotknięciu | okno szczegółów (zadania z **Gotowe**), karta lub nic |

Linia w opisie zmienia czasy dla jednego wpisu: `[show -1d +2h]`, `[show always]` (niemiecki: `[anzeige -2t]`, `[anzeige immer]`).

</details>

<details>
<summary>Widok „Teraz gra”</summary>

Gdy wybrany odtwarzacz gra, wygaszacz pokazuje dużą okładkę, tytuł, wykonawcę, postęp i przyciski.

| Ustawienie | Efekt |
|---|---|
| Tło | *Kolor okładki* (gradient) lub *Zdjęcie wygaszacza* (zdjęcie i pogoda za szybą, *Przyciemnij szkło*, *Gradient okładki*) |
| Pozycja zegara / pogody | u góry lub u dołu, po lewej, pośrodku lub po prawej |
| Włącz automatycznie przy odtwarzaniu | przy starcie odtwarzania (wyświetlacz włączony i nietknięty od 10 s), domyślnie wyłączone |
| Uruchamiane przez / Tylko dla aplikacji | które odtwarzacze lub aplikacje (np. Spotify na Apple TV) go pokazują |
| Radio, playlista, album | stacja, playlista lub album przy okładce jako plakietka lub mini okładka; dotknięcie otwiera „Przeglądaj media” |

Dotknięcie okładki otwiera odtwarzacz; dotknięcie gdzie indziej kończy wygaszacz.

</details>

<details>
<summary>Widok dashboardu jako wygaszacz</summary>

Wybrana strona pozostaje widoczna, przyciemniona.

- **Pierwsze dotknięcie przełącza** (domyślnie wyłączone): dotknięcie karty działa od razu i kończy wygaszacz. Wyłączone: pierwsze dotknięcie tylko go kończy.
- **Pogoda na szybie** (domyślnie wyłączone): ruchoma pogoda za szybą nad przyciemnioną stroną. Na słabych wyświetlaczach kosztuje trochę wydajności.

</details>

<details>
<summary>Jasność, układ, czytelność</summary>

- **Jasność wygaszacza**: 0 = jak dashboard.
- **Układ**: położenie i rozmiar każdej zawartości ustawia się w jej kafelku (*Układ*); karta **Układ › Resetuj** przywraca stan domyślny. **Ochrona przed wypaleniem** przesuwa zawartość co minutę (tylko dla OLED).
- **Czytelność**: tło za zegarem i informacjami dopasowuje się do jasnych zdjęć.
- **Zmiana obrazu › Przejście**: przenikanie, przenikanie z wolnym zoomem, cięcie; 200–5000 ms.

</details>
