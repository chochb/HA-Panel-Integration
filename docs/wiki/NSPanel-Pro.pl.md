# Sonoff NSPanel Pro

HA Panel działa na NSPanel Pro 86 i 120 (Gen1) oraz na 86 Gen2. eWeLink działa dalej w tle dla Zigbee i Matter.

## Konfiguracja

1. **Włącz adb na panelu:**
   - Gen1: aplikacja eWeLink › ustawienia panelu › stuknij 8 razy **ID urządzenia** (tryb programisty) › włącz ADB.
   - Gen2 / nowszy firmware: na panelu *Ustawienia › Informacje* stukaj informacje o urządzeniu, aż pojawi się **Enable ADB**.
2. Home Assistant: Ustawienia › Urządzenia i usługi › HA Panel › **Dodaj urządzenie** › adres IP panelu.
3. Przejdź kreator (pulpit, funkcje, autotest). Aplikacja staje się ekranem startowym.

> [!WARNING]
> Oryginalny firmware akceptuje adb **bez potwierdzenia**. Trzymaj panel w zaufanej sieci. Na Gen1 według Sonoff
> włączenie adb kończy wsparcie gwarancyjne i aktualizacje firmware.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| budzi się sam za często | podnieś **Próg zbliżenia** (encja liczbowa, domyślnie 20, 5–500) |
| nie budzi się, gdy podchodzisz | obniż **Próg zbliżenia** |
| chcesz wrócić do eWeLink | *System › Zdalna konserwacja* › **Przełącz na eWeLink** |
| eWeLink/MQTT ma zachować przekaźniki Gen2 | odznacz przekaźniki w *Sprzęt* |
| zgłaszasz problem | strona urządzenia › ⋮ › **Pobierz diagnostykę** i dołącz plik |

## Szczegóły

<details>
<summary>Modele</summary>

| Model | Stan |
|---|---|
| NSPanel Pro 86 (Gen1, 480×480, Android 8.1) | ✅ czujnik światła, zbliżenie, jasność, ekran wył./wł.; bez przekaźników |
| NSPanel Pro 120 (Gen1, 750×1334) | ✅ jak 86; natychmiastowe wyłączenie i budzenie dotykiem |
| NSPanel Pro 86 Gen2 (RK3326-S, Android 11, 2 przekaźniki) | ✅ własny profil; 2 przełączniki przekaźników **eksperymentalne** (przez adb) |

Przetestowane przez użytkowników na prawdziwym sprzęcie ([#15](https://github.com/chochb/HA-Panel/issues/15)).

</details>

<details>
<summary>Co integracja zmienia na panelu</summary>

- Usypianie ekranu Androida wyłączone (Gen1 nie budzi się już dotykiem, gdy Android wyłączył ekran).
- Prawo „blokuj ekran” (administrator urządzenia, tylko *force-lock*), aby HA Panel mógł od razu wyłączyć ekran.
  Odinstalowanie z integracji najpierw je oddaje; ręcznie: *Ustawienia Androida › Bezpieczeństwo › Administratorzy urządzenia*.

</details>

<details>
<summary>Zbliżenie i raport sprzętowy</summary>

- Czujnik zbliżenia mierzy odbite światło, nie odległość. HA Panel uczy się poziomu spoczynkowego i uznaje „blisko”,
  gdy wartość wzrośnie o **Próg zbliżenia**. Diagnostyka pokazuje bieżący poziom spoczynkowy.
- Plik diagnostyki zawiera raport sprzętowy: dane kompilacji Androida, czujniki, węzły
  podświetlenia/LED/GPIO/wejść i aplikacje startowe. Bez adresów IP lub MAC, kluczy i tokenów.

</details>
