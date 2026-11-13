---
name: irb
description: "Interaktywna konsola Ruby (IRB 1.18 na koncie `danaco-official`, 1.14.3 dołączony do Ruby 3.4.11): liczy wyrażenia, pokazuje metody obiektu (ls), ładuje kod projektu (-Ilib -r) i gemy z Gemfile (bundle exec irb), a bez terminala czyta polecenia ze stdin. Używaj, gdy pada „konsola Ruby”, „irb”, „REPL Ruby”, „sprawdź, co zwraca ta metoda”, „jakie metody ma ten obiekt”, „pobaw się klasą z lib/”, „konsola z gemami projektu”, także przy sesji z rails console, która opiera się na IRB."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/irb); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0733
  program: irb
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.18.0"
---

# irb — konsola Ruby

IRB wylicza każde wyrażenie i wypisuje jego wartość (`inspect`). Dla człowieka to REPL z podpowiedziami;
dla agenta bez terminala to sposób na szybkie obejrzenie wartości i metod — polecenia podajesz na stdin.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `irb` → nakładka `/danaco-nexus/danaco-programs/bin/irb` → Ruby 3.4.11 z `kod/ruby` |
| wersja | gem konta wygrywa: admin ma `irb 1.18.0` w `GEM_HOME`; przy pustym `GEM_HOME` (np. inne konto) działa dołączony `irb 1.14.3` |
| gemy | nakładka dokłada do `GEM_PATH` gemy dołączone do Rubiego (minitest, rake, csv, json) |
| historia | bez terminala nie jest zapisywana; `~` i tak jest zamknięty do zapisu |

Wersja zależy od konta, bo `GEM_HOME` jest osobny dla admina i agenta. IRB 1.18 wymaga gemów `rbs` ≥ 4.0
i `rdoc` 8; przy `Gem::UnsatisfiableDependencyError` na starcie uruchom `GEM_HOME=$TMPDIR/g irb`
(dołączona 1.14.3) albo uzupełnij gemy konta poleceniem `gem install rbs`.

## Przepisy

### Wyrażenia ze stdin, bez terminala

```bash przepis
printf 'x = [3, 1, 2]\nx.sort\n"Łódź".upcase\n{a: 1}.merge(b: 2)\n' | irb --noprompt --nocolorize
# oczekiwane: [1, 2, 3]
# oczekiwane: "ŁÓDŹ"
# oczekiwane: {a: 1, b: 2}
```

`--noprompt` usuwa znak zachęty, `--nocolorize` kody ANSI. Na początku zawsze pojawia się baner
(„Switch to inspect mode.” i logo) — przy obróbce wyniku pomijaj go albo licz wprost `ruby -e`.

### Kod projektu i introspekcja

```bash przepis
mkdir lib
cat > lib/vat.rb <<'RB'
module Vat
  STAWKI = {podstawowa: 0.23, obnizona: 0.08}.freeze
  def self.brutto(netto, stawka = :podstawowa) = (netto * (1 + STAWKI.fetch(stawka))).round(2)
end
RB
printf 'Vat.brutto(100)\nVat.brutto(100, :obnizona)\nls Vat\n' | irb -Ilib -rvat --noprompt --nocolorize
# oczekiwane: 123.0
# oczekiwane: 108.0
# oczekiwane: Vat.methods: brutto
# oczekiwane: constants: STAWKI
```

`-I` dopisuje katalog do `$LOAD_PATH`, `-r` ładuje plik przed startem. Polecenie `ls OBIEKT` pokazuje
metody i stałe — szybciej niż czytanie źródeł, gdy trzeba ustalić API klasy.

### Wyjątek nie zmienia kodu wyjścia

```bash przepis
printf '1/0\nputs "dalej"\n' | irb --noprompt --nocolorize > wynik.txt 2>&1; echo "kod $?"
grep -o 'divided by 0 (ZeroDivisionError)' wynik.txt
grep -x dalej wynik.txt
# oczekiwane: kod 0
# oczekiwane: divided by 0 (ZeroDivisionError)
# oczekiwane: dalej
```

IRB wypisuje wyjątek, idzie dalej i kończy się kodem 0. Dlatego nie używaj go w skryptach ani kontrolach
CI — tam `ruby -e '…'` albo `ruby plik.rb`, które przy wyjątku dają kod 1.

### Konsola z gemami projektu

```bash przepis
printf 'source "https://rubygems.org"\ngem "minitest", "~> 5.25"\n' > Gemfile
bundle install --local > /dev/null
printf 'require "minitest"\nMinitest::VERSION.start_with?("5.")\n' | bundle exec irb --noprompt --nocolorize
# oczekiwane: true
```

W katalogu z `Gemfile` uruchamiaj `bundle exec irb` — wtedy widać dokładnie wersje z `Gemfile.lock`,
a nie przypadkowe gemy konta. Rails: `bin/rails console` (to także IRB).

## Opcje warte zapamiętania

| Opcja | Kiedy |
|---|---|
| `--noprompt`, `--nocolorize` | wejście ze stdin, czysty wynik do pliku |
| `--noecho` | nie wypisuje wartości wyrażeń, tylko to, co wypisze `puts` |
| `--prompt xmp` | każdy wynik w wierszu `==>wartość` pod wyrażeniem — czytelny zapis do notatki |
| `-I KATALOG`, `-r BIBL` | kod projektu i biblioteki ładowane przed startem |
| `-f` | bez pliku konfiguracji `.irbrc` — powtarzalny start |
| `--back-trace-limit N` | krótszy lub dłuższy ślad stosu |

Polecenia wewnątrz konsoli: `ls OBIEKT` (metody i stałe), `show_source Klasa#metoda` (źródło metod
napisanych w Ruby; dla metod w C zgłasza „Couldn't locate a definition”), `show_doc`, `help`.

## Pułapki

- **Baner na wyjściu** — każde uruchomienie ze stdin zaczyna się trzema wierszami logo; parsuj tylko
  wiersze po wyrażeniach albo użyj `ruby -e`.
- **Kod 0 mimo wyjątku** (przepis 3) — IRB nie nadaje się do automatów.
- **Inna wersja na innym koncie** — 1.18 z `GEM_HOME` admina, 1.14.3 dołączona; zachowanie poleceń
  (`ls`, `show_source`) bywa różne.
- **Gemy projektu** widzi tylko `bundle exec irb` w katalogu z `Gemfile`.
- **Interaktywne wywołanie bez stdin** zawiesza agenta — zawsze podawaj polecenia potokiem.

## Kiedy nie irb

- skrypt, jednolinijkowiec, kontrola w CI — `ruby` (`-e`, `-c`, kod wyjścia 1 przy wyjątku);
- zadania projektu — `rake`; zależności — `bundle`; instalacja gemu — `gem`;
- definicje, odwołania i diagnostyka kodu jak w edytorze — `ruby-lsp`; styl — `rubocop`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `irb` · danaco-id-0733 · plik `SKILL.md`
