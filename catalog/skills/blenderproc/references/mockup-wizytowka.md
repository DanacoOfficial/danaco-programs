---
skill: blenderproc
danaco-id: danaco-id-0011
program: blenderproc
plik: references/mockup-wizytowka.md
temat: "Scena wizytówki w bibliotece mockup: opcje, przygotowanie wejść, przepisy i kontrola wyniku"
---

# Mockup wizytówki — opcje, wejścia i kontrola wyniku

## Kiedy czytać ten plik

Czytaj ten plik, gdy zlecenie dotyczy wizytówki klienta pokazanej na blacie z folią i tłoczeniem albo
planszy prezentacji identyfikacji wizualnej, a więc gdy do `blenderproc` trafia gotowa grafika, a nie
własny model 3D. Dla innych nośników niż wizytówka nie ma w bibliotece sceny — wtedy własna scena z pliku
`references/wlasne-sceny.md` albo program `blender-produkt` na głównym Blenderze.

## Spis treści

1. Scena i jej położenie
2. Opcje sceny `wizytowka`
3. Przygotowanie wejść
4. Przepisy
5. Kontrola wyniku

## 1. Scena i jej położenie

Biblioteka scen mockupów jest programem `mockup`, zbudowanym na tym samym silniku co `blenderproc`
(własny Blender 4.2.1 i Cycles na CPU). Scena wizytówki leży w pliku
`/danaco-nexus/danaco-programs/assets/sceny-mockupow/sceny/wizytowka.py`. Gotowe przykładowe wejścia (`front.png`,
`tyl.png`, `folia.png`, `normal.png`) są w katalogu `/danaco-nexus/danaco-programs/assets/sceny-mockupow/przyklady/wizytowka/`
— służą do oglądania i do przepisów używających zasobów serwera, nie są potrzebne w przepisach
sprawdzalnych, bo te tworzą własne wejścia skryptem `$SKILL_DIR/scripts/wejscia-wizytowki.sh`.

Samo polecenie `mockup` bez argumentów wypisuje listę scen i nie uruchamia Blendera, podobnie
`mockup wizytowka --help` wypisuje opcje sceny. Oba wywołania trwają ułamki sekundy, więc nadają się do
sprawdzenia, czy biblioteka odpowiada, zanim zacznie się właściwy render. Na razie biblioteka zawiera
jedną scenę — wizytówkę.

## 2. Opcje sceny `wizytowka`

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `--front` (wymagana) | grafika przodu, proporcje 85:55 (1700×1100 px odpowiada 508 ppi) | brak |
| `--tyl` | druga karta w kadrze (tył) | brak |
| `--folia` | maska folii: biel to folia, czerń to papier, ten sam rozmiar co front | brak |
| `--normal` | mapa normalnych tłoczenia (na przykład z `deepbump`); działa tylko pod folią, gdy jest maska | brak |
| `--blat` | nazwa katalogu z `zasoby/3d/ambientcg` albo `jasny`; literówka daje cichy płaski blat | `Concrete025` |
| `--kolor-folii` | `zloto`, `srebro`, `miedz` albo `#RRGGBB` | `zloto` |
| `--kat` | nachylenie kamery od pionu w stopniach | 35 |
| `--szer`, `--wys` | rozdzielczość renderu | 1600×1067 |
| `--probki` | maksymalna liczba próbek (adaptacyjnie, próg szumu 0,02) | 96 |
| `--widok` | transformacja widoku: `Filmic`, `Standard` albo `AgX` | `Filmic` |
| `--ekspozycja` | korekta ekspozycji w EV | 0 |
| `-o` | plik wynikowy PNG | — |

Opcje `--widok` i `--ekspozycja` dodano 02.10.2026, żeby można było zachować kolor marki; zasady ich
doboru opisuje `references/kolor-i-ekspozycja.md`. Z opcji `--blat` korzysta się ostrożnie: nazwa musi
być nazwą istniejącego katalogu w `zasoby/3d/ambientcg`, a błędna nazwa nie zgłasza błędu, tylko daje
płaski jasny blat zamiast tekstury. Przed użyciem sprawdź nazwę poleceniem `ls` w tym katalogu.

## 3. Przygotowanie wejść

Jakość wyniku zależy od wejść bardziej niż od ustawień renderu.

- **Grafika przodu.** Dokładnie proporcja 85:55, bez spadów i znaczników cięcia, bo to obraz karty po
  cięciu. Plik PDF z drukarni zamień poleceniem `pdftoppm -r 508 -png` i przytnij spady: 3 mm to 60 px przy
  508 ppi z każdej strony.
- **Rozdzielczość.** Karta zajmuje w kadrze o szerokości 1600 px około 980 px, więc źródło 1700 px daje
  zapas około 1,7 raza i tekst jest ostry. Przy `--szer 3200` podawaj front 3400×2200.
- **Maska folii.** Czysta biel i czerń, ostre krawędzie, dokładne spasowanie z grafiką — eksport z tej samej
  warstwy wektorowej. Szarości dają „półfolię” (mieszanie shaderów) i prawie zawsze są niechciane.
- **Tłoczenie.** Mapę normalnych wygeneruj z maski, nie z kolorowej grafiki: `deepbump maska.png
  normal.png color_to_normals`. Z kolorowej grafiki wytłoczyłaby się każda zmiana koloru. Siła tłoczenia
  w scenie wynosi 1,2.
- **Dobór folii do tła.** Folia na ciemnym tle karty wygląda najlepiej. Złota folia na białym papierze ma mały
  kontrast, więc pokaż ją pod większym kątem (`--kat 45–55`), wtedy łapie odblask.

Pliki testowe do szybkich prób powstają skryptem `$SKILL_DIR/scripts/wejscia-wizytowki.sh`: wypisuje on
`front.png` (biała karta z czerwonym blokiem), `tyl.png` (ciemna karta) i `folia.png` (maska pokrywająca
czerwony blok) w proporcji 85:55.

## 4. Przepisy

Szybki podgląd kompozycji — render około 1 s, odpowiedni do sprawdzenia ustawienia kadru:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --probki 24 --szer 800 --wys 533 -o podglad.png
magick identify -format '%wx%h\n' podglad.png
# oczekiwane: 800x533
```

Folia ze znacznikiem koloru z maski, bez tłoczenia — wariant, który nie wymaga programu `deepbump`:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --tyl tyl.png --folia folia.png --kolor-folii "#C9A227" --probki 24 --szer 800 --wys 533 -o z-folia.png
test -s z-folia.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Pełny render z tłoczeniem i blatem drewnianym korzysta z zasobów serwera i z programu `deepbump`, więc
jest podany bez uruchamiania:

```bash przepis-bez-uruchomienia
# powód: wymaga wejść z katalogu zasobów serwera, programu deepbump i tekstury blatu z ambientcg
P=/danaco-nexus/danaco-programs/assets/sceny-mockupow/przyklady/wizytowka
ls /danaco-nexus/danaco-programs/assets/3d/ambientcg | grep -i wood
env -u DISPLAY nice -n 19 mockup wizytowka --front $P/front.png --tyl $P/tyl.png --folia $P/folia.png \
  --normal $P/normal.png --kolor-folii "#C9A227" --blat Wood049 -o pelny.png
```

## 5. Kontrola wyniku

- **Kolor.** Zmierz pipetą płaski fragment bloku koloru i papier, na przykład
  `magick wynik.png -format '%[hex:p{X,Y}]' info:`, i porównaj stosunek kanałów do źródła.
- **Biel.** Papier nie może mieć wartości 255/255/255 na dużej powierzchni, bo przepalenie rozmywa
  tekst.
- **Ostrość.** Najmniejszy tekst grafiki ma być czytelny w powiększeniu 100%. Jeśli nie jest, użyj większego
  frontu albo większej rozdzielczości renderu.
- **Blat.** Płaski, jednolity blat zamiast tekstury oznacza literówkę w `--blat`.
- **Szum.** Plamy w cieniach i na folii w powiększeniu oznaczają zbyt małą liczbę `--probki`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `references/mockup-wizytowka.md`
