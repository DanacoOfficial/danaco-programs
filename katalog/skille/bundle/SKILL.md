---
name: bundle
description: "Instaluje zależności projektu Ruby z Gemfile i zamraża wersje w Gemfile.lock (Bundler 2.6.9, Ruby 3.4.11), uruchamia polecenia w tych wersjach przez bundle exec, pracuje bez sieci z gemami lokalnymi (--local, vendor/cache, gemy z path:). Używaj zawsze, gdy pada „bundle install”, „Gemfile”, „Gemfile.lock”, „bundle exec”, „Could not find gem”, „konflikt wersji gemów”, „zależności projektu Rails, Jekyll albo fastlane”, „instalacja offline gemów”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/bundle); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0647
  program: bundle
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.6.9"
---

# bundle — Bundler 2.6.9

Bundler rozwiązuje zależności z `Gemfile`, zapisuje dokładne wersje w `Gemfile.lock` i przez
`bundle exec` uruchamia polecenia tylko z tymi wersjami. To jedyny powtarzalny sposób pracy
z projektem Ruby (Rails, Jekyll, fastlane): wynik nie zależy od tego, co akurat leży w gemach
konta.

## Gdzie Bundler szuka i instaluje gemy

| Ustawienie | Skutek na tym serwerze |
|---|---|
| bez `path` (domyślnie) | korzysta z `GEM_PATH`: gemy konta (`$XDG_DATA_HOME/gem/ruby/3.4.0`) i gemy dołączone do Rubiego (rake, minitest, csv…); nowe gemy instaluje do `GEM_HOME` konta |
| `bundle config set --local path vendor/bundle` | wszystko w `vendor/bundle` projektu; gemy konta i dołączone są **pomijane** |
| `BUNDLE_USER_HOME` | `/danaco-nexus/danaco-cache/konta/<konto>/bundle` (konfiguracja i pamięć użytkownika, poza `~`) |
| `.bundle/config` | ustawienia `--local` projektu (np. `BUNDLE_PATH`) |

## Przepisy

Projekt z gemami dołączonymi do Rubiego — `--local` rozwiązuje zależności bez sieci, a
`bundle exec` ładuje dokładnie wersje z `Gemfile.lock`:

```bash przepis
cat > Gemfile <<'RB'
source "https://rubygems.org"
gem "rake", "~> 13.2"
gem "minitest", "~> 5.25"
RB
bundle install --local
bundle list
bundle exec ruby -e 'require "minitest"; puts "minitest #{Minitest::VERSION}"'
grep -A2 '^PLATFORMS' Gemfile.lock
# oczekiwane: Bundle complete! 2 Gemfile dependencies
# oczekiwane: * minitest (5.25
# oczekiwane: minitest 5.25
# oczekiwane: x86_64-linux
```

Gem rozwijany obok aplikacji (`path:`) — Bundler czyta jego `.gemspec`, a lock dostaje sekcję
`PATH`. Tak podłączasz lokalną kopię biblioteki klienta bez publikacji:

```bash przepis
bash "$SKILL_DIR/scripts/gem-vat.sh"
printf 'source "https://rubygems.org"\ngem "vat", path: "vat"\n' > Gemfile
bundle install --local
bundle exec ruby -e 'require "vat"; puts Vat.brutto(100)'
head -4 Gemfile.lock
# oczekiwane: Bundle complete! 1 Gemfile dependency
# oczekiwane: 123.0
# oczekiwane: remote: vat
```

Instalacja do `vendor/bundle` bez sieci. Z ustawionym `path` Bundler nie widzi gemów konta,
więc samo `--local` zawodzi; plik `.gem` w `vendor/cache` (tu: zbudowany lokalnie, w praktyce
z `bundle cache` wykonanego z siecią) wystarcza do pełnej instalacji offline:

```bash przepis
bash "$SKILL_DIR/scripts/gem-vat.sh" >/dev/null
(cd vat && gem build vat.gemspec >/dev/null)
mkdir app && cd app
printf 'source "https://rubygems.org"\ngem "vat", "0.1.0"\n' > Gemfile
bundle config set --local path vendor/bundle
bundle install --local || echo "bez vendor/cache: kod $?"
mkdir -p vendor/cache && cp ../vat/vat-0.1.0.gem vendor/cache/
bundle install --local
bundle check && bundle exec ruby -e 'require "vat"; puts Vat.brutto(200, 8)'
# oczekiwane: Could not find gem 'vat (= 0.1.0)' in locally installed gems
# oczekiwane: bez vendor/cache: kod 7
# oczekiwane: Bundled gems are installed into `./vendor/bundle`
# oczekiwane: The Gemfile's dependencies are satisfied
# oczekiwane: 216.0
```

## Polecenia

| Polecenie | Do czego |
|---|---|
| `bundle install` | rozwiązuje i instaluje (sieć do rubygems.org, chyba że wszystko jest lokalnie) |
| `bundle install --local` | tylko gemy zainstalowane i `vendor/cache`, bez sieci |
| `bundle exec POLECENIE` | uruchamia `rake`, `rspec`, `rails`, `ruby` w wersjach z `Gemfile.lock` |
| `bundle cache` | kopiuje `.gem` zależności do `vendor/cache` — przygotowanie pracy offline |
| `bundle check`, `bundle list`, `bundle info NAZWA` | czy zależności są spełnione, co jest w paczce i gdzie |
| `bundle update NAZWA` | podnosi wersję jednego gemu w granicach `Gemfile` (sieć) |
| `bundle lock --add-platform aarch64-linux` | dopisuje platformę docelową, gdy wdrożenie idzie na inną architekturę |
| `bundle outdated` | które gemy mają nowsze wersje (sieć) |

## Pułapki

- **`path vendor/bundle` odcina gemy konta i dołączone.** Offline działa wtedy tylko z
  `vendor/cache`; bez `path` Bundler użyje gemów już obecnych w `GEM_PATH`.
- **Kody wyjścia**: brak gemu przy `--local` daje kod 7; `bundle exec` bez gemu w locku kończy
  się `Bundler::GemNotFound`. W skryptach sprawdzaj najpierw `bundle check`.
- **Bundler nie blokuje podatnych wersji** (inaczej niż Composer 2.9) — po `bundle install`
  sprawdź `Gemfile.lock` skanerem (`osv-scanner scan source --lockfile Gemfile.lock`, wymaga sieci).
- **`rake` w projekcie** wołaj przez `bundle exec rake`; bez `gem "rake"` w `Gemfile` Bundler
  odmówi uruchomienia pliku wykonywalnego.
- **Gemy z rozszerzeniami C** (`nokogiri`, `pg`) kompilują się przy instalacji; brak nagłówków
  systemowych zgłoś właścicielowi, nie instaluj pakietów apt.
- **Nie wskazuj `BUNDLE_PATH` ani `GEM_HOME` w `~`** — katalog domowy jest zamknięty do zapisu.

## Kiedy nie bundle

- pojedynczy gem poza projektem, budowa i metadane gemu — `gem`;
- uruchomienie skryptu bez zależności — `ruby`; zadania projektu — `rake` (przez `bundle exec`);
- zależności PHP — `composer`; Pythona — `uv`; Node — `npm`/`pnpm`.

## Pliki paczki

- `scripts/gem-vat.sh` — zakłada w bieżącym katalogu źródła gemu `vat` (gemspec i `lib/vat.rb`);
  sięgnij po niego, gdy potrzebujesz lokalnego gemu do próby `path:` albo `vendor/cache`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bundle` · danaco-id-0647 · plik `SKILL.md`
