# Rozwiązywanie problemów

Znajdź swój problem poniżej. Każda odpowiedź zaczyna się od tego, co zrobić.

> [!TIP]
> Najpierw sprawdź **HA Panel › wyświetlacz › System › Diagnostyka › Autotest**, a w **System › Historia** co i dlaczego zrobił wyświetlacz.

> [!NOTE]
> Czujniki diagnostyczne wyświetlacza: od integracji 3.2.0 z aplikacją 3.4 także **Wolna pamięć** i **Temperatura CPU** (atrybut *thermal_status* z Androida).

<details>
<summary>Kreator mówi, że wyświetlacz nie odpowiada na porcie 5555</summary>

Włącz adb jak w [Instalacji](Installation.md). Po przywróceniu ustawień fabrycznych jest znów wyłączone.

</details>

<details>
<summary>Inna aplikacja używa innego portu adb (np. Glassworks: 5556)</summary>

Wpisz port w **HA Panel › wyświetlacz › System › Zdalna konserwacja › Port adb** (domyślnie 5555). Instalacja, aktualizacje i restart używają go wtedy. Przy konfiguracji nowego wyświetlacza wpisz go w kroku adb kreatora. Glassworks blokuje 5555; włącz sieciowe adb na jego stronie zarządzania (port 8099) w *Security* i raz potwierdź „Zezwolić na debugowanie USB?” przyciskiem *Zawsze zezwalaj*.

</details>

<details>
<summary>Naprawa „zezwól na dostęp adb na wyświetlaczu”</summary>

Potwierdź „Zezwolić na debugowanie USB?” opcją *Zawsze zezwalaj*. Jeśli się nie pojawia: uruchom akcję **HA Panel: allow adb access**. Jeśli aktualizacja aplikacji kończy się błędem „debugowanie USB nie jest dozwolone”, przyczyna jest ta sama: wyświetlacze mogą zapomnieć zezwolenie, np. po aktualizacji oprogramowania.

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

Shelly Stargate nadal stosuje w tle własne ustawienia ekranu. Wyłącz przyciemnianie i wyłączanie w
ustawieniach ekranu Stargate; *Wyłączaj automatycznie* i wygaszacz HA Panel przejmują tę rolę. HA Panel
wyłącza też limit czasu Androida przy każdym połączeniu wyświetlacza.

</details>

<details>
<summary>Naprawa termostatu „czujnik niedostępny przez Bluetooth”</summary>

Czujnik jest za daleko lub ma pustą baterię; do tego czasu wyświetlacz używa wartości z HA. Wyświetlacz włącza
Bluetooth i restartuje go, gdy Android przestaje skanować (najwyżej raz na godzinę).

</details>

<details>
<summary>Aktywność na żywo zniknęła po przesunięciu</summary>

Jest dalej jako plakietka w rzędzie plakietek (lub jako pasek świetlny, gdy plakietki na żywo są wyłączone).
Przytrzymaj plakietkę, aby znów ją pokazać. Zob. [Powiadomienia](Notifications.md).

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
<summary>Zgłaszanie problemów</summary>

Pobierz diagnostykę wyświetlacza i utwórz zgłoszenie błędu: [Zgłaszanie problemów](Reporting-Issues.md).

</details>
