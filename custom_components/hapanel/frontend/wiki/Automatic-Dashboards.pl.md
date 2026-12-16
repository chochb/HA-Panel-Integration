# Pulpity automatyczne

Pulpity, które budują się same (**Przegląd** HA, Obszary, simon42, Grafit i inne strategie), działają też na wyświetlaczu, bez przeglądarki.

![Jak powstają pulpity automatyczne](../images/wiki/strategy-flow.svg)

## Konfiguracja

1. Zainstaluj pulpit strategii jak zwykle w Home Assistant (np. simon42 z HACS).
2. Otwórz **HA Panel** › wyświetlacz › **Dashboard i wygląd** › karta **Dashboard** i wybierz go. **Przegląd** jest na liście.
3. Gotowe. Integracja oblicza widoki i wysyła je na wyświetlacz.

> [!TIP]
> Podstrony linkowane z bieżącego widoku są przygotowywane wcześniej i otwierają się od razu. Ustawienie w *Dashboard i wygląd › Wydajność*.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| dodajesz urządzenie, obszar lub encję | pulpit jest przeliczany w tle |
| nic się naprawdę nie zmieniło | wyświetlacz nie przeładowuje |
| stukasz kafelek obszaru lub podsumowania | strona otwiera się tymczasowo; przesuń w prawo lub stuknij wstecz |
| strategii nie da się uruchomić | jej błąd pojawia się na wyświetlaczu i w logu HA (`custom_components.hapanel.strategy`) |
| karta strategii ma opcje, których aplikacja nie rysuje | pojawia się jako problem, bez naprawy (pulpitów automatycznych nie da się edytować) |

<details>
<summary>Zgodność</summary>

| Pulpit | Strategia | Stan | Uwagi |
|---|---|---|---|
| Przegląd (strona startowa HA 2026.x) | `home` | ✅ | także domyślny pulpit `lovelace` bez własnej konfiguracji |
| Obszary | `areas` | ✅ | |
| Mapa | `map` | ✅ | |
| Nieużywane encje / oryginalne stany | `original-states` | ✅ | |
| [simon42 Dashboard Strategy](https://github.com/TheRealSimon42/simon42-dashboard-strategy) | `custom:simon42-dashboard` | ✅ | natywne karty podsumowań, świateł, rolet i klimatu |
| [Grafit](https://github.com/dnlbbrg/grafit-cards) | `custom:grafit` | ✅ | natywne karty pokoju, glance, domu, kolumn, multimediów i przycisków z aktualizacją na żywo; sortowanie przycisków, arkusze i tryb ścienny niedostępne |
| Sekcje automatyczne | `common-controls`, `device`, `entities` | ✅ | strategie sekcji i widoków w zwykłych pulpitach |
| Inne własne strategie | `custom:…` | 🟡 zwykle | działa, gdy ładowana jako klasyczny zasób skryptu; moduły ES jeszcze nie |

Prosimy [zgłaszać](https://github.com/chochb/HA-Panel-Integration/issues/new) strategie, które nie działają.

</details>

<details>
<summary>Jak to działa</summary>

- Integracja uruchamia **własny kod strategii** pulpitu we wbudowanym silniku JavaScript
  ([QuickJS](https://pypi.org/project/quickjs-ng/) lub V8 przez [mini-racer](https://pypi.org/project/mini-racer/) na
  systemach glibc) z uprawnieniami użytkownika HA wyświetlacza. Nic nie jest odtwarzane ani zgadywane: wynik jest
  taki sam jak w przeglądarce.
- Wynik jest buforowany i przeliczany po zmianach w rejestrach lub pulpitach oraz co 15 minut.
- Własne karty strategii są rysowane natywnie, gdy HA Panel je zna; encje, kafelki,
  nagłówki i teksty pochodzą z kodu karty, a aplikacja nakłada stany na żywo.
- Karty Grafit wstawione ręcznie do zwykłego dashboardu (pokój, home, glance, media, przycisk, kamery) są obliczane
  tak samo (integracja 3.1.3b2 i aplikacja 3.3.4b3 lub nowsze); reszta takiego dashboardu pozostaje jak zapisana.
- Wstępnie ładowane strony: *Automatycznie* (2, 4 lub 6 według pamięci) lub 0–16. Strona kosztuje ok. 5 MB; wstępne
  ładowanie zatrzymuje się przy 60 % pamięci aplikacji.

</details>

<details>
<summary>Wymagania</summary>

- Integracja 2.0 / aplikacja 2.35 lub nowsza.
- `quickjs-ng` i `mini-racer` to zależności integracji; Home Assistant je instaluje (x86-64, ARM64). Nic nie jest
  pobierane w trakcie działania. Pierwsze obliczenie dużego pulpitu trwa kilka sekund; kolejne pochodzą z bufora.

</details>
