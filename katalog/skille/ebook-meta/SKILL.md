---
name: ebook-meta
description: "Odczytuje i zapisuje metadane e-booków i dokumentów (Calibre 9.2 ebook-meta): tytuł, autorów, wydawcę, język, ISBN i inne identyfikatory, serię, etykiety, datę wydania i okładkę w EPUB, AZW3, MOBI, PDF, DOCX i FB2; wyciąga okładkę do pliku i zapisuje metadane do OPF. Używaj zawsze, gdy trzeba sprawdzić albo poprawić tytuł, autora, ISBN lub język e-booka przed publikacją, podmienić albo wyciągnąć okładkę, ustawić serię i tom, uzupełnić metadane PDF lub DOCX, także gdy użytkownik nie wymienia Calibre. Zmiana formatu to ebook-convert, walidacja EPUB to epubcheck."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0398
  program: ebook-meta
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "9.2.1"
---

# ebook-meta

Bez opcji zapisu tylko wypisuje metadane. Z opcjami zmienia plik w miejscu — bez kopii — i wypisuje
„Oryginalne metadane” oraz „Zmienione metadane”. Gdy oryginał jest jedyny, pracuj na kopii.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ebook-meta PLIK [opcje]` → `/usr/bin/ebook-meta` przez nakładkę w `/danaco-nexus/danaco-programs/bin` |
| wersja | calibre 9.2.1 |
| komunikaty | po polsku (`Okładka zapisana do …`), nazwy pól po angielsku (`Title`, `Author(s)`) |

## Przepisy

### Tytuł, autorzy, język i wydawca

```bash przepis
printf '<html lang="pl"><head><meta charset="utf-8"><title>T</title></head><body><h1>Jeden</h1><p>Tekst.</p></body></html>\n' > k.html
ebook-convert k.html k.epub --epub-version 3 --no-default-epub-cover >/dev/null 2>&1
ebook-meta k.epub -t 'Poradnik testowy' -a 'Jan Kowalski & Anna Nowak' -l pol -p Danaco >/dev/null
ebook-meta k.epub
# limit: 300
# oczekiwane: Title               : Poradnik testowy
# oczekiwane: Author(s)           : Jan Kowalski & Anna Nowak [Kowalski, Jan & Nowak, Anna]
# oczekiwane: Languages           : pol
```

`-a` zastępuje całą listę autorów — kilku autorów podaj naraz, rozdzielonych `&`. Tak samo `--tags`
i `--cover` zastępują poprzednie wartości.

### ISBN: sprawdzaj w OPF, nie w wyjściu programu

```bash przepis
printf '<html lang="pl"><head><meta charset="utf-8"><title>T</title></head><body><p>x</p></body></html>\n' > k.html
ebook-convert k.html k.epub --epub-version 3 --no-default-epub-cover >/dev/null 2>&1
ebook-meta k.epub --isbn 9788300000000 >/dev/null
ebook-meta k.epub | grep -ci isbn || true
python3 -c "
import zipfile; z = zipfile.ZipFile('k.epub')
opf = [n for n in z.namelist() if n.endswith('.opf')][0]
print([l.strip() for l in z.read(opf).decode().splitlines() if 'isbn' in l])"
# limit: 300
# oczekiwane: 0
# oczekiwane: <dc:identifier>isbn:9788300000000</dc:identifier>
```

ISBN trafia do `content.opf` jako `isbn:…`, ale ani zwykły odczyt, ani `--to-opf` go nie pokazują.
Każdy format (EPUB, PDF, AZW3) to osobne wydanie z własnym ISBN.

### Okładka: zapis i jedyna pewna kontrola

```bash przepis
python-biuro -c "
from PIL import Image
Image.new('RGB', (1600, 2560), (30, 60, 120)).save('okladka.jpg', quality=85)"
printf '<html lang="pl"><head><meta charset="utf-8"><title>T</title></head><body><p>x</p></body></html>\n' > k.html
ebook-convert k.html k.epub --epub-version 3 --no-default-epub-cover >/dev/null 2>&1
ebook-meta k.epub --cover okladka.jpg >/dev/null
ebook-meta k.epub --get-cover wyciagnieta.jpg
python-biuro -c "from PIL import Image; print(Image.open('wyciagnieta.jpg').size)"
# limit: 300
# oczekiwane: Okładka zapisana do wyciagnieta.jpg
# oczekiwane: (1375, 2200)
```

Zwykły odczyt nie mówi nic o okładce — sprawdzaj ją `--get-cover`. Calibre zapisał okładkę
1600×2560 w EPUB jako 1375×2200 (ta sama proporcja 1:1,6); gdy sklep wymaga pełnego rozmiaru,
buduj EPUB z okładką w `pandoc` (`--epub-cover-image`) i sprawdź ją po wyciągnięciu.

### Seria, etykiety, data i metadane PDF

```bash przepis
printf '<html lang="pl"><head><meta charset="utf-8"><title>T</title></head><body><p>x</p></body></html>\n' > k.html
ebook-convert k.html k.epub --epub-version 3 --no-default-epub-cover >/dev/null 2>&1
ebook-meta k.epub --tags 'poradnik,biznes' -s 'Seria A' -i 2 -d 2026-10-01 | grep -E 'Series|Tags|Published'
ebook-convert k.epub k.pdf >/dev/null 2>&1
ebook-meta k.pdf -t 'Raport' -a 'Anna Nowak' >/dev/null && ebook-meta k.pdf | head -1
# limit: 300
# oczekiwane: Series              : Seria A #2
# oczekiwane: Tags                : poradnik, biznes
# oczekiwane: Title               : Raport
```

## Opcje

| Opcja | Pole |
|---|---|
| `-t`, `-a`, `-p`, `-l`, `-c` | tytuł, autorzy, wydawca, język (`pol`), opis |
| `--isbn`, `--identifier typ:wartość` | ISBN i inne identyfikatory |
| `-s`, `-i` | seria i numer tomu |
| `--tags 'a,b'`, `--category` | etykiety, kategoria |
| `-d RRRR-MM-DD` | data wydania |
| `--cover plik` / `--get-cover plik` | zapis / wyciągnięcie okładki |
| `--to-opf plik` / `--from-opf plik` | eksport i import metadanych OPF |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zniknął drugi autor | `-a` zastępuje listę | wszyscy autorzy w jednym `-a 'A & B'` |
| ISBN niewidoczny w wyjściu | program go nie wypisuje | sprawdź `content.opf` |
| okładka mniejsza niż wgrana | przetworzenie przez Calibre | pandoc albo sprawdzenie wymagań sklepu |
| oryginał zmieniony bez kopii | zapis w miejscu | pracuj na kopii |
| DOCX ma `Languages: eng` | domyślny język pliku | `-l pol` |

Kiedy co innego: zmiana formatu — `ebook-convert`; walidacja EPUB — `epubcheck`; metadane PDF bez
Calibre i z zachowaniem struktury pliku — `pdfcpu` lub `qpdf`; zdjęcia — `exiftool`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ebook-meta` · danaco-id-0398 · plik `SKILL.md`
