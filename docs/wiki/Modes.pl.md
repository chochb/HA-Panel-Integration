# Tryby

Tryb to **zestaw ustawień** przełączany jednym dotknięciem, jak Skupienie na iPhonie: *Do not disturb* wycisza powiadomienia i dźwięk dotyku oraz wstrzymuje głos, *Sleep* przyciemnia i wycisza wyświetlacz. Tryb zapisuje tylko to, co **różni się od Standard**; powrót do Standard przywraca wszystko.

Gotowe tryby: **Do not disturb**, **Focus** i **Sleep** (nazwy do zmiany). Możesz je zmieniać, usuwać i tworzyć własne. Nazwa, ikona, kolor i harmonogram są wspólne dla wszystkich wyświetlaczy; **to, co tryb zmienia, i przełączanie są osobne dla każdego wyświetlacza**.

## Edycja trybu

![Tytuł strony z pigułką trybu](../images/wiki/modes-pills.png)

1. Otwórz **HA Panel** na pasku bocznym i wybierz wyświetlacz.
2. Otwórz sekcję **Tryby** i dotknij trybu na liście albo **＋ Nowy tryb**. **Pigułka trybu** obok tytułu strony (ikona i nazwa, na początku *Standard*) robi to samo z każdej sekcji.
3. Wszystkie obszary pokazują teraz **ustawienia tego trybu**. Baner u góry podaje nazwę trybu.
4. Zmień wartość: obowiązuje **tylko w tym trybie** (● oznacza odstępstwo, ↺ wraca do Standard).
5. **Gotowe** na banerze (lub wybór *Standard*) zamyka tryb.

Wybór trybu w pigułce **nie** włącza go; pokazuje tylko jego ustawienia.

![Ustawienia trybu Sleep](../images/wiki/modes-layer.jpg)

| Wiersz pokazuje | Znaczenie |
|---|---|
| ● i ↺ | tryb ustawia własną wartość |
| *jak Standard* | tryb nie zmienia tego ustawienia |
| *wszystkie tryby* | żaden tryb tego nie zmienia; zmiana obowiązuje wszędzie |

**Przegląd** zawiera nazwę, ikonę, kolor, harmonogram, *Usuń tryb* i listę odstępstw. Każde odstępstwo obowiązuje tylko dla wybranego wyświetlacza. Tryb przeniesiesz na inne wyświetlacze przyciskiem kopiowania na banerze (jeden tryb) lub w karcie *Tryby* (kilka trybów). Nowe wyświetlacze startują z ustawieniami domyślnymi trybu.

<a id="more"></a>

Ustawienia trybu bez własnego wiersza w tym obszarze (np. *Wyciszone powiadomienia* albo wygaszacz, gdy w Standard jest wyłączony) są na karcie **Więcej ustawień trybu**.

## Co może zmienić tryb

| Obszar | Ustawienia |
|---|---|
| Ekran | jasność, jasność automatyczna, automatyczne wyłączanie i czas, budzenie dotykiem/zbliżeniem, strona startowa |
| Wygaszacz | wł./wył., zawartość, czas, jasność, zmiana zdjęć, efekty pogody |
| Powiadomienia | akcja, wyciszenie, plakietki na żywo, plakietki w wygaszaczu |
| Dźwięk i głos | dźwięk dotyku, asystent głosowy, słowo aktywujące, dźwięk słowa, głos wstrzymany, dźwięk końca minutnika |
| Wygląd | jasny/ciemny, motyw, pasek tytułu, pulpit |
| Obecność | co robi ekran, gdy ktoś przychodzi lub wychodzi |

> [!NOTE]
> **Głos wstrzymany** zamiast *asystent głosowy wyłączony*: wyświetlacz nie nasłuchuje słowa aktywującego, nie odtwarza dźwięku i nie pokazuje poświaty. Satelita, asystenci i urządzenie ESPHome pozostają, wznowienie nie uruchamia konfiguracji. Komunikaty i minutniki działają dalej. *Do not disturb* i *Sleep* używają tego automatycznie od integracji 3.2.4 (aplikacja 3.4.4).

> [!NOTE]
> **Minutniki dzwonią w każdym trybie**, jak budzik: od integracji 3.2.8 (aplikacja 3.4.7) minutnik, który się skończył, dzwoni, budzi wyświetlacz i pokazuje komunikat także przy wyciszonych powiadomieniach (*Do not disturb*, *Sleep*), o ile wyświetlacz ma ustawiony *Dźwięk końca minutnika*. Aby tryb pozostał cichy, ustaw w nim **Dźwięk końca minutnika** na *Wył.* (obszar *Minutniki i aktywności na żywo*, karta *Minutnik*). Jeśli dźwięk jest wyłączony dla wyświetlacza, nic się nie zmienia: wyciszony wyświetlacz pozostaje cichy.

Przyciski i gesty są takie same w każdym trybie.

## Przełączanie trybu

- **Przegląd › Bieżąca**: wybór *Tryb*, opcjonalnie *Na pewien czas* (1, 3 lub 8 godzin, potem powrót do Standard).
- **Na wyświetlaczu**: Ustawienia › Ekran › Tryb albo przycisk/gest z *Tryb*.
- **Encja**: wybór *Tryb* wyświetlacza, np. na pulpicie.
- **Automatyzacja**: akcja `hapanel.set_mode` (wyświetlacze lub obszary, opcjonalnie czas trwania lub koniec).
- **Harmonogram**: przypisz trybowi pomocnika Harmonogram (Ustawienia › Urządzenia i usługi › Pomocnicy › Harmonogram) i wybierz wyświetlacze. Początek bloku włącza tryb, koniec wraca do Standard.

```yaml
action: hapanel.set_mode
data:
  area_id: sypialnia
  mode: Sleep          # nazwa lub id trybu, "Standard" przełącza z powrotem
  duration: "08:00:00" # opcjonalnie; lub until: "2026-12-14 07:00:00"
```

> [!TIP]
> W **Plakietki na żywo › W wygaszaczu** ikona aktywnego trybu może stać po lewej na pasku plakietek wygaszacza (*Ikona trybu*, domyślnie wyłączona).
