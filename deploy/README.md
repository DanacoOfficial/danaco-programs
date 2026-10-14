# deploy — rejestracja serwerów MCP na kontach

## Cel
`danaco-mcp-deploy` rejestruje serwery z `servers.tsv` w zakresie `user` kont Claude Code (`claude mcp add-json -s user`) i porównuje wpisy w `~/.claude.json` ze wzorcem (`--check`, kod 1 przy różnicach). Serwer MCP nie jest plikiem na serwerze, więc katalog nie ma `manifest.tsv`: dowiązań ani kopii nie wdraża.

Użycie: `sudo deploy/danaco-mcp-deploy --check`, `sudo deploy/danaco-mcp-deploy`; opcje `--server`, `--accounts`, `--account-config` (konto próbne bez roota): `deploy/danaco-mcp-deploy --help`. Dawna nazwa skryptu `danaco-mcp-deploy` (dowiązanie do tego samego pliku) i dawne opcje `--sprawdz`, `--serwer`, `--konta`, `--konfiguracja-konta` działają do zamknięcia zmiany nazw.

## Kto korzysta
Konto `admin` przez `sudo`, kontrola dryfu konfiguracji `danaco-config-zgodnosc` (`--check`; dawniej `--sprawdz`), `tests/test_deploy.sh`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | admin | tak |
| `danaco-mcp-deploy` | rejestracja i kontrola wpisów MCP kont | admin | tak |
| `danaco-mcp-deploy` | dowiązanie przejściowe do `danaco-mcp-deploy` (do zamknięcia zmiany nazw) | admin | nie |

## Sprzątanie
Skrypt niczego nie tworzy poza wpisami w `~/.claude.json` kont.
