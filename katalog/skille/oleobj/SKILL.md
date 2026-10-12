---
name: oleobj
description: "Wykrywa i wyciąga obiekty OLE osadzone w dokumentach Office (DOC, XLS, PPT oraz DOCX, XLSX, PPTX): pakiety Package z plikami wykonywalnymi, skryptami i dokumentami, a także relacje zewnętrzne, np. zdalny szablon attachedTemplate i wzorzec CVE-2021-40444. Program oleobj z oletools 0.60.2; zapis obiektów do wskazanego katalogu (-d), kod wyjścia 1, gdy coś znalazł. Używaj zawsze, gdy trzeba sprawdzić, czy załącznik Word, Excel lub PowerPoint ukrywa plik albo odnośnik do zewnętrznego zasobu, wyciągnąć osadzony plik do analizy, ocenić wskaźnik ObjectPool lub External Relationships z oleid, także gdy użytkownik nie wymienia oleobj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie oleobj; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0078
  program: oleobj
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.60.2"
---

# oleobj

`oleobj` przegląda strumienie dokumentu Office i wyciąga to, co Office zapisał jako obiekt OLE:
pakiet `Package` (dowolny plik przeciągnięty do dokumentu — `.exe`, `.bat`, `.js`, `.lnk`, inny
dokument) oraz obiekty innych klas. W dokumentach OpenXML wypisuje też relacje do zasobów
zewnętrznych, którymi dokument bez makr potrafi pobrać szablon lub obiekt przy otwarciu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `oleobj` → `/danaco-nexus/danaco-programs/bin/oleobj` → środowisko `/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko` |
| wersja | pakiet oletools 0.60.2 (baner `oleobj 0.60.1`) |
| formaty | OLE2 (`.doc`, `.xls`, `.ppt`, `.dot`) i OpenXML (`.docx`, `.xlsm`, `.pptx`…); RTF — `rtfobj` |
| kody wyjścia | 0 nic do wyciągnięcia, 1 wyciągnięto obiekt albo znaleziono relację zewnętrzną, 2 błąd argumentów albo brak pliku, 4 błąd strumienia, 8 błąd zapisu |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-d KATALOG` | katalog zapisu wyciągniętych plików (tworzony, gdy go nie ma); bez niej pliki lądują w **bieżącym katalogu** |
| `-z HASŁO`, `-f WZORZEC` | archiwum zip z hasłem i wybór plików w nim |
| `-l debug` / `-v` | poziom dziennika; `-v` pokazuje każdy przeglądany strumień |
| `-i PLIK` | dodatkowy plik (jak argument pozycyjny) |
| `-r` | sam program 0.60.2 odrzuca katalogi i wzorce (argparse wymaga istniejącego pliku, kod 2); od 12.10.2026 nakładka `bin/oleobj` rozwija przy `-r` katalogi (rekurencyjnie) i wzorce (także `**`) na pliki i woła program bez `-r`; bez nakładki: `find … -exec oleobj -d wy {} +` |

Nazwa zapisanego pliku to `<dokument>_<nazwa z pakietu>`, np. `faktura.docx_simple-text-file.txt`.

## Przepisy

`assets/osadzony-plik.docx` to dokument z oficjalnego zestawu testowego oletools z osadzonym plikiem
tekstowym; `scripts/zbuduj-probki.py` buduje dokumenty bez obiektów i ze zdalnym szablonem.

### Wyciągnięcie osadzonego pakietu

```bash przepis
cp "$SKILL_DIR/assets/osadzony-plik.docx" .
kod=0
oleobj -d obiekty osadzony-plik.docx > wynik.txt 2>&1 || kod=$?
echo "kod=$kod"
grep -E '^(Filename|Source path)' wynik.txt
ls obiekty
# oczekiwane: kod=1
# oczekiwane: Filename = "simple-text-file.txt"
# oczekiwane: osadzony-plik.docx_simple-text-file.txt
```

`Source path` i `Temp path` to ścieżki z komputera autora — w raporcie wskazują nazwę konta i
katalog, z którego plik dołączono.

### Relacja do zdalnego szablonu

```bash przepis
python3 -I "$SKILL_DIR/scripts/zbuduj-probki.py" szablon-zdalny
kod=0
oleobj szablon-zdalny.docx > wynik.txt 2>&1 || kod=$?
echo "kod=$kod"; grep 'external link' wynik.txt
# oczekiwane: kod=1
# oczekiwane: Found relationship 'attachedTemplate' with external link http://203.0.113.5/szablon.dotm
```

Adres w relacji to wskaźnik do raportu (IOC). Nie pobieraj go z serwera.

### Dokument bez obiektów

```bash przepis
python3 -I "$SKILL_DIR/scripts/zbuduj-probki.py" bez-makr
kod=0
oleobj -d obiekty pismo.docx > wynik.txt 2>&1 || kod=$?
echo "kod=$kod plikow=$(ls obiekty 2>/dev/null | wc -l)"
# oczekiwane: kod=0 plikow=0
```

### Wiele dokumentów naraz i zapis bez -d

```bash przepis
mkdir -p poczta/stare && cp "$SKILL_DIR/assets/osadzony-plik.docx" poczta/a.docx
cp "$SKILL_DIR/assets/osadzony-plik.docx" poczta/stare/b.docx
find poczta -type f -name '*.doc*' -exec oleobj -d obiekty {} + > wynik.txt 2>&1 || true
ls obiekty
oleobj -r -d z-opcja-r 'poczta/*' > /dev/null 2>&1 || true
echo "opcja -r zapisała: $(ls z-opcja-r 2>/dev/null | wc -l)"
# oczekiwane: a.docx_simple-text-file.txt
# oczekiwane: b.docx_simple-text-file.txt
# oczekiwane: opcja -r zapisała: 2
```

### Brak pliku

```bash przepis
kod=0
oleobj nie-ma-takiego.docx > wynik.txt 2>&1 || kod=$?
echo "kod=$kod"
# oczekiwane: kod=2
```

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| wyciągnięte pliki w katalogu projektu | brak `-d` | zawsze `-d $TMPDIR/…/obiekty` |
| kod 1 w skrypcie z `set -e` przerywa potok | 1 znaczy „znaleziono”, nie błąd | czytaj kod jawnie (`|| kod=$?`) |
| `-r` z katalogiem lub wzorcem kończy się kodem 2 (`is not a file`) | usterka 0.60.2 (walidacja argumentów); naprawiona nakładką od 12.10.2026 | `oleobj -r -d wy katalog` albo `'katalog/**/*.docx'`; bez nakładki `find … -exec oleobj -d wy {} +` |
| RTF: „neither zip nor OLE” | RTF to inny format | `rtfobj` |
| nazwa `.txt`, a w środku program | nazwa pochodzi z pakietu, nie z treści | `file` na wyciągniętym pliku, nie uruchamiaj go |
| brak obiektów, a `oleid` pokazał makra | makra to nie obiekty OLE | `mraptor`, `olevba` |

Wyciągnięte pliki mogą być złośliwe: trzymaj je w katalogu tymczasowym, nie uruchamiaj, nie
przesyłaj do zewnętrznych skanerów bez zgody właściciela danych; w raporcie podaj nazwę, typ
(`file`), rozmiar i skrót `sha256sum`.

## Kolejność pracy

1. `oleid plik` — czy są `ObjectPool` albo `External Relationships`.
2. `oleobj -d $TMPDIR/obiekty plik` — lista obiektów, relacji i zapisane pliki.
3. Każdy wyciągnięty plik: `file`, `sha256sum`; dokument Office — znowu `oleid`; skrypt — przeczytaj
   jako tekst.
4. Relacja zewnętrzna: adres do raportu, decyzja o kwarantannie.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/zbuduj-probki.py](scripts/zbuduj-probki.py) | gdy potrzebujesz dokumentu bez obiektów albo ze zdalnym szablonem do sprawdzenia środowiska |
| [assets/osadzony-plik.docx](assets/osadzony-plik.docx) | gdy potrzebujesz nieszkodliwego dokumentu z osadzonym pakietem OLE |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oleobj` · danaco-id-0078 · plik `SKILL.md`
