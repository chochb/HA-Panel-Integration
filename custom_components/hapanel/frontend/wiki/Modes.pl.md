# Tryby

Tryb to **zestaw ustawień** przełączany jednym dotknięciem, jak Skupienie w iOS: *Nie przeszkadzać* wycisza powiadomienia i dźwięk dotyku oraz wstrzymuje głos, *Sen* robi wyświetlacz ciemnym i cichym. Tryb zapisuje tylko to, co **różni się od Standard**; powrót do Standard przywraca wszystko.

![Tryb i użytkownik na wyświetlaczu](../images/wiki/a/a-modes.webp)

1. Koło pokazuje tryb (kolorowy pierścień z małym symbolem) i użytkownika (obraz w środku), tu w wygaszaczu jako pole układu.
2. Dotknięcie otwiera *Tryb i użytkownik*: od razu wybierz tryb lub użytkownika.

## Konfiguracja

![Obszar Użytkownicy i tryby w HA Panel](../images/wiki/modes-setup.pl.jpg)

1. **HA Panel** › wyświetlacz › **Użytkownicy i tryby** (w *Funkcje*), karty *Bieżąca*, *Tryby* i *Przełącz*. *Bieżąca* jest też w *Przeglądzie*.
2. **Bieżąca**: od razu zmień aktywny tryb, opcjonalnie *Powrót do Standard* za 1, 3 lub 8 godzin (inne sposoby niżej).
3. **Tryby**: **Edytuj** przy trybie lub **＋ Nowy tryb**. Jego okno pokazuje *Ogólne* (nazwa, ikona, kolor), *Włączaj automatycznie* (harmonogram) i *Inaczej niż Standard*: wszystko, co tryb ustawia inaczej na tym wyświetlaczu (↺ = jak Standard). Ustawienia są pogrupowane według obszarów; każda grupa pokazuje *x z y inne niż Standard* i się rozwija. Zaznaczenie dodaje ustawienie do trybu, odznaczenie je usuwa.
4. Opcjonalnie: **Edytuj w obszarach** pokazuje wszystkie obszary z wartościami tego trybu; zmieniona wartość działa **tylko w tym trybie** (● oznacza różnicę). **Gotowe** na pasku kończy edycję.

**Symbol przełączania** w nagłówku (na lewo od książki wiki) prowadzi tam z każdego obszaru: wybierz tryb lub użytkownika, aby zobaczyć i zmienić jego wartości. Niczego nie włącza.

Nazwa, ikona, kolor i harmonogram obowiązują dla wszystkich wyświetlaczy; co tryb zmienia i przełączanie działa osobno dla każdego wyświetlacza. Przycisk kopiowania w oknie trybu przenosi go na inne wyświetlacze.

## Typowe przypadki

| Chcę … | Ustawienie |
|---|---|
| ciemno i cicho w nocy | *Sen* z harmonogramem, np. 22:00–07:00 |
| bez banerów podczas filmu | *Nie przeszkadzać* na 3 godziny (*Przegląd › Bieżąca › Powrót do Standard*) |
| ciemny wyświetlacz w sypialni, gdy idę spać | automatyzacja z `hapanel.set_mode` (przykład niżej) |
| żeby minutnik w *Sen* był cichy | w *Sen*: **Dzwoni na** *Nigdzie* (karta *Minutnik · Dzwonienie*) |
| widzieć aktywny tryb na wygaszaczu | *Wygaszacz ekranu* › *Zawartość* › *Aktywności na żywo* › **Ikona trybu** |

## Szczegóły

<details><summary>Przełączanie trybu</summary>
<a id="switch"></a>

- **Użytkownicy i tryby › Bieżąca** (także *Przegląd*): *Aktywny tryb*, opcjonalnie *Powrót do Standard* za 1, 3 lub 8 godzin.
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

</details>

<details><summary>Użytkownicy</summary>
<a id="users"></a>

**Użytkownik** to, jak tryb, warstwa nad *Standardem*, ale dla osoby: własny pulpit, motyw, zdjęcia wygaszacza, odtwarzanie, kalendarze i listy zadań w wygaszaczu, potok głosowy i dźwięki. **Pierwszeństwo: Standard < Użytkownik < Tryb**, więc tryb wygrywa (np. *Sen* pozostaje ciemny). **Brak użytkownika** to standard: obowiązują ustawienia ekranu. Gościa utwórz w razie potrzeby jako osobnego użytkownika.

![Karty Użytkownik, Na wyświetlaczu i Przełącz](../images/wiki/users-setup.pl.jpg)

1. **Użytkownicy i tryby** › karta **Użytkownik**: **Osoby z Home Assistant** przejmuje zdjęcie i nazwę osób, **＋ Nowy użytkownik** tworzy użytkownika bez osoby. **Edytuj** otwiera jego okno jak przy trybie. *Ogólne › Obraz*: domyślnie obraz osoby z Home Assistant, ewentualnie **Własny** (przesłać) lub tylko **Ikona**. *Zakończ użytkownika*: *Nigdy*, *Po wygaszaczu* (wygaszacz pokazuje jeszcze zdjęcia i terminy użytkownika, po wybudzeniu żaden użytkownik nie jest już aktywny) lub *Gdy nikogo nie ma* (wymaga obecności w *Sprzęt i obecność*).
2. **Na wyświetlaczu** (karta): Karty **Dashboard**, **Wygaszacz ekranu** i **Wygaszacz muzyki**, każda z *Pokaż*, *Pokaż jako* **Koło** (zdjęcie użytkownika z pierścieniem w kolorze trybu i małym symbolem trybu) lub **Plakietka** (stoi pierwsza w pasku plakietek jak plakietka na żywo, bez własnej pozycji), *Pokazuje* (*Tryb*, *Użytkownik* lub *Oba*; symbol pojawia się tylko, gdy wybrano tryb lub użytkownika), *Także bez trybu i użytkownika* (pokazuje go zawsze), *Pozycja* (siatka 9 pól; w wygaszaczu muzyki bez środka, tam jest okładka), *Umiejscowienie* (*Na krawędzi*/*Na obrazie*), *Rozmiar* i *Dotknięcie* (*Wybór*: lista trybów i użytkowników, *Przełączanie*, *Nic*). W wygaszaczu przy *Na obrazie* koło jest polem układu (niczego nie zasłania), przy *Na krawędzi* stoi tuż przy krawędzi ekranu, a pole zostaje wolne. W wygaszaczu muzyki (widok *„Teraz gra”*, domyślnie wyłączony) zegar, pogoda, okładka i plakietki na żywo robią miejsce dla koła. Przy *Plakietka* nie ma *Pozycji*, *Umiejscowienia* ani *Rozmiaru*. W obszarze Wygaszacz ekranu wiersze *Zawartość › Tryb i użytkownik* oraz *Odtwarzanie › Duży widok › Tryb i użytkownik* pokazują tylko stan; *Zmień* otwiera tu właściwą kartę. **Przenieś na** kopiuje ustawienia otwartej karty na inną kartę lub na *Oba*; jeśli skopiowana pozycja to środek, wygaszacz muzyki zachowuje swoją. Wymaga aplikacji 3.4.10b1 lub nowszej (starsze aplikacje używają wszędzie *Pokaż jako*, *Pokazuje* i *Także bez trybu i użytkownika* z karty *Dashboard*).
3. **Przełącz** (karta ze wszystkimi sposobami): karta *Bieżąca* › *Użytkownik* (też *Przegląd › Bieżąca › Aktywny użytkownik*), encja *Użytkownik* ekranu, akcja `hapanel.set_person` (`person`: nazwa lub ID, `none` = brak użytkownika), na ekranie przez symbol lub klawisz/gest „Zmień użytkownika”.

Zmiana na użytkownika z **większymi uprawnieniami** (dostęp do ustawień) wymaga PIN-u ustawień.

W trybie lub u użytkownika obszary pokazują wszystkie wiersze jak zwykle; czego nie może zmienić, jest **zablokowane** (wyblakłe, z 🔒 za nazwą; podpowiedź mówi *Obowiązuje w każdym trybie, zmiana w Standard.* lub *Obowiązuje dla wszystkich użytkowników, zmiana w Standard.*). Karta *Więcej ustawień* wymienia wartości, które tryb lub użytkownik zmienia, a które nie mają wiersza na stronie. W oknie trybu otwarta jest zawsze tylko jedna sekcja. W wygaszaczu *Zegar*, *Odtwarzanie* i *Terminy i zadania* wyglądają jak w Standard; *Edytuj* otwiera to samo okno ze stylem zegara, odtwarzaczami, kalendarzami i listami trybu lub użytkownika, reszta jest tam zablokowana. Jeśli w *Standard* zmienisz wiersz, który ustawia tryb lub użytkownik, zmiana działa od razu i potem zostaje jako Standard; uwaga pod wierszem mówi, co ustawia aktywny tryb lub użytkownik.

</details>

<a id="more"></a>
<details>
<summary>Co pokazują wiersze</summary>

![Ustawienia trybu Sen](../images/wiki/modes-layer.pl.jpg)

1. **Pasek**: edytujesz ten tryb; **Gotowe** go opuszcza.
2. **●** i *Domyślnie: …*: tryb ustawia tu własną wartość.
3. **🔒** przy obszarze lub wierszu: żaden tryb tego nie zmienia.

| Wiersz pokazuje | Znaczenie |
|---|---|
| ● i *Standard: …* | tryb ustawia własną wartość; pod spodem wartość Standard |
| nic pod nazwą | żaden tryb nie może tego zmienić; zmiana obowiązuje wszędzie |

Ustawienia trybu bez własnego wiersza w obszarze (np. *Powiadomienia wyciszone* albo ustawienia wygaszacza, gdy w Standard jest wyłączony) ustawiasz w oknie trybu w *Inaczej niż Standard* (zaznacz je).

</details>

<details>
<summary>Co może zmienić tryb</summary>

| Obszar | Ustawienia |
|---|---|
| Dashboard i wygląd | dashboard, pasek tytułu, zoom, motyw, jasny/ciemny, przycisk wstecz, większy obszar dotyku |
| Ekran | wygaszacz po, wyłączanie ekranu, budzenie dotykiem/zbliżeniem/powiadomieniem, obecność, po wybudzeniu, stała/automatyczna jasność, jasność, jasność w wygaszaczu |
| Wygaszacz ekranu | wł./wył., tło, animowana pogoda, źródło zdjęć, zmiana obrazu, strona dashboardu, zegar, odtwarzacz |
| Minutnik | powiadomienie/świecąca ramka na końcu, dzwoni na, dzwonek, czas, głośność, dzwoń tylko, gdy ktoś jest |
| Aktywności na żywo i plakietki | na żywo wł./wył., pokaż jako, tylko gdy ktoś jest, powiadomienia wyciszone |
| Asystent głosowy | wstrzymany, słowo aktywujące i drugie słowo, czułość, dźwięki, sygnał wizualny, wyjście na głośnik i głośność |
| Termostat | tryb pracy (harmonogram, komfort, eko …), temperatura komfortowa |
| System | dostęp do ustawień |

Przyciski i gesty są takie same w każdym trybie.

**Głos wstrzymany** zamiast *asystent głosowy wył.*: wyświetlacz nie słucha, nie gra dźwięku i nie świeci, ale satelita i urządzenie ESPHome zostają, wznowienie nie wymaga konfiguracji. Komunikaty i minutniki działają dalej. *Nie przeszkadzać* i *Sen* z tego korzystają.

**Minutniki dzwonią w każdym trybie**, jak budzik: zakończony minutnik dzwoni i budzi wyświetlacz także przy wyciszonych powiadomieniach, tak jak ustawiono w *Dzwoni na*. Domyślnie *Nie przeszkadzać* i *Sen* niczego tu nie zmieniają. W karcie *Minutnik · Dzwonienie* tryb może inaczej ustawić **Dzwoni na** (*Nigdzie*: wyświetlacz i głośnik cicho, powiadomienie i tak się pojawi; *Wyświetlacz*: głośnik milczy; *Głośnik*; *Oba*), **Dzwonek**, **Czas dzwonienia** i **Głośność dzwonka**, np. *Sen*: ciszej i krótko. W trybie te wiersze wyglądają jak w *Standard*, z ● i ↺. Po zakończeniu trybu znów obowiązuje *Standard*.

</details>
