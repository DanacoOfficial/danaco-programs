# danaco-mcp-programs-config — serwer MCP programów i maszyn danaco-programs

## Cel
Serwer MCP (stdio) `danaco-programs` dostarcza modelom programy serwera wyłącznie jako narzędzia: `categories`, `list`, `search`, `describe`, `run`, `vms`, `vm`; opis kategorii trafia do instrukcji serwera od startu sesji. Na danaco-nexus czyta katalog `/danaco-nexus/danaco-programs/katalog` i liczy lokalnie, na pozostałych serwerach kopiuje katalog z nexusa i `run` wykonuje zadanie na nexusie przez `ssh danaco-nexus` (`/danaco-nexus/danaco-cloud/to-owner/<konto>/<serwer>/<zadanie>`, podkatalogi `input` i `output`, w poleceniu `$INPUT_DIR` i `$OUTPUT_DIR`). Katalog powstał w etapie 2b planu Code CLI z katalogu `mcp/` dawnego repozytorium `danaco-claude-code-config` (dziś jego treść jest w repozytorium `danaco-config`).

### Nazwy narzędzi i parametrów
| Narzędzie | Dawna nazwa | Parametry (dawne nazwy) |
|---|---|---|
| `search` | `szukaj` | `query` (`zapytanie`), `category` (`dzial`), `limit` |
| `describe` | `opis` | `name` (`nazwa`), `full` (`pelny`) |
| `run` | `uruchom` | `command` (`polecenie`), `files` (`pliki`), `results_dir` (`wyniki_do`), `timeout_s` (`limit_s`), `keep` (`zostaw`) |
| `categories` | `dzialy` | brak |
| `list` | `lista` | `category` (`dzial`) |
| `vms` | `maszyny` | brak |
| `vm` | `maszyna` | `pool` (`zone`, `strefa`), `full` (`pelny`) |

Do zamknięcia zmiany nazw serwer wystawia w `tools/list` oba zestawy narzędzi i przyjmuje oba zestawy parametrów (działające sesje mają dawne nazwy w ustawieniach); `run` ustawia oba zestawy zmiennych (`$INPUT_DIR`, `$OUTPUT_DIR` i dawne `$WE`, `$WY`). Serwer czyta też dawny układ katalogu programów (`rejestr/`, `skille/`, `maszyny.json`, `dzialy.json`, `aliasy.json`), jeśli nowego (`registry/`, `skills/`, `vms.json`, `categories.json`, `aliases.json`) jeszcze nie ma, oraz dawne nazwy kategorii (`kod`, `dzwiek`, `bezpieczenstwo` i inne) traktuje jak nowe (`code`, `audio`, `security`).

### Przydział programów
Serwer filtruje katalog według przydziału miejsca, które go uruchomiło. Plik przydziału składa `danaco-code-cli` z pola `programy` pliku miejsca i podaje w zmiennej `DANACO_ASSIGNMENT` (ścieżka do `przydzial.json` w katalogu miejsca; dawna nazwa zmiennej `DANACO_ASSIGNMENT` jest nadal przyjmowana):

```json
{"categories": ["devops", "security"], "programs": ["ffmpeg9"], "all": false}
```

| Pole | Dawna nazwa | Znaczenie |
|---|---|---|
| `categories` | `dziedziny` | całe kategorie katalogu; wielkość liter i polskie znaki bez znaczenia (`Dźwięk` = `dzwiek` = `audio`) |
| `programs` | `programy` | pojedyncze polecenia katalogu, dodawane do kategorii |
| `all` | `wszystkie` | `true`: cały katalog, listy są pomijane |

Zasady:
- brak zmiennej albo pusta wartość: pełny katalog (sesje bez przydziału działają jak dotąd);
- zmienna wskazuje plik nieczytelny albo niepoprawny: katalog pusty i ostrzeżenie w instrukcjach serwera (przydział, którego nie da się odczytać, nie otwiera dostępu);
- `categories`, `list`, `search`, `describe` i instrukcje serwera pokazują wyłącznie programy z przydziału oraz ich skille; skille wspólne (bez programu) zostają widoczne;
- `run` odmawia polecenia, w którym któreś słowo (po odcięciu ścieżki) jest nazwą programu katalogu spoza przydziału (wrappery z `aliases` — pole pozycji i `aliases.json` — podlegają przydziałowi pozycji głównej); to kontrola komunikatu, a granicę stanowi ścieżka poleceń miejsca;
- narzędzia `vms` i `vm` nie podlegają przydziałowi programów: wykaz maszyn nie jest wykazem programów (sama praca na maszynie wymaga programu `danaco-vm` w przydziale);
- narzędzie `vm` przyjmuje też wspólną nazwę stref z pola `grupy` wykazu maszyn (`design-studio` dla stref studia projektowego): zwraca wiersz każdej strefy grupy, wykaz pierwszej z nich i skill grupy; `vms` i instrukcje serwera pokazują strefy wspólnej nazwy w jednym wierszu z profilami każdej strefy.

Podłączenie na kontach `admin` i `agent`: `deploy/danaco-mcp-deploy` rejestruje każdy serwer z `servers.tsv` w zakresie user kont (`claude mcp add-json -s user`, wpis w `~/.claude.json`, inne wpisy konta zostają; wpis bez przydziału, więc pełny katalog). Miejsca Code CLI dostają serwer ze złożonej konfiguracji (`mcp.json` z `DANACO_ASSIGNMENT`; emiter zmienia W-E). Nazwa serwera daje prefiks narzędzi `mcp__danaco-programs__…`; hook obowiązku opisu rozpoznaje go tak samo jak prefiks dawnego pluginu. Dlaczego nie ustawienia zarządzane: `danaco-code-cli-config/docs/zarzadzana/architektura.md`, rozdz. 5.

Kolejne serwery MCP (planowane serwery kategorii) dopisuje się wierszem `nazwa<TAB>plik` w `servers.tsv` razem z programem w tym katalogu.

## Kto korzysta
Claude Code kont `danaco-official` i `danaco-agent` na obu serwerach; miejsca Code CLI (`danaco-code-cli-config`); hook `danaco-programs-hook` (zalicza `describe` i `vm`, dawniej `opis` i `maszyna`); `deploy/danaco-mcp-deploy` (rejestracja i kontrola wpisów); kontrola dryfu konfiguracji `danaco-config-drift-check`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | danaco-official | tak |
| `danaco-programs.py` | serwer MCP programów i maszyn | danaco-official | tak |
| `assignment.py` | wczytanie i ocena przydziału programów oraz normalizacja nazw kategorii (moduł serwera) | danaco-official | tak |
| `danaco-agents.py` | serwer MCP `danaco-agents` (F2.1): narzędzia `agent_uruchom`, `agent_wynik`, `agent_wiadomosc`, `agent_zatrzymaj` — podagenci jako osobne procesy Code CLI w tle; wpis w `servers.tsv` (`servers.tsv` to dowiązanie do niego): miejsca Code CLI i rejestracja w zakresie user kont `danaco-official` i `danaco-agent` (`danaco-mcp-deploy`) | danaco-official | tak |
| `background_agents.py` | logika agentów w tle: stan w `danaco-cache/accounts/<konto>/agenci-w-tle/`, proces w tle (`runner`), wybór konta modelu (`pomiar limitów w bramie API (timeout-accounts) pick --exclude`), wiadomości, wznowienie, widoki dla poleceń `/agent-lista`, `/agent-podglad`, `/agent-napisz` i powiadomień hooka | danaco-official | tak |
| `servers.tsv` | serwery MCP rejestrowane na kontach: nazwa i program w repozytorium | danaco-official | tak |
| `agent_display.py` | układ komunikatów serwera podagentów w tle: pomocniki widoku (cel, zadanie, wiadomość, konto z limitem, liczniki) dla `background_agents.py`; nie czyta stanu ani tokenów kont | danaco-official | tak |
| `deploy/` | rejestracja serwerów MCP na kontach i jej kontrola | danaco-official | tak |
| `tests/` | testy serwera (`test_server.py`, JSON-RPC po stdio) i skryptu rejestracji (`test_deploy.sh`) | danaco-official | tak |
| `__pycache__/` | bajtkod modułów serwera MCP (powstaje przy uruchomieniu serwera i testów). Zawartość zarządzana przez Pythona; poza repozytorium (`.gitignore`). | Python | nie |

## Oszczędność okna kontekstu (limity wyjścia)
- `run` zwraca stdout i stderr po najwyżej 4000 znaków (początek i koniec); dłuższe wyjście leży w całości w `wyjscie-stdout.txt` i `wyjscie-stderr.txt` w `results_dir`, a odpowiedź podaje ścieżkę.
- Narzędzia wykazów i opisów (`search`, `describe`, `categories`, `list`, `vms`, `vm` i dawne nazwy) deklarują własny limit wyniku `_meta["anthropic/maxResultSizeChars"]` = 100000 znaków, żeby niski `MAX_MCP_OUTPUT_TOKENS` miejsc sesji głównej (4000) nie ucinał kategorii i skilli; globalny limit klienta dotyczy wtedy `run` i serwera `danaco-agents`.
- `agent_wynik` zwraca wynik podagenta skrócony do 40 wierszy / 4000 znaków ze ścieżką pliku `wynik.txt` w katalogu agenta (pełny wynik: `pelny: true`); powiadomienie o zakończeniu tury to jeden wiersz `Podagent #N (typ) zakończył: <pierwsze zdanie ≤ 160 znaków>; wynik: agent_wynik nr N`, wysyłany raz. Bezczynną sesję główną budzi czuwanie (hook `Stop` z `asyncRewake`, `danaco-work-hook czuwaj`) wierszem `[danaco-agent] #N <cel> zakończył — odbierz agent_wynik N`; podagent prosi o decyzję poleceniem `danaco-work-hook zglos "<pytanie>"` (`zglos` w `background_agents.py`). Opis: `danaco-server-config/hooks/work-mode/README.md`, „Wybudzanie sesji głównej”.

## Sprzątanie
Zadania `run` zostawiają katalogi w `/danaco-nexus/danaco-cache/system/programs-jobs/<konto>/<serwer>/<zadanie>/{input,output}` (pamięć systemowa usługi, poza skrzynką `danaco-cloud`; katalog główny 1777 zakłada tmpfiles, katalogi kont 0700; czyszczone po 7 dniach przez tmpfiles, `cloud/nexus/tmpfiles.d/danaco-cloud.conf`). Na danaco-server kopia katalogu programów leży w `~/.cache/danaco-programs` kont i serwer odświeża ją sam. Pamięć podręczna Pythona (`__pycache__/`) jest wyłączona z repozytorium.
