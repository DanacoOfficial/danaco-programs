---
name: pdfimpose
description: "Przestawia strony gotowego PDF na arkusze do druku i ręcznego złożenia (pdfimpose 2.9): broszura zeszytowa saddle, książka ze składek hardcover, książeczki A6 z A4 cutstackfold i copycutfold, wizytówki i fiszki cards, zin onepagezine, oprawa drutowa wire. Używaj zawsze, gdy pada: broszura do druku, impozycja, składki, zeszyt, druk dwustronny i złożenie, wizytówki na arkuszu A4, książeczka z PDF, kolejność stron do zszycia — także gdy użytkownik nie wymienia pdfimpose. Skład treści od zera robią typst, weasyprint i scribus; łączenie i dzielenie bez impozycji qpdf i pdfcpu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (środowisko Python, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0430
  program: pdfimpose
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.9.0"
---

# pdfimpose

`pdfimpose` układa strony PDF na arkuszach tak, żeby po druku dwustronnym, złożeniu i cięciu
powstała publikacja w dobrej kolejności. Nie skaluje stron i nie dodaje spadów — wynik zależy od
przygotowania źródła i doboru schematu. Każde wywołanie trwa poniżej sekundy.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/pdfimpose` → środowisko `grafika/pdfimpose/srodowisko` |
| wersja | `pdfimpose 2.9.0` |
| wywołanie | `pdfimpose <schemat> [opcje] -o wynik.pdf zrodlo.pdf`; `pdfimpose apply plik.cfg` |
| kontrola wyniku | `pdfinfo wynik.pdf` (wymiar arkusza), `scripts/makieta.sh` (kolejność stron) |

## Wybór schematu

| Publikacja | Oprawa | Schemat | Liczba stron źródła |
|---|---|---|---|
| broszura, katalog do ok. 48–64 stron | zeszytowa (zszywki w grzbiecie) | `saddle` | wielokrotność 4 |
| książka, raport powyżej 64 stron | klejona lub szyta ze składek | `hardcover` + `--group` | wielokrotność 4 × kartki w składce |
| materiały szkoleniowe, notatniki | spirala, kartki luzem | `wire` | dowolna |
| kilka stron małej książeczki z jednego arkusza | cięcie, stos, złożenie | `cutstackfold` | wielokrotność 4 |
| to samo, każdy kawałek to osobny egzemplarz | cięcie i złożenie każdego | `copycutfold` | wielokrotność 4 |
| wizytówki, fiszki (przód i tył) | cięcie | `cards` (`--back tyl.pdf`) | jedna strona = jedna karta |
| zin z jednej kartki | składanie i nacięcie | `onepagezine` | 8 |

`perfect` to wycofana nazwa `hardcover`.

## Zasady, które decydują o wyniku

- **Rozmiar arkusza podawaj przez `--signature KOLxWIER`, nie `--format`.** `--format A4` mieści
  „tyle stron, ile się da” i bywa większy niż A4 (10 × A5 `saddle` → 851,0 × 599,7 pt zamiast
  841,9 × 595,3), więc drukarka skaluje albo obcina. `--signature 2x1` daje dokładnie 2 × A5.
- **W schematach ze składaniem komórka sygnatury to złożona kartka z dwiema stronami.** A6 na A4
  to `1x2`, nie `2x2` (`2x2` daje A3).
- **Bez opcji rozmiaru `saddle` kończy się błędem** „Incompatible source size, outputsize, bind
  edge, or signature” i kodem 1.
- **Dopełnienie pustymi stronami idzie na koniec.** 10 stron źródła to 3 arkusze (12 stron), a tylna
  okładka trafia do środka; `--last 1` zostawia ostatnią stronę na tylnej okładce. Najlepiej
  projektuj liczbę stron jako wielokrotność 4.
- **Marginesy powiększają arkusz.** `--imargin` (wokół każdej strony) i `--omargin` (margines
  arkusza) dodają się do wymiaru — 10 × A5 z `--imargin 20 --omargin 10` daje 859,1 × 615,3 pt, za
  dużo na A4. Znaczniki cięcia `--mark crop` są widoczne tylko przy niezerowych marginesach.
- **`--creep` jest według autora zepsuty** (pomoc: „This option is broken”). Narastanie grubego
  zeszytu kompensuj marginesem przy grzbiecie (co najmniej 12 mm), a powyżej 40 stron przejdź na
  składki.
- **Spad drukarski musi być w źródle** (strona większa o 2 × 3 mm); program go nie dodaje.
- **Druk dwustronny arkuszy poziomych**: w sterowniku „odwracanie wzdłuż krótszej krawędzi”, inaczej
  co druga strona wychodzi do góry nogami. Pierwszy komplet drukuj na próbę na zwykłym papierze.

## Przepisy

### Makieta zeszytu A5 na A4 z tylną okładką na miejscu

```bash przepis
bash "$SKILL_DIR/scripts/makieta.sh" 10 A5 saddle --signature 2x1 --last 1
# oczekiwane: wynik: 6 stron, 839.055 x 595.276 pts
# oczekiwane: arkusz 1 przod: S10 S01
# oczekiwane: arkusz 3 tyl  : S06 S07
```

Kontrola zeszytu: na każdej stronie arkusza numery sumują się do liczby stron po dopełnieniu plus 1
(tu 13), a środek zeszytu to dwie kolejne strony. Makieta zostawia `makieta-impose.pdf` — wydrukuj
ją, złóż i porównaj, zanim zużyjesz docelowy papier. Ten sam układ dla prawdziwego pliku:
`pdfimpose saddle --signature 2x1 --last 1 -o broszura-druk.pdf broszura-a5.pdf`.

### Książka ze składek po 2 kartki (oprawa klejona lub szyta)

```bash przepis
bash "$SKILL_DIR/scripts/makieta.sh" 16 A5 hardcover --signature 2x1 --group 2
# oczekiwane: arkusz 1 przod: S08 S01
# oczekiwane: arkusz 3 przod: S16 S09
```

`--group N` to liczba kartek w jednej składce (4 kartki = 16 stron, typowo przy papierze 80–100 g).
Składki składasz osobno, układasz w kolejności i szyjesz albo kleisz grzbiet. W `saddle` opcja
`--group` nie zmienia układu.

### Książeczka A6 z arkusza A4 i błąd bez rozmiaru

```bash przepis
bash "$SKILL_DIR/scripts/makieta.sh" 8 A6 cutstackfold --signature 1x2
cp makieta-impose.pdf zrodlo.pdf
pdfimpose saddle -o zly.pdf zrodlo.pdf 2>&1 || echo "kod=$?"
# oczekiwane: wynik: 2 stron, 595.276 x 839.055 pts
# oczekiwane: arkusz 1 przod: S08 S01 S06 S03
# oczekiwane: Incompatible source size
# oczekiwane: kod=1
```

Arkusz po druku dwustronnym przetnij na pół, połóż kawałki w stos i złóż razem. `copycutfold` daje
z jednego arkusza kilka egzemplarzy tej samej książeczki.

### Wizytówki: 10 kart na arkuszu ze wspólnym rewersem

```bash przepis
python3 "$SKILL_DIR/scripts/strony.py" karty.pdf 89 59 10 K
python3 "$SKILL_DIR/scripts/strony.py" tyl.pdf 89 59 1 Rewers
pdfimpose cards --back tyl.pdf --signature 2x5 -o wizytowki.pdf karty.pdf
pdfinfo wizytowki.pdf | grep -E 'Pages|Page size'
pdftotext -layout -f 2 -l 2 wizytowki.pdf - | grep -o Rewers | wc -l
# oczekiwane: Pages:           2
# oczekiwane: 504.567 x 836.22 pts
# oczekiwane: 10
```

Jedna strona źródła to jedna karta: plik z jedną stroną przodu daje jedną kartę na arkuszu. Na
10 kopii tej samej wizytówki powiel stronę przed impozycją (`qpdf --pages`). Wizytówka 85 × 55 mm
ze spadem 2 mm to strona 89 × 59 mm. Drukarnia cyfrowa przyjmuje zwykle plik nieimponowany ze
spadem i imponuje sama na swój arkusz — `pdfimpose` służy do druku własnego.

### Powtarzalne zlecenie z pliku konfiguracji

```bash przepis
bash "$SKILL_DIR/scripts/makieta.sh" 8 A5 wire --signature 2x1 > /dev/null
cp makieta-impose.pdf numer.pdf
printf '[general]\nschema = saddle\noutput = numer-druk.pdf\n[saddle]\nsignature = 2x1\nlast = 1\n' > broszura.cfg
pdfimpose apply broszura.cfg numer.pdf
pdfinfo numer-druk.pdf | grep Pages
# oczekiwane: Pages:           2
```

Plik podany w wierszu poleceń zastępuje źródło z konfiguracji, więc jeden `broszura.cfg` obsługuje
kolejne numery biuletynu.

## Kontrola przed drukiem

| Kontrola | Polecenie | Próg |
|---|---|---|
| jednolity format źródła | `pdfinfo -f 1 -l 999 zrodlo.pdf \| grep 'Page.*size' \| sed 's/Page *[0-9]* //' \| sort -u` | jeden rozmiar — mieszane psują układ |
| liczba stron | `pdfinfo zrodlo.pdf` | wielokrotność 4 albo świadome dopełnienie z `--last` |
| wymiar arkusza | `pdfinfo wynik.pdf \| grep 'Page size'` | nie większy niż papier (A4: 595,3 × 841,9 pt) |
| kolejność | `scripts/makieta.sh` z tymi samymi opcjami | stałe sumy numerów, środek = dwie kolejne strony |
| podgląd | `pdftoppm -r 40 -png wynik.pdf podglad` | orientacja, znaczniki cięcia |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tylna okładka w środku broszury | dopełnienie pustymi stronami na końcu | `--last 1` albo liczba stron = wielokrotność 4 |
| wydruk pomniejszony albo obcięty | arkusz większy niż papier (`--format`, marginesy) | `--signature`, kontrola `pdfinfo` |
| „Incompatible source size…”, kod 1 | brak `--signature` albo `--format` | podaj `--signature 2x1` |
| co druga strona do góry nogami | odwracanie wzdłuż złej krawędzi | krótsza krawędź dla arkuszy poziomych |
| brak znaczników cięcia | `--mark crop` bez marginesów | `--imargin 10 --omargin 5` i mniejsze źródło |
| A6 wyszło na A3 | `--signature 2x2` w schemacie ze składaniem | `1x2` |
| jedna wizytówka na arkuszu | źródło ma jedną stronę przodu | powiel strony przed `cards` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/makieta.sh` | przed drukiem: sprawdza kolejność stron dla dowolnego schematu i opcji na ponumerowanej makiecie |
| `scripts/strony.py` | gdy potrzebny jest PDF próbny o zadanym wymiarze w mm i liczbie stron (makiety kart, testy) |

Źródło składasz w `typst`, `weasyprint` (`@page { size: A5 }`) albo `scribus`; puste strony
i okładkę dokładasz `qpdf --pages`; konwersję do PDF/X lub CMYK dla drukarni robi `gs` przed
impozycją.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pdfimpose` · danaco-id-0430 · plik `SKILL.md`
