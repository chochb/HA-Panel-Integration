# Ustawienia wyświetlacza, powiększenie i gesty

Co pokazuje wyświetlacz i jak reaguje na dotyk: dashboard, motyw, powiększenie, wyskakujące okna, gesty i przyciski. Wszystko ustawia się w Home Assistant; wyświetlacz ma też własną stronę ustawień do zmian bezpośrednio na ścianie.

![Dashboard na wyświetlaczu](../images/wiki/a/a-dash.webp)

1. **Plakietki** u góry, jak w HA; aktywności na żywo wpisują się tutaj.
2. **Karty** rysuje sam HA Panel: dotknięcie przełącza, długie naciśnięcie otwiera szczegóły.
3. **Duże karty** z HACS (tu multimedia) też działają natywnie.
4. **Przesunięcie** w lewo lub w prawo zmienia widok.

## Konfiguracja

![Obszar Dashboard i wygląd w HA Panel](../images/wiki/dash-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › obszar **Dashboard i wygląd**.
2. **Dashboard**: dashboard, pasek tytułu, przycisk wstecz (w razie potrzeby dla podwidoku), powiększenie i wstępnie ładowane strony.
3. **Wygląd**: motyw, jasny/ciemny (przy *Automatyczny* według słońca lub godziny) i animacje.

Poniżej są karty **Wyskakujące okna**, **Obsługa** i **Treści WWW**: wygląd i zamykanie okien, dźwięk dotyku i obszar dotyku, karty iframe i WWW. Widok startowy po wybudzeniu jest w **Ekran** › *Wybudzanie i podtrzymanie*, gesty i przyciski na ramce w obszarze **Gesty i przyciski**.

Na wyświetlaczu: z pierwszego widoku przesuń w prawo lub dotknij **koła zębatego** na pasku tytułu. Ta strona działa też bez Home Assistant, np. aby wpisać adres HA.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| większy lub mniejszy tekst | **Powiększenie** w krokach co 5 % |
| bez paska kart | **Pasek tytułu** wył.; widoki zmieniane przesunięciem |
| po wyłączeniu wrócić do jednego widoku | **Po wybudzeniu** (Ekran › *Wybudzanie i podtrzymanie*) |
| wyłączyć światło przesunięciem dwoma palcami w górę | automatyzacja na zdarzenie *Przesunięcie* `up_2` (przykład niżej) |
| tajny gest | strona ustawień wyświetlacza › *Gesty* › nagraj i przypisz |
| łatwiej trafiać w małe przyciski | **Większy obszar dotyku** *Normalny* lub *Duży* |
| żeby nikt nie zmieniał ustawień na ścianie | *System* › *Dostęp i encje* › **Ustawienia na wyświetlaczu** (zob. niżej) |

## Szczegóły

<!-- help:view -->
<details><summary>Widok i encje</summary>
<a id="view"></a>

Każdy wyświetlacz ustawia się osobno: u góry wybierz wyświetlacz, potem obszar. Zmiany działają od razu; tylko termostat zapisuje się w całości. Widoczne obszary zależą od urządzenia.

**System › Strona HA Panel** dotyczy tej przeglądarki: *Pokaż pomoc* pokazuje lub ukrywa ikony informacji i podpowiedzi. *Sterowanie encjami* pokazuje ikonę przy każdym ustawieniu: dotknięcie robi z niego encję urządzenia (do automatyzacji i dashboardów), ponowne dotknięcie ją usuwa. Wartość jest ta sama, gdziekolwiek ją zmienisz. *Proponuj zastosowanie gdzie indziej* pyta po zmianie, czy ma też trafić na wyświetlacze z tą samą wartością. *Język* ustawia język tej strony (domyślnie: jak Home Assistant). *Klucz API Pixabay* dotyczy wszystkich wyświetlaczy i pobiera zdjęcia wygaszacza z Pixabay. *Wesprzyj HA Panel* prowadzi do GitHub Sponsors i Buy Me a Coffee (dobrowolnie).

</details>
<!-- /help:view -->

<!-- help:dashboard -->
<details><summary>Dashboard</summary>
<a id="dashboard"></a>

![Dashboard](../images/wiki/help/style.pl.svg)

Dashboard i widok startowy określają, co pokazuje wyświetlacz; motyw i jasny/ciemny określają kolory, jak w HA.

| Ustawienie | Efekt |
|---|---|
| **Wyskakujące okna** | jak karty otwierają się w oknie: wyśrodkowane lub arkusz od dołu, rozmiar, rogi, rozmycie, przyciemnienie, kolor (karta, motyw lub stały), *Pod spodem* przyciemnienie i rozmycie, *Zamknij* dotknięciem obok i po czasie (domyślnie 60 s). Dla karty w YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}` |
| **Wstępnie ładowane strony** | ile widoków przygotowuje się w tle (*Automatyczny* dopasowuje się do pamięci urządzenia) |
| **Dźwięk dotyku** | kliknięcie przy każdym dotknięciu |
| **Większy obszar dotyku** | dotknięcie tuż obok małego elementu (chip, plakietka, przycisk) i tak w niego trafia: *Normalny* 48 dp, *Duży* 64 dp, *Wył.* |
| **Karty iframe** | *Wył.*, *Sieć domowa* (domyślnie) lub *Wszystkie adresy*; widok WWW działa tylko, gdy karta jest widoczna |
| **Pokazuj nieobsługiwane karty przez WWW** | karty `custom:`, których HA Panel nie umie narysować, pojawiają się w prawdziwym frontendzie HA; kosztuje pamięć i czas, tylko na mocnych wyświetlaczach |

</details>
<!-- /help:dashboard -->

<!-- help:gestures -->
<details><summary>Gesty i przyciski</summary>
<a id="gestures"></a>

![Obszar Gesty i przyciski](../images/wiki/gestures-setup.pl.jpg)

Gesty wykonuje się na ekranie: dotknięcie, długie naciśnięcie, przesunięcie, od krawędzi, 1–3 palcami. Przyciski to przyciski na ramce i wejście przełącznika (SW). Wejście samo nie przełącza przekaźnika: przypisz je tutaj, np. *Przełącz encję* z przekaźnikiem 1.

**Jedna lista dla pulpitu i wygaszacza:** każdy gest ma *Działa w* Pulpit, Wygaszacz lub Oba i wszędzie może uruchamiać te same akcje. Na pulpicie jeden palec to zwykła obsługa, więc gesty wymagają tam 2 lub 3 palców, krawędzi albo sekwencji. W wygaszaczu pojedyncze stuknięcie go kończy; gesty to tam pojedyncze przesunięcie (1 do 3 palców) i podwójne stuknięcie, a dodatkowo akcje *Następne/poprzednie zdjęcie*, *Wstrzymaj/wznów pokaz* i *Do pulpitu*. Przełącznik *Gesty w wygaszaczu* wyłącza je wszystkie. Przyciski: jeden wiersz na przycisk, **Edytuj** przypisuje krótkie, podwójne, potrójne i długie naciśnięcie. Gesty w wygaszaczu wymagają aplikacji 3.4.8 lub nowszej.

Każde przypisanie uruchamia akcję: funkcja aplikacji (wygaszacz, wyłącz ekran, tryb, użytkownik, uruchom minutnik, ustawienia …), otwórz widok lub dashboard, otwórz lub przełącz encję, skrypt. *Tylko zdarzenie do HA (automatyzacja)* tylko zgłasza, decyduje automatyzacja. Przyciski zawsze zgłaszają swoje zdarzenie, także gdy są przypisane.

Awaryjny restart (5× dotknij, potem przesuń w dół) jest ustawiony fabrycznie i restartuje aplikację, gdy się zawiesi.

</details>
<!-- /help:gestures -->

<a id="local-settings-access"></a>
<details>
<summary>Ustawienia na wyświetlaczu (blokada, PIN)</summary>

*System › Dostęp i encje › Ustawienia na wyświetlaczu* decyduje, kiedy ustawienia można otworzyć na ścianie:

| Opcja | Połączony z HA | Bez połączenia |
|---|---|---|
| Zawsze (domyślnie) | otwarte | otwarte |
| Zawsze, z PIN-em | po PIN-ie | po PIN-ie |
| Tylko bez połączenia | zablokowane | otwarte |
| Tylko bez połączenia, z PIN-em | zablokowane | po PIN-ie |
| Nigdy | zablokowane | zablokowane |

Dotyczy każdej drogi wejścia (przesunięcie, koło zębate, gesty, przyciski) i ustawień Androida. Opcja jest zapisana na wyświetlaczu i działa też bez Home Assistant. Dopóki jest blokada, inne aplikacje, które wyjdą na pierwszy plan, są ponownie zamykane. PIN (4–8 cyfr) ustawia się w tej samej karcie; wyświetlacz przechowuje tylko solony skrót.

</details>

<details>
<summary>Uruchom ponownie wyświetlacz</summary>

Strona ustawień wyświetlacza › *System › Konserwacja i zaawansowane › Uruchom ponownie wyświetlacz* lub akcja gestu/przycisku *Uruchom ponownie wyświetlacz*. Działa przez lokalne adb na wyświetlaczu, więc także bez połączenia z Home Assistant. **Za pierwszym razem:** Android pyta *„Zezwolić na debugowanie USB?”*: zaznacz *Zawsze zezwalaj z tego komputera* i raz dotknij *Zezwól*. *Uruchom ponownie aplikację* restartuje tylko HA Panel.

</details>

<details>
<summary>Powiększenie, przesuwanie, przycisk wstecz, animacje</summary>

- **Powiększenie** to współczynnik gęstości systemowej Androida (100 % = system). Zmienia liczbę kolumn widoków z sekcjami jak węższe okno przeglądarki. X2 i X2i do 170 %.
- **Przesuwanie między widokami**: strona podąża za palcem; puść po 18 % szerokości lub szybkim ruchem. Wcięcie u góry pokazuje widok docelowy.
- **Przycisk wstecz w podwidokach**: bez paska tytułu podwidoki mają okrągły przycisk wstecz. Wyłącz, jeśli dashboard ma własne (Bubble Card, nawigacja M3); **Dla podwidoku › Edytuj** ustawia to dla każdej strony.
- **Animacje**: `@keyframes` z card_mod, `spin` z button-card, animowane GIF/WebP. Wyłączone oszczędzają energię na słabych wyświetlaczach; podczas wygaszacza i przy wyłączonym ekranie i tak są wstrzymane.

</details>

<details>
<summary>Sekcje strony ustawień na wyświetlaczu</summary>

| Sekcja | Zawartość |
|---|---|
| Ekran | jasność, automatyczna jasność, automatyczne wyłączanie, zbliżenie, dotyk, dźwięk dotyku, obszar dotyku, animacje |
| Wygląd | jasny/ciemny, motyw, powiększenie, pasek tytułu |
| Termostat | presety, harmonogram, czujnik, samodzielnie bez HA |
| Powiadomienia | otwarte powiadomienia, wyciszenie, dźwięk, pozycja, kierunki przesuwania, świecący pasek, plakietki na żywo |
| Gesty | nagrywanie i przypisywanie gestów |
| System | Aktualizacje, Sprawdź i zgłoś błąd, Dostęp i encje, Zdalna konserwacja, Opuść urządzenie; Strona HA Panel (dla wszystkich wyświetlaczy) |

</details>

<details>
<summary>Zdarzenia gestów i przykład</summary>

| Encja zdarzenia | Typy zdarzeń |
|---|---|
| *Przesunięcie* | `from_left`, `from_right`, `from_top`, `from_bottom` (jeden palec od krawędzi), `left_2` … `down_3` (2–3 palce) |
| *Dotknięcie* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 palce) |
| *Gest* | własne nagrane gesty, po nazwie |
| *Przycisk n*, *Przycisk zasilania*, *Wejście n naciśnięcie* | `short`, `double`, `triple`, `long` |

Przesunięcie jednym palcem od środka ekranu to zwykłe przewijanie i nie jest zgłaszane. Panele, których ekran dotykowy wykrywa tylko jeden palec (np. NSPanel Pro), mają tylko przesunięcia od krawędzi.

```yaml
triggers:
  - trigger: state
    entity_id: event.kitchen_shelly_wall_display_x2_swipe
    attribute: event_type
    to: up_2
actions:
  - action: light.turn_off
    target:
      area_id: kitchen
```

</details>
