# /danaco/programy

Programy i narzędzia agentów serwera Danaco. Każdy katalog główny ma jedną dziedzinę — z nazwy katalogu
wiadomo, co w nim jest. Programy uruchamia się po nazwie (polecenia w `bin`, pierwszy katalog PATH).
PATH programów to jeden katalog `bin/` (od 03.10.2026; wyjątek: środowisko Pythona `narzedzia` dla `python`/`python3`):
każdy program z rejestru ma w `bin/` dowiązanie albo nakładkę, a `sciezka` w rejestrze wskazuje `bin/<polecenie>`.
Szukanie programu do zadania: `grep -i <temat> /danaco/programy/INDEKS.md`.
Programy uruchamiane na stałe przez systemd (produkcja) są w `/danaco/uslugi`, nie tutaj.
Program instaluje się tutaj w wersji przenośnej (archiwum producenta, `uv`/`pnpm`/`mise`, rozpakowany pakiet), nie przez apt — dysk systemowy (/) jest tylko dla systemu, a nowe pakiety apt odrzuca straż pakietów (`/etc/danaco/pakiety-dozwolone`, zatwierdza właściciel serwera). Katalog z samym README odsyłającym do pakietu apt jest niedozwolony.

## Katalogi główne

| Katalog | Co zawiera |
|---|---|
| `3d/` | Modelowanie, rendering i konwersja 3D (Blender i pokrewne). |
| `agenci/` | Programy agentów AI (Claude Code, wersja w pliku `WERSJA`) i własne narzędzia Danaco wywoływane przez agentów (`narzedzia-danaco`). |
| `aplikacje/` | Kopie wzorcowe aplikacji biznesowych (CMS, CRM, ERP, sklepy, analityka) do zakładania instancji w projekcie klienta; nie działają stale. |
| `bezpieczenstwo/` | Skanery podatności, sekretów i zależności oraz testy bezpieczeństwa. |
| `bin/` | Polecenia uruchamiane po nazwie: dowiązania i nakładki do programów z pozostałych katalogów (pierwszy katalog PATH). |
| `diagnostyka/` | Programy przenośne diagnostyki serwera (fio, stress-ng) zbudowane ze źródeł; narzędzia systemowe diagnostyki są w `bin/` jako dowiązania. |
| `dokumenty/` | Formaty dokumentów: konwersja, PDF, OCR, EPUB, prezentacje i skład. |
| `dzwiek/` | Nagrania, mowa, lektor i muzyka: przetwarzanie i synteza dźwięku. |
| `grafika/` | Grafika wektorowa, projekt, kroje pisma, kolor i diagramy. |
| `katalog/` | Rejestr programów (`rejestr/*.json`), skille, `zbuduj_indeks.py`, `sciezki.sh` i serwer MCP katalogu. |
| `kod/` | Języki, SDK, kompilatory, frameworki (także Ruby, Rails, Electron, Godot), serwery języka (LSP), analiza, testy i pakowanie kodu. |
| `modele/` | Wagi modeli AI na dysku, pogrupowane według dziedzin; bez pamięci podręcznych pobierania. |
| `narzedzia-systemowe/` | Ogólne narzędzia systemowe: przesył i synchronizacja plików, SSH, pulpit zdalny, sumy kontrolne, duplikaty, księgowość. |
| `obraz/` | Przetwarzanie obrazu rastrowego i AI obrazu (skalowanie, usuwanie tła, twarze, generowanie). |
| `poczta/` | Poczta, kalendarze i kontakty z wiersza poleceń: IMAP/SMTP, synchronizacja, indeks, migracja skrzynek. |
| `serwery/` | Serwery uruchamiane na żądanie (bazy, wyszukiwarki, kolejki) i kopie usług produkcyjnych. |
| `tresci/` | Pisanie i redakcja tekstu: copywriting, pisownia, gramatyka, synonimy, analiza i tłumaczenie tekstu. |
| `web/` | Budowa, testy, SEO i publikacja stron: przeglądarki testowe, walidatory, generatory, wdrożenia. |
| `wideo/` | Montaż, kodowanie, animacja i generowanie wideo. |
| `zasoby/` | Materiały do projektów: kroje, ikony, grafika, dźwięki, szablony, biblioteki npm (magazyn pnpm `zasoby/pnpm/store`). |

Katalog przejściowy: `danaco/` — zawiera tylko dowiązanie zgodności `narzedzia -> agenci/narzedzia-danaco`.
Nie dodawaj tam nic nowego.

## Granice między podobnymi katalogami

| Para | Kryterium |
|---|---|
| `grafika` / `obraz` | `grafika` — wektor, projekt, kroje, kolor, diagramy; `obraz` — przetwarzanie pikseli i modele AI obrazu. |
| `web` / `aplikacje` | `web` — narzędzia do stron; `aplikacje` — gotowe systemy (CMS/CRM/sklep) kopiowane do projektu klienta. |
| `kod` / `narzedzia-systemowe` | `kod` — praca z kodem źródłowym; `narzedzia-systemowe` — zadania ogólne niezależne od kodu. |
| `kod/narzedzia` / `narzedzia-systemowe` | `kod/narzedzia` to narzędzia pracy z repozytorium (gh, fd, difft, shellcheck, shfmt, typos; uruchamiane przez polecenia w `bin/`); `narzedzia-systemowe` — przesył plików, SSH, pulpit zdalny, sumy kontrolne. |
| `dokumenty` / `tresci` | `dokumenty` — formaty plików (PDF, DOCX, EPUB, OCR); `tresci` — język tekstu (pisownia, styl, tłumaczenie). |
| `modele` / `/danaco-nexus/danaco-cache` | `modele` — wagi potrzebne do pracy; metadane pobierania (`.cache`) — `/danaco-nexus/danaco-cache/modele-pobieranie/<ścieżka modelu>/.cache`. |
| `zasoby` / `/danaco-nexus/danaco-cache` | `zasoby` — materiały i magazyn pnpm; pamięć podręczna metadanych pnpm — `/danaco-nexus/danaco-cache/pnpm-zasoby`. |

## Dodanie programu

1. Program do `/danaco/programy/<katalog główny>/<nazwa>/` — katalog według tabeli wyżej;
   wersja w pliku `WERSJA`, nie w nazwie katalogu.
2. Polecenie w `/danaco/programy/bin`: dowiązanie albo nakładka (gdy program potrzebuje zmiennych) — obowiązkowe,
   bo innych katalogów programów nie ma w PATH; w rejestrze `sciezka` = `/danaco/programy/bin/<polecenie>`.
3. Wpis w `katalog/rejestr/<dział>.json` według `katalog/schemat-rejestru.json`.
4. `python3 /danaco/programy/katalog/zbuduj_indeks.py`

## Zapis przy pracy — programy tylko do odczytu

Zasada właściciela (02.10.2026): `/danaco/programy` to szafka z narzędziami, jak `/usr`. Drzewo należy do
`root:root` bez zapisu dla kont; wyjątki to `katalog/` (rejestr, utrzymanie katalogu) i `bin/` (nakładki).
Przy pracy nic się tu nie zmienia — dane robocze idą do pamięci konta (`/danaco-nexus/danaco-cache/konta/<konto>`),
`$TMPDIR` albo katalogu projektu. Zapis zmienia się tylko przy instalacji programu (sudo).

| Program chce pisać we własnym katalogu | Mechanizm |
|---|---|
| pamięci podręczne (npm, Maven, Gradle, pnpm, Bazelisk) i dane programów | zmienne w `/etc/security/pam_env.conf` i `/etc/profile.d/51-danaco-cache.sh` (zawsze w obu) oraz `bin/.zapis-konta.sh` w nakładce: wspólny katalog zostaje źródłem tylko do odczytu, zapis trafia do katalogu konta |
| Rust, pnpm | `CARGO_HOME` i magazyn pnpm na konto |
| Emscripten | pamięć z instalacji zamrożona; przy zapisie przejście na `EM_CACHE` konta |
| Android `sdkmanager` | katalog cieniowy konta |
| Flutter (wtyczka Gradle), Lighthouse `smokehouse` | `bin/.warstwa-zapisu.sh`: warstwa zapisu (overlay `bwrap`) na czas uruchomienia; piaskownica Nexusa nie pozwala na zagnieżdżony `bwrap`, więc tam punkty warstwy podpina sam Nexus |

Kontrola: `danaco-zapis-kontrola.timer` (codziennie) uruchamia próby z `katalog/proby-zapisu.tsv` jako konta
i w piaskownicy Nexusa; raport `katalog/kontrola-zapisu.md`, stan jednostki `failed` oznacza naruszenie
(np. pliki zapisywalne dla wszystkich po instalacji npm).

## Dowiązania zgodności

Przegrupowanie z 29.09.2026 zostawiło w starych miejscach dowiązania (np. `web/odoo -> /danaco/programy/aplikacje/odoo`).
Nie usuwaj ich: środowiska Pythona i Ruby w przeniesionych katalogach mają zapisane stare ścieżki
(shebangi, `pyvenv.cfg`, `rbconfig.rb`), a z pamięci podręcznej `zasoby/pnpm/cache` korzysta budowa witryny Nexusa.
Dowiązanie można usunąć dopiero po przebudowie środowiska i zmianie konfiguracji, które z niego korzystają.
Nowe odwołania zawsze do nowej ścieżki.

## Cel
Katalog programów serwera danaco-nexus: programy przenośne pogrupowane w dziedziny, rejestr programów, polecenia w `bin/` i zasoby wspólne.

## Kto korzysta
Agenci i konta serwera przez polecenia z `bin/` oraz serwer MCP danaco-programy; zapis tylko przy instalacji programu (root).

## Wykaz
| Plik/katalog | Rola | Kto tworzy | Trwały |
|---|---|---|---|
| `.git/` | Repozytorium git katalogu programów. | git | tak |
| `.gitignore` | Reguły ignorowania plików repozytorium. | instalacja | tak |
| `3d/` | Modelowanie, rendering i konwersja 3D (Blender i pokrewne). | instalacja | tak |
| `INDEKS.md` | Indeks programów do wyszukiwania po temacie (generowany przez zbuduj_indeks.py). | zbuduj_indeks.py | tak |
| `README.md` | Ten plik | instalacja | tak |
| `agenci/` | Programy agentów AI (Claude Code, wersja w pliku `WERSJA`) i własne narzędzia Danaco wywoływane przez agentów (`narzedzia-danaco`). | instalacja | tak |
| `ai/` | NIEZNANE - do decyzji | instalacja | tak |
| `aplikacje/` | Kopie wzorcowe aplikacji biznesowych (CMS, CRM, ERP, sklepy, analityka) do zakładania instancji w projekcie klienta; nie działają stale. | instalacja | tak |
| `bezpieczenstwo/` | Skanery podatności, sekretów i zależności oraz testy bezpieczeństwa. | instalacja | tak |
| `bin/` | Polecenia uruchamiane po nazwie: dowiązania i nakładki do programów z pozostałych katalogów (pierwszy katalog PATH). | instalacja | tak |
| `danaco/` | NIEZNANE - do decyzji | instalacja | tak |
| `devops/` | NIEZNANE - do decyzji | instalacja | tak |
| `diagnostyka/` | Programy przenośne diagnostyki serwera (fio, stress-ng) zbudowane ze źródeł; narzędzia systemowe diagnostyki są w `bin/` jako dowiązania. | instalacja | tak |
| `dokumenty/` | Formaty dokumentów: konwersja, PDF, OCR, EPUB, prezentacje i skład. | instalacja | tak |
| `dzwiek/` | Nagrania, mowa, lektor i muzyka: przetwarzanie i synteza dźwięku. | instalacja | tak |
| `grafika/` | Grafika wektorowa, projekt, kroje pisma, kolor i diagramy. | instalacja | tak |
| `katalog/` | Rejestr programów (`rejestr/*.json`), skille, `zbuduj_indeks.py`, `sciezki.sh` i serwer MCP katalogu. | instalacja | tak |
| `kod/` | Języki, SDK, kompilatory, frameworki (także Ruby, Rails, Electron, Godot), serwery języka (LSP), analiza, testy i pakowanie kodu. | instalacja | tak |
| `modele/` | Wagi modeli AI na dysku, pogrupowane według dziedzin; bez pamięci podręcznych pobierania. | instalacja | tak |
| `narzedzia-systemowe/` | Ogólne narzędzia systemowe: przesył i synchronizacja plików, SSH, pulpit zdalny, sumy kontrolne, duplikaty, księgowość. | instalacja | tak |
| `obraz/` | Przetwarzanie obrazu rastrowego i AI obrazu (skalowanie, usuwanie tła, twarze, generowanie). | instalacja | tak |
| `poczta/` | Poczta, kalendarze i kontakty z wiersza poleceń: IMAP/SMTP, synchronizacja, indeks, migracja skrzynek. | instalacja | tak |
| `serwery/` | Serwery uruchamiane na żądanie (bazy, wyszukiwarki, kolejki) i kopie usług produkcyjnych. | instalacja | tak |
| `testy/` | NIEZNANE - do decyzji | instalacja | tak |
| `tresci/` | Pisanie i redakcja tekstu: copywriting, pisownia, gramatyka, synonimy, analiza i tłumaczenie tekstu. | instalacja | tak |
| `web/` | Budowa, testy, SEO i publikacja stron: przeglądarki testowe, walidatory, generatory, wdrożenia. | instalacja | tak |
| `wideo/` | Montaż, kodowanie, animacja i generowanie wideo. | instalacja | tak |
| `zasoby/` | Materiały do projektów: kroje, ikony, grafika, dźwięki, szablony, biblioteki npm (magazyn pnpm `zasoby/pnpm/store`). | instalacja | tak |

## Sprzątanie
Katalog tylko do odczytu przy pracy. Próby i pliki robocze trafiają do `$TMPDIR` albo katalogu projektu; nowy program dostaje wpis w rejestrze i wiersz w wykazie.
