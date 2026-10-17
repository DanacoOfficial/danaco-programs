# deploy — rejestracja serwerów MCP na kontach

## Cel
`danaco-mcp-deploy` rejestruje serwery z `servers.tsv` w zakresie `user` kont Claude Code (`claude mcp add-json -s user`) i porównuje wpisy w `~/.claude.json` ze wzorcem (`--check`, kod 1 przy różnicach). Serwer MCP nie jest plikiem na serwerze, więc katalog nie ma `manifest.tsv`: dowiązań ani kopii nie wdraża.

Użycie: `sudo deploy/danaco-mcp-deploy --check`, `sudo deploy/danaco-mcp-deploy`; opcje `--server`, `--accounts`, `--account-config` (konto próbne bez roota): `deploy/danaco-mcp-deploy --help`. Dawnych (polskich) opcji program nie przyjmuje (kod 2).

## Kto korzysta
Konto `admin` przez `sudo`, kontrola dryfu konfiguracji `danaco-config-drift-check` (`--check` programów wdrożenia), `tests/test_deploy.sh`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | danaco-official | tak |
| `danaco-mcp-deploy` | rejestracja i kontrola wpisów MCP kont | danaco-official | tak |
| `danaco-mcp-deploy` | dowiązanie przejściowe do `danaco-mcp-deploy` (do zamknięcia zmiany nazw) | danaco-official | nie |

## Sprzątanie
Skrypt niczego nie tworzy poza wpisami w `~/.claude.json` kont.
