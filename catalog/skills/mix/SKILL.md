---
name: mix
description: "Narzędzie projektów Elixir (Mix 1.18.3, Erlang/OTP 27): mix new, compile z --warnings-as-errors, testy ExUnit z doctestami i pokryciem z progiem (kod 3), format --check-formatted, mix run, zależności z Hex (deps.get, hex.audit, hex.outdated), escript.build i release. Używaj zawsze, gdy pada „mix”, „mix test”, „projekt Elixir”, „mix.exs”, „ExUnit”, „pokrycie testami Elixir”, „mix format”, „zależności Hex”, „Credo”, „Phoenix”, „zbuduj narzędzie wiersza poleceń w Elixirze”, także w CI projektu Elixir."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/mix); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0786
  program: mix
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.18.3"
---

# mix — projekty Elixir

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mix` → nakładka `bin/mix` (Elixir 1.18.3 z `/usr/bin`, Erlang/OTP 27) |
| `MIX_HOME`, `HEX_HOME` | `/danaco-nexus/danaco-cache/accounts/<konto>/mix` i `…/hex`; archiwum Hex zainstalowane na koncie `danaco-official` |
| sieć | `deps.get`, `hex.*`, `archive.install` łączą się z hex.pm; kompilacja i testy działają offline |
| wynik budowy | `_build/<środowisko>` i `deps/` w katalogu projektu |

Każde wywołanie `mix` w automacie kończ `< /dev/null` — BEAM czyta stdin i zjada dalsze polecenia skryptu.

## Przepisy

### Testy z doctestem

```bash przepis
sh "$SKILL_DIR/scripts/projekt-sklep.sh" > /dev/null
cd sklep
mix test < /dev/null 2>&1 | tail -1
mix run -e 'IO.puts(Sklep.kategoria(5000))' < /dev/null 2>&1 | tail -1
# oczekiwane: 1 doctest, 1 test, 0 failures
# oczekiwane: srednia
```

Przykład `iex>` w `@doc` staje się testem dzięki `doctest Sklep`. `mix run -e` uruchamia kod z załadowanym
projektem — w agencie zamiast `iex -S mix`.

### Pokrycie z progiem jako kontrola w CI

```bash przepis
sh "$SKILL_DIR/scripts/projekt-sklep.sh" > /dev/null
cd sklep
mix test --cover < /dev/null > pokrycie.txt 2>&1 || echo "kod $?"
grep -E 'Total|Threshold' pokrycie.txt
# oczekiwane: kod 3
# oczekiwane: 25.00% | Total
# oczekiwane: Threshold:  90.00%
```

Testy przechodzą, ale `kategoria/1` nie ma testu — pokrycie 25% przy domyślnym progu 90% kończy się
kodem 3. Próg ustawiasz w `mix.exs`: `test_coverage: [summary: [threshold: 80]]`. Raport HTML: `cover/`.

### Formatowanie i ostrzeżenia jako błędy

```bash przepis
sh "$SKILL_DIR/scripts/projekt-sklep.sh" > /dev/null
cd sklep
mix format --check-formatted < /dev/null && echo "format: czysto"
echo 'defmodule Brudny do def f(a),do: 1 end' > lib/brudny.ex
mix format --check-formatted < /dev/null > f.txt 2>&1 || echo "format: kod $?"
mix compile --warnings-as-errors < /dev/null > k.txt 2>&1 || echo "kompilacja: kod $?"
grep -o 'variable "a" is unused' k.txt | head -1
# oczekiwane: format: czysto
# oczekiwane: format: kod 1
# oczekiwane: kompilacja: kod 1
# oczekiwane: variable "a" is unused
```

`mix format` bez flagi przepisuje pliki według `.formatter.exs`. W CI: `mix format --check-formatted`
i `mix compile --warnings-as-errors` (Elixir 1.18 zgłasza też część błędów typów jako ostrzeżenia).

### Samodzielne narzędzie wiersza poleceń (escript)

```bash przepis
sh "$SKILL_DIR/scripts/projekt-sklep.sh" > /dev/null
cd sklep
sed -i 's/      deps: deps()/      escript: [main_module: Sklep.CLI],\n      deps: deps()/' mix.exs
printf 'defmodule Sklep.CLI do\n  def main([c, r]), do: IO.puts(Sklep.cena_z_rabatem(String.to_integer(c), String.to_integer(r)))\nend\n' > lib/cli.ex
mix escript.build < /dev/null | tail -1
./sklep 2000 15 < /dev/null
# oczekiwane: Generated escript sklep
# oczekiwane: 1700
```

Escript (ok. 1,3 MB) wymaga na maszynie docelowej Erlanga; samodzielny pakiet z maszyną BEAM buduje
`MIX_ENV=prod mix release`.

## Zależności i Hex (wymaga sieci)

```elixir
# mix.exs
defp deps do
  [{:credo, "~> 1.7", only: [:dev, :test], runtime: false}]
end
```

```bash
mix deps.get < /dev/null            # pobiera z hex.pm do deps/, zapisuje mix.lock
# opcja-spoza-pomocy: --strict — opcja zadania credo (zależność projektu), nie samego mix
mix credo --strict < /dev/null      # styl i projekt; kod ≠ 0 przy zgłoszeniach
mix hex.audit < /dev/null           # wycofane wersje i ostrzeżenia bezpieczeństwa
mix hex.outdated < /dev/null        # nowsze wersje zależności
```

`mix credo` bez Credo w `deps` kończy się „The task "credo" could not be found”. Generator Phoenix:
`mix archive.install hex phx_new --force < /dev/null`, potem `mix phx.new aplikacja`.

## Pułapki

- **stdin** — bez `< /dev/null` dalsze polecenia skryptu znikają.
- **Konto bez Hex** — `deps.get` pyta o instalację Hex; w automacie najpierw `mix local.hex --force`.
- **Brak `MIX_HOME`** w sesji bez zmiennych środowiska konta — Mix próbuje pisać do zamkniętego `~/.mix`;
  użyj nakładki albo `. /etc/profile.d/51-danaco-cache.sh`.
- **`_build` i `deps`** zajmują setki MB — projekty trzymaj w katalogu projektu, nie w `~`.
- **Równoległość** — testy `async: true` i kompilacja używają wszystkich 32 schedulerów; na wspólnym
  serwerze `ELIXIR_ERL_OPTIONS="+S 4" mix test` i `nice -n 10`.

## Kiedy nie mix

- jednorazowe wyrażenie lub skrypt `.exs` bez projektu — `elixir`;
- definicje i diagnostyka w edytorze — `expert`;
- projekty erlangowe — `rebar3`.

## Pliki paczki

- `scripts/projekt-sklep.sh` — zakłada projekt Mix `sklep/` z doctestem, strażnikiem i funkcją bez testu;
  używaj do prób testów, pokrycia, formatowania i escriptu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mix` · danaco-id-0786 · plik `SKILL.md`
