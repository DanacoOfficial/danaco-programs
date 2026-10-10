---
name: weasyprint
description: "weasyprint 70.0 zamienia HTML z CSS Paged Media na PDF bez przeglądarki: @page z rozmiarem, marginesami i numeracją „Strona X z Y”, tabele z powtarzanym nagłówkiem, spad i znaczniki cięcia, PDF/A (także PDF/A-3b z załączonym XML e-faktury), PDF/UA ze znakowaniem, metadane z tytułu dokumentu HTML. Używaj zawsze, gdy pada: faktura, oferta, certyfikat albo raport z szablonu HTML do PDF, PDF/A do archiwum z HTML, PDF dostępny (PDF/UA), Markdown do PDF przez pandoc --pdf-engine=weasyprint. HTML z JavaScriptem, spis treści z kropkami i numerami stron to vivliostyle, dokument od zera typst, PDF/X dla drukarni konwersja gs."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0471
  program: weasyprint
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "70.0"
---

# weasyprint

Szablon HTML i CSS, dane, jedno polecenie — PDF w ułamku sekundy. Nie wykonuje JavaScriptu i nie
ładuje zasobów z sieci bez potrzeby; błąd zasobu (brak obrazu) to tylko komunikat na stderr.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `weasyprint` → skrypt w środowisku `/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko` |
| wersja | WeasyPrint 70.0 (Python 3.13) |
| czas | ok. 0,9–1,8 s na jednostronicowy dokument |
| warianty | `--pdf-variant pdf/a-1b…pdf/a-4f`, `pdf/ua-1`, `pdf/ua-2`, `pdf/x-1a…pdf/x-5g` |
| API Pythona | `from weasyprint import HTML` w interpreterze środowiska `python-druk` |

Kiedy co innego: JavaScript, nowoczesny CSS przeglądarki, spis treści `leader()` z numerami stron —
`vivliostyle`, `pagedjs-cli`; dokument od zera — `typst`; PDF/X z CMYK dla drukarni — `gs` na gotowym
PDF; edytowalny DOCX z szablonu — `carbone-render`.

## Opcje

| Opcja | Działanie |
|---|---|
| `WEJŚCIE WYJŚCIE` | plik, URL albo `-` (stdin/stdout) |
| `-s plik.css` | dodatkowy arkusz (np. wersja druku bez zmiany szablonu) |
| `-a plik` | załącznik w PDF (np. XML e-faktury w PDF/A-3b) |
| `--pdf-variant …`, `--pdf-tags` | standard PDF, znakowanie dla dostępności |
| `--output-intent srgb/device-cmyk` | profil kolorów dla wariantów PDF/X |
| `-e utf-8` | wymuszenie kodowania wejścia |
| `-u KATALOG` | baza ścieżek względnych przy wejściu ze stdin |
| `-D DPI`, `-j JAKOŚĆ`, `--optimize-images` | rozdzielczość i kompresja obrazów |

## Przepisy

### Faktura z szablonu i kodowanie polskich znaków

```bash przepis
weasyprint $SKILL_DIR/assets/faktura.html faktura.pdf
pdfinfo faktura.pdf | grep -E '^(Title|Page size)'
pdftotext -layout faktura.pdf - | grep -oE 'Nabywca: Łódź Sp. z o.o.|1 249,50 zł'
printf '<p>Zażółć gęślą jaźń</p>' > bez.html
weasyprint bez.html bez.pdf; pdftotext bez.pdf - | head -1
weasyprint -e utf-8 bez.html bez2.pdf; pdftotext bez2.pdf - | head -1
# oczekiwane: Title:           Faktura FV/1/2026
# oczekiwane: (A4)
# oczekiwane: Nabywca: Łódź Sp. z o.o.
# oczekiwane: 1 249,50 zł
# oczekiwane: ZaÅ¼Ã³Å‚Ä‡
# oczekiwane: Zażółć gęślą jaźń
```

HTML bez `<meta charset="utf-8">` jest czytany jako Latin-1 i polskie litery psują się bez
ostrzeżenia — deklaruj kodowanie w szablonie albo podawaj `-e utf-8`.

### PDF/A-3b z załącznikiem i PDF/UA

```bash przepis
printf '<Faktura xmlns="urn:f"><Nr>FV/1/2026</Nr></Faktura>\n' > faktura.xml
weasyprint --pdf-variant pdf/a-3b -a faktura.xml $SKILL_DIR/assets/faktura.html archiwum.pdf
verapdf --flavour 3b --format text archiwum.pdf | cut -c1-4; pdfdetach -list archiwum.pdf
weasyprint --pdf-variant pdf/ua-1 $SKILL_DIR/assets/faktura.html dostepny.pdf
verapdf --flavour ua1 --format text dostepny.pdf | cut -c1-4; pdfinfo dostepny.pdf | grep Tagged
# oczekiwane: PASS
# oczekiwane: 1: faktura.xml
# oczekiwane: Tagged:          yes
# limit: 300
```

PDF/A-3 dopuszcza załączniki — tak łączysz czytelny PDF z XML e-faktury. Zwykły PDF nie jest
znakowany (`Tagged: no`); dostępność daje `pdf/ua-1` albo `--pdf-tags`.

### Obrazy w PDF/A i brakujące pliki

```bash przepis
P=iVBORw0KGgoAAAANSUhEUgAAAAQAAAAECAIAAAAmkwkpAAAAEElEQVR4nGP4z8AARwzEcQCukw/x0F8jngAAAABJRU5ErkJggg==
printf '<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>T</title></head><body><img src="data:image/png;base64,%s" alt="znak"></body></html>' $P > i.html
weasyprint --pdf-variant pdf/a-2b i.html i.pdf; verapdf --flavour 2b --format text i.pdf > v.txt || cut -c1-4 v.txt
echo 'img { image-rendering: crisp-edges }' > druk.css
weasyprint --pdf-variant pdf/a-2b -s druk.css i.html i2.pdf; verapdf --flavour 2b --format text i2.pdf | cut -c1-4
printf '<img src="brak.png" alt="logo">' > m.html; weasyprint m.html m.pdf 2> e.txt; echo kod=$?; grep -o 'Failed to load image' e.txt
# oczekiwane: FAIL
# oczekiwane: PASS
# oczekiwane: kod=0
# oczekiwane: Failed to load image
# limit: 300
```

Obraz z domyślnym wygładzaniem łamie regułę PDF/A 6.2.8 (`Interpolate`); `image-rendering:
crisp-edges` (albo `pixelated`) naprawia. Brakujący obraz nie zmienia kodu wyjścia — w skryptach
traktuj `ERROR:` na stderr jako błąd.

### Spad i znaczniki cięcia

```bash przepis
printf '<!DOCTYPE html><html><head><meta charset="utf-8"><style>@page { size: A5; margin: 10mm; bleed: 3mm; marks: crop; }</style></head><body><p>Ulotka</p></body></html>' > u.html
weasyprint u.html u.pdf; pdfinfo -box u.pdf | grep -E '^(TrimBox|BleedBox)'
# oczekiwane: TrimBox:             0.00     0.00   419.53   595.28
# oczekiwane: BleedBox:           -8.50    -8.50   428.03   603.78
```

TrimBox to dokładnie A5, spad 3 mm (8,5 pt) z każdej strony. Tło i zdjęcia na spad wyciągaj CSS-em
poza obszar strony.

### Seria dokumentów z danych JSON

```bash przepis
printf '<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><title>{{ nr }}</title></head><body><h1>{{ nr }}</h1><p>Nabywca: {{ nabywca }}</p><p>Razem: {{ "%%.2f"|format(kwota) }} zł</p></body></html>\n' > szablon.html
echo '[{"nr":"FV/1/2026","nabywca":"Łódź Sp. z o.o.","kwota":1249.5},{"nr":"FV/2/2026","nabywca":"A & B","kwota":99}]' > dane.json
/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/python $SKILL_DIR/scripts/generuj-pdf.py szablon.html dane.json wyniki --wariant pdf/a-3b
pdftotext wyniki/FV-2-2026.pdf - | grep -E 'Nabywca|Razem'
# oczekiwane: wyniki/FV-1-2026.pdf
# oczekiwane: Nabywca: A & B
# oczekiwane: Razem: 99.00 zł
```

Skrypt ładuje szablon Jinja2 z autoescape (znak `&` w danych nie psuje HTML) i `StrictUndefined`
(brak pola w rekordzie przerywa pracę zamiast zostawić pustkę), a silnik startuje raz dla całej
serii — sto faktur nie płaci stu startów interpretera.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ZaÅ¼Ã³Å‚Ä‡` zamiast polskich liter | brak deklaracji kodowania | `<meta charset="utf-8">` albo `-e utf-8` |
| PDF/A-2b FAIL przy obrazach | `Interpolate` w obrazach | `img { image-rendering: crisp-edges }` |
| PDF bez obrazu, kod 0 | brak pliku albo zła ścieżka | sprawdzaj `ERROR:` w stderr; przy stdin `-u katalog` |
| `--pdf-variant pdf/x-1a` odrzucony w drukarni | tylko etykieta PDF/X, bez profilu CMYK (bez `--output-intent` brak OutputIntents) | PDF/X przez `gs` z profilem drukarni |
| treść z JavaScriptu nie pojawia się | WeasyPrint nie wykonuje skryptów | wyrenderuj dane wcześniej albo `vivliostyle` |
| `WARNING: Ignored … unknown property` | właściwość CSS spoza obsługi | ostrzeżenie, nie błąd; sprawdź wygląd |

## Pliki paczki

- `assets/faktura.html` — szablon dokumentu A4 (tytuł, stopka z numeracją, tabela z powtarzanym nagłówkiem); kopiuj i wypełniaj danymi.
- `scripts/generuj-pdf.py` — seria PDF z szablonu Jinja2 i listy rekordów JSON; użyj przy fakturach, certyfikatach i ofertach seryjnych.
- `references/szablony-i-druk.md` — sięgnij przy generowaniu wielu dokumentów z danych, przy CSS do druku i przy przygotowaniu PDF dla drukarni.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `weasyprint` · danaco-id-0471 · plik `SKILL.md`
