# Oryginalna aplikacja i odinstalowanie

W każdej chwili możesz wrócić do oryginalnej aplikacji urządzenia, odinstalować HA Panel lub zresetować wyświetlacz Shelly.

![Oryginalna aplikacja lub HA Panel](../images/wiki/switch-back.pl.svg)

## Powrót

![Obszar System w HA Panel](../images/wiki/stargate-setup.pl.jpg)

1. Otwórz **HA Panel** na pasku bocznym, wybierz wyświetlacz, sekcję **System**.
2. Karta *Opuść urządzenie*, wiersz *Przełącz na …* (np. *Przełącz na Shelly Stargate*, *Przełącz na eWeLink*): kliknij **Przełącz**. Oryginalna aplikacja staje się ekranem startowym; HA Panel pozostaje zainstalowany i uśpiony. Aby wrócić: **Przełącz na HA Panel**.
3. Usunięcie HA Panel: karta *Opuść urządzenie*, **Odinstaluj** lub, tylko Shelly, **Przywracanie ustawień fabrycznych** (patrz niżej).

> [!NOTE]
> Zawsze dokładnie jedna aplikacja jest ekranem startowym. HA Panel i oryginalna aplikacja nigdy nie działają naraz na pierwszym planie.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| chcesz jeszcze raz wypróbować oryginalną aplikację | **Przełącz na …**: odwracalne, ustawienia zostają |
| nie chcesz już HA Panel na tym urządzeniu | **Odinstaluj** (karta *Opuść urządzenie*): ustawienia są zachowane na później |
| wyświetlacz Shelly ma być jak nowy | **Przywróć ustawienia fabryczne**: odinstalowanie + reset Shelly, Wi-Fi znika |
| automatyzacje używają encji HA Panel, gdy działa Shelly | naprawa *„&lt;wyświetlacz&gt; używa Shelly Stargate”* je wymienia |

## Szczegóły

<!-- help:remote-maintenance -->
<details><summary>Zdalna konserwacja</summary>
<a id="remote-maintenance"></a>

adb to dostęp serwisowy przez sieć. HA Panel włącza go na chwilę do instalacji i aktualizacji, a potem wyłącza.

HA Panel pozostaje zainstalowany i czeka. Powrót jest tu możliwy w każdej chwili; adb zostaje w tym celu włączony. Odinstaluj usuwa aplikację całkowicie (Opuść urządzenie).

</details>
<!-- /help:remote-maintenance -->

<details>
<summary>Oryginalna aplikacja według urządzenia</summary>

| Urządzenie | Oryginalna aplikacja | Ustawienia fabryczne |
|---|---|---|
| Shelly Wall Display | aplikacja Shelly (Stargate) | ✅ przez Shelly |
| Sonoff NSPanel Pro | eWeLink (działa dalej w tle dla Zigbee/Matter) | – |
| Tablety z Androidem i inne panele | HA Companion App, jeśli zainstalowana, w przeciwnym razie poprzedni ekran startowy | – |

</details>

<details>
<summary>Co dokładnie robi przełączenie</summary>

- HA Panel niczego nie uruchamia i trzyma adb włączone, by można było wrócić, także po restarcie.
- Tylko Shelly: urządzenie HA Panel zostaje wyłączone w HA, wpis Shelly włączony, ID encji przejęte przy
  instalacji wracają do encji Shelly, a naprawa wymienia automatyzacje itp. używające encji
  HA Panel bez odpowiednika w Shelly.
- **Przełącz na HA Panel** cofa to wszystko.

</details>

<details>
<summary>Odinstalowanie i ustawienia fabryczne</summary>

- **Odinstaluj:** jak powrót, a dodatkowo: aplikacja znika z urządzenia, a urządzenie HA Panel z HA. Ustawienia
  (termostat, asystent głosowy, funkcje, ekran) są zachowane i wracają przy nowej instalacji. Możesz też
  usunąć urządzenie na jego stronie w HA. Na NSPanel Pro najpierw oddawane jest prawo blokady (administrator
  urządzenia).
- **Ustawienia fabryczne (tylko Shelly):** odinstalowanie, potem `Shelly.FactoryReset` przez Stargate. Wyświetlacz traci
  Wi-Fi i wszystkie ustawienia i trzeba go skonfigurować od nowa w aplikacji Shelly.

</details>
