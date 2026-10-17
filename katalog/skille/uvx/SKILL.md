---
name: uvx
description: "Uruchamia polecenie z pakietu Pythona z PyPI w tymczasowym, izolowanym środowisku bez instalowania go w projekcie ani globalnie (uvx = uv tool run, uv 0.12.13): przypięta wersja pakiet@wersja, --from gdy polecenie ma inną nazwę niż pakiet, --with i --with-requirements dla dodatków, --python 3.10, 3.12 albo 3.13, --offline z samej pamięci /danaco-nexus/danaco-cache/packages/uv, --isolated z pominięciem narzędzi zainstalowanych trwale. Używaj zawsze, gdy trzeba jednorazowo uruchomić narzędzie CLI napisane w Pythonie, którego nie ma w katalogu programów (pip-audit, csvkit, sqlite-utils), sprawdzić inną wersję narzędzia albo Pythona, a także przy błędzie „Failed to spawn” albo „requirements are unsatisfiable”, nawet gdy użytkownik nie wymienia uvx. Projekty i skrypty z zależnościami prowadzi uv, narzędzia npm uruchamia npx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0906
  program: uvx
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.12.13"
---

# uvx

`uvx` tworzy środowisko tymczasowe z pakietem z PyPI (z pamięci podręcznej w milisekundach),
uruchamia jego polecenie i nie zostawia śladu poza wspólną pamięcią `uv`. Służy do narzędzi
jednorazowych — narzędzie potrzebne stale trafia do katalogu programów z nakładką i wpisem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/uvx` → `kod/python/uv/uvx`, uvx 0.12.13 |
| pamięć pakietów | `UV_CACHE_DIR=/danaco-nexus/danaco-cache/packages/uv` — wspólna dla kont i usług, kilkanaście GB |
| narzędzia trwałe | `UV_TOOL_DIR=/danaco-nexus/danaco-cache/packages/uv-tools` (`uv tool install`) |
| interpretery | 3.13.15, 3.12.14, 3.10.21 w `kod/python/uv/wersje` i systemowy 3.14.4; innych z kont nie doinstalujesz (`Permission denied … uv/wersje/.tmp…`) |
| sieć | PyPI dostępne; `--offline` czyta tylko pamięć podręczną |

## Kiedy uvx, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| jednorazowe narzędzie CLI z PyPI | `uvx --no-progress pakiet@wersja` |
| narzędzie jest w katalogu programów (ruff, mypy, pip-audit w rejestrze) | samo polecenie — wersja przetestowana |
| skrypt z zależnościami w nagłówku (PEP 723), projekt z `pyproject.toml` | `uv run`, `uv add --script` |
| Python z dodatkową biblioteką na jedno polecenie | `uv run --no-project --with pakiet python -c …` |
| biblioteka do importu w kodzie | `uv add` w projekcie albo venv (`uv pip install`) |
| narzędzie z rejestru npm | `npx`, `bunx` |

## Zasady pracy

1. Przypinaj wersję (`pakiet@1.2.3` albo `pakiet==1.2.3`): bez niej wynik kontroli zmienia się sam.
2. W skryptach `--no-progress` — pasek postępu nie miesza się z wyjściem. Komunikaty uvx idą na
   stderr, kod wyjścia narzędzia przechodzi bez zmian.
3. `uvx` wykonuje kod pakietu z prawami konta: nieznany, niszowy pakiet przejrzyj przed uruchomieniem.
4. W zadaniach bez sieci zacznij od `--offline` — brak pakietu kończy się od razu zamiast czekania.
5. Gdy narzędzie o tej nazwie zostało kiedyś zainstalowane trwale (`uv tool install`), `uvx` używa
   tamtego środowiska. `--isolated` zawsze buduje czyste środowisko.
6. Nie czyść wspólnej pamięci (`uv cache clean` bez argumentu) — wszystkie konta pobierałyby pakiety
   od nowa. Duże pakiety ML pobierane przez `uvx` zgłoś przed pobraniem; zwykle istnieje gotowe
   środowisko w katalogu programów.

## Przepisy

### Narzędzie w przypiętej wersji, czyste środowisko

```bash przepis
uvx --version
uvx --no-progress --isolated cowsay@6.1 -t muu
uvx --no-progress --isolated sqlite-utils@4.2.1 --version
# oczekiwane: uvx 0.12.13
# oczekiwane: | muu |
# oczekiwane: sqlite-utils, version 4.2.1
```

### Polecenie o innej nazwie niż pakiet i dodatkowa biblioteka

```bash przepis
uvx --no-progress --isolated --from 'cowsay==6.1' --with rich python -c 'import cowsay, rich; print("cowsay i rich w jednym środowisku")'
printf 'rich\n' > wymagania.txt
uvx --no-progress --isolated --from 'cowsay==6.1' --with-requirements wymagania.txt python -c 'import rich; print("z pliku")'
# oczekiwane: cowsay i rich w jednym środowisku
# oczekiwane: z pliku
```

`--from` mówi, skąd wziąć pakiet, a pierwsze słowo po opcjach — co uruchomić; tu interpreter
środowiska tymczasowego, żeby sprawdzić, co w nim jest.

### Inna wersja Pythona

```bash przepis
uvx --no-progress --isolated --python 3.10 --from 'cowsay==6.1' python -V
uvx --no-progress --isolated --python 3.12 --from 'cowsay==6.1' python -c 'import sys; print(sys.version_info[:2])'
# oczekiwane: Python 3.10.21
# oczekiwane: (3, 12)
```

### Praca bez sieci

```bash przepis
uvx --no-progress --offline pakiet-ktorego-nie-ma-xyz > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'network was disabled' wynik.txt
# oczekiwane: kod=1
# oczekiwane: network was disabled
```

Odmowa przychodzi w milisekundach. Pakiet już obecny w pamięci podręcznej działa z `--offline`
identycznie jak z siecią. `UV_OFFLINE=1` wymusza to dla całej sesji.

## Wymaga sieci

```bash przepis-bez-uruchomienia
# opcja-spoza-pomocy: --progress-spinner — opcja programu pip-audit (pip-audit --help)
# powód: pobiera bazę podatności OSV i pakiety spoza pamięci podręcznej
printf 'requests==2.19.0\n' > req.txt
uvx --no-progress pip-audit -r req.txt --progress-spinner off -f json > audyt.json
uvx --no-progress --from csvkit csvstat -d ';' -c kwota dane.csv
```

`pip-audit` kończy się kodem różnym od 0 przy znalezionych podatnościach — gotowa kontrola w CI. Liczby
z narzędzi Pythona przy polskim `LANG` mają przecinek dziesiętny; do dalszego przetwarzania ustaw
`LC_ALL=C.UTF-8`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failed to spawn: … No such file or directory` | trwale zainstalowane narzędzie o tej nazwie ma nieaktualną ścieżkę interpretera (np. sprzed przeniesienia serwera) | `--isolated`; zgłoś naprawę `UV_TOOL_DIR` |
| `requirements are unsatisfiable` z `--offline` | pakietu nie ma w pamięci podręcznej | uruchom z siecią albo użyj programu z katalogu |
| `Permission denied … uv/wersje/.tmp…` | prośba o wersję Pythona spoza zainstalowanych | wybierz 3.10, 3.12, 3.13 albo 3.14 |
| inna wersja narzędzia niż wczoraj | brak przypięcia | `pakiet@wersja` |
| `uvx skrypt.py` nie działa | uvx uruchamia polecenia pakietów, nie pliki | `uv run skrypt.py` |
| narzędzie nie widzi biblioteki projektu | środowisko tymczasowe jest izolowane | `--with` albo `uv run` w projekcie |

## Pliki paczki

- `references/rodzina-uv-i-decyzje.md` — czytaj, gdy wahasz się między `uvx`, `uv tool install`,
  `uv run` i dodaniem programu do katalogu, potrzebujesz skryptu z nagłówkiem PEP 723 albo zmiennych
  środowiskowych `UV_*`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvx` · danaco-id-0906 · plik `SKILL.md`
