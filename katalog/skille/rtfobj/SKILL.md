---
name: rtfobj
description: "Wykrywa i wyciąga obiekty OLE osadzone w plikach RTF, także zaciemnionych (odstępy i fałszywe słowa sterujące w danych szesnastkowych): pakiety Package z nazwą i ścieżką pliku oraz oznaczeniem EXECUTABLE FILE, klasy podatne jak Equation.3 (CVE-2017-11882) i OLE2Link (CVE-2017-0199). Program rtfobj z oletools 0.60.2; lista obiektów w tabeli, zapis wybranych (-s NUMER albo -s all) do katalogu -d. Używaj zawsze, gdy przyszedł podejrzany załącznik .rtf albo .doc, który w rzeczywistości jest RTF, trzeba sprawdzić exploit Equation Editor lub wyciągnąć osadzony plik z RTF, także gdy użytkownik nie wymienia rtfobj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie rtfobj; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0085
  program: rtfobj
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.60.2"
---

# rtfobj

RTF nie ma makr, ale może nieść obiekty OLE w grupach `\object … \objdata`. Złośliwe RTF używają
tego do osadzenia pliku wykonywalnego (pakiet `Package`) albo obiektu klasy, której obsługa w Office
miała lukę (Equation Editor, OLE2Link). `rtfobj` rozbiera RTF tolerancyjnie — tak jak Word, a nie
jak ścisły parser — więc widzi też dane rozbite odstępami i nieznanymi słowami sterującymi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rtfobj` → `/danaco-nexus/danaco-programs/bin/rtfobj` → środowisko `/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko` |
| wersja | pakiet oletools 0.60.2 (baner `rtfobj 0.60.1`) |
| kod wyjścia | 0 po analizie (z obiektami i bez), 1 gdy pliku brak |
| wynik | tabela `id | index | OLE Object`; `index` to przesunięcie obiektu w pliku |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-s NUMER`, `-s all` | zapisz obiekt o danym `id` albo wszystkie |
| `-d KATALOG` | katalog zapisu (bez niego — katalog bieżący) |
| `-r` | rekurencyjnie w podkatalogach |
| `-z HASŁO`, `-f WZORZEC` | archiwum zip z hasłem i wybór plików w nim |
| `-l debug` | szczegółowy dziennik rozbioru |

## Co znaczą wiersze tabeli

| Wiersz | Znaczenie |
|---|---|
| `format_id: 2 (Embedded)` | obiekt osadzony (1 to łącze) |
| `class name: b'Package'` | pakiet z plikiem; niżej `Filename`, `Source path`, `Temp path`, `MD5` |
| `EXECUTABLE FILE` | rozszerzenie z listy wykonywalnych (`.exe`, `.bat`, `.js`, `.vbs`, `.lnk`…) |
| `Possibly an exploit for the Equation Editor vulnerability (VU#421280, CVE-2017-11882)` | klasa `Equation.3` |
| `Possibly an exploit for the OLE2Link vulnerability (VU#921560, CVE-2017-0199)` | klasa `OLE2Link` |
| `Not a well-formed OLE object` | dane obiektu uszkodzone albo celowo zniekształcone — też powód do kwarantanny |

## Przepisy

`scripts/zbuduj-rtf-obiekt.py` buduje RTF z obiektem OLE 1.0 bez prawdziwego ładunku: pakiet z
plikiem o podanej nazwie i treści albo obiekt wskazanej klasy, opcjonalnie zaciemniony.

### Pakiet z plikiem wykonywalnym

```bash przepis
python3 -I "$SKILL_DIR/scripts/zbuduj-rtf-obiekt.py" zalacznik.rtf pakiet faktura.bat 'echo test'
rtfobj zalacznik.rtf > wynik.txt 2>&1
grep -oE "class name: b'Package'|Filename: 'faktura.bat'|EXECUTABLE FILE" wynik.txt
# oczekiwane: class name: b'Package'
# oczekiwane: Filename: 'faktura.bat'
# oczekiwane: EXECUTABLE FILE
```

### Zapis obiektu do katalogu

```bash przepis
python3 -I "$SKILL_DIR/scripts/zbuduj-rtf-obiekt.py" zalacznik.rtf pakiet faktura.bat 'echo test'
rtfobj -s all -d obiekty zalacznik.rtf > /dev/null 2>&1
ls obiekty; cat obiekty/*
# oczekiwane: zalacznik.rtf_faktura.bat
# oczekiwane: echo test
```

Zapisany plik jest ładunkiem pakietu, nie całym obiektem. Nie uruchamiaj go; sprawdź `file` i
`sha256sum`.

### Klasa Equation.3

```bash przepis
python3 -I "$SKILL_DIR/scripts/zbuduj-rtf-obiekt.py" rownanie.rtf klasa Equation.3
rtfobj rownanie.rtf | tr -s ' ' | grep -o 'CVE-2017-11882'
# oczekiwane: CVE-2017-11882
```

### Zaciemnione dane obiektu

```bash przepis
python3 -I "$SKILL_DIR/scripts/zbuduj-rtf-obiekt.py" zaciemniony.rtf pakiet skrypt.js 'WScript.Echo(1)' --zaciemnij
grep -c danacoxyz zaciemniony.rtf
rtfobj zaciemniony.rtf | grep -oE "Filename: 'skrypt.js'|EXECUTABLE FILE"
# oczekiwane: Filename: 'skrypt.js'
# oczekiwane: EXECUTABLE FILE
```

Proste wyszukanie `objdata` i dekodowanie szesnastkowe nie poradzi sobie z takim plikiem;
`rtfobj` pomija odstępy i nieznane grupy `{\*\…}`, tak jak Word.

### RTF bez obiektów, brak pliku

```bash przepis
printf '{\\rtf1\\ansi Zwykly tekst.}' > czysty.rtf
rtfobj czysty.rtf > wynik.txt 2>&1; echo "kod=$? obiektow=$(grep -cE '^[0-9]+ +\|' wynik.txt)"
kod=0; rtfobj nie-ma.rtf > /dev/null 2>&1 || kod=$?; echo "brak pliku: kod=$kod"
# oczekiwane: kod=0 obiektow=0
# oczekiwane: brak pliku: kod=1
```

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| kod 0 przy znalezionym obiekcie | kod nie niesie werdyktu | oceniaj tabelę: `EXECUTABLE FILE`, `CVE-`, `Not a well-formed` |
| pusta tabela dla `.docx`, `.doc` | to nie RTF | `oleobj`, `oleid` |
| `.doc` z treścią `{\rtf` | RTF przemianowany na `.doc` (częsty podstęp) | `file`; analizuj `rtfobj`, nie `oleobj` |
| `mraptor` na RTF kończy się wyjątkiem | `mraptor` nie obsługuje RTF | dla RTF wystarczy `rtfobj` (RTF nie ma VBA) |
| zapisane pliki w katalogu projektu | brak `-d` | zawsze `-d $TMPDIR/…` |
| ten sam obiekt w dwóch raportach różni się `index` | plik zmieniony albo inny wariant | porównuj `MD5` |

## Raport

Dla każdego obiektu: `id`, klasa, nazwa pliku z pakietu, `EXECUTABLE FILE` lub numer CVE, MD5 i
decyzja (kwarantanna, analiza ładunku, przepuszczenie). Zaznacz, że analiza była statyczna i że
ładunku nie uruchamiano.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/zbuduj-rtf-obiekt.py](scripts/zbuduj-rtf-obiekt.py) | gdy potrzebujesz próbnego RTF z pakietem, klasą podatną albo zaciemnionymi danymi do sprawdzenia `rtfobj` lub własnego filtra poczty |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rtfobj` · danaco-id-0085 · plik `SKILL.md`
