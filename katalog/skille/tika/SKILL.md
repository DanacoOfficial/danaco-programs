---
name: tika
description: "tika (Apache Tika 4.0.0, JDK 21) wyciąga tekst (domyślnie jako Markdown), metadane i prawdziwy typ MIME z ponad 1000 formatów: Office, PDF, poczta, archiwa z zagnieżdżonymi plikami, obrazy z automatycznym OCR, z pliku, adresu URL albo stdin; ma tryb rekurencyjny dla archiwów i załączników oraz tryb katalogowy dla tysięcy plików. Używaj zawsze, gdy trzeba wyciągnąć tekst z nietypowego albo nieznanego formatu, odczytać metadane dokumentu (autor, daty, liczba stron, język), rozpoznać typ pliku bez rozszerzenia, przeszukać treść archiwum lub załączników poczty albo zindeksować cały katalog dokumentów. Struktura z tabelami do Markdown to docling lub markitdown, sam tekst z PDF szybciej da pdftotext."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0459
  program: tika
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "4.0.0"
---

# tika

Jeden interfejs do setek formatów: Tika rozpoznaje plik po zawartości, dobiera parser i oddaje tekst
z metadanymi. Każde wywołanie to start JVM (2–6 s), więc wiele plików przetwarzaj trybem
katalogowym, nie pętlą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tika` → `java -jar /danaco-nexus/danaco-programs/serwery/tika/tika-app-4.0.0.jar` (JDK 21) |
| wersja | Apache Tika 4.0.0 |
| OCR | obrazy przechodzą przez systemowy Tesseract automatycznie |
| stderr | kilka wierszy INFO przy każdym starcie — przechwytując tekst, dodaj `2>/dev/null` |
| kody wyjścia | 0 sukces; 1 błąd parsowania, plik zaszyfrowany, także w `-J` |

Kiedy co innego: struktura dokumentu (tabele, nagłówki) do Markdown — `docling`, `markitdown`;
tekst z PDF z układem kolumn — `pdftotext -layout`; OCR skanów z warstwą tekstową PDF — `ocrmypdf`;
transkrypcja audio — `whisperx` (Tika podaje tylko metadane nagrań).

## Opcje

| Opcja | Wynik |
|---|---|
| (brak), `--md` | treść jako Markdown |
| `-t`, `-T` | czysty tekst; tylko główna treść (strony HTML) |
| `-m`, `-j`, `-r` | metadane; metadane jako JSON; ładne formatowanie |
| `-J` | tablica JSON: plik i wszystkie osadzone pliki z treścią w `tk:content` |
| `-d`, `-l` | typ MIME, język (kod ISO 639-3, np. `pol`) |
| `--digest=sha256` | suma treści w metadanych (`tk:digest:SHA-256`) |
| `-z --extract-dir=K` | wypakowanie załączników |
| `-f --task-timeout=MS` | parsowanie w osobnym procesie z limitem czasu (pliki niezaufane) |
| `--password=X` | hasło dokumentu |
| `KATALOG_WE KATALOG_WY` | tryb katalogowy: JSON na każdy plik |

## Przepisy

### Tekst, typ i język

```bash przepis
printf 'nazwa;opis\nProdukt A;Zażółć gęślą jaźń\n' > d.csv
tika -t d.csv 2>/dev/null | head -2
tika -d d.csv 2>/dev/null
tika -l d.csv 2>/dev/null
# oczekiwane: Produkt A;Zażółć gęślą jaźń
# oczekiwane: text/csv
# oczekiwane: pol
# limit: 300
```

Typ pochodzi z zawartości, nie z rozszerzenia — przy plikach od użytkowników ufaj `-d`, a nie nazwie.

### Obraz z OCR

```bash przepis
printf '#set page(width: 12cm, height: 3cm, margin: 5mm)\n#set text(size: 28pt)\nDanaco Nexus 2026\n' > o.typ
typst compile --ignore-system-fonts o.typ o.png --ppi 200
tika -t o.png 2>/dev/null | grep -v '^$'
# oczekiwane: Danaco Nexus 2026
# limit: 300
```

OCR uruchamia się sam dla obrazów i wydłuża przetwarzanie. Dla PDF ze skanów, które mają zostać
przeszukiwalne, lepszy jest `ocrmypdf`.

### Archiwum rekurencyjnie i klucze Tika 4

```bash przepis
printf 'Zażółć gęślą jaźń\n' > a.txt
printf '<html><body><p>Faktura</p></body></html>' > f.html
python3 -c "import zipfile; z=zipfile.ZipFile('paczka.zip','w'); z.write('a.txt'); z.write('f.html'); z.close()"
tika -J paczka.zip 2>/dev/null > rek.json
jq -r '.[] | (.["tk:embedded-resource-path"] // "/") + " | " + (.["Content-Type"] | split(";")[0])' rek.json
jq -r '.[1]["tk:content"]' rek.json | grep -v '^$'
# oczekiwane: / | application/zip
# oczekiwane: /a.txt | text/plain
# oczekiwane: /f.html | text/html
# oczekiwane: Zażółć gęślą jaźń
# limit: 300
```

Tika 4 używa kluczy z przedrostkiem `tk:` (`tk:content`, `tk:resource-name`,
`tk:embedded-resource-path`). Skrypty pisane pod Tikę 2 i 3 (`X-TIKA:content`) dostają puste
wartości bez błędu. Treść w `-J` jest w Markdown.

### Cały katalog jednym uruchomieniem

```bash przepis
mkdir -p we wy; for i in 1 2 3; do printf 'Dokument %s Łódź\n' $i > we/d$i.txt; done
tika we wy > log.txt 2>&1; echo kod=$?
grep -o 'Successfully finished processing [0-9]* files' log.txt
jq -r '.[0]["tk:content"]' wy/d2.txt.json | head -1
# oczekiwane: kod=0
# oczekiwane: Successfully finished processing 3 files
# oczekiwane: Dokument 2 Łódź
# limit: 300
```

Tryb katalogowy uruchamia JVM raz i parsuje pliki w procesach potomnych z limitem czasu — uszkodzony
plik nie zatrzymuje całości. Kilka plików w pętli to kilka startów JVM po kilka sekund.

### Plik zaszyfrowany i uszkodzony

```bash przepis
printf '%%PDF-1.4 uszkodzony' > zly.pdf
tika -t zly.pdf > z.txt 2>&1 || echo kod=$?
grep -o 'TIKA-198' z.txt | head -1
python3 -c "import zipfile; zipfile.ZipFile('pusty.zip','w').close()"
tika -d pusty.zip 2>/dev/null
# oczekiwane: kod=1
# oczekiwane: TIKA-198
# oczekiwane: application/zip
# limit: 300
```

PDF zaszyfrowany kończy się `EncryptedDocumentException: Unable to process: document is encrypted`
i kodem 1, także w `-J`; hasło podaje `--password=X` (widoczne w liście procesów — nie zapisuj go
w skryptach).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wiersze INFO w przechwyconym tekście | dziennik na stderr | `2>/dev/null` |
| puste wartości w skrypcie | klucze `X-TIKA:…` ze starszych wersji | `tk:content`, `tk:resource-name` |
| Markdown zamiast tekstu | domyślny format Tiki 4 | `-t` |
| zadanie trwa minutami | pętla po plikach, start JVM za każdym razem | tryb katalogowy `tika we wy` |
| `tk:digest` inny niż `sha256sum` | suma liczona z treści, nie z bajtów pliku | do integralności pliku `sha256sum` |
| zawieszenie na uszkodzonym pliku | parser w głównym procesie | `-f --task-timeout=15000` |
| `windows-1252` w `tk:detected-encoding` dla CSV | sam ASCII jest niejednoznaczny | sprawdzaj na próbce z polskimi znakami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tika` · danaco-id-0459 · plik `SKILL.md`
