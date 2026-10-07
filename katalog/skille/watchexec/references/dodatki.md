# watchexec — materiały dodatkowe

## Pełna tabela flag używanych w praktyce Nexusa (rozwinięcie sekcji 3 SKILL.md)

| Flaga | Domyślna wartość | Kiedy zmieniać |
|---|---|---|
| `--poll` | wyłączone (natywne zdarzenia) | **zawsze włączaj w piaskownicy zadania** — patrz sekcja 2 SKILL.md |
| `-d, --debounce` | 50 ms | w trybie `--poll` bez efektu poniżej interwału odpytywania; w trybie natywnym (poza piaskownicą, np. na stacji roboczej dewelopera) podnieś przy edytorach zapisujących plik w kilku krokach (tymczasowy plik + rename) |
| `--stop-signal` | SIGTERM | zmień na `SIGINT`, jeśli proces potomny lepiej reaguje na Ctrl+C (np. serwery Pythona z `KeyboardInterrupt`) |
| `--stop-timeout` | 10 s | skróć do 2–3 s przy iteracyjnej pracy (częste restarty), by nie czekać na każdy cykl |
| `--fs-events` | wszystko poza `access` | zawęź do `modify,create` przy obserwacji katalogu, do którego inne procesy tylko czytają (np. katalog z modelami) — ogranicza szum |
| `--emit-events-to` | `environment` (zmienne `WATCHEXEC_*` w poleceniu) | `stdio`/`json-stdio` do diagnostyki (sekcja 4.10) lub do budowy własnego potoku zdarzeń |
| `--map-signal` | brak | tłumaczenie sygnałów z hosta na sygnały wysyłane do potomka — rzadko potrzebne poza kontenerami z niestandardowym init |

## Zmienne środowiskowe przekazywane do uruchamianego polecenia

Domyślny tryb `--emit-events-to=environment` ustawia w środowisku uruchamianego polecenia zmienne
opisujące zdarzenie, m.in. `WATCHEXEC_COMMON_PATH`, `WATCHEXEC_WRITTEN_PATH`,
`WATCHEXEC_CREATED_PATH`, `WATCHEXEC_REMOVED_PATH`, `WATCHEXEC_RENAMED_PATH`,
`WATCHEXEC_META_CHANGED_PATH`, `WATCHEXEC_EVENT_COUNT`. Przydatne, gdy jedno polecenie ma reagować
inaczej w zależności od tego, który plik się zmienił — bez tego trzeba by osobno wywoływać `fd` czy
`find --newer`, żeby ustalić, co się zmieniło:

```bash
watchexec --poll=300ms -e md -- 'echo "zmieniono: $WATCHEXEC_WRITTEN_PATH"'
```

Uwaga testowa: w trybie `--poll` ścieżki bywają uzupełniane z opóźnieniem jednego cyklu odpytywania
względem faktycznego zapisu — przy krytycznych decyzjach na podstawie tej zmiennej dodaj krótkie
`sleep` przed odczytem pliku, którego ścieżka jest w zmiennej, żeby mieć pewność, że zapis się
zakończył (dotyczy dużych plików, np. eksportu wideo).

## Filtry programowalne (`--filter-prog`)

Dla reguł, których nie da się wyrazić prostym wzorcem glob (np. „reaguj tylko na pliki większe niż
1 KB” albo „pomiń pliki, których nazwa zaczyna się kropką i zawiera ‘tmp’”), watchexec ma własny
mini-język filtrów, dokumentowany w `watchexec --help` w sekcji **Filtering**. W praktyce dla
programów Nexusa prostsze i czytelniejsze jest łączenie `-e`/`-f`/`-i`, a właściwą logikę biznesową
(np. próg rozmiaru) zostawić samemu uruchamianemu poleceniu (np. skryptowi powłoki sprawdzającemu
`stat -c%s`) — filtr programowalny warto trzymać w zanadrzu tylko dla przypadków, gdzie filtrowanie
musi zajść **przed** wystartowaniem polecenia (np. żeby nie generować logu uruchomień dla
nieistotnych zmian przy bardzo częstej edycji).

## Integracja z gniazdami (`--socket`)

Rzadko przydatne na serwerze Nexusa (agent nie utrzymuje własnych usług sieciowych nasłuchujących na
porcie w trakcie zwykłej pracy), ale warto wiedzieć, że istnieje: `--socket PORT` otwiera gniazdo
nasłuchujące *przed* uruchomieniem polecenia i przekazuje je zgodnie z protokołem systemd
socket-activation — pozwala to na restart serwera HTTP bez okna, w którym klient traci połączenie
(nowy proces dziedziczy już otwarte gniazdo). Zastosowanie: lokalny podgląd wygenerowanej strony
(`python -m http.server`) odświeżany automatycznie po zmianie plików źródłowych, bez przerywania
istniejących połączeń przeglądarki w trakcie przeładowania.

## Dlaczego natywne zdarzenia nie działają w piaskownicy — szczegóły testu

Test diagnostyczny (sekcja 4.10 SKILL.md) uruchomiony bez `--poll`:
```bash
timeout 5 watchexec --only-emit-events --emit-events-to=stdio -e txt
```
w trakcie działania trzy zmiany pliku `.txt` w obserwowanym katalogu — zero linii na stdout w ciągu
5 sekund. To samo polecenie z `--poll=300ms` prawidłowo rejestrowało zmiany (test w sekcji 4.1–4.4).
Wniosek: backend natywny (na Linuksie zwykle inotify) w piaskownicy zadania albo nie ma dostępu do
deskryptora inotify (ograniczenie profilu izolacji), albo zdarzenia są tłumione przez warstwę
systemu plików w kontenerze zadania. Dla agenta pracującego w tej piaskownicy **reguła jest prosta:
zawsze `--poll`, nigdy nie polegaj na trybie domyślnym**, nawet jeśli w dokumentacji watchexec tryb
natywny jest opisany jako wydajniejszy — tu efektywnie nie działa wcale, a `--poll` z rozsądnym
interwałem (200–500 ms) jest tani przy skali plików typowej dla zadania (dziesiątki–setki plików w
katalogu roboczym, nie dziesiątki tysięcy).

## Zestawienie z alternatywami dostępnymi na serwerze

| Potrzeba | watchexec | Alternatywa |
|---|---|---|
| reakcja na zmianę pliku, jednorazowe polecenie | tak, wprost | pętla `while` + `find -newer` (więcej kodu, ten sam efekt) |
| restart długiego procesu | `-r` | ręczne `kill`+`start` w pętli — więcej kodu i błędów przy race condition |
| watch mode wbudowany w narzędzie (tsc, vite) | zbędny pośrednik | użyj wbudowanego trybu narzędzia, jest szybszy bo zna AST/graf zależności |
| harmonogram czasowy | nie nadaje się | mechanizm harmonogramu agenta (zadania cykliczne) |
| obserwacja zmian w repozytorium git (commit, nie plik) | nie nadaje się wprost (widzi tylko pliki `.git/`, nie zdarzenia commitów) | `git log` w pętli albo hook gita |

## Licencja — szczegóły

MIT License, Copyright (c) Félix Saparelli and the Watchexec contributors. Pełny tekst dołączony do
źródeł projektu (repozytorium `watchexec/watchexec`). Brak jakichkolwiek ograniczeń użycia
komercyjnego, brak wymogu publikacji kodu źródłowego wywołującego program, wymagane wyłącznie
zachowanie noty licencyjnej przy redystrybucji samego binarium watchexec (nie dotyczy zwykłego
uruchamiania go jako narzędzia).
