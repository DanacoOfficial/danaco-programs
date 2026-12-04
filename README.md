<!-- Copyright (c) 2026 Danaco Official | Danaco Holding Group Sp. z o.o. All rights reserved. -->
<!-- Use is subject to license terms: see the LICENSE file or https://www.danaco-group.pl -->
<!-- https://github.com/DanacoOfficial | support@danaco-group.pl -->
<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
  <img src=".github/assets/banner.png" alt="Danaco Programs" width="100%">
</picture>
</p>

> **About.** Danaco Programs: catalog of programs of the Danaco servers — registry, skills and commands (without the programs themselves). Part of [Danaco Official](https://github.com/DanacoOfficial), owned by Danaco Holding Group sp. z o.o. The documentation below is written in Polish.

# /danaco-nexus/danaco-programs — katalog programów Danaco

## Cel
Katalog programów Danaco: jedno miejsce, w którym leżą wszystkie programy narzędziowe używane przez agentów, administratorów i usługi Danaco (kompilatory, konwertery, skanery, renderery, modele AI i ich wrappery).
Programy działają wyłącznie na danaco-nexus; na danaco-kvm-gra2 i na innych maszynach nic się nie instaluje.
Inne serwery i konta korzystają z nich zdalnie przez serwer MCP `danaco-programs-mcp` (narzędzia `danaco_programs_search`, `danaco_programs_catalog`, `danaco_programs_describe`, `danaco_programs_run`, `danaco_vm_catalog` i narzędzia kategorii `danaco_programs_<kategoria>`; kod w `agents/danaco-mcp/`), który wykonuje polecenia na nexusie.
Na nexusie programy uruchamia się po nazwie: polecenia leżą w `bin/`, pierwszym katalogu PATH.
Szukanie programu do zadania: `grep -i <temat> /danaco-nexus/danaco-programs/INDEX.md` albo narzędzie `search`.
Usługi działające stale (systemd, produkcja) są w `/danaco-nexus/danaco-services`, nie tutaj.

## Kto korzysta
- konto `danaco-official` — uruchamianie programów z PATH i przez MCP; zapis (instalacja programów, rejestr) wyłącznie administrator;
- konto `danaco-diagnostic-agent` — programy w zakresie przydziału MCP (cała kategoria `diagnostics` i wybrane programy podstawowe);
- Danaco Console (danaco-kvm-gra2) — programy dostępne przez MCP `danaco-programs-mcp`, wykonywane na nexusie;
- Nexus 1.0 — czyta rejestr `catalog/registry/` i indeks skilli `catalog/skills/indeks.json`;
- sandboksy klientów Nexusa — tylko odczyt, w zakresie przydziału programów danej sesji.

## Wykaz
Pierwszy poziom katalogu; wnętrza opisują własne `README.md` poszczególnych katalogów. Liczby programów według kategorii rejestru są w sekcji „Układ”.

| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `README.md` | ten opis (w repozytorium `danaco-programs` obok `.gitignore`, `catalog/` i `bin/`) | danaco-official | tak |
| `INDEX.md` | dowiązanie do `catalog/INDEX.md` (wygenerowany indeks programów) | `catalog/build_index.py` | tak |
| `.gitignore` | zakres repozytorium `DanacoOfficial/danaco-programs`: `README.md`, `catalog/`, `bin/`, opis `agents/README.md` i kod serwerów MCP `agents/danaco-mcp/`; programy i modele zostają poza gitem | danaco-official | tak |
| `.gitleaksignore` | odciski (fingerprint) trafień gitleaks w atrapach: syntetyczne sekrety testów serwerów MCP (`agents/danaco-mcp/`) i przykłady z dokumentacji skilli katalogu; wartości żywych sekretów nie występują | danaco-official | tak |
| `3d/` | Modelowanie, render, fotogrametria i konwersja 3D (Blender i pokrewne). | danaco-official | tak |
| `agents/` | Własne narzędzia Danaco (`narzedzia-danaco`), `skill-creator` i kod serwerów MCP Danaco (`danaco-mcp/`). | danaco-official | tak |
| `ai/` | Modele i narzędzia AI: osadzenia, generowanie obrazu i wideo, serwery MCP. | danaco-official | tak |
| `applications/` | Kopie wzorcowe aplikacji biznesowych (CMS, CRM, ERP, sklepy, analityka) do zakładania instancji w projekcie klienta; nie działają stale. | danaco-official | tak |
| `security/` | Skanery podatności, sekretów i zależności oraz narzędzia testów bezpieczeństwa. | danaco-official | tak |
| `bin/` | Polecenia uruchamiane po nazwie: dowiązania i wrappery do programów z pozostałych katalogów (pierwszy katalog PATH). | danaco-official | tak |
| `devops/` | Programy przenośne infrastruktury i wdrożeń (Kubernetes, OpenTofu, syncthing, iperf3, syft, cosign i inne). | danaco-official | tak |
| `diagnostics/` | Programy przenośne diagnostyki serwera zbudowane ze źródeł; narzędzia systemowe diagnostyki są w `bin/` jako dowiązania. | danaco-official | tak |
| `documents/` | Formaty dokumentów: konwersja, PDF, OCR, EPUB, prezentacje i skład. | danaco-official | tak |
| `audio/` | Nagrania, mowa, lektor i muzyka: przetwarzanie i synteza dźwięku. | danaco-official | tak |
| `graphics/` | Grafika wektorowa, projekt, kroje pisma, kolor i diagramy. | danaco-official | tak |
| `catalog/` | Rejestr programów (`registry/*.json`), opisy kategorii, skille, indeksy i narzędzia ich utrzymania. | danaco-official | tak |
| `code/` | Języki, SDK, kompilatory, frameworki, serwery języka (LSP), analiza, testy i pakowanie kodu. | danaco-official | tak |
| `models/` | Wagi modeli AI na dysku, pogrupowane według dziedzin; bez pamięci podręcznych pobierania. | danaco-official | tak |
| `system-tools/` | Ogólne narzędzia systemowe: przesył i synchronizacja plików, SSH, pulpit zdalny, sumy kontrolne, duplikaty, księgowość. | danaco-official | tak |
| `images/` | Przetwarzanie obrazu rastrowego i AI obrazu: skalowanie, usuwanie tła, twarze, generowanie. | danaco-official | tak |
| `mail/` | Poczta, kalendarze i kontakty z wiersza poleceń: IMAP/SMTP, synchronizacja, indeks, migracja skrzynek. | danaco-official | tak |
| `servers/` | Serwery uruchamiane na żądanie (bazy, wyszukiwarki, kolejki) i kopie usług produkcyjnych. | danaco-official | tak |
| `tests/` | Zestawy testów zgodności i narzędzia testowe. | danaco-official | tak |
| `content/` | Pisanie i redakcja tekstu: copywriting, pisownia, gramatyka, synonimy, analiza i tłumaczenie. | danaco-official | tak |
| `web/` | Budowa, testy, SEO i publikacja stron: przeglądarki testowe, walidatory, generatory, wdrożenia. | danaco-official | tak |
| `video/` | Montaż, kodowanie, animacja i generowanie wideo. | danaco-official | tak |
| `assets/` | Materiały do projektów: kroje, ikony, grafika, dźwięki, szablony, wzorce, biblioteki npm (zasiew pnpm w `assets/pnpm/zasiew`; magazyn pnpm jest na konto w `danaco-cache`). | danaco-official | tak |

## Układ
Droga od zadania do programu: kategoria rejestru, program, polecenie w `bin/`.

1. Programy leżą w katalogach głównych według tabeli wyżej, każdy w osobnym podkatalogu `<katalog główny>/<program>/`; wersja jest w pliku `WERSJA`, nie w nazwie katalogu.
2. `bin/` zawiera wrapper albo dowiązanie dla każdego polecenia z rejestru; pole `path` rejestru wskazuje `bin/<polecenie>`. Inne katalogi programów nie są w PATH.
3. `catalog/` to rejestr i wszystko, co z niego wynika: `registry/<kategoria>.json` (źródło prawdy), `categories.json` (opisy kategorii), `skills/<polecenie>/` (paczki skilli), `skills/indeks.json` (indeks dla Nexusa), `indexes.json` (stałe numery `danaco-id-NNNN`), `aliases.json`, `INDEX.md`, `registry-schema.json`, `skill-standard.md`.
4. `models/` — wagi modeli używane przez programy; `assets/` — materiały do projektów.

Kategorie rejestru nie pokrywają się z katalogami głównymi (np. `data` i `mobile` nie mają własnych katalogów). Liczbę poleceń w kategoriach podaje rejestr (`catalog/registry/*.json`).

Podobne katalogi rozróżnia kryterium:

| Para | Kryterium |
|---|---|
| `graphics` / `images` | `graphics` — wektor, projekt, kroje, kolor, diagramy; `images` — przetwarzanie pikseli i modele AI obrazu. |
| `web` / `applications` | `web` — narzędzia do stron; `applications` — gotowe systemy (CMS, CRM, sklep) kopiowane do projektu klienta. |
| `code` / `system-tools` | `code` — praca z kodem źródłowym; `system-tools` — zadania ogólne, niezależne od kodu. |
| `documents` / `content` | `documents` — formaty plików; `content` — język tekstu (pisownia, styl, tłumaczenie). |
| `models` / `danaco-cache` | `models` — wagi potrzebne do pracy; metadane pobierania — `/danaco-nexus/danaco-cache/models/downloads/<ścieżka modelu>/.cache`. |

## Jak dodać program
1. Program do `/danaco-nexus/danaco-programs/<katalog główny>/<nazwa>/` — wersja przenośna (archiwum producenta, `uv`, `pnpm`, `mise`, rozpakowany pakiet), nie przez apt; dysk systemowy jest tylko dla systemu, a nowe pakiety apt odrzuca guard pakietów (`/danaco-nexus/danaco-services/danaco-diagnostic/config/allowed-packages`).
2. Polecenie w `bin/`: dowiązanie albo wrapper (gdy program potrzebuje zmiennych środowiska).
3. Wpis w rejestrze poleceniem `danaco-registry` (zapis pod blokadą, według `catalog/registry-schema.json`) — nie edytować `catalog/registry/*.json` ręcznie.
4. Paczka skilla `catalog/skills/<polecenie>/` według `catalog/skill-standard.md` (metoda: `skill-creator`; kontrola: `danaco-skill-test`, `danaco-descriptions-test`).
5. `python3 /danaco-nexus/danaco-programs/catalog/build_index.py` — walidacja rejestru i odtworzenie plików pochodnych (`INDEX.md`, `paths.sh`, `vms.json`).
6. Zmianę `catalog/` i `bin/` zatwierdza się w repozytorium `DanacoOfficial/danaco-programs`; push wyłącznie własnych commitów.

## Zasady
- Przy pracy katalog jest tylko do odczytu, jak `/usr`: wyjątki to `catalog/` (rejestr), `bin/` (wrappery) i `agents/danaco-mcp/` (kod serwerów MCP, zmieniany wyłącznie przez git jako root). Dane robocze idą do pamięci konta, `$TMPDIR` albo katalogu projektu. Zapis zmienia się tylko przy instalacji programu (sudo).
- Pamięci podręczne programów (npm, Maven, Gradle, pnpm, Cargo, Bazelisk, Android `sdkmanager` i inne) zapisują się w `/danaco-nexus/danaco-cache/accounts/<konto>`: zmienne w `/etc/security/pam_env.conf` i `/etc/profile.d/51-danaco-cache.sh` (zawsze w obu) oraz `bin/.zapis-konta.sh` we wrapperze; programy piszące po własnym katalogu (Flutter, Lighthouse `smokehouse`) uruchamia `bin/.warstwa-zapisu.sh` z warstwą zapisu `bwrap`.
- Kontrola zapisu: `danaco-programs-write-check.timer` (codziennie) uruchamia próby z `catalog/write-probes.tsv` jako konta i w sandboksie Nexusa; raport w `catalog/write-check.md`, stan jednostki `failed` oznacza naruszenie.
- Usuwanie wyłącznie przez kosz (`rm` z `bin/`); stara wersja programu przy aktualizacji idzie do kosza.
- Opisy programów, skille i rejestr nie zawierają zapisów licencyjnych programów; jedynym zapisem licencyjnym w katalogu jest licencja Danaco.
- Przed użyciem programu w sesji czyta się jego opis narzędziem MCP `describe`; bez tego uruchomienie jest blokowane.
- Dowiązań zgodności w katalogach głównych (np. `web/odoo -> applications/odoo`) nie usuwać: środowiska Pythona i Ruby w przeniesionych katalogach mają zapisane stare ścieżki (shebangi, `pyvenv.cfg`, `rbconfig.rb`), a z `assets/pnpm/cache` korzysta budowa witryny Nexusa. Nowe odwołania zawsze do nowej ścieżki.

## Sprzątanie
Nic w pierwszym poziomie nie przyrasta samoczynnie. Programy usuwa wyłącznie administrator przy aktualizacji (stara wersja do kosza przez `rm`). Pliki wygenerowane — `catalog/INDEX.md`, `catalog/paths.sh`, `catalog/vms.json` — odtwarza `build_index.py`, a `catalog/write-check.md` — `danaco-programs-write-check.timer`; pamięci podręczne kont czyści się w `danaco-cache`, nie tutaj.
