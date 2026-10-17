---
name: oleid
description: "Pokazuje tabelę wskaźników ryzyka pliku Office lub RTF bez otwierania go w Office: format i kontener (OLE, OpenXML), szyfrowanie, makra VBA i XLM, relacje zewnętrzne (zdalny szablon), ObjectPool, Flash, z oceną ryzyka none, info, low, Medium, HIGH. Program oleid z oletools 0.60.2, pierwszy krok kontroli załącznika przed olevba, mraptor, oleobj i rtfobj. Używaj zawsze, gdy zlecenie brzmi: oceń ryzyko załącznika Word, Excel lub PowerPoint przed otwarciem, czy plik ma makra, szyfrowanie albo odnośniki zewnętrzne, pierwszy przegląd podejrzanego dokumentu od klienta, także gdy użytkownik nie wymienia oleid."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie oleid; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0077
  program: oleid
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.60.2"
---

# oleid

`oleid` czyta plik (niczego z niego nie uruchamia) i wypisuje tabelę `Indicator | Value | Risk |
Description`. Odpowiada na pytanie „czy w tym załączniku w ogóle jest coś do zbadania”. Treść makr,
werdykt o makrach i osadzone obiekty dają kolejne narzędzia tej samej rodziny.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `oleid` → `/danaco-nexus/danaco-programs/bin/oleid` → środowisko `/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko` |
| wersja | pakiet oletools 0.60.2; baner `--help` podaje wersję modułu `oleid 0.60.1` |
| składnia | `oleid PLIK...` — jedyna opcja to `-h`; wynik zawsze tabela tekstowa |
| kod wyjścia | 0 po analizie (także pliku podejrzanego), 1 gdy pliku brak (`FileNotFoundError`) |

Nie instaluj oletools przez `pip` gdzie indziej. Podejrzane pliki trzymaj w `$TMPDIR` albo katalogu
projektu, nigdy w `~` ani w katalogu programów.

## Kiedy oleid, a kiedy inny program

| Pytanie | Program |
|---|---|
| czy plik ma makra, szyfrowanie, relacje zewnętrzne, ObjectPool | `oleid` |
| czy makra są złośliwe (kod wyjścia do kontroli) | `mraptor` |
| pełny kod makr, dekodowanie zaciemnienia, JSON do automatu | `olevba` |
| łącza DDE bez makr | `msodde` |
| wyciągnięcie osadzonych plików z DOC/DOCX/XLSX | `oleobj` |
| obiekty w RTF | `rtfobj` |
| usunięcie metadanych przed wysyłką | `mat2` |

## Wskaźniki i ich odczyt

| Wskaźnik | Co znaczy | Kiedy działać |
|---|---|---|
| `File format`, `Container format` | rozpoznany typ (`MS Word 97-2003`, `MS Word 2007+`) i kontener (`OLE`, `OpenXML`) | `Unknown file type` / `Unknown Container` — plik nie jest dokumentem Office, reszty tabeli nie traktuj poważnie |
| `Encrypted` | dokument zaszyfrowany hasłem | `True` — makr nie widać; analiza z hasłem w `olevba -p` |
| `VBA Macros` | `Yes` z ryzykiem `Medium` (bez słów podejrzanych) albo `HIGH` | dalej `mraptor` i `olevba` |
| `XLM Macros` | makra Excel 4.0 | `Yes` — `olevba` pokaże formuły |
| `External Relationships` | liczba relacji `TargetMode="External"`, np. `attachedTemplate` | każde `HIGH` — `oleobj` pokaże adres; zdalny szablon to znany wektor ataku |
| `ObjectPool` | strumień osadzonych obiektów w pliku OLE (`low`) | `oleobj -d` wyciągnie zawartość |
| `Flash objects` | osadzony SWF | rzadkie; traktuj jak obiekt do analizy |
| `Application name`, `Author`, `Properties code page` | metadane z właściwości dokumentu (`info`) | do raportu; nie oceniają ryzyka |

## Przepisy

Przepisy tworzą dane same: `scripts/zbuduj-probki.py` buduje dokumenty OOXML, a
`assets/probka-z-makrem.ppt` to nieszkodliwa prezentacja z makrem `Action_Click` (MsgBox) z
oficjalnego zestawu testowego oletools.

### Prezentacja z makrem VBA

```bash przepis
cp "$SKILL_DIR/assets/probka-z-makrem.ppt" .
oleid probka-z-makrem.ppt > wynik.txt 2>&1
grep -E '^(Container format|VBA Macros) ' wynik.txt | tr -s ' '
# oczekiwane: Container format |OLE |info
# oczekiwane: VBA Macros |Yes |Medium
```

`Medium` znaczy: makra są, ale bez słów kluczowych z listy podejrzanych. O złośliwości rozstrzyga
dopiero `mraptor` i lektura kodu w `olevba`.

### Dokument z relacją do zdalnego szablonu

```bash przepis
python3 -I "$SKILL_DIR/scripts/zbuduj-probki.py" szablon-zdalny
oleid szablon-zdalny.docx > wynik.txt 2>&1
grep -A1 '^External' wynik.txt | tr -s ' '
# oczekiwane: External |1 |HIGH
# oczekiwane: found: attachedTemplate
```

Dokument bez makr może pobrać szablon z makrami przy otwarciu — dlatego relacja zewnętrzna ma `HIGH`.

### Czysty dokument Word

```bash przepis
python3 -I "$SKILL_DIR/scripts/zbuduj-probki.py" bez-makr
oleid pismo.docx > wynik.txt 2>&1
grep -E '^(File format|VBA Macros|External) ' wynik.txt | tr -s ' '
# oczekiwane: File format |MS Word 2007+ |info
# oczekiwane: VBA Macros |No |none
# oczekiwane: External |0 |none
```

### Plik, który nie jest dokumentem Office

```bash przepis
: > pusty.xls
printf '404: Not Found' > strona-bledu.xls
for p in pusty.xls strona-bledu.xls; do
  oleid "$p" 2>&1 | grep -E '^(File format|VBA Macros) ' | tr -s ' '
done
# oczekiwane: File format |Unknown file type |info
# oczekiwane: VBA Macros |Yes |Medium
```

To fałszywe wskazanie: przy nierozpoznanym formacie pole `VBA Macros` jest odruchowo `Yes`.
Strona błędu HTTP zapisana jako `.xls` daje ten sam obraz — przed oceną sprawdź typ i rozmiar.

### Brak pliku to kod 1, nie „czysto”

```bash przepis
kod=0
oleid nie-ma-takiego.doc > wynik.txt 2>&1 || kod=$?
echo "kod=$kod"; grep -c FileNotFoundError wynik.txt
# oczekiwane: kod=1
```

### Kontrola z typem pliku i ostrzeżeniem

```bash przepis
: > pusty.xls
bash "$SKILL_DIR/scripts/kontrola-pliku.sh" pusty.xls 2>&1 | grep -E '^(Typ pliku|Uwaga)'
# oczekiwane: Typ pliku: empty
# oczekiwane: nie dokument Office
```

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `VBA Macros: Yes` przy `Unknown file type` | tryb awaryjny dla nierozpoznanego pliku | ignoruj; ustal typ (`file`, rozmiar) |
| `VBA Macros: No`, a plik zaszyfrowany | makra niewidoczne bez hasła | `olevba -p HASŁO`, hasło od nadawcy innym kanałem |
| brak makr, a plik i tak podejrzany | zdalny szablon, DDE, obiekt OLE | `External Relationships`, `msodde`, `oleobj` |
| automat opiera się na tabeli tekstowej | `oleid` nie ma JSON | kontrolę buduj na kodzie `mraptor` albo `olevba -j` |
| ślad błędu Pythona na ekranie | plik nie istnieje albo brak uprawnień | sprawdź kod wyjścia (1), nie uznawaj pliku za czysty |
| wersja 0.60.1 w banerze | baner modułu | pakiet to 0.60.2 |

## Kolejność kontroli załącznika

1. Kopia do `$TMPDIR`; nie otwieraj w aplikacji biurowej.
2. `bash $SKILL_DIR/scripts/kontrola-pliku.sh plik` — typ, rozmiar, tabela `oleid`.
3. `VBA Macros: Yes` na rozpoznanym formacie → `mraptor -m plik` (werdykt), potem `olevba` (treść).
4. `External Relationships` > 0 albo `ObjectPool: True` → `oleobj` (adres, wyciągnięte pliki).
5. RTF → `rtfobj`; brak makr i dalsze podejrzenie → `msodde`.
6. W raporcie: plik, format, wskaźniki z ryzykiem `Medium`/`HIGH`, decyzja i adnotacja, że analiza
   była statyczna.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/kontrola-pliku.sh](scripts/kontrola-pliku.sh) | pierwszy przegląd pliku: typ, rozmiar i tabela `oleid` z ostrzeżeniem o nierozpoznanym formacie |
| [scripts/zbuduj-probki.py](scripts/zbuduj-probki.py) | gdy potrzebujesz próbnego dokumentu bez makr albo ze zdalnym szablonem do sprawdzenia środowiska |
| [assets/probka-z-makrem.ppt](assets/probka-z-makrem.ppt) | gdy potrzebujesz prawdziwego, nieszkodliwego pliku OLE z makrem VBA |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oleid` · danaco-id-0077 · plik `SKILL.md`
