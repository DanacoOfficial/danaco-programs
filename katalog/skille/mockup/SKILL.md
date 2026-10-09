---
name: mockup
description: "Biblioteka scen mockupów na silniku BlenderProc (zasoby/sceny-mockupow): grafika klienta nałożona na nośnik z folią i tłoczeniem, blat z tekstury PBR, render PNG bez okna; obecnie scena wizytówki. Sięgaj po ten skill, gdy zlecenie dotyczy wizytówki klienta z folią i tłoczeniem, planszy prezentacji identyfikacji wizualnej, gotowego mockupu bez pisania kodu albo gdy kolor marki w prezentacji ma pozostać wierny księdze znaku (opcje --widok i --ekspozycja). Nie używaj go do mockupów innych nośników niż wizytówka (własna scena w blenderproc lub blender-produkt) ani do serii danych syntetycznych z mapami głębi."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program mockup (sceny): własność Danaco; silnik BlenderProc: GPL-3.0; Blender 4.2.1: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0022
  program: mockup
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "BlenderProc 2.8.0"
---

# mockup — wizytówka klienta z folią i tłoczeniem na blacie

## 1. Do czego służy i kiedy po niego sięgnąć

Polecenie `mockup` uruchamia gotowe sceny mockupów zbudowane na silniku `blenderproc` (własny Blender
4.2.1, Cycles na CPU, bez okna). Grafika klienta jest nakładana na nośnik z folią i tłoczeniem, który leży
na blacie z tekstury PBR; wynikiem jest obraz PNG. Nie trzeba pisać kodu: scenę wybiera się nazwą, a
wejścia podaje opcjami. Obecnie biblioteka zawiera jedną scenę: `wizytowka`.

Użyj `mockup`, gdy:

- trzeba pokazać wizytówkę klienta z folią (złotą, srebrną, miedzianą lub w dowolnym kolorze) i
  tłoczeniem;
- potrzebna jest plansza prezentacji identyfikacji wizualnej z wizytówką;
- kolor marki w prezentacji ma być zgodny z księgą znaku.

Nie używaj `mockup`, gdy:

- nośnik jest inny niż wizytówka — wtedy własna scena w `blenderproc` albo `blender-produkt`;
- potrzebna jest seria renderów w jednym przebiegu albo dane syntetyczne z mapami — `blenderproc`;
- trzeba wygenerować mapę normalnych z maski — to zadanie programu `deepbump`, a `mockup` ją tylko
  przyjmuje.

Powiązane programy: `blenderproc` (silnik), `deepbump` (mapa normalnych), `logo3d`.

## 2. Instalacja i ścieżki

- Polecenie: `/danaco-nexus/danaco-programs/bin/mockup`. Zależności: `blenderproc` i `deepbump`.
- Scena wizytówki: `/danaco-nexus/danaco-programs/zasoby/sceny-mockupow/sceny/wizytowka.py`.
- Przykładowe wejścia: `/danaco-nexus/danaco-programs/zasoby/sceny-mockupow/przyklady/wizytowka/` (`front.png`,
  `tyl.png`, `folia.png`, `normal.png`).
- Tekstury blatu: `/danaco-nexus/danaco-programs/zasoby/3d/ambientcg` (CC0).
- Programy Danaco działają na danaco-nexus. Z innych serwerów używaj narzędzia `uruchom` serwera MCP
  `danaco-programy`.

## 3. Składnia

```bash
mockup                                              # lista scen (bez Blendera)
mockup wizytowka --help                             # opcje sceny (bez Blendera)
mockup wizytowka --front front.png -o wynik.png     # najprostszy render
mockup wizytowka --front front.png --folia maska.png --normal normal.png -o wynik.png
```

Wymagana jest jedna opcja: `--front`. Reszta ma wartości domyślne. Najważniejsze opcje:

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `--front` | grafika przodu, proporcje 85:55 (1700×1100 px odpowiada 508 ppi) | wymagana |
| `--tyl` | druga karta w kadrze | brak |
| `--folia` | maska folii: biel to folia, czerń papier | brak |
| `--normal` | mapa normalnych tłoczenia, działa tylko pod folią | brak |
| `--blat` | katalog z `zasoby/3d/ambientcg` albo `jasny` | `Concrete025` |
| `--kolor-folii` | `zloto`, `srebro`, `miedz` albo `#RRGGBB` | `zloto` |
| `--widok`, `--ekspozycja` | transformacja widoku i korekta EV | `Filmic`, 0 |
| `--szer`, `--wys`, `--probki`, `--kat` | rozdzielczość, próbki, kąt kamery | 1600×1067, 96, 35 |

Pełny opis każdej opcji i zależności: `references/opcje-sceny-wizytowka.md`.

Wywołuj `mockup` z `env -u DISPLAY` (współdzielony ekran `:99` bywa zawieszony), a ciężki render z
`nice -n 19`.

## 4. Najważniejsze zasady pracy

1. **Wejścia decydują o jakości.** Front w proporcji 85:55, bez spadów; maska folii z czystej bieli i czerni,
   spasowana z grafiką; mapa normalnych z maski, nie z kolorowej grafiki. Szczegóły:
   `references/przygotowanie-wejsc.md`.
2. **Najpierw podgląd.** `mockup wizytowka --front front.png --probki 24 --szer 800 --wys 533` renderuje
   około 1 s; kadr i kolor ustalaj tam, pełny render uruchom raz.
3. **Kolor marki wymaga jawnych opcji.** Domyślny `Filmic` różowi czerwień. Wierny kolor daje
   `--widok Standard --ekspozycja -2.5` w scenie wizytówki; papier ma wtedy około `#D0`–`#E0`.
   Pomiary: `references/kolor-i-ekspozycja.md`.
4. **Literówka w `--blat` nie zgłasza błędu** — dostajesz płaski jasny blat. Nazwę sprawdź poleceniem
   `ls /danaco-nexus/danaco-programs/zasoby/3d/ambientcg`.
5. **`--normal` bez `--folia` nie daje efektu.** Podawaj je razem.
6. **Złota folia na białym papierze** ma mały kontrast; pokaż ją pod kątem `--kat 45`–`55`.

## 5. Przepisy

Podgląd kompozycji z wejściami testowymi:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --probki 24 --szer 800 --wys 533 -o podglad.png
test -s podglad.png && echo plik-utworzony
magick identify -format '%wx%h\n' podglad.png
# oczekiwane: plik-utworzony
# oczekiwane: 800x533
```

Karta z tyłem i folią w wybranym kolorze, bez tłoczenia:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --tyl tyl.png --folia folia.png --kolor-folii "#C9A227" --probki 24 --szer 800 --wys 533 -o z-folia.png
test -s z-folia.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Wierny kolor marki (Standard i ujemna ekspozycja):

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --widok Standard --ekspozycja -2.5 --probki 24 --szer 800 --wys 533 -o wierny.png
test -s wierny.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Biblioteka odpowiada bez uruchamiania Blendera:

```bash przepis
mockup 2>&1 | grep -q wizytowka && echo scena-wizytowka-na-liscie
# oczekiwane: scena-wizytowka-na-liscie
```

Pełny render z tłoczeniem i blatem drewnianym:

```bash przepis-bez-uruchomienia
# powód: wymaga wejść z katalogu zasobów serwera, programu deepbump i tekstury blatu Wood049 z ambientcg
P=/danaco-nexus/danaco-programs/zasoby/sceny-mockupow/przyklady/wizytowka
ls /danaco-nexus/danaco-programs/zasoby/3d/ambientcg | grep -i wood
env -u DISPLAY nice -n 19 mockup wizytowka --front $P/front.png --tyl $P/tyl.png --folia $P/folia.png \
  --normal $P/normal.png --kolor-folii "#C9A227" --blat Wood049 -o pelny.png
```

Przepisy z opcją `--kat` i generowaniem maski są w plikach `references/opcje-sceny-wizytowka.md` i
`references/przygotowanie-wejsc.md`.

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolor marki różowieje | domyślny `Filmic` | `--widok Standard --ekspozycja -2.5` |
| papier biały, tekst rozmyty | przepalenie przy `Standard` | obniż `--ekspozycja` |
| płaski jasny blat | literówka w `--blat` | sprawdź nazwę w `ambientcg` |
| tłoczenie na całej karcie | mapa normalnych z kolorowej grafiki | mapa z maski folii |
| brak tłoczenia | `--normal` bez `--folia` | podaj obie opcje |
| tekst nieostry | za mały front | front 1700×1100 przy 1600 px, 3400×2200 przy 3200 px |

Pełna tablica objawów i pomiary czasu: `references/kontrola-wyniku-i-pulapki.md`. Wymiary grafiki muszą
odpowiadać formatowi nośnika z marginesem spadu przy źródle: spady odcina się przed użyciem.

## 7. Weryfikacja wyniku

- Plik PNG istnieje, nie jest pusty i ma oczekiwane wymiary (`magick identify -format '%wx%h\n' wynik.png`).
- Kolor: pipeta `magick wynik.png -format '%[hex:p{X,Y}]' info:` na bloku koloru i na papierze; papier nie
  może mieć 255/255/255 na dużej powierzchni.
- Tekst najmniejszy czytelny w powiększeniu 100%, blat z teksturą, brak plam szumu na folii.

## 8. Mapa efektów: czego chcesz i której opcji użyć

Tabela odwraca perspektywę opcji: od efektu, który ma być widoczny na obrazie, do ustawienia, które go daje.

| Efekt na obrazie | Opcja lub plik | Uwaga |
|---|---|---|
| widoczny przód wizytówki | `--front` | jedyna wymagana opcja |
| widoczny także tył | `--tyl` | druga karta zmienia kompozycję kadru |
| błyszcząca folia na wybranych elementach | `--folia` | biel maski to folia, czerń to papier |
| złota folia | `--kolor-folii zloto` | wartość domyślna |
| srebrna folia | `--kolor-folii srebro` | |
| miedziana folia | `--kolor-folii miedz` | |
| folia w kolorze z księgi znaku | `--kolor-folii "#RRGGBB"` | wartość szesnastkowa w cudzysłowie |
| wypukłe tłoczenie | `--normal` razem z `--folia` | mapa normalnych z maski, nie z grafiki |
| tekstura blatu | `--blat NazwaKatalogu` | katalog z `zasoby/3d/ambientcg` |
| jasny blat bez tekstury | `--blat jasny` | |
| inny kąt patrzenia | `--kat` | wartość w stopniach od pionu, domyślnie 35 |
| większy obraz | `--szer` i `--wys` | razem ze zwiększonym frontem |
| mniej szumu | `--probki` | górny limit, szum adaptacyjny 0,02 |
| wierny kolor marki | `--widok Standard` i `--ekspozycja` | w scenie wizytówki -2,5 EV |
| miękki, nastrojowy kolor | `--widok Filmic` | wartość domyślna |
| plik wynikowy | `-o wynik.png` | PNG |

Dozwolone wartości `--widok`: `Filmic`, `Standard`, `AgX`. Wartość `AgX` jest dostępna, ale pomiary kolorów
marki w tym skillu dotyczą tylko `Filmic` i `Standard`.

## 9. Przeliczenia wymiarów

Wszystkie wymiary wejść wynikają z jednej proporcji i jednej gęstości. Ułatwia to szybkie wyliczenie
rozmiarów bez zgadywania.

| Wielkość | Wartość |
|---|---|
| format karty | 85 x 55 mm, proporcja 85:55 |
| gęstość odniesienia | 508 ppi, czyli 20 px na milimetr |
| front przy 508 ppi | 1700 x 1100 px |
| spad drukarski | 3 mm, czyli 60 px z każdej strony |
| szerokość karty w kadrze 1600 px | około 980 px |
| zapas rozdzielczości frontu 1700 px | około 1,7 raza |
| front przy `--szer 3200` | 3400 x 2200 px |
| domyślny render | 1600 x 1067 px |
| podgląd | 800 x 533 px |

Wnioski praktyczne:

1. Plik z drukarni ze spadami jest większy niż karta. Przytnij po 60 px z każdego brzegu, żeby wrócić do 85:55.
2. Gdy podwajasz `--szer`, podwój też długość boków frontu. Inaczej tekst traci ostrość przy tej samej scenie.
3. Maska folii ma ten sam rozmiar co front, więc przy zmianie frontu zmieniasz też maskę.
4. Proporcje renderu (1600 x 1067 i 800 x 533) są stałe względem siebie; dla innych rozmiarów zachowaj tę samą
   relację szerokości do wysokości, jeśli kadr ma pozostać porównywalny.

## 10. Scenariusze zleceń krok po kroku

### Scenariusz A: wizytówka od klienta z PDF drukarni, z folią i tłoczeniem

1. Zamień PDF na obraz o gęstości 508 ppi: `pdftoppm -r 508 -png wizytowka.pdf strona`.
2. Przytnij spady (60 px z każdego brzegu), aż front ma proporcję 85:55.
3. Wyeksportuj maskę folii z tej samej warstwy wektorowej: czysta biel i czerń, ten sam rozmiar co front.
4. Wygeneruj mapę normalnych z maski: `deepbump maska.png normal.png color_to_normals`.
5. Wykonaj podgląd: `--probki 24 --szer 800 --wys 533`.
6. Ustaw kadr (`--kat`, `--tyl`), kolor folii (`--kolor-folii`) i blat (`--blat`).
7. Ustal kolor marki (`--widok Standard` i `--ekspozycja`) pomiarem bieli z `references/kolor-i-ekspozycja.md`.
8. Uruchom render finałowy raz, z `nice -n 19`.
9. Wykonaj kontrolę z rozdziału 7.

### Scenariusz B: sama grafika, bez folii i tłoczenia

1. Przygotuj tylko `--front` w proporcji 85:55.
2. Pomiń `--folia`, `--normal` i `--kolor-folii`: bez maski nie mają zastosowania.
3. Wykonaj podgląd i ewentualnie dodaj `--tyl`.
4. Gdy liczy się kolor marki, dodaj `--widok Standard` i ujemną `--ekspozycja`.

### Scenariusz C: kolor marki wierny księdze znaku

1. Wykonaj podgląd z `--widok Standard` i `--ekspozycja -2.5` (punkt wyjścia dla sceny wizytówki).
2. Odczytaj piksel bieli i piksel koloru marki: `magick podglad.png -format '%[hex:p{X,Y}]' info:`.
3. Jeśli papier ma 255/255/255, obniż ekspozycję. Jeśli jest poniżej około #D0, podnieś ją.
4. Porównaj stosunek kanałów koloru do papieru ze stosunkiem w pliku źródłowym.
5. Dopiero z ustaloną ekspozycją uruchom render finałowy.

### Scenariusz D: te same wejścia w kilku kolorach folii

Polecenie `mockup` nie renderuje wariantów w jednym przebiegu, więc każdy kolor to osobne wywołanie z własnym
kosztem startu. Dla kilku wariantów wystarczy pętla powłoki z podglądowymi ustawieniami:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
for kolor in zloto srebro miedz; do
  env -u DISPLAY mockup wizytowka --front front.png --folia folia.png --kolor-folii "$kolor" --probki 24 --szer 800 --wys 533 -o "folia-$kolor.png"
done
test -s folia-zloto.png && test -s folia-srebro.png && test -s folia-miedz.png && echo trzy-warianty
# oczekiwane: trzy-warianty
# limit: 300
```

Gdy wariantów jest wiele i liczy się czas, zbuduj własną scenę w `blenderproc` z jedną pętlą: osiem ujęć w
jednym przebiegu zajmuje około 4,3 s, a osiem osobnych wywołań około 27 s.

### Scenariusz E: wizytówka na jasnym blacie bez tekstury

Wartość `jasny` w `--blat` daje jasny blat bez tekstury i omija ryzyko literówki w nazwie katalogu tekstury.

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --tyl tyl.png --blat jasny --probki 24 --szer 800 --wys 533 -o jasny.png
test -s jasny.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Scenariusz F: nośnik inny niż wizytówka

Biblioteka `mockup` nie ma takiej sceny. Nie próbuj naciągać sceny `wizytowka` do innego formatu (inne
proporcje niż 85:55 deformują nośnik). Wybierz:

- własną scenę w `blenderproc run`, gdy nośnik da się zbudować z prostych brył i tekstury,
- `blender-produkt`, gdy potrzebne są rigi światła i dodatki na głównym Blenderze 5.2.

## 11. Lista kontrolna przed zleceniem renderu finałowego

Zaznacz każdy punkt, zanim uruchomisz render o pełnych ustawieniach:

- [ ] front ma proporcję 85:55 i nie ma spadów ani znaczników cięcia,
- [ ] rozmiar frontu odpowiada `--szer` (1700 px dla 1600, 3400 px dla 3200),
- [ ] maska folii ma ten sam rozmiar co front i zawiera wyłącznie biel i czerń,
- [ ] mapa normalnych powstała z maski, nie z kolorowej grafiki,
- [ ] `--normal` jest podane razem z `--folia`,
- [ ] nazwa w `--blat` istnieje w `zasoby/3d/ambientcg` albo ma wartość `jasny`,
- [ ] kolor folii jest nazwą (`zloto`, `srebro`, `miedz`) albo wartością `#RRGGBB`,
- [ ] podgląd z 24 próbkami potwierdził kadr, kąt i układ,
- [ ] kolor marki zmierzono, jeśli ma być wierny księdze znaku,
- [ ] polecenie ma przedrostek `env -u DISPLAY`, a ciężki render `nice -n 19`,
- [ ] plik wynikowy ma rozszerzenie `.png`.

## 12. Diagnoza wyniku w kolejności kontroli

Gdy wynik odbiega od zamierzonego, szukaj przyczyny w tej kolejności, od najtańszej do najdroższej:

1. **Plik wejściowy.** Sprawdź wymiary i proporcję: `magick identify -format '%f %wx%h\n' front.png folia.png`.
   Złe proporcje frontu dają zdeformowaną kartę.
2. **Czystość maski.** Sprawdź liczbę kolorów: `magick folia.png -format '%k\n' info:`. Wynik inny niż 2
   oznacza szarości, czyli „półfolię”.
3. **Opcje.** Porównaj wywołanie z tabelą z rozdziału 8: czy `--normal` ma towarzyszące `--folia`, czy `--blat`
   ma poprawną nazwę.
4. **Kolor.** Zmierz piksel bieli i koloru marki. Różowa czerwień wskazuje na `Filmic`, a przepalona biel na
   `Standard` bez ujemnej ekspozycji.
5. **Rozdzielczość.** Nieostry tekst: najpierw zwiększ front, potem `--szer`.
6. **Próbki.** Plamy w cieniach i na folii: zwiększ `--probki`.
7. **Kąt.** Folia niewidoczna na jasnym papierze: zwiększ `--kat` do 45 do 55.

Zasada: po każdej zmianie sprawdzaj na podglądzie (około 1 s), nie na pełnym renderze (około 7 s).

## 13. Czasy i koszt

| Wywołanie | Czas |
|---|---|
| `mockup`, `mockup wizytowka --help` | 0,002 do 0,07 s, bez Blendera |
| błąd argumentu sceny | około 1,4 s |
| podgląd: 24 próbki, 800 x 533 | około 1 s renderu |
| pełny: 64 próbki, 1600 x 1067 | około 6,2 do 7 s renderu i około 1,5 s startu |

Wynika z tego praca w dwóch krokach: wszystkie decyzje kadrowe i kolorystyczne na podglądzie, jeden render
finałowy. Domyślne `--probki 96` jest górnym limitem; próg szumu 0,02 kończy gładkie powierzchnie wcześniej.

## 14. Gotowe wzorce wywołań

Każdy wzorzec zakłada, że pliki wejściowe leżą w bieżącym katalogu. Przedrostek `env -u DISPLAY` jest we
wszystkich wywołaniach, bo współdzielony ekran `:99` bywa zawieszony.

Podgląd kompozycji, najtańszy:

```bash
env -u DISPLAY mockup wizytowka --front front.png --probki 24 --szer 800 --wys 533 -o podglad.png
```

Przód i tył na jasnym blacie:

```bash
env -u DISPLAY mockup wizytowka --front front.png --tyl tyl.png --blat jasny -o para.png
```

Folia w kolorze z księgi znaku, bez tłoczenia:

```bash
env -u DISPLAY mockup wizytowka --front front.png --folia folia.png --kolor-folii "#C9A227" -o folia.png
```

Folia z tłoczeniem:

```bash
env -u DISPLAY mockup wizytowka --front front.png --folia folia.png --normal normal.png -o tloczenie.png
```

Złota folia na białym papierze, pokazana pod większym kątem:

```bash
env -u DISPLAY mockup wizytowka --front front.png --folia folia.png --kat 50 -o pod-katem.png
```

Wierny kolor marki:

```bash
env -u DISPLAY nice -n 19 mockup wizytowka --front front.png --widok Standard --ekspozycja -2.5 -o wierny.png
```

Duży render do druku powiększonego:

```bash
env -u DISPLAY nice -n 19 mockup wizytowka --front front-3400.png --szer 3200 --wys 2134 -o duzy.png
```

W ostatnim wzorcu `front-3400.png` ma 3400 x 2200 px (zapas zgodny z rozdziałem 9). Wysokość 2134 px jest
wartością proporcjonalną do domyślnych 1600 x 1067; jeśli potrzebujesz innej wysokości, podaj własną.

Pełny render z zasobami serwera podano w rozdziale 5 jako przepis bez uruchomienia.

## 15. Pytania do zleceniodawcy przed pierwszym renderem

Odpowiedzi na te pytania przesądzają o ustawieniach. Jeśli jakiejś brakuje, pytaj przed renderem finałowym, a
podgląd wykonaj od razu z wartościami domyślnymi:

1. Czy klient dostarczył gotowy front po cięciu, czy plik ze spadami z drukarni?
2. Czy karta ma folię? Jeśli tak, w jakim kolorze: nazwa (`zloto`, `srebro`, `miedz`) czy wartość `#RRGGBB`?
3. Czy elementy foliowane mają osobny plik maski, czy trzeba ją wyeksportować z warstwy wektorowej?
4. Czy tłoczenie ma obejmować te same elementy co folia? (Mapa normalnych pochodzi z maski folii.)
5. Czy prezentacja ma pokazać tylko przód, czy także tył?
6. Czy blat ma być teksturą, a jeśli tak, którą z `zasoby/3d/ambientcg`, czy jasnym blatem bez tekstury?
7. Czy kolor marki ma być wierny księdze znaku? Jeśli tak, potrzebna jest wartość koloru do pomiaru.
8. Jaki rozmiar pliku końcowego: podgląd, domyślne 1600 x 1067, czy większy?

## 16. Przekazanie wyniku

- Wynikiem jest plik PNG podany w `-o`. Podawaj nazwę, która mówi, czego dotyczy wariant (na przykład
  `wierny.png`, `pod-katem.png`).
- Gdy przekazujesz kilka wariantów, nazwy odróżniaj treścią wariantu, nie numerem wersji.
- Do zmniejszenia pliku służą `oxipng` albo `magick`; do porównania wariantów `ssimulacra2`.
- Sprawdź wymiary przed przekazaniem: `magick identify -format '%wx%h\n' wynik.png`.
- Przekaż wraz z wynikiem ustawienia, które odbiegają od domyślnych (widok, ekspozycja, kąt, kolor folii,
  blat), żeby wynik dało się odtworzyć.
- Prezentacja nie zmienia praw do grafiki: grafika klienta pozostaje jego własnością.

## 17. Słownik pojęć użytych w skillu

| Pojęcie | Znaczenie |
|---|---|
| front | grafika przodu wizytówki, po cięciu, w proporcji 85:55 |
| tył | grafika drugiej strony, podawana w `--tyl` |
| spad | margines drukarski wokół karty; 3 mm, czyli 60 px przy 508 ppi |
| folia | metaliczne elementy karty; w masce oznaczone bielą |
| maska folii | obraz czarno-biały: biel to folia, czerń to papier |
| tłoczenie | wypukłość widoczna pod folią |
| mapa normalnych | obraz opisujący wypukłość powierzchni, wyjście programu `deepbump` |
| blat | powierzchnia, na której leży karta; tekstura PBR z `ambientcg` albo `jasny` |
| PBR | zestaw map materiału odwzorowujący fizyczny wygląd powierzchni |
| próbki | liczba prób śledzenia światła na piksel; im więcej, tym mniej szumu |
| ppi | liczba pikseli na cal; 508 ppi to 20 pikseli na milimetr |
| EV | jednostka korekty ekspozycji, opcja `--ekspozycja` |
| Filmic | domyślna transformacja widoku, miękka, przesuwa kolory |
| Standard | transformacja widoku zachowująca odcień kolorów wejściowych |
| AgX | trzecia dostępna transformacja widoku |
| `-o` | plik wynikowy PNG |

## 17a. Programy zależne i powiązane

| Program | Rola przy `mockup` | Kiedy |
|---|---|---|
| `blenderproc` | silnik renderu scen | zawsze; własna scena zamiast gotowej |
| `deepbump` | mapa normalnych z maski folii | gdy karta ma tłoczenie |
| `logo3d` | powiązany program 3D | gdy znak ma być pokazany przestrzennie |
| `pdftoppm` | PDF na obraz 508 ppi | gdy front pochodzi z PDF drukarni |
| `magick` | wymiary, pipeta koloru, progowanie maski | kontrola wejść i wyniku |

## 18. Licencja programu

Sceny `mockup` są własnością Danaco. Silnik: BlenderProc GPL-3.0, Blender 4.2.1 GPL-2.0-or-later;
licencje dotyczą kodu, nie wyrenderowanych obrazów. Tekstury ambientCG: CC0. Grafika klienta pozostaje
jego własnością; mockup do prezentacji klientowi nie ma ograniczeń.

## 19. Pliki paczki

- `references/opcje-sceny-wizytowka.md` — sięgnij po niego, gdy trzeba ustawić konkretną opcję sceny wizytówki lub ustalić, która opcja odpowiada za efekt.
- `references/przygotowanie-wejsc.md` — sięgnij po niego przed pierwszym renderem z grafiką klienta: front, maska folii, mapa normalnych, wejścia testowe.
- `references/kolor-i-ekspozycja.md` — sięgnij po niego, gdy kolor marki ma być wierny: pomiary dla `--widok` i `--ekspozycja` oraz procedura dopasowania.
- `references/kontrola-wyniku-i-pulapki.md` — sięgnij po niego po renderze albo gdy wynik odbiega od zamierzonego: kontrola, czasy, tablica napraw, współpraca z innymi programami.
- `scripts/wejscia-wizytowki.sh` — wywołaj go, gdy trzeba szybko przygotować front, tył i maskę folii do próby sceny wizytówki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mockup` · danaco-id-0022 · plik `SKILL.md`
