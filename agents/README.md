# /danaco-nexus/danaco-programs/agents — narzędzia Danaco dla agentów AI

## Cel

Własne narzędzia Danaco wywoływane przez agentów AI oraz kod serwerów MCP Danaco (`danaco-mcp/`), które Danaco Code CLI uruchamia w sesji z `launch.json` przez wrappery `/danaco-nexus/danaco-services/danaco-code-cli/bin/<serwer>.py`. Programu Claude Code tu nie ma: Code CLI Nexusa leży w `/danaco-nexus/danaco-services/danaco-code-cli`, a Code CLI konta (sesje, konfiguracja) — w `/danaco-nexus/danaco-cache/accounts/<konto>/code-cli`.

## Kto korzysta

Agenci i konta serwera uruchamiające programy dziedziny po nazwie polecenia z `bin/`; katalogi programów są tylko do odczytu (`root:root`).

## Wykaz

| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | opis katalogu dziedziny | agent | tak |
| `danaco-mcp/` | Serwery MCP Danaco (stdio, JSON-RPC 2.0, biblioteka standardowa Pythona): programy, agenci w tle, pliki, powłoka, sieć, zadania i maszyny wirtualne; kod śledzony w gicie repozytorium, bez polecenia w `bin/` i bez wpisu w rejestrze. | Danaco Official (git) | tak |
| `narzedzia-danaco/` | `danaco-kosz-fuse`: System plików FUSE (Go) nad katalogiem danych: każde skasowanie w punkcie montowania (rm, unlink, find -delete, SFTP, program) przenosi plik do kosza. | instalator programu | tak |
| `skill-creator/` | Metoda Anthropic budowy skilli Claude ze skryptami: walidacja frontmattera (skill-creator waliduj), pakowanie paczki do pliku .skill, przypadki testowe evals.json. | instalator programu | tak |

## Sprzątanie

Katalog programu usuwa się razem z wpisem w rejestrze (`danaco-rejestr usun`) i dowiązaniem w `bin/`, przez `sudo /danaco-nexus/danaco-programs/bin/rm`. Katalog `danaco-mcp/` zmienia się wyłącznie przez git (`sudo git`), poza oknem kontroli zapisu 04:30–08:30 UTC. Pliki pobierania i próby nie zostają w katalogu dziedziny.
