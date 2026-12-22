# Wyświetlacze ESP (eksperymentalne)

HA Panel działa też na dotykowych wyświetlaczach ESP32. Dostają one firmware **HA Panel ESP** (ESPHome + LVGL); integracja tłumaczy istniejący dashboard na kafelki i wysyła go na wyświetlacz. Osobnego kreatora dashboardów nie ma.

> [!WARNING]
> Wczesny etap: testowane tylko na wirtualnym wyświetlaczu. Planowana płytka: Guition ESP32-S3-4848S040 (480 × 480).

## Konfiguracja

1. Wgraj firmware HA Panel ESP i dodaj wyświetlacz w Home Assistant (ESPHome).
2. Urządzenie ESPHome › **Konfiguruj** › włącz **Zezwól urządzeniu na wykonywanie akcji Home Assistant** (potrzebne do dotyku).
3. Pasek boczny **HA Panel** › **Wyświetlacze ESP** › wybierz **Dashboard** i **Widok** (*Wszystkie widoki* = każdy widok staje się stronami do przesuwania).

## Co jest przenoszone

| Dashboard | Na wyświetlaczu |
|---|---|
| Karty kafelka, encji, przycisku, światła, czujnika … i karty niestandardowe z `entity` | jeden kafelek |
| Karty encji i glance | kafelek na wiersz, tytuł jako nagłówek |
| Karta nagłówka | nagłówek na całą szerokość |
| Siatka, stos pionowy/poziomy, warunkowa | ich karty |
| Wszystko inne (markdown, wykresy, obrazy …) | w sekcji **Nie przeniesiono** |

Światła i przełączniki przełącza się dotknięciem; ściemniane światła mają suwak (dwie kolumny). Sceny i skrypty uruchamia dotknięcie. Pozostałe encje pokazują stan. Zmiany w dashboardzie same trafiają na wyświetlacz.

## Dostosowanie tylko dla wyświetlacza ESP

W **Dostosuj kafelki** dla każdej encji: **szerokość**, **nazwa** lub **ukryj**. Sam dashboard pozostaje bez zmian. Ukryte kafelki są w sekcji **Ukryte** (**Pokaż ponownie**). Dotknięcie kafelka w **Podglądzie** przenosi do jego wiersza.
