---
name: typst
description: "typst 0.15.1 składa dokumenty z języka znaczników Typst do PDF, PNG, SVG i eksperymentalnie HTML w dziesiątkach milisekund: tabele, wzory bez LaTeX, kroje marki z --font-path, dane z CSV i JSON, jeden szablon i wiele wariantów przez --input, PDF/A i PDF/UA, PDF znakowany domyślnie, reprodukowalny plik. Używaj zawsze, gdy trzeba złożyć PDF od zera: raport, oferta, certyfikaty seryjne, dokumentacja, wzór do grafiki, silnik PDF dla pandoc. Pakiety @preview bez sieci daje typst-offline, gotowy dokument LaTeX tectonic, PDF z HTML i CSS weasyprint lub vivliostyle, raport z wykonywanym kodem quarto."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0464
  program: typst
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.15.1"
---

# typst

Najszybsza droga do PDF wysokiej jakości. Czas wywołania zależy głównie od skanowania fontów
systemowych (816 rodzin, ok. 300 ms); sam skład strony to kilkadziesiąt milisekund.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `typst` → dowiązanie do `/danaco-nexus/danaco-programs/dokumenty/typst/program/typst` |
| wersja | typst 0.15.1 (9dfd3a08) |
| fonty wbudowane | Libertinus Serif (domyślny), New Computer Modern (+ Math), DejaVu Sans Mono |
| kroje marki | `--font-path /danaco-nexus/danaco-programs/zasoby/kroje` (np. Archivo, Figtree, Source Serif 4) |
| pakiety `@preview` | zwykły `typst` pobiera je z sieci do pamięci podręcznej konta; bez sieci — `typst-offline` |
| kody wyjścia | 0 sukces (także z ostrzeżeniami, np. brak kroju); 1 błąd składu |

Kiedy co innego: dokument LaTeX klienta (`.tex`, `.cls`) — `tectonic`; PDF z gotowego HTML i CSS —
`weasyprint`, `vivliostyle`; raport z kodem Pythona lub R — `quarto`; Markdown do PDF — `pandoc
--pdf-engine=typst`; edytowalny DOCX — `libreoffice`, `pandoc`.

## Podpolecenia i opcje

| Zapis | Działanie |
|---|---|
| `compile WE.typ [WY]` | jednorazowy skład; format z rozszerzenia albo `-f pdf/png/svg/html` |
| `watch` | ponowny skład przy zmianie pliku — nie używaj w zadaniu agenta, nigdy się nie kończy |
| `eval 'WYR' --in WE.typ` | wartość wyrażenia w kontekście dokumentu (zastępuje przestarzałe `query`) |
| `fonts`, `init`, `info` | lista rodzin krojów, projekt z szablonu, diagnostyka |
| `--ignore-system-fonts`, `--font-path DIR` | pominięcie 816 fontów systemowych, własny katalog krojów |
| `--input k=w` | wartość `sys.inputs.k` w dokumencie |
| `--root DIR` | korzeń projektu dla ścieżek `/…` i plików spoza katalogu dokumentu |
| `--pdf-standard a-2b`/`a-3b`/`ua-1`… | PDF/A, PDF/UA |
| `--pages 1,3-5`, `--ppi N` | wybrane strony, rozdzielczość PNG (domyślnie 144) |
| `--diagnostic-format short` | błąd w jednym wierszu `plik:wiersz:kolumna: error: …` |
| `--features html` | eksport HTML (w rozwoju, niekompletny) |

## Przepisy

### Raport z szablonu z danymi z wiersza poleceń

```bash przepis
cp $SKILL_DIR/assets/raport.typ .
typst compile --ignore-system-fonts raport.typ raport.pdf --input tytul="Raport Q3" --input klient="Łódź Sp. z o.o."
pdftotext raport.pdf - | head -2; pdfinfo raport.pdf | grep -E '^(Title|Tagged)'
# oczekiwane: Raport Q3
# oczekiwane: dla: Łódź Sp. z o.o.
# oczekiwane: Title:           Raport Q3
# oczekiwane: Tagged:          yes
```

Jeden plik `.typ` i wiele wywołań z różnym `--input` to wzorzec dla certyfikatów, ofert i faktur
seryjnych. `#set text(lang: "pl")` w szablonie włącza polskie dzielenie wyrazów.

### Kroje marki i szybki skład

```bash przepis
printf '#set text(font: "Archivo", lang: "pl")\n= Danaco\nZażółć gęślą jaźń.\n' > marka.typ
typst compile --ignore-system-fonts --font-path /danaco-nexus/danaco-programs/zasoby/kroje marka.typ marka.pdf
pdffonts marka.pdf | grep -c Archivo
printf '#set text(font: "Brak Kroju")\nTekst\n' > zly.typ
typst compile --ignore-system-fonts zly.typ zly.pdf 2>&1 | head -1; echo kod=$?
# oczekiwane: 2
# oczekiwane: warning: unknown font family: brak kroju
# oczekiwane: kod=0
```

Nieznany krój to tylko ostrzeżenie i PDF w kroju zastępczym z kodem 0 — w skryptach sprawdzaj
`pdffonts` albo traktuj `unknown font family` w stderr jako błąd. Nazwę rodziny bierz z
`typst fonts --font-path …`, nie z nazwy pliku. `--ignore-system-fonts` skraca wywołanie z ok. 300 ms
do ok. 30 ms.

### PDF/A do archiwum z walidacją

```bash przepis
printf '#set text(lang: "pl")\n= Umowa\nTreść umowy.\n' > umowa.typ
typst compile --ignore-system-fonts --pdf-standard a-2b umowa.typ umowa.pdf
verapdf --flavour 2b --format text umowa.pdf | cut -c1-4
typst compile --ignore-system-fonts umowa.typ zwykly.pdf
verapdf --flavour 2b --format text zwykly.pdf > v.txt || echo kod=$?; cut -c1-4 v.txt
# oczekiwane: PASS
# oczekiwane: kod=1
# oczekiwane: FAIL
# limit: 300
```

Zwykły PDF nie jest PDF/A (verapdf: FAIL, kod 1); profil trzeba wskazać przy składzie. `ua-1` daje PDF/UA (dostępność).

### Strony do PNG, wybór stron i dane z CSV i JSON

```bash przepis
printf '#for i in range(3) [= Strona #(i+1)\n#pagebreak(weak: true)]\n' > m.typ
typst compile --ignore-system-fonts m.typ m.png 2> b.txt || head -1 b.txt
typst compile --ignore-system-fonts m.typ 'str-{0p}-z-{t}.png'; ls str-*
typst compile --ignore-system-fonts --no-pdf-tags --pages 1,3 m.typ wybrane.pdf; pdfinfo wybrane.pdf | grep Pages
mkdir -p proj dane; printf 'miasto,ludnosc\nŁódź,650000\n' > proj/m.csv; printf '{"suma": 1249.5}' > dane/d.json
printf '#table(columns: 2, ..csv("m.csv").flatten())\nSuma: #json("/dane/d.json").suma\n' > proj/r.typ
typst compile --ignore-system-fonts --root . proj/r.typ r.pdf && pdftotext r.pdf - | grep -E 'Łódź|Suma'
# oczekiwane: cannot export multiple images without a page number template
# oczekiwane: str-3-z-3.png
# oczekiwane: Pages:           2
# oczekiwane: Łódź
# oczekiwane: Suma: 1249.5
```

PNG i SVG z wielu stron wymagają wzorca `{p}`, `{0p}` lub `{t}` w nazwie. `--pages` wyłącza
znakowanie PDF (ostrzeżenie `implies --no-pdf-tags`). Ścieżka `/…` w dokumencie liczy się od
`--root`; `../` poza korzeń kończy się błędem `would escape the project root`.

### Błędy do parsowania, metadane i reprodukowalny plik

```bash przepis
printf '= Tytul\n#table(columns: 2, [A]\n' > blad.typ
typst compile --ignore-system-fonts --diagnostic-format short blad.typ b.pdf || echo kod=$?
printf '#metadata((tytul: "Raport", autor: "Danaco")) <meta>\n= X\n' > meta.typ
typst eval 'query(<meta>).map(it => it.value)' --in meta.typ
SOURCE_DATE_EPOCH=1700000000 typst compile --ignore-system-fonts meta.typ r1.pdf; sleep 1
SOURCE_DATE_EPOCH=1700000000 typst compile --ignore-system-fonts meta.typ r2.pdf; cmp r1.pdf r2.pdf && echo identyczne
# oczekiwane: blad.typ:2:6: error: unclosed delimiter
# oczekiwane: kod=1
# oczekiwane: [{"tytul":"Raport","autor":"Danaco"}]
# oczekiwane: identyczne
```

`typst query` działa, ale jest przestarzałe (ostrzeżenie); wynik `eval` to JSON dla `jq`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| PDF w innym kroju, kod 0 | nieznana rodzina — tylko ostrzeżenie | `typst fonts`, `pdffonts`, `--font-path` |
| każde wywołanie ok. 300 ms | skanowanie fontów systemowych | `--ignore-system-fonts` z `--font-path` |
| `failed to load package … Permission denied` | `typst-offline` i wersja spoza lokalnej kopii | wersja z kopii albo zwykły `typst` |
| zadanie nie kończy się | `typst watch` | `typst compile` |
| `file not found (searched at …)` | ścieżka `/…` bez `--root` | `--root` na katalog projektu |
| `html export is only available when --features html is passed` | HTML jest funkcją w rozwoju | `--features html` albo `pandoc` |
| spis treści po angielsku | domyślny tytuł `outline` | `#outline(title: "Spis treści")` i `lang: "pl"` |

## Pliki paczki

- `assets/raport.typ` — szablon raportu (nagłówek, stopka z numeracją, spis treści, `--input`); kopiuj do projektu jako punkt wyjścia.
- `references/skladnia-i-wzorce.md` — sięgnij przy pisaniu dokumentu: składnia, reguły `set` i `show`, nagłówki i stopki, obrazy, wzory dla grafiki i animacji, tabele z danych, integracje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typst` · danaco-id-0464 · plik `SKILL.md`
