---
name: elixir
description: "Interpreter Elixir 1.18.3 na Erlang/OTP 27 (BEAM z JIT): wyrażenia elixir -e, skrypty .exs z argumentami, kody wyjścia System.halt, kompilacja plików .ex (elixirc), interaktywna konsola iex. Używaj zawsze, gdy pada „uruchom kod Elixir”, „skrypt .exs”, „elixir -e”, „iex”, „sprawdź, co zwraca funkcja Elixira”, „BEAM”, „Erlang/OTP”, także gdy skrypt powłoki z elixirem gubi dalsze polecenia (BEAM zjada stdin). Projekty, zależności i testy prowadzi mix, nawigację po kodzie expert."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/elixir); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0699
  program: elixir
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.18.3"
---

# elixir — interpreter Elixira

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `elixir` → nakładka `bin/elixir` → `/usr/bin/elixir` (pakiet systemowy) |
| wersja | Elixir 1.18.3 (compiled with Erlang/OTP 27), erts 15.2.7.4, JIT, 32 schedulery |
| zmienne | nakładka ustawia `MIX_HOME`, `HEX_HOME` w `/danaco-nexus/danaco-cache/konta/<konto>` i `LC_ALL=C.UTF-8`, gdy brak UTF-8 |
| alias | `iex` — konsola interaktywna (ta sama instalacja) |

## Pułapka numer jeden: BEAM czyta stdin

Maszyna BEAM przy starcie czyta standardowe wejście. W skrypcie powłoki, potoku albo pętli `while read`
`elixir` bez przekierowania zjada dalsze polecenia — znikają bez błędu. Do każdego `elixir`, `mix`,
`iex` i `expert` w automacie dopisuj `< /dev/null`, chyba że świadomie przekazujesz dane przez stdin.

## Przepisy

### stdin: skrypt traci polecenia bez przekierowania

```bash przepis
printf 'elixir -e "IO.puts(1)"\necho DALEJ-1\n' | bash
printf 'elixir -e "IO.puts(2)" < /dev/null\necho DALEJ-2\n' | bash
# oczekiwane: DALEJ-2
```

Pierwszy potok wypisuje tylko `1` — `echo DALEJ-1` został przeczytany przez BEAM. Drugi wypisuje `2`
i `DALEJ-2`.

### Wyrażenia i skrypt .exs z argumentami

```bash przepis
elixir -e 'IO.puts(Enum.sum(1..10)); IO.inspect(String.upcase("łódź"))' < /dev/null
cat > raport.exs <<'EXS'
[plik | _] = System.argv()
wiersze = plik |> File.stream!() |> Stream.drop(1) |> Stream.map(&String.trim/1)
suma = wiersze |> Stream.map(&(&1 |> String.split(",") |> List.last() |> String.to_integer())) |> Enum.sum()
IO.puts("suma groszy: #{suma}")
EXS
printf 'pozycja,grosze\nA,1250\nB,99\n' > dane.csv
elixir raport.exs dane.csv < /dev/null
# oczekiwane: 55
# oczekiwane: "ŁÓDŹ"
# oczekiwane: suma groszy: 1349
```

`String.upcase/1` obsługuje Unicode (inaczej niż `ascii_upcase` w wielu narzędziach). Skrypty `.exs`
nie zapisują plików `.beam` — kompilują się w pamięci przy każdym uruchomieniu.

### Kody wyjścia

```bash przepis
elixir -e 'raise ArgumentError, "zła kwota"' < /dev/null 2> blad.txt || echo "wyjątek: kod $?"
grep -o 'ArgumentError' blad.txt | head -1
elixir -e 'System.halt(3)' < /dev/null || echo "halt: kod $?"
# oczekiwane: wyjątek: kod 1
# oczekiwane: ArgumentError
# oczekiwane: halt: kod 3
```

Nieobsłużony wyjątek daje kod 1, `System.halt(n)` — dowolny kod; w skryptach narzędziowych zgłaszaj
błąd przez `System.halt(1)` po wypisaniu komunikatu na stderr (`IO.puts(:stderr, …)`).

### Konsola iex bez terminala

```bash przepis
printf 'x = Enum.map(1..3, &(&1 * 2))\nEnum.sum(x)\n' | iex --dot-iex /dev/null 2>&1 | grep -E '^iex'
# oczekiwane: iex(1)> [2, 4, 6]
# oczekiwane: iex(2)> 12
```

`iex` jest dla człowieka; w agencie wyrażenia licz przez `elixir -e`. Z kodem projektu Mix:
`iex -S mix` (w katalogu projektu), a w automacie `mix run -e '…' < /dev/null`.

## Opcje warte zapamiętania

| Opcja | Kiedy |
|---|---|
| `-e KOD` | wyrażenie bez pliku |
| `-r PLIK`, `-pa KATALOG` | wczytanie pliku przed kodem, dopisanie ścieżki z `.beam` |
| `--erl "+S 4"` | ograniczenie schedulerów BEAM (domyślnie 32 na tym serwerze) |
| `--no-halt` | proces nie kończy się po skrypcie (serwery, procesy w tle) |
| `--sname NAZWA`, `--cookie` | węzeł rozproszony — tylko świadomie, otwiera port EPMD |

## Pułapki

- **stdin** — zawsze `< /dev/null` w automatach (przepis 1).
- **32 schedulery** — obliczenia równoległe zajmą wszystkie rdzenie; na wspólnym serwerze
  `elixir --erl "+S 4" …` i `nice -n 10`.
- **Plik `~/.erlang.cookie`** istnieje i jest tylko do odczytu — nie uruchamiaj węzłów rozproszonych
  bez potrzeby.
- **Kodowanie** — bez UTF-8 w locale Elixir ostrzega i źle wypisuje polskie znaki; nakładka ustawia
  `C.UTF-8`, ale wywołanie `/usr/bin/elixir` wprost tego nie robi.

## Kiedy nie elixir

- projekt z `mix.exs`: kompilacja, zależności Hex, testy ExUnit, formatowanie — `mix`;
- definicje, odwołania i diagnostyka w edytorze — `expert`;
- projekty czysto erlangowe — `rebar3`;
- jednorazowe przetwarzanie danych bez wymogu Elixira — `python3`, `jq`, `awk`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `elixir` · danaco-id-0699 · plik `SKILL.md`
