---
skill: hunspell
danaco-id: danaco-id-0405
program: hunspell
plik: references/formaty-i-slowniki.md
temat: "Formaty wejścia (HTML, TeX, XML, ODT, DOCX, Markdown, TSV, CP1250), słownik projektu, wydajność i błędy iconv"
---

# Formaty wejścia, słownik projektu, wydajność

## Kiedy czytać ten plik

Gdy sprawdzasz pisownię w plikach innych niż zwykły tekst, budujesz słownik projektu z listy
nieznanych słów, sprawdzasz duże zbiory tekstów albo na wyjściu pojawia się `błąd — iconv`.

## Formaty wejścia

| Wejście | Jak | Uwagi (sprawdzone) |
|---|---|---|
| HTML | `-H` albo rozszerzenie `.html` | ze stdin bez `-H` na liście lądują `html`, nazwy klas i atrybutów |
| XML | `-X` | tylko treść elementów |
| TeX, LaTeX | `-t` albo `.tex` | polecenia i argumenty `\cite{…}` pomijane |
| nroff, troff | `-n` | strony podręcznika |
| ODT, Flat ODF | bezpośrednio albo `-O` | czyta treść dokumentu bez konwersji |
| DOCX | `pandoc plik.docx -t plain \| hunspell …` | bezpośrednio daje tylko `błąd — iconv` (to archiwum ZIP) |
| Markdown | `pandoc plik.md -t plain --lua-filter assets/bez-kodu.lua` | filtr usuwa kod w linii i bloki kodu |
| TSV | `-1` | sprawdza tylko pierwszą kolumnę |
| plik w CP1250 | `-i cp1250` | bez tego słowa są cięte na fragmenty (`dami`) |
| adresy URL, e-mail, ścieżki | domyślnie pomijane | `--check-url` włącza ich sprawdzanie — zwykle niepożądane |

## Litery spoza ISO-8859-2

Słownik `pl_PL` jest zapisany w ISO-8859-2. Słowo z literą spoza tej strony kodowej (ligatura `ﬁ`
z PDF, `ï`, `ñ`, `å`, cyrylica) nie jest sprawdzane, a na wyjściu pojawia się `błąd — iconv:
ISO8859-2 → UTF-8`. Tekst z PDF najpierw normalizuj (`ﬁ` → `fi`, np. `python3 -c` z
`unicodedata.normalize('NFKC', …)`), fragmenty obcojęzyczne sprawdzaj właściwym słownikiem, a
komunikaty odfiltruj `grep -v iconv`.

## Słownik projektu z listy nieznanych słów

```bash
hunspell -d pl_PL,en_US -l teksty/*.txt | sort | uniq -c | sort -rn > kandydaci.txt
# przejrzyj: zostaw nazwy własne i terminy, usuń prawdziwe literówki
awk '{print $2}' kandydaci.txt > slownik-projektu.dic
hunspell -d pl_PL,en_US -p slownik-projektu.dic -l teksty/*.txt     # zostają literówki
```

- Słownik osobisty: słowo w wierszu, bez liczby w pierwszym wierszu.
- `Nazwa/wzór` nadaje odmianę słowa-wzoru: `Kwadrox/kot` przyjmuje `Kwadroxa`, `Kwadroxem`. Wzorem
  musi być zwykłe słowo pospolite o tej samej odmianie — z nazwą własną (`Kwadrox/Kraków`) nie działa.
- Słownik trzymaj w repozytorium projektu, nie w `~`.
- Na 10,6 MB tekstów technicznych `-l` dało 19 180 różnych słów (`bash`, `json`, `python`…);
  z `pl_PL,en_US` — 13 193. Bez `en_US` i słownika projektu wynik w dokumentacji technicznej jest
  bezużyteczny.

## Wydajność

| Pomiar | Wynik |
|---|---|
| start i jedno słowo | 0,12 s, 36 MB (wczytanie słownika) |
| 200 KB tekstu | 0,19 s |
| 10,6 MB (1,35 mln słów) | 3,9 s; z `pl_PL,en_US` 4,0 s, 44 MB |

Koszt stały to wczytanie słownika — wiele plików podawaj w jednym wywołaniu, nie w pętli.

## Pisownia, gramatyka, styl

Hunspell ocenia słowa, nie zdania: „ta książka jest mój” przechodzi. Kolejność korekty tekstu do
publikacji: `hunspell` (pisownia) → `languagetool` (gramatyka, interpunkcja, pisownia łączna) →
`vale` (styl i terminologia marki). Literówki w kodzie i identyfikatorach — `typos`, `cspell`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hunspell` · danaco-id-0405 · plik `references/formaty-i-slowniki.md`
