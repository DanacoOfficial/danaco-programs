# deploy — rejestracja serwerów MCP na kontach

## Cel
`danaco-mcp-wdroz` rejestruje serwery z `serwery.tsv` w zakresie `user` kont Claude Code (`claude mcp add-json -s user`) i porównuje wpisy w `~/.claude.json` ze wzorcem (`--sprawdz`, kod 1 przy różnicach). Serwer MCP nie jest plikiem na serwerze, więc katalog nie ma `manifest.tsv`: dowiązań ani kopii nie wdraża.

Użycie: `sudo deploy/danaco-mcp-wdroz --sprawdz`, `sudo deploy/danaco-mcp-wdroz`; opcje `--serwer`, `--konta`, `--konfiguracja-konta` (konto próbne bez roota): `deploy/danaco-mcp-wdroz --help`.

## Kto korzysta
Konto `admin` przez `sudo`, kontrola zgodności `danaco-config-zgodnosc` (`--sprawdz`), `tests/test_wdroz.sh`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | admin | tak |
| `danaco-mcp-wdroz` | rejestracja i kontrola wpisów MCP kont | admin | tak |

## Sprzątanie
Skrypt niczego nie tworzy poza wpisami w `~/.claude.json` kont.
