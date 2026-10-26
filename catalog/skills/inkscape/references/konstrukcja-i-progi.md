---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/konstrukcja-i-progi.md
temat: "Konstrukcja geometryczna znaku: siatka, relacje, korekta optyczna, progi liczbowe"
---

# Konstrukcja geometryczna znaku

## Kiedy czytać ten plik

Gdy koncepcja jest wybrana i trzeba zbudować sygnet w SVG tak, żeby był spójny, odtwarzalny i czytelny w 16 px. Skrypt `scripts/konstrukcja-luku.py` jest działającym szkieletem tej metody.

## Zasada: relacje, nie współrzędne

Znak zbudowany „na oko” ma wymiary losowe: grubość 11,3, odstęp 7,9. Znak zbudowany z relacji ma kilka liczb źródłowych, a reszta z nich wynika. Wzorzec Nexusa (siatka 96 x 96 j., kafel 84 x 84 j.): grubość łuku 12; promień światła 13; **średnica punktu 13 = promień światła**; **odstęp punkt-łuk 6,5 = promień punktu**; długość nogi 22 = oś łuku 19 + 3; udział znaku w kaflu 59,5%. Z tych relacji grafik odtwarza znak cyrklem i bez pytań.

Reguły do przeniesienia:

1. Wybierz jedną grubość kreski i użyj jej wszędzie (u Nexusa 12 j. = 12,5% pola siatki). Dwie grubości tylko świadomie i w stosunku co najmniej 1,5:1, inaczej wygląda to na błąd.
2. Każdy odstęp wyrażaj w jednostce już obecnej w znaku (promień punktu, grubość kreski), nie w nowej liczbie.
3. Elementy o wspólnym znaczeniu mają wspólny środek (punkt i łuk: (48; 47)); wspólny środek jest ważniejszy od symetrii względem kafla. Środek znaku podnieś o 1–2% wysokości nad środek kafla (u Nexusa o 1 j. z 84), bo masa leży wyżej.
4. Zakończenia kresek: półkoliste (`r = grubość / 2`) dają miękki charakter i nie psują się w małym rozmiarze; ostre narożniki wymagają świadomego wyboru.
5. Odstęp między figurami co najmniej równy grubości kreski / 2 (u Nexusa 6,5 przy kresce 12). Mniejszy zlewa się w 32 px.
6. Figur w sygnecie: 2–3. Powyżej sześciu elementów `test-znaku.py` zgłasza „elementy” i odpada (próg 6).

## Przebieg konstrukcji w Inkscape bez okna

```bash
# 1. wygeneruj wariant z parametrów i sprawdź relacje (kod 1 = poza tolerancją 8%)
python3 $SKILL_DIR/scripts/konstrukcja-luku.py wy --grubosc 12 --punkt 6.5
# 2. zmierz geometrię silnikiem: id,x,y,szer,wys; obrys znaku ma wynikać z założeń
inkscape wy/wariant-2-srodek.svg --query-all 2>/dev/null
# oczekiwane obrys: path1,23,22,50,53 (50 x 53 j.), circle1 środek 48;47
```

`--query-all` jest kontrolą konstrukcji, nie ozdobą: obrys 50 x 53 oznacza, że łuk R 25 stoi na nogach do y 75. Jeśli wymiar odbiega, znak ma wadę (np. noga o 0,5 dłuższa), której oko nie zauważy, a drukarnia tak.

## Korekta optyczna (ręcznie wyliczana, nie „na oko”)

| Zjawisko | Korekta | Próg |
|---|---|---|
| koło wydaje się mniejsze od kwadratu o tej samej szerokości | koło większe o 3–6% (tu: punkt r 6,5 przy świetle 13 daje relację 1:1, bez dodatku) | nie dodawaj więcej niż 6% |
| pionowa kreska wydaje się grubsza od poziomej | poziome pogrub o 3–5% | dotyczy kreski poniżej 1/8 pola |
| znak w środku geometrycznym wygląda za nisko | podnieś o 1–2% wysokości | maks. 3% |
| ostre styki figur w gradiencie | zaokrąglij lub rozsuń o grubość/2 | — |

## Rysunek 16 px jest osobny (zmierzone)

Pomniejszenie sygnetu do 16 px daje kreski na ułamkach piksela: szara plama. Nexus ma osobne rysunki dla 16 i 32 px: kafel wypełnia całe pole, krawędzie nóg i punktu leżą na pełnych pikselach, łuk i punkt względnie większe, bez blasku. Pomiar na tej konstrukcji (znak bez kafla na ciemnym tle, `python-ocena test-znaku.py`):

| Rysunek | iou_16 | werdykt |
|---|---|---|
| sygnet 96 j. pomniejszony, kreska 12 j. | 0,78 | odpada (próg 0,80) |
| ten sam, kreska 10 / 14 / 16 j. | 0,81 / 0,80 / 0,77 | przypadkowo; zgodność zależy od fazy pikseli, nie od grubości |
| rysunek na siatce 16 px (osie 4 i 12, kreska 2 px, punkt 4 px) — `assets/luk-16-na-siatce.svg` | **0,86** | zalicza |

Wniosek, który zmienia postępowanie: gdy `iou_16` jest w przedziale 0,75-0,85, **nie pogrubiaj znaku**, tylko przerysuj 16 px na pełnych pikselach (kreska 2 px, krawędzie na całkowitych współrzędnych, viewBox 0 0 16 16). Reguła Nexusa dla favicon 16: kreska 2 px na dwóch pełnych pikselach, odstęp 1 px, punkt 4 px; dla 32: kreska 5 px (nie 4, bo 4 rozmywa się na 3 pikselach).

## Progi (zbiorczo)

| Miara | Próg | Skąd |
|---|---|---|
| najcieńsza kreska po zmniejszeniu do 16 px | co najmniej 1,5 px (cel 2) | `plansza-wariantow.py` (5. percentyl grubości szkieletu) |
| `iou_16` sylwetki | co najmniej 0,80 | `python-ocena test-znaku.py` |
| kontrast brzegu znaku z tłem | co najmniej 3:1 | tamże; biały znak na gradiencie Nexusa daje 2,95-3,28, czyli na granicy: znak na gradiencie wymaga najciemniejszego fragmentu pod znakiem |
| liczba elementów | najwyżej 6 | tamże |
| zgubione elementy w 32 px | 0 | tamże |
| liczba barw w znaku | najwyżej 4 (cel 1-2) | tamże |
| wypełnienie favicon-16 | 15-70% pikseli pełnych | `scripts/zestaw-logo.sh` |
| pole ochronne wokół układu | 1/4 boku kafla z każdej strony (Nexus: 21 j. przy kaflu 84 j.) | `LOGO_CONCEPTS.md` rozdz. 9 |
| rozmiar minimalny sygnetu | 24 px na ekranie (poniżej rysunek 16/32 px), 6 mm w druku; logo poziome 20 px wysokości, 25 mm szerokości w druku | tamże |
| znak w kaflu ikony aplikacji | 55-65% szerokości kafla | Nexus 59,5%; maskable 80% strefy bezpiecznej |

Ocena kolorów palety (daltonizm, ΔE): `python-ocena paleta-cvd.py "#hex" …` — progi w paczce `python-ocena` (ΔE co najmniej 10 dobre, poniżej 7 odpada). Nie powtarzaj tych skryptów tutaj, wywołuj je.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/konstrukcja-i-progi.md`
