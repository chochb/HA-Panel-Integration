# Rozwiązywanie problemów

Znajdź swój problem poniżej. Każda odpowiedź zaczyna się od tego, co zrobić.

> [!TIP]
> Najpierw sprawdź **HA Panel › wyświetlacz › System › Sprawdź i zgłoś błąd › Autotest**, a w **System › Sprawdź i zgłoś błąd › Historia** co i dlaczego zrobił wyświetlacz.

> [!NOTE]
> Czujniki diagnostyczne wyświetlacza (strona urządzenia › Diagnostyka): obciążenie systemu, pamięć, CPU/RAM aplikacji oraz **Wolna pamięć** i **Temperatura CPU** (atrybut *thermal_status*: none, light, moderate, severe … z Androida). Pełna pamięć lub gorący CPU wyjaśniają wiele wolnych lub zawieszających się wyświetlaczy.

<details>
<summary>Wyświetlacz raz po raz traci połączenie</summary>

Zajrzyj do *Ustawienia › System › Naprawy*: od 5 zerwań w 24 godziny HA Panel podaje prawdopodobną przyczynę i co zrobić. Szczegóły w [Zerwania połączenia](Connection-Drops.md).

</details>

<details>
<summary>Kreator mówi, że wyświetlacz nie odpowiada na porcie 5555</summary>

Włącz adb jak w [Instalacji](Installation.md). Po przywróceniu ustawień fabrycznych jest znów wyłączone.

</details>

<details>
<summary>Inna aplikacja używa innego portu adb (np. Glassworks: 5556)</summary>

Wpisz port w **HA Panel › wyświetlacz › System › Zdalna konserwacja › Port adb** (domyślnie 5555). Instalacja, aktualizacje i restart używają go wtedy. Przy konfiguracji nowego wyświetlacza wpisz go w kroku adb kreatora. Glassworks blokuje 5555; włącz sieciowe adb na jego stronie zarządzania (port 8099) w *Security* i raz potwierdź „Zezwolić na debugowanie USB?” przyciskiem *Zawsze zezwalaj*.

</details>

<details>
<summary>Urządzenie ESPHome wyświetlacza nie pojawia się w Home Assistant</summary>

Włącz asystenta głosowego lub proxy Bluetooth wyświetlacza: połączenie ESPHome (port 6053) działa tylko, gdy jedno z nich jest włączone. Home Assistant pokaże wtedy wyświetlacz w *Ustawienia › Urządzenia i usługi › Wykryte*. Jeśli nie (np. mDNS zablokowany między sieciami), dodaj go ręcznie: *Dodaj integrację › ESPHome*, host = adres IP wyświetlacza, port 6053.

</details>

<details>
<summary>Urządzenie ESPHome pozostaje offline: inna aplikacja zajmuje port 6053 (np. Glassworks)</summary>

Port 6053 może obsługiwać tylko jedna aplikacja. Usuń drugą aplikację lub wyłącz jej część ESPHome (Glassworks: cofnij całkowicie jego instalatorem). HA Panel sam ponawia próbę po 10 s, a potem do co 60 s; gdy port jest wolny, restart aplikacji nie jest potrzebny.

</details>

<details>
<summary>Satelita głosowy jest niedostępny po restarcie Home Assistant</summary>

ESPHome rezygnuje, jeśli wyświetlacz odpowiada zbyt wolno podczas startu Home Assistant. Przeładuj wpis ESPHome wyświetlacza (*Ustawienia › Urządzenia i usługi › ESPHome › ⋮ › Wczytaj ponownie*).

</details>

<details>
<summary>Po przejściu na ESPHome ID encji kończą się na _2/_3 lub słowo aktywujące 2 jest puste</summary>

Zaktualizuj integrację: od 3.2.2b2 stare ID encji wracają przy następnym starcie Home Assistant; od 3.2.2b3 oba słowa aktywujące ustawione w HA Panel zostają zachowane, a pozostałe encje ESPHome dostają prefiks HA Panel. Jeśli słowo 2 nadal jest puste, wybierz je ponownie na urządzeniu ESPHome. Zajęte już ID pozostają bez zmian; zmień ich nazwę w ustawieniach encji.

</details>

<details>
<summary>Log: „…-assist_satellite already exists - ignoring”</summary>

Do integracji 3.2.2 może to oznaczać martwego satelitę: po przejściu na ESPHome następny restart aplikacji (np. aktualizacja) zostawia starą kopię satelity. Wyświetlacz słyszy słowo aktywujące, ale Home Assistant nic nie uruchamia, a komunikaty nie docierają. Rozwiązanie: raz uruchomić ponownie Home Assistant. Od 3.2.2.1 integracja zmienia nazwy encji tylko przy wyładowanym wpisie ESPHome i to się już nie zdarza.

</details>

<details>
<summary>Powrót do głosu przez HA Panel (lub przed instalacją integracji starszej niż 3.2.2)</summary>

Wyłącz wpis ESPHome wyświetlacza (*Ustawienia › Urządzenia i usługi › ESPHome › ⋮ › Wyłącz*). HA Panel przejmuje z powrotem encje satelity i asystenta pod starymi ID. Włącz wpis ponownie, aby wrócić do ESPHome.

</details>

<details>
<summary>Naprawa „zezwól na dostęp adb na wyświetlaczu”</summary>

Potwierdź „Zezwolić na debugowanie USB?” opcją *Zawsze zezwalaj*. Jeśli się nie pojawia: uruchom akcję **HA Panel: Zezwól na dostęp adb**. Jeśli aktualizacja aplikacji kończy się błędem „debugowanie USB nie jest dozwolone”, przyczyna jest ta sama: wyświetlacze mogą zapomnieć zezwolenie, np. po aktualizacji oprogramowania. Podczas aktualizacji aplikacji lub przełączania HA Panel czeka do 60 s na *Zezwól* i pokazuje odpowiednią naprawę.

</details>

<details>
<summary>„&lt;wyświetlacz&gt; chce się połączyć” po ponownej instalacji aplikacji</summary>

To normalne: nowa instalacja ma nowy klucz. Zatwierdź go.

</details>

<details>
<summary>Naprawa „Pulpit … nieobsługiwany”</summary>

Pulpit używa kart lub opcji, których aplikacja nie rysuje. Zastąp je (np. kafelkami), usuń lub zignoruj
problem. Zob. [Obsługiwane karty](Cards.md) i [Dodawanie kart](Contributing-Cards.md).

</details>

<details>
<summary>Wyświetlacz pokazuje aplikację Shelly po restarcie</summary>

Pasek boczny › System: sprawdź, czy jest w Stargate, potem *Przełącz na HA Panel*.

</details>

<details>
<summary>Wyświetlacz Shelly przyciemnia się po kilku sekundach lub sam robi się czarny</summary>

Shelly Stargate to chroniona aplikacja systemowa, która działa dalej w tle i stosuje własne ustawienia ekranu.
HA Panel przy każdym połączeniu wyłącza automatyczną jasność, automatyczne przyciemnianie i budzenie radarem Stargate
(Shelly RPC) i przywraca je po powrocie do Stargate. Limit czasu ekranu Androida wyłącza jednorazowo po instalacji lub
przejściu na HA Panel (poprzednie wartości zostają zapisane i wracają po powrocie do Stargate lub odinstalowaniu).
*Ekran wyłącza się automatycznie* i wygaszacz HA Panel przejmują tę rolę.

</details>

<details>
<summary>Naprawa termostatu „czujnik niedostępny przez Bluetooth”</summary>

Czujnik jest za daleko lub ma pustą baterię; do tego czasu wyświetlacz używa wartości z HA. Wyświetlacz włącza
Bluetooth i restartuje go, gdy Android przestaje skanować (najwyżej raz na godzinę).

</details>

<details>
<summary>Aktywność na żywo zniknęła po przesunięciu</summary>

Jest dalej jako plakietka w rzędzie plakietek (lub jako pasek świetlny, gdy plakietki na żywo są wyłączone).
Dotknij plakietki, aby znów ją pokazać. Zob. [Powiadomienia](Notifications.md).

</details>

<details>
<summary>Aktualizacja aplikacji się nie udaje lub nie jest oferowana</summary>

Sprawdź, czy adb da się włączyć (pasek boczny › System) i URL źródła aplikacji w opcjach
integracji. Bety przychodzą tylko w kanale *Beta* ([Kanał beta](Beta-Channel.md)).

</details>

<details>
<summary>Wyświetlacz nazywa się „Pegasus”, „Jenna” lub „Blake”</summary>

To nazwy kodowe Androida. HA Panel zmienia nazwy takich urządzeń na nazwę modelu; zaktualizuj integrację.

</details>

<details>
<summary>Wyświetlacz pokazuje Stargate (lub inną aplikację) zamiast HA Panel</summary>

Niektóre aplikacje zatrzymują HA Panel z zewnątrz – Shelly Stargate zrobił to na Wall Display XL po aktualizacji z chmury Shelly. Android nie uruchamia wtedy HA Panel ponownie sam. HA Panel to wykrywa: jeśli wyświetlacz pozostaje rozłączony, a aplikacja już nie działa, uruchamia ją ponownie przez sieciowe adb (po 2, 7 i 22 minutach) i pokazuje naprawę *HA Panel uruchomiony ponownie*. Jeśli adb jest nieosiągalne, pojawia się naprawa *HA Panel nie działa*: uruchom HA Panel na wyświetlaczu i pozostaw włączone sieciowe adb. Uruchamia też aplikację po każdej aktualizacji aplikacji i przywołuje HA Panel na pierwszy plan, jeśli aplikacja działa tylko w tle, a z przodu jest inna aplikacja (np. ustawienia Androida lub Stargate). Sieciowe adb pozostaje też włączone, dopóki aplikacja nie potwierdzi, że uruchamia się sama po starcie wyświetlacza (niektóre wyświetlacze, np. X2, to blokują); inaczej po zaniku zasilania nic nie przywróciłoby HA Panel. Od integracji 3.2.8 przy każdym połączeniu wyświetlacza (najwyżej co 6 godzin) ustawia też ponownie HA Panel jako ekran startowy i dopisuje go znowu do listy autostartu producenta; zastany stan pokazuje plik diagnostyczny w start_check.

</details>

<details>
<summary>Zgłaszanie problemów</summary>

Pobierz diagnostykę wyświetlacza i utwórz zgłoszenie błędu: [Zgłaszanie problemów](Reporting-Issues.md).

</details>
