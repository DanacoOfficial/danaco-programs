# /danaco-nexus/danaco-programs — katalog programów Danaco

## Cel
Katalog programów Danaco: jedno miejsce, w którym leżą wszystkie programy narzędziowe używane przez agentów, administratorów i usługi Danaco (kompilatory, konwertery, skanery, renderery, modele AI i ich wrappery).
Programy działają wyłącznie na danaco-nexus; na danaco-server i na innych maszynach nic się nie instaluje.
Inne serwery i konta korzystają z nich zdalnie przez serwer MCP `danaco-programs` (narzędzia `dzialy`, `lista`, `szukaj`, `opis`, `uruchom`), który wykonuje polecenia na nexusie (decyzje Danaco Official nr 32 i 40).
Na nexusie programy uruchamia się po nazwie: polecenia leżą w `bin/`, pierwszym katalogu PATH.
Szukanie programu do zadania: `grep -i <temat> /danaco-nexus/danaco-programs/INDEKS.md` albo narzędzie `szukaj`.
Usługi działające stale (systemd, produkcja) są w `/danaco-nexus/danaco-services`, nie tutaj.

## Kto korzysta
- konta `danaco-official` i `danaco-agent` — uruchamianie programów z PATH i przez MCP; zapis (instalacja programów, rejestr) wyłącznie administrator i agent rejestru programów;
- konto `diagnostic` — programy w zakresie przydziału MCP (cała dziedzina `diagnostyka` i wybrane programy podstawowe);
- Danaco Console (danaco-server) — programy dostępne przez MCP `danaco-programs`, wykonywane na nexusie;
- Nexus 1.0 — czyta rejestr `katalog/rejestr/` i indeks skilli `katalog/skille/indeks.json`;
- sandboksy klientów Nexusa — tylko odczyt, w zakresie przydziału programów danej sesji.

## Wykaz
Pierwszy poziom katalogu; wnętrza opisują własne `README.md` poszczególnych katalogów. Liczby programów według dziedzin rejestru są w sekcji „Układ”.

| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis (w repozytorium `danaco-programs` obok `.gitignore`, `katalog/` i `bin/`) | danaco-official | tak |
| `INDEKS.md` | dowiązanie do `katalog/INDEKS.md` (wygenerowany indeks programów) | `katalog/zbuduj_indeks.py` | tak |
| `.gitignore` | zakres repozytorium `DanacoGroup/danaco-programs`: tylko `README.md`, `katalog/` i `bin/`; programy i modele zostają poza gitem | danaco-official | tak |
| `3d/` | Modelowanie, render, fotogrametria i konwersja 3D (Blender i pokrewne). | danaco-official | tak |
| `agenci/` | Programy agentów AI (Code CLI, wersja w pliku `WERSJA`), własne narzędzia Danaco (`narzedzia-danaco`) i `skill-creator`. | danaco-official | tak |
| `ai/` | Modele i narzędzia AI: osadzenia, generowanie obrazu i wideo, serwery MCP. | danaco-official | tak |
| `aplikacje/` | Kopie wzorcowe aplikacji biznesowych (CMS, CRM, ERP, sklepy, analityka) do zakładania instancji w projekcie klienta; nie działają stale. | danaco-official | tak |
| `bezpieczenstwo/` | Skanery podatności, sekretów i zależności oraz narzędzia testów bezpieczeństwa. | danaco-official | tak |
| `bin/` | Polecenia uruchamiane po nazwie: dowiązania i wrappery do programów z pozostałych katalogów (pierwszy katalog PATH). | admin, agent rejestru programów | tak |
| `danaco/` | Katalog przejściowy: tylko dowiązanie zgodności `narzedzia -> agenci/narzedzia-danaco`. Nie dodawać tu nic nowego. | danaco-official | tak |
| `devops/` | Programy przenośne infrastruktury i wdrożeń (Kubernetes, OpenTofu, syncthing, iperf3, syft, cosign i inne). | danaco-official | tak |
| `diagnostyka/` | Programy przenośne diagnostyki serwera zbudowane ze źródeł; narzędzia systemowe diagnostyki są w `bin/` jako dowiązania. | danaco-official | tak |
| `dokumenty/` | Formaty dokumentów: konwersja, PDF, OCR, EPUB, prezentacje i skład. | danaco-official | tak |
| `dzwiek/` | Nagrania, mowa, lektor i muzyka: przetwarzanie i synteza dźwięku. | danaco-official | tak |
| `grafika/` | Grafika wektorowa, projekt, kroje pisma, kolor i diagramy. | danaco-official | tak |
| `katalog/` | Rejestr programów (`rejestr/*.json`), opisy dziedzin, skille, indeksy i narzędzia ich utrzymania. | admin, agent rejestru programów | tak |
| `kod/` | Języki, SDK, kompilatory, frameworki, serwery języka (LSP), analiza, testy i pakowanie kodu. | danaco-official | tak |
| `modele/` | Wagi modeli AI na dysku, pogrupowane według dziedzin; bez pamięci podręcznych pobierania. | danaco-official | tak |
| `narzedzia-systemowe/` | Ogólne narzędzia systemowe: przesył i synchronizacja plików, SSH, pulpit zdalny, sumy kontrolne, duplikaty, księgowość. | danaco-official | tak |
| `obraz/` | Przetwarzanie obrazu rastrowego i AI obrazu: skalowanie, usuwanie tła, twarze, generowanie. | danaco-official | tak |
| `poczta/` | Poczta, kalendarze i kontakty z wiersza poleceń: IMAP/SMTP, synchronizacja, indeks, migracja skrzynek. | danaco-official | tak |
| `serwery/` | Serwery uruchamiane na żądanie (bazy, wyszukiwarki, kolejki) i kopie usług produkcyjnych. | danaco-official | tak |
| `testy/` | Zestawy testów zgodności i narzędzia testowe. | danaco-official | tak |
| `tresci/` | Pisanie i redakcja tekstu: copywriting, pisownia, gramatyka, synonimy, analiza i tłumaczenie. | danaco-official | tak |
| `web/` | Budowa, testy, SEO i publikacja stron: przeglądarki testowe, walidatory, generatory, wdrożenia. | danaco-official | tak |
| `wideo/` | Montaż, kodowanie, animacja i generowanie wideo. | danaco-official | tak |
| `zasoby/` | Materiały do projektów: kroje, ikony, grafika, dźwięki, szablony, wzorce, biblioteki npm (zasiew pnpm w `zasoby/pnpm/zasiew`; magazyn pnpm jest na konto w `danaco-cache`). | danaco-official | tak |

## Układ
Droga od zadania do programu: dziedzina rejestru, program, polecenie w `bin/`.

1. Programy leżą w katalogach głównych według tabeli wyżej, każdy w osobnym podkatalogu `<katalog główny>/<program>/`; wersja jest w pliku `WERSJA`, nie w nazwie katalogu.
2. `bin/` zawiera wrapper albo dowiązanie dla każdego polecenia z rejestru; pole `sciezka` rejestru wskazuje `bin/<polecenie>`. Inne katalogi programów nie są w PATH.
3. `katalog/` to rejestr i wszystko, co z niego wynika: `rejestr/<dziedzina>.json` (źródło prawdy), `dzialy.json` (opisy dziedzin), `skille/<polecenie>/` (paczki skilli), `skille/indeks.json` (indeks dla Nexusa), `indeksy.json` (stałe numery `danaco-id-NNNN`), `aliasy.json`, `INDEKS.md`, `schemat-rejestru.json`, `standard-skilli.md`.
4. `modele/` — wagi modeli używane przez programy; `zasoby/` — materiały do projektów.

Dziedziny rejestru nie pokrywają się z katalogami głównymi (np. `dane` i `mobilne` nie mają własnych katalogów). Liczby poleceń według rejestru: 3d 31, ai 24, bezpieczenstwo 46, danaco 16, dane 132, devops 122, diagnostyka 56, dokumenty 103, dzwiek 65, grafika 94, kod 312, mobilne 19, obraz 56, testy 65, web 65, wideo 55 — razem 1261 poleceń w 16 dziedzinach i 1264 skille.

Podobne katalogi rozróżnia kryterium:

| Para | Kryterium |
|---|---|
| `grafika` / `obraz` | `grafika` — wektor, projekt, kroje, kolor, diagramy; `obraz` — przetwarzanie pikseli i modele AI obrazu. |
| `web` / `aplikacje` | `web` — narzędzia do stron; `aplikacje` — gotowe systemy (CMS, CRM, sklep) kopiowane do projektu klienta. |
| `kod` / `narzedzia-systemowe` | `kod` — praca z kodem źródłowym; `narzedzia-systemowe` — zadania ogólne, niezależne od kodu. |
| `dokumenty` / `tresci` | `dokumenty` — formaty plików; `tresci` — język tekstu (pisownia, styl, tłumaczenie). |
| `modele` / `danaco-cache` | `modele` — wagi potrzebne do pracy; metadane pobierania — `/danaco-nexus/danaco-cache/models/downloads/<ścieżka modelu>/.cache`. |

## Jak dodać program
1. Program do `/danaco-nexus/danaco-programs/<katalog główny>/<nazwa>/` — wersja przenośna (archiwum producenta, `uv`, `pnpm`, `mise`, rozpakowany pakiet), nie przez apt; dysk systemowy jest tylko dla systemu, a nowe pakiety apt odrzuca guard pakietów (`/etc/danaco/allowed-packages`).
2. Polecenie w `bin/`: dowiązanie albo wrapper (gdy program potrzebuje zmiennych środowiska).
3. Wpis w rejestrze poleceniem `danaco-rejestr` (zapis pod blokadą, według `katalog/schemat-rejestru.json`) — nie edytować `katalog/rejestr/*.json` ręcznie.
4. Paczka skilla `katalog/skille/<polecenie>/` według `katalog/standard-skilli.md` (metoda: `skill-creator`; kontrola: `danaco-skill-test`, `danaco-opisy-test`).
5. `python3 /danaco-nexus/danaco-programs/katalog/zbuduj_indeks.py` — walidacja rejestru i odtworzenie plików pochodnych (`INDEKS.md`, `sciezki.sh`, `maszyny.json`).
6. `odswiez-indeks-skilli.py` (w `/danaco-nexus/danaco-projects/danaco-server-administration/repository/programs-catalog-rebuild/docs/wznowienie-2026-10-10/`) — przebudowa `katalog/skille/indeks.json` czytanego przez Nexusa.
7. Zmianę `katalog/` i `bin/` zatwierdza się w repozytorium `DanacoGroup/danaco-programs`; push wyłącznie własnych commitów.

## Zasady
- Przy pracy katalog jest tylko do odczytu, jak `/usr`: wyjątki to `katalog/` (rejestr) i `bin/` (wrappery). Dane robocze idą do pamięci konta, `$TMPDIR` albo katalogu projektu. Zapis zmienia się tylko przy instalacji programu (sudo).
- Pamięci podręczne programów (npm, Maven, Gradle, pnpm, Cargo, Bazelisk, Android `sdkmanager` i inne) zapisują się w `/danaco-nexus/danaco-cache/accounts/<konto>`: zmienne w `/etc/security/pam_env.conf` i `/etc/profile.d/51-danaco-cache.sh` (zawsze w obu) oraz `bin/.zapis-konta.sh` w nakładce; programy piszące po własnym katalogu (Flutter, Lighthouse `smokehouse`) uruchamia `bin/.warstwa-zapisu.sh` z warstwą zapisu `bwrap`.
- Kontrola zapisu: `danaco-programs-write-check.timer` (codziennie) uruchamia próby z `katalog/proby-zapisu.tsv` jako konta i w sandboksie Nexusa; raport w `katalog/kontrola-zapisu.md`, stan jednostki `failed` oznacza naruszenie.
- Usuwanie wyłącznie przez kosz (`rm` z `bin/`); stara wersja programu przy aktualizacji idzie do kosza.
- Opisy programów, skille i rejestr nie zawierają zapisów licencyjnych programów; jedynym zapisem licencyjnym w katalogu jest licencja Danaco (decyzja Danaco Official nr 26).
- Przed użyciem programu w sesji czyta się jego `opis` (narzędzie MCP); bez tego uruchomienie jest blokowane.
- Dowiązań zgodności z przegrupowania z 29.09.2026 (np. `web/odoo -> aplikacje/odoo`) nie usuwać: środowiska Pythona i Ruby w przeniesionych katalogach mają zapisane stare ścieżki (shebangi, `pyvenv.cfg`, `rbconfig.rb`), a z `zasoby/pnpm/cache` korzysta budowa witryny Nexusa. Nowe odwołania zawsze do nowej ścieżki.

## Sprzątanie
Nic w pierwszym poziomie nie przyrasta samoczynnie. Programy usuwa wyłącznie administrator przy aktualizacji (stara wersja do kosza przez `rm`). Pliki wygenerowane — `katalog/INDEKS.md`, `katalog/sciezki.sh`, `katalog/maszyny.json` — odtwarza `zbuduj_indeks.py`, a `katalog/kontrola-zapisu.md` — `danaco-programs-write-check.timer`; pamięci podręczne kont czyści się w `danaco-cache`, nie tutaj.
