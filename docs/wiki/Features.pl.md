# Funkcje

Co wyświetlacz daje poza dashboardem: sprzęt (przekaźniki, czujniki, przyciski), asystent głosowy, proxy Bluetooth i kamera.

## Konfiguracja

![Obszar Sprzęt w HA Panel](../images/wiki/hardware-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › obszar **Sprzęt i obecność**, karty *Przekaźniki i wejścia*, *Czujniki i kamera*, *Bluetooth*.
2. **Przekaźniki i wejścia**: wyłącz to, co nie jest podłączone; jego encje znikają.
3. **Czujniki i kamera**: światło, zbliżenie, temperatura (z korektą), kamera na tabletach.
4. **Bluetooth**: proxy Bluetooth; potem dodaj urządzenie ESPHome wykryte przez HA.
5. **Odtwarzacz muzyki (Sendspin)**: wyświetlacz staje się odtwarzaczem w Music Assistant.

![Obszar Asystent głosowy w HA Panel](../images/wiki/voice-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › obszar **Asystent głosowy**.
2. **Ogólne**: włącz; otworzy się konfiguracja Home Assistant (asystent, głos, test słowa aktywującego). Wybierz **Słowo wybudzające** i opcjonalnie **Drugie słowo aktywujące**.
3. **Wykrywanie**: czułość i dźwięk po usłyszeniu słowa (**Odsłuchaj** go odtwarza). **Dźwięk po wypowiedzi** (domyślnie wyłączony) daje krótki dźwięk na wyświetlaczu, gdy tylko skończysz mówić, żebyś wiedział, że asystent pracuje.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| żeby wbudowana temperatura zgadzała się z termometrem | **Korekta temperatury** w *Czujniki*, np. −3,5 °C |
| żeby wejście SW przełączało przekaźnik 1 | obszar *Gesty i przyciski* › wejście › *Przełącz encję* |
| żeby dioda przycisku XL pokazywała uzbrojony alarm | przełączaj *Dioda przycisku n* w automatyzacji |
| żeby głos nie reagował w nocy | *Wstrzymany*, najlepiej w trybie *Sen* |
| odpowiedzi i minutniki z głośnika (HomePod, Sonos, Music Assistant) | karta *Wyjście*: **Głośnik**, potem *Odpowiedzi głosowe i komunikaty*; karta *Minutnik*: *Koniec minutnika na* |
| słyszeć, że moje zdanie dotarło, gdy odpowiedź jeszcze chwilę trwa (zwłaszcza z głośnikiem) | **Dźwięk po wypowiedzi** (karta *Wykrywanie*); zawsze z wyświetlacza |
| zbyt często „nie rozpoznano tekstu” | **Głośność mikrofonu** 2× do 4× (karta *Mikrofon*) |
| żeby odpowiedzi zaczynały się szybciej | asystent ze strumieniowaniem (LLM + strumieniowy TTS, np. HA Cloud lub Piper) |
| „Ustaw minutnik makaron na 8 minut” | działa, gdy głos jest włączony, zob. [Minutniki](Notifications.pl.md#timers) |

## Szczegóły

<!-- help:hardware -->
<details><summary>Sprzęt</summary>
<a id="hardware"></a>

Wyłączony sprzęt nie jest już odczytywany, a jego encje znikają z HA: mniej obciążenia i bałaganu. Przekaźnik używany przez termostat pozostaje zablokowany. Każdy wiersz pokazuje, do czego funkcja jest teraz używana (np. czujnik światła steruje jasnością, przyciski przypisane).

Wiersze zależą od urządzenia: wyświetlacze Shelly mają przekaźniki, wejście i czujniki (X1 bez zbliżenia, X2 jeden przekaźnik); NSPanel Pro Gen1 światło i zbliżenie, Gen2 także 2 przekaźniki; tablety światło, zbliżenie i kamerę.

**Korekta temperatury**: wyświetlacz sam się nagrzewa, wbudowany czujnik często pokazuje za ciepło (X2 ok. 3–4 °C). Wpisz różnicę względem termometru odniesienia; HA, wyświetlacz i termostat używają skorygowanej wartości.

**Kamera (ruch)**: przednia kamera wykrywa ruch na samym wyświetlaczu, bez zapisywania i wysyłania obrazów. HA dostaje tylko ruch tak/nie; budzi jak zbliżenie.

</details>
<!-- /help:hardware -->

<!-- help:voice -->
<details><summary>Asystent głosowy</summary>
<a id="voice"></a>

Wyświetlacz lokalnie nasłuchuje słowa aktywującego, potem wysyła mowę do HA Assist (Ustawienia › Asystenci głosowi). Encja *Asystent* wyświetlacza wybiera, który asystent odpowiada.

Wyższa czułość słyszy cichszą lub dalszą mowę, ale częściej włącza się przez pomyłkę. *Wstrzymany* zatrzymuje nasłuch, dźwięk i poświatę bez wyłączania głosu; komunikaty i minutniki działają dalej.

**Głośnik** (karta *Wyjście*): odpowiedzi głosowe i komunikaty na odtwarzaczu zamiast na wyświetlaczu lub dodatkowo. Pytania uzupełniające działają: wyświetlacz znów słucha, gdy głośnik skończy. Dotyczy głosu przez HA Panel i przez ESPHome. Gdy głośnik jest niedostępny, wyświetlacz sam odtwarza odpowiedź. W odtwarzaczach Music Assistant można wyłączyć **sygnał przed komunikatem** (ok. 2 s), całkiem opcją *Nigdy* lub opcją *Nie przy odpowiedziach głosowych* tylko dla odpowiedzi głosowych: odpowiedzi zaczynają się wcześniej, komunikaty zachowują sygnał. Koniec minutnika ma własny wiersz *Sygnał przed końcem minutnika* w karcie *Minutnik*.

</details>
<!-- /help:voice -->

<details>
<summary>Drugie słowo aktywujące, własne słowa</summary>

**Drugie słowo aktywujące** ma własną czułość, dźwięk, głośność i kolor; encja **Asystent 2** wybiera jego asystenta (jak Voice PE). Oba działają jednocześnie; pytania uzupełniające zostają przy słowie, które zaczęło.

**Własne słowo aktywujące**: adres modelu microWakeWord v2 (manifest `.json` z plikiem `.tflite` obok), np. pliki w `/config/www/wakewords/` i adres `/local/wakewords/hey_aether.json`. Wyświetlacz pobiera i sprawdza go raz. Jeśli nie da się go wczytać, używa *Okay Nabu*, a HA pokazuje naprawę. Przy głosie przez ESPHome własne słowa pochodzą z `/config/custom_wake_words/`.

</details>

<details>
<summary>Mikrofon, wskazanie wizualne</summary>

**Mikrofon**: Home Assistant może przetworzyć dźwięk przed rozpoznaniem, jak w satelitach ESPHome: **Automatyczne wzmocnienie** (0–31 dB), **Redukcja szumów** i **Głośność mikrofonu** (Domyślne, 2× … 10×). Jeśli mowa jest za cicha, najpierw zwiększ głośność (2× do 4×); za dużo przesteruje. Domyślnie wszystko wyłączone, dla obu słów.

**Wskazanie wizualne** (domyślnie wył.): **Świecąca krawędź**, **Bąbel** lub **Oba** w wybranym kolorze; pokazuje słuchanie, myślenie, odpowiedź i błąd, także nad wygaszaczem.

</details>

<details>
<summary>Głos przez ESPHome</summary>

Gdy asystent głosowy jest włączony, wyświetlacz jest też urządzeniem ESPHome (tym samym co proxy Bluetooth). Gdy HA doda go w *Ustawienia › Urządzenia i usługi › ESPHome*, głos działa standardowo jak w ESPHome, np. w Voice PE: urządzenie ESPHome dostaje satelitę, słowa aktywujące 1 i 2, asystentów 1 i 2, wykrywanie końca mowy i listę minutników.

HA Panel przełącza się sam: jego satelita i encje asystenta są usuwane, a ich identyfikatory przechodzą na encje ESPHome (automatyzacje działają dalej), słowa i asystenci są przejmowani, a własne słowo jest kopiowane do `/config/custom_wake_words/` (naprawa prosi o jeden restart). Dźwięk, wskazanie i mikrofon zostają w HA Panel; **Otwórz urządzenie ESPHome** prowadzi do reszty. Aby wrócić, wyłącz wpis ESPHome.

**Weryfikacja słowa aktywującego** (Home Assistant 2026.12, *Ustawienia › System › Labs › Next-generation voice*): wyświetlacz wysyła ostatnie 1,5 s dźwięku; sygnał i poświata pojawiają się dopiero, gdy HA zaakceptuje słowo. Działa, gdy każde wybrane słowo ma weryfikator (*Okay Nabu*, *Hey Jarvis*, *Hey Mycroft*). Dziękujemy @slawekwawrzyniak-glitch ([#85](https://github.com/chochb/HA-Panel/pull/85)).

</details>

<details>
<summary>Diody przycisków (Wall Display XL)</summary>

Każdy z czterech przycisków ma diodę, *Dioda przycisku 1* … *Dioda przycisku 4* (od góry), jako przełączniki w HA, np. aby pokazać, że światło lub alarm jest włączone.

</details>

<details><summary>Odtwarzacz muzyki (Sendspin)</summary>

Od aplikacji 3.4.11b2 i integracji 3.3.3b3 wyświetlacz może odtwarzać muzykę z [Music Assistant](https://www.music-assistant.io/) jako odtwarzacz **Sendspin**, synchronicznie z innymi odtwarzaczami Sendspin.

1. **HA Panel** › wyświetlacz › obszar **Sprzęt i obecność** › karta *Odtwarzacz muzyki (Sendspin)* › **Odtwarzacz muzyki** wł.
2. Wyświetlacz sam znajduje Music Assistant. Jeśli nie, wpisz adres w polu **Serwer**, np. `192.168.1.5:8927`.
3. **Parowanie:** w Music Assistant wybierz *Paruj* przy nowym odtwarzaczu i wpisz **token parowania** z karty (przycisk *Kopiuj*). Albo włącz **Zezwalaj bez parowania** – wtedy każdy serwer Sendspin w sieci może używać wyświetlacza.
4. Odtwarzacz pojawia się w Music Assistant (i jako `media_player` w HA) z nazwą wyświetlacza.

Gdy asystent głosowy słucha lub odpowiada, muzyka jest wyciszona i potem wraca. Odtwarzacz zużywa mało pamięci (ok. 17 MB więcej w spoczynku) i nie zajmuje fokusu audio, gdy nic nie gra. Stan na wyświetlaczu: *Ustawienia › Połączenie › Odtwarzacz muzyki*.

</details>
