---
name: vivliostyle
description: "vivliostyle 11.3.3 (Vivliostyle.js 2.45.1 w Chrome 153) składa książki, raporty i księgi znaku z HTML albo Markdown do PDF i EPUB według CSS Paged Media: nagłówki bieżące, „Strona X z Y”, spis treści z kropkami i numerami stron, przypisy dolne, tabele z nagłówkiem powtarzanym na każdej stronie, rozmiary A5–A3 i własne, znaczniki cięcia ze spadem, pełny nowoczesny CSS (grid, flexbox, zmienne). Używaj zawsze, gdy pada: złóż raport lub książkę z HTML lub Markdown do PDF z podziałem na strony, PDF ze znacznikami cięcia dla drukarni, EPUB z manuskryptu. Prostszy HTML do PDF bez przeglądarki to weasyprint, dokument od zera typst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0470
  program: vivliostyle
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "cli 11.3.3, core 2.45.1"
---

# vivliostyle

Skład w prawdziwej przeglądarce: CSS działa tak jak na stronie, a reguły druku (`@page`, liczniki,
`string-set`, `float: footnote`) — lepiej niż w pagedjs-cli. Każde wywołanie uruchamia Chrome
(ok. 5–8 s).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `vivliostyle` → nakładka (Node z `kod/node`, `CHROME_PATH=…/bin/chrome`) |
| wersja | cli 11.3.3, core 2.45.1, Chrome 153 |
| uruchamianie | `env -u DISPLAY vivliostyle build …` (przeglądarka bez ekranu) |
| `-p` / `--press-ready` | nie używaj: pobiera obraz Docker 3,9 GB, a w kontenerze Ghostscript nie zapisuje wyniku — kończy się „Built successfully” i kodem 0, PDF nie jest PDF/X |
| tryb `--render-mode docker` | przestarzały, nie używaj |

Kiedy co innego: HTML do PDF bez przeglądarki, CMYK i PDF/A — `weasyprint`; szybciej, bez długich
tabel — `pagedjs-cli`; dokument od zera — `typst`; raport z kodem — `quarto`; PDF/X — konwersja
gotowego PDF przez `gs`.

## Opcje `build`

| Opcja | Działanie |
|---|---|
| `-d`, `--single-doc` | wejście to jeden plik HTML (bez konfiguracji) |
| `-o PLIK`, `-f pdf/epub/webpub` | wynik (format z rozszerzenia); para `-o … -f …` może się powtarzać |
| `-s A5/A4/A3/B5/letter/…` albo `-s 182mm,257mm` | rozmiar strony |
| `-m`, `--bleed 3mm` | znaczniki cięcia i spad |
| `--css "…"`, `-T motyw` | dodatkowy CSS, motyw |
| `-c vivliostyle.config.js` | projekt wieloplikowy (`vivliostyle init` tworzy konfigurację) |
| `-t S` | limit czasu (domyślnie 300 s) |

## Przepisy

### Raport z CSS Paged Media

```bash przepis
cp $SKILL_DIR/assets/raport-paged.html raport.html
env -u DISPLAY vivliostyle build raport.html -d -o raport.pdf > l.txt 2>&1; echo kod=$?
pdfinfo raport.pdf | grep -E '^(Title|Pages|Page size)'
pdftotext -layout raport.pdf - | grep -oE 'Wyniki finansowe \.+3|Strona 1 z 5|Przypis dolny' | sort -u
pdftotext -f 4 -l 4 -layout raport.pdf - | grep -c 'Miesiąc *Przychód'
# oczekiwane: kod=0
# oczekiwane: Title:           Raport testowy Danaco
# oczekiwane: Pages:           5
# oczekiwane: Strona 1 z 5
# oczekiwane: Przypis dolny
# oczekiwane: 1
# limit: 300
```

Wzorzec pokazuje działające reguły: `@top-center { content: string(rozdzial) }` z `string-set`,
`counter(page)`/`counter(pages)`, `leader('.') target-counter(attr(href), page)` w spisie treści,
`float: footnote`, `thead { display: table-header-group }` (nagłówek tabeli na każdej stronie —
tu na stronie 4). Tytuł PDF pochodzi z `<title>`.

### Markdown, A5, znaczniki cięcia i EPUB

```bash przepis
printf '# Rozdział pierwszy\n\nZażółć gęślą jaźń.\n\n# Rozdział drugi\n\nTekst.\n' > k.md
env -u DISPLAY vivliostyle build k.md -o k.pdf -s A5 > /dev/null 2>&1; pdfinfo k.pdf | grep -E '^(Title|Page size)'
env -u DISPLAY vivliostyle build k.md -o kc.pdf -s A5 -m --bleed 3mm > /dev/null 2>&1; pdfinfo kc.pdf | grep 'Page size'
env -u DISPLAY vivliostyle build k.md -o k.epub > /dev/null 2>&1; file k.epub
# oczekiwane: Title:           Rozdział pierwszy
# oczekiwane: 419.528 x 595.276 pts
# oczekiwane: 510.236 x 685.985 pts
# oczekiwane: EPUB document
# limit: 300
```

A5 to 148 × 210 mm; ze znacznikami cięcia strona rośnie o spad i pole na znaczniki. Markdown nie
łamie strony przed rozdziałem — dodaj CSS `h1 { break-before: page; }` (`--css` albo motyw). Tytuł
dokumentu z Markdown to pierwszy nagłówek.

### Metadane w trybie jednego pliku

```bash przepis
printf '<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>Tytuł z HTML</title></head><body><p>Treść</p></body></html>\n' > m.html
env -u DISPLAY vivliostyle build m.html -d -o m.pdf --title "Tytuł z CLI" > /dev/null 2>&1
pdfinfo m.pdf | grep '^Title'
# oczekiwane: Title:           Tytuł z HTML
# limit: 300
```

W trybie `-d` opcje `--title`, `--author`, `-l` nie trafiają do PDF — ustaw `<title>`,
`<meta name="author">` i `lang` w HTML. W projekcie z `vivliostyle.config.js` pola `title`
i `author` działają; nazwa pliku wynikowego bez `-o` pochodzi wtedy z `title`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Built successfully”, a PDF nie jest PDF/X; pobrany obraz Docker | `-p` uruchamia press-ready w kontenerze, zapis się nie udaje | bez `-p`; PDF/X przez `gs` na gotowym PDF |
| szerokie odstępy w justowanym tekście | Chrome nie ma polskich wzorców dzielenia, `hyphens: auto` nie działa | miękkie dywizy `dziel-wyrazy plik.html` przed składem albo `text-align: left` |
| wynik pod inną nazwą | projekt bez `-o` bierze nazwę z `title` | zawsze `-o` |
| wszystkie rozdziały Markdown na jednej stronie | brak reguły łamania | `h1 { break-before: page; }` |
| tytuł PDF „Vivliostyle Viewer” albo z HTML mimo `--title` | tryb `-d` ignoruje metadane z CLI | `<title>` w HTML |

## Pliki paczki

- `assets/raport-paged.html` — wzorzec raportu z regułami CSS Paged Media; kopiuj jako punkt wyjścia raportu albo księgi znaku.
- `references/css-druku.md` — sięgnij przy pisaniu CSS do druku: reguły `@page`, porównanie z pagedjs-cli, polskie dzielenie wyrazów, projekt wieloplikowy, kontrola wyniku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vivliostyle` · danaco-id-0470 · plik `SKILL.md`
