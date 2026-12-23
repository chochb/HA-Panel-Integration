# Funkcje

Co wyświetlacz potrafi poza pulpitem: sprzęt, asystent głosowy, proxy Bluetooth i kamera.

## Konfiguracja

1. Otwórz **HA Panel** na pasku bocznym, wybierz wyświetlacz, sekcję **Sprzęt**.
2. Wyłącz to, czego nie potrzebujesz; jego encje znikają.

<!-- help:hardware -->
<a id="hardware"></a>

## Sprzęt

Wyłączony sprzęt nie jest już odczytywany, a jego encje znikają z HA, co zmniejsza obciążenie i porządkuje urządzenie.

Przekaźnik używany przez termostat pozostaje zablokowany. Proxy Bluetooth przekazuje pakiety do HA przez ESPHome; następnie dodaj je wśród wykrytych urządzeń.

Kamera (ruch): przednia kamera wykrywa ruch na samym wyświetlaczu, bez zapisywania i wysyłania obrazów. HA dostaje tylko ruch tak/nie; budzi jak zbliżenie.

To, które wiersze się pojawiają, zależy od urządzenia: wyświetlacze Shelly mają przekaźniki, wejście i czujniki (X1 bez czujnika zbliżenia; X2 ma jeden przekaźnik, od aplikacji 3.4 widoczny jest tylko przekaźnik 1); NSPanel Pro Gen1 tylko światło i zbliżenie, Gen2 dodatkowo 2 przekaźniki; tablety światło, zbliżenie i kamerę.

**Korekta temperatury** (w Czujniki, od integracji 3.1.1b6 i aplikacji 3.3.2b7): wyświetlacz sam się nagrzewa (elektronika, podświetlenie), więc wbudowany czujnik często mierzy za ciepło, w X2 o około 3–4 °C. Wpisz różnicę względem termometru odniesienia, np. −3,5 °C (od −10 do +10 °C, krok 0,1). Wyświetlacz sam ją uwzględnia: czujnik temperatury w HA, wyświetlacz i termostat z czujnikiem wyświetlacza widzą tę samą wartość, także bez HA. Jako encja w urządzeniu przez ikonę oka.

**Diody przycisków** (Wall Display XL, od integracji 3.2.0 i aplikacji 3.4): każdy z czterech przycisków ma diodę, od góry *Dioda przycisku 1* … *Dioda przycisku 4*, jako przełączniki w HA. Np. aby pokazać, że światło lub alarm jest włączony.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Asystent głosowy

Wyświetlacz lokalnie nasłuchuje słowa aktywującego, a następnie wysyła mowę do Asystenta HA (Ustawienia › Asystenci głosowi). Encja Asystent wyświetlacza określa, który asystent odpowiada.

**Skonfiguruj w Home Assistant**: zaraz po włączeniu otwiera się kreator Home Assistant dla satelitów głosowych (test słowa aktywującego, wybór asystenta i głosu), jak *Skonfiguruj asystenta głosowego* na stronie urządzenia. Później przez **Skonfiguruj …** w karcie. Jeśli okno nie jest jeszcze wczytane, otwiera się strona urządzenia.

Wyższa czułość wykrywa cichszą lub bardziej odległą mowę, ale może częściej wyzwalać się przypadkowo.

**Dźwięk**: krótki sygnał po rozpoznaniu słowa aktywującego (kilka dźwięków lub brak) z własną głośnością; **Odsłuchaj** odtwarza go na wyświetlaczu.

**Wskazanie wizualne** (opcjonalne, domyślnie wyłączone): **Świecąca krawędź**, **Bąbel** lub **Oba**, w wybranym kolorze. Pokazuje słuchanie, myślenie, odpowiedź i błąd, także nad wygaszaczem ekranu.

Drugie słowo aktywujące: wybierz kolejne słowo w **Drugie słowo aktywujące**. Ma własną czułość, dźwięk, głośność i kolor, a encja **Asystent 2** określa jego asystenta (jak w Voice PE). Oba słowa działają jednocześnie; pytania uzupełniające zostają przy słowie, które rozpoczęło rozmowę.

Szybkie odpowiedzi: jeśli asystent przesyła odpowiedź strumieniowo (agent konwersacji LLM z silnikiem TTS obsługującym streaming, np. Home Assistant Cloud lub Piper), wyświetlacz zaczyna mówić już po pierwszym zdaniu, zamiast czekać na całą odpowiedź. Pozostali asystenci działają jak dotąd.

Własne słowo aktywujące: w **Własne słowo aktywujące** wpisz adres modelu microWakeWord v2, w tym samym formacie co ESPHome: manifest (.json) z modelem .tflite obok. Umieść oba pliki np. w `/config/www/wakewords/` i wpisz `/local/wakewords/hey_aether.json` (pełny adres http(s) też działa). Wyświetlacz raz pobiera i sprawdza model; potem jest on do wyboru pod nazwą z manifestu jako słowo 1 lub 2. Jeśli nie da się go wczytać, wyświetlacz nasłuchuje wbudowanego słowa (*Okay Nabu*, słowo 2 wyłączone), a Home Assistant pokazuje naprawę z przyczyną. Wymaga aplikacji 3.3.9 lub nowszej.

**Mikrofon** (od integracji 3.2.1b1, dowolna wersja aplikacji): jeśli wiele poleceń kończy się komunikatem *„Nie rozpoznano tekstu”*, mikrofon wyświetlacza jest za cichy dla rozpoznawania mowy. W sekcji **Mikrofon** Home Assistant przetwarza dźwięk przed rozpoznaniem, z tymi samymi ustawieniami co satelity głosowe ESPHome: **Automatyczne wzmocnienie** (0–31 dB, podbija cichą mowę), **Redukcja szumów** (wył. do maksymalnej, filtruje wentylatory lub buczenie) i **Głośność mikrofonu** (100–1000 %, stały współczynnik). Jeśli mowa jest po prostu za cicha, najpierw zwiększ głośność mikrofonu (np. 200–400 %; to rozwiązało Int#64); za dużo przesterowuje dźwięk. Automatyczne wzmocnienie i redukcja szumów mogą dodatkowo pomóc. Wszystkie trzy są domyślnie wyłączone i dotyczą obu słów aktywujących. Są też dostępne jako encje wyświetlacza (ikona oka).

**Minutniki głosowe** (od integracji 3.2.0 i aplikacji 3.4): powiedz np. *„Ustaw minutnik na 10 minut”*. Działające minutniki widać jako małe pigułki u góry ekranu (także nad wygaszaczem) z nazwą, pozostałym czasem i paskiem. Po zakończeniu ekran się włącza, dźwięk gra trzy razy, a komunikat zostaje do dotknięcia (lub przez minutę).

<!-- /help:voice -->
