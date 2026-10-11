---
skill: uvx
danaco-id: danaco-id-0906
program: uvx
plik: references/rodzina-uv-i-decyzje.md
temat: "uvx na tle uv run, uv tool install i katalogu programów; skrypty PEP 723; zmienne UV_*"
---

# Rodzina uv i decyzje

## Kiedy czytać ten plik

Czytaj, gdy nie wiesz, czy narzędzie uruchomić przez `uvx`, zainstalować trwale, czy zgłosić do
katalogu programów, gdy piszesz skrypt z zależnościami w nagłówku albo ustawiasz zmienne `UV_*`.

## Polecenia rodziny uv

| Polecenie | Do czego | Trwałość |
|---|---|---|
| `uvx narzedzie` (= `uv tool run`) | polecenie z pakietu PyPI raz | środowisko tymczasowe z pamięci podręcznej |
| `uv tool install narzedzie` | polecenie na stałe dla jednego konta | `UV_TOOL_DIR`, poza rejestrem programów |
| `uv tool list`, `uv tool uninstall` | przegląd i usunięcie trwałych narzędzi | — |
| `uv run skrypt.py` | skrypt albo projekt z własnymi zależnościami | zależy od projektu |
| `uv run --no-project --with pakiet python -c …` | Python z biblioteką na jedno polecenie | brak |
| `uv pip install --python venv/bin/python pakiet` | biblioteka w konkretnym venv | trwałe w tym venv |

## Kiedy zgłosić program do katalogu

1. Sprawdź katalog (narzędzie MCP `lista` dziedziny, `szukaj`) — często istnieje odpowiednik (`jq`,
   `yq`, `pandoc`, `pip-audit`).
2. Potrzeba jednorazowa: `uvx pakiet@wersja`.
3. To samo narzędzie potrzebne w kolejnych zadaniach: zgłoś dodanie do
   `/danaco-nexus/danaco-programs/<dziedzina>/<program>` z nakładką w `bin/` i wpisem w rejestrze.
   `uv tool install` działa tylko dla jednego konta i nie trafia do rejestru, więc nie zastępuje katalogu.

## Skrypt z zależnościami w nagłówku (PEP 723)

```python
# /// script
# requires-python = ">=3.12"
# dependencies = ["httpx>=0.27", "rich>=13"]
# ///
import httpx
from rich import print
print(httpx.__version__)
```

`uv run --no-progress raport.py` instaluje zależności do środowiska z pamięci podręcznej i uruchamia
skrypt; `uv add --script raport.py polars` dopisuje zależność, `uv lock --script raport.py` tworzy
`raport.py.lock` do zatwierdzenia razem ze skryptem. To lepszy format dla skryptów pomocniczych niż
`requirements.txt` obok pliku.

## Zmienne środowiskowe

| Zmienna | Znaczenie |
|---|---|
| `UV_CACHE_DIR` | pamięć podręczna, na serwerze `/danaco-nexus/danaco-cache/packages/uv` (wspólna) |
| `UV_TOOL_DIR` | narzędzia trwałe, na serwerze `/danaco-nexus/danaco-cache/packages/uv-tools` |
| `UV_PYTHON_INSTALL_DIR` | interpretery zarządzane, `kod/python/uv/wersje` (tylko do odczytu dla kont) |
| `UV_OFFLINE` | jak `--offline` dla każdego wywołania |
| `UV_NO_CACHE` | jak `--no-cache` — tylko do diagnozy uszkodzonej pamięci |
| `UV_PYTHON` | domyślna wersja interpretera |

Rozmiar pamięci bez `du`: `uv cache size --human`. Usunięcie wpisów jednego pakietu:
`uv cache clean pakiet` — całość czyści tylko właściciel.

## Porównanie z pip i pipx

`pip install` instaluje do bieżącego środowiska bez izolacji i wolniej rozwiązuje zależności;
`pipx run` daje izolację, ale nie ma go na serwerze. `uvx` łączy izolację, wybór wersji Pythona
(`--python`) i współdzieloną pamięć podręczną.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvx` · danaco-id-0906 · plik `references/rodzina-uv-i-decyzje.md`
