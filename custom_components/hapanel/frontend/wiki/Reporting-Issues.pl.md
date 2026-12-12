# Zgłaszanie problemów

Coś nie działa? Jeden plik mówi nam prawie wszystko. Dołącz go do każdego zgłoszenia błędu.

## 1. Pobierz diagnostykę

Ustawienia › Urządzenia oraz usługi › HA Panel › twój wyświetlacz › ⋮ › **Pobierz diagnostykę**.

Plik zawiera wersje, ustawienia wyświetlacza, autotest, historię (co włączyło lub wyłączyło ekran i dlaczego), uwagi do dashboardu, log aplikacji (ostatnie 500 linii), raporty awarii ze stack trace (aplikacja 3.1 lub nowsza), stan ekranu i sprzętu oraz raport sprzętowy.

**Nie** zawiera adresów IP ani MAC, adresów e-mail, nazw hostów, kluczy, tokenów ani nazwy wyświetlacza. Mimo to rzuć na niego okiem przed wysłaniem.

Wyświetlacz offline? Plik i tak zawiera ostatni raport aplikacji, który otrzymał Home Assistant.

## 2. Opcjonalnie: log debugowania

Tylko jeśli o to poprosimy albo przy problemach z instalacją lub po stronie Home Assistant: Ustawienia › Urządzenia oraz usługi › HA Panel › ⋮ › **Włącz logowanie debugowania**, odtwórz problem, potem **Wyłącz logowanie debugowania**. Home Assistant pobierze plik logu.

> [!WARNING]
> Ten log pochodzi z Home Assistant i **nie** jest anonimizowany przez HA Panel. Przed wysłaniem poszukaj w nim adresów IP i nazw.

## 3. Utwórz zgłoszenie

[Nowe zgłoszenie błędu](https://github.com/chochb/HA-Panel-Integration/issues/new?template=bug_report.yml): co zrobiłeś, czego oczekiwałeś, co się stało, potem przeciągnij pliki.

## Wskazówki

- Zapisz godzinę: historia i log mają znaczniki czasu.
- Przy problemach z wyświetlaniem bardzo pomaga zdjęcie lub zrzut ekranu.
