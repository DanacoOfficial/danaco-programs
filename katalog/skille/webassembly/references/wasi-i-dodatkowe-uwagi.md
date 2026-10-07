# WASI: zmienne środowiskowe, dostęp do plików, dodatkowe uwagi

Uzupełnienie SKILL.md — dodatkowe testy interfejsu WASI (WebAssembly System Interface) używanego przez
`wasmtime` do kontrolowanego udostępniania zasobów hosta modułowi `.wasm`, oraz notatka o typowej
pułapce przy dostępie do plików z modułów budowanych przez `emcc -s STANDALONE_WASM`.

## Zmienne środowiskowe — `wasmtime run --env` (przetestowane, działa poprawnie)

Domyślnie moduł WASI uruchomiony przez `wasmtime` NIE widzi żadnych zmiennych środowiskowych hosta —
to świadome ograniczenie bezpieczeństwa modelu WASI (izolacja od środowiska hosta), nie błąd:

```c
#include <stdio.h>
#include <stdlib.h>
int main() {
    char *v = getenv("MOJA_ZMIENNA");
    printf("MOJA_ZMIENNA=%s\n", v ? v : "(brak)");
    return 0;
}
```
```
emcc srodowisko.c -O2 -s STANDALONE_WASM -o srodowisko.wasm
wasmtime run srodowisko.wasm
# -> MOJA_ZMIENNA=(brak)
wasmtime run --env MOJA_ZMIENNA=wartosc-testowa srodowisko.wasm
# -> MOJA_ZMIENNA=wartosc-testowa
```
Wynik potwierdzony: bez `--env` program widzi `(brak)`, z `--env KLUCZ=WARTOŚĆ` widzi dokładnie
podaną wartość. Praktyczny wniosek: gdy moduł WASM klienta ma odczytywać konfigurację ze zmiennych
środowiskowych, trzeba jawnie przekazać KAŻDĄ z nich przez `--env` przy `wasmtime run` — nie dziedziczy
automatycznie środowiska procesu wywołującego (co jest zresztą pożądane z punktu widzenia
bezpieczeństwa/powtarzalności).

## Dostęp do systemu plików — `wasmtime run --dir` (pułapka udokumentowana empirycznie)

`wasmtime --dir <HOST_DIR[::GUEST_DIR]>` udostępnia modułowi katalog hosta przez WASI (sandboxowany —
moduł widzi tylko wskazany katalog, nie cały system plików). W testach na tym serwerze:

```c
#include <stdio.h>
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r");
    if (!f) { printf("Nie mozna otworzyc: %s\n", argv[1]); return 1; }
    char buf[256];
    if (fgets(buf, sizeof(buf), f)) printf("Pierwsza linia: %s", buf);
    return 0;
}
```
```
emcc plikowy.c -O2 -s STANDALONE_WASM -o plikowy.wasm
echo "witaj z pliku testowego" > dane.txt
wasmtime run --dir=. plikowy.wasm dane.txt
# -> Nie mozna otworzyc: dane.txt   (NIEOCZEKIWANE - powinno zadzialac)
wasmtime run --dir=.::/ plikowy.wasm dane.txt
# -> Nie mozna otworzyc: dane.txt   (nadal nie dziala)
```
**Obserwacja:** mimo poprawnej składni `--dir` (potwierdzonej w `wasmtime run --help`:
`--dir <HOST_DIR[::GUEST_DIR]>`), prosty moduł zbudowany goła komendą `emcc ... -s STANDALONE_WASM`
NIE uzyskuje dostępu do pliku hosta przez standardowe `fopen()`. Najbardziej prawdopodobne wyjaśnienie
(bazujące na dokumentacji Emscriptena, nie zweryfikowane dalej w tej sesji z powodu ograniczeń czasu):
domyślna warstwa systemu plików Emscriptena dla trybu `STANDALONE_WASM` to prosty MEMFS (plik
wirtualny w pamięci modułu, pusty przy starcie), a NIE pełne przekazanie WASI do hosta — pełne
WASI filesystem passthrough zwykle wymaga dodatkowych flag budowania (warianty: `-sFORCE_FILESYSTEM=1`,
`-sWASMFS=1`, albo kompilacji przez `wasi-sdk`/`clang --target=wasm32-wasi` zamiast `emcc`, gdzie WASI
jest natywnym, jedynym modelem systemu plików zamiast opcjonalnej warstwy).

**Zalecenie dla agenta:** jeśli zadanie klienta wymaga, żeby moduł WASM budowany przez `emcc` czytał/
zapisywał pliki hosta przez `wasmtime --dir`, PRZED obietnicą złożoną klientowi sprawdź na małym
przykładzie (dokładnie jak wyżej) czy dana kombinacja flag budowania faktycznie daje dostęp — nie
zakładaj, że sam `--dir` wystarczy. Jeśli klient akceptuje inne wejście (argumenty `wasmtime run`
zamiast odczytu pliku, albo dane wbudowane w moduł przy kompilacji), to obejście jest prostsze i
pewne w działaniu (patrz SKILL.md przepisy 9-10 — argumenty do `main`/funkcji działają bez zastrzeżeń).

## Argumenty wiersza poleceń do `main()` — działa bez zastrzeżeń

`wasmtime run modul.wasm arg1 arg2` przekazuje `arg1`, `arg2` do `argv[1]`, `argv[2]` modułu dokładnie
jak uruchomienie natywne — to była podstawa przepisu 10 w SKILL.md (`wasmtime run --invoke fibonacci
liczby-lib.wasm 10`, gdzie `10` trafia jako argument do wywoływanej funkcji, nie do `main`). Dla
modułów z `main()` przyjmujących argumenty (styl CLI) mechanizm jest identyczny i w pełni niezawodny —
w przeciwieństwie do dostępu plikowego, argumenty wiersza poleceń nie wymagają żadnej dodatkowej flagi
budowania.

## Skrócone porównanie: kiedy emcc, kiedy wasi-sdk/clang bezpośrednio

Ten skill korzysta z `emcc`, bo jest zainstalowany na serwerze i dobrze pokrywa typowy przypadek
klienta Nexusa (moduł na stronę WWW, ewentualnie uruchamiany też przez `wasmtime` do testów). Gdyby
zadanie klienta było czysto „WASI CLI tool" bez żadnego związku z przeglądarką i wymagało pełnego,
przewidywalnego dostępu do systemu plików hosta, naturalną alternatywą byłby `clang` z celem
`wasm32-wasi` (wasi-sdk) — ale ten toolchain NIE jest zainstalowany na tym serwerze (sprawdzone: tylko
`emcc`/Emscripten jest dostępny w rejestrze programów), więc dla takich zadań albo dopracuj flagi
Emscriptena (`FORCE_FILESYSTEM`/`WASMFS`) i przetestuj dokładnie jak wyżej, albo jasno zgłoś klientowi
ograniczenie dostępnego na serwerze zestawu narzędzi.
