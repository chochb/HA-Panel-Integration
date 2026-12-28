# Instalacja

Zainstaluj integrację raz; potem każdy wyświetlacz konfiguruje się kreatorem w Home Assistant.

![Kreator konfiguracji](../images/wiki/install-wizard.svg)

## Konfiguracja

1. Ustawienia › **Marketplace** (HA 2026.11+) lub **HACS** › dodaj repozytorium `https://github.com/chochb/HA-Panel-Integration`, zainstaluj **HA Panel** i zrestartuj Home Assistant.
2. Ustawienia › Urządzenia i usługi › **Dodaj integrację** › *HA Panel*. Na pasku bocznym pojawia się strona **HA Panel**.
3. Raz włącz na wyświetlaczu **adb przez Wi-Fi** (zob. niżej).
4. Wyświetlacz pojawia się w Ustawienia › Urządzenia i usługi › **Wykryte**. Kliknij **Dodaj** (lub *Dodaj urządzenie* › adres IP).
5. Przejdź kreator: co zastępuje HA Panel → adb → pulpit → funkcje → encje Shelly → autotest.

> [!TIP]
> Shelly Wall Display, które są już w integracji Shelly, wykrywane są same. Wybierz w kreatorze **Przejmij**, a Twoje automatyzacje działają dalej z tymi samymi ID encji.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| to Shelly Wall Display z integracji Shelly | pojawia się w *Wykryte* |
| to NSPanel Pro lub tablet | *Dodaj urządzenie* › adres IP, albo zainstaluj aplikację sam |
| zainstalowałeś aplikację i wpisałeś adres HA | wyświetlacz czeka na zatwierdzenie w *Wykryte* |
| port 5555 nie odpowiada | kreator pokazuje instrukcję adb dla tego modelu |
| wyświetlacz pyta „Zezwolić na debugowanie USB?” | zaznacz **Zawsze zezwalaj z tego komputera** i stuknij **Zezwól** |
| autotest pokazuje czerwone punkty | popraw je i kliknij **Sprawdź ponownie** (później też w *System › Diagnostyka*) |

<details>
<summary>Wymagania</summary>

- Home Assistant 2025.1 lub nowszy (Marketplace od 2026.11, wcześniej HACS)
- Dowolne urządzenie z Androidem 7.0 lub nowszym w tej samej sieci, np. tablet lub panel ścienny. Dodatkowa obsługa
  sprzętu dla Shelly Wall Display (X1, X1i, X2, X2i, XL) i Sonoff NSPanel Pro (Gen1, Gen2)
- adb przez Wi-Fi włączone raz; na niektórych urządzeniach potrzebny jest komputer z `adb` i kabel USB

</details>

<details>
<summary>adb na Shelly Wall Display</summary>

1. Wyświetlacz: **Ustawienia › Ogólny › O urządzeniu**. Stukaj wiersze **Wersja FW** (F) i **Wersja sprzętu** (H):
   - od firmware 2.8.4, wszystkie modele (także 2.8.7): `H F H H F F F F`, maks. 2 s między dotknięciami. Jeśli tryb debugowania jest już włączony, ta sama sekwencja go wyłącza.
   - firmware do 2.8.3: `F H F F H F H H`
2. Otwierają się **Developer Options** Shelly (tylko po angielsku), później także w **Ustawienia › Developer Options**. Stuknij **Open Android settings** › **Opcje programistyczne** › **Debugowanie USB** wł.
3. Od firmware 2.8.5: włącz **Enable ADB** w Developer Options Shelly (adb przez Wi-Fi, port 5555). Starszy firmware: podłącz komputer przez USB, uruchom
   `adb devices` (potwierdź na wyświetlaczu) i `adb tcpip 5555`, odłącz. Port 5555 zostaje otwarty po restarcie.
   Napisy jak w firmware 2.8.7; menu Shelly są w języku wyświetlacza, Developer Options Shelly zawsze po angielsku.

**Firmware 2.8.6:** zgłaszano, że sekwencja nie otwierała opcji programisty ([ShellyElevate #125](https://github.com/RapierXbox/ShellyElevate/issues/125)). W 2.8.7 odblokowanie jest takie samo jak w 2.8.5: zaktualizuj do 2.8.7 i wykonaj sekwencję powyżej.

</details>

<details>
<summary>Firmware 2.8.6, 2.8.7 i adb</summary>

- Od firmware 2.8.4 do 2.8.7 odblokowanie powyżej działa na wszystkich modelach; 2.8.7 zawiera tę samą sekwencję co 2.8.5.
- Dla **2.8.6** zgłoszono niedziałającą sekwencję. Na 2.8.6: zaktualizuj do 2.8.7.
- adb pozostawało włączone po aktualizacjach do 2.8.5 (dla późniejszych jeszcze niepotwierdzone). Kreator odczytuje firmware i podpowiada tylko na 2.8.6; dopóki
  HA Panel nie jest zainstalowany, powiadomienie o naprawie ostrzega, gdy integracja Shelly oferuje 2.8.6.

</details>

<details>
<summary>adb na NSPanel Pro, tablecie lub innym panelu</summary>

- **NSPanel Pro:** zob. [NSPanel Pro](NSPanel-Pro.md). Akceptuje adb bez pytania.
- **Tablety:** Ustawienia Androida › Informacje › stuknij 7 razy **Numer kompilacji** › Opcje programisty › **Debugowanie USB** wł.
  Android 11+: **Debugowanie bezprzewodowe** wł.; starsze: raz przez USB, `adb devices`, potwierdź, `adb tcpip 5555`.
  Niektóre panele mają adb na porcie 5555 od razu.
- **Bez adb:** zainstaluj `hapanel.apk` sam i wpisz w aplikacji adres Home Assistant. Wyświetlacz czeka
  wtedy na zatwierdzenie w *Wykryte*. Aktualizacje i zdalna konserwacja nadal wymagają adb.

</details>

<details>
<summary>Co robi kreator, krok po kroku</summary>

1. **Karta modelu:** co HA Panel zastępuje w tym modelu, co zostaje, jak wrócić.
2. **adb:** sprawdza port 5555 i łączy się własnym kluczem adb integracji (potwierdź na wyświetlaczu, do 60 s).
3. **Pulpit:** propozycja = nazwa obszaru wyświetlacza.
4. **Instalacja:** aplikacja staje się ekranem startowym; tworzone są użytkownik HA, token i klucz (bez dodatkowego zatwierdzania).
5. **Funkcje:** ustawienia fabryczne według typu modelu (zbliżenie, wygaszacz, automatyka baterii,
   lokalny termostat). Wszystko można później zmienić na pasku bocznym.
6. **Encje Shelly** (tylko Shelly): **Przejmij** (zalecane: encje HA Panel dostają dotychczasowe ID,
   encje Shelly `_shelly`, wpis Shelly zostaje wyłączony), **Równolegle** lub **Tylko wyłącz**.
7. **Autotest:** połączenie, wersja aplikacji, dostęp, adb, ekran startowy, pulpit, ekran, zegar,
   temperatura, przekaźniki i obecność. Czerwone punkty mówią, co zrobić.

Typ urządzenia decyduje, co jest oferowane: przekaźniki, przyciski i Stargate na Shelly, wyłączone usypianie Androida i
prawo blokady na NSPanel Pro, bateria i kamera na tabletach.

</details>

<details>
<summary>Strona HA Panel na pasku bocznym</summary>

Wybierz wyświetlacz u góry. Po lewej jest lista sekcji w grupach *Wyświetlanie*, *Funkcje* i *Urządzenie*, każda z krótkim stanem; po prawej wybrana sekcja. Na telefonie najpierw pojawia się lista, potem sekcja ze strzałką wstecz. Zablokowane ustawienia pokazują powód i prowadzą do przyczyny przez *Zmień*; *Przegląd* zbiera je w *Wskazówki*; liczba obok *Przegląd* je liczy. *Ignoruj* przestaje liczyć świadomie zaakceptowaną wskazówkę (ustawienie pozostaje), *Pokaż ponownie* przywraca zignorowane wskazówki. Każda sekcja to jedna kolumna kart (np. *Czasy*, *Wybudzanie*); tylko duże grupy otwierają się jako podstrona z listy, wiersz ścieżki powyżej prowadzi z powrotem. Pole wyszukiwania w nagłówku (na telefonie nad listą sekcji) znajduje każde ustawienie wraz z sekcją. Na komputerze i tablecie wyświetlacze są kartami w nagłówku; to, co się nie mieści, trafia od prawej do menu *Więcej*. Kolejność zmienia się, przeciągając kartę (myszą lub długim przytrzymaniem na tablecie) albo strzałkami w *Zmień kolejność …* w *Więcej*. Na telefonie wyświetlacz wybiera się pigułką w nagłówku; strzałki na tej liście zmieniają kolejność. Połączenie, wersje i uwagi znajdują się na karcie stanu w *Przeglądzie*. Tytuł strony zawiera pomoc, wybór trybu i po prawej ikonę resetu ↺; główny przełącznik to pierwszy wiersz pierwszej karty. Przed zmianą, przez którą coś innego przestaje działać, strona prosi o potwierdzenie. Sekcja *Tryby* zawiera wszystkie tryby. Do sekcji można linkować
bezpośrednio, np. `/hapanel#screen`. Pigułki stanu pokazują połączenie, wersje i ładowanie. *?* objaśnia
stronę; ikona książki otwiera tę wiki; ikona informacji karty otwiera szczegółową pomoc. ↺ w tytule otwiera okno, w którym wybierasz karty obszaru do zresetowania. Ikona kopiowania w nagłówku każdej sekcji (także na kafelkach i podstronach; pierwsza sekcja obszaru nazywa się *Ogólne*) kopiuje ustawienia na inne wyświetlacze (w oknie najpierw ustawienia, potem wyświetlacze docelowe): to, co zmieniono w tej sekcji podczas bieżącej sesji, jest wstępnie zaznaczone i można to odznaczyć, pozostałe ustawienia sekcji można dodać. Przed kopiowaniem każdy wyświetlacz jest sprawdzany: to, co by coś zepsuło (nic nie wybudza wyświetlacza, widok innego pulpitu), nigdy nie jest kopiowane; to, co nie zadziała lub należy do pomieszczenia, jest do wyboru z polem wyboru. *Cofnij* przywraca poprzedni stan przez 10 minut. Po ręcznej zmianie pasek proponuje zastosowanie jej na wyświetlaczach z tą samą wartością (wyświetlacze jako pigułki, dotknij, by odznaczyć lub zaznaczyć); *System › Widok › Proponuj zastosowanie gdzie indziej* to wyłącza.

</details>

<details>
<summary>Źródło aplikacji i aktualizacje</summary>

Integracja › **Konfiguruj** › **Źródło aktualizacji aplikacji**:

```
https://github.com/chochb/HA-Panel/releases/latest/download
```

Co 15 minut integracja czyta `hapanel.json` (wersja, SHA-256, notatki) i pobiera `hapanel.apk`, jeśli jest nowszy.
Poprzednia wersja jest zachowywana (`hapanel-prev.apk`) do powrotu. APK dla architektur (`abis`) są używane, gdy
pasują. Zostaw pole puste, aby samemu umieścić `hapanel.apk` i `hapanel.json` w `/config/hapanel/`.

Nowe wersje aplikacji pojawiają się jako `update.<display>_app`; instalacja zachowuje dostęp, klucz i ustawienia.
Aktualizacje integracji przychodzą przez Marketplace (lub HACS). Zob. też [Kanał beta](Beta-Channel.md).

</details>
