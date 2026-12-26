# Ustawienia wyświetlacza, zoom i gesty

Większość ustawień jest w Home Assistant; wyświetlacz ma własną stronę ustawień do zmian bezpośrednio na ścianie.

## Konfiguracja

1. Na wyświetlaczu przesuń w prawo z pierwszego widoku lub stuknij **kartę z kołem zębatym** na pasku tytułu.
2. Wybierz sekcję: *Ekran*, *Wygląd*, *Termostat*, *Powiadomienia*, *Gesty* lub *System*.
3. Zmiany trafiają od razu do Home Assistant (lub przy następnym logowaniu, gdy jesteś offline).

> [!TIP]
> Strona ustawień działa bez Home Assistant i przed konfiguracją, np. do wpisania adresu HA.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| tekst jest za mały lub za duży | **Zoom** w krokach 5 % (pasek boczny *Dashboard i wygląd* › *Wyświetlanie* lub na wyświetlaczu) |
| nie chcesz paska kart | wyłącz **Pasek tytułu**; przesuwaj, aby zmieniać widoki |
| wyświetlacz ma wracać do widoku | **Widok startowy**: powrót po 10 s przy wyłączonym ekranie |
| przesunięcie dwoma palcami w górę ma gasić światło | automatyzacja na zdarzeniu *Przesunięcie* `up_2` (przykład niżej) |
| chcesz tajny gest | strona ustawień › *Gesty* › nagraj i przypisz |

<!-- help:view -->
<a id="view"></a>

## Widok i encje

Strona HA Panel ustawia każdy wyświetlacz osobno: u góry wybierz wyświetlacz, poniżej sekcję (Przegląd, Dashboard i wygląd, Ekran, Wygaszacz ekranu, Plakietki na żywo, Asystent głosowy, Gesty i przyciski, Termostat, Sprzęt, Obecność, Automatyka baterii, System). Zmiany działają od razu; tylko termostat zapisuje się w całości. Widoczne karty zależą od urządzenia.

System › Widok dotyczy tej przeglądarki: „Pokaż pomoc” pokazuje lub ukrywa ikony informacji, chipy pomocy i wskazówki. „Przełączniki encji” pokazuje przy każdym ustawieniu ikonę „także w urządzeniu”.

Także w urządzeniu: wiele ustawień istnieje najpierw tylko tutaj, bez encji. Dotknięcie ikony tworzy je jako encję (kategoria konfiguracja) w urządzeniu, np. do automatyzacji i pulpitów; kolejne dotknięcie ją usuwa. Wartość jest zawsze ta sama, niezależnie od miejsca zmiany.

„Pokaż wszystko w urządzeniu” tworzy wszystkie dla tego wyświetlacza. „Przywróć domyślne” zostawia jako encje tylko Ekran i Wygaszacz; wartości ustawień się nie zmieniają.

<!-- /help:view -->

<!-- help:dashboard -->
<a id="dashboard"></a>

## Dashboard

![Dashboard](../images/wiki/help/style.pl.svg)

Pulpit i strona startowa określają, co pokazuje wyświetlacz. Motyw i tryb ustalają kolory, jak w HA.

**Wyskakujące okna** (Dashboard › Pop-upy): jak HA Panel pokazuje kartę jako okno (stuknięcie w wygaszaczu, karta powiadomienia). Pozycja na środku lub arkusz od dołu, szerokość i wysokość w % (0 = automatycznie), narożniki, rozmycie tła (Android 12+), przyciemnienie, krycie, kolor z karty (kolor karty lub encji, światła w swoim kolorze), z motywu lub stały, zamykanie po stuknięciu obok i automatyczne zamykanie po kilku sekundach bez dotyku (domyślnie 60 s, 0 = nigdy; także dla szczegółów otwartych z wygaszacza). Dla karty w jej YAML: `hapanel_popup: {position: sheet, blur: 10, color: theme}`. Szczegóły zawsze pokazują zawartość Home Assistant; plakietki podążają za motywem.

**Treści WWW** (Dashboard › Treści WWW): HA Panel rysuje wszystko natywnie; widoki WWW tylko tam, gdzie na nie pozwolisz. *Karty iframe*: Wył., Sieć domowa (Home Assistant, `/local/…`, adresy w sieci domowej, domyślnie) lub Wszystkie adresy. Widok WWW działa tylko, gdy karta jest widoczna (około 60–120 MB). *Pokazuj nieobsługiwane karty przez WWW*: karty, których HA Panel nie rysuje natywnie (`custom:…`), pojawiają się w prawdziwym frontendzie Home Assistant zamiast symbolu „Karta nieobsługiwana“. Każda ładuje cały frontend HA (około 150–250 MB, kilka sekund, najwyżej 3 naraz), zmiana stron jest wyraźnie wolniejsza. Tylko na mocnych wyświetlaczach (od 1,5 GB RAM, Android 8, WebView 100); na słabszych, jak Shelly Wall Display X2, przełącznik jest zablokowany. Karty WWW używają motywu i trybu jasnego/ciemnego aplikacji; jeśli widok WWW się zatrzyma (mało pamięci), tylko ta karta pokazuje komunikat – aplikacja działa dalej (od aplikacji 3.4.4).

**Obszar dotyku** (Dashboard › Obsługa › Większy obszar dotyku): dotknięcie tuż obok małego elementu (chip, plakietka, przycisk w kafelku, pasek nawigacji) HA Panel nadal liczy jako dotknięcie tego elementu, a nie karty pod nim. *Normalny* (domyślnie): obszar dotyku co najmniej 48 dp, do 12 dp wokół elementu. *Duży*: co najmniej 64 dp, do 20 dp. *Wył.*: liczy się tylko dokładny obszar. Osobny przycisk obok zawsze zachowuje swoje dotknięcie; przesuwanie i przewijanie bez zmian. Dla każdego wyświetlacza, także na stronie ustawień wyświetlacza (od aplikacji 3.4.6).

<!-- /help:dashboard -->

<!-- help:gestures -->
<a id="gestures"></a>

## Gesty i przyciski

Gesty wykonujesz na ekranie: dotknięcie, długie naciśnięcie, przesunięcie, od krawędzi, 1–3 palcami. Przyciski to przyciski na ramce i wejście przełącznika (SW). Wejście samo nie przełącza przekaźnika: przypisz je tutaj, np. *Przełącz encję* z przekaźnikiem 1. W HA pojawia się też jako czujnik *Wejście 1* i zdarzenie *Naciśnięcie wejścia 1*.

Każde przypisanie uruchamia akcję: funkcja aplikacji, otwarcie widoku lub pulpitu, otwarcie lub przełączenie encji, skrypt. „Tylko zdarzenie do HA” zgłasza gest encji „Gest”, decyduje automatyzacja. Przyciski zawsze zgłaszają swoje zdarzenie, także przypisane.

Awaryjny restart (5× dotknij, potem przesuń w dół) jest przypisany domyślnie i restartuje aplikację, gdy się zawiesi.

<!-- /help:gestures -->

## Dostęp do ustawień na wyświetlaczu

*Strona HA Panel › System › Ustawienia na wyświetlaczu* określa, kiedy można otworzyć ustawienia na samym wyświetlaczu (od integracji 3.1.1b5 i aplikacji 3.3.2b6):

| Opcja | Połączony z HA | Bez połączenia |
|---|---|---|
| Zawsze (domyślnie) | otwarte | otwarte |
| Zawsze, z PIN-em | po PIN-ie | po PIN-ie |
| Tylko bez połączenia | zablokowane | otwarte |
| Tylko bez połączenia, z PIN-em | zablokowane | po PIN-ie |
| Nigdy | zablokowane | zablokowane |

Dotyczy to każdej drogi: przesunięcia z pierwszego widoku, koła zębatego na pasku tytułu, gestów i przycisków z akcją *Ustawienia*, a przez nie także ustawień Androida. Przesuwanie między widokami działa dalej. Opcja jest zapisana na wyświetlaczu i działa też po restarcie lub zaniku zasilania bez Home Assistant. Otwarte ustawienia zamykają się, a ustawienia Androida są opuszczane, gdy opcja przestaje na nie pozwalać, np. gdy wraca połączenie. Zarządzanie ze strony HA Panel jest zawsze możliwe. Gdy ustawienia są zablokowane, zablokowane są też inne aplikacje: jeśli inna aplikacja przejdzie na pierwszy plan (np. aplikacja Sonoff przez ukryty pływający przycisk NSPanel Pro), HA Panel wraca po około sekundzie; tamta aplikacja działa dalej w tle (aplikacja 3.3.4).

PIN (od 4 do 8 cyfr) ustawiasz na tej samej karcie. Na wyświetlaczu zapisany jest tylko skrót z solą. Jeśli wybierzesz opcję *z PIN-em*, zanim PIN istnieje, pojawi się pole PIN-u, a opcja zacznie działać po zapisaniu PIN-u. Usunięcie PIN-u zmienia „Zawsze, z PIN-em” na „Zawsze”, a „Tylko bez połączenia, z PIN-em” na „Tylko bez połączenia”. „Zawsze, z PIN-em” wymaga integracji 3.1.2 i aplikacji 3.3.3. Na wyświetlaczu PIN wpisuje się na klawiaturze numerycznej okna PIN; klawiatura Androida się nie otwiera (aplikacja 3.3.4).

## Uruchom ponownie wyświetlacz

*Ustawienia › System › Konserwacja i zaawansowane › Uruchom ponownie wyświetlacz* uruchamia ponownie całe urządzenie (od aplikacji 3.2b6). Dostępne też jako akcja *Uruchom ponownie wyświetlacz* dla gestów i przycisków.

Restart działa na samym wyświetlaczu przez lokalne adb, więc działa także bez połączenia z Home Assistant. Jeśli adb jest wyłączone, aplikacja włącza je na chwilę i wyłącza po restarcie. Dopiero gdy to się nie uda, prosi integrację.

> **Pierwsze użycie:** Android pyta na wyświetlaczu **„Zezwolić na debugowanie USB?”**. Raz zaznacz **„Zawsze zezwalaj z tego komputera”** i dotknij **Zezwól** – potem każdy restart działa bez pytania.

*Restart aplikacji* (ta sama strona) uruchamia ponownie tylko HA Panel, nie urządzenie.

<details>
<summary>Sekcje strony ustawień</summary>

| Sekcja | Zawartość |
|---|---|
| Ekran | jasność, automatyczna jasność, automatyczne wyłączanie, czas do wyłączenia, zbliżenie, wybudzanie dotykiem, dźwięk dotyku, większy obszar dotyku, animacje |
| Wygląd | tryb jasny/ciemny, motyw, zoom, pasek tytułu |
| Termostat | presety, harmonogram, czujnik, tryb samodzielny bez HA |
| Powiadomienia | otwarte powiadomienia, wyciszenie, dźwięk, pozycja, kierunki przesuwania, pasek świetlny, plakietki na żywo |
| Gesty | nagrywanie i przypisywanie gestów |
| System | połączenie i adres HA, aktualizacja, restart aplikacji, czyszczenie pamięci podręcznej, reset zoomu/motywu, adb, log, język (angielski, niemiecki, francuski, niderlandzki, hiszpański, włoski, polski, słowacki) |

Rzadko używane elementy są na podstronach ze strzałką wstecz.

</details>

<details>
<summary>Animacje</summary>

Karty mogą się poruszać jak w przeglądarce: `@keyframes` card_mod z `animation` na `ha-card` (cień, kolor ramki, tło, krycie, transform) i na ikonach (`ha-tile-icon`, `ha-state-icon`, `ha-icon`, `mushroom-shape-icon`), `spin`/`rotate` z button-card oraz animowane obrazy GIF/WebP. Zobacz [Karty](Cards.pl.md) › card_mod.

Przełącznik **Animacje** (Dashboard i wygląd › Wyświetlanie, encja `switch.…_animacje`, domyślnie włączony) wyłącza je dla danego wyświetlacza. Zatrzymują się też podczas wygaszacza, przy wyłączonym ekranie, gdy aplikacja działa w tle lub skala animacji Androida wynosi 0. Wyłączenie oszczędza zasoby na słabszych wyświetlaczach.

</details>

<details>
<summary>Przycisk wstecz w podwidokach</summary>

Bez nagłówka podwidoki i tymczasowo pokazane dashboardy mają okrągły przycisk wstecz w lewym górnym rogu. Jeśli dashboard ma własne przyciski wstecz (np. Bubble Card, nawigacja M3), wyłącz **Przycisk wstecz w podwidokach** (domyślnie włączony) dla danego wyświetlacza. Powrót gestem lub klawiszem nadal działa. Z nagłówkiem zostaje jego strzałka wstecz.

Przełącznik to ustawienie domyślne. **Podwidoki › Wybierz …** pokazuje podwidoki pulpitu wyświetlacza (także pulpitów automatycznych); zaznacz lub odznacz każdą stronę albo użyj *Wszystkie wł./wył.*. Zapisywane są tylko różnice; nowe podwidoki stosują ustawienie domyślne, usunięte znikają. *Tymczasowo pokazane pulpity* dotyczy pulpitów otwieranych gestem lub klawiszem. Przy włączonym pasku tytułu oba są wyszarzone.

</details>

<details>
<summary>Zoom</summary>

Zoom to mnożnik gęstości systemu Android w **krokach 5 %** (100 % = system). X2 i X2i sięgają
170 % (ok. układ CSS o szerokości 240 px). Ustawia się go encją wyboru *Zoom*, na pasku bocznym
(*Dashboard i wygląd* › *Wyświetlanie*) lub na stronie ustawień. Zoom zmienia liczbę kolumn widoków
sekcji jak węższe okno przeglądarki.

</details>

<details>
<summary>Przesuwanie między widokami</summary>

Strona podąża za palcem; sąsiednie widoki są przygotowywane w tle. Puść po 18 % szerokości (lub szybkim
ruchem), aby zmienić widok. Wycięcie u góry pokazuje ikonę i tytuł widoku docelowego; ikona przyjmuje kolor
główny, gdy puszczenie zmieni widok.

</details>

<details>
<summary>Zdarzenia gestów i przykład</summary>

| Encja zdarzenia | Typy zdarzeń |
|---|---|
| *Przesunięcie* | `from_left`, `from_right`, `from_top`, `from_bottom` (jeden palec od krawędzi), `left_2` … `down_3` (2–3 palce) |
| *Stuknięcie* | `double_1`, `triple_1`, `long_1`, `tap_2` … `long_3` (2–3 palce) |
| *Gest* | Twoje nagrane gesty, po nazwie |
| *Przycisk n*, *Przycisk zasilania*, *Wejście n naciśnięcie* | `short`, `double`, `triple`, `long` |

> **Które przesunięcia są zgłaszane?** Przesunięcie jednym palcem rozpoczęte na środku ekranu *nie* jest zgłaszane – to zwykłe przewijanie i obsługa suwaków. Zgłaszane są przesunięcia jednym palcem **rozpoczęte przy krawędzi ekranu** oraz przesunięcia **2 lub 3 palcami** w dowolnym miejscu i kierunku. Panele, których ekran dotykowy wykrywa tylko jeden palec (np. Sonoff NSPanel Pro), mają więc tylko przesunięcia od krawędzi.

Twoje gesty mogą też uruchamiać funkcje systemowe: restart aplikacji, otwarcie ustawień, widok startowy, ponowne połączenie.
Domyślnie: **stuknij 5 razy i przesuń w dół = restart aplikacji**.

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
