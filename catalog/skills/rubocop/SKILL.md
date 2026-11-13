---
name: rubocop
description: "Linter i formater kodu Ruby (RuboCop 1.91.0, Ruby 3.4.11): styl według Ruby Style Guide, błędy logiczne (Lint), zagrożenia (Security/Eval), złożoność (Metrics), autokorekta bezpieczna -a i niebezpieczna -A, raport JSON i kontrola w CI przez kod wyjścia, zamrożenie długu w .rubocop_todo.yml. Używaj zawsze, gdy pada „rubocop”, „sprawdź styl Ruby”, „popraw formatowanie .rb”, „lint Ruby przed commitem”, „autokorekta Ruby”, „.rubocop.yml”, „wprowadź rubocop do starego projektu”, także przy kodzie Rails wygenerowanym przez scaffold."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/rubocop); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0853
  program: rubocop
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.91.0"
---

# rubocop — styl i błędy kodu Ruby

RuboCop sprawdza pliki `.rb` regułami („copami”) w kategoriach `Style`, `Layout`, `Lint`, `Security`,
`Metrics`, `Naming`, `Gemspec` i większość naruszeń poprawia sam. Działa offline i deterministycznie,
więc nadaje się do kontroli pre-commit i CI.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rubocop` → nakładka `bin/rubocop` → gemy w `/danaco-nexus/danaco-programs/code/rubocop/srodowisko` |
| wersja | RuboCop 1.91.0 (parser Prism 1.9), Ruby 3.4.11 |
| wtyczki | brak `rubocop-rails`, `rubocop-rspec`, `rubocop-performance` — w projekcie z nimi wołaj `bundle exec rubocop` |
| pamięć podręczna | `~/.cache` → `/danaco-nexus/danaco-cache/accounts/<konto>/xdg/<uid>/rubocop_cache`; inne miejsce: `--cache-root` |
| kody wyjścia | 0 brak naruszeń, 1 są naruszenia, 2 błąd (np. brak pliku, zła konfiguracja) |

Wersja jest stała, ustalona instalacją serwera. Projekt z RuboCopem w `Gemfile.lock` uruchamiaj przez
`bundle exec rubocop` — zestaw reguł i ich domyślne ustawienia zmieniają się między wersjami.

## Przepisy

### Skala problemu: naruszenia według reguły, bezpieczne i niebezpieczne

```bash przepis
sh "$SKILL_DIR/scripts/raport-rb.sh" > /dev/null
rubocop --format offenses raport.rb || echo "kod $?"
# oczekiwane: Style/StringLiterals [Safe Correctable]
# oczekiwane: Style/FrozenStringLiteralComment [Unsafe Correctable]
# oczekiwane: kod 1
```

Format `offenses` grupuje naruszenia według reguły i mówi, które poprawki są bezpieczne. Kod 1 przy
naruszeniach zatrzymuje CI.

### Autokorekta `-a` kontra `-A`

```bash przepis
sh "$SKILL_DIR/scripts/raport-rb.sh" > /dev/null
cp raport.rb b.rb && cp raport.rb c.rb
rubocop -a b.rb > a.txt || true
tail -1 a.txt; ruby b.rb
rubocop -A c.rb > /dev/null || true
ruby c.rb > c.txt 2>&1 || echo "ruby c.rb: kod $?"
grep -o 'FrozenError' c.txt
head -1 c.rb
# oczekiwane: 1 more offense can be corrected with `rubocop -A`
# oczekiwane: Raport: maj
# oczekiwane: FrozenError
# oczekiwane: # frozen_string_literal: true
```

`-a` stosuje tylko poprawki bezpieczne i program działa dalej. `-A` dopisał
`# frozen_string_literal: true`, przez co `s << tytul` na literale kończy się `FrozenError`. W automacie
używaj wyłącznie `-a`; `-A` tylko z przeglądem diffu i pełnymi testami, najlepiej regułą po regule
(`rubocop -A --only Style/FrozenStringLiteralComment`).

### Realne błędy i zagrożenia, raport JSON

```bash przepis
printf 'AllCops:\n  NewCops: enable\n' > .rubocop.yml
echo 'eval(params[:kod])' > kontroler.rb
rubocop --only Security,Lint kontroler.rb > s.txt || true
grep Security s.txt
(rubocop --format json kontroler.rb || true) | ruby -rjson -e 'p JSON.parse($stdin.read)["summary"]["offense_count"]'
# oczekiwane: Security/Eval: The use of eval is a serious security risk.
# oczekiwane: 2
```

`--only Security,Lint` daje wąską kontrolę „czy kod ma błędy”, bez uwag czysto stylistycznych.
`--format json` służy do liczenia naruszeń w skryptach.

### Wprowadzenie RuboCopa do istniejącego projektu

```bash przepis
sh "$SKILL_DIR/scripts/raport-rb.sh" > /dev/null
mkdir lib && cp raport.rb lib/stary.rb
rubocop --auto-gen-config --exclude-limit 50 2>&1 | tail -1
head -1 .rubocop.yml
rubocop > /dev/null && echo "kontrola przechodzi"
# oczekiwane: Created .rubocop_todo.yml.
# oczekiwane: inherit_from: .rubocop_todo.yml
# oczekiwane: kontrola przechodzi
```

`--auto-gen-config` zapisuje obecne naruszenia do `.rubocop_todo.yml` jako wyłączenia, więc CI zatrzymuje
już tylko nowe. Dług spłacaj potem regułą po regule, usuwając kolejne wpisy z `.rubocop_todo.yml`.

### Kod z stdin (edytor, potok)

```bash przepis
printf 'AllCops:\n  NewCops: enable\n' > .rubocop.yml
echo 'puts "a"' | (rubocop --stdin wycinek.rb -a 2>/dev/null || true) | tail -1
# oczekiwane: puts 'a'
```

Z `--stdin PLIK -a` RuboCop wypisuje poprawiony kod po linii `====================`.

## Opcje warte zapamiętania

| Opcja | Kiedy |
|---|---|
| `-a` / `-A` | autokorekta bezpieczna / także niebezpieczna |
| `--only REGUŁY`, `--except REGUŁY`, `-l` | zawężenie reguł; `-l` tylko kategoria Lint |
| `--format offenses\|json\|simple\|github` | podsumowanie, przetwarzanie, CI |
| `--fail-level SEVERITY` | od jakiej wagi kod 1 (np. `warning` pomija konwencje) |
| `--show-cops REGUŁA` | opis i konfiguracja reguły, znacznik „Supports --autocorrect” |
| `--auto-gen-config --exclude-limit N` | zamrożenie istniejących naruszeń |
| `-P` / `--no-parallel`, `--cache false` | równoległość, wyłączenie pamięci podręcznej |

## Pułapki

- **Lista „cops were added … not configured”** na stderr przy każdym uruchomieniu bez konfiguracji —
  dodaj do `.rubocop.yml` `AllCops: NewCops: enable` (albo `disable`).
- **`-A` zmienia zachowanie** (przepis 2) — nigdy w automacie na cudzym kodzie.
- **Równoległość domyślnie włączona** — na dużym projekcie RuboCop zajmie wszystkie 32 rdzenie; na
  wspólnym serwerze ustaw `PARALLEL_PROCESSOR_COUNT=4` albo `--no-parallel`.
- **Brak wtyczek Rails i RSpec** w instalacji serwera — `require: rubocop-rails` w `.rubocop.yml` bez
  `bundle exec` skończy się błędem konfiguracji (kod 2).
- **`TargetRubyVersion`** — bez niego RuboCop zgaduje wersję z `.ruby-version` albo gemspec; ustaw jawnie,
  inaczej reguły składni mogą zgłaszać fałszywe naruszenia.

## Kiedy nie rubocop

- nawigacja po kodzie, definicje i diagnostyka w edytorze — `ruby-lsp` (używa RuboCopa pod spodem);
- uruchamianie kodu i testów — `ruby`, `rake`, `bundle exec`;
- kontrola samej składni bez stylu — `ruby -c`;
- JavaScript w projekcie Rails — `eslint`; podatne gemy w `Gemfile.lock` — `osv-scanner`.

## Pliki paczki

- `scripts/raport-rb.sh` — zakłada `raport.rb` z naruszeniami (w tym przypadek, w którym `-A` psuje
  program) i `.rubocop.yml` z `NewCops: enable`; sięgnij po niego do prób autokorekty.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rubocop` · danaco-id-0853 · plik `SKILL.md`
