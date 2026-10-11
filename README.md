# danaco-mcp-programs-config — serwer MCP programów i maszyn danaco-programs

## Cel
Serwer MCP (stdio) `danaco-programs` dostarcza modelom programy serwera wyłącznie jako narzędzia: `dzialy`, `lista`, `szukaj`, `opis`, `uruchom`, `maszyny`, `maszyna`; opis dziedzin trafia do instrukcji serwera od startu sesji. Na danaco-nexus czyta katalog `/danaco-nexus/danaco-programs/katalog` i liczy lokalnie, na pozostałych serwerach kopiuje katalog z nexusa i `uruchom` wykonuje zadanie na nexusie przez `ssh danaco-nexus` (`/danaco-nexus/danaco-cloud/to-owner/<konto>/<serwer>/<zadanie>`). Katalog powstał w etapie 2b planu Code CLI z katalogu `mcp/` dawnego repozytorium `danaco-claude-code-config` (dziś jego treść jest w repozytorium `danaco-config`).

### Przydział programów
Serwer filtruje katalog według przydziału miejsca, które go uruchomiło. Plik przydziału składa `danaco-code-cli` z pola `programy` pliku miejsca i podaje w zmiennej `DANACO_PRZYDZIAL` (ścieżka do `przydzial.json` w katalogu miejsca):

```json
{"dziedziny": ["devops", "bezpieczenstwo"], "programy": ["ffmpeg9"], "wszystkie": false}
```

| Pole | Znaczenie |
|---|---|
| `dziedziny` | całe dziedziny katalogu; wielkość liter i polskie znaki bez znaczenia (`Dźwięk` = `dzwiek`) |
| `programy` | pojedyncze polecenia katalogu, dodawane do dziedzin |
| `wszystkie` | `true`: cały katalog, listy są pomijane |

Zasady:
- brak zmiennej albo pusta wartość: pełny katalog (sesje bez przydziału działają jak dotąd);
- zmienna wskazuje plik nieczytelny albo niepoprawny: katalog pusty i ostrzeżenie w instrukcjach serwera (przydział, którego nie da się odczytać, nie otwiera dostępu);
- `dzialy`, `lista`, `szukaj`, `opis` i instrukcje serwera pokazują wyłącznie programy z przydziału oraz ich skille; skille wspólne (bez programu) zostają widoczne;
- `uruchom` odmawia polecenia, w którym któreś słowo (po odcięciu ścieżki) jest nazwą programu katalogu spoza przydziału (nakładki z `aliasy` — pole pozycji i `aliasy.json` — podlegają przydziałowi pozycji głównej); to kontrola komunikatu, a granicę stanowi ścieżka poleceń miejsca;
- narzędzia `maszyny` i `maszyna` nie podlegają przydziałowi programów: wykaz maszyn nie jest wykazem programów (sama praca na maszynie wymaga programu `danaco-srodowisko` w przydziale).
- narzędzie `maszyna` przyjmuje też wspólną nazwę stref z pola `grupy` wykazu maszyn (`studio-projektowe` dla stref studia projektowego): zwraca wiersz każdej strefy grupy, wykaz pierwszej z nich i skill grupy; `maszyny` i instrukcje serwera pokazują strefy wspólnej nazwy w jednym wierszu z profilami każdej strefy.

Podłączenie na kontach `admin` i `agent`: `deploy/danaco-mcp-wdroz` rejestruje każdy serwer z `serwery.tsv` w zakresie user kont (`claude mcp add-json -s user`, wpis w `~/.claude.json`, inne wpisy konta zostają; wpis bez przydziału, więc pełny katalog). Miejsca Code CLI dostają serwer ze złożonej konfiguracji (`mcp.json` z `DANACO_PRZYDZIAL`). Nazwa serwera daje prefiks narzędzi `mcp__danaco-programs__…`; hook obowiązku opisu rozpoznaje go tak samo jak prefiks dawnej wtyczki. Dlaczego nie ustawienia zarządzane: `danaco-code-cli-config/docs/zarzadzana/architektura.md`, rozdz. 5.

Kolejne serwery MCP (planowane serwery dziedzin) dopisuje się wierszem `nazwa<TAB>plik` w `serwery.tsv` razem z programem w tym katalogu.

## Kto korzysta
Claude Code kont `admin` i `agent` na obu serwerach; miejsca Code CLI (`danaco-code-cli-config`); hook `danaco-programs-hook` (zalicza `opis` i `maszyna`); `deploy/danaco-mcp-wdroz` (rejestracja i kontrola wpisów); kontrola zgodności `danaco-config-zgodnosc`.

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis | admin | tak |
| `danaco-programs.py` | serwer MCP programów i maszyn | admin | tak |
| `przydzial.py` | wczytanie i ocena przydziału programów oraz normalizacja nazw dziedzin (moduł serwera) | admin | tak |
| `serwery.tsv` | serwery MCP rejestrowane na kontach: nazwa i program w repozytorium | admin | tak |
| `deploy/` | rejestracja serwerów MCP na kontach i jej kontrola | admin | tak |
| `__pycache__/` | bajtkod modułów serwera MCP (powstaje przy uruchomieniu serwera i testów). Zawartość zarządzana przez Pythona; poza repozytorium (`.gitignore`). | Python | nie |

## Sprzątanie
Zadania `uruchom` zostawiają katalogi w `/danaco-nexus/danaco-cloud/to-owner/<konto>/...` (czyszczone po 7 dniach przez tmpfiles). Na danaco-server kopia katalogu programów leży w `~/.cache/danaco-programs` kont i serwer odświeża ją sam. Pamięć podręczna Pythona (`__pycache__/`) jest wyłączona z repozytorium.
