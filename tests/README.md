# tests — testy serwera MCP programów

## Cel
Testy serwera `danaco-programs.py` (JSON-RPC po stdio, na tymczasowym katalogu programów w obu układach nazw: obecnym i dawnym) oraz skryptu `deploy/danaco-mcp-deploy` (konto próbne).

## Kto korzysta
Administrator przed wdrożeniem obszaru `danaco-mcp-programs-config`: `python3 tests/test_server.py` i `tests/test_deploy.sh`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | admin | tak |
| `test_server.py` | narzędzia, parametry, przydział, maszyny i `run` w nowym i dawnym układzie nazw | admin | tak |
| `test_deploy.sh` | rejestracja i kontrola wpisów MCP na koncie próbnym | admin | tak |

## Sprzątanie
Testy działają w katalogu tymczasowym i same go usuwają.
