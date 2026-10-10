---
name: typst-offline
description: "typst-offline uruchamia typst 0.15.1 z lokalną kopią 58 pakietów Typst Universe, więc importy @preview działają bez sieci: diagramy cetz i fletcher, wykresy lilaq i cetz-plot, slajdy touying, kody QR i kreskowe tiaoma, szablony listu (letter-pro), faktury (invoice-maker, invoice-pro), CV (brilliant-cv), raportu i książki, ramki showybox, kod codly. Używaj zawsze, gdy dokument Typst importuje pakiet @preview, gdy trzeba zrobić slajdy, fakturę, list firmowy, diagram albo kod QR w Typst bez dostępu do sieci, albo gdy powtarzalny skład nie może zależeć od pobierania. Dokument bez pakietów składa zwykły typst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0465
  program: typst-offline
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "typst 0.15.1, 58 pakietów"
---

# typst-offline

Nakładka ustawia `TYPST_PACKAGE_CACHE_PATH` na kopię pakietów tylko do odczytu i uruchamia ten sam
kompilator co `typst`. Wszystkie opcje `typst` (`--ignore-system-fonts`, `--input`, `--pdf-standard`)
działają bez zmian. Import działa wyłącznie z wersją obecną w kopii.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `typst-offline` → `/danaco-nexus/danaco-programs/bin/typst-offline` (skrypt `sh`) |
| kompilator | `/danaco-nexus/danaco-programs/dokumenty/typst/program/typst` 0.15.1 |
| kopia pakietów | `/danaco-nexus/danaco-programs/dokumenty/typst-pakiety/pakiety/preview` — 58 pakietów, 22 MB, tylko do odczytu |
| wykaz wersji | `references/pakiety.md` albo `ls …/pakiety/preview/<pakiet>/` |
| zmienna z otoczenia | ustawiony wcześniej `TYPST_PACKAGE_CACHE_PATH` ma pierwszeństwo przed kopią |

Kiedy co innego: dokument bez `@preview` albo pakiet spoza kopii przy dostępnej sieci — `typst`
(pobierze go do pamięci podręcznej konta); slajdy z Markdown — `marp`, `slidev`; dokument LaTeX —
`tectonic`. Brakujący pakiet do kopii dodaje administrator katalogu programów.

## Najważniejsze pakiety

| Zadanie | Pakiet i wersja |
|---|---|
| diagram przepływu, strzałki | `@preview/fletcher:0.5.8` |
| rysunek, oś, wykres | `@preview/cetz:0.5.2`, `@preview/cetz-plot:0.1.4`, `@preview/lilaq:0.6.0` |
| slajdy 16:9 | `@preview/touying:0.8.0` |
| kod QR, EAN, Code 128 | `@preview/tiaoma:0.3.0` |
| list firmowy | `@preview/letter-pro:3.0.0`, `@preview/letterloom:3.0.2` |
| faktura | `@preview/invoice-maker:1.1.0`, `@preview/invoice-pro:0.4.2` |
| wzory w składni LaTeX | `@preview/mitex:0.2.6` |
| ramki, kod z numeracją | `@preview/showybox:2.0.4`, `@preview/codly:1.3.0` |

## Przepisy

### Diagram i kody z pakietów, bez sieci

```bash przepis
cat > d.typ <<'EOF'
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#import "@preview/tiaoma:0.3.0"
#diagram(node((0,0), [Zamówienie]), edge("->"), node((1,0), [Faktura]))
#tiaoma.qrcode("https://danaco.pl", width: 3cm)
#tiaoma.ean("5901234123457")
EOF
typst-offline compile --ignore-system-fonts d.typ d.pdf && pdftotext d.pdf - | tr '\n' ' '
# oczekiwane: Zamówienie
# oczekiwane: Faktura
```

### Slajdy touying

```bash przepis
cat > slajdy.typ <<'EOF'
#import "@preview/touying:0.8.0": *
#import themes.simple: *
#show: simple-theme.with(aspect-ratio: "16-9")
= Oferta
== Zakres
Zażółć gęślą jaźń.
== Cena
1 249 zł
EOF
typst-offline compile --ignore-system-fonts slajdy.typ slajdy.pdf
pdfinfo slajdy.pdf | grep -E '^(Pages|Page size)'
# oczekiwane: Pages:           3
# oczekiwane: 841.89 x 473.563 pts
```

Nagłówek `=` otwiera sekcję (slajd tytułowy), `==` — kolejny slajd.

### Wersja spoza kopii

```bash przepis
ls /danaco-nexus/danaco-programs/dokumenty/typst-pakiety/pakiety/preview/cetz/
printf '#import "@preview/cetz:0.4.2"\n' > zla.typ
timeout 60 typst-offline compile --ignore-system-fonts zla.typ zla.pdf > b.txt 2>&1 || echo kod=$?
grep -o 'failed to load package.*Permission denied' b.txt
# oczekiwane: 0.5.2
# oczekiwane: kod=1
# oczekiwane: failed to load package (failed to create temporary package directory: Permission denied
```

Przy wersji spoza kopii typst próbuje ją pobrać do katalogu tylko do odczytu. Zmień import na
wersję z `ls` albo, gdy sieć jest dostępna, użyj zwykłego `typst`.

### Projekt z szablonu i brakujące kroje

```bash przepis
typst-offline init @preview/letter-pro:3.0.0 list > /dev/null && ls list
typst-offline compile list/main.typ list.pdf 2> ostrz.txt; echo kod=$?
grep -m1 -o 'unknown font family: [a-z ]*' ostrz.txt
# oczekiwane: main.typ
# oczekiwane: kod=0
# oczekiwane: unknown font family: source sans pro
```

Szablony z Typst Universe zakładają kroje, których serwer może nie mieć (tu Source Sans Pro) —
PDF powstaje w kroju zastępczym. Ustaw krój dostępny na serwerze (parametr szablonu albo
`#set text(font: …)` z `--font-path /danaco-nexus/danaco-programs/zasoby/kroje`) i sprawdź `pdffonts`.
`init` bez wersji (`@preview/letter-pro`) szuka najnowszej w sieci — podawaj wersję z kopii.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `downloading @preview/…`, potem `Permission denied` | wersja spoza kopii | wersja z `references/pakiety.md` |
| `unknown font family` w szablonie | krój spoza serwera | krój z `zasoby/kroje`, kontrola `pdffonts` |
| pakiety z innego katalogu | `TYPST_PACKAGE_CACHE_PATH` ustawiony w otoczeniu | `env -u TYPST_PACKAGE_CACHE_PATH typst-offline …` |
| zadanie nie kończy się | `typst-offline watch` | `compile` |

## Pliki paczki

- `references/pakiety.md` — wszystkie 58 pakietów z wersjami i opisem; czytaj przed każdym importem `@preview`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typst-offline` · danaco-id-0465 · plik `SKILL.md`
