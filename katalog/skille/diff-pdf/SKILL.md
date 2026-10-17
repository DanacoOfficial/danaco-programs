---
name: diff-pdf
description: "diff-pdf 0.5.3 porównuje dwa pliki PDF wizualnie, strona po stronie po rasteryzacji, i zapisuje PDF z zaznaczonymi różnicami; kod 0 przy identycznym wyglądzie, 1 przy różnicach, 3 przy błędzie pliku; tryb -v podaje liczbę różniących się pikseli na stronę, -s zostawia w wyniku tylko zmienione strony, tolerancje kanału i liczby pikseli tłumią szum renderu. Używaj, gdy pada: co się zmieniło między wersjami PDF, czy poprawki trafiły do pliku, kontrola składu przed wysyłką do klienta lub drukarni, regresja wizualna generowanych dokumentów. Zmiany samego tekstu pokaże pdftotext z diff, struktura PDF to qpdf i pdfcpu, obrazy PNG porównuje odiff."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (stały ekran Xvfb :99 ustawia nakładka); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom, tam przez xvfb-run -a"
metadata:
  danaco-id: danaco-id-0390
  program: diff-pdf
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.5.3"
---

# diff-pdf

`diff-pdf` renderuje obie wersje każdej strony do rastra i porównuje piksele. Widzi więc to, co
zobaczy klient albo drukarnia: przesunięty akapit, inną liczbę w tabeli, zamieniony obraz — ale
nie zmianę metadanych czy struktury, która nie zmienia wyglądu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `diff-pdf` → nakładka ustawiająca `DISPLAY=:99`, gdy brak ekranu → `dokumenty/diff-pdf/program/bin/diff-pdf` |
| wersja | 0.5.3 (wxWidgets, poppler) |
| kody wyjścia | 0 wygląd identyczny, 1 różnice, 3 plik nie istnieje albo nie jest PDF |
| czas | strona A4 przy 300 dpi: ok. 0,3–0,6 s; koszt rośnie liniowo ze stronami i z kwadratem dpi |
| ekran | program wymaga X11; gdy `:99` jest niedostępny (piaskownica, inny host) — `xvfb-run -a diff-pdf …` |

Kiedy co innego: zmiany słów między wersjami umowy — `pdftotext -layout` obu plików i `diff`;
liczba stron, ramki, metadane — `qpdf --json`, `pdfcpu info`; porównanie obrazów PNG — `odiff`,
`magick compare`; zrzuty stron WWW — `backstop`.

## Opcje

| Opcja | Działanie |
|---|---|
| `--output-diff=PLIK` | zapisuje PDF z różnicami (raster, większy od źródła); bez tej opcji tylko kod wyjścia |
| `-s`, `--skip-identical` | w wyniku tylko strony z różnicą |
| `-m`, `--mark-differences` | dodatkowo obrysowuje różnice na lewej stronie |
| `-g`, `--grayscale` | niezmienione części w szarości, różnice w kolorze |
| `-v` | liczba różniących się pikseli każdej strony i podsumowanie |
| `--channel-tolerance=N` | różnica wartości kanału do N uznana za równą (szum antyaliasingu) |
| `--per-page-pixel-tolerance=N` | do N różnych pikseli strona uchodzi za identyczną |
| `--dpi=N` | rozdzielczość rastra (domyślnie 300); 100–150 do szybkiego przesiewu |
| `--view` | okno podglądu — bezużyteczne na serwerze |

## Przepisy

### Kontrola: identyczne, różne, brak pliku

```bash przepis
printf -- '---\nlang: pl-PL\n---\n# Oferta\n\nSuma faktur: 12 400 zł.\n' > v1.md
sed 's/12 400/12 900/' v1.md > v2.md
pandoc v1.md -o v1.pdf --pdf-engine=typst && pandoc v2.md -o v2.pdf --pdf-engine=typst
diff-pdf v1.pdf v1.pdf && echo "identyczne kod=0"
diff-pdf --output-diff=roznice.pdf v1.pdf v2.pdf && k=0 || k=$?; echo "różne kod=$k"
diff-pdf v1.pdf brak.pdf 2>&1 && k=0 || k=$?; echo "brak kod=$k"
pdfinfo roznice.pdf | grep Pages
# oczekiwane: identyczne kod=0
# oczekiwane: różne kod=1
# oczekiwane: brak kod=3
# oczekiwane: Pages:           1
```

W skrypcie z `set -e` łap kod 1 jawnie — to wynik porównania, nie awaria.

### Dokument wielostronicowy: które strony się zmieniły

```bash przepis
printf -- '# Strona 1\n\nSuma: 12 400 zł.\n\n```{=typst}\n#pagebreak()\n```\n\n# Strona 2\n\nBez zmian.\n' > w1.md
sed 's/12 400/12 900/' w1.md > w2.md
pandoc w1.md -o w1.pdf --pdf-engine=typst && pandoc w2.md -o w2.pdf --pdf-engine=typst
diff-pdf -v w1.pdf w2.pdf 2>&1 | tail -3 || true
diff-pdf -s -m --output-diff=zmienione.pdf w1.pdf w2.pdf || true
pdfinfo zmienione.pdf | grep Pages
# oczekiwane: page 0 differs
# oczekiwane: page 1 has 0 pixels that differ
# oczekiwane: 1 of 2 pages differ.
# oczekiwane: Pages:           1
```

Strony w `-v` numerowane są od 0. `-s` skraca wynik do stron do przejrzenia — przy dokumentach
kilkudziesięciostronicowych to jedyny wygodny sposób przeglądu.

### Tolerancja szumu i szybki przesiew niską rozdzielczością

```bash przepis
printf '# Raport\n\nWynik: 12 400 zł.\n' > a.md
sed 's/12 400/12 900/' a.md > b.md
pandoc a.md -o a.pdf --pdf-engine=typst && pandoc b.md -o b.pdf --pdf-engine=typst
diff-pdf --dpi=100 a.pdf b.pdf && k=0 || k=$?; echo "100 dpi kod=$k"
diff-pdf --per-page-pixel-tolerance=100000 a.pdf b.pdf && echo "z tolerancją kod=0"
# oczekiwane: 100 dpi kod=1
# oczekiwane: z tolerancją kod=0
```

Duża tolerancja ukryje prawdziwą zmianę (tu inną kwotę). Ustaw ją tylko na szum: porównaj dwa
eksporty tego samego źródła, odczytaj liczby z `-v` i przyjmij próg nieco powyżej nich.

### Bez stałego ekranu

```bash przepis
printf '# A\n' > a.md && printf '# B\n' > b.md
pandoc a.md -o a.pdf --pdf-engine=typst && pandoc b.md -o b.pdf --pdf-engine=typst
env -u DISPLAY -u XAUTHORITY TMPDIR="$PWD" xvfb-run -a diff-pdf a.pdf b.pdf && k=0 || k=$?; echo "xvfb kod=$k"
# oczekiwane: xvfb kod=1
```

Komunikat `Unable to initialize GTK+, is DISPLAY set properly?` oznacza brak ekranu — dodaj
`xvfb-run -a` przed poleceniem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt przerywa się po porównaniu | kod 1 (różnice) przy `set -e` | `&& k=0 \|\| k=$?` |
| różnice na każdej stronie przy tej samej treści | inny silnik albo krój w eksporcie | `--channel-tolerance`, `--per-page-pixel-tolerance` z progiem z `-v` |
| plik różnic dużo większy od źródeł | wynik to raster | tylko do przeglądu; podgląd PNG: `pdftoppm -png -r 100 roznice.pdf p` |
| porównanie trwa minutami | setki stron przy 300 dpi | przesiew `--dpi=100`, potem pełna rozdzielczość na zmienionych stronach |
| przesunięty tekst daje różnice na całej stronie | zmiana złamania wiersza przesuwa wszystko poniżej | czytaj razem z `pdftotext -layout` i `diff` |
| `Unable to initialize GTK+` | brak ekranu X11 | `xvfb-run -a diff-pdf …` |
| `xvfb-run: error: problem while cleaning up temporary directory`, kod 5 | katalog tymczasowy xvfb-run poza zasięgiem zapisu (piaskownica) | `TMPDIR="$PWD" xvfb-run -a …` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `diff-pdf` · danaco-id-0390 · plik `SKILL.md`
