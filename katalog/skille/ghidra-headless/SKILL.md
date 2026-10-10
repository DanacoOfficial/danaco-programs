---
name: ghidra-headless
description: "Analizuje i dekompiluje binarki bez kodu źródłowego Ghidrą bez okna (Ghidra 12.1.4, analyzeHeadless): pliki ELF, PE, Mach-O, biblioteki .so i .dll, firmware, wiele architektur (x86-64, ARM, MIPS, RISC-V); wykrywanie funkcji, dekompilacja do pseudo-C, odczyt nazw z DWARF, skrypty Java (GhidraScript) z eksportem wyników do pliku. Używaj, gdy pada: co robi ta zamknięta biblioteka albo binarka bez źródeł, dlaczego program bez źródeł się wywala, zdekompiluj funkcję, wypisz funkcje pliku wykonywalnego, przeanalizuj firmware lub plik bez symboli. Kod Javy i Androida (APK, DEX, JAR) czytelniej odtworzy jadx, samą listę symboli i sekcji szybciej dadzą nm, objdump i readelf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie ghidra-headless (nakładka: JDK 21, ustawienia Ghidry w katalogu konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0061
  program: ghidra-headless
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "12.1.4"
---

# ghidra-headless — dekompilacja binarek bez okna

Tryb bez interfejsu Ghidry importuje plik, sam rozpoznaje format i parę procesor–kompilator
(`x86:LE:64:default:gcc`), uruchamia automatyczną analizę (funkcje, typy, odwołania, napisy)
i wykonuje skrypty Java na przeanalizowanym programie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ghidra-headless` → nakładka → `kod/ghidra/program/ghidra_12.1.4_PUBLIC/support/analyzeHeadless` z JDK 21 |
| ustawienia i dziennik | nakładka ustawia `XDG_CONFIG_HOME=/danaco-nexus/danaco-cache/konta/<konto>/ghidra/config`, gdy zmienna jest pusta |
| skrypty wbudowane | `Ghidra/Features/*/ghidra_scripts/*.java` (setki; wystarczy nazwa w `-postScript`) |
| czas | mały plik: 15 s (start JVM i analiza 2 s); duże binarki — minuty, zawsze z `timeout` |
| pamięć | domyślnie 2 GiB sterty na proces; więcej: zmienna `GHIDRA_HEADLESS_MAXMEM` |
| kody wyjścia | 1 — błąd krytyczny (zły skrypt, brak katalogu projektu); **0 także przy nieudanym imporcie pliku** — sprawdzaj dziennik |

Kiedy co innego: APK, DEX, JAR, czytelna Java i Kotlin — `jadx` (zasoby i manifest — `apktool`);
tylko symbole, sekcje, deasemblacja — `nm`, `objdump -d`, `readelf -a`; debugowanie działającego
procesu — `gdb`; analiza kodu źródłowego — `semgrep`, `codeql`.

## Wywołanie

```
ghidra-headless KATALOG_PROJEKTU NAZWA [-import PLIK|KATALOG | -process [PLIK]]
  [-scriptPath "ŚCIEŻKA1;ŚCIEŻKA2"] [-postScript Skrypt.java [argumenty…]] [-preScript …]
  [-deleteProject] [-readOnly] [-overwrite] [-noanalysis] [-max-cpu N] [-analysisTimeoutPerFile S]
  [-processor ID_JĘZYKA] [-loader NAZWA] [-log PLIK]
```

- `KATALOG_PROJEKTU` musi istnieć i nie może zawierać elementu zaczynającego się od kropki (`..`,
  `.ukryty`) — podawaj ścieżkę bezwzględną.
- `-deleteProject` po jednorazowej analizie; `-readOnly` analizuje bez zapisu do projektu.
- Praca iteracyjna: zaimportuj raz bez `-deleteProject`, potem `-process PLIK -noanalysis` z kolejnymi
  skryptami — bez powtarzania najdroższego etapu.
- `-max-cpu 4` na współdzielonym serwerze; `-analysisTimeoutPerFile` przy imporcie katalogu.
- Surowy firmware bez nagłówka: `-loader BinaryLoader -processor ARM:LE:32:v7` (i ewentualnie
  `-loader-baseAddr`).
- W skryptach `askFile`, `askString` i pokrewne w trybie bez okna biorą kolejne argumenty podane po
  nazwie skryptu — gotowe skrypty pisane pod okno często działają bez zmian.

## Przepisy

### Dekompilacja wszystkich funkcji z odczytem nazw z DWARF

```bash przepis
printf '#include <stdio.h>\nlong silnia(int n) { return n < 2 ? 1 : n * silnia(n - 1); }\nint main(void) { printf("%%ld\\n", silnia(5)); return 0; }\n' > prosty.c
gcc -O0 -g -o prosty prosty.c
"$SKILL_DIR/scripts/analizuj.sh" prosty robocze dekompilacja.txt
grep -A14 '^long silnia' robocze/dekompilacja.txt | grep -c 'silnia(n + -1)'
# oczekiwane: OK: dekompilacja
# oczekiwane: 1
# limit: 600
```

`scripts/analizuj.sh` importuje plik, eksportuje pseudo-C każdej funkcji (`// === nazwa @ adres ===`)
i zwraca 1, gdy dziennik zawiera `ERROR REPORT` albo `Abort due to Headless`.

### Lista funkcji biblioteki .so do TSV

```bash przepis
printf 'int mnoz_i_dodaj(int a, int b, int c) { return a * b + c; }\nint czy_pierwsza(int n) { for (int d = 2; d * d <= n; d++) if (n %% d == 0) return 0; return n > 1; }\n' > lib.c
gcc -O2 -fPIC -shared -o libprosta.so lib.c
mkdir projekt
ghidra-headless "$PWD/projekt" p -import libprosta.so -max-cpu 4 -scriptPath "$SKILL_DIR/scripts" -postScript ListaFunkcji.java "$PWD/funkcje.tsv" -deleteProject > dziennik.txt 2>&1
grep -E '^(mnoz_i_dodaj|czy_pierwsza)' funkcje.tsv | cut -f1 | sort
# oczekiwane: czy_pierwsza
# oczekiwane: mnoz_i_dodaj
# limit: 600
```

Nazwy funkcji eksportowanych są w tablicy symboli dynamicznych, więc zostają nawet w bibliotece bez
DWARF. Kolumny TSV: nazwa, adres, rozmiar w bajtach, liczba parametrów.

### Binarka bez symboli i zoptymalizowana

```bash przepis
printf '#include <stdio.h>\nstatic long silnia(int n) { return n < 2 ? 1 : n * silnia(n - 1); }\nint main(int c, char **v) { printf("%%ld\\n", silnia(c + 3)); return 0; }\n' > p.c
gcc -O2 -s -o prosty-strip p.c
mkdir projekt
ghidra-headless "$PWD/projekt" p -import prosty-strip -max-cpu 4 -scriptPath "$SKILL_DIR/scripts" -postScript ListaFunkcji.java "$PWD/f.tsv" -deleteProject > dziennik.txt 2>&1
grep -c silnia f.tsv || true
grep -c '^FUN_' f.tsv
# oczekiwane: 0
# limit: 600
```

Bez symboli funkcje dostają nazwy `FUN_<adres>`, a `-O2` wbudowuje małe funkcje w miejsce wywołania —
w binarce nie ma już osobnej funkcji do zdekompilowania. Brak symboli psuje nazwy, optymalizacja
psuje strukturę; powiedz o tym wprost w raporcie.

### Kod wyjścia 0 mimo błędu importu

```bash przepis
printf 'int f(void) { return 7; }\n' > a.c && gcc -O0 -c -o a.o a.c
mkdir projekt
ghidra-headless "$PWD/projekt" trwaly -import a.o -max-cpu 4 > d1.txt 2>&1
ghidra-headless "$PWD/projekt" trwaly -import a.o -max-cpu 4 > d2.txt 2>&1 && echo "kod=0"
grep -o 'Found conflicting program file in project' d2.txt | head -1
ghidra-headless "$PWD/projekt" trwaly -process a.o -noanalysis -scriptPath "$SKILL_DIR/scripts" -postScript ListaFunkcji.java "$PWD/f.tsv" > d3.txt 2>&1
cut -f1 f.tsv | grep -x f
# oczekiwane: kod=0
# oczekiwane: Found conflicting program file in project
# oczekiwane: f
# limit: 900
```

Drugi import tego samego pliku bez `-overwrite` kończy się kodem 0, a błąd jest tylko w dzienniku
(`ERROR REPORT`). Ten sam wzorzec dotyczy importu katalogu: pliki nierozpoznane (np. źródła `.c`)
dostają `Import failed`, reszta przechodzi, kod całości 0. Zawsze przekierowuj wyjście do pliku
i szukaj `ERROR REPORT`. Trzecie wywołanie pokazuje pracę iteracyjną: `-process -noanalysis`
uruchamia skrypt na zapisanym programie bez ponownej analizy.

## Pliki paczki

- `scripts/analizuj.sh` — import, analiza i eksport dekompilacji z kontrolą dziennika; użyj przy
  pytaniu „co robi ta binarka”.
- `scripts/EksportDekompilacji.java` — skrypt Ghidry: pseudo-C wszystkich funkcji do pliku (argument: ścieżka wyniku).
- `scripts/ListaFunkcji.java` — skrypt Ghidry: lista funkcji do TSV (argument: ścieżka wyniku).
- `references/skrypty-ghidra-api.md` — czytaj, gdy piszesz własny skrypt albo potrzebujesz rzadkiej
  flagi: pełna składnia `analyzeHeadless`, API `GhidraScript`, dekompilacja programowa.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 0, a wyniku brak | błąd importu tylko w dzienniku | `grep 'ERROR REPORT'` w dzienniku |
| `Directory not found` | katalog projektu nie istnieje | `mkdir -p` przed wywołaniem |
| `Path element starting with '.' is not permitted` | `..` albo ukryty katalog w ścieżce | ścieżka bezwzględna bez kropek |
| `Invalid script`, kod 1 | zła nazwa skryptu albo brak `-scriptPath` | popraw nazwę; Ghidra sprawdza skrypty przed importem |
| ostrzeżenia `EXTERNAL block location`, `pcode error` | wpisy PLT bez wskazanych bibliotek | nieszkodliwe |
| jedna duża funkcja zamiast kilku | inlining przy `-O2` | to cecha binarki, nie błąd analizy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ghidra-headless` · danaco-id-0061 · plik `SKILL.md`
