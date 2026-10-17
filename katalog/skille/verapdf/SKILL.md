---
name: verapdf
description: "verapdf 1.30.2 to referencyjny walidator PDF/A (profile 1–4, warianty a, b, u, e, f) i PDF/UA (ua1, ua2) oraz WTPDF, z raportem tekstowym, XML, JSON albo HTML, trybem wsadowym i rekurencyjnym dla katalogów. Sam niczego nie naprawia — wskazuje klauzule ISO, które plik łamie. Używaj zawsze, gdy pada: sprawdź, czy PDF spełnia PDF/A przed archiwum, urzędem albo sądem, zwaliduj dostępność PDF (PDF/UA), raport zgodności dla klienta, kontrola jakości partii plików PDF, dlaczego PDF/A nie przechodzi. Ogólna poprawność struktury PDF to qpdf --check lub pdfcpu validate, wytworzenie PDF/A typst, weasyprint, unoconvert albo ocrmypdf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0469
  program: verapdf
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.30.2"
---

# verapdf

Walidator wzorcowy używany przez archiwa i urzędy. Każde uruchomienie to start Javy (1–3 s); wiele
plików podawaj naraz albo katalogiem z `-r`. PDF/A i PDF/UA to niezależne zestawy reguł — plik może
spełniać jeden, a drugi nie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `verapdf` → nakładka na JDK 21 (konfiguracja poza katalogiem domowym) |
| wersja | veraPDF 1.30.2 |
| kody wyjścia | 0 zgodny; 1 niezgodny; 4 brak pliku; 7 plik nie jest poprawnym PDF |
| bez `--flavour` | profil z deklaracji w XMP pliku; brak deklaracji → 1b |

Kiedy co innego: struktura i naprawa PDF — `qpdf --check`, `pdfcpu validate`; preflight drukarni
(spad, CMYK, rozdzielczość) — `danaco-preflight`; wytworzenie PDF/A — `typst --pdf-standard a-2b`,
`weasyprint --pdf-variant pdf/a-2b`, `unoconvert --filter-option SelectPdfVersion=2`, `ocrmypdf`.

## Profile

| Potrzeba | `--flavour` |
|---|---|
| archiwum, e-urząd, sąd, „PDF/A” bez szczegółów | `2b` |
| starszy system żąda PDF/A-1 (bez przezroczystości) | `1b` |
| PDF z załącznikiem (XML e-faktury, arkusz) | `3b` |
| tekst wyszukiwalny i kopiowalny z gwarancją | `2u` |
| dostępność (EAA, administracja) | `ua1` (`ua2` dla PDF 2.0) |
| wszystkie profile | `verapdf -l` |

## Przepisy

### Zgodny, niezgodny i podsumowanie reguł

```bash przepis
printf '#set document(title: "Umowa")\n#set text(lang: "pl")\n= Umowa\nTreść.\n' > d.typ
typst compile --ignore-system-fonts --pdf-standard a-2b d.typ archiwum.pdf
typst compile --ignore-system-fonts d.typ zwykly.pdf
verapdf --flavour 2b --format text archiwum.pdf | cut -c1-4
verapdf --flavour 2b zwykly.pdf > raport.xml 2>/dev/null || echo kod=$?
python3 $SKILL_DIR/scripts/podsumuj-raport.py < raport.xml | sed "s#$PWD/##" || true
# oczekiwane: PASS
# oczekiwane: kod=1
# oczekiwane: zwykly.pdf: NIEZGODNY z PDF/A-2b validation profile
# oczekiwane: 6.6.4-1 [1x] The PDF/A version and conformance level
# limit: 300
```

Raport tekstowy podaje tylko PASS albo FAIL. `scripts/podsumuj-raport.py` czyta raport XML
(domyślny format) i wypisuje niezaliczone klauzule z liczbą wystąpień i opisem; kod skryptu:
0 wszystkie zgodne, 1 są niezgodne, 2 błąd parsowania.

### PDF/UA i raport HTML dla klienta

```bash przepis
printf '#set document(title: "Umowa")\n#set text(lang: "pl")\n= Umowa\nTreść.\n' > d.typ
typst compile --ignore-system-fonts --pdf-standard ua-1 d.typ dostepny.pdf
verapdf --flavour ua1 --format text dostepny.pdf | cut -c1-4
verapdf --flavour ua1 --format html dostepny.pdf > raport.html 2>/dev/null; grep -c -i '<html' raport.html
# oczekiwane: PASS
# oczekiwane: 1
# limit: 300
```

### Partia plików i kody błędów

```bash przepis
printf '= A\n' > a.typ; mkdir -p partia
typst compile --ignore-system-fonts --pdf-standard a-2b a.typ partia/a.pdf
typst compile --ignore-system-fonts a.typ partia/b.pdf
verapdf --flavour 2b -r partia 2>/dev/null > partia.xml || true
python3 $SKILL_DIR/scripts/podsumuj-raport.py < partia.xml | sed 's#.*/partia/##' | cut -c1-14 || true
verapdf brak.pdf > /dev/null 2>&1 || echo kod-brak=$?
printf 'to nie pdf' > x.pdf; verapdf x.pdf > /dev/null 2>&1 || echo kod-zly=$?
verapdf -f text a.pdf 2>&1 | grep -o 'Illegal --flavour argument:text' || true
# oczekiwane: a.pdf: ZGODNY
# oczekiwane: b.pdf: NIEZGOD
# oczekiwane: kod-brak=4
# oczekiwane: kod-zly=7
# oczekiwane: Illegal --flavour argument:text
# limit: 300
```

`-f` to `--flavour` (profil), nie format; format raportu tylko długo: `--format text|xml|json|html`.
`-o` to `--off` (wyłącza walidację), nie plik wyjściowy — raport zapisuj przekierowaniem. W potoku
`verapdf … | grep` kod wyjścia dotyczy `grep`; kod veraPDF bierz z przekierowania do pliku.

## Najczęstsze niezgodności

| Klauzula | Znaczenie | Naprawa |
|---|---|---|
| 6.6.4-1 (PDF/A-2) | brak identyfikacji PDF/A w XMP | wytwarzaj od razu w wariancie PDF/A |
| 6.7.2 / 6.6.2 | brak metadanych XMP | jw. albo konwersja `gs` |
| 6.1.3 | brak `ID` w trailerze albo szyfrowanie | wariant PDF/A; `qpdf --decrypt` za zgodą właściciela |
| 6.2.3 / 6.2.4 | DeviceRGB bez OutputIntent | wariant PDF/A albo `gs` z profilem sRGB |
| 6.2.8-3 | obraz z `Interpolate true` | WeasyPrint: CSS `image-rendering: crisp-edges` |
| 6.3.x | krój nieosadzony | osadzanie w generatorze (`pdffonts`: `emb yes`) |
| PDF/UA 7.1-9 | brak tytułu dokumentu | tytuł w źródle, wariant UA |
| PDF/UA 7.3 | obraz bez tekstu alternatywnego | `alt` w źródle |

## Pliki paczki

- `scripts/podsumuj-raport.py` — podsumowanie raportu XML (wynik, profil, niezaliczone klauzule z liczbą wystąpień); użyj w kontroli jakości przed wysyłką i przy diagnozie, dlaczego plik nie przechodzi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `verapdf` · danaco-id-0469 · plik `SKILL.md`
