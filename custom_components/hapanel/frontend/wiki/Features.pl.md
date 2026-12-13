# Funkcje

Co wyświetlacz potrafi poza pulpitem: sprzęt, asystent głosowy, proxy Bluetooth i kamera.

## Konfiguracja

1. Otwórz **HA Panel** na pasku bocznym, wybierz wyświetlacz, sekcję **Funkcje**.
2. Wyłącz to, czego nie potrzebujesz; jego encje znikają.

<!-- help:hardware -->
<a id="hardware"></a>

## Sprzęt

Wyłączony sprzęt nie jest już odczytywany, a jego encje znikają z HA, co zmniejsza obciążenie i porządkuje urządzenie.

Przekaźnik używany przez termostat pozostaje zablokowany. Proxy Bluetooth przekazuje pakiety do HA przez ESPHome; następnie dodaj je wśród wykrytych urządzeń.

Kamera (ruch): przednia kamera wykrywa ruch na samym wyświetlaczu, bez zapisywania i wysyłania obrazów. HA dostaje tylko ruch tak/nie; budzi jak zbliżenie.

To, które wiersze się pojawiają, zależy od urządzenia: wyświetlacze Shelly mają przekaźniki, wejście i czujniki; NSPanel Pro Gen1 tylko światło i zbliżenie, Gen2 dodatkowo 2 przekaźniki; tablety światło, zbliżenie i kamerę.

<!-- /help:hardware -->

<!-- help:voice -->
<a id="voice"></a>

## Asystent głosowy

Wyświetlacz lokalnie nasłuchuje słowa aktywującego, a następnie wysyła mowę do Asystenta HA (Ustawienia › Asystenci głosowi). Encja Asystent wyświetlacza określa, który asystent odpowiada.

Wyższa czułość wykrywa cichszą lub bardziej odległą mowę, ale może częściej wyzwalać się przypadkowo.

**Dźwięk**: krótki sygnał po rozpoznaniu słowa aktywującego (kilka dźwięków lub brak) z własną głośnością; **Odsłuchaj** odtwarza go na wyświetlaczu.

**Wskazanie wizualne** (opcjonalne, domyślnie wyłączone): **Świecąca krawędź**, **Bąbel** lub **Oba**, w wybranym kolorze. Pokazuje słuchanie, myślenie, odpowiedź i błąd, także nad wygaszaczem ekranu.

Drugie słowo aktywujące: wybierz kolejne słowo w **Drugie słowo aktywujące**. Ma własną czułość, dźwięk, głośność i kolor, a encja **Asystent 2** określa jego asystenta (jak w Voice PE). Oba słowa działają jednocześnie; pytania uzupełniające zostają przy słowie, które rozpoczęło rozmowę.

<!-- /help:voice -->
