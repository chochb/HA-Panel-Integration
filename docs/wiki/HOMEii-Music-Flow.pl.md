# HOMEii Music Flow

HA Panel rysuje kartę [HOMEii Music Flow](https://github.com/r11a/homeii-music-flow) (`custom:homeii-music-flow`, `custom:homeii-music-mobile`) natywnie, bez WebView. Tak jak oryginał komunikuje się z Music Assistant przez **HOMEii Flow Engine**.

## Konfiguracja

1. Zainstaluj kartę i integrację **HOMEii Flow Engine** w Home Assistant jak zwykle (HACS/Marketplace). Wyświetlacz potrzebuje silnika.
2. Dodaj kartę do pulpitu w edytorze HA.
3. Przypisz pulpit do wyświetlacza. Gotowe.

## Co działa natywnie

| Obszar | Natywnie |
|---|---|
| Odtwarzacz | okładka, tytuł, postęp, poprzedni/odtwórz/następny, głośność, wyciszenie, przyciski ± (`mobile_volume_step_buttons`), pokrętło głośności (dotknij procentu, `volume_wheel`) |
| Skróty radia | do 5 ulubionych stacji z Music Assistant nad dolnym paskiem (`radio_shortcuts_enabled`, domyślnie włączone); każdy wyświetlacz ma własne przypięte stacje (długie naciśnięcie skrótu lub menu stacji, do 5) – karta trzyma przypięte stacje w przeglądarce, której wyświetlacz ścienny nie odczyta. Z `shortcut_scope: user` lub `global` (karta 6.3.1, Engine 1.3.1) wyświetlacz używa tej samej przypiętej listy co karta w przeglądarce; wspólne stacje wymagają konta administratora. |
| Wachlarz akcji | losowo, powtarzanie, ulubione, kolejka, odtwarzacze, grupa, przeniesienie; z `mobile_quick_actions` także wyłącznik czasowy, tekst (Music Assistant, z `lrclib_lyrics_enabled` także lrclib.net), Queue Flow (okładki kolejki, dotknięcie przeskakuje), radio utworu, historia |
| Kolejka | odtwórz, odtwórz następne, w górę/w dół, usuń, wyczyść |
| Odtwarzacze | wybór odtwarzacza, głośność, wyciszenie, przeniesienie kolejki tutaj, dołączanie/opuszczanie/rozwiązywanie grup |
| Biblioteka | playlisty, wykonawcy, albumy, utwory, radio, podcasty, filtr ulubionych (`mobile_library_tabs`); otwieranie albumu, playlisty, wykonawcy |
| Wyszukiwanie | wyniki pogrupowane według typu |
| Każdy element | odtwórz teraz, odtwórz następne, dodaj do kolejki, zastąp kolejkę, uruchom radio, ulubione |

## (Jeszcze) nie natywnie

Jeśli któryś z tych dodatków jest **włączony** w karcie, wyświetlacz pokazuje zgłoszenie *częściowo obsługiwane* w **Ustawienia › Naprawy**. Każde zgłoszenie można zignorować osobno.

| Opcja | Dodatek |
|---|---|
| `screensaver_enabled` | własny wygaszacz karty (użyj [wygaszacza HA Panel](Screensaver.pl.md)) |
| `ambient_light_enabled` | światło otoczenia według kolorów okładki |
| `voice_assistant_enabled` | asystent głosowy i dyktowanie w karcie |
| `power_button_enabled`, `aux_button_2…4_enabled` | przycisk zasilania i przyciski dodatkowe |
| `hotel_mode`, `night_mode` | tryb hotelowy, tryb nocny |
| `mobile_home_shortcut`, `mobile_show_up_next`, `mobile_cover_flow` | skrót do strony głównej, podgląd „następne”, cover flow |

Nieplanowane: komunikaty (TTS) i Sendspin (przeglądarka jako odtwarzacz). Pozostałe opcje oryginału działają albo nie mają znaczenia na wyświetlaczu ściennym; pełna lista jest w [Obsługiwane karty](Cards.pl.md).

<details>
<summary>Podziękowania</summary>

Projekt karty, opcje i silnik: [r11a/homeii-music-flow](https://github.com/r11a/homeii-music-flow). HA Panel tylko odtwarza ją natywnie; problemy specyficzne dla wyświetlacza zgłaszaj do HA Panel, nie do HOMEii.

</details>
