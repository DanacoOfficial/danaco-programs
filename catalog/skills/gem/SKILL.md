---
name: gem
description: "Instaluje, buduje i sprawdza gemy Ruby (RubyGems 3.6.9 z Ruby 3.4.11): gem install do katalogu konta albo wskazanego --install-dir, gem build z pliku .gemspec, metadane i zawartość gemów, gem which i gem env. Używaj zawsze, gdy pada „zainstaluj gem”, „zbuduj gem”, „gdzie jest zainstalowany gem”, „LoadError: cannot load such file”, „opublikuj gem”, także przed dodaniem gemu do projektu klienta."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/gem); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0710
  program: gem
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.6.9"
---

# gem — RubyGems 3.6.9

Menedżer pakietów Rubiego dołączony do Ruby 3.4.11. Instaluje pojedyncze gemy z ich poleceniami,
buduje pliki `.gem` z `.gemspec`, pokazuje metadane (wersje, zależności) i miejsce instalacji.
Zależności **projektu** zapisane w `Gemfile` instaluje `bundle`, nie `gem`.

## Gdzie gem zapisuje

`gem env` na tym serwerze:

| Pozycja | Wartość |
|---|---|
| INSTALLATION DIRECTORY (`GEM_HOME`) | `/danaco-nexus/danaco-cache/accounts/<konto>/local/share/gem/ruby/3.4.0` |
| EXECUTABLE DIRECTORY | `…/gem/ruby/3.4.0/bin` (w `PATH` nakładki `ruby`/`gem`, nie zawsze w `PATH` powłoki) |
| GEM PATHS | `GEM_HOME` konta oraz gemy dołączone do Rubiego (tylko do odczytu) |
| SPEC CACHE | `GEM_SPEC_CACHE=/danaco-nexus/danaco-cache/accounts/<konto>/xdg/gem/specs` |

Nakładka ustawia `GEM_HOME` z `XDG_DATA_HOME`, więc nic nie trafia do zamkniętego `~`. Każde
konto ma własny zestaw gemów: to, co zainstalował admin, nie istnieje dla agenta. Do jednorazowej
próby albo izolacji instaluj do katalogu roboczego: `gem install --install-dir ./gemy …` i
uruchamiaj z `GEM_HOME=$PWD/gemy`.

## Przepisy

Budowa własnego gemu i instalacja z pliku bez sieci (`--local`) do katalogu roboczego, potem
użycie gemu z tego katalogu:

```bash przepis
bash "$SKILL_DIR/scripts/gem-vat.sh"
(cd vat && gem build vat.gemspec)
gem install --local --install-dir ./gemy --no-document vat/vat-0.1.0.gem
GEM_HOME=$PWD/gemy gem list --local vat
GEM_HOME=$PWD/gemy ruby -e 'require "vat"; puts Vat.brutto(100)'
# oczekiwane: Successfully built RubyGem
# oczekiwane: Successfully installed vat-0.1.0
# oczekiwane: vat (0.1.0)
# oczekiwane: 123.0
```

Metadane czytasz z pliku `.gem` i z gemu zainstalowanego (`gem spec NAZWA POLE`), a wskazany
plik biblioteki — przez `gem which`:

```bash przepis
bash "$SKILL_DIR/scripts/gem-vat.sh" >/dev/null
(cd vat && gem build vat.gemspec >/dev/null)
gem spec vat/vat-0.1.0.gem summary
gem spec minitest name
gem which csv
# oczekiwane: --- Liczenie kwot brutto
# oczekiwane: --- minitest
# oczekiwane: lib/csv.rb
```

Zawartość, odinstalowanie i zachowanie `--local` przy braku gemu — RubyGems nie sięga wtedy do
sieci, tylko zgłasza brak:

```bash przepis
bash "$SKILL_DIR/scripts/gem-vat.sh" >/dev/null
(cd vat && gem build vat.gemspec >/dev/null)
gem install --local --install-dir ./gemy --no-document vat/vat-0.1.0.gem >/dev/null
GEM_HOME=$PWD/gemy gem contents vat
GEM_HOME=$PWD/gemy gem uninstall vat -x
gem install --local --no-document nieistniejacy-gem-danaco || echo "kod $?"
# oczekiwane: gems/vat-0.1.0/lib/vat.rb
# oczekiwane: Successfully uninstalled vat-0.1.0
# oczekiwane: Could not find a valid gem 'nieistniejacy-gem-danaco'
# oczekiwane: kod 2
```

## Polecenia

| Polecenie | Do czego |
|---|---|
| `gem install NAZWA --no-document` | instalacja z rubygems.org do `GEM_HOME` konta (potrzebna sieć); `-v '~> 3.1'` wersja |
| `gem install --local plik.gem` | instalacja z pliku, bez sieci |
| `gem install --install-dir KATALOG` | instalacja do wskazanego katalogu zamiast `GEM_HOME` |
| `gem build NAZWA.gemspec` | buduje `NAZWA-WERSJA.gem` |
| `gem spec NAZWA [POLE]` | metadane: `version`, `dependencies`, `required_ruby_version` |
| `gem list [WZORZEC]`, `gem contents NAZWA`, `gem which BIBLIOTEKA` | co jest zainstalowane i skąd ładuje się `require` |
| `gem uninstall NAZWA -x` | usuwa gem razem z plikami wykonywalnymi, bez pytania |
| `gem env` | katalogi i źródła RubyGems |
| `gem push plik.gem` | publikacja na rubygems.org (konto i klucz API — tylko na polecenie właściciela) |

## Pułapki

- **Polecenia gemów spoza nakładki** (np. `rails` po `gem install rails`) leżą w
  `$GEM_HOME/bin`; jeśli nie ma ich w `PATH` powłoki, uruchamiaj `ruby -S rails`.
- **`gem install` w projekcie z `Gemfile`** miesza wersje między projektami — tam używaj
  `bundle install`, a gem dopisz do `Gemfile`.
- **Kod wyjścia 2** oznacza błąd polecenia (np. brak gemu); bez `--no-document` instalacja traci
  czas na generowanie dokumentacji RDoc.
- **Gemy z rozszerzeniami C** kompilują się przy instalacji i wymagają nagłówków systemowych;
  brak pakietu `-dev` zgłoś właścicielowi, nie instaluj go samodzielnie.
- **Nie ustawiaj `GEM_HOME` w `~`** — katalog domowy jest zamknięty do zapisu; izolowane
  instalacje rób w `$TMPDIR` albo w katalogu projektu.

## Kiedy nie gem

- zależności projektu i `Gemfile.lock` — `bundle`;
- uruchomienie skryptu albo testów — `ruby`; zadania z `Rakefile` (w tym `rake build` gemu) — `rake`;
- pakiety PHP — `composer`; pakiety Pythona — `uv`.

## Pliki paczki

- `scripts/gem-vat.sh` — zakłada w bieżącym katalogu źródła gemu `vat` (gemspec
  i `lib/vat.rb`); sięgnij po niego do próby budowy i instalacji gemu bez sieci.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gem` · danaco-id-0710 · plik `SKILL.md`
