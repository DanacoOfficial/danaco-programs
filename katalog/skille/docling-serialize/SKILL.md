---
name: docling-serialize
description: "docling-serialize (Docling Core 2.97.1) zapisuje gotowy DoclingDocument — plik JSON albo YAML z docling convert --to json — w innym formacie bez ponownej, wolnej analizy i bez modeli, w około sekundę: Markdown, HTML (także widok strona obok struktury -s, z obrazami osadzonymi albo bez), tekst, DocTags ze współrzędnymi, JSON albo archiwum DocLang .dclx ze stronami PNG. Używaj, gdy pada: zrób z wyniku docling Markdown albo HTML, podgląd strony obok rozpoznanej struktury, DocTags dla modelu, eksport do .dclx, inny format bez ponownej konwersji PDF. Pierwszą konwersję dokumentu robi docling, walidację DocLang doclang."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0393
  program: docling-serialize
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "Docling Core 2.97.1 (docling 2.129.0)"
---

# docling-serialize

Konwersja dokumentu przez `docling` trwa dziesiątki sekund i ładuje modele. Zapisany przy niej JSON
zawiera cały wynik: tekst, poziomy, tabele, współrzędne i obrazy stron. `docling-serialize` czyta ten
plik i zapisuje dowolny inny format w około sekundę — dlatego przy każdej konwersji `docling`
dodawaj `--to json`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `docling-serialize` w środowisku `dokumenty/python-dokumenty/srodowisko` |
| wersja | Docling Core 2.97.1 (`--version`) |
| wejście | `.json` albo `.yaml` z `docling convert --to json`; PDF i DOCX odrzuca (`Unsupported source file type: .pdf`) |
| czas | ok. 1 s na dokument jednostronicowy, bez modeli |

Kiedy co innego: pierwsza konwersja PDF, DOCX, skanu — `docling`; walidacja i pakowanie znaczników
DocLang — `doclang`; podgląd w oknie na komputerze z pulpitem — `docling-view` (alias pakietu docling).

## Opcje

| Opcja | Działanie |
|---|---|
| `--to`, `-t` | `markdown`, `html` (domyślnie), `text`, `doctags`, `json`, `dclx` |
| `--output`, `-o` | plik wyniku; bez niego formaty tekstowe idą na stdout; dla `dclx` wymagane |
| `--split-page-view`, `-s` | HTML: obraz strony obok rozpoznanej struktury (kontrola jakości konwersji) |
| `--embed-images` / `--no-embed-images` | HTML: obrazy jako base64 (domyślnie) albo bez nich |

## Przepisy

Przepisy używają `assets/oferta.yaml` — wyniku `docling convert` jednostronicowej oferty.

### Markdown i tekst bez ponownej konwersji

```bash przepis
docling-serialize "$SKILL_DIR/assets/oferta.yaml" --to markdown 2>/dev/null > oferta.md
grep -E '^## |Podstawowy' oferta.md
docling-serialize "$SKILL_DIR/assets/oferta.yaml" --to text 2>/dev/null | head -1
# oczekiwane: ## Oferta dla klienta
# oczekiwane: | Podstawowy  | 1 200,00 zł  |
# oczekiwane: Oferta dla klienta
```

### Podgląd HTML strona obok struktury

```bash przepis
# opcja-spoza-pomocy: --no-embed-images — pomoc ucina nazwę w tabeli („--no-embed-ima…”), działanie sprawdzone 10.10.2026
docling-serialize "$SKILL_DIR/assets/oferta.yaml" --to html -s -o podglad.html 2>/dev/null
docling-serialize "$SKILL_DIR/assets/oferta.yaml" --to html --no-embed-images -o lekki.html 2>/dev/null
grep -c '<img' podglad.html
python3 -c "import os; print('podgląd większy:', os.path.getsize('podglad.html') > 10 * os.path.getsize('lekki.html'))"
# oczekiwane: 1
# oczekiwane: podgląd większy: True
```

`podglad.html` (ok. 50 KB) pokazuje obraz strony obok tego, co docling rozpoznał — najszybszy
sposób, by klient albo redaktor ocenił, czy tabela i kolejność czytania są dobre. Wersja bez
obrazów (ok. 4 KB) nadaje się do osadzenia w innym dokumencie.

### DocTags ze współrzędnymi i archiwum DocLang

```bash przepis
docling-serialize "$SKILL_DIR/assets/oferta.yaml" --to doctags 2>/dev/null | head -2
docling-serialize "$SKILL_DIR/assets/oferta.yaml" --to dclx -o oferta.dclx 2>/dev/null
python3 -c "import zipfile; print(sorted(zipfile.ZipFile('oferta.dclx').namelist()))"
docling-serialize "$SKILL_DIR/assets/oferta.yaml" --to dclx 2>&1 | grep -o 'output is required' || true
# oczekiwane: <doctag><section_header_level_1><loc_
# oczekiwane: ['[Content_Types].xml', '_rels/.rels', 'document.xml', 'pages/1.png']
# oczekiwane: output is required
```

DocTags to zwarty zapis struktury z położeniem (`<loc_…>` w siatce 0–500) — format wejścia i
wyjścia modeli SmolDocling i Granite-Docling. Archiwum `.dclx` waliduje i rozpakowuje `doclang`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unsupported source file type: .pdf` | podano dokument źródłowy | najpierw `docling convert … --to json` |
| `--to doclang` odrzucone | archiwum DocLang to format `dclx` | `--to dclx -o plik.dclx` |
| `--output is required when --to dclx` | archiwum nie idzie na stdout | `-o plik.dclx` |
| `document.xml` z `.dclx` nie przechodzi `doclang validate` bez `-n` | znaczniki bez przestrzeni nazw | `doclang validate document.xml -n` |
| komunikat `Preset 'granite_vision_v4' already registered…` | informacja biblioteki przy starcie | ignoruj albo `2>/dev/null` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/oferta.yaml` | do prób formatów i jako wzór struktury DoclingDocument (teksty, grupy, tabela, strona z obrazem) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docling-serialize` · danaco-id-0393 · plik `SKILL.md`
