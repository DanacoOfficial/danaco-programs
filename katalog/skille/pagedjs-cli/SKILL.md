---
name: pagedjs-cli
description: "pagedjs-cli 0.4.3 (Paged.js w Chromium bez okna): skład HTML z CSS Paged Media do PDF — rozmiar strony i marginesy z @page, numeracja „Strona X z Y”, nagłówki bieżące (string-set), spis treści z numerami stron (target-counter), przypisy dolne (float: footnote), rozdziały od nowej strony, zakładki PDF z nagłówków, dodatkowy arkusz stylu, eksport przetworzonego HTML do diagnozy układu. Używaj zawsze, gdy księga znaku, raport, broszura albo regulamin z numeracją ma być złożony z HTML i CSS jak strona WWW, gdy trzeba dołożyć numerację, nagłówki i spis treści do dokumentu HTML albo zbadać, czemu element trafia na złą stronę. Prosty HTML do PDF i PDF/A robi weasyprint, książki i długie tabele vivliostyle, skład od zera typst."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0426
  program: pagedjs-cli
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.4.3"
---

# pagedjs-cli

Paged.js dzieli dokument HTML na strony według reguł CSS Paged Media (`@page`, marginalia,
liczniki, przypisy), a Chromium bez okna drukuje wynik do PDF. Cały wygląd dokumentu siedzi w CSS:
opcje wiersza poleceń dotyczące rozmiaru strony w tej wersji nie działają, więc rozmiar, orientację
i marginesy ustawiaj w `@page`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pagedjs-cli` → nakładka `bin/pagedjs-cli` → `kod/node/lib/node_modules/pagedjs-cli` |
| wersja | 0.4.3 (z rejestru; `--version` nie istnieje — `unknown option`) |
| przeglądarka | Chromium z `web/playwright` (nakładka ustawia `PUPPETEER_EXECUTABLE_PATH`, jeśli nie wskazuje istniejącego pliku) |
| czas | ok. 2 s na dokument kilkustronicowy, prawie cały na start Chromium |
| uruchamianie | `env -u DISPLAY pagedjs-cli …` — bez zależności od wspólnego ekranu `:99` |
| kontrola | `pdfinfo`, `pdftotext -layout`, `scripts/sprawdz-pdf.py` (strony, rozmiar w mm, zakładki) |

Kiedy co innego: HTML do PDF bez numeracji i nagłówków, PDF/A, faktury — `weasyprint` (bez Chromium);
spis treści z kropkami prowadzącymi, tabele powtarzające nagłówek na kolejnych stronach, książki —
`vivliostyle`; dokument od zera — `typst`; operacje na gotowym PDF — `qpdf`, `pdfcpu`.

## Przepisy

### Księga z numeracją i nagłówkiem bieżącym

```bash przepis
cp "$SKILL_DIR/assets/ksiega.html" .
env -u DISPLAY pagedjs-cli ksiega.html -o ksiega.pdf > log.txt 2>&1
python3 "$SKILL_DIR/scripts/sprawdz-pdf.py" ksiega.pdf | head -2
pdftotext ksiega.pdf - | grep -x -E '[0-9]/3'
# oczekiwane: strony: 3
# oczekiwane: rozmiar: 595 x 842 pt = 210 x 297 mm
# oczekiwane: 2/3
# oczekiwane: 3/3
```

Okładka nie ma numeru (`@page :first`), rozdziały zaczynają się od nowej strony (`break-before:
page`), a tytuł rozdziału wraca w nagłówku (`string-set` + `string()`). Szkielet: `assets/ksiega.html`.

### Spis treści z numerami stron, przypis i „Strona X z Y”

```bash przepis
cp "$SKILL_DIR/assets/raport.html" .
env -u DISPLAY pagedjs-cli raport.html -o raport.pdf > log.txt 2>&1
pdftotext -layout raport.pdf - > raport.txt
grep -o -E 'Wyniki finansowe … str\. [0-9]+|Strona 3 z 3|1\. Dane według sprawozdania' raport.txt
grep -c 'Miesiąc  ' raport.txt
# oczekiwane: Wyniki finansowe … str. 2
# oczekiwane: Strona 3 z 3
# oczekiwane: 1. Dane według sprawozdania
# oczekiwane: 1
```

`target-counter(attr(href), page)` wstawia numer strony celu odsyłacza, `float: footnote` przenosi
przypis na dół strony z numerem. Ostatni wiersz pokazuje ograniczenie: nagłówek tabeli
(`thead`) pojawił się tylko raz, choć tabela zajmuje dwie strony — w raporcie z długimi tabelami
wybierz `vivliostyle`. `leader('.')` w spisie treści unieważnia całą deklarację `content`
(pełna lista różnic: `references/css-paged-media.md`).

### Rozmiar i orientacja tylko z CSS

```bash przepis
cp "$SKILL_DIR/assets/ksiega.html" .
env -u DISPLAY pagedjs-cli ksiega.html -o poziomo.pdf --landscape > log1.txt 2>&1
python3 "$SKILL_DIR/scripts/sprawdz-pdf.py" poziomo.pdf | sed -n 2p
printf '@page { size: A5 landscape; }\n' > a5.css
env -u DISPLAY pagedjs-cli ksiega.html -o a5.pdf --style a5.css > log2.txt 2>&1
python3 "$SKILL_DIR/scripts/sprawdz-pdf.py" a5.pdf | sed -n 2p
# oczekiwane: rozmiar: 595 x 842 pt = 210 x 297 mm
# oczekiwane: rozmiar: 595 x 420 pt = 210 x 148 mm
```

`--landscape` i `--page-size` nie zmieniają wyniku; `--width`/`--height` zmieniają, ale w złej
skali (100×150 dało 27×40 mm). `--style` dokleja arkusz bez zmiany źródła — dobry sposób na
warianty (A5, wersja robocza) z jednego HTML.

### Zakładki PDF i eksport przetworzonego HTML

```bash przepis
cp "$SKILL_DIR/assets/ksiega.html" .
env -u DISPLAY pagedjs-cli ksiega.html -o pelne.pdf > l1.txt 2>&1
env -u DISPLAY pagedjs-cli ksiega.html -o h1.pdf --outline-tags h1 > l2.txt 2>&1
python3 "$SKILL_DIR/scripts/sprawdz-pdf.py" pelne.pdf | grep 'zakładki'
python3 "$SKILL_DIR/scripts/sprawdz-pdf.py" h1.pdf | grep 'zakładki'
env -u DISPLAY pagedjs-cli ksiega.html -o uklad.html -x > l3.txt 2>&1
grep -o 'class="pagedjs_page' uklad.html | wc -l
# oczekiwane: zakładki: 4
# oczekiwane: zakładki: 3
# oczekiwane: 13
```

Zakładki powstają zawsze — domyślnie z `h1,h2,h3`; `--outline-tags` zawęża poziomy. `-x` zapisuje
HTML po podziale na strony (kontenery `.pagedjs_page`, style Paged.js) — otwórz go w przeglądarce,
żeby zobaczyć, dlaczego element trafił na inną stronę.

### Limit czasu i kod błędu

```bash przepis
cp "$SKILL_DIR/assets/ksiega.html" .
env -u DISPLAY pagedjs-cli ksiega.html -o x.pdf -t 1 > t.txt 2>&1 || echo "kod=$?"
grep -o 'Navigation timeout of 1 ms exceeded' t.txt
pagedjs-cli --version > v.txt 2>&1 || grep -o "unknown option '--version'" v.txt
# oczekiwane: kod=1
# oczekiwane: Navigation timeout of 1 ms exceeded
# oczekiwane: unknown option '--version'
```

`-t` (ms) przerywa render czytelnym błędem i kodem 1 — w skryptach wsadowych zawsze go podawaj.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| A4 mimo `--landscape` / `--page-size` | opcje nieaktywne w 0.4.3 | `@page { size: A5 landscape }` w CSS albo `--style` |
| strona 27×40 mm po `--width 100 --height 150` | błędna skala opcji | rozmiar w `@page` w mm |
| Letter zamiast A4 | brak `size` w `@page` | zawsze `@page { size: A4 }` |
| spis treści bez numerów | `leader()` unieważnia `content` | `content: " … " target-counter(attr(href), page)` |
| nagłówek tabeli tylko na pierwszej stronie | Paged.js nie powtarza `thead` | `vivliostyle` albo krótsze tabele |
| justowany tekst z dziurami | Chromium nie dzieli polskich wyrazów | `dziel-wyrazy` przed składem albo `text-align: left` |
| wyjątek `ProgressEvent`, brak PDF | `--blockRemote` przy zasobie zdalnym | wszystkie zasoby lokalnie |
| `TypeError: page._client.send` | `--forceTransparentBackground` | `background: transparent` w CSS |
| brak kroju z Google Fonts | brak sieci z Chromium albo blokada | pliki krojów lokalnie (`@font-face` z `url()` względnym) |

Więcej: `references/opcje-i-stan-flag.md` (wszystkie opcje i co działa), `references/css-paged-media.md`
(cechy CSS, porównanie z vivliostyle, krój, dzielenie wyrazów, łańcuch księgi znaku).

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/ksiega.html` | szkielet księgi znaku: okładka, rozdziały od nowej strony, nagłówek bieżący, numeracja |
| `assets/raport.html` | raport z „Strona X z Y”, spisem treści z numerami stron, przypisem i długą tabelą |
| `scripts/sprawdz-pdf.py` | po każdym składzie: liczba stron, rozmiar w mm, lista zakładek |
| `references/opcje-i-stan-flag.md` | gdy używasz opcji wiersza poleceń: które działają, które nie, bezpieczny dostęp do plików |
| `references/css-paged-media.md` | gdy projektujesz CSS druku: obsługiwane cechy, porównanie z vivliostyle, krój, dzielenie wyrazów, kontrola wyniku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pagedjs-cli` · danaco-id-0426 · plik `SKILL.md`
