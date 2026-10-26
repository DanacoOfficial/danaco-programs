---
skill: fontforge
danaco-id: danaco-id-0557
program: fontforge
plik: references/kroje-pochodne-i-glify-wlasne.md
temat: "Krój pochodny dla marki i znak marki jako glif: koncepcja, wariant z pochyleniem i zwężeniem, glif z SVG, ocena obrazem, granice zmiany grubości"
---

# Kroje pochodne i glify własne

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy z gotowego kroju trzeba zrobić krój marki (pochylony, zwężony, z własnym znakiem)
albo dodać do fontu znak firmowy lub ikonę jako zwykły glif, który da się wpisać z klawiatury i kolorować tekstem.

## Koncepcja przed zmianą

Krój pochodny ma sens, gdy jedna cecha wyróżnia markę, a reszta zostaje czytelna. Przed edycją:

1. **Jedna idea.** Pochylenie dla ruchu, zwężenie dla gęstego układu tytułów, własny znak dla rozpoznawalności.
   Trzy zmiany naraz zamazują charakter kroju wyjściowego.
2. **Krój wyjściowy dobrany do idei**, nie do dostępności: geometryczny znosi pochylenie, kontrastowy z szeryfem
   traci proporcje przy zwężeniu.
3. **Test koncepcji na próbce.** `scripts/podglad-kroju.sh` rysuje polskie znaki, cyfry i znak własny; porównaj
   obraz z krojem wyjściowym na tym samym rozmiarze.
4. **Pokrycie po edycji.** `scripts/kontrola_kroju.py` — braki znaków polskich i błędy konturów.

Banały do ominięcia: automatyczne pochylenie „na kursywę” bez korekty kształtów, zwężenie wszystkich liter o ten sam
współczynnik bez sprawdzenia odstępów, znak firmowy wstawiony bez dopasowania wysokości do liter.

## Wariant kroju

```bash
fontforge -lang=py -script $SKILL_DIR/scripts/wariant-kroju.py Kroj.otf Wariant.otf --pochylenie 10 --szerokosc 0.88 --nazwa "Moja Rodzina" 2>/dev/null
```

Skrypt przekształca wszystkie glify (skala w poziomie, skos), ustawia kąt kursywy w metadanych i nazwę rodziny,
a po przekształceniu zaokrągla współrzędne, dodaje ekstrema i usuwa nakładanie konturów. Zmierzone na Satoshi
Bold (504 glify): pochylenie 10° i szerokość ×0,88 dały krój bez błędów konturów i z pełnym zestawem polskich
znaków; oko potwierdza proporcje na próbce (litery węższe, skos spójny, akcenty nad literami).

Granice:
- **Kerning nie jest skalowany** razem z szerokością; przy zwężeniu poniżej 0,85 popraw odstępy par lub zostaw wartość bliską 1.
- **Zmiana grubości (`--grubosc`) psuje kontury**: Satoshi Bold +12 dał 51 glifów z samoprzecięciami i 130 bez ekstremów
  (oryginał: 0 i 35), mimo czyszczenia. Do zmiany grubości używaj kroju zmiennego i `fonttools` albo osobnej grubości kroju;
  `--grubosc` zostaw na drobne poprawki (do ±4) i sprawdź `kontrola_kroju.py`.
- Nazwa rodziny w pliku zmienia się, więc sprawdź, czy wariant nie koliduje z zainstalowanym krojem źródłowym.

## Znak marki jako glif

```bash
fontforge -lang=py -c "import fontforge,sys; f=fontforge.open(sys.argv[1]); f['N'].export('znak.svg')" Kroj.otf 2>/dev/null
fontforge -lang=py -script $SKILL_DIR/scripts/glif-z-svg.py Wariant.otf Wynik.otf znak.svg --kod E000 --nazwa znak_marki --wysokosc 700 2>/dev/null
```

Skrypt wczytuje kontur z SVG do nowego glifu w obszarze prywatnym Unicode (domyślnie U+E000), skaluje do wysokości
w jednostkach em, ustawia odstępy po bokach, scala nakładające się kontury i prostuje kierunek. Znak wpisujesz w tekst
znakiem U+E000; w CSS jest zwykłym tekstem, więc przyjmuje kolor i rozmiar otoczenia. Wysokość `--wysokosc` dobierz do
wysokości wersalików kroju (zwykle 700 przy em 1000), żeby znak nie odstawał od liter.

SVG z jednej ścieżki wektorowej działa najlepiej; obrysy (stroke) zamień wcześniej na wypełnione kontury, a tekst na krzywe.
Znak z wieloma kolorami nie zmieści się w glifie jednobarwnym.

## Ocena obrazem

`bash $SKILL_DIR/scripts/podglad-kroju.sh Wynik.otf probka.png 64 "$(printf '\xee\x80\x80')"` — znak U+E000 jako dodatkowy tekst.
Obejrzyj: czy skos jest wspólny dla liter i cyfr, czy akcenty polskich liter nie dotykają sąsiadów, czy znak marki
ma wagę (grubość kreski) liter obok, czy wysokość znaku zgadza się z wersalikami. Wada widoczna na obrazie wymaga poprawki
w skrypcie lub ręcznie, zanim krój trafi do projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontforge` · danaco-id-0557 · plik `references/kroje-pochodne-i-glify-wlasne.md`
