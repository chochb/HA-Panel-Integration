# Powiadomienia, aktywności na żywo i plakietki na żywo

Wysyłaj wiadomości, paski postępu, odliczania i karty na wyświetlacz, jak do aplikacji Companion Home Assistant.

![Aktywność na żywo zsuwa się i zostaje jako pulsująca plakietka w rzędzie plakietek widoku](https://raw.githubusercontent.com/chochb/HA-Panel-Integration/main/docs/images/live-badges.svg)

## Konfiguracja

1. Każdy wyświetlacz ma akcję `notify.hapanel_<display>` (format aplikacji Companion). Dla wielu wyświetlaczy lub obszarów użyj `hapanel.notify`.
2. Wyślij pierwszą wiadomość:
   ```yaml
   action: notify.hapanel_kitchen
   data:
     title: Drzwi wejściowe
     message: Ktoś dzwoni do drzwi
     data:
       tag: doorbell
       notification_icon: mdi:doorbell
   ```
3. Dla **aktywności na żywo** dodaj `live_update: true` i `progress` (lub odliczanie); wyślij ponownie z tym samym `tag`, aby ją zaktualizować.
4. Bez YAML? Utwórz skrypt z blueprintu **HA Panel – Mitteilung, Live-Aktivität oder Karte** ([Blueprint](Notifications.md#blueprint)).

> [!TIP]
> Automatyzacje napisane dla `notify.mobile_app_*` działają z niewielkimi zmianami lub bez nich.

<a id="blueprint"></a>
## Blueprint: powiadomienia bez YAML

Integracja sama instaluje blueprint skryptu **HA Panel – Mitteilung, Live-Aktivität oder Karte**. Znajdziesz go w *Ustawienia › Automatyzacje i sceny › Blueprinty*.

1. Otwórz blueprinty: [Otwórz w Home Assistant](https://my.home-assistant.io/redirect/blueprints/)
2. Wybierz blueprint i dotknij **Utwórz skrypt**.
3. Wybierz wyświetlacze lub obszary, potem tytuł, tekst, ikonę i kolor. Opcjonalnie: aktywność na żywo (postęp z czujnika % lub odliczanie do znacznika czasu), encja lub karta jako okno.
4. Zapisz i uruchom skrypt. Ponowne uruchomienie aktualizuje powiadomienie; z włączonym *Beenden* znika.

Używaj skryptu w automatyzacjach jak każdej innej akcji. Pola tekstowe przyjmują szablony, np. `{{ states('sensor.pralka_pozostalo') }}`.

> [!TIP]
> Brak blueprintu (np. usunięty)? Uruchom ponownie Home Assistant lub [zaimportuj go tutaj](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Fchochb%2FHA-Panel-Integration%2Fmain%2Fcustom_components%2Fhapanel%2Fblueprints%2Fscript%2Fnotify.yaml).

## Blueprinty: dzwonek i pytanie do wyświetlaczy

Od integracji 3.2.0 dołączone są dwa blueprinty automatyzacji (to samo miejsce, *Utwórz automatyzację*):

- **HA Panel – Türklingel auf den Displays** (dzwonek): gdy ktoś dzwoni, wybrane wyświetlacze się włączają, grają dźwięk i pokazują kamerę drzwi jako okno z **Öffnen** (otwórz, uruchamia skrypt) i **Fertig** (gotowe). Odpowiedź na jednym wyświetlaczu zamyka je na wszystkich.
- **HA Panel – Frage an die Displays** (pytanie): przy dowolnym wyzwalaczu pytanie z maks. trzema odpowiedziami; każda uruchamia swój skrypt. Pierwsza odpowiedź zamyka pytanie wszędzie.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| pralka pracuje | aktywność na żywo z `progress` z jej czujnika, `entity_id` do stuknięcia |
| dzwoni dzwonek | `popup: true` + `card` (kamera) od razu otwiera pop-up |
| aktywność nie ma zasłaniać panelu | `badge: true`: pojawia się jako plakietka na żywo |
| skończone | `message: clear_notification` z tym samym `tag` |
| nikogo nie ma w pokoju | aktywności czekają niewidoczne ([Obecność](Presence.md)) |
| zsuwasz aktywność na żywo | zostaje jako plakietka; stuknij ją, aby znów ją zobaczyć |
| chcesz spokoju | przytrzymaj powiadomienie › wycisz (to, wszystkie lub na chwilę) |

<!-- help:live-badges -->
<a id="live-badges"></a>

## Plakietki na żywo

![Plakietki na żywo](../images/wiki/help/badges.pl.svg)

Aktywności na żywo, takie jak pranie czy odtwarzanie, pojawiają się jako świecące paski przy krawędzi. Po przesunięciu zwijają się do plakietek w wierszu plakietek widoku.

Rozmieszczenie określa, gdzie plakietki na żywo pojawiają się wśród istniejących plakietek: przed, pośrodku lub za. Wybierz wszystkie widoki lub wybrane widoki. Po włączeniu w widokach bez wiersza plakietek tworzony jest wiersz, ukrywany, gdy nie ma aktywności na żywo.

<!-- /help:live-badges -->

<details>
<summary>Wszystkie pola <code>data</code></summary>

| Pole | Działanie |
|---|---|
| `tag` | zastępuje powiadomienie z tym samym tagiem; potrzebne do `clear_notification` i aktualizacji na żywo |
| `notification_icon`, `color` | ikona i kolor banera |
| `image` | obraz w banerze (ścieżka HA lub URL) |
| `actions` | przyciski (`action`, `title`, `uri`); naciśnięcie wywołuje `mobile_app_notification_action` jak aplikacja Companion |
| `sticky`, `timeout` | zostaje do odrzucenia / znika po _n_ sekundach |
| `importance` / `priority` | powiadomienia `high` brzmią nawet przy dźwięku *tylko ważne* |
| `sound` | `true` / `false` dla powiadomienia |
| `live_update`, `progress`, `progress_max` | aktywność na żywo z paskiem postępu |
| `chronometer`, `when`, `when_relative` | aktywność na żywo z odliczaniem |
| `badge_text` | tekst plakietki na żywo obok ikony: `auto` = tylko wartość (pozostały czas odliczania, np. `42 min` / `1:05 h`, w przeciwnym razie postęp w %), pusty (`""`) = tylko ikona, każdy inny tekst bez zmian (np. `180 °C`); brak = tytuł i postęp (aplikacja 3.4.5+) |
| `end_when` | `{entity_id: sensor.pralka, state: [off, idle]}` kończy aktywność na żywo samoczynnie, gdy encja osiągnie jeden z tych stanów lub przestanie istnieć – także po restarcie Home Assistant, gdy automatyzacja, która miała wysłać `clear_notification`, została przerwana (integracja 3.1.4+). Bez `timeout` i bez `end_when` aktywność na żywo kończy się 8 godzin po ostatniej aktualizacji |
| `tap_action`, `hold_action` | jak na pulpicie: `navigate`, `more-info`, `toggle`, `perform-action`, `url`; lub `clickAction` / `longClickAction` jako tekst (ścieżka, `entityId:<id>`, `#pop-up`) |
| `entity_id` (lub `clickAction: entityId:<id>`) | stuknięcie otwiera widok z encją i jej oknem szczegółów |
| `card` | konfiguracja karty jak na pulpicie lub lista: stuknięcie powiadomienia pokazuje ją jako pop-up |
| `card_size` | rozmiar pop-upu: `normal` (domyślnie), `wide`, `fullscreen` |
| `popup` | `true` otwiera pop-up karty od razu po nadejściu powiadomienia – z `timeout` zamyka się razem z powiadomieniem (aplikacja 3.3.2b2+) |

Specjalne wiadomości: `clear_notification` (z `data.tag`), `command_screen_on`, `command_screen_off`.
Zsunięcie powiadomienia wywołuje `mobile_app_notification_cleared`.

Gdy wyświetlacz jest offline, powiadomienia czekają w HA i są dostarczane po ponownym połączeniu.

</details>

<details>
<summary>Przykłady aktywności na żywo</summary>

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
```

Ponowne wysłanie z tym samym `tag` ją aktualizuje; `message: clear_notification` ją kończy.

Dodaj `entity_id` (np. `switch.washing_machine`), aby stuknięcie plakietki na żywo otwierało tę encję.

Aktywność na żywo pojawiająca się **od razu jako plakietka** (bez paska), niezależnie od ustawienia wyświetlacza:

```yaml
action: notify.hapanel_kitchen
data:
  title: Washing machine
  message: 40 min left
  data:
    tag: washer
    live_update: true
    badge: true          # true = badge right away, false = always as bar; omit = display setting
    progress: 60
    progress_max: 100
    notification_icon: mdi:washing-machine
    entity_id: switch.washing_machine
```

Dla wszystkich wyświetlaczy: `hapanel.notify` ze wszystkimi wyświetlaczami lub obszarami; każdy wyświetlacz sam decyduje, jak ją pokazać (tryb
plakietki, wygaszacz, [obecność](Presence.md)).

</details>

<details>
<summary>Przykład pop-upu karty</summary>

```yaml
action: notify.hapanel_living_room_wall_display_xl
data:
  title: Front door
  message: Someone is at the door
  data:
    tag: door
    importance: high
    popup: true
    card:
      type: picture-entity
      entity: camera.front_door
```

</details>

<details>
<summary>Akcja <code>hapanel.notify</code> i blueprint</summary>

`hapanel.notify` przyjmuje jako cel wyświetlacze (`device_id`) lub obszary (`area_id`) oraz te same `message`, `title` i `data`
co `notify.hapanel_*`: wygodne dla wielu wyświetlaczy naraz.

Integracja umieszcza też blueprint skryptu **HA Panel – Mitteilung, Live-Aktivität oder Karte** w *Ustawienia ›
Automatyzacje i sceny › Blueprinty*. Utwórz z niego skrypt, wybierz wyświetlacze i wypełnij tytuł, tekst,
ikonę, kolor, aktywność na żywo (postęp z czujnika w %, odliczanie do czujnika znacznika czasu),
encję i kartę. Ponowne uruchomienie skryptu aktualizuje powiadomienie; polem *Beenden* zostaje usunięte. Pola
tekstowe przyjmują szablony.

</details>

<details>
<summary>Plakietki na żywo</summary>

Zsunięta aktywność na żywo nie znika: zostaje jako **plakietka na żywo** w rzędzie plakietek u góry
widoku, obok zwykłych plakietek:

- **Przesuń w górę, w prawo lub całkiem w lewo**, aby zamienić ją w plakietkę. (Pół przesunięcia w lewo nadal pokazuje
  *wycisz* i *usuń*.)
- Plakietka pokazuje ikonę, tytuł i postęp w %; jej obramowanie delikatnie pulsuje w `color` powiadomienia. Z `data.badge_text` pokazuje tylko wartość (`auto`), tylko ikonę (`""`) lub własny tekst. Jeśli powiadomienie zawiera `data.card`, przytrzymanie plakietki (lub stuknięcie przy *stuknięcie = encja*) otwiera tę kartę zamiast Więcej informacji.
- Gdy widok nie ma plakietek, rząd pojawia się tylko dla plakietek na żywo i znika po ich zakończeniu.
- **Stuknięcie:** znów pokazuje aktywność. **Przytrzymanie** lub stuknięcie samej aktywności otwiera okno szczegółów
  `data.entity_id` jako pop-up. W HA (*Plakietki na żywo* › *Dotknięcie plakietki*) można to odwrócić: stuknięcie = encja,
  przytrzymanie = aktywność.
- **Odtwarzanie i pogoda** (aplikacja 3.3.6 / integracja 3.1.5): jeśli `data.entity_id` to odtwarzacz lub encja pogody, `data.card` (z `popup`) lub `clickAction` w powiadomieniu decydują, co otwiera dotknięcie; bez nich otwiera się Więcej informacji. *Dotknięcie odtwarzania* i *Dotknięcie pogody* (*Wygaszacz ekranu* › *Odtwarzanie* / *Pogoda*: karta w oknie, strona lub Więcej informacji) obowiązują tylko w wygaszaczu.
- Aktualizacje z tym samym `tag` odświeżają plakietkę; `clear_notification` ją usuwa.

Na wyświetlaczu (strona ustawień › *Powiadomienia*):

| Ustawienie | Opcje |
|---|---|
| Plakietki na żywo | wł. (domyślnie) / wył. – wył.: ukryte aktywności pokazuje pasek świetlny jak wcześniej |
| Pokaż w | wszystkich widokach (domyślnie) / tylko widoku startowym |
| Pozycja | środek (domyślnie) / na lewo od pierwszej plakietki / na prawo od ostatniej |

Dla każdego wyświetlacza w Home Assistant (pasek boczny *HA Panel* › wyświetlacz › **Plakietki na żywo**):

| Ustawienie | Opcje |
|---|---|
| Pokaż aktywność na żywo | **Jako pasek** (domyślnie: pojawia się duża u góry, przesunięcie zamienia ją w plakietkę) / **Jako plakietka** (pojawia się od razu jako plakietka i znika po zakończeniu; stuknięcie otwiera ją w dużym widoku) |
| W wygaszaczu | wył. (domyślnie) / wł. – trwające aktywności pojawiają się jako plakietki u góry wygaszacza |
| Stuknięcie w wygaszaczu | **Pozostań aktywny** (szczegóły nad wygaszaczem) / **Zakończ** (jak każde stuknięcie, potem szczegóły w panelu) |

`data.badge` w powiadomieniu zastępuje *Pokaż aktywność na żywo* dla tej aktywności. Z
[obecnością](Presence.md) wyświetlacz może ukrywać aktywności i plakietki, gdy nikogo nie ma.

</details>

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

<details>
<summary>Ustawienia</summary>

Na wyświetlaczu: strona ustawień › **Powiadomienia** (pozycja góra/środek/dół, odstęp od krawędzi, kierunki
przesuwania, dźwięk wył./ważne/zawsze, przy nadejściu powiadomienia (nic/wygaszacz/panel, ważne
zawsze budzą), czas wyświetlania, styl paska świetlnego, dźwięk testowy, plakietki na żywo tak/nie, wszystkie
widoki lub widok startowy, pozycja).
W HA: przełącznik *Wycisz powiadomienia*, czujnik *Powiadomienia* (liczba otwartych powiadomień).

</details>
