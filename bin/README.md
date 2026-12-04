<!-- Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved. -->
<!-- Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl -->
<!-- https://github.com/DanacoOfficial | support@danaco-group.pl -->
# /danaco-nexus/danaco-programs/bin — polecenia programów

## Cel

Jedyny katalog programów w PATH sesji. Każdy program z katalogów głównych `/danaco-nexus/danaco-programs` (`3d/`, `code/`, `images/` itd.) ma tu polecenie:
dowiązanie do pliku wykonywalnego programu albo wrapper (skrypt powłoki), gdy program potrzebuje zmiennych środowiska,
własnych bibliotek, pamięci podręcznej poza katalogiem domowym albo warstwy zapisu. Dzięki temu programy zostają w drzewie tylko do
odczytu, a dane robocze idą do pamięci konta (`/danaco-nexus/danaco-cache/accounts/<konto>`), `$TMPDIR` albo katalogu projektu.
Każde polecenie ma wpis w `/danaco-nexus/danaco-programs/catalog/registry/<kategoria>.json` (pole `path`).

## Kto korzysta

Konta `danaco-official` i `danaco-diagnostic-agent` (PATH sesji), serwer MCP `danaco-programs`, sandbox Nexusa (tylko odczyt)
i usługi używające przypiętych programów. Zapis: konto `danaco-official` przy instalacji programu, razem z wpisem w rejestrze.

## Wykaz

| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `*` | polecenia programów — dowiązania do plików wykonywalnych w katalogach programów lub w `/usr/bin` albo wrappery (skrypty powłoki ustawiające zmienne, pamięci podręczne `/danaco-nexus/danaco-cache/packages`, `build`, `models`, `browsers` i warstwę zapisu, potem wywołujące program). Zawartość zarządzana przez rejestr programów (`/danaco-nexus/danaco-programs/catalog/registry`, polecenie `danaco-registry`). | danaco-official | tak |
| `.zapis-konta.sh` | wczytywany przez wrappery; ustala katalog zapisu konta `DANACO_KONTO` (przy braku zapisu — katalog domowy procesu) i przepina pamięci Maven i Gradle na katalog konta | danaco-official | tak |
| `.warstwa-zapisu.sh` | wczytywany przez wrappery po `.zapis-konta.sh`; warstwa zapisu na czas uruchomienia programu piszącego we własnym katalogu instalacji | danaco-official | tak |
| `afl-cmin.py`, `clang-tidy-diff-21.py`, `run-clang-tidy-21.py`, `blender-system-info.sh`, `env_parallel.sh`, `testssl.sh` | wrappery powłoki pomocnicze z rozszerzeniem w nazwie (AFL++, LLVM, Blender, GNU parallel, testssl), wywołujące skrypt programu z jego bibliotekami | danaco-official | tak |

## Sprzątanie

Nic nie jest czyszczone automatycznie. Polecenie usuwa konto `danaco-official` razem z programem i jego wpisem w rejestrze
(stara wersja do kosza przez `rm`); wrappery i dowiązania nie mają kopii obok oryginału.
