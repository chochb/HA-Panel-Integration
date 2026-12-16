# Zgłaszanie problemów

Coś nie działa? Jeden plik mówi nam prawie wszystko. Dołącz go do każdego zgłoszenia błędu.

## 1. Pobierz diagnostykę

Ustawienia › Urządzenia oraz usługi › HA Panel › twój wyświetlacz › ⋮ › **Pobierz diagnostykę**.

Skrót: pasek boczny HA Panel › wyświetlacz › System › Autotest › **Pobierz diagnostykę** lub **Zgłoś problem** (otwiera formularz z twoimi wersjami).

Plik zawiera wersje, ustawienia wyświetlacza, autotest, historię (co włączyło lub wyłączyło ekran i dlaczego), uwagi do dashboardu, log aplikacji (ostatnie 500 linii), raporty awarii ze stack trace (aplikacja 3.1 lub nowsza), stan ekranu i sprzętu oraz raport sprzętowy.

**Nie** zawiera adresów IP ani MAC, adresów e-mail, nazw hostów, kluczy, tokenów ani nazwy wyświetlacza. Mimo to rzuć na niego okiem przed wysłaniem.

Wyświetlacz offline? Plik i tak zawiera ostatni raport aplikacji, który otrzymał Home Assistant.

## Awaria aplikacji, tryb awaryjny, karty błędu

Od aplikacji 3.3.4b7 z integracją 3.1.3b6 problemy wyświetlacza pojawiają się w *Ustawienia › Naprawy*:

- **Awaria HA Panel** – aplikacja nieoczekiwanie się zamknęła. Naprawa podaje błąd i linię kodu.
- **HA Panel w trybie awaryjnym** – aplikacja trzy razy w ciągu pięciu minut uległa awarii podczas wyświetlania pulpitu i uruchamia się teraz bez niego, aby wyświetlacz pozostał połączony. Gdy tylko zmienisz pulpit w Home Assistant lub wybierzesz inny dla wyświetlacza, zostanie wczytany ponownie; *Wczytaj pulpit ponownie* na wyświetlaczu działa tak samo.
- **Nie można wyświetlić kart** – jedna karta zawiodła; widać kartę błędu, reszta pulpitu działa.

Dla wszystkich trzech: dołącz diagnostykę i **YAML pulpitu** (pulpit › ⋮ › Edytuj › ⋮ › Edytor surowej konfiguracji; usuń dane prywatne) – dzięki temu odtworzymy awarię na naszych wyświetlaczach testowych.

## 2. Opcjonalnie: log debugowania

Tylko jeśli o to poprosimy albo przy problemach z instalacją lub po stronie Home Assistant: Ustawienia › Urządzenia oraz usługi › HA Panel › ⋮ › **Włącz logowanie debugowania**, odtwórz problem, potem **Wyłącz logowanie debugowania**. Home Assistant pobierze plik logu. Od integracji 3.0.1b8 i aplikacji 3.1b7 wyświetlacze przełączają się jednocześnie na szczegółowy log: ich log, wartości czujników i zmiany jasności trafiają do tego samego pliku.

> [!WARNING]
> Ten log pochodzi z Home Assistant i **nie** jest anonimizowany przez HA Panel. Przed wysłaniem poszukaj w nim adresów IP i nazw.

## 3. Utwórz zgłoszenie

[Nowe zgłoszenie błędu](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): co zrobiłeś, czego oczekiwałeś, co się stało, potem przeciągnij pliki.

## Wskazówki

- Zapisz godzinę: historia i log mają znaczniki czasu.
- Przy problemach z wyświetlaniem bardzo pomaga zdjęcie lub zrzut ekranu.
