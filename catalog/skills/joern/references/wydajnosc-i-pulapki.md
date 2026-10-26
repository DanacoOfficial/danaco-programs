---
skill: joern
danaco-id: danaco-id-0066
program: joern
plik: references/wydajnosc-i-pulapki.md
temat: "Joern w praktyce: tryb interaktywny, katalog workspace, czas startu JVM, uruchamianie ciężkie, RAM"
---

# Wydajność i pułapki Joern

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `joern` wisi, wynik wygląda na nieaktualny, uruchomienie trwa długo, brakuje
pamięci albo planujesz analizę dużego repozytorium na współdzielonym serwerze.

## Spis treści

1. Tryb interaktywny a automatyzacja
2. Katalog workspace i pamięć podręczna CPG
3. Czas uruchomienia
4. Duże projekty i pamięć
5. Ciężkie uruchomienia na serwerze współdzielonym
6. Mapa narzędzi Joern
7. Zapisy plików

## 1. Tryb interaktywny a automatyzacja

Polecenie `joern` bez `--script` uruchamia interaktywną powłokę i czeka na wejście. W skrypcie
albo potoku zawiesza to cały proces. Zasady:

- zawsze `joern --script plik.sc < /dev/null`;
- `joern` nie ma opcji `--version`: wywołanie jej uruchamia powłokę i zawiesza skrypt. Wersję
  sprawdzaj przez `joern-scan --help` (pierwszy wiersz to `Version: ...`);
- do sprawdzenia, że polecenie działa, użyj `joern --help < /dev/null`.

## 2. Katalog workspace i pamięć podręczna CPG

Każde `importCode` i `joern-scan` tworzy podkatalog `workspace/<nazwa-projektu>/` z zapisanym
CPG (`cpg.bin.tmp`) w katalogu, z którego uruchomiono polecenie. Skutki:

- powtórne uruchomienie na tym samym katalogu źródłowym korzysta z zapisanego CPG; w logu widać
  `Loading base CPG from: .../workspace/<projekt>/cpg.bin.tmp` i `Creating working copy of CPG to be safe`;
  oszczędza to czas przy wielu zapytaniach do tego samego kodu;
- zmiany w plikach źródłowych nie są automatycznie uwzględniane. Po edycji usuń katalog
  `workspace/` (przez `rm`) albo użyj `joern-scan --overwrite`, który wymusza przebudowę;
- katalog `workspace/` powstaje w katalogu bieżącym, więc uruchamiaj polecenia w katalogu
  projektu lub w `$TMPDIR`, nie w katalogu domowym.

## 3. Czas uruchomienia

Joern to JVM ze Scalą 3 i setkami plików jar w classpath. Narzut startowy to rzędu kilkunastu
sekund przy każdym uruchomieniu `joern` lub `joern-scan`, niezależnie od rozmiaru kodu.
Budowa CPG dla jednoplikowego przykładu dodaje kolejne sekundy. Wnioski:

1. Zapytania łącz w jednym skrypcie `.sc`, zamiast uruchamiać `joern` osobno dla każdego.
2. Dla wielu kolejnych zapytań użyj serwera REST (`references/serwer-rest.md`) albo
   interaktywnej sesji.
3. Do testów ustaw limit czasu zgodny z tym narzutem; domyślne 180 s wystarcza dla małych
   przykładów, dla większych podaj `# limit: 600` w przepisie.

## 4. Duże projekty i pamięć

- Konsola potrzebuje kilku GB pamięci RAM na duże projekty.
- Najpierw zbuduj CPG tylko dla potrzebnych katalogów (`joern-parse`), bo czas i pamięć rosną
  szybko z rozmiarem źródeł.
- Przy mieszanych projektach podaj język (`--language`) zamiast zgadywania po rozszerzeniach.
- Pierwsze uruchomienie `joern-scan` pobiera zapytania przez sieć.

## 5. Ciężkie uruchomienia na serwerze współdzielonym

Joern uruchamia ciężki proces JVM. Na współdzielonym serwerze uruchamiaj go kolejkowo, z niskim
priorytetem i limitem czasu:

```
flock "$TMPDIR/joern.blokada" nice -n 19 ionice -c3 timeout 1800 joern --script plik.sc < /dev/null
```

`flock` ustawia kolejkę, `nice` i `ionice` obniżają priorytet, `timeout` kończy zawieszony
proces. Dla małych przykładów z paczki wystarczy zwykłe uruchomienie.

## 6. Mapa narzędzi Joern

| Polecenie | Rola | Skill |
|---|---|---|
| `joern` | konsola CPGQL, `--script`, serwer REST | `joern` |
| `joern-parse` | budowa grafu CPG (`cpg.bin`) | `joern-parse` |
| `joern-scan` | skan gotowymi regułami | `joern-scan` |

Gotowe reguły bez pisania zapytań to zadanie `joern-scan`; szeroki skan SAST to `semgrep` albo
`codeql`.

## 7. Zapisy plików

Pliki wynikowe (`cpg.bin`, `workspace/`, wyniki skryptów) zapisuj w katalogu projektu albo w
`$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do
odczytu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern` · danaco-id-0066 · plik `references/wydajnosc-i-pulapki.md`
