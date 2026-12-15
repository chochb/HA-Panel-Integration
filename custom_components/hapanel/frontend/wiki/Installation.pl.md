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

1. Wyświetlacz: Ustawienia › Ogólne › O urządzeniu. Stukaj wiersze **Firmware (F)** i **Hardware (H)**:
   - firmware 2.8.4 i 2.8.5, wszystkie modele: `H F H H F F F F`
   - firmware do 2.8.3: `F H F F H F H H`
2. Otwierają się opcje programisty Shelly. Stuknij **Otwórz ustawienia Androida** › Opcje programisty › **Debugowanie USB** wł.
3. Od firmware 2.8.5: włącz **Enable ADB over WiFi**. Starszy firmware: podłącz komputer przez USB, uruchom
   `adb devices` (potwierdź na wyświetlaczu) i `adb tcpip 5555`, odłącz. Port 5555 zostaje otwarty po restarcie.

**Firmware 2.8.6:** sekwencja stuknięć nie otwiera już opcji programisty ([ShellyElevate #125](https://github.com/RapierXbox/ShellyElevate/issues/125)). Droga powrotu
bez otwierania wyświetlacza: wyślij `curl -X POST http://<IP>/rpc/Shelly.UninstallAllUpdates` z komputera w tej samej sieci (z hasłem urządzenia dodaj
`--digest -u admin:<hasło>`). Wyświetlacz wraca do fabrycznego firmware. **Zostaje przy tym przywrócony do ustawień
fabrycznych**: Wi-Fi zostaje, ustawienia i sceny Shelly przepadają. Potem włącz adb jak wyżej i zainstaluj HA Panel. Zostań
na tym firmware lub aktualizuj najwyżej do 2.8.5; nie wiadomo jeszcze, czy adb przetrwa aktualizację do 2.8.6.

</details>

<details>
<summary>Firmware 2.8.6 i adb</summary>

- Do firmware **2.8.5** odblokowanie powyżej działa. Od **2.8.6** Shelly je usunęło: stukanie nic nie daje.
- Dlatego **włącz adb przed każdą aktualizacją firmware**. adb pozostawało włączone po aktualizacjach do 2.8.5; nie wiadomo
  jeszcze, czy przetrwa aktualizację do 2.8.6, więc na razie najwyżej 2.8.5.
- Kreator konfiguracji odczytuje firmware wyświetlacza i odpowiednio ostrzega. Dopóki HA Panel nie jest zainstalowany,
  ostrzega też zgłoszenie naprawy, gdy integracja Shelly oferuje aktualizację powyżej 2.8.5.
- Już na 2.8.6: zobacz drogę powrotu powyżej.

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

Wybierz wyświetlacz u góry. Po lewej jest lista sekcji w grupach *Wyświetlanie*, *Funkcje* i *Urządzenie*, każda z krótkim stanem; po prawej wybrana sekcja. Na telefonie najpierw pojawia się lista, potem sekcja ze strzałką wstecz. Zablokowane ustawienia pokazują powód i prowadzą do przyczyny przez *Zmień*; *Przegląd* zbiera je w *Wskazówki*; liczba obok *Przegląd* je liczy. *Ignoruj* przestaje liczyć świadomie zaakceptowaną wskazówkę (ustawienie pozostaje), *Pokaż ponownie* przywraca zignorowane wskazówki. Każda sekcja to jedna kolumna kart (np. *Czasy*, *Wybudzanie*); tylko duże grupy otwierają się jako podstrona z listy, wiersz ścieżki powyżej prowadzi z powrotem. Pole wyszukiwania w nagłówku (na telefonie nad listą sekcji) znajduje każde ustawienie wraz z sekcją. Na komputerze i tablecie wyświetlacze są kartami w nagłówku; to, co się nie mieści, trafia od prawej do menu *Więcej*. Kolejność zmienia się, przeciągając kartę (myszą lub długim przytrzymaniem na tablecie) albo strzałkami w *Zmień kolejność …* w *Więcej*. Na telefonie wyświetlacz wybiera się pigułką w nagłówku; strzałki na tej liście zmieniają kolejność. Połączenie, wersje i uwagi znajdują się na karcie stanu w *Przeglądzie*. Tytuł strony zawiera pomoc, menu karty i główny przełącznik sekcji. Przed zmianą, przez którą coś innego przestaje działać, strona prosi o potwierdzenie. Sekcja *Tryby* zawiera wszystkie tryby. Do sekcji można linkować
bezpośrednio, np. `/hapanel#screen`. Pigułki stanu pokazują połączenie, wersje i ładowanie. *?* objaśnia
stronę; ikona książki otwiera tę wiki; ikona informacji karty otwiera szczegółową pomoc. Menu *⋮*
karty resetuje ją lub kopiuje jej ustawienia na inne wyświetlacze.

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
