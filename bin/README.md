# /danaco-nexus/danaco-programs/bin — polecenia programów

## Cel

Jedyny katalog programów w PATH sesji. Każdy program z dziedzin szafki (`3d/`, `kod/`, `obraz/` itd.) ma tu polecenie:
dowiązanie do pliku wykonywalnego programu albo nakładkę (skrypt powłoki), gdy program potrzebuje zmiennych środowiska,
własnych bibliotek, pamięci podręcznej poza domem albo warstwy zapisu. Dzięki temu programy zostają w drzewie tylko do
odczytu, a dane robocze idą do pamięci konta (`/danaco-nexus/danaco-cache/accounts/<konto>`), `$TMPDIR` albo katalogu projektu.
Każde polecenie ma wpis w `katalog/rejestr/<dział>.json` (pole `sciezka`).

## Kto korzysta

Konta `admin`, `agent`, `diagnostic` (PATH sesji), serwer MCP `danaco-programs`, piaskownica Nexusa (tylko odczyt)
i usługi używające przypiętych programów. Zapis: administrator przy instalacji programu oraz agent rejestru programów
(nowe polecenie razem z wpisem w rejestrze).

## Wykaz

| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `*` | polecenia programów — dowiązania do plików wykonywalnych w dziedzinach szafki lub w `/usr/bin` albo nakładki (skrypty powłoki ustawiające zmienne, pamięci podręczne `/danaco-nexus/danaco-cache/packages`, `build`, `models`, `browsers` i warstwę zapisu, potem wywołujące program). Zawartość zarządzana przez rejestr programów (`katalog/rejestr`, polecenie `danaco-rejestr`). | admin, agent rejestru | tak |
| `.zapis-konta.sh` | wczytywany przez nakładki; ustala katalog zapisu konta `DANACO_KONTO` (przy braku zapisu — katalog domowy procesu) i przepina dawne wartości pamięci Maven i Gradle | admin | tak |
| `.warstwa-zapisu.sh` | wczytywany przez nakładki po `.zapis-konta.sh`; warstwa zapisu na czas uruchomienia programu piszącego we własnym katalogu instalacji | admin | tak |
| `afl-cmin.py`, `clang-tidy-diff-21.py`, `run-clang-tidy-21.py`, `blender-system-info.sh`, `env_parallel.sh`, `testssl.sh` | nakładki powłoki pomocnicze z rozszerzeniem w nazwie (AFL++, LLVM, Blender, GNU parallel, testssl), wywołujące skrypt programu z jego bibliotekami | admin | tak |
| `build/` | katalog z jednym plikiem `setup.py` (skrypt budowy mypyc, 262 B); przeznaczenie w nakładkach NIEZNANE — do decyzji | NIEZNANE | NIEZNANE |

## Sprzątanie

Nic nie jest czyszczone automatycznie. Polecenie usuwa administrator razem z programem i jego wpisem w rejestrze
(stara wersja do kosza przez `rm`); nakładki i dowiązania nie mają kopii obok oryginału.
