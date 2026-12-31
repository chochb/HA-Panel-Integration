# Wiki HA Panel

HA Panel wyświetla pulpity Home Assistant **natywnie** na dowolnym urządzeniu z Androidem – tablecie lub panelu ściennym: szybko i bez przeglądarki.

| ![Twój pulpit, rysowany natywnie](../images/screens/hero-xl.jpg) | ![Twój motyw, jasny lub ciemny](../images/screens/themes.jpg) | ![Aktywności i plakietki na żywo](../images/screens/live-activities.jpg) | ![Pop-upy i okna szczegółów](../images/screens/popups.jpg) | ![Wygaszacz: zegar, zdjęcia, pogoda za szybą](../images/screens/screensaver.jpg) | ![M3 Cards i popularne karty niestandardowe](../images/screens/m3-overview-light.jpg) | ![Wszystkie ustawienia w Home Assistant](../images/screens/sidebar-overview.jpg) | ![Ustawienia na wyświetlaczu, także bez HA](../images/screens/settings-display.jpg) |
|---|---|---|---|---|---|---|---|

| Chcę … | Strona |
|---|---|
| skonfigurować wyświetlacz | [Instalacja](Installation.md) |
| skonfigurować najważniejsze funkcje krok po kroku | [Asystenci konfiguracji](Setup-Wizards.md) |
| sterować, kiedy ekran jest włączony, przyciemniony lub wyłączony | [Sterowanie ekranem](Screen.md) |
| pokazywać zegar, zdjęcia lub pogodę w spoczynku | [Wygaszacz ekranu](Screensaver.md) |
| wysyłać powiadomienia i aktywności na żywo | [Powiadomienia](Notifications.md) |
| tworzyć powiadomienia bez YAML | [Powiadomienia › Blueprint](Notifications.md#blueprint) |
| pokazywać rzeczy tylko, gdy ktoś jest w pokoju | [Obecność](Presence.md) |
| przełączać kilka ustawień naraz (Nie przeszkadzać, Sen …) | [Tryby](Modes.pl.md) |
| zmienić zoom, pasek tytułu, widok startowy lub przesunięcia | [Ustawienia wyświetlacza](Display-Settings.md) |
| używać Przeglądu, Obszarów, simon42 lub Grafit | [Pulpity automatyczne](Automatic-Dashboards.md) |
| sprawdzić, czy moje karty są obsługiwane | [Obsługiwane karty](Cards.md) · [M3 Cards](M3-Cards.md) · [HOMEii Music Flow](HOMEii-Music-Flow.md) |
| pozwolić wyświetlaczowi sterować ogrzewaniem | [Termostat](Thermostat.md) |
| używać głosu, proxy Bluetooth lub kamery | [Funkcje](Features.md) |
| dbać o baterię tabletu | [Automatyka baterii](Battery-Automation.md) |
| używać Sonoff NSPanel Pro | [NSPanel Pro](NSPanel-Pro.md) |
| użyć dotykowego wyświetlacza ESP32 (eksperymentalne) | [Wyświetlacze ESP](ESP-Displays.md) |
| testować nowe wersje jako pierwszy | [Kanał beta](Beta-Channel.md) |
| wrócić do oryginalnej aplikacji lub odinstalować | [Oryginalna aplikacja i odinstalowanie](Stargate-and-Uninstall.md) |
| rozwiązać problem | [Rozwiązywanie problemów](Troubleshooting.md) |
| zgłosić problem | [Zgłaszanie problemów](Reporting-Issues.md) |
| dodać obsługę karty | [Dodawanie kart](Contributing-Cards.md) |
| zrozumieć, co i jak jest chronione | [Bezpieczeństwo](Security.md) |

> [!TIP]
> W Home Assistant ikona książki w nagłówku strony **HA Panel** otwiera tę wiki w Twoim języku.

<details>
<summary>Obsługiwane urządzenia</summary>

- **Shelly Wall Display** X2, X2i, XL (w codziennym użyciu), X1i, X1 (raporty użytkowników; X1 nie ma czujnika zbliżenia)
- **Sonoff NSPanel Pro** 86/120 Gen1 i 86 Gen2 (zob. [NSPanel Pro](NSPanel-Pro.md))
- **Tablety z Androidem** od Androida 7.0 (np. Teclast T65) i inne panele ścienne z Androidem
  ([daj nam znać](https://github.com/chochb/HA-Panel-Integration/issues/new))

</details>

<details>
<summary>Architektura</summary>

- **Aplikacja Android** ([chochb/HA-Panel](https://github.com/chochb/HA-Panel)) rysuje Lovelace natywnie.
- **Integracja Home Assistant** ([chochb/HA-Panel-Integration](https://github.com/chochb/HA-Panel-Integration))
  instaluje, konfiguruje i łączy aplikację.
- README: [English](https://github.com/chochb/HA-Panel-Integration/blob/main/README.md) ·
  [Deutsch](https://github.com/chochb/HA-Panel-Integration/blob/main/README.de.md)
- Lista zmian: [aplikacja](https://github.com/chochb/HA-Panel/blob/main/CHANGELOG.md) ·
  [integracja](https://github.com/chochb/HA-Panel-Integration/blob/main/CHANGELOG.md)

</details>
