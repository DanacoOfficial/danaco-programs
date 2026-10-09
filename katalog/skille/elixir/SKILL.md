---
name: elixir
description: "Elixir 1.18 na Erlang/OTP 27: projekty mix (new, compile --warnings-as-errors, test z doctestami i pokryciem z progiem), formatowanie, Credo (analiza stylu i projektu, dodawana jako zależność z hex.pm), serwer języka expert, rebar3 dla Erlanga. Kluczowa pułapka skryptów: BEAM zjada stdin — zawsze < /dev/null. Sięgaj przy „uruchom/przetestuj projekt Elixir”, „dodaj Credo”, „pokrycie testami w Elixirze”, „skrypt .exs”, „projekt Erlang z rebar3”."
---

# Elixir, mix, Credo, expert, rebar3

## 1. Narzędzia i ich rola

| Zadanie | Polecenie |
|---|---|
| Uruchomienie wyrażenia lub skryptu | `elixir -e '…'`, `elixir skrypt.exs` |
| Projekt: zależności, kompilacja, testy, formatowanie | `mix` |
| Styl, złożoność, spójność kodu | `mix credo` (zależność projektu) |
| Serwer języka (LSP) dla edytora/agenta | `expert` |
| Projekty Erlang | `rebar3` |
| Interaktywnie (człowiek) | `iex -S mix` — nie w skryptach |

Wersje (02.10.2026): `Elixir 1.18.3 (compiled with Erlang/OTP 27)`, `Mix 1.18.3`, `expert`
(`/danaco-nexus/danaco-programs/bin/expert`), `rebar3 3.26`. `MIX_HOME=/danaco-nexus/danaco-cache/konta/<konto>/mix`,
`HEX_HOME=/danaco-nexus/danaco-cache/konta/<konto>/hex` (z profile.d; archiwum `hex-2.5.1` zainstalowane) — nic
nie trafia do `~`. Sieć bezpośrednia (hex.pm).

## 2. Pułapka numer jeden: BEAM czyta stdin

Maszyna wirtualna BEAM przy starcie czyta standardowe wejście. Sprawdzone 02.10.2026:

```bash
printf 'elixir -e "IO.puts(1)"\necho DALEJ\n' | bash               # wypisuje 1 — „DALEJ” znika
printf 'elixir -e "IO.puts(1)" < /dev/null\necho DALEJ\n' | bash   # 1, DALEJ
```

W każdym skrypcie, potoku, heredocu i w pętli `while read` dodawaj **`< /dev/null`** do `elixir`,
`mix`, `rebar3`, `expert`, chyba że świadomie przekazujesz dane przez stdin.

## 3. Przepis: projekt z testami, pokryciem i Credo (sprawdzone 02.10.2026)

```bash
mix new sklep < /dev/null && cd sklep
```

```elixir
# lib/sklep.ex
defmodule Sklep do
  @moduledoc "Ceny i rabaty."

  @doc "Cena po rabacie w groszach; rabat 0..100."
  @spec cena_z_rabatem(non_neg_integer(), 0..100) :: non_neg_integer()
  def cena_z_rabatem(cena, rabat) when rabat in 0..100, do: div(cena * (100 - rabat), 100)

  def kategoria(cena) when cena > 10_000, do: :droga
  def kategoria(cena) when cena > 1_000, do: :srednia
  def kategoria(_), do: :tania
end
```

```elixir
# test/sklep_test.exs
defmodule SklepTest do
  use ExUnit.Case, async: true
  doctest Sklep
  test "rabat 10%", do: assert(Sklep.cena_z_rabatem(1000, 10) == 900)
  test "rabat spoza zakresu" do
    assert_raise FunctionClauseError, fn -> Sklep.cena_z_rabatem(1000, 150) end
  end
end
```

```bash
mix test --cover < /dev/null              # 2 tests, 0 failures (0,7 s); pokrycie Sklep 33,33 %
mix format --check-formatted < /dev/null  # kod 0 = sformatowane
```

Pokrycie 33 % pokazało, że `kategoria/1` nie ma testu — testy przechodzą, ale nie sprawdzają
połowy modułu. Próg w `mix.exs`:

```elixir
def project do
  [ …, test_coverage: [summary: [threshold: 90]] ]
end
```

Przy pokryciu poniżej progu `mix test --cover` kończy się **kodem 3** (sprawdzone) — gotowa bramka CI.
Raport HTML w `cover/`.

### Credo

```elixir
# mix.exs, defp deps
{:credo, "~> 1.7", only: [:dev, :test], runtime: false}
```

```bash
mix deps.get < /dev/null          # 0,8 s (credo, bunt, file_system, jason z hex.pm)
mix credo --strict < /dev/null    # 4,9 s z kompilacją; kod ≠ 0 przy zgłoszeniach
mix credo explain lib/sklep.ex:11:15
```

Na wersji z zagnieżdżonymi `if` i literałem `10000` Credo `--strict` zgłosiło „[R] Numbers larger
than 9999 should be written with underscores: 10_000” (kod 4). Zagnieżdżonych `if` nie zgłosiło —
idiomatyczną poprawką są i tak klauzule funkcji ze strażnikami (`when`), jak wyżej — po niej Credo
`--strict`: „6 mods/funs, found no issues”, a `mix compile --warnings-as-errors` przechodzi.

## 4. Jakość kodu Elixir — na co patrzeć

- **Klauzule i dopasowanie wzorców zamiast zagnieżdżonych `if`/`cond`** — czytelniej i testowalnie
  (każda klauzula = przypadek testowy).
- **Strażniki (`when`) na granicach** — błędne dane kończą się `FunctionClauseError` w miejscu
  wywołania, nie błędnym wynikiem dalej.
- **`@spec` i `@doc` dla funkcji publicznych**; przykłady w `@doc` jako `iex>` stają się testami
  (`doctest`).
- **`{:ok, wynik}` / `{:error, powód}`** zamiast wyjątków w przewidywalnych błędach; `with` do
  łańcuchów takich wywołań.
- Kompilacja w CI: `mix compile --warnings-as-errors` (Elixir 1.18 zgłasza też część błędów typów).
- Procesy i OTP: stan w `GenServer`, nadzór (`Supervisor`) — testy procesów z `start_supervised!/1`.

## 5. Serwer języka i Erlang

- `expert` — serwer LSP (definicje, odwołania, diagnostyka) uruchamiany w katalogu projektu Mix
  przez klienta LSP; samodzielnie nic nie wypisze.
- `rebar3 new app nazwa`, `rebar3 compile`, `rebar3 eunit`, `rebar3 dialyzer` — projekty Erlang
  (Dialyzer w Elixirze wymaga zależności `dialyxir`, nie ma go globalnie).

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| reszta skryptu „znika” po `elixir`/`mix` | BEAM czyta stdin | `< /dev/null` |
| `mix credo` → „The task "credo" could not be found” | Credo nie jest w zależnościach projektu | `{:credo, …}` + `mix deps.get` |
| `mix test --cover` kod 3 | pokrycie poniżej `threshold` | testy dla brakujących funkcji |
| `FunctionClauseError` w testach | dane spoza strażnika | test na błąd (`assert_raise`) albo poprawka danych |
| zapis do `~/.mix` / `~/.hex` | sesja bez zmiennych profile.d | `. /etc/profile.d/51-danaco-cache.sh` |
| `iex` w skrypcie wisi | interaktywna powłoka | `elixir -e`, `mix run` |

## 7. Łączenie z innymi programami

- `lefthook` — `mix format --check-formatted` przed commitem; `automatyzacja-zadan-repo` — `just test`.
- `jscpd` — duplikaty kodu (obsługuje Elixir).

Licencje: Elixir — Apache-2.0; Erlang/OTP — Apache-2.0; Credo — MIT; rebar3 — Apache-2.0.
