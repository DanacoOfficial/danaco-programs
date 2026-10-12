---
name: marp
description: "Tworzy prezentacje z jednego pliku Markdown (Marp CLI 4.5): slajdy rozdzielone wierszem ---, motyw CSS marki, eksport do PDF, PPTX, HTML i PNG każdego slajdu przez Chrome bez okna, notatki prowadzącego, cały katalog naraz. Używaj zawsze, gdy pada: zrób prezentację z tego tekstu, slajdy do PDF albo PowerPointa z Markdown, prosta prezentacja w kolorach marki, oferta w formie slajdów, klatki slajdów do wideo. Animacje krokowe, komponenty Vue, prezentacja jako strona WWW i tryb prezentera to slidev; edytowalny PPTX z tekstem buduje python-pptx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (Node, Chrome bez okna, bez sieci); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0419
  program: marp
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "4.5.1 (marp-core 4.4.0)"
---

# marp

Marp zamienia jeden plik Markdown na slajdy: wiersz `---` zaczyna nowy slajd, nagłówek YAML
z `marp: true` włącza tryb prezentacji, a motyw to zwykły plik CSS. Eksport do PDF, PPTX i PNG
idzie przez Chrome bez okna i trwa kilka sekund.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/marp` → `dokumenty/marp/program/node_modules/.bin/marp` |
| wersja | `@marp-team/marp-cli v4.5.1 (w/ @marp-team/marp-core v4.4.0)` |
| przeglądarka | `CHROME_PATH=/danaco-nexus/danaco-programs/bin/chrome` (nakładka) |
| czas | PDF 2 slajdów: 3,3 s; PNG, PPTX, HTML podobnie |
| format slajdu | 16:9, w PDF 960 × 540 pt, w PNG 1280 × 720 px |

## Marp czy slidev

| Potrzeba | Wybór |
|---|---|
| szybkie slajdy tekstowe w kolorach marki do PDF lub PPTX | `marp` |
| animacje krokowe, komponenty Vue, kod na żywo, tryb prezentera | `slidev` |
| prezentacja jako strona WWW do wdrożenia | `slidev build` |
| PPTX z edytowalnym tekstem dla klienta | `python-pptx` (`--pptx-editable` marp nie działa, niżej) |
| PPTX z Markdown przez szablon firmy | `pandoc slajdy.md -o slajdy.pptx --reference-doc szablon.pptx` |

## Opcje

| Opcja | Działanie |
|---|---|
| `-o PLIK` | wynik; format z rozszerzenia albo flagi |
| `--pdf`, `--pptx`, `--images png\|jpeg`, `--html` | format eksportu |
| `--allow-local-files` | lokalne obrazy i CSS przy eksporcie PDF, PPTX, PNG (ostrzeżenie „Insecure local file accessing” jest oczekiwane) |
| `--theme motyw.css` | własny motyw (plik zaczyna się komentarzem `@theme nazwa`) |
| `--pdf-notes` | notatki prowadzącego (komentarze HTML na slajdzie) jako adnotacje PDF |
| `-I KATALOG -o KATALOG` | wszystkie pliki Markdown katalogu naraz |
| `--image-scale N` | skala obrazów (PPTX domyślnie 2) |

Uruchamiaj z `env -u DISPLAY`, żeby Chrome nie próbował łączyć się ze wspólnym ekranem wirtualnym.

## Zasady dobrego slajdu

Jedna myśl na slajd; tytuł zdaniem-wnioskiem („Koszt spadł o 18%”), nie etykietą („Koszty”); do
sześciu wierszy i około 40 słów; tekst co najmniej 24 pt; liczby w tabelach wyrównane do prawej;
obraz obok tekstu jako tło: tekst alternatywny obrazu `bg right:40%`. Przepełniony slajd marp ucina bez ostrzeżenia —
obejrzyj PNG każdego slajdu przed wysłaniem.

## Przepisy

### Markdown → PDF i PNG każdego slajdu

```bash przepis
printf -- '---\nmarp: true\n---\n\n# Koszt spadł o 18%%\n\nZażółć gęślą jaźń\n\n---\n\n## Drugi slajd\n\n- punkt\n<!-- Notatka prowadzącego -->\n' > deck.md
env -u DISPLAY marp deck.md --pdf --allow-local-files -o deck.pdf 2>&1 | tail -n 1
pdfinfo deck.pdf | grep -E 'Pages|Page size'
pdftotext deck.pdf - | grep Zażółć
env -u DISPLAY marp deck.md --images png -o klatki/slajd.png > /dev/null 2>&1
ls klatki
# oczekiwane: deck.md => deck.pdf
# oczekiwane: Pages:           2
# oczekiwane: 960 x 540 pts
# oczekiwane: Zażółć gęślą jaźń
# oczekiwane: slajd.001.png
# oczekiwane: slajd.002.png
# limit: 300
```

Numeracja klatek zaczyna się od `001`. Klatki z czasem trwania i lektorem złożysz w wideo
(`ffmpeg -framerate 1/5 -i slajd.%03d.png …`).

### Motyw marki z pliku CSS

```bash przepis
cp "$SKILL_DIR/assets/motyw-marki.css" marka.css
printf -- '---\nmarp: true\ntheme: marka\n---\n\n<!-- _class: tytul -->\n\n# Oferta 2027\n' > oferta.md
env -u DISPLAY marp oferta.md --theme marka.css -o oferta.html 2>&1 | tail -n 1
grep -c '0B0D14' oferta.html
# oczekiwane: oferta.md => oferta.html
# oczekiwane: 1
# limit: 300
```

Motyw zaczyna się od `/* @theme nazwa */` i zwykle `@import "default";` (albo `gaia`, `uncover`),
a w nagłówku prezentacji `theme: nazwa`. Klasę pojedynczego slajdu nadaje komentarz
`<!-- _class: tytul -->`. Kolory i kroje bierz z systemu projektowego klienta.

### PPTX i wsad katalogu

```bash przepis
mkdir -p wsad
printf -- '---\nmarp: true\n---\n# Wariant A\n' > wsad/a.md
printf -- '---\nmarp: true\n---\n# Wariant B\n' > wsad/b.md
env -u DISPLAY marp -I wsad -o pdf --pdf --allow-local-files > /dev/null 2>&1
ls pdf
env -u DISPLAY marp wsad/a.md --pptx -o a.pptx > /dev/null 2>&1
unzip -l a.pptx | grep -c 'ppt/slides/slide[0-9]*.xml'
# oczekiwane: a.pdf
# oczekiwane: b.pdf
# oczekiwane: 1
# limit: 300
```

PPTX z marp zawiera slajdy jako obrazy — klient nie poprawi w nim tekstu. Wsad `-I` przyda się przy
serii wariantów oferty z jednego szablonu: jedno uruchomienie Chrome zamiast wielu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--pptx-editable`: „soffice exited with code 1” | LibreOffice 26.2.6 na serwerze nie wczytuje żadnego pliku PDF (`soffice --convert-to odp plik.pdf`: „source file could not be loaded”, także dla PDF wyeksportowanego przez sam LibreOffice); pakietu `libreoffice-pdfimport` nie ma w repozytoriach systemu | edytowalny PPTX przez `python-pptx` albo `pandoc --reference-doc` |
| cała treść na jednym slajdzie, ucięta | brak separatorów `---` | dziel slajdy wierszem `---` |
| brak obrazów albo motywu w PDF | eksport bez `--allow-local-files` | dodaj opcję |
| motyw nie działa | brak `/* @theme nazwa */` albo `theme:` w nagłówku | oba wpisy muszą się zgadzać |
| tekst w PPTX nie do edycji | PPTX z obrazów slajdów | zob. pierwszy wiersz |
| zawieszony eksport | Chrome łączy się ze wspólnym ekranem | `env -u DISPLAY` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/motyw-marki.css` | punkt wyjścia motywu klienta: tło, kolory nagłówków, krój, klasa slajdu tytułowego, wyrównanie liczb |

Dalej: liczbę stron PDF sprawdza `pdfinfo`, znak wodny i numerację dokłada `pdfcpu`, zmniejszenie
pliku przed wysyłką — `qpdf` albo `pdfcpu optimize`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `marp` · danaco-id-0419 · plik `SKILL.md`
