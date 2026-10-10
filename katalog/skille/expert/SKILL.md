---
name: expert
description: "Oficjalny serwer języka Elixir (Expert 0.1.10, LSP po stdio albo TCP) dla projektów Mix: symbole modułu, przejście do definicji, odwołania, diagnostyka kompilacji (niezdefiniowane funkcje, ostrzeżenia), budowa silnika analizy w pamięci konta. Używaj, gdy pada „expert”, „serwer języka Elixir”, „LSP Elixir”, „gdzie jest zdefiniowana ta funkcja Elixira”, „diagnostyka projektu mix w edytorze”, „podłącz agenta albo edytor do kodu Elixir”, także przy budowie narzędzia rozmawiającego z serwerem LSP."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/expert); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0702
  program: expert
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.1.10"
---

# expert — serwer języka Elixir

Expert mówi protokołem LSP; sam z wiersza poleceń nic nie analizuje. Do pracy agenta służy
`scripts/lsp-sesja.py` — otwiera sesję w katalogu projektu Mix, wysyła żądania dla jednego pliku
i wypisuje wynik tekstem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `expert` → nakładka `bin/expert` → wydanie rozpakowane w `kod/expert/srodowisko` (erts 15.2.7) |
| wersja | Expert 0.1.10, projekt kompilowany systemowym Elixirem 1.18.3 |
| transport | `--stdio` (klient w procesie) albo `--port N` (TCP) |
| silnik analizy | budowany raz na konto przez `Mix.install` w `~/.cache/expert/0.1.10/…` (pamięć konta w `/danaco-nexus/danaco-cache`) |
| w projekcie | katalog `.expert/` z dziennikiem `expert.log`, indeksem i kompilacją — dopisz go do `.gitignore` |

Pierwsza sesja w projekcie kompiluje go i indeksuje: odpowiedzi na `definition` i diagnostykę dostajesz
po około 20–60 s. Klient, który pyta od razu po `initialize`, dostanie puste wyniki — stąd `--czekaj 30`
w przepisach.

## Przepisy

### Symbole, definicja i diagnostyka w projekcie Mix

```bash przepis
# limit: 600
mix new sklep < /dev/null > /dev/null && cd sklep
printf 'defmodule Sklep do\n  def brutto(netto), do: netto * 123 / 100\nend\n' > lib/sklep.ex
printf 'defmodule Uzycie do\n  def razem, do: Sklep.brutto(200) + nieznana()\nend\n' > lib/uzycie.ex
python3 "$SKILL_DIR/scripts/lsp-sesja.py" lib/uzycie.ex --symbole --definicja 2:24 --diagnostyka \
  --czekaj 30 --limit 300 -- expert --stdio < /dev/null
# oczekiwane: serwer: Expert 0.1.10
# oczekiwane: symbol:   def razem (rodzaj 12, wiersz 2)
# oczekiwane: definicja: sklep.ex:2:7
# oczekiwane: diagnostyka: 2: Elixir  undefined function nieznana/0
```

Pozycje `wiersz:kolumna` liczone od 1 (`2:24` to `brutto` w `Sklep.brutto(200)`). Diagnostyka pochodzi
z kompilacji projektu — ten sam błąd zgłosi `mix compile`.

### Odwołania do funkcji

```bash przepis
# limit: 600
mix new liczby < /dev/null > /dev/null && cd liczby
printf 'defmodule Liczby do\n  def suma(a, b), do: a + b\n  def dwa, do: suma(1, 1)\n  def cztery, do: suma(2, 2)\nend\n' > lib/liczby.ex
python3 "$SKILL_DIR/scripts/lsp-sesja.py" lib/liczby.ex --odwolania 2:7 --czekaj 30 --limit 300 \
  -- expert --stdio < /dev/null
# oczekiwane: odwołanie: liczby.ex:3:16
# oczekiwane: odwołanie: liczby.ex:4:19
```

### Silniki analizy w pamięci konta

```bash przepis
expert --version < /dev/null
expert engine ls < /dev/null | grep -c 'expert/0.1.10/'
# oczekiwane: 0.1.10
# oczekiwane: 2
```

`expert engine ls` pokazuje katalogi silnika zbudowane dla wersji Elixira i erts. Po zmianie wersji Elixira
albo przy błędach zależności silnika usuń je (`expert engine clean` pyta interaktywnie — w agencie usuń
wskazany katalog przez `rm -r`).

## Pułapki

- **Wynik zależy od czasu** — przed indeksowaniem `definition` zwraca pustą listę; czekaj albo ponów.
- **BEAM czyta stdin** — serwer uruchamiany z powłoki w skrypcie: `< /dev/null` dla procesu nadrzędnego,
  a dane LSP tylko przez potok klienta.
- **Bez `mix deps.get`** zależności projektu są „nieznanymi modułami” w diagnostyce.
- **Plik spoza projektu Mix** (pojedynczy `.exs`) — Expert nie ma czego kompilować; uruchamiaj w katalogu
  z `mix.exs`.
- **Pierwsze uruchomienie na nowym koncie** buduje silnik przez `Mix.install` (kilkadziesiąt sekund,
  może potrzebować Hex).

## Kiedy nie expert

- kompilacja, testy, formatowanie — `mix`; jednorazowy kod — `elixir`;
- szukanie tekstu w repozytorium — `rg`.

## Pliki paczki

- `scripts/lsp-sesja.py` — klient LSP po stdio: `PLIK [--symbole] [--definicja W:K] [--odwolania W:K]
  [--hover W:K] [--diagnostyka] [--czekaj S] [--limit S] -- POLECENIE`; uruchamiaj w katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expert` · danaco-id-0702 · plik `SKILL.md`
