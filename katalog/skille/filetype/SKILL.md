---
name: filetype
description: "Rozpoznaje typ pliku po sygnaturze bajtowej na początku pliku, nie po rozszerzeniu (filetype 1.2.0, środowisko python-dokumenty): obrazy, wideo, audio, archiwa, fonty, PDF i dokumenty Office, z rozszerzeniem i typem MIME, dla wielu plików naraz (-f). Używaj zawsze, gdy plik nie ma rozszerzenia albo ma podejrzane, gdy trzeba sprawdzić, czy załącznik to naprawdę PDF lub obraz, albo ustalić typ MIME przed wysyłką czy zapisem. Plików tekstowych (CSV, JSON, HTML) nie rozpoznaje — typ i kodowanie tekstu podaje file --mime, kodowanie znaków chardetect, metadane exiftool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0134
  program: filetype
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.2.0"
---

# filetype

Biblioteka Pythona `filetype` z poleceniem wiersza poleceń. Czyta pierwsze bajty pliku (magiczną
sygnaturę) i porównuje je z listą znanych formatów binarnych.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `filetype` → środowisko `/danaco-nexus/danaco-programs/dokumenty/python-dokumenty/srodowisko` |
| wersja | `filetype -v` → `filetype 1.2.0` |
| składnia | `filetype -f PLIK [PLIK …]` — pliki **tylko po `-f`**; bez niego błąd użycia, kod 2 |
| wynik | `plik: rozszerzenie (typ/MIME)` albo `plik: File type determination failure.` |
| kody wyjścia | 0 także przy nierozpoznanym typie; 1 przy braku pliku (ślad stosu `FileNotFoundError`); 2 zła składnia |

Kiedy co innego: tekst, kodowanie i opis formatu — systemowe `file -b --mime-type` (`/usr/bin/file`);
kodowanie znaków — `chardetect`; metadane zdjęć i dokumentów — `exiftool`; zawartość archiwum — `7z l`.

## Przepisy

### Typ po sygnaturze, nie po rozszerzeniu

```bash przepis
printf '\x89PNG\r\n\x1a\n\0\0\0\rIHDR' > obraz.bin
printf '%%PDF-1.7\n' > dokument.txt
filetype -f obraz.bin dokument.txt
# oczekiwane: obraz.bin: png (image/png)
# oczekiwane: dokument.txt: pdf (application/pdf)
```

### Dokumenty Office i archiwa ZIP

```bash przepis
python3 -c 'import zipfile; z = zipfile.ZipFile("umowa.docx", "w"); z.writestr("[Content_Types].xml", "<x/>"); z.writestr("word/document.xml", "<w/>"); z.close()'
python3 -c 'import zipfile; z = zipfile.ZipFile("paczka.zip", "w"); z.writestr("a.txt", "a"); z.close()'
filetype -f umowa.docx paczka.zip
# oczekiwane: umowa.docx: docx (application/vnd.openxmlformats-officedocument.wordprocessingml.document)
# oczekiwane: paczka.zip: zip (application/zip)
```

DOCX, XLSX i PPTX rozpoznaje po nazwach plików wewnątrz archiwum ZIP; archiwum bez nich to zwykły `zip`.

### Plik tekstowy i kod wyjścia

```bash przepis
printf 'a,b\n1,2\n' > dane.csv
filetype -f dane.csv && echo "kod=0"
file -b --mime-type dane.csv
filetype -f nie-ma.pdf >/dev/null 2>&1 || echo "brak pliku kod=$?"
# oczekiwane: dane.csv: File type determination failure.
# oczekiwane: kod=0
# oczekiwane: text/plain
# oczekiwane: brak pliku kod=1
```

W skryptach oceniaj treść wyjścia: nierozpoznany typ nie zmienia kodu wyjścia.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unrecognized arguments` | plik podany bez `-f` | `filetype -f plik` |
| `File type determination failure` przy CSV, JSON, HTML | format tekstowy nie ma sygnatury | `file -b --mime-type`, `chardetect` |
| plik rozpoznany jako `zip` | archiwum bez struktury dokumentu Office albo inny format na ZIP (EPUB, JAR) | `7z l plik` i ocena zawartości |
| ślad stosu `FileNotFoundError` | błędna ścieżka | sprawdź ścieżkę; kod 1 |
| ten sam typ dla pliku uszkodzonego | sprawdzana jest tylko sygnatura | otwórz plik właściwym programem (np. `qpdf --check` dla PDF) |

## Pliki paczki

- `references/kontrola-uploadu.md` — gdy filetype filtruje upload lub załącznik albo trzeba znać granice sygnatury (poliglota, formaty tekstowe).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `filetype` · danaco-id-0134 · plik `SKILL.md`
