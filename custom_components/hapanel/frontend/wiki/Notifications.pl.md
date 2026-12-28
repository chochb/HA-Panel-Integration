# Powiadomienia, aktywności na żywo i plakietki na żywo

Wysyłaj wiadomości, paski postępu, odliczania i karty na wyświetlacz, jak do aplikacji Companion Home Assistant.

![Aktywność na żywo zsuwa się i zostaje jako pulsująca plakietka w rzędzie plakietek widoku](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

**Na tej stronie:** [Szybki start](#quick-start) · [Blueprint](#blueprint) · [Dotknięcie i przytrzymanie](#tap-and-hold) ·
[Aktywności na żywo](#live-activities) · [Plakietki na żywo](#live-badges) · [Karty](#cards) · [Wszystkie pola](#all-fields) ·
[Na wyświetlaczu](#on-the-display) · [Ustawienia](#settings)

<a id="quick-start"></a>
## Szybki start

1. Każdy wyświetlacz ma akcję `notify.hapanel_<display>` (format Companion App). Dla kilku wyświetlaczy lub obszarów użyj `hapanel.notify`.
2. Wyślij pierwszą wiadomość:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Drzwi wejściowe
     message: Ktoś zadzwonił
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Ponowne wysłanie z tym samym `tag` aktualizuje ją; `message: clear_notification` (z `tag`) ją usuwa.
4. Bez YAML: utwórz skrypt z [blueprintu](#blueprint).

> [!TIP]
> Automatyzacje dla `notify.mobile_app_*` działają z niewielkimi zmianami lub bez nich.

### Typowe przypadki

| Gdy … | wtedy … |
|---|---|
| pralka pracuje | aktywność na żywo z `progress` z jej czujnika, `badge_text: auto` pokazuje pozostały czas w plakietce |
| ktoś dzwoni | `popup: true` + `card` (kamera) od razu otwiera pop-up |
| dotknięcie ma pokazać termostat zamiast Więcej informacji | `entity_id: climate.salon` + `card: thermostat` |
| aktywność nie ma zasłaniać pulpitu | `badge: true`: pojawia się jako plakietka na żywo |
| jest gotowe | `end_when` kończy ją samo, albo `message: clear_notification` z tym samym `tag` |
| nikogo nie ma w pokoju | aktywności czekają niewidoczne ([Obecność](Presence.md)) |
| potrzebujesz spokoju | przytrzymaj powiadomienie › wycisz (to, wszystkie lub na chwilę) |

<a id="blueprint"></a>
## Blueprint: powiadomienia bez YAML

Integracja sama instaluje blueprint skryptu **HA Panel – Mitteilung, Live-Aktivität oder Karte**
(*Ustawienia › Automatyzacje i sceny › Blueprinty*). Utwórz z niego skrypt: uruchomienie wysyła, ponowne aktualizuje,
z włączonym *Beenden* powiadomienie znika. Pola tekstowe przyjmują szablony, np. `{{ states('sensor.pralka_pozostalo') }}`.

1. Otwórz blueprinty: [Otwórz w Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Wybierz blueprint i stuknij **Utwórz skrypt**.

| Sekcja | Pola | Staje się |
|---|---|---|
| Ziel (cel) | wyświetlacze lub obszary, *Kennung* | cel, `tag` |
| Inhalt (treść) | tytuł, tekst, ikona, kolor, ważność, zostaje, znika po, obraz, dźwięk | `title`, `message`, `notification_icon`, `color`, `importance`, `sticky`, `timeout`, `image`, `sound` |
| Live-Aktivität | jako aktywność na żywo, postęp z encji, odliczanie do, wyświetlanie (pasek/plakietka), kończy się sama przy stanie, tekst w plakietce | `live_update`, `progress`, `chronometer`/`when`, `badge`, `end_when`, `badge_text` |
| Tippen und Halten (dotknięcie i przytrzymanie) | encja, typ karty, karta, rozmiar, pokaż kartę od razu, akcja dotknięcia, akcja przytrzymania | `entity_id`, `card`, `card_size`, `popup`, `tap_action`, `hold_action` |

Sekcja *Tasten und Hervorhebung* (przyciski i wyróżnienie) dodaje przyciski minutnika dla nazwy minutnika, własne `actions`, świecącą krawędź i powtarzany dźwięk.

> [!TIP]
> Brak blueprintu (np. usunięty)? Uruchom ponownie Home Assistant lub [zaimportuj go tutaj](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

**Dzwonek i pytanie:** dołączone są dwa blueprinty automatyzacji (to samo miejsce, *Utwórz automatyzację*):
**HA Panel – Türklingel auf den Displays** budzi wyświetlacze i pokazuje kamerę przy drzwiach z *Öffnen* (uruchamia
twój skrypt) i *Fertig*; **HA Panel – Frage an die Displays** zadaje pytanie z maksymalnie trzema odpowiedziami, każda
uruchamia własny skrypt. Pierwsza odpowiedź na dowolnym wyświetlaczu zamyka je wszędzie.

<a id="tap-and-hold"></a>
## Co otwiera dotknięcie i przytrzymanie

Jedna zasada dla banerów, aktywności i plakietek na żywo: **najpierw `tap_action` / `hold_action`, potem `card`, potem
`entity_id`** (Więcej informacji).

| Gdzie | Dotknięcie | Przytrzymanie |
|---|---|---|
| Baner | `tap_action`, inaczej `card`, inaczej widok z `entity_id` | `hold_action`, inaczej menu wyciszania |
| Aktywność na żywo (duża) | `tap_action`, inaczej `card`, inaczej Więcej informacji o `entity_id` | `hold_action`, inaczej menu wyciszania |
| Plakietka (*Dotknięcie plakietki: aktywność*, domyślnie) | rozwija aktywność | `card`, inaczej Więcej informacji o `entity_id` |
| Plakietka (*Dotknięcie plakietki: encja*) | `card`, inaczej Więcej informacji o `entity_id` | rozwija aktywność |
| Plakietka w wygaszaczu | jak plakietka; *Dotknięcie w wygaszaczu* decyduje, czy wygaszacz zostaje | – |

Karta bez `entity_id` też działa (aplikacja 3.4.5+); wcześniej przytrzymanie plakietki otwierało tylko Więcej informacji.
Odtwarzacze i encje pogody: zob. *Dotknięcie odtwarzania/pogody* w [Plakietki na żywo](#live-badges).

<a id="live-activities"></a>
## Aktywności na żywo

```yaml
action: notify.hapanel_kitchen
data:
  title: Pralka
  message: jeszcze 40 min
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
    end_when: {entity_id: sensor.washer_state, state: [off, idle]}
```

- **Postęp:** `progress` / `progress_max`. **Odliczanie:** `chronometer: true` + `when` (znacznik czasu lub sekundy z `when_relative: true`).
- **Aktualizacja:** wyślij ponownie z tym samym `tag`. **Zakończenie:** `end_when` kończy ją samo, gdy encja osiągnie jeden
  ze stanów lub przestanie istnieć – także po restarcie Home Assistant (integracja 3.1.4+); inaczej
  `message: clear_notification`. Bez `timeout` i `end_when` aktywność kończy się 8 godzin po ostatniej aktualizacji.
- **Pasek czy plakietka:** `badge: true` od razu pokazuje ją jako plakietkę (bez paska), `badge: false` zawsze jako pasek;
  pominięte = ustawienie wyświetlacza *Pokaż aktywność na żywo*.
- Do wszystkich wyświetlaczy: `hapanel.notify` ze wszystkimi wyświetlaczami lub obszarami; każdy wyświetlacz sam decyduje,
  jak ją pokazać (tryb plakietki, wygaszacz, [obecność](Presence.md)).

<a id="voice-timers"></a>

### Minutniki głosowe i minutniki z automatyzacji

- **Minutniki głosowe** (*„Ustaw minutnik pizza na 5 minut”*, od aplikacji 3.4.6) pojawiają się same jako aktywność na żywo na wyświetlaczu, do którego mówiłeś – bez automatyzacji. Pauza, dodanie czasu i anulowanie docierają bezpośrednio. Stosują te same ustawienia (pasek lub odznaka, wygaszacz, obecność).
- **Gdy minutnik głosowy się skończy**, integracja wysyła powiadomienie na żywo na wyświetlacz, na którym go ustawiono – tylko informacja, bez przycisków: zakończony minutnik jest zakończony (przedłuża się go, póki działa). Dotknięcie lub przesunięcie je potwierdza; znika wtedy na wszystkich wyświetlaczach, a `mobile_app_notification_cleared` przychodzi raz z `tag: timer_<ostatnie 8 znaków ID>` – np. aby zatrzymać skrypt dzwoniący na HomePodach lub telewizorze. Ustawienia: *Minutniki i aktywności na żywo › Minutnik › Powiadomienie po zakończeniu minutnika* (wł.), *Dźwięk końca minutnika*, *Dzwonienie* i *Świecąca krawędź po zakończeniu* (wył.). Jeśli Twoja automatyzacja też zgłasza zakończone minutniki, pomiń w niej wyświetlacz minutnika, inaczej pojawi się dwa razy.
- **Zmiana działającego minutnika głosowego** (od aplikacji 3.4.6, integracji 3.2.7): dotknij jego aktywności na żywo (pasek, rozwinięta plakietka lub wygaszacz), aby zobaczyć *+5 min*, *Pozostały czas …* (suwak, ustawia pozostały czas), *Wstrzymaj*/*Wznów* i *Zatrzymaj*. Te przyciski zmieniają sam minutnik; zdarzenie `mobile_app_notification_action` przychodzi jak zwykle z `tag: voice_timer:<id>`. *Wstrzymaj*/*Wznów* od aplikacji 3.4.7, integracji 3.2.8 (także dla minutników odzwierciedlonych z innych wyświetlaczy).
- **Dźwięk końca minutnika:** *Minutniki i aktywności na żywo › Minutnik › Dźwięk końca minutnika* – *Wył.*, *Dźwięk systemowy*, *Alarm* lub jeden z dźwięków słowa aktywującego – trzy razy lub do potwierdzenia. Przez ikonę oka także jako encja wyboru urządzenia, np. aby wyłączyć go automatyzacją, gdy nikogo nie ma. Minutniki dzwonią także przy wyciszonych powiadomieniach (*Do not disturb*, *Sleep*); aby je wyciszyć w trybie, ustaw w nim dźwięk na *Wył.* (integracja 3.2.8, aplikacja 3.4.7, zobacz [Tryby](Modes.pl.md)).
- **Pomocnicy minutnika** (`timer.*`) uruchamiani przez automatyzacje lub skrypty nie pojawiają się sami. Dla nich wyślij aktywność na żywo z własnym `tag` (odliczanie z `chronometer: true` + `when`), do jednego lub kilku wyświetlaczy.
- Nie wysyłaj dodatkowo aktywności na żywo dla minutnika głosowego – pojawiłby się dwa razy.
- Minutnik głosowy ustawiony na innym satelicie (np. głośniku w innym pokoju) nie pojawia się na panelu.

<a id="timers"></a>

### Minutniki bez głosu, na innych wyświetlaczach i z automatyzacji

Integracja 3.2.7+, aplikacja 3.4.6+. Wszystkie ustawienia minutników są w obszarze *Minutniki i aktywności na żywo*, karta *Minutnik* (wcześniej: *Głos › Wyświetlanie*).

- **Jedna lista minutników na wyświetlacz (integracja 3.2.8b3+, aplikacja 3.4.7b5+, Home Assistant 2026.12+):** każdy wyświetlacz ma listę minutników (`timer_list.<wyświetlacz>_minutniki`; w trybie ESPHome listę urządzenia ESPHome). To centralne miejsce dla wszystkich minutników: głos, automatyzacje i skrypty (`timer_list.create_timer` z listą wyświetlacza lub `hapanel.start_timer`), gest, przycisk i strona ustawień tworzą tam swoje minutniki, a HA Panel pokazuje je zgodnie z ustawieniami tej karty. Minutniki z wyświetlacza pojawiają się więc też w kartach minutników i na telefonie. Jak minutniki ESPHome są w pamięci Home Assistant (znikają po restarcie). Tylko bez listy lub bez połączenia aplikacja uruchamia minutnik lokalny.
- **Dotknięcie minutnika** (na wyświetlacz): *Pokaż przyciski* (domyślnie: *+5 min*, *Pozostały czas …*, *Wstrzymaj*/*Wznów*, *Stop*), *Karta jako okno* (`timer-list`, `custom:m3-timer-card` lub inna karta pulpitu z listą minutników – ustawienia z pierwszej karty tego typu), *Otwórz stronę* lub *Więcej informacji* (lista minutników).
- **Uruchamianie bez głosu:** funkcja gestu lub przycisku *Uruchom minutnik* (*Gesty i przyciski*) albo *Uruchom minutnik* na stronie ustawień wyświetlacza. Suwak wybiera czas.
- **Lokalne minutniki działają w aplikacji:** także bez połączenia z Home Assistant, przetrwają restart aplikacji i wyglądają dokładnie jak minutniki głosowe – aktywność na żywo z *+5 min*, *Pozostały czas …*, *Wstrzymaj*/*Wznów* i *Stop*. Powiadomienie o końcu działa wg ustawień minutnika wyświetlacza (powiadomienie, dźwięk, dzwonienie, świecąca krawędź).
- **Pokazuj minutniki innych wyświetlaczy:** z tą opcją wyświetlacz pokazuje też minutniki działające na innych wyświetlaczach – ta sama aktywność na żywo, te same przyciski, pod spodem nazwa wyświetlacza. Przyciski zmieniają minutnik tam, gdzie działa. Na koniec każdy wyświetlacz pokazuje powiadomienie wg własnych ustawień; potwierdzenie na jednym usuwa je wszędzie.
- **Z automatyzacji i skryptów:** akcja `hapanel.start_timer` (*Uruchom minutnik*) z wyświetlaczami lub obszarami, `duration` i opcjonalnie `name` uruchamia ten sam lokalny minutnik. Od integracji 3.2.8b3 trafia na listę minutników wyświetlacza (patrz wyżej).
- **Zdarzenie `hapanel_timer_finished`:** pojawia się, gdy minutnik wyświetlacza się kończy (lokalny lub głosowy), z `device_id`, `display`, `timer_name`, `duration` (s), `source` (`local` lub `voice`), `timer_id` i `tag` (tag powiadomienia o końcu, dla `clear_notification`).
- **Blueprint *HA Panel – Timer*:** obie części są opcjonalne. *Uruchom minutnik*: dowolny wyzwalacz (przycisk, pilot Zigbee, godzina) uruchamia minutnik na wybranych wyświetlaczach. *Minutnik zakończony*: własne akcje (np. dźwięk na głośnikach), opcjonalnie tylko dla wybranych wyświetlaczy lub rodzajów minutników, potem usunięcie powiadomienia o końcu po kilku sekundach.

<!-- help:live-badges -->
<a id="live-badges"></a>

## Plakietki na żywo

![Plakietki na żywo](../images/wiki/help/badges.pl.svg)

Aktywności na żywo, takie jak pranie czy odtwarzanie, pojawiają się jako świecące paski przy krawędzi. Po przesunięciu zwijają się do plakietek w wierszu plakietek widoku.

Rozmieszczenie określa, gdzie plakietki na żywo pojawiają się wśród istniejących plakietek: przed, pośrodku lub za. Wybierz wszystkie widoki lub wybrane widoki. Po włączeniu w widokach bez wiersza plakietek tworzony jest wiersz, ukrywany, gdy nie ma aktywności na żywo.

<!-- /help:live-badges -->

- **Przesunięcie w górę, w prawo lub całkiem w lewo** zmienia aktywność w plakietkę (pół w lewo nadal pokazuje
  *wycisz* i *usuń*). Jeśli widok nie ma plakietek, pojawia się rząd tylko dla plakietek na żywo.
- Obramowanie łagodnie pulsuje w kolorze `color` powiadomienia. Aktualizacje z tym samym `tag` zmieniają plakietkę;
  `clear_notification` ją usuwa.
- **Tekst w plakietce** (`badge_text`, aplikacja 3.4.5+):

  | `badge_text` | Plakietka pokazuje | Przykład |
  |---|---|---|
  | nieustawione | ikonę, tytuł i postęp | ikona, „Pralka · 60 %” |
  | `auto` | tylko wartość: pozostały czas, inaczej postęp, inaczej tylko ikonę | ikona, „42 min” / „1:05 h” / „60 %” |
  | `""` (puste) | tylko ikonę | ikona |
  | dowolny tekst | ten tekst | ikona, „180 °C” |

- **Odtwarzanie i pogoda:** jeśli `entity_id` to odtwarzacz lub encja pogody, o tym, co otwiera dotknięcie, decydują
  `card` (z `popup`) lub `clickAction`; bez nich Więcej informacji. *Dotknięcie odtwarzania* i *Dotknięcie pogody*
  (*Wygaszacz* › *Odtwarzanie* / *Pogoda*: karta jako pop-up, strona lub Więcej informacji) działają tylko w wygaszaczu.

Dla każdego wyświetlacza w Home Assistant (pasek boczny *HA Panel* › wyświetlacz › **Plakietki na żywo**):

| Ustawienie | Opcje |
|---|---|
| Pokaż aktywność na żywo | **jako pasek** (domyślnie: duża u góry, przesunięcie robi z niej plakietkę) / **jako plakietka** (od razu, znika po zakończeniu) |
| W wygaszaczu | wł. (domyślnie) / wył. – trwające aktywności pojawiają się jako plakietki u góry wygaszacza |
| Dotknięcie w wygaszaczu | **wygaszacz zostaje** (szczegóły nad nim) / **zamknij wygaszacz** (potem szczegóły na pulpicie) |
| Jeden wiersz (wygaszacz) | wył. (domyślnie) / wł. – wszystkie plakietki w jednym wierszu; gdy z tekstem się nie mieszczą, tylko ikony (aplikacja 3.4.5+) |
| Ikona trybu | ikona aktywnego trybu (np. Nie przeszkadzać) po lewej w rzędzie plakietek wygaszacza |
| Rząd plakietek | widoki, rząd na widokach bez plakietek, pozycja (lewo / środek / prawo) |
| Dotknięcie plakietki | **aktywność** (domyślnie: dotknięcie rozwija, przytrzymanie otwiera kartę/encję) / **encja** (odwrotnie) |

W *Wygaszacz › Odtwarzanie › Widok „Teraz odtwarzane”* wybierasz, gdzie stoją plakietki, gdy gra muzyka:
**górna krawędź** (domyślnie), **dolna krawędź** lub **pod zegarem i pogodą**; zegar, pogoda i okładka robią miejsce (aplikacja 3.4.5+).
Dzięki [obecności](Presence.md) wyświetlacz może ukrywać aktywności i plakietki, gdy nikogo nie ma.

<a id="cards"></a>
## Karty w powiadomieniach

`card` przyjmuje kartę jak w pulpicie, listę kart (jako stos) lub – aplikacja 3.4.5+ – **tylko typ karty**.
Karta bez `entity` dostaje `entity_id` powiadomienia; tak encja otwiera się jako karta termostatu zamiast
Więcej informacji:

```yaml
data:
  tag: heating
  entity_id: climate.living_room
  card: thermostat          # lub custom:mushroom-climate-card, tile, …
```

Pełna karta z kamerą, która otwiera się od razu:

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Drzwi wejściowe
  message: Ktoś jest przy drzwiach
  data:
    tag: door
    importance: high
    popup: true             # otwiera się po nadejściu; z timeout zamyka się razem z powiadomieniem
    card_size: wide         # normal (domyślnie), wide, fullscreen
    card:
      type: picture-entity
      entity: camera.front_door
```

<a id="all-fields"></a>
<details>
<summary>Wszystkie pola <code>data</code></summary>

| Pole | Działanie |
|---|---|
| `tag` | zastępuje powiadomienie z tym samym tagiem; potrzebne do `clear_notification` i aktualizacji |
| `notification_icon`, `color` | ikona i kolor banera |
| `image` | obraz w banerze (ścieżka HA lub URL) |
| `actions` | przyciski (`action`, `title`, `uri`); naciśnięcie wywołuje `mobile_app_notification_action` jak Companion App |
| `actions` → `behavior: duration` | przycisk najpierw otwiera małą kartę z suwakiem czasu; zdarzenie zawiera wtedy też `duration` (sekundy) (aplikacja 3.4.6+) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | przyciski minutnika: nowy minutnik o nazwie `timer_name` na `timer_list` wyświetlacza (czas z `duration` przycisku lub z suwaka) / tylko potwierdzenie; powiadomienie znika na wszystkich wyświetlaczach z tym samym `tag`, zdarzenie przychodzi jak zwykle. Opcjonalnie `timer_entity` wybiera `timer_list` (integracja 3.2.7+) |
| `actions_visible` | `true` pokazuje przyciski od razu zamiast po przytrzymaniu |
| `edge_glow` | `true` lub kolor: krawędź ekranu pulsuje, dopóki powiadomienie jest otwarte (nie zwinięte) |
| `sound_repeat` | dźwięk _n_ razy (co 3 s), dopóki powiadomienie jest otwarte |
| `sticky`, `timeout` | zostaje do przesunięcia / znika po _n_ sekundach |
| `importance` / `priority` | `high` dzwoni także przy dźwięku ustawionym na *tylko ważne* |
| `sound` | `true` / `false` dla powiadomienia |
| `sound` | także nazwa: `alarm` (budzik, ok. 3 s) lub `blip` / `chime` / `computer` / `robot` / `click` (dźwięki słowa aktywującego; od aplikacji 3.4.6) |
| `live_update`, `progress`, `progress_max` | aktywność na żywo z paskiem postępu |
| `chronometer`, `when`, `when_relative` | aktywność na żywo z odliczaniem |
| `badge` | `true` = od razu jako plakietka, `false` = zawsze jako pasek; pominięte = ustawienie wyświetlacza |
| `badge_text` | tekst w plakietce: `auto` = tylko wartość (pozostały czas, inaczej %), `""` = tylko ikona, inaczej ten tekst; pominięte = tytuł i postęp (aplikacja 3.4.5+) |
| `end_when` | `{entity_id: sensor.pralka, state: [off, idle]}` kończy aktywność przy jednym z tych stanów lub gdy encji brak, także po restarcie (integracja 3.1.4+) |
| `tap_action`, `hold_action` | jak w pulpicie: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; lub `clickAction` / `longClickAction` jako tekst (ścieżka, `entityId:<id>`, `#pop-up`) |
| `entity_id` (lub `clickAction: entityId:<id>`) | encja dla dotknięcia/przytrzymania: Więcej informacji lub wstawiona do `card` |
| `card` | karta, lista kart lub tylko typ karty (aplikacja 3.4.5+); zob. [Karty](#cards) |
| `card_size` | rozmiar pop-upu: `normal` (domyślnie), `wide`, `fullscreen` |
| `popup` | `true` otwiera pop-up karty od razu po nadejściu powiadomienia – z `timeout` zamyka się razem z nim (aplikacja 3.3.2b2+) |

Specjalne wiadomości: `clear_notification` (z `data.tag`), `command_screen_on`, `command_screen_off`.
Przesunięcie powiadomienia wywołuje `mobile_app_notification_cleared`.
Gdy wyświetlacz jest offline, HA przechowuje powiadomienia i dostarcza je po ponownym połączeniu.

`hapanel.notify` przyjmuje wyświetlacze (`device_id`) lub obszary (`area_id`) oraz te same `message`, `title` i `data`
co `notify.hapanel_*`.

</details>

<a id="on-the-display"></a>
<details>
<summary>Na wyświetlaczu: stos, przesuwanie, wyciszanie</summary>

- Banery pojawiają się u góry w Twoim motywie. Kilka otwartych **układa się w stos jak w iOS**; stuknij stos, aby go rozwinąć
  (liczba, *mniej*, *wyczyść wszystko*).
- Ukryte aktywności stają się plakietkami na żywo. Gdy są wyłączone, na górnej krawędzi zapala się **pasek świetlny**
  (puls, poświata, linia lub nic); stuknij go lub przesuń w dół, aby znów je zobaczyć.
- **Pół przesunięcia w lewo** daje *wycisz* i *usuń*. Zwykłe powiadomienia: całkiem w lewo
  usuwa, w górę/dół/prawo tylko ukrywa. Aktywności na żywo: w górę, w prawo lub całkiem w lewo
  zmniejsza je do plakietki.
- **Przytrzymaj** powiadomienie (bez `hold_action`), aby wyciszyć: to, wszystkie aktywne lub wszystkie na 15 min,
  1 h, 4 h lub do 7:00. Wyciszone = bez banera, bez dźwięku, bez budzenia.

</details>

<a id="settings"></a>
<details>
<summary>Ustawienia</summary>

Na wyświetlaczu: strona ustawień › **Powiadomienia** (pozycja góra/środek/dół, odstęp od krawędzi, kierunki
przesuwania, dźwięk wył./ważne/zawsze, przy nadejściu powiadomienia (nic/wygaszacz/panel, ważne
zawsze budzą), czas wyświetlania, styl paska świetlnego, dźwięk testowy, plakietki na żywo tak/nie, wszystkie
widoki lub widok startowy, pozycja).
W HA: przełącznik *Wycisz powiadomienia*, czujnik *Powiadomienia* (liczba otwartych powiadomień).

</details>
