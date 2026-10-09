---
skill: mcp
danaco-id: danaco-id-0041
program: mcp
plik: references/polecenia-mcp.md
temat: "Polecenie mcp: version, dev, run, install; środowisko semgrep; konfiguracja klienta MCP; ograniczenia na serwerze"
---

# Polecenie mcp: dev, run, install, version

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy używasz samego polecenia `mcp` (nie biblioteki w kodzie): chcesz
uruchomić serwer FastMCP z pliku, dopisać go do konfiguracji aplikacji desktopowej z klientem
MCP, sprawdzić wersję albo zrozumieć, skąd polecenie pochodzi i co może je zepsuć.

## Spis treści

1. Skąd pochodzi polecenie
2. Podpolecenia
3. mcp run
4. mcp dev
5. mcp install i konfiguracja klienta
6. Co może zepsuć polecenie
7. Kiedy zamiast mcp użyć innego programu

## 1. Skąd pochodzi polecenie

Polecenie `mcp` to interfejs wiersza poleceń pakietu Python `mcp` w wersji 1.29.0. Przyszło na
serwer jako zależność środowiska `semgrep`
(`/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko`), a wymagany przez nie pakiet `typer` jest
zainstalowany. Plik polecenia: `/danaco-nexus/danaco-programs/bin/mcp`.

## 2. Podpolecenia

| Podpolecenie | Wywołanie | Zastosowanie |
|---|---|---|
| `version` | `mcp version` | sprawdzenie, że polecenie działa i jaka jest wersja pakietu |
| `run` | `mcp run serwer.py` | uruchomienie serwera FastMCP z pliku |
| `dev` | `mcp dev serwer.py` | tryb deweloperski z Inspectorem w przeglądarce |
| `install` | `mcp install serwer.py` | wpis serwera do konfiguracji aplikacji z klientem MCP |

Sprawdzenie działania w skrypcie: `mcp version >/dev/null 2>&1 && echo mcp-dziala`.

## 3. mcp run

`mcp run serwer.py` uruchamia serwer FastMCP z pliku i na serwerze jest właściwym wyborem
zamiast `mcp dev`. Serwer stdio czeka na klienta przez standardowe wejście, więc samo uruchomienie
w terminalu bez klienta nie zrobi nic widocznego. Do sprawdzenia serwera użyj klienta z
`$SKILL_DIR/scripts/test-mcp.py`, który sam startuje serwer i rozmawia z nim.

## 4. mcp dev

`mcp dev serwer.py` uruchamia Inspector przez `npx`, więc potrzebuje sieci i przeglądarki. Na
serwerze bez okna nie jest użyteczny. Używaj `mcp run` albo `test-mcp.py`. Tryb deweloperski
zostaw komputerowi z przeglądarką.

## 5. mcp install i konfiguracja klienta

`mcp install serwer.py` zapisuje wpis serwera do konfiguracji aplikacji desktopowej z klientem
MCP. Zapisuje w katalogu użytkownika, a katalog domowy konta na serwerze jest zamknięty do
zapisu, więc to polecenie nie jest przeznaczone do uruchamiania na danaco-nexus. Aplikacja
desktopowa działa na komputerze użytkownika, nie na serwerze.

Format wpisu w konfiguracji klienta jest prosty. Wzorzec jest w
`$SKILL_DIR/assets/konfiguracja-klienta.json`:

```json
{
  "mcpServers": {
    "kalkulator-vat": {
      "command": "/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python",
      "args": ["/sciezka/do/projektu/serwer-mcp.py"]
    }
  }
}
```

W polu `command` podaj pełną ścieżkę interpretera, który ma pakiet `mcp`, a w `args` pełną
ścieżkę pliku serwera. Ścieżkę `/sciezka/do/projektu/` zastąp rzeczywistą.

## 6. Co może zepsuć polecenie

- Aktualizacja albo przebudowa środowiska `semgrep` może zmienić lub usunąć polecenie `mcp`,
  bo nie jest samodzielnym programem, tylko zależnością tego środowiska.
- Interpreter środowiska `semgrep` jest współdzielony. Nie instaluj w nim pakietów; własne
  zależności serwera umieszczaj w osobnym środowisku projektu.
- Środowisko `wiedza`, z którego działa `tiny-agents`, nie ma pakietu `mcp`. Szczegóły w skillu `tiny-agents`.

## 7. Kiedy zamiast mcp użyć innego programu

| Potrzeba | Program |
|---|---|
| gotowe serwery MCP Danaco | katalog programów (serwery dziedzin `danaco-programy`) |
| własny serwer, od projektu do wdrożenia | skill `mcp-builder` |
| lekki agent korzystający z narzędzi MCP | `tiny-agents` |
| uruchamianie narzędzi Pythona w izolowanym środowisku | `uvx` |
| serwer HTTP z endpointami REST | `python-web` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mcp` · danaco-id-0041 · plik `references/polecenia-mcp.md`
