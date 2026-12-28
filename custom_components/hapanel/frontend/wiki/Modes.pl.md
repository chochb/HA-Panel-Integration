# Tryby

Tryb to **zestaw ustawień** przełączany jednym dotknięciem, jak Skupienie w iOS: *Nie przeszkadzać* wycisza powiadomienia i dźwięk dotyku oraz wstrzymuje głos, *Sen* robi wyświetlacz ciemnym i cichym. Tryb zapisuje tylko to, co **różni się od Standard**; powrót do Standard przywraca wszystko.

![Tytuł strony z pigułką trybu](../images/wiki/modes-pills.pl.jpg)

## Konfiguracja

![Obszar Tryby w HA Panel](../images/wiki/modes-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › obszar **Tryby**.
2. **Aktywny tryb**: włącz tryb od razu (inne sposoby niżej).
3. **Tryby**: dotknij trybu lub **＋ Nowy tryb**, aby go edytować. Wszystkie obszary pokazują wtedy ustawienia tego trybu; zmieniona wartość działa **tylko w tym trybie** (● oznacza różnicę, ↺ wraca do Standard). **Gotowe** na banerze kończy edycję.
4. Opcjonalnie: nadaj trybowi **harmonogram** (jego przegląd), wtedy przełącza się sam.

**Pigułka trybu** obok tytułu strony otwiera ustawienia trybu z każdego obszaru; nie włącza go.

Nazwa, ikona, kolor i harmonogram obowiązują dla wszystkich wyświetlaczy; co tryb zmienia i przełączanie działa osobno dla każdego wyświetlacza. Przycisk kopiowania na banerze przenosi tryb na inne wyświetlacze.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| ciemno i cicho w nocy | *Sen* z harmonogramem, np. 22:00–07:00 |
| bez banerów podczas filmu | *Nie przeszkadzać* na 3 godziny (*Przegląd › Bieżąca › Na pewien czas*) |
| ciemny wyświetlacz w sypialni, gdy idę spać | automatyzacja z `hapanel.set_mode` (przykład niżej) |
| żeby minutnik w *Sen* był cichy | w *Sen*: **Minutniki dzwonią na** *Nigdzie* (karta *Minutnik · Dzwonienie*, wiersz *Dzwoni na*) |
| widzieć aktywny tryb na wygaszaczu | *Minutniki i aktywności na żywo* › *W wygaszaczu* › **Ikona trybu** |

## Przełączanie trybu

- **Przegląd › Bieżąca**: *Tryb*, opcjonalnie *Na pewien czas* (1, 3 lub 8 godzin, potem powrót do Standard).
- **Na wyświetlaczu**: strona ustawień › Ekran › Tryb albo przycisk/gest z *Tryb*.
- **Encja**: wybór *Tryb* wyświetlacza, np. w dashboardzie.
- **Harmonogram**: pomocnik Harmonogram przy trybie; początek bloku włącza tryb, koniec wraca do Standard.
- **Automatyzacja**:

```yaml
action: hapanel.set_mode
data:
  area_id: sypialnia
  mode: Sen          # nazwa lub id trybu, "Standard" przełącza z powrotem
  duration: "08:00:00" # opcjonalnie; albo until: "2026-12-14 07:00:00"
```

## Szczegóły

<a id="more"></a>
<details>
<summary>Co pokazują wiersze, „Więcej ustawień trybu”</summary>

![Ustawienia trybu Sen](../images/wiki/modes-layer.pl.jpg)

| Wiersz pokazuje | Znaczenie |
|---|---|
| ● i ↺ | tryb ustawia własną wartość |
| *jak Standard* | tryb nie zmienia tego ustawienia |
| *wszystkie tryby* | żaden tryb nie może tego zmienić; zmiana obowiązuje wszędzie |

**Przegląd** trybu zawiera nazwę, ikonę, kolor, harmonogram, *Usuń tryb* i listę wszystkich różnic. Ustawienia trybu bez własnego wiersza w obszarze (np. *Powiadomienia wyciszone* albo ustawienia wygaszacza, gdy w Standard jest wyłączony) są na karcie **Więcej ustawień trybu**.

</details>

<details>
<summary>Co może zmienić tryb</summary>

| Obszar | Ustawienia |
|---|---|
| Ekran | jasność, automatyczna jasność, automatyczne wyłączanie i czas, budzenie dotykiem/zbliżeniem, widok startowy |
| Wygaszacz ekranu | wł./wył., zawartość, czas, jasność, zmiana obrazu, efekty pogody |
| Powiadomienia | akcja, wyciszenie, plakietki na żywo, plakietki na żywo w wygaszaczu |
| Dźwięk i głos | dźwięk dotyku, asystent głosowy, słowo aktywujące, dźwięk słowa aktywującego, dźwięk po wypowiedzi, głos wstrzymany, minutniki dzwonią na |
| Wygląd | jasny/ciemny, motyw, pasek tytułu, dashboard |
| Obecność | co robi ekran, gdy ktoś przychodzi lub wychodzi |

Przyciski i gesty są takie same w każdym trybie.

**Głos wstrzymany** zamiast *asystent głosowy wył.*: wyświetlacz nie słucha, nie gra dźwięku i nie świeci, ale satelita i urządzenie ESPHome zostają, wznowienie nie wymaga konfiguracji. Komunikaty i minutniki działają dalej. *Nie przeszkadzać* i *Sen* z tego korzystają.

**Minutniki dzwonią w każdym trybie**, jak budzik: zakończony minutnik dzwoni i budzi wyświetlacz także przy wyciszonych powiadomieniach, tak jak ustawiono w *Dzwoni na*. Domyślnie *Nie przeszkadzać* i *Sen* niczego tu nie zmieniają. **Minutniki dzwonią na** dla każdego trybu, tymi samymi pojęciami co karta *Minutnik · Dzwonienie*: *Nigdzie* (wyświetlacz i głośnik cicho, powiadomienie i tak się pojawi), *Wyświetlacz* (głośnik milczy), *Głośnik* lub *Oba*. Po zakończeniu trybu znów obowiązuje ustawienie z *Standard*, z wybranym dzwonkiem. Tryby z 3.2.8b1–rc4 z *Dźwięk końca minutnika: wył.* nadal działają i wyciszają tylko wyświetlacz.

</details>
