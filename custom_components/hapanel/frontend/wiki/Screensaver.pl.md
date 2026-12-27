# Wygaszacz ekranu

Gdy nikt nie dotyka ekranu, zamiast panelu pokazuje zegar, zdjęcia, ruchomą pogodę lub widok pulpitu.

![Stany ekranu](../images/wiki/screen-states.svg)

## Konfiguracja

1. Otwórz **HA Panel** na pasku bocznym, wybierz wyświetlacz, sekcję **Ekran** i włącz **Wygaszacz ekranu**.
2. Ustaw **Czas do wygaszacza** (sekundy bez dotyku).
3. Wybierz zawartość: **Zegar**, **Zdjęcia** lub **Widok pulpitu**.
4. Przy *Zdjęciach*: wybierz źródło (*Pogoda*, *Temat*, *Własne*, *Encje obrazu*) i jak często się zmieniają.

> [!TIP]
> W wygaszaczu: przesuń w lewo/prawo po następne/poprzednie zdjęcie, w górę aby zamknąć, w dół aby wyłączyć ekran, stuknij dwukrotnie aby wstrzymać.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| chcesz widzieć pogodę za oknem jako obraz | *Zdjęcia* › źródło **Pogoda**, **Ruchoma pogoda** włączona |
| chcesz widzieć nadchodzące wydarzenia i zadania na wygaszaczu | karta *Wygaszacz ekranu* › **Wydarzenia i zadania**: kalendarze, listy zadań, czas wyświetlania |
| masz własną stację pogodową | karta *Wygaszacz ekranu* › Pogoda › **Stacja pogodowa**: temperatura, wilgotność, czujnik deszczu |
| lubisz zdjęcia natury lub miasta | źródło **Temat** (darmowy klucz Pixabay) |
| masz własne zdjęcia w HA, Immich lub Zdjęciach Google | źródło **Własne** › foldery multimediów |
| chcesz widzieć kamery w spoczynku | źródło **Encje obrazu** (do 8, rotacja lub siatka) |
| zdjęcia mają pasować do pory dnia | zmiana **Przy zmianie pory dnia** (własne zdjęcia: foldery jak `Sunset`, `Night`) |
| automatyzacja ma pokazać wygaszacz | `switch.<display>_screensaver` włączony (przytrzymany, bez auto-wyłączenia; zob. [Sterowanie ekranem](Screen.md)) |
| tekst słabo widać na jasnym zdjęciu | tło za zegarem i informacjami dopasowuje się samo (*Zdjęcia › Czytelność*) |

<!-- help:screensaver -->
<a id="screensaver"></a>

## Wygaszacz ekranu

![Wygaszacz ekranu](../images/wiki/help/timeline.pl.svg)

Po czasie bezczynności wygaszacz zastępuje dashboard zegarem, zdjęciami lub widokiem dashboardu. Dotyk przywraca dashboard.

Ekran › Czas określa, kiedy uruchamia się wygaszacz i kiedy ekran się wyłącza. Encje informacyjne pokazują np. następne spotkanie, zadania do wykonania lub odczyty czujników; odtwarzacze multimediów pojawiają się tylko podczas odtwarzania. Strzałkami ↑/↓ obok encji zmieniasz kolejność ich wyświetlania.

**Animacje okolicznościowe** (aplikacja 3.4.7+, integracja 3.2.8+): od czasu do czasu krótka, zabawna animacja nad zegarem lub zdjęciami – bałwan zimą, fajerwerki w sylwestra, zajączek wielkanocny, dynie i nietoperze na Halloween, Święty Mikołaj w adwencie i na Boże Narodzenie, konfetti w karnawale, tort i konfetti w urodziny z napisem „Wszystkiego najlepszego, Anna!”. Urodziny pochodzą z wybranych kalendarzy: wydarzenia ze słowem „Urodziny” lub „Birthday” w tytule. Kolejność: urodziny, potem święto, potem pora roku. *Odstęp* ustala minuty między dwiema animacjami; w nocy odpoczywają (poza sylwestrowymi fajerwerkami) oraz w trybach *Nie przeszkadzać* i *Sen*. *Testuj animację* od razu odtwarza jedną, gdy działa wygaszacz. Animacje pochodzą z LottieFiles (Lottie Simple License) i dostarcza je integracja, nie aplikacja. *Także nad pulpitem* odtwarza je od czasu do czasu także nad stroną pulpitu, gdy wygaszacz jest wyłączony (własny odstęp, domyślnie 60 minut): tylko postacie w rogu lub przechodzące przez ekran, bez efektów pełnoekranowych, a dotknięcia trafiają do pulpitu. Gdy w wygaszaczu działa animacja pogody, efekty pełnoekranowe też są pomijane.

<!-- /help:screensaver -->

<!-- help:photos -->
<a id="photos"></a>

## Zdjęcia

![Zdjęcia](../images/wiki/help/phases.pl.svg)

![Zdjęcia](../images/wiki/help/glass.pl.svg)

Zdjęcia pochodzą z jednego źródła: darmowe zdjęcia pogody (HA Panel lub Pixabay), własne foldery z mediów HA albo encje obrazu i kamery.

Ruchoma pogoda (źródło Pogoda) buduje obraz z czterech warstw: z tyłu zdjęcie, przed nim pogoda w głębi, potem przezroczysta szyba z kroplami, smugami lub kurzem, a na wierzchu zegar i informacje. Zdjęcie jest barwione zgodnie z pogodą. Podgląd: Zdjęcia › Podgląd › Pokaż zdjęcia; *Pokaż na wyświetlaczu* każe wyświetlaczowi narysować go z wybraną pogodą.

Zmiana zdjęć według czasu, przy zmianie pory dnia i pogody, dowolnie łączone. Pora dnia podąża za słońcem w 6 etapach. Własne zdjęcia przypisujesz podfolderem lub nazwą pliku: morgendaemmerung, sonnenaufgang (lub morgen), tag, sonnenuntergang (lub abend), abenddaemmerung, nacht. Gdy brakuje etapu, używany jest ogólniejszy, potem zdjęcia bez takiego słowa.

**Ambient** (aplikacja 3.4.6+, integracja 3.2.6+): spokojne filmy w pętli w stylu wygaszacza TV – chmury, morze, las, góry, widoki z lotu ptaka, wodospady, gwiaździste niebo, kosmos – i/lub obrazy statyczne na te same tematy (*Zawartość*: mieszane, filmy, obrazy statyczne). Z opcją *Podążaj za pogodą* najpierw wybiera sceny pasujące do pogody i pory dnia. Wymaga darmowego klucza API Pixabay; HA pobiera pliki raz, przechowuje do 1,5 GB i sam je udostępnia, wyświetlacz również je buforuje. *Jakość wideo* Automatycznie = 720p na słabych wyświetlaczach (Shelly X2, NSPanel, Android 8), w innym razie 1080p; *Tylko obrazy statyczne* nie odtwarza filmów. Ruchoma pogoda działa także nad filmami, bez załamania światła.

<!-- /help:photos -->

<details>
<summary>Zawartość</summary>

| Tryb | Pokazuje |
|---|---|
| Zegar | zegar cyfrowy lub analogowy z datą, pogodą i encjami informacyjnymi (kalendarz, zadania, wartości czujników, odtwarzane); jak karta zegara: data w zegarze, wszystkie style tarczy, *Tło* = dysk za tarczą |
| Zdjęcia | zdjęcia z zegarem z **jednego źródła** |
| Widok pulpitu | jeden widok przypisanego pulpitu |

**Pierwsze dotknięcie przełącza** (tylko widok pulpitu, domyślnie wyłączone): widok pozostaje widoczny, tylko przyciemniony, więc dotknięcie karty działa od razu i jednocześnie kończy wygaszacz. Wyłączone: pierwsze dotknięcie tylko kończy wygaszacz. Ciemny ekran jest zawsze tylko wybudzany. Wymaga aplikacji 3.4.6 lub nowszej.

**Pogoda na szybie** (tylko widok pulpitu, domyślnie wyłączone): ruchoma pogoda na szybie z wygaszacza ze zdjęciami (krople, śnieg, mgła, grad, błyskawice, słońce, gwiazdy) leży nad przyciemnionym widokiem i podąża za encją pogody wygaszacza oraz porą dnia. Dotknięcia nadal trafiają do widoku. Na słabych wyświetlaczach kosztuje trochę wydajności. Wymaga aplikacji 3.4.6 lub nowszej.

Stuknięcie pogody lub bloku multimediów otwiera odpowiednie okno szczegółów. Aktywności na żywo i plakietki mogą
pojawiać się w wygaszaczu ([Powiadomienia](Notifications.md)).

**Teraz gra** (Multimedia › Wygląd): gdy wybrany odtwarzacz gra, wygaszacz pokazuje dużą okładkę,

*Pozycja plakietek na żywo*: górna krawędź (domyślnie), dolna krawędź lub pod zegarem i pogodą; zegar, pogoda i okładka robią miejsce. *Radio, playlista, album* (w *Treść*, tylko z „Teraz odtwarzane”) pokazuje stację, playlistę lub album przy okładce – jako plakietkę (ikona + nazwa) lub mini okładkę (obraz stacji lub playlisty, tylko gdy różni się od okładki utworu; albumy zawsze jako plakietka, aplikacja 3.4.5+), w jednej z sześciu pozycji, wewnątrz lub na środku krawędzi. Dotknięcie otwiera „Przeglądaj media” dokładnie tam: stacje radiowe, odtwarzaną playlistę z jej utworami lub album. Music Assistant nie przekazuje HA pochodzenia utworu; z HOMEii Flow Engine HA Panel odczytuje je z kolejki, bez niego dotknięcie otwiera listę wszystkich playlist (aplikacja 3.4.5+).

**Ochrona przed wypaleniem** (*Układ*): co minutę przesuwa zawartość o kilka pikseli przeciw wypaleniu OLED. Domyślnie wyłączona, bo na ekranach LCD zegar i pogoda tylko skaczą (aplikacja 3.4.5+).
tytuł, wykonawcę, postęp i przyciski poprzedni/odtwórz/następny; zegar i pogoda u góry. *Tło*: *Kolor okładki* (spokojny gradient) lub *Zdjęcie wygaszacza* (zdjęcie i animacja pogody za szybą, *Przyciemnij szkło* 0–90 %). *Gradient okładki* (przy *Zdjęcie wygaszacza*) nakłada dodatkowo gradient z okładki na zdjęcie, 0–100 % (0 = wyłączone). Dotknięcie okładki lub tytułu/wykonawcy/albumu otwiera odtwarzacz jak *Dotknięcie odtwarzania*; dotknięcie obok kończy wygaszacz; nowa okładka i gradient przechodzą płynnie. *Tylko dla aplikacji*: „Teraz odtwarzane” tylko, gdy na odtwarzaczu działa jedna z wybranych aplikacji (np. Apple TV: Muzyka, Spotify). Przy *Kolor okładki* opcja *Bez okładki: zdjęcie wygaszacza* pokazuje zdjęcie i pogodę za szybą, gdy odtwarzanie nie ma okładki. *Pozycja zegara* i *Pozycja pogody*: u góry lub na dole, po lewej, na środku lub po prawej (ta sama pozycja = jedno pod drugim). Opcjonalnie
włącza się sam, gdy zaczyna się odtwarzanie (ekran włączony i nietknięty 10 s); domyślnie wyłączone. Przy kilku odtwarzaczach *Uruchamiane przez* wybiera, które ją pokazują (pozostałe zostają małe). Zawartość (tytuł, wykonawca, album, aplikacja) i *Pokaż okładkę* działają też tutaj. Wyłączona *Data* ukrywa każdą datę, także w zegarze.

**Style zegara** (Zegar › Zawartość › Rodzaj): cyfrowy, analogowy, zegar klapkowy, zegar ścienny, zegar słowny (siatka niemiecka lub angielska, minuty jako kropki w rogach), zegar M3, Clock-Weather (symbol i stan pogody obok godziny, wymaga encji pogody), duży pogrubiony z gradientem ze zdjęcia, minimalny w stosie. W Wyglądzie: czcionka i kolor (automatyczny lub stały).

</details>

<details>
<summary>Lokalna stacja pogodowa</summary>

Obok encji pogody możesz dla każdego wyświetlacza wybrać czujniki własnej stacji pogodowej: karta *Wygaszacz ekranu* › Pogoda › **Stacja pogodowa**.

| Czujnik | Działanie |
|---|---|
| Temperatura | pokazywana zamiast temperatury z serwisu pogodowego |
| Wilgotność | pokazywana obok temperatury (tylko z czujnikiem) |
| Deszcz | koryguje stan: zgłasza sucho, a serwis podaje deszcz → chmury zamiast deszczu (burza zostaje burzą, deszcz ze śniegiem staje się śniegiem); zgłasza deszcz, a serwis podaje sucho → deszcz. Dotyczy zdjęcia, ruchomej pogody i ikony |

Stan, prognoza i zdjęcia pogody nadal pochodzą z encji pogody. Czujnik deszczu może być czujnikiem binarnym (włączony = deszcz) albo czujnikiem natężenia opadu, np. mm/h (powyżej 0 = deszcz); suma dzienna się nie nadaje. Dopóki czujnik jest niedostępny, obowiązuje wartość encji pogody. Wymaga aplikacji 3.3.5 lub nowszej.

</details>

<details>
<summary>Wydarzenia i zadania</summary>

Karta *Wygaszacz ekranu* › **Wydarzenia i zadania** pokazuje wydarzenia z kalendarzy i otwarte wpisy z list zadań bezpośrednio na wygaszaczu, każdy z symbolem, tytułem i godziną. Do 8 kalendarzy i 8 list zadań na wyświetlacz. Pozycja i rozmiar jak przy innych treściach (*Układ*).

**Kiedy wpis się pojawia** (*Czas wyświetlania*):

| Ustawienie | Działanie |
|---|---|
| Pokaż przed | wpis pojawia się tyle przed początkiem (wydarzenie) lub terminem (zadanie), np. 1 dzień; domyślnie 1 godz. |
| Pokaż po | zostaje tyle po końcu; domyślnie wył. |
| Pokaż do | *Koniec*: do końca wydarzenia plus *Pokaż po*; *Początek*: od początku tylko *Pokaż po* |
| Zachowaj zaległe | zaległe zadania pozostają widoczne (oznaczone), dopóki nie zostaną wykonane; domyślnie wł. |
| Zadania bez daty | domyślnie wył.; wtedy tylko z `[show always]` |

**Dla wpisu** wiersz w opisie zastępuje czasy: `[show -1d +2h]` (1 dzień przed, 2 godziny po), `[show always]`. Jednostki: `d`, `h`, `m` (także `HH:MM`). Zadanie tylko z datą obowiązuje cały dzień.

**Dla kalendarza / listy** (od 3.2.4, aplikacja od 3.4.4): każdy kalendarz i lista zadań przejmuje wartości z *Czas wyświetlania*, ale może ustawić własne: *Pokaż przed* (także **Wszystkie nadchodzące**), *Pokaż po*, dla kalendarzy *Pokaż do* i *Dni naprzód*, dla list *Zachowaj zaległe* i *Zadania bez daty*. Przykład: lista „Rutyny” z *Wszystkie nadchodzące*, pozostałe źródła 1 godz. przed. *Wszystkie nadchodzące* jest też dostępne jako wartość ogólna; wydarzenia sięgają wtedy do *Dni naprzód*. Wiersz `[show …]` wpisu nadal ma pierwszeństwo.

*Wygląd*: *Najwyżej* 1–10 wpisów (najpierw zaległe, potem według czasu), *Dni naprzód* = jak daleko wczytywane są wydarzenia. Bez widocznych wpisów blok znika. Wygaszacz rysuje ponownie tylko, gdy wpis się pojawia lub znika (i o północy), nie co minutę. Wymaga aplikacji 3.4.3 lub nowszej.

*Wygląd listy* (aplikacja 3.4.4 lub nowsza): **Lista według dni** (domyślnie; nagłówek dnia, godzina po lewej, kolor kalendarza jako pasek), **Kafelki** (szklany kafelek na wpis z kolorową krawędzią, duża godzina, miejsce pod spodem) lub **Oś czasu** (linia z punktami w kolorze kalendarza i znacznikiem *teraz*).

*Po dotknięciu*: **Szczegóły** (domyślnie) otwiera okno z godziną, kalendarzem, miejscem i opisem; zadania mają **Zrobione** do odhaczenia. **Karta** otwiera kartę kalendarza lub listy zadań w oknie. **Nic** tylko kończy wygaszacz. Jak wszystkie okna nad wygaszaczem zamykają się po ustawionym czasie (domyślnie 60 s).

</details>

<details>
<summary>Źródła zdjęć i pora dnia</summary>

Karta **Zdjęcia** zaczyna się od źródła; widać tylko jego opcje.

| Źródło | Pokazuje | Opcje |
|---|---|---|
| Pogoda | zdjęcia według bieżącej pogody (wymaga encji pogody, karta *Wygaszacz ekranu* › Pogoda) | źródło HA-Panel lub Pixabay (+ motyw), **Ruchoma pogoda** (zob. niżej) |
| Temat | zdjęcia Pixabay na jeden lub kilka tematów, niezależnie od pogody: natura, krajobraz, góry, morze, las, kwiaty, miasto, niebo | tematy (wielokrotny wybór); wymaga darmowego klucza API Pixabay |
| Własne | foldery multimediów HA (także Immich lub Zdjęcia Google przez HA); URL obrazu w *Więcej źródeł* | foldery |
| Encje obrazu | do 8 encji `image.` / `camera.` | rotacja lub siatka, interwał odświeżania (nowy obraz z kamery), wypełnij lub pokaż w całości |

Obrazy pogody podążają za **porą dnia** według wysokości słońca (świt, dzień, zachód, noc): zdjęcia na
wschód, zachód i noc, zdjęcia dzienne zabarwione o zmierzchu. Zdjęcia HA-Panel to CC0 / domena publiczna i
pochodzą z [repozytorium aplikacji](https://github.com/chochb/HA-Panel/tree/main/weather)
([autorzy](https://github.com/chochb/HA-Panel/blob/main/weather/CREDITS.md)). Home Assistant wyszukuje i serwuje zdjęcia
Pixabay (klucz nigdy nie opuszcza HA); **Nie pasuje** ukrywa na stałe bieżące zdjęcie Pixabay. **Pora roku i region** (domyślnie włączone) dopasowuje zdjęcia Pixabay do bieżącej pory roku i strefy klimatycznej lokalizacji HA: bez śniegu latem, bez palm w Europie Środkowej; na półkuli południowej pory roku są odwrócone.

**Pora dnia w 6 krokach** według wysokości słońca: noc (poniżej −6°), świt (−6…0°, rośnie), wschód słońca (0…8°),
dzień, zachód słońca (8…0°, maleje), zmierzch (0…−6°).

**Własne zdjęcia według pory dnia:** przy wyzwalaczu *Przy zmianie pory dnia* wygaszacz pokazuje tylko zdjęcia,
których podfolder lub nazwa zawiera słowo pory dnia, np. folder `Screensaver` z podfolderami `Dawn`,
`Sunrise`, `Day`, `Sunset`, `Dusk`, `Night` (słowa w innych językach panelu też działają; *Morning* liczy się
jako wschód, *Evening* jako zachód), albo nazwy jak `jezioro_sunset.jpg`. Gdy krok nie ma zdjęć, używany jest
szerszy krok (rano/wieczór), potem zdjęcia bez takiego słowa, potem zdjęcia dzienne. Czytany jest tylko jeden poziom podfolderów.
**Wypróbuj porę dnia** (Pogoda, Temat, Własne) pokazuje przez 2 minuty obrazy wybranej pory, gdy
wygaszacz jest aktywny.

</details>

<details>
<summary>Pogoda za szybą (animacje)</summary>

Przy źródle *Pogoda* i włączonej **Ruchomej pogodzie** wygaszacz składa obraz z czterech warstw, inspirowanych Apple Pogoda:

1. **Zdjęcie** – zabarwione według pogody (deszcz ciemniejszy i mniej nasycony, noc bardziej niebieska).
2. **Pogoda w głębi** – deszcz, śnieg, grad, błyskawice, mgła, wiatr, słońce i gwiazdy między zdjęciem a szybą.
3. **Przezroczysta szyba** – krople, kryształki, para lub kurz *na* szybie, załamujące zdjęcie.
4. **Zegar i informacje** z przodu.

| Pogoda | Co się porusza | |
|---|---|---|
| **Słonecznie** | promienie słońca, odblask obiektywu, kurz w świetle | ![Słonecznie: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/sunny.webp) |
| **Częściowe zachmurzenie** | łagodniejsze promienie, cienie chmur, kurz | ![Częściowe zachmurzenie: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/partlycloudy.webp) |
| **Pochmurno** | dryfujące cienie chmur, przygaszone zdjęcie | ![Pochmurno: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/cloudy.webp) |
| **Deszczowo** | cienkie smugi na trzech głębokościach; krople na szybie spływają, łączą się i załamują zdjęcie | ![Deszczowo: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/rainy.webp) |
| **Ulewa** | gęstszy deszcz z kurtynami, więcej i większych kropli | ![Ulewa: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/pouring.webp) |
| **Burza** | rozgałęziona błyskawica oświetlająca scenę, deszcz | ![Burza: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/lightning-rainy.webp) |
| **Śnieg** | płatki na trzech głębokościach, topniejące kryształki na szybie, szron w rogach | ![Śnieg: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/snowy.webp) |
| **Grad** | grad odbijający się od szyby | ![Grad: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/hail.webp) |
| **Mgła** | zaparowana szyba, strużki zostawiające czyste ślady | ![Mgła: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/fog.webp) |
| **Wietrznie** | narastające i słabnące porywy, strzępy chmur, kurz na trzech głębokościach | ![Wietrznie: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/windy.webp) |
| **Pogodna noc** | gwiazdy migoczące tylko w ciemnych częściach zdjęcia, spadające gwiazdy | ![Pogodna noc: animacja](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/weather/clear-night.webp) |

Nagrane w emulatorze (profil Shelly Wall Display XL) ze zdjęciami HA-Panel. Urządzenia z Androidem 8 (X2) rysują połowę cząsteczek przy 20 fps. **Wygaszacz › Podgląd › Pokaż wygaszacz** (od aplikacji 3.3.8) sprawia, że wyświetlacz buduje wygaszacz niewidocznie z własnymi ustawieniami i wysyła obraz; treść, źródło zdjęć, pogodę i porę dnia można zmienić tylko na potrzeby podglądu, nic nie jest zapisywane. Jeśli wygaszacz działa, pozostaje bez zmian; podgląd jest budowany niewidocznie obok, więc wybór działa także wtedy (od aplikacji 3.3.8). **Zdjęcia › Podgląd** pokazuje dla każdego wyświetlacza i z jego ustawieniami zdjęcia, z których wybiera wygaszacz, każde z tagami pokolorowanymi według powodu (pogoda, pora dnia, pora roku, region, motyw), oraz animację wybranej pogody; niepasujące zdjęcia z Pixabay można od razu odrzucić. Wyświetlacz nie musi działać. **Wypróbuj › Wypróbuj porę dnia** pokazuje dowolną porę przez 2 minuty, gdy wygaszacz jest aktywny. Zdjęcia z repozytorium, które już pokazują krople na szybie, są pomijane, gdy animacja jest włączona.

</details>

<details>
<summary>Zmiana zdjęć i przejście</summary>

| Ustawienie | Opcje |
|---|---|
| Zmiana obrazu | łączone wyzwalacze: po czasie, przy zmianie pory dnia (Pogoda, Temat, Własne: zdjęcia pasują do ranka, dnia, wieczoru lub nocy), przy zmianie pogody (Pogoda); brak = zostaje pierwszy obraz. Encje obrazu: *Zmień po* plus interwał odświeżania |
| Przejście | przenikanie, przenikanie z powolnym zoomem (Ken Burns), cięcie |
| Czas przejścia | 200–5000 ms (nie przy *cięciu*) |

</details>
