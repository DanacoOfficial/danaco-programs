---
name: ruby
description: "Uruchamia i sprawdza kod Ruby 3.4.11 (interpreter MRI z Prism i YJIT): skrypty i jednolinijkowce, kontrola składni ruby -c, testy Minitest, przetwarzanie tekstu, CSV i JSON z biblioteki standardowej. Używaj zawsze, gdy pada „uruchom skrypt Ruby”, „napisz to w Ruby”, „sprawdź składnię .rb”, „LoadError”, „testy Minitest”, „ruby -e”, „włącz YJIT”, także przy projektach Rails, Jekyll i fastlane, gdy trzeba najpierw uruchomić sam interpreter."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/ruby); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0854
  program: ruby
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.4.11"
---

# ruby — interpreter Ruby 3.4

Ruby 3.4.11 (MRI, parser Prism, YJIT dostępny przez `--yjit`) zainstalowany przez mise w
`/danaco-nexus/danaco-programs/kod/ruby/program/mise/installs/ruby/3.4.11`. Nakładka
`bin/ruby` ustawia `GEM_HOME` na katalog konta i dokłada do `GEM_PATH` gemy dołączone do Rubiego
(`minitest`, `test-unit`, `rake`, `csv`, `bigdecimal`, `debug`), więc działają one bez instalacji.

## Środowisko na serwerze

| Co | Gdzie |
|---|---|
| interpreter | `ruby -v` → `ruby 3.4.11 (2026-09-23 revision 592f1ffdb3) +PRISM [x86_64-linux]` |
| gemy konta (`GEM_HOME`) | `$XDG_DATA_HOME/gem/ruby/3.4.0` = `/danaco-nexus/danaco-cache/konta/<konto>/local/share/gem/ruby/3.4.0` |
| gemy dołączone do Rubiego | `…/ruby/3.4.11/lib/ruby/gems/3.4.0` (tylko do odczytu) |
| pamięć specyfikacji gemów | `GEM_SPEC_CACHE=/danaco-nexus/danaco-cache/konta/<konto>/xdg/gem/specs` |

Katalog instalacji Rubiego należy do roota, dlatego `gem install` zawsze pisze do `GEM_HOME`
konta. Każde konto (admin, agent) ma osobny zestaw gemów — skrypt, który działa u admina dzięki
gemowi doinstalowanemu ręcznie, u agenta skończy się `LoadError`. W projekcie trzymaj zależności
w `Gemfile` i uruchamiaj przez `bundle exec`.

## Przepisy

Kontrola składni przed uruchomieniem wygenerowanego kodu (Prism podaje miejsce i przyczynę, kod
wyjścia 1), potem właściwe uruchomienie skryptu, który czyta CSV z biblioteki dołączonej:

```bash przepis
printf 'def suma(\n  1\n' > zly.rb
ruby -c zly.rb || echo "składnia: kod $?"
cat > suma.rb <<'RB'
require "csv"
dane = CSV.read(ARGV.fetch(0), headers: true)
puts "suma brutto: #{dane.sum { _1["netto"].to_f * 1.23 }.round(2)}"
RB
printf 'pozycja,netto\nA,100\nB,50.5\n' > faktury.csv
ruby -c suma.rb && ruby suma.rb faktury.csv
# oczekiwane: syntax errors found
# oczekiwane: składnia: kod 1
# oczekiwane: Syntax OK
# oczekiwane: suma brutto: 185.12
```

Testy jednostkowe Minitest (dołączony do Rubiego, bez Bundlera i sieci). `--seed` ustala
kolejność testów, więc błąd zależny od kolejności da się powtórzyć:

```bash przepis
bash "$SKILL_DIR/scripts/projekt-vat.sh"
# opcja-spoza-pomocy: --seed — opcja biblioteki Minitest (minitest/autorun), nie interpretera
ruby -Ilib test/test_vat.rb --seed 42
# oczekiwane: 2 runs, 2 assertions, 0 failures, 0 errors
```

Jednolinijkowce w potoku (`-n` czyta wiersze ze stdin, `-r` ładuje bibliotekę) i YJIT, który jest
wyłączony, dopóki nie podasz `--yjit` albo `RUBY_YJIT_ENABLE=1`:

```bash przepis
printf 'żółw\nłódź\n' | ruby -ne 'puts $_.upcase'
ruby -rjson -e 'puts JSON.generate({"miasto" => "Łódź", "kwota" => 12.5})'
ruby -e 'puts "yjit: #{RubyVM::YJIT.enabled?}"'
ruby --yjit -e 'puts "yjit: #{RubyVM::YJIT.enabled?}"'
# oczekiwane: ŻÓŁW
# oczekiwane: {"miasto":"Łódź","kwota":12.5}
# oczekiwane: yjit: false
# oczekiwane: yjit: true
```

## Najważniejsze opcje

| Opcja | Kiedy |
|---|---|
| `-c plik.rb` | tylko składnia, bez wykonania — tania kontrola przed uruchomieniem cudzego kodu |
| `-e KOD`, `-n`, `-p`, `-r BIBL` | jednolinijkowce; `-n` owija kod w pętlę po wierszach stdin, `-p` dodatkowo wypisuje `$_` |
| `-I KATALOG` | dopisuje katalog do `$LOAD_PATH` (np. `-Ilib` w testach) |
| `-w` | ostrzeżenia (nieużyte zmienne, podejrzane konstrukcje) |
| `--yjit` | kompilator JIT; długie skrypty i aplikacje zyskują około dwukrotnie, krótkie (poniżej 50 ms) prawie nic |
| `-S POLECENIE` | uruchamia plik wykonywalny gemu z `GEM_HOME/bin` (np. `ruby -S rails new app`) |

## Pułapki

- **Gem doinstalowany „u siebie” nie istnieje dla innego konta.** `GEM_HOME` jest osobny dla
  admina i agenta. Przy `LoadError` sprawdź `gem list <nazwa>` na tym koncie, a w projekcie dopisz
  gem do `Gemfile`.
- **Gemy z rozszerzeniami C** (`nokogiri`, `pg`, `mysql2`) kompilują się przy instalacji i
  potrzebują nagłówków systemowych (`-dev`). Brak pakietu zgłoś właścicielowi — apt na serwerze
  pilnuje straż pakietów.
- **Inna wersja Rubiego** (`.ruby-version` z 3.3) — nie stawiaj drugiego interpretera ręcznie;
  wersje projektów prowadzi `mise`.
- **`~` jest zamknięty do zapisu** — nie ustawiaj `GEM_HOME` ani plików wynikowych w katalogu
  domowym; pliki robocze trzymaj w `$TMPDIR`, a pamięci podręczne w `/danaco-nexus/danaco-cache`.
- **Kod wyjścia skryptu** to kod nieobsłużonego wyjątku (1) albo wartość z `exit`; `abort("…")`
  wypisuje komunikat na stderr i kończy kodem 1 — używaj go w skryptach narzędziowych.

## Pliki paczki

- `scripts/projekt-vat.sh` — zakłada w bieżącym katalogu `lib/vat.rb` i `test/test_vat.rb`;
  sięgnij po niego, gdy potrzebujesz małego projektu z testami do próby interpretera albo wzoru
  układu `lib/` + `test/`.

## Kiedy nie ruby

- zależności projektu i `Gemfile` — `bundle`; pojedynczy gem i budowa własnego — `gem`;
- zadania projektu (testy, budowa) zapisane w `Rakefile` — `rake`;
- interaktywne sprawdzanie wyrażeń — `irb`;
- styl i błędy kodu — `rubocop`; nawigacja i diagnostyka edytorowa — `ruby-lsp`;
- jednorazowe przetwarzanie danych bez wymogu „ma być w Ruby” — zwykle prościej `python3`, `jq`
  albo `awk`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ruby` · danaco-id-0854 · plik `SKILL.md`
