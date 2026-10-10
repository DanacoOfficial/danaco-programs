---
name: rake
description: "Uruchamia zadania projektu Ruby z pliku Rakefile (Rake 13.2.1, Ruby 3.4.11): testy przez Rake::TestTask, budowa plików z regułami i zależnościami czasowymi (file, rule, directory), zadania z argumentami, sprzątanie CLEAN, przebieg na sucho -n i graf zależności -P. Używaj zawsze, gdy pada „rake”, „Rakefile”, „rake test”, „rake db:migrate”, „jakie zadania ma projekt Ruby”, „rake aborted”, „Don't know how to build task”, „zbuduj gem przez rake”, także gdy projekt Rails, Jekyll albo gem ma zadania zapisane w Rakefile."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/rake); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0845
  program: rake
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "13.2.1"
---

# rake — zadania projektu Ruby

Rake czyta `Rakefile` (szuka go także w katalogach nadrzędnych) i wykonuje zadania z zależnościami.
Zadania `file` i `rule` porównują czasy plików, więc jak `make` przebudowują tylko to, co się zmieniło.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rake` → nakładka `/danaco-nexus/danaco-programs/bin/rake` (Ruby 3.4.11 z `kod/ruby`) |
| wersja | `rake, version 13.2.1` — gem dołączony do Rubiego, działa bez instalacji i bez `bundle` |
| w projekcie z Gemfile | `bundle exec rake …` — wersja Rake z `Gemfile.lock`; bez `gem "rake"` w Gemfile Bundler odmówi |

## Przepisy

### Lista zadań, także bez opisu

```bash przepis
sh "$SKILL_DIR/scripts/projekt-rake.sh" > /dev/null
rake -T
rake -AT | grep pomocnicze
# oczekiwane: rake build          # Konwertuje src/*.md do out/*.txt
# oczekiwane: rake pozdrow[imie]  # Pozdrowienie z argumentem
# oczekiwane: rake pomocnicze
```

`rake -T` pokazuje tylko zadania z `desc`. Zadanie bez opisu istnieje, ale widać je dopiero w `-AT` —
zanim uznasz, że zadania nie ma, sprawdź `-AT`.

### Testy, argumenty i kod wyjścia

```bash przepis
sh "$SKILL_DIR/scripts/projekt-rake.sh" > /dev/null
rake test 2>&1 | tail -1
rake "pozdrow[Ewa]"
rake brak > blad.txt 2>&1 || echo "kod $?"
head -2 blad.txt
# oczekiwane: 1 runs, 1 assertions, 0 failures, 0 errors, 0 skips
# oczekiwane: Cześć, Ewa
# oczekiwane: Don't know how to build task 'brak'
# oczekiwane: kod 1
```

Argumenty podawaj w cudzysłowie (`"zadanie[a,b]"`): bez niego zsh traktuje nawiasy jako wzorzec
plików, a spacja po przecinku dzieli argument na dwa słowa powłoki. Nieudane zadanie albo test kończy
Rake kodem 1 („rake aborted!”), więc nadaje się do CI.

### Budowa przyrostowa, przebieg na sucho i sprzątanie

```bash przepis
sh "$SKILL_DIR/scripts/projekt-rake.sh" > /dev/null
rake build && cat out/notatka.txt
rake build; echo "drugie wywołanie bez pracy"
touch src/notatka.md && rake -n build 2>&1 | grep Execute
rake clean && ls out | wc -l
# oczekiwane: zbudowano out/notatka.txt
# oczekiwane: # ŻÓŁW
# oczekiwane: drugie wywołanie bez pracy
# oczekiwane: ** Execute (dry run) out/notatka.txt
# oczekiwane: 0
```

Reguła przebudowuje plik tylko wtedy, gdy źródło jest nowsze. `-n` pokazuje, co zostałoby wykonane,
bez uruchamiania akcji — używaj go przed zadaniami, które coś usuwają albo wdrażają.

### Graf zależności i opis zadania

```bash przepis
sh "$SKILL_DIR/scripts/projekt-rake.sh" > /dev/null
rake -P | sed -n '/^rake build/,/^rake clean/p'
rake -D pozdrow
# oczekiwane: out/notatka.txt
# oczekiwane: Pozdrowienie z argumentem
```

## Opcje warte zapamiętania

| Opcja | Kiedy |
|---|---|
| `-T [WZORZEC]`, `-AT`, `-D`, `-W` | lista, wszystkie zadania, pełny opis, miejsce definicji w pliku |
| `-n`, `--dry-run` | co by się wykonało, bez akcji |
| `-P` | zadania z zależnościami |
| `-t`, `--trace` | ślad wywołań i pełny ślad stosu przy błędzie |
| `-f PLIK`, `-C KATALOG`, `-N` | inny Rakefile, inny katalog, bez szukania w katalogach nadrzędnych |
| `-B` | buduje wszystko, także aktualne cele |
| `-m`, `-j N` | zadania równoległe; domyślne `-j` to liczba rdzeni + 4 |
| `-p KOD`, `-e KOD` | wylicza kod Ruby z załadowanym Rake |

## Pułapki

- **Równoległość na wspólnym serwerze** — `-m` bez `-j` uruchamia do 36 wątków (32 rdzenie + 4);
  podawaj `-j 4` i `nice -n 10`, żeby nie zagłodzić innych prac.
- **Wersja z Gemfile** — w projekcie z `Gemfile.lock` wołaj `bundle exec rake`, inaczej Rake 13.2.1
  i gemy konta mogą różnić się od wersji projektu.
- **„No Rakefile found”** — Rake szuka pliku w bieżącym katalogu i wyżej; uruchamiaj z katalogu
  projektu albo `-C katalog`. Plik Rakefile w katalogu nadrzędnym potrafi zostać użyty przypadkiem;
  `-N` to wyłącza.
- **Zadania Rails** (`db:migrate`, `assets:precompile`) wymagają zależności projektu i bazy —
  najpierw `bundle install`, potem `bin/rails …` albo `bundle exec rake …`.
- **Pliki wynikowe** trzymaj w katalogu projektu, próby w `$TMPDIR`; `~` jest zamknięty do zapisu.

## Kiedy nie rake

- zadania niezwiązane z Rubim — `just` albo `make`;
- jednorazowy skrypt — `ruby`; konsola — `irb`;
- instalacja zależności — `bundle`; budowa gemu bez Rakefile — `gem build`.

## Pliki paczki

- `scripts/projekt-rake.sh` — zakłada w bieżącym katalogu projekt z Rakefile (testy, reguła budowy,
  argumenty, CLEAN); sięgnij po niego do prób albo jako wzór Rakefile.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rake` · danaco-id-0845 · plik `SKILL.md`
