---
name: camelot
description: "Wyciąga tabele z PDF z warstwą tekstu do CSV, Excela, JSON, Markdown i HTML (Camelot 2.0: tryby lattice dla tabel z liniami, network i stream dla tabel bez linii, hybrid). Używaj zawsze, gdy zadanie brzmi: wyciągnij tabelę z PDF, przenieś zestawienie z raportu PDF do Excela albo CSV, zsumuj kolumnę z tabeli w PDF, skleja tabelę wielostronicową, także gdy użytkownik nie wymienia Camelota. Skan bez tekstu najpierw przez OCR, złożony układ dokumentu przez docling."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0376
  program: camelot
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.0.0"
---

# camelot

Camelot czyta tabele z PDF, który ma warstwę tekstu. Jakość wyniku zależy od trybu dobranego do
wyglądu tabeli, więc najpierw ustal, czy tabela ma linie siatki, a wynik zawsze sprawdź sumą
kontrolną z dokumentu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `camelot` → nakładka `/danaco-nexus/danaco-programs/bin/camelot` → środowisko `python-biuro` |
| wersja | `camelot, version 2.0.0` |
| biblioteka w Pythonie | `python-biuro -c "import camelot"` (pandas 3.0, openpyxl do XLSX) |
| podkomendy | `lattice`, `network`, `stream`, `hybrid` |

## Wybór trybu

| Tabela w PDF | Tryb | Uwagi |
|---|---|---|
| z liniami siatki (faktura, eksport z Excela lub Worda) | `lattice` | najdokładniejszy; tabela bez linii daje `Found 0 tables` |
| bez linii, kolumny wyrównane | `network` | bez obszaru łapie sąsiedni tekst; zawęź `-T x1,y1,x2,y2` |
| bez linii, stary algorytm odstępów | `stream` | dołącza tytuł nad tabelą jako wiersz |
| mieszana | `hybrid` | łączy linie i wyrównanie |

Skan bez warstwy tekstu kończy się `Found 0 tables` z kodem 0 — nie myl tego z brakiem tabeli.
Najpierw `ocrmypdf -l pol skan.pdf skan-ocr.pdf`, potem camelot.

## Przepisy

### Tabela z liniami do CSV

```bash przepis
cat > t.typ <<'EOF'
#table(columns: 3, stroke: 0.5pt,
  [Miasto], [Ilość], [Kwota],
  [Łódź], [12], [1 234,56],
  [Kraków], [7], [980,00])
EOF
typst compile --ignore-system-fonts t.typ t.pdf
camelot lattice -o tab.csv t.pdf
ls tab-*
cat tab-page-1-table-1.csv
# oczekiwane: Found 1 tables
# oczekiwane: tab-page-1-table-1.csv
# oczekiwane: "Łódź","12","1 234,56"
```

`-o` jest szablonem: każda tabela trafia do `<nazwa>-page-<P>-table-<T>.<rozszerzenie>`, a format
wynika z rozszerzenia (`.csv`, `.xlsx`, `.json`, `.md`, `.html`) albo z `-f`.

### Tabela bez linii: lattice zawodzi, network działa

```bash przepis
cat > b.typ <<'EOF'
Raport sprzedaży
#table(columns: 3, stroke: none,
  [Miasto], [Ilość], [Kwota],
  [Łódź], [12], [1 234,56],
  [Gdańsk], [3], [15,20])
EOF
typst compile --ignore-system-fonts b.typ b.pdf
camelot lattice -o x.csv b.pdf 2>&1
camelot network -f markdown -o n.md b.pdf
cat n-page-1-table-1.md
# oczekiwane: Found 0 tables
# oczekiwane: | Gdańsk | 3     | 15,20    |
```

### Wszystkie strony i tabela wielostronicowa w jedną tabelę z kontrolą sumy

```bash przepis
cat > d.typ <<'EOF'
#table(columns: 2, stroke: 0.5pt, [Lp.], [Kwota], [1], [1 010,00])
#pagebreak()
#table(columns: 2, stroke: 0.5pt, [Lp.], [Kwota], [2], [20,50])
EOF
typst compile --ignore-system-fonts d.typ d.pdf
camelot lattice -o jedna.csv d.pdf
camelot lattice -p all -o wszystkie.csv d.pdf
python-biuro "$SKILL_DIR/scripts/tabele_pdf.py" d.pdf razem.csv --suma 'Kwota=1 030,50'
cat razem.csv
# oczekiwane: Found 1 tables
# oczekiwane: Found 2 tables
# oczekiwane: suma Kwota: 1030.50 vs 1030.50 -> ZGODNA
# oczekiwane: 1,1010.0
```

Bez `-p` camelot czyta tylko stronę 1 — dla całego dokumentu podawaj `-p all` albo zakres
`-p 1,3-end`. Skrypt `tabele_pdf.py` czyta wszystkie strony, promuje pierwszy wiersz na nagłówek,
usuwa nagłówki powtórzone na kolejnych stronach, skleja części, zamienia `1 234,56` na liczby
i porównuje sumę kolumny z kwotą „Razem” z dokumentu. Kod 0 — zgodnie, 1 — ostrzeżenie (accuracy
poniżej 95, whitespace powyżej 30 albo niezgodna suma), 2 — brak tabel.

### W Pythonie: miara jakości przed użyciem danych

```bash przepis
cat > t.typ <<'EOF'
#table(columns: 2, stroke: 0.5pt, [Pozycja], [Kwota], [Usługa], [100,00])
EOF
typst compile --ignore-system-fonts t.typ t.pdf
python-biuro -c "
import camelot
t = camelot.read_pdf('t.pdf', pages='1-end', flavor='lattice')
print(t.n, t[0].parsing_report['accuracy'])
df = t[0].df; df.columns = df.iloc[0]; df = df[1:]
print(df.to_csv(index=False).strip())"
# oczekiwane: 1 100.0
# oczekiwane: Usługa,"100,00"
```

`t[0].df` ma kolumny 0, 1, 2… — nagłówek trzeba promować samemu. `whitespace` wysoki oznacza źle
rozpoznane kolumny.

## Tabela bez linii z obszarem

Bez obszaru `network` dokleja tytuł, „Razem” i końcówkę innej tabeli. Współrzędne słów weź z
`pdftotext -tsv` (`left`, `top` w punktach od góry), a camelot liczy `y` od dołu strony:
`y = wysokość_strony − top`. Potem
`camelot network -T 60,692,540,630 -p 3 -o tab.csv plik.pdf` albo w skrypcie `--tryb network
--obszar 60,692,540,630`. `-plot grid` lub `-plot contour` rysuje wykryte elementy (wymaga
matplotlib, którego w środowisku nie ma — diagnozuj przez podgląd strony `pdftoppm`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Found 0 tables`, kod 0 | skan bez tekstu albo tabela bez linii w `lattice` | OCR albo `network` |
| tylko tabele ze strony 1 | domyślne `-p 1` | `-p all` |
| tytuł i „Razem” jako wiersze | `network`/`stream` bez obszaru | `-T x1,y1,x2,y2` |
| trzy tabele zamiast jednej | tabela wielostronicowa | `scripts/tabele_pdf.py` |
| kolumna liczb jako tekst | zapis `1 234,56` | `tabele_pdf.py` albo zamiana przed `to_numeric` |
| dwie wąskie kolumny sklejone w jedną | małe odstępy między kolumnami | `lattice` przy liniach; inaczej pdfplumber w `python-dokumenty-2` |
| scalony nagłówek w jednej komórce | komórka rozciągnięta na kolumny | `-copy h` albo popraw nagłówek ręcznie |

Kiedy co innego: tabele z dokumentu o złożonym układzie i od razu do Markdown — `docling`; tabela
z położeniem słów — `python-dokumenty-2` (pdfplumber); sam tekst PDF — `pdftotext -layout`.

## Pliki paczki

- `scripts/tabele_pdf.py` — sięgnij, gdy tabela ma kilka stron, liczby w zapisie polskim albo
  wynik trzeba potwierdzić sumą kontrolną; uruchamiaj przez `python-biuro`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `camelot` · danaco-id-0376 · plik `SKILL.md`
