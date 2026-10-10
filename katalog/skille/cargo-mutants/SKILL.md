---
name: cargo-mutants
description: "Testy mutacyjne projektu Rust (cargo-mutants 27.1.0): psuje kod w drobny, systematyczny sposób (zamiana operatorów, zwracana stała zamiast ciała funkcji, odwrócone porównania), dla każdego mutanta buduje projekt i uruchamia cargo test, a przeżyłe mutanty wskazują miejsca, w których testy niczego nie sprawdzają; wynik w mutants.out (missed.txt, outcomes.json), kod 2 przy przeżyłych, zakres zawężany do pliku (-f) albo zmian (--in-diff). Używaj zawsze, gdy pytanie brzmi: czy testy Rust coś naprawdę sprawdzają, pokrycie jest wysokie, a błędy przechodzą, oceń testy w PR, mutation score, przeżyłe mutanty, także gdy użytkownik nie wymienia cargo-mutants."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (cargo mutants albo cargo-mutants mutants); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1008
  program: cargo-mutants
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "27.1.0"
---

# cargo-mutants

Pokrycie mówi, co się wykonało; mutacje mówią, co zostało sprawdzone. Mutant **zabity** (caught)
= testy zauważyły zmianę; **przeżył** (missed) = istnieje błąd tej postaci, którego testy nie
wykryją. Każdy przeżyły mutant to konkretny plik:wiersz i konkretna brakująca asercja.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `cargo mutants …` albo `cargo-mutants mutants …` (nakładka ustawia `CARGO_HOME` konta) |
| wersja | 27.1.0 (`cargo mutants --version`; `cargo-mutants --version` kończy się błędem — to wtyczka cargo) |
| wynik | katalog `mutants.out/` w projekcie albo w `-o KATALOG` |
| kody wyjścia | 0 wszystkie zabite, 2 są przeżyłe; według dokumentacji 3 przekroczenia czasu, 4 testy nie przechodzą bez mutacji |

Każdy mutant to budowa i pełny `cargo test`: `nice -n 10`, `-j 4`, `CARGO_BUILD_JOBS=4`, zakres
zawężony do pliku albo zmian.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `--list` | lista mutantów bez uruchamiania (koszt = liczba × czas testów) |
| `-f PLIK`, `-e PLIK` | tylko / bez wskazanych plików |
| `--in-diff PLIK.diff` | tylko mutanty w zmienionych wierszach (diff z prefiksami `a/` `b/`, np. `git diff`) |
| `-j N` | równoległe kopie projektu |
| `-o KATALOG` | miejsce `mutants.out` |
| `--no-times` | bez czasów w wyniku (powtarzalny tekst) |
| `--check` | tylko kompilacja mutantów, bez testów |
| `--shard K/N` | podział na N zadań CI |
| `.cargo/mutants.toml`: `exclude_re = ["…"]` | stałe wykluczenia (z komentarzem „dlaczego”) |

Pliki w `mutants.out/`: `missed.txt`, `caught.txt`, `timeout.txt`, `unviable.txt` (mutant się nie
kompiluje — nie jest winą testów), `outcomes.json` (liczby i szczegóły), `diff/` (łatki), `log/`.

## Przepisy

`scripts/zaloz-crate.sh` zakłada crate `rabaty`: `rabat(kwota_gr, staly)` — 5% od 100 000 gr,
stały klient +2 pp. Domyślne testy są słabe: asercja `> 0` i brak przypadku stałego klienta.

### Ile mutantów i jakich

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" rabaty > /dev/null && cd rabaty
cargo mutants --list | wc -l
cargo mutants --list | grep -c 'replace >= with <'
# oczekiwane: 9
# limit: 300
```

cargo-mutants zamienia `>=` tylko na `<`, nie na `>` — granicy progu za ciebie nie wymusi.

### Słabe testy: trzy przeżyłe mutanty

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" rabaty > /dev/null && cd rabaty
kod=0
CARGO_BUILD_JOBS=4 nice -n 10 cargo mutants --no-times -j 4 > wynik.txt 2>&1 || kod=$?
grep -E '^MISSED|mutants tested' wynik.txt | tr -s ' '; echo "kod=$kod"
# oczekiwane: MISSED src/lib.rs:4:21: replace += with -= in rabat
# oczekiwane: MISSED src/lib.rs:5:21: replace / with * in rabat
# oczekiwane: 9 mutants tested: 3 missed, 6 caught
# oczekiwane: kod=2
# limit: 600
```

Diagnoza: wiersz 4 (`staly`) nie ma testu z `true`; `/ → *` przeżył, bo `> 0` nie sprawdza wartości.

### Dokładne asercje i granica: wszystkie zabite

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" rabaty --mocne-testy > /dev/null && cd rabaty
CARGO_BUILD_JOBS=4 nice -n 10 cargo mutants --no-times -j 4 2>&1 | tail -1
python3 -I -c 'import json; d=json.load(open("mutants.out/outcomes.json")); print("razem", d["total_mutants"], "przezylo", d["missed"], "zabite", d["caught"])'
# oczekiwane: 9 mutants tested: 9 caught
# oczekiwane: razem 9 przezylo 0 zabite 9
# limit: 600
```

Dopisane testy: `rabat(200_000, false) == 10_000`, `rabat(100_000, false) == 5_000`,
`rabat(99_999, false) == 0`, `rabat(1_000, true) == 20`.

### Tylko zmienione wiersze

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" rabaty > /dev/null && cd rabaty
mkdir -p a/src b/src && cp src/lib.rs a/src/lib.rs
sed -i 's/if staly { proc += 2; }/if staly {\n        proc += 2;\n    }/' src/lib.rs
cp src/lib.rs b/src/lib.rs
diff -u a/src/lib.rs b/src/lib.rs > zmiana.diff || true
cargo mutants --in-diff zmiana.diff --list | grep -c 'replace +='
cargo mutants --in-diff zmiana.diff --list | grep -c 'replace / with' || true
# oczekiwane: 2
# limit: 300
```

W repozytorium: `git diff main > zmiana.diff`. Mutanty w niezmienionych wierszach (`/`, `*`) nie
wchodzą do przebiegu.

### Stałe wykluczenie z uzasadnieniem

```bash przepis
bash "$SKILL_DIR/scripts/zaloz-crate.sh" rabaty > /dev/null && cd rabaty
mkdir -p .cargo
cat > .cargo/mutants.toml <<'TOML'
# Zwrot 1 z rabat() jest sprawdzany testem kontraktowym w innym repozytorium.
exclude_re = ["replace rabat -> u64 with 1"]
TOML
cargo mutants --list | wc -l
# oczekiwane: 8
# limit: 300
```

## Jak czytać przeżyłe mutanty

1. Brakuje asercji → dopisz test, który by go zabił (najczęstsze).
2. Mutant równoważny (zmiana nie zmienia zachowania) → wyklucz z komentarzem. Sprawdzian: czy
   umiesz wskazać wejście, dla którego oryginał i mutant dają inny wynik? Jeśli tak — to brakujący
   test, nie równoważność.
3. Kod martwy lub zbędny → usuń kod, nie dopisuj testu.
4. `unviable` ignoruj; `timeout` (mutant zapętlił kod) liczy się jako wykryty.

Progi orientacyjne: logika finansowa i biznesowa 80–90% zabitych, kod pomocniczy 60%; poniżej 50%
testy praktycznie nie chronią przed regresją. Wynik jest wskaźnikiem, nie celem.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `cargo-mutants --version` → `unexpected argument` | wtyczka wołana bez podpolecenia | `cargo mutants --version` |
| `FAILED Unmutated baseline` | testy nie przechodzą bez mutacji | najpierw napraw testy |
| przebieg trwa godzinami | mutanty × czas testów | `-f`, `--in-diff`, `--shard`, `--list` przed startem |
| kod 2 przerywa skrypt z `set -e` | 2 = przeżyłe, nie awaria programu | czytaj jawnie `|| kod=$?` |
| `mutants.out` w repozytorium | domyślny katalog projektu | `.gitignore` albo `-o $TMPDIR/…` |
| `--in-diff` nic nie znajduje | ścieżki w diffie bez `a/` `b/` albo z innego katalogu | diff z korzenia crate'u, format `git diff` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/zaloz-crate.sh](scripts/zaloz-crate.sh) | gdy chcesz pokazać słabe i mocne testy na gotowym przykładzie albo sprawdzić środowisko |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cargo-mutants` · danaco-id-1008 · plik `SKILL.md`
