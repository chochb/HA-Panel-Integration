# Kanał beta

Nowe wersje pojawiają się najpierw jako **beta**. Dla każdego wyświetlacza wybierasz, czy dostaje bety; integracja ma własny przełącznik.

![Beta i stabilna](../images/wiki/beta-flow.pl.svg)

## Konfiguracja

1. **Aplikacja:** pasek boczny **HA Panel** › wyświetlacz › **System › Aktualizacje** › **Kanał aktualizacji** = *Beta*.
2. **Integracja:** Marketplace/HACS › *HA Panel* › ⋮ › Pobierz ponownie › **Pokaż wersje beta**.
3. Nowe wersje pojawiają się jako aktualizacje w Home Assistant (`update.<display>_app`, `update.ha_panel`). Instaluj je tam.

> [!TIP]
> Ustaw jeden wyświetlacz na *Beta*, a pozostałe zostaw na *Stabilny*. Nowe wyświetlacze dostają kanał, którego używa większość Twoich wyświetlaczy.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| wyświetlacz jest na *Stabilny* | dostaje tylko wersje stabilne |
| wyświetlacz jest na *Beta* | dostaje też wersje przedpremierowe (np. `3.0b6`) |
| wersja stabilna jest nowsza niż beta | wyświetlacz beta dostaje wersję stabilną |
| chcesz wrócić | zainstaluj wersję stabilną z encji aktualizacji lub przełącz na *Stabilny* i poczekaj na następną |

## Szczegóły

<details>
<summary>Skąd pochodzą bety</summary>

- Źródło `https://github.com/chochb/HA-Panel/releases/latest/download`: bety są znajdowane same (najnowsze wydanie przedpremierowe na GitHub).
- Inne źródło: ustaw **Źródło wersji beta** w Integracja › Konfiguruj › Źródło aktualizacji aplikacji
  (bazowy URL z `hapanel.json` i `hapanel.apk`). Puste = bez bet.
- Kanał może być też encją urządzenia (`select.<display>_update_channel`).

</details>

<details>
<summary>Kolejność wersji i wydawanie (opiekun)</summary>

Kolejność: `2.53` < `3.0b1` < `3.0b2` < `3.0`. Bety integracji wyglądają jak `3.0.0b1`.

1. Zbuduj i otaguj betę: integracja `v3.0.0b1` (manifest), aplikacja `v3.0b1` (`versionName`, `versionCode` +1).
   Wersje kończące się na `aN`, `bN` lub `rcN` są przedpremierowe.
2. Zainstaluj na wyświetlaczach z kanałem *Beta*, przetestuj.
3. OK → otaguj wersję stabilną. Wszyscy ją dostają. `versionCode` aplikacji rośnie z każdą kompilacją, łącznie z betami.

</details>
