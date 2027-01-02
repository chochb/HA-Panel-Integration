# Powiadomienia, minutniki i aktywności na żywo

Wysyłaj wiadomości, paski postępu, odliczania i karty na wyświetlacz, tak jak do aplikacji Home Assistant Companion. Minutniki z głosu, gestu lub automatyzacji pojawiają się tak samo.

![Aktywności na żywo na wyświetlaczu](../images/wiki/a/a-live.webp)

1. **Aktywność na żywo** z postępem, np. pralka; ten sam `tag` ją aktualizuje.
2. **Powiadomienie** z godziną; przesunięcie je odkłada.
3. **Świecąca krawędź** u góry, np. gdy kończy się minutnik.

![Aktywność na żywo zostaje przesunięta i działa dalej jako pulsująca plakietka](../images/wiki/live-badges.pl.svg)

<a id="quick-start"></a>

## Konfiguracja

![Obszar Aktywności na żywo i plakietki w HA Panel](../images/wiki/badges-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › obszar **Aktywności na żywo i plakietki**.
2. **Aktywności na żywo**: pasek lub plakietka, dotknięcie, tylko przy obecności.
3. **Plakietki na pulpicie**: na których widokach i gdzie w pasku.
4. **Powiadomienia z Home Assistant**: gotowe szablony dla powiadomienia, dzwonka i pytania, bez YAML ([blueprinty](#blueprint)).

Pierwszą wiadomość w YAML wysyła akcja `notify.hapanel_<wyświetlacz>` (kilka wyświetlaczy lub obszarów: `hapanel.notify`):

```yaml
action: notify.hapanel_kuchnia
data:
  title: Drzwi wejściowe
  message: Ktoś dzwoni
  data:
    tag: dzwonek
    notification_icon: mdi:doorbell
```

Ponowne wysłanie z tym samym `tag` = aktualizacja; `message: clear_notification` (z `tag`) usuwa. Minutniki mają własny obszar, zob. [Minutniki](#timers).

Automatyzacje dla `notify.mobile_app_*` działają z niewielkimi zmianami lub bez nich.

## Typowe przypadki

| Chcę … | Jak |
|---|---|
| pozostały czas pralki | aktywność na żywo z `progress`, `badge_text: auto` |
| od razu kamerę przy drzwiach, gdy ktoś dzwoni | `popup: true` + `card` (kamera) lub blueprint *Türklingel* |
| kartę termostatu po dotknięciu zamiast Więcej informacji | `entity_id: climate.salon` + `card: thermostat` |
| żeby aktywność nie zasłaniała dashboardu | `badge: true` (plakietka na żywo) |
| żeby kończyła się sama | `end_when` ze stanami końcowymi |
| minutnik kuchenny bez głosu | gest/przycisk *Uruchom minutnik* lub `hapanel.start_timer` |
| widok lub kamerę przy drzwiach po dzwonku | `hapanel.navigate` lub `hapanel.show_camera`, zob. [niżej](#navigate-camera) |
| chwilę spokoju | przytrzymaj powiadomienie › wycisz albo [tryb](Modes.md) |

## Szczegóły

<details><summary>Widok lub kamera z automatyzacji</summary>
<a id="navigate-camera"></a>

Dwie akcje (integracja 3.2.9, aplikacja 3.4.8) dla wyświetlaczy lub obszarów. Obie włączają ekran.

```yaml
# otwórz widok, po 2 minutach powrót tam, gdzie był wyświetlacz
action: hapanel.navigate
data:
  device_id: <wyświetlacz>
  path: /dashboard-home/bezpieczenstwo   # albo tylko "bezpieczenstwo" dla widoku dashboardu wyświetlacza
  return_after: "00:02:00"

# obraz kamery na żywo na pełnym ekranie nad bieżącym widokiem
action: hapanel.show_camera
data:
  area_id: korytarz
  entity_id: camera.dzwonek
  duration: "00:02:00"   # opcjonalnie, bez tego obraz zostaje do dotknięcia
  tag: drzwi              # opcjonalnie
```

`show_camera` zostawia dashboard pod spodem bez zmian. Dotknięcie obrazu go zamyka. Nowe wywołanie zastępuje obraz; `notify` z wiadomością `clear_notification` i tym samym `tag` go zamyka, np. gdy drzwi zostały otwarte. Obraz przychodzi przez HLS jak w kartach kamer, więc kilka sekund za obrazem na żywo.

</details>

<details><summary>Blueprinty: bez YAML</summary>
<a id="blueprint"></a>

Integracja sama instaluje te blueprinty (*Ustawienia › Automatyzacje i sceny › Blueprinty*, [otwórz](https://my.home-assistant.io/redirect/blueprints/)):

| Blueprint | Tworzy | Robi |
|---|---|---|
| **HA Panel – Mitteilung, Live-Aktivität oder Karte** | skrypt | wiadomość, aktywność na żywo lub karta; ponowne uruchomienie = aktualizacja, z *Beenden* = usunięcie |
| **HA Panel – Türklingel auf den Displays** | automatyzacja | budzi wyświetlacze, pokazuje kamerę przy drzwiach z *Öffnen* i *Fertig* |
| **HA Panel – Frage an die Displays** | automatyzacja | pytanie z maksymalnie trzema odpowiedziami, każda uruchamia skrypt |
| **HA Panel – Timer** | automatyzacja | uruchamia minutniki (przycisk, pilot, godzina) i/lub reaguje na zakończone |

W **HA Panel** każdy szablon jest też tam, gdzie jest potrzebny: obszar **Aktywności na żywo i plakietki**, karta **Powiadomienia z Home Assistant** (powiadomienie, dzwonek, pytanie), oraz obszar **Minutnik**, karta *Uruchamianie minutników* (wiersz *Z automatyzacji*). Wiersz pokazuje, czy jest już używany; *Otwórz* prowadzi do blueprintów w Home Assistant, *Pokaż* wyświetla automatyzacje lub skrypty, które już go używają.

Pola tekstowe przyjmują szablony, np. `{{ states('sensor.pralka_pozostalo') }}`. Brak blueprintu? Uruchom ponownie Home Assistant lub go [zaimportuj](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

</details>

<details><summary>Aktywności na żywo</summary>
<a id="live-activities"></a>

```yaml
action: notify.hapanel_kuchnia
data:
  title: Pralka
  message: jeszcze 40 min
  data:
    tag: pralka
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.pralka
    end_when: {entity_id: sensor.pralka_stan, state: [off, idle]}
```

| Pole | Efekt |
|---|---|
| `progress` / `progress_max` | pasek postępu |
| `chronometer: true` + `when` | odliczanie (znacznik czasu lub sekundy z `when_relative: true`) |
| `end_when` | kończy się sama przy jednym ze stanów lub gdy encja znika, także po restarcie |
| `badge` | `true` = od razu plakietka na żywo, `false` = zawsze pasek, pominięte = ustawienie wyświetlacza |
| `badge_text` | `auto` = tylko wartość (pozostały czas, inaczej %), `""` = tylko ikona, inaczej tekst |

Bez `timeout` i `end_when` aktywność na żywo kończy się 8 godzin po ostatniej aktualizacji. Wysłana na kilka wyświetlaczy, każdy sam decyduje o wyglądzie (plakietka, wygaszacz, [obecność](Presence.md)).

</details>

<details><summary>Minutniki</summary>
<a id="voice-timers"></a>
<a id="timers"></a>

Każdy wyświetlacz ma listę minutników (`timer_list.<wyświetlacz>_timers`, Home Assistant 2026.12+). Trafiają tam wszystkie minutniki: głos (*„Ustaw minutnik na pizzę na 5 minut”*), gest lub przycisk *Uruchom minutnik*, strona ustawień wyświetlacza, `timer_list.create_timer` i `hapanel.start_timer`. Pojawiają się też w kartach minutników i na telefonach. Bez listy lub połączenia aplikacja uruchamia lokalny minutnik.

![Obszar Minutnik w HA Panel](../images/wiki/timer-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › obszar **Minutnik**.
2. **Uruchamianie minutników**: głosem, gestem, przyciskiem lub z automatyzacji.
3. **Które minutniki**: minutniki innych wyświetlaczy i usług, jak się pojawiają, dotknięcie minutnika.
4. **Na koniec**: komunikat i świecąca krawędź, dzwonek, czas i głośność, dzwonić tylko przy obecności.

Ustawienia w szczegółach:

| Ustawienie | Efekt |
|---|---|
| Dotknięcie minutnika | *Pokaż przyciski* (+5 min, pozostały czas, wstrzymaj/wznów, stop), *Karta jako okno*, *Otwórz stronę* lub *Więcej informacji* |
| Minutniki innych wyświetlaczy | ta sama aktywność na żywo z nazwą wyświetlacza; przyciski działają tam, gdzie biegnie minutnik |
| Minutniki innych usług | minutniki spoza HA Panel, np. pomocniki minutnika, minutniki Google Home lub Alexa, koniec programu urządzeń; zobacz [niżej](#timers-of-other-services) |
| Komunikat na wyświetlaczu | komunikat końca na wyświetlaczu; potwierdzenie usuwa go wszędzie; Świecąca krawędź: krawędź ekranu pulsuje |
| Dzwoni na | *Nigdzie* (tylko komunikat, np. gdy dźwiękiem zajmuje się automatyzacja), *Wyświetlacz*, *Głośnik* (wyświetlacz milczy; gdy głośnik jest niedostępny, dzwoni wyświetlacz) lub *Oba*. Przy *Głośnik* i *Oba* poniżej **głośnik** (propozycja z wygaszacza muzyki). Można ustawić dla każdego [trybu](Modes.md) (np. *Sen*: *Nigdzie*); domyślnie minutniki dzwonią w każdym trybie |
| Dzwonek | jeden dźwięk dla wyświetlacza i głośnika: dźwięk systemowy, budzik, dźwięki asystenta głosowego, dzwonki **Oxygen … Argon** (Android) i **Voice PE** lub **własny plik** (`/local/…`, `/media/…`). Dzwonki brzmią wszędzie tak samo; przy pozostałych głośnik gra gong. *Odsłuchaj* go odtwarza |
| Czas dzwonienia | krótko (3×), 30 s, 1, 2 lub 5 min albo do potwierdzenia (maks. 10 min); wyświetlacz i głośnik |
| Zapowiedzi | *Nazwa*: głośnik dzwoni i dodatkowo mówi „Minutnik … się skończył”; dzwonienie cichnie podczas komunikatu. Bez gongu Music Assistant przed dzwonieniem · *Nazwa + pokój*: dla minutników innych wyświetlaczy: głośnik tego wyświetlacza mówi też, gdzie działał minutnik („Minutnik Pizza w pomieszczeniu Kuchnia zakończył odliczanie”); pomieszczenie = obszar wyświetlacza, w przeciwnym razie jego nazwa |
| Dzwoń tylko, gdy ktoś jest | *Obce*: dla minutników innych wyświetlaczy: dzwoni tutaj (i na głośniku tego wyświetlacza) tylko, gdy obecność wyświetlacza kogoś widzi; w przeciwnym razie komunikat przychodzi bez dźwięku i zaczyna dzwonić, gdy ktoś wejdzie, póki jeszcze dzwoni. Bez obecności: zgodnie z ustawieniem. Wyświetlacz, na którym działał minutnik, dzwoni zawsze · *Wszystkie*: dla minutników uruchomionych na tym wyświetlaczu: jeśli czujnik obecności nikogo tu nie wykrywa, wyświetlacz i głośnik milczą – ale tylko gdy co najmniej jeden inny wyświetlacz dzwoni, bo ktoś tam jest; w przeciwnym razie dzwoni tu jak zwykle (rezerwa). Jeśli ktoś wejdzie, gdy jeszcze dzwoni, dzwoni też tu. Minutniki uruchomione przez aplikację bez Home Assistant zawsze dzwonią tutaj. Domyślnie wyłączone |
| Głośność dzwonka | głośność głośnika podczas dzwonienia (20–100 %). Potem HA Panel przywraca poprzednią głośność, także po zatrzymaniu na wyświetlaczu, głosem lub przez Siri; muzyka gra dalej z poprzednią głośnością. Domyślnie: jak odtwarzacz |

**Zatrzymanie dzwonienia:** dotknij lub przesuń komunikat końca na dowolnym wyświetlaczu, podczas dzwonienia powiedz słowo aktywujące lub **„Stop”** (bez słowa aktywującego, jak w Voice PE) albo zatrzymaj głośnik – np. *„Hej Siri, stop”* na HomePodzie. Wtedy na wszystkich wyświetlaczach i głośnikach jest cisza.

Dla automatyzacji: zdarzenia `hapanel_timer_finished` (`device_id`, `display`, `timer_name`, `duration`, `source`, `timer_id`, `tag`), `hapanel_timer_acknowledged` (`tag`, `device_id`, `display`, `source`: `display`, `voice` lub `speaker`), akcja `hapanel.start_timer` (wyświetlacze lub obszary, `duration`, `name`). Nie wysyłaj dodatkowej aktywności na żywo dla minutnika głosowego, pojawiłby się podwójnie. Pomocniki minutnika (`timer.*`) i minutniki innych usług: zobacz niżej.

<a id="timers-of-other-services"></a>

### Minutniki innych usług

W **Minutniki innych usług** wybierasz encje minutników dla każdego wyświetlacza (pomocniki minutnika, listy minutników, czujniki z listą minutników). Ich minutniki wyglądają i działają jak własne minutniki HA Panel (aktywność na żywo, plakietka, komunikat końca, dzwonienie według ustawień tego wyświetlacza, *Dzwoń tylko przy obecności*, *Ogłoś pomieszczenie*). HA Panel sam rozpoznaje rodzaj encji:

| Encja | Przykłady | Przyciski |
|---|---|---|
| Pomocnik `timer.*` | pomocniki, automatyzacje | pauza/wznów, +5 min, pozostały czas, stop |
| Lista `timer_list.*` | Voice PE, satelity ESPHome, inne integracje (HA 2026.12+) | to, co obsługuje lista |
| Lista w atrybucie | Google Home `sensor.<pokoj>_timers` (`timers`), Alexa Media `sensor.<echo>_next_timer` (`sorted_active`), HOMEii (`timers`) | brak; Google: stop |
| Czas zakończenia lub pozostały | czujniki znacznika czasu (koniec programu zmywarki, piekarnika), czujniki czasu trwania, encje z `end_time`, `finishes_at`, `start_time` + `duration`, `remaining` | brak; opcjonalnie własna akcja stop. Tylko przez *Szukaj timerów urządzeń* |

**Szukaj timerów urządzeń** zbiera te encje z twoich pulpitów, razem z ustawieniami [timer-bar-card](https://github.com/rianadon/timer-bar-card) (`active_state`, `pause_state`, `start_time`, `end_time`, `duration`, `remain_time`). Minutnik jest zakończony, gdy znika o swoim czasie zakończenia lub usługa zgłasza dzwonienie; jeśli zniknie wcześniej, został anulowany. Listy minutników wyświetlaczy HA Panel nie są tu oferowane, przychodzą przez *Pokaż minutniki innych wyświetlaczy*.

</details>

<!-- help:live-badges -->
<details><summary>Plakietki na żywo</summary>
<a id="live-badges"></a>

![Plakietki na żywo](../images/wiki/help/badges.pl.svg)

![Aktywność na żywo jako plakietka](../images/wiki/a/a-live-badges.webp)

1. **Jako plakietka**: ta sama aktywność jest w pasku plakietek (procent lub pozostały czas).
2. **Plakietki pulpitu** zostają obok; *Plakietki na pulpicie* ustala, gdzie wpisują się plakietki na żywo.

Aktywności na żywo, takie jak pranie czy odtwarzanie, pojawiają się jako świecące paski przy krawędzi. Po przesunięciu zwijają się do plakietek w pasku odznak widoku.

*Rozmieszczenie* określa, gdzie plakietki na żywo stoją wśród istniejących: przed, pośrodku lub po. Wszystkie widoki lub wybrane. Na widokach bez plakietek powstaje pasek, który znika bez aktywności na żywo.

| Ustawienie | Możliwości |
|---|---|
| Pokaż jako | **Jako pasek** (duży u góry, przesunięcie robi z niego plakietkę) lub **Jako odznaka** |
| Pokazuj tylko, gdy ktoś jest | ukryj, dopóki nikogo nie ma w pokoju ([Obecność](Presence.md)) |
| W wygaszaczu | aktywności na żywo jako plakietki w wygaszaczu; *Ikona trybu* pokazuje aktywny tryb |
| Plakietki na pulpicie | widoki, pokaż pasek, rozmieszczenie |
| Dotknięcie plakietki | **Otwórz aktywność** (przytrzymanie otwiera kartę/encję) lub **Otwórz encję** (odwrotnie) |

</details>
<!-- /help:live-badges -->

<details><summary>Dotknięcie, przytrzymanie i karty</summary>
<a id="tap-and-hold"></a>
<a id="cards"></a>

Jedna zasada dla banerów, aktywności i plakietek na żywo: **najpierw `tap_action` / `hold_action`, potem `card`, potem `entity_id`** (Więcej informacji). Przytrzymanie banera bez `hold_action` otwiera menu wyciszenia.

`card` przyjmuje konfigurację karty, listę kart (jako stos) lub tylko typ karty; karta bez `entity` dostaje `entity_id` powiadomienia:

```yaml
data:
  tag: drzwi
  importance: high
  popup: true          # otwiera się po nadejściu; z timeout zamyka się z powiadomieniem
  card_size: wide      # normal, wide, fullscreen
  card:
    type: picture-entity
    entity: camera.drzwi_wejsciowe
```

</details>

<a id="all-fields"></a>
<details>
<summary>Wszystkie pola <code>data</code></summary>

| Pole | Efekt |
|---|---|
| `tag` | zastępuje powiadomienie z tym samym tagiem; potrzebny do `clear_notification` i aktualizacji na żywo |
| `notification_icon`, `color`, `image` | ikona, kolor, obraz (ścieżka HA lub URL) |
| `actions` | przyciski (`action`, `title`, `uri`); wywołują `mobile_app_notification_action` jak aplikacja Companion |
| `actions` → `behavior: duration` | przycisk najpierw otwiera suwak czasu; zdarzenie zawiera też `duration` (s) |
| `actions` → `HAPANEL_TIMER_ADD` / `HAPANEL_TIMER_DONE` | uruchom minutnik `timer_name` (czas z przycisku lub suwaka; `timer_entity` wybiera listę) / tylko potwierdź |
| `actions_visible` | `true` pokazuje przyciski od razu zamiast po przytrzymaniu |
| `edge_glow` | `true` lub kolor: krawędź ekranu pulsuje, dopóki powiadomienie jest otwarte |
| `sound` | `true` / `false` lub nazwa: `alarm`, `blip`, `chime`, `computer`, `robot`, `click` |
| `sound_repeat` | odtwórz dźwięk _n_ razy (co 3 s), dopóki otwarte |
| `sticky`, `timeout` | zostaje do przesunięcia / znika po _n_ sekundach |
| `importance` / `priority` | `high` dźwięczy nawet przy dźwięku *tylko ważne*, zawsze budzi do dashboardu |
| `live_update`, `progress`, `progress_max`, `chronometer`, `when`, `when_relative`, `badge`, `badge_text`, `end_when` | zob. [Aktywności na żywo](#live-activities) |
| `tap_action`, `hold_action` | jak w dashboardzie; albo `clickAction` / `longClickAction` jako tekst (ścieżka, `entityId:<id>`, `#pop-up`) |
| `entity_id` | encja dla dotknięcia/przytrzymania: Więcej informacji lub wstawiona do `card` |
| `card`, `card_size`, `popup` | zob. [Karty](#cards) |

Wiadomości specjalne: `clear_notification` (z `data.tag`), `command_screen_on`, `command_screen_off`. Przesunięcie wywołuje `mobile_app_notification_cleared`. Gdy wyświetlacz jest offline, powiadomienia czekają w HA. `hapanel.notify` przyjmuje wyświetlacze (`device_id`) lub obszary (`area_id`) i te same pola.

</details>

<a id="on-the-display"></a>
<details>
<summary>Na wyświetlaczu: stos, przesuwanie, wyciszanie</summary>

- Kilka otwartych banerów **układa się w stos jak w iOS**; dotknięcie stosu go rozwija.
- **Przesunięcie do połowy w lewo** pokazuje *wycisz* i *usuń*. Aktywności na żywo: w górę, w prawo lub całkiem w lewo zamienia je w plakietkę.
- **Przytrzymanie** wycisza: to, wszystkie bieżące lub wszystkie na 15 min, 1 h, 4 h albo do 7:00. Wyciszone = bez banera, bez dźwięku, bez budzenia.
- Przy wyłączonych plakietkach na żywo świecący pasek u góry przywraca ukryte aktywności.

</details>

<a id="settings"></a>
<details>
<summary>Ustawienia na wyświetlaczu i encje</summary>

Na wyświetlaczu: strona ustawień › **Powiadomienia** (pozycja, odstęp od krawędzi, kierunki przesuwania, dźwięk, czas wyświetlania, styl świecącego paska). W HA: przełącznik *Powiadomienia wyciszone*, czujnik *Powiadomienia* (liczba otwartych).

</details>
