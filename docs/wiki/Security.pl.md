# Bezpieczeństwo

HA Panel używa własnego ograniczonego użytkownika Home Assistant, klucza na każdy wyświetlacz i adb tylko wtedy, gdy jest potrzebne.

![Warstwy bezpieczeństwa](../images/wiki/security-layers.pl.svg)

## W skrócie

1. **Użytkownik HA „HA Panel”:** zwykły użytkownik (nie administrator), tylko logowanie lokalne. Każdy wyświetlacz ma własny token.
2. **Zatwierdzenie:** nieznany wyświetlacz nic nie dostaje, dopóki nie zatwierdzisz go w *Wykryte*.
3. **Klucz:** każdy zatwierdzony wyświetlacz dostaje losowy klucz; Home Assistant przechowuje tylko jego SHA-256.
4. **adb:** wyłączone w normalnym użyciu; otwierane tylko do instalacji, aktualizacji i zdalnej konserwacji.
5. **Sieć:** aplikacja rozmawia tylko z Twoim Home Assistant. Internet tylko dla włączonych funkcji zdjęć i pogody.
6. **Ustawienia lokalne:** można je zablokować na wyświetlaczu (tylko bez połączenia, z PIN-em lub nigdy), zobacz [Ustawienia wyświetlacza](Display-Settings.pl.md#local-settings-access).

> [!IMPORTANT]
> Zatwierdzaj tylko wyświetlacze, które sam skonfigurowałeś. Wyświetlacz łączący się ze znanym ID, ale bez właściwego klucza, jest wstrzymywany i zgłaszany.

## Typowe sytuacje

| Jeśli … | to … |
|---|---|
| łączy się nowy wyświetlacz | czeka w *Wykryte* (bez urządzenia, bez encji, bez poleceń) |
| konfigurujesz go kreatorem | klucz i token są przydzielane z góry, bez dodatkowego zatwierdzania |
| unieważniasz jego token (profil › tokeny odświeżania) | rozłącza się tylko ten wyświetlacz |
| znane ID łączy się bez klucza | naprawa *„logowanie bez ważnego klucza”*; połączony wyświetlacz pozostaje połączony |
| odrzucasz wyświetlacz | nie jest ponownie oferowany do restartu Home Assistant |

## Szczegóły

<details>
<summary>Użytkownik Home Assistant i tokeny</summary>

- Integracja tworzy i zarządza **jednym użytkownikiem HA „HA Panel”**.
- Każdy wyświetlacz dostaje **własny token odświeżania** `HA Panel: <wyświetlacz>` i pobiera krótkotrwałe tokeny dostępu przez `/auth/token`.
- Gdy użytkownika brakuje, integracja tworzy go ponownie i przenosi wyświetlacze przy ich następnym logowaniu.

</details>

<details>
<summary>adb</summary>

- Integracja ma własny klucz adb (`/config/.storage/hapanel_adbkey`), potwierdzony raz na wyświetlaczu
  („Zawsze zezwalaj z tego komputera”).
- W normalnym użyciu **aplikacja wyłącza adb**. Integracja otwiera je tylko w razie potrzeby, a aplikacja zamyka je ponownie
  (zabezpieczenie po 30 minutach bez Home Assistant).
- Stan adb widać i zmienia się w **System › Zdalna konserwacja**.
- adb włączone ręcznie samo się zamyka po **adb zamyka się po** (domyślnie 60 minut, 0 = zostaje włączone). Przełącznik pokazuje czas w atrybucie *off_at*. Instalacje i aktualizacje nie są objęte. Wyświetlacze z własnym portem adb (inna aplikacja, np. Glassworks) nie mają limitu.

</details>

<details>
<summary>Pakiety aplikacji i sieć</summary>

- APK są instalowane tylko, gdy SHA-256 z `hapanel.json` zgadza się z plikiem, i tylko ze skonfigurowanego źródła.
- Aplikacja używa WebSocket i REST pod tym samym URL co interfejs Home Assistant.
- Opcjonalny dostęp do Internetu: zdjęcia wygaszacza (Openverse, picsum, Pixabay z Twoim kluczem) i zdjęcia pogody.

</details>
