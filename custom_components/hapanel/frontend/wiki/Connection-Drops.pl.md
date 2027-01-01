# Zerwania połączenia

HA Panel w tle obserwuje połączenie każdego wyświetlacza z Home Assistant. Jeśli wyświetlacz raz po raz traci połączenie, w *Ustawienia › System › Naprawy* pojawia się **naprawa** – z prawdopodobną przyczyną i tym, co możesz zrobić. Bez powiadomienia, najwyżej jedna naprawa na wyświetlacz.

## Kiedy pojawia się naprawa?

- Od **5 zerwań w ciągu 24 godzin** na jednym wyświetlaczu.
- Znika sama, gdy jest ich mniej niż 3 w 24 godziny.
- **Restarty Home Assistant się nie liczą** (wszystkie wyświetlacze łączą się wtedy ponownie, to normalne), podobnie jak instalacje i aktualizacje aplikacji.
- Naprawa podaje wzorzec i ostatnie zerwania z godziną, czasem trwania, przyczyną i powodem.

## Prawdopodobne przyczyny

HA Panel wnioskuje przyczynę ze wzorca zerwań. Nie widzi wnętrza Twojej sieci Wi-Fi – wynik to wskazówka, nie dowód.

| Wzorzec | Prawdopodobna przyczyna | Zalecenie |
|---|---|---|
| Krótko po włączeniu ekranu (do 60 s) | Oszczędzanie energii Wi-Fi przy wyłączonym ekranie (np. Shelly Wall Display X2i) | Aktualizować aplikację (od 3.4.2 HA Panel sprawdza połączenie zaraz po wybudzeniu); sprawdzić pobliski punkt dostępowy |
| Aplikacja starsza niż 3.4.2 | Znany problem po wybudzeniu | Zainstalować aktualizację aplikacji |
| Kilka wyświetlaczy naraz | Sieć (router, punkt dostępowy, switch) lub obciążony Home Assistant | Dziennik routera/punktu dostępowego, kopie/aktualizacje w HA, zasilanie sieci |
| Inny punkt dostępowy po zerwaniu (aplikacja od 3.4.11) | Roaming między dwoma punktami dostępowymi | Sprawdzić Wi-Fi przy wyświetlaczu, zmniejszyć moc dalszego punktu, na próbę wyłączyć szybki roaming/band steering |
| Słaby sygnał Wi-Fi (poniżej −75 dBm) | Odbiór Wi-Fi przy wyświetlaczu | Punkt dostępowy bliżej lub dodatkowy, 2,4 GHz sięga dalej |
| Aplikacja uległa awarii lub restartowi | Awaria | Pobrać diagnostykę i [zgłosić problem](Reporting-Issues.md) |
| Restart aplikacji lub wyświetlacza (HA straciło połączenie, aplikacja nie zgłosiła potem zerwania) | Awaria, ręczny restart, ponowna instalacja, zanik zasilania | Sam restartowałeś? Zignoruj naprawę. W przeciwnym razie diagnostyka + [zgłoszenie](Reporting-Issues.md) |
| Brak wzorca | nieznana | Sprawdzić sygnał Wi-Fi i zasilanie; diagnostyka + zgłoszenie, jeśli trwa |

## Gdzie widać zerwania?

- **Diagnostyka wyświetlacza** (*Ustawienia › Urządzenia i usługi › HA Panel › wyświetlacz › Pobierz diagnostykę*): sekcja *connections* zawiera każde zerwanie z ostatnich 7 dni z godziną, przyczyną, czasem trwania, sekundami po włączeniu ekranu, sygnałem Wi-Fi i prawdopodobną przyczyną.
- Czujnik **Połączony** wyświetlacza: atrybuty *disconnects_24h* i *disconnect_cause* oraz *last_disconnect*, *last_disconnect_reason* i *last_disconnect_offline_s*.

> [!NOTE]
> Sekundy po włączeniu ekranu i sygnał Wi-Fi przekazuje aplikacja (od 3.4.10). Ze starszymi aplikacjami HA Panel rozpoznaje zerwania po wybudzeniu mniej pewnie.
