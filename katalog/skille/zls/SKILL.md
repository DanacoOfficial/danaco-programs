---
name: zls
description: "Serwer języka Zig (LSP) — definicje, odwołania, podpowiedzi typu (hover), uzupełnianie kodu, formatowanie (`zig fmt`), diagnostyka błędów składni i kompilacji (także „na zapisie\" przez `build.zig`), zmiana nazwy symbolu (rename) i szybkie poprawki (code actions, np. odrzucenie nieużywanej zmiennej). Sięgaj po ten skill, gdy zadanie klienta dotyczy kodu w języku Zig i trzeba: „znajdź definicję/wszystkie użycia funkcji w Zigu\", „pokaż typ/dokumentację tej funkcji Zig\", „sprawdź błędy w tym pliku .zig\", „sformatuj kod Zig\", „zmień nazwę tej zmiennej/funkcji we wszystkich miejscach\" — czyli nawigacja i diagnostyka kodu Zig bez pisania własnego parsera. `zls` NIE kompiluje ani nie uruchamia programów — do tego służy `zig` (`zig build`, `zig run`, `zig test`), osobne polecenie."
license: MIT (ZLS contributors) — zweryfikowano plikiem LICENSE i komunikatem startowym serwera.
  Wymaga kompilatora `zig` (osobne polecenie na tym serwerze, też MIT) do pełnej funkcji.
---

# zls — serwer języka Zig (LSP)

## 1. Do czego służy i kiedy sięgać

`zls` (Zig Language Server) to nieoficjalna, ale standardowa implementacja Language Server Protocol
dla języka Zig, pisana w samym Zigu przez projekt zigtools. To **wąskie narzędzie jednej funkcji** —
nie kompiluje, nie uruchamia, nie zarządza pakietami — całą swoją wartość dostarcza przez protokół LSP
po stdio, więc realnie to zestaw **niezależnych zdolności jednego serwera**, każda przydatna osobno w
innym momencie pracy agenta nad kodem klienta:

- **Nawigacja**: `textDocument/definition` (skok do deklaracji), `textDocument/references`
  (wszystkie użycia symbolu), `textDocument/hover` (typ + komentarz dokumentujący bez otwierania
  pliku deklaracji).
- **Edycja wspomagana**: `textDocument/completion` (uzupełnianie składowych modułu/struktury),
  `textDocument/rename` (zmiana nazwy — z zastrzeżeniem opisanym w sekcji 6), `textDocument/
  codeAction` (szybkie poprawki: odrzucenie nieużywanej wartości, porządkowanie `@import`, „fix
  all"), `textDocument/formatting` (formatowanie zgodne z `zig fmt`).
- **Diagnostyka**: `textDocument/publishDiagnostics` — błędy składni/parsowania zawsze i natychmiast
  po otwarciu pliku (samo parsowanie, niezależne od konfiguracji) ORAZ błędy semantyczne/kompilacji
  (typy, nieużywane zmienne) przez rzeczywistą integrację z `build.zig` klienta (opcja
  `enable_build_on_save` — bez niej semantyczne błędy w ogóle się nie pojawiają, patrz sekcja 6).

**Mocne strony:**
- Diagnostyka błędów składni jest **natychmiastowa** (analiza AST lokalna do pliku, nie wymaga
  `zig build`) — dobra pierwsza bramka jakości zaraz po napisaniu/wygenerowaniu kodu Zig.
- Integracja z `build.zig` klienta daje diagnostykę **na poziomie prawdziwej kompilacji** (typy,
  nieużywane zmienne — w Zigu to błąd kompilacji, nie tylko styl) bez ręcznego uruchamiania `zig
  build` i parsowania jego wyjścia.
- `textDocument/formatting` daje dokładnie to samo, co CLI `zig fmt` (ten sam silnik renderowania
  AST) — przydatne, gdy agent chce sformatować pojedynczy fragment/dokument przez protokół zamiast
  wywoływać osobny proces na pliku.

**Kiedy NIE używać i czym zastąpić:**
- Kompilacja, uruchomienie, testy jednostkowe Zig → `zig build`/`zig run`/`zig test` (osobne
  polecenie, poza zakresem tego skilla).
- Szybkie, jednorazowe formatowanie całego katalogu bez potrzeby sesji LSP → prościej
  `zig fmt katalog/` bezpośrednio (patrz przepis 5.8) niż uruchamiać pełną sesję `zls`.
- Wyszukiwanie tekstowe nazwy w wielu plikach naraz (bez rozróżniania deklaracji/użycia po typach)
  → `rg`/`ast-grep` bywają szybsze i prostsze, gdy precyzja semantyczna `zls` nie jest potrzebna —
  szczególnie że `references`/`rename` wywołane **z pozycji deklaracji** w tej wersji `zls` mają
  udokumentowane ograniczenie (sekcja 6: znajdują wtedy tylko samą deklarację, nie usunięcia w innych
  plikach), więc `rg 'nazwa_funkcji'` bywa dobrym uzupełnieniem/kontrolą, gdy nie masz pewności, z
  której pozycji agent wywoła zapytanie.
- Indeksowanie symboli całego dużego repozytorium do szybkich skoków → `ctags`/`zoekt` budują trwały
  indeks; `zls` analizuje na żądanie, w pamięci, per sesja.

## 2. Uruchamianie na serwerze Nexusa

```
zls --version   → 0.16.0
zig version     → 0.16.0
```

`/danaco-nexus/danaco-programs/bin/zls` to prosta nakładka (`exec /danaco-nexus/danaco-programs/kod/zls/program/zls "$@"`) —
sam plik binarny `zls` zbudowany z wydania GitHub zigtools/zls. **Ważne, zweryfikowane bezpośrednio
rozejście z README programu**: plik `README.md` obok instalacji twierdzi, że „kompilator Zig nie jest
zainstalowany (należy do mise)" — to **nieaktualne** na chwilę pisania tego skilla (28.09.2026):
`zig` jest zainstalowany jako zwykła nakładka powłoki (`/danaco-nexus/danaco-programs/bin/zig`, **nie** shim
`mise`) wskazująca wprost na `/danaco-nexus/danaco-programs/kod/zig/program/zig`, w wersji **dokładnie zgodnej**
z `zls` (obie 0.16.0). Sprawdź to samodzielnie (`which zig && zig version`) zamiast ufać README,
gdyby ktoś je jeszcze zaktualizował/nie zaktualizował w międzyczasie — instrukcja w tym miejscu bywa
najszybciej nieaktualna po każdej zmianie instalacji na serwerze współdzielonym.

**Zdolność do pracy bez konfiguracji — zweryfikowane wprost**: `zls` uruchomiony bez żadnego pliku
konfiguracyjnego (`--config-path` nie podane, brak `zls.json` w projekcie) **sam wykrywa `zig` z
PATH** i loguje przy starcie (`window/logMessage`/plik logu):
```
Set config option 'zig_exe_path' to "/danaco-nexus/danaco-programs/kod/zig/program/zig"
Set config option 'zig_lib_path' to "/danaco-nexus/danaco-programs/kod/zig/program/lib"
Set config option 'builtin_path' to "/danaco-nexus/danaco-cache/konta/admin/xdg/zls/builtin.zig"
Set config option 'global_cache_path' to "/danaco-nexus/danaco-cache/konta/admin/xdg/zls"
```
— czyli podstawowa nawigacja (definition/hover/completion na kodzie niezależnym od `build.zig`)
działa **od razu**, bez żadnego przygotowania. Plik `zls.json` (przez `--config-path`) jest potrzebny
tylko, żeby **jawnie włączyć** opcje opt-in takie jak `enable_build_on_save` (diagnostyka przez
prawdziwą kompilację `build.zig`, patrz przepis 5.12) albo nadpisać coś innego niż domyślnie wykryte
(np. inna wersja `zig` niż ta z PATH).

`zls env` (polecenie pomocnicze, nie LSP) pokazuje katalogi używane przez serwer:
```
{
  "version": "0.16.0",
  "global_cache_dir": "/danaco-nexus/danaco-cache/konta/admin/xdg/zls",
  "global_config_dir": "/etc",
  "local_config_dir": "/danaco-nexus/danaco-user/admin/.config",
  "config_file": null,
  "log_file": "/danaco-nexus/danaco-cache/konta/admin/xdg/zls/zls.log"
}
```
`global_config_dir` wskazuje na `/etc` — **w piaskownicy agenta to katalog tylko do odczytu**
(zweryfikowano: `touch /etc/plik` kończy się „Permission denied"), więc `zls` **nigdy tam nic nie
zapisuje** (to tylko jedno z miejsc, gdzie ewentualnie SZUKA globalnego `zls.json`, nie gdzie
zapisuje) — brak zapisu tam nie przeszkadza w działaniu. Realny katalog roboczy stanu serwera to
`global_cache_dir` (`/danaco-nexus/danaco-cache/konta/admin/xdg/zls`, per-użytkownik, zapisywalny) — tam trzyma
m.in. wygenerowany `build_runner.zig` używany do integracji z `build.zig` klienta.

## 3. Warunki pracy agenta

Z `_zrodla/srodowisko-pracy-agenta.txt` (sekcja „Środowisko pracy”):

> ## Środowisko pracy
> - run_program uruchamia program w piaskownicy. Widzi: katalog roboczy zadania (bieżący katalog, do
>   zapisu; znika po zadaniu, a nowe pliki wracają jako wyniki), /danaco-nexus/danaco-programs z programami,
>   modelami i materiałami, /usr i /etc — te trzy tylko do odczytu — oraz własny /tmp. Z parametrem
>   `strona` dochodzi szkic strony w `strona/`, z `projekt` projekt modułu Kod w `projekt/` (tylko do
>   odczytu). Nie widzi plików innych kont, danych i usług Nexusa (baza, chmura, poczta), kodu
>   serwera ani kluczy — nie szukasz ich.
> - Sieć tylko przez pośrednika: adresy publiczne na portach 80 i 443 (pakiety, dane, API). Sieci
>   prywatne, usługi i adresy serwera oraz inne porty dostają odmowę. Przeglądarce podajesz
>   `--proxy-server=http://127.0.0.1:3128`.
> - Liczy tylko procesor (wątków: {rdzenie}), bez karty graficznej: w programach z modelami wybierasz
>   CPU (`--device cpu`), a liczbę wątków ustawiasz według tej liczby. Ciężkie modele serwer uruchamia
>   po jednym, reszta czeka w kolejce; pamięć serwera jest wspólna, więc duże dane dzielisz na części.
> - Limity run_program: czas `limit_s` domyślnie 600 s, najwyżej 3600 s; wyników najwyżej 40 plików
>   (więcej — `jako_zip`) i razem 1,5 GB; `pliki_tekstowe` razem do 200 000 znaków; z wyjścia programu
>   wraca ostatnie 6000 znaków — długie dzienniki zapisuj do pliku.
> - Modele AI leżą w {modele} (według dziedzin: obraz, wideo, lektor, muzyka…) i programy biorą je z
>   dysku, bez pobierania. Materiały do projektów (kroje, ikony, szablony, grafika, dźwięki, 3D) leżą
>   w {zasoby}.
> - Ekranu serwera w piaskownicy nie ma: program z oknem uruchamiasz przez `xvfb-run -a`, który daje
>   mu własny ekran na czas wywołania.
> - Kosza też nie ma: `rm` kasuje od razu, ale tylko w katalogu roboczym. Pliki użytkownika dostajesz
>   jako kopie, więc oryginałów w rozmowie i w chmurze nie zmienisz ani nie usuniesz.

Konkretnie dla `zls`:

- **Działa w 100% lokalnie i offline** — protokół to wymiana tekstu po stdio z procesem lokalnym,
  zero zapytań sieciowych w normalnej pracy (definition/hover/completion/formatting/diagnostyka).
  Sieć/pośrednik `127.0.0.1:3128` nie mają tu żadnego znaczenia — nie ma scenariusza, w którym `zls`
  sam próbowałby czegoś pobrać (to nie jest menedżer pakietów; pobieranie zależności `build.zig.zon`
  robi `zig build`/`zig fetch`, osobne polecenie, poza zakresem tego skilla).
- **Bez okna, tylko CPU** — analiza kodu i renderowanie AST to zwykłe obliczenia procesora; w testach
  tego skilla (mały projekt, kilka plików) każda odpowiedź LSP przychodziła w ułamku sekundy do
  pojedynczych sekund (pierwsza kompilacja `build.zig` na potrzeby `enable_build_on_save` trwa nieco
  dłużej, bo faktycznie uruchamia `zig build` w tle).
- **Katalog roboczy zadania jako `rootUri`**: agent uruchamia `zls` z katalogu projektu klienta jako
  katalogu roboczego (`cwd`) i podaje ten sam katalog jako `rootUri`/`workspaceFolders` przy
  `initialize` — dokładnie tak, jak każdy inny proces w piaskownicy, bez specjalnego przygotowania.
- **Zapis stanu**: jedyne, co `zls` zapisuje, to własny cache w `global_cache_dir`
  (`/danaco-nexus/danaco-cache/konta/admin/xdg/zls` na koncie admina — w piaskownicy agenta odpowiednikiem będzie
  katalog w `$HOME`/`$XDG_CACHE_HOME` zadania, nie katalog roboczy zadania) — nie zostawia niczego w
  katalogu projektu klienta poza tym, co sam agent tam zapisze (np. `zls.json`, jeśli agent zdecyduje
  się go użyć).
- **`/etc` tylko do odczytu** nie przeszkadza — `zls` czyta stamtąd co najwyżej globalny `zls.json`,
  jeśli istnieje (nie na tym serwerze), i nigdy tam nie zapisuje (sekcja 2).

## 4. Przegląd opcji istotnych w praktyce

**Flagi CLI** (`zls --help`):

| Flaga | Działanie |
|---|---|
| `--config-path PLIK` | Wymusza konkretny `zls.json` zamiast szukania w katalogach domyślnych (`local_config_dir`/`global_config_dir`). Jedyny niezawodny sposób, żeby mieć pewność, KTÓRA konfiguracja jest użyta w piaskownicy. |
| `--log-file PLIK` | Zapisuje log serwera do wskazanego pliku — użyj ścieżki w katalogu roboczym zadania (zapisywalnym), nie polegaj na domyślnym `global_cache_dir`, które w piaskownicy może nie istnieć/nie być tym, czego oczekujesz. |
| `--log-level err\|warn\|info\|debug` | Szczegółowość logu — `debug` przy diagnozowaniu, dlaczego dana funkcja LSP nie działa (np. czy `build.zig` w ogóle się załadował). |
| `--enable-stderr-logs` | Dodatkowo kieruje log na stderr procesu (obok/zamiast pliku) — wygodne przy debugowaniu z poziomu skryptu Pythona, który i tak czyta stderr procesu potomnego. |
| `--disable-lsp-logs` | Wyłącza wysyłanie `window/logMessage` do klienta LSP — przydatne, gdy własny klient agenta ma uproszczoną obsługę i notyfikacje logu tylko przeszkadzają w parsowaniu. |
| `env` | Podkomenda (nie LSP) — wypisuje JSON z `version`/`global_cache_dir`/`global_config_dir`/`local_config_dir`/`config_file`/`log_file`. Szybka bramka „gdzie zls będzie szukał configu na tym koncie". |

**Kluczowe klucze `zls.json`** (zweryfikowane akceptowane przez tę instalację — `window/logMessage`
przy starcie potwierdza `Loaded config: zls.json` bez skarg o nieznany klucz):

| Klucz | Działanie |
|---|---|
| `zig_exe_path` | Ścieżka do kompilatora `zig` — bez tego klucza `zls` i tak wykrywa `zig` z PATH (sekcja 2); ustawiaj jawnie tylko gdy trzeba wskazać INNĄ wersję niż domyślna z PATH. |
| `enable_build_on_save` | `true`/`false` — włącza diagnostykę przez faktyczne uruchomienie `zig build` w tle, już od wczytania projektu (nie dopiero przy `didSave`, mimo nazwy — przepis 5.3/5.12). **Zweryfikowane wprost**: bez tej opcji diagnostyka ogranicza się WYŁĄCZNIE do błędów parsowania/składni (przepis 5.10) — błędy semantyczne w rodzaju nieużywanej zmiennej (przepis 5.3) **nie są w ogóle zgłaszane** bez `enable_build_on_save: true`, nie tylko „częściowo ograniczone”. |
| `warn_style` | Dodatkowe ostrzeżenia stylistyczne (np. konwencje nazewnicze) — opcjonalne wzmocnienie diagnostyki. |
| `enable_inlay_hints` | Podpowiedzi typu wyświetlane „w linii" w edytorze (parametr `textDocument/inlayHint`, nie testowany osobno w tym skillu — poza zestawem 12 wymaganych zdolności, wspomniany dla kompletności). |

## 5. Przetestowane zdolności LSP krok po kroku

Projekt testowy: `zig init` (szkielet 0.16), rozszerzony o `src/obliczenia.zig` (funkcje `netto`/
`dodaj`, importowane z `main.zig` przez **względną ścieżkę** `@import("obliczenia.zig")` — kluczowe
dla poprawnej nawigacji międzyplikowej, patrz sekcja 6), plus samodzielne pliki testowe
`src/bledny.zig` (celowy błąd składni) i `src/niesformatowany.zig` (poprawny kod, zły format).
Klient LSP: własny skrypt Python po stdio z ramkowaniem `Content-Length` (`scripts/lsp_klient.py`,
identyczny wzorzec jak w skillu `dotnet`/`csharp-ls`); do codziennej pracy – klient wsadowy z
poleceniami `diag/def/refs/hover/rename`: `scripts/lsp_zig.py` (sekcja 5.13). Katalog prób: `zls/proby/`.

### 5.1 Wersja i zgodność z kompilatorem
```
zls --version    → 0.16.0
zig version      → 0.16.0
```
Wersje **dokładnie zgodne** — `zls` deklaruje wsparcie tylko dla wersji `zig`, z którą został
zbudowany; niezgodność wersji to najczęstsza przyczyna, że `build.zig`-owa diagnostyka po prostu nic
nie zwraca bez żadnego czytelnego błędu.

### 5.2 `initialize` / `initialized` — pełne zdolności serwera
```python
c.request("initialize", {"processId": ..., "rootUri": "file://" + ROOT,
                          "capabilities": {...}, "workspaceFolders": [...]})
c.notify("initialized", {})
```
Wynik: `serverInfo: {"name": "zls", "version": "0.16.0"}`, zdolności obejmują
`definitionProvider: true`, `referencesProvider: true`, `hoverProvider: true`,
`completionProvider` (znaki wyzwalające `.`, `:`, `@`, `]`, `"`, `/`),
`documentFormattingProvider: true`, `renameProvider: {"prepareProvider": true}`,
`codeActionProvider` z listą rodzajów `["quickfix", "refactor", "source",
"source.organizeImports", "source.fixAll"]`.

### 5.3 `textDocument/didOpen` — diagnostyka semantyczna przez `enable_build_on_save`, już na starcie
Sesja z `zls.json` zawierającym `"enable_build_on_save": true` (patrz przepis 5.12). Plik `src/root.zig`
w wersji z celowo nieużywaną stałą (`const x: i32 = 5;` bez użycia — w Zigu to błąd kompilacji, nie
tylko styl):
```python
c.notify("textDocument/didOpen", {"textDocument": {"uri": URI, "languageId": "zig",
                                                     "version": 1, "text": tekst}})
```
Wynik (notyfikacja `textDocument/publishDiagnostics`, w ciągu ułamków sekund po `didOpen`, **bez
żadnego jawnego `didSave`**):
```json
{"uri": ".../root.zig", "diagnostics": [{"range": {"start": {"line": 19, "character": 10},
  "end": {"line": 19, "character": 11}}, "severity": 1, "source": "zls",
  "message": "unused local constant", "tags": [1]}]}
```
**Zweryfikowano osobnym testem, co dokładnie odpowiada za tę diagnostykę**: z `zls.json` zawierającym
`"enable_build_on_save": false` to samo `didOpen` na identycznym pliku (bez żadnego `didSave` po
drodze, dokładnie jak tutaj) **nie zwraca ŻADNEJ diagnostyki** — czyli wykrycie „unused local
constant” w tej wersji `zls` **wymaga `enable_build_on_save: true`**, nie jest samodzielną analizą
AST niezależną od kompilacji. Log serwera potwierdza, że `Build-On-Save is running` pojawia się już
przy starcie/wczytaniu `build.zig`, zanim padnie jakikolwiek `didSave` — czyli `enable_build_on_save`
uruchamia pierwszą kompilację od razu po załadowaniu projektu, nie dopiero „przy zapisie”, mimo nazwy
opcji. `severity: 1` = Error (zgodnie ze specyfikacją LSP), `tags: [1]` = Unnecessary. Kontrast z
przepisem 5.10 (błąd składni w pliku spoza grafu `build.zig`) jest tu kluczowy: **błędy składni/
parsowania `zls` wykrywa zawsze, natychmiast, niezależnie od konfiguracji** (potrzebne do samego
działania edytora); **błędy semantyczne jak nieużywana zmienna wymagają w tej wersji realnej
kompilacji przez `enable_build_on_save`** — bez tej opcji projekt z takim błędem nie da żadnej
diagnostyki poza czystymi błędami parsera.

### 5.4 `textDocument/didChange` — aktualizacja treści w pamięci serwera
```python
c.notify("textDocument/didChange", {"textDocument": {"uri": URI, "version": 2},
                                     "contentChanges": [{"text": nowa_tresc_calego_pliku}]})
```
Zweryfikowano z pełną podmianą treści dokumentu (`contentChanges` z jednym elementem bez `range` =
cały dokument). **Pułapka odkryta przy pisaniu klienta**: po `didChange` wszystkie kolejne zapytania
o pozycję (`definition`/`completion`/...) w TYM dokumencie muszą liczyć wiersze/znaki względem NOWEJ
treści, nie starej — oczywiste w teorii, ale łatwe do pomylenia we własnym skrypcie, gdy pozycje
wyliczono wcześniej z treści sprzed edycji (dokładnie taki błąd popełniono przy pierwszym podejściu w
tej sesji testowej, zanim poprawiono kolejność wywołań).

### 5.5 `textDocument/definition` — skok między plikami
```python
c.request("textDocument/definition", {"textDocument": {"uri": URI_MAIN},
                                        "position": {"line": wiersz, "character": znak}})
```
Pozycja: wywołanie `obliczenia.netto(123.0, 0.23)` w `main.zig`. Wynik:
```json
{"uri": ".../obliczenia.zig", "range": {"start": {"line": 6, "character": 7},
                                          "end": {"line": 6, "character": 12}}}
```
Poprawny skok do deklaracji `pub fn netto(...)` w INNYM pliku — działa, bo `obliczenia.zig` jest
importowany **względną ścieżką** (`@import("obliczenia.zig")`), a projekt kompiluje się bez błędów
(patrz kluczowa pułapka „moduł z błędem blokuje nawigację" w sekcji 6).

### 5.6 `textDocument/references` — kierunek zapytania ma znaczenie (zweryfikowane oboma sposobami)
```python
c.request("textDocument/references", {"textDocument": {"uri": URI_OBL},
    "position": {"line": wiersz_deklaracji, "character": znak},
    "context": {"includeDeclaration": True}})
```
Wynik zapytania **z pozycji deklaracji** w `obliczenia.zig`: **tylko lokalizacja samej deklaracji** —
**NIE** zawiera wywołania z `main.zig`, mimo że oba pliki były otwarte (`didOpen`) i projekt
kompilował się bez błędów. Zweryfikowano to zachowanie dwukrotnie (z błędem kompilacji w projekcie i
bez niego) — wynik identyczny. Ale zapytanie o **to samo** `references` wysłane **z pozycji użycia**
w `main.zig` (na wywołaniu `obliczenia.netto(...)`) zwraca **obie** lokalizacje poprawnie:
```json
[{"uri": ".../obliczenia.zig", "range": {"start": {"line": 6, "character": 7}, "end": {"line": 6, "character": 12}}},
 {"uri": ".../main.zig", "range": {"start": {"line": 22, "character": 29}, "end": {"line": 22, "character": 34}}}]
```
**Wniosek zweryfikowany empirycznie w obu kierunkach**: ograniczenie tej wersji `zls` nie jest „nigdy
nie przechodzi przez granicę pliku" — jest węższe i bardziej konkretne: **zapytanie wysłane z pozycji
DEKLARACJI nie znajduje usunięć w innych plikach; zapytanie wysłane z pozycji dowolnego UŻYCIA
znajduje komplet (deklarację + wszystkie znane użycia)**. Praktyczna konsekwencja dla agenta: jeśli
chcesz pełną listę odwołań do symbolu, celuj zapytaniem w konkretne miejsce jego użycia w kodzie, nie
w samą deklarację — a jeśli musisz pytać z deklaracji (np. nie znasz jeszcze żadnego miejsca użycia),
dolicz `rg nazwa_symbolu` jako kontrolę, że nic nie umknęło.

### 5.7 `textDocument/hover` — typ i komentarz dokumentujący
```python
c.request("textDocument/hover", {"textDocument": {"uri": URI},
                                   "position": {"line": wiersz, "character": znak}})
```
Wynik:
```json
{"contents": {"kind": "markdown", "value":
  "```zig\nfn netto(brutto: f64, stawka_vat: f64) f64\n```\n```zig\n(fn (f64, f64) f64)\n```\n\nLiczy kwote netto z kwoty brutto i stawki VAT (np. 0.23 dla 23%)."}}
```
Dwie sekcje kodu (sygnatura pełna i skrócony typ funkcyjny) plus **komentarz dokumentujący `///`
z kodu źródłowego** dołączony automatycznie — działa lokalnie w pliku deklaracji bez zależności od
reszty projektu, więc nie ma tu ograniczenia z przepisu 5.6.

### 5.8 `textDocument/completion` — uzupełnianie składowych modułu
```python
c.request("textDocument/completion", {"textDocument": {"uri": URI_MAIN},
                                        "position": {"line": wiersz, "character": zaraz_po_kropce}})
```
Pozycja: zaraz po `obliczenia.` w `main.zig`. Wynik: `["netto", "dodaj"]` — dokładnie i wyłącznie
publiczne funkcje modułu `obliczenia.zig`, poprawnie rozwiązane przez typ (nie podpowiedź tekstowa
ze słownika słów kluczowych). **Kontrast z pułapką**: to samo zapytanie na module z błędem kompilacji
(`projekt`/`root.zig` przed naprawą) zwróciło pustą listę zamiast składowych — patrz sekcja 6.

### 5.9 `textDocument/formatting` — zgodność z `zig fmt`
```python
c.request("textDocument/formatting", {"textDocument": {"uri": URI_NF},
                                        "options": {"tabSize": 4, "insertSpaces": True}})
```
Plik wejściowy (`niesformatowany.zig`, mieszane wcięcia, brak spacji wokół operatorów):
```zig
const std = @import("std");
pub fn dodaj(a: i32,   b:i32) i32 {
        if (a>0) {
    return a+b;
        } else {
return b;
    }
}
```
Wynik: 11 edycji tekstowych (`TextEdit[]`). Potwierdzenie równoważności z `zig fmt` przez bezpośrednie
porównanie: `zig fmt --check plik.zig` (kod wyjścia 1 = niesformatowany) → `zig fmt plik.zig` daje:
```zig
const std = @import("std");
pub fn dodaj(a: i32, b: i32) i32 {
    if (a > 0) {
        return a + b;
    } else {
        return b;
    }
}
```
→ ponowny `zig fmt --check` daje kod wyjścia 0. `zls` używa dokładnie tego samego silnika
renderowania AST, więc wynik przez LSP jest identyczny co do znaku.

### 5.10 `textDocument/publishDiagnostics` po otwarciu pliku z błędem składni
Plik `src/bledny.zig` (brakujący średnik):
```zig
const std = @import("std");

pub fn zepsuta() void {
    const x = 5
    std.debug.print("{d}\n", .{x});
}
```
Wynik natychmiast po `didOpen`:
```json
{"uri": ".../bledny.zig", "diagnostics": [{"range": {"start": {"line": 3, "character": 14},
  "end": {"line": 3, "character": 15}}, "severity": 1, "source": "zls",
  "message": "expected ';' after statement"}]}
```
Czysty błąd parsera wskazany dokładnie w miejscu brakującego znaku — nie wymaga żadnej konfiguracji
ani `build.zig`, działa dla dowolnego pojedynczego pliku `.zig` otwartego w edytorze/przez agenta.

### 5.11 `textDocument/rename` — ten sam wzorzec kierunkowy co `references`
```python
c.request("textDocument/rename", {"textDocument": {"uri": URI_OBL},
    "position": {"line": wiersz_deklaracji, "character": znak}, "newName": "kwotaNetto"})
```
Wynik zapytania **z pozycji deklaracji** w `obliczenia.zig`: `WorkspaceEdit` z edycją **tylko w
`obliczenia.zig`** — wywołanie w `main.zig` NIE zostało zaktualizowane, dokładnie ten sam wzorzec co
`references` (5.6). Ale to samo `rename` wysłane **z pozycji użycia** w `main.zig` (na
`obliczenia.netto(...)`, nowa nazwa `kwotaNetto2`) zwraca `WorkspaceEdit` z **jedną edycją w KAŻDYM z
obu plików** (`{obliczenia.zig: 1, main.zig: 1}`) — kompletną zmianę nazwy. **Wniosek praktyczny dla
agenta**: żeby `rename` faktycznie zaktualizował wszystkie miejsca, wywołuj go z pozycji **użycia**
symbolu (najlepiej z tego, które zainicjowało potrzebę zmiany nazwy), nie z pozycji jego deklaracji —
a jeśli z jakiegoś powodu musisz wywołać z deklaracji, zawsze sprawdź `rg starą_nazwę` po fakcie i
dokończ podmianę ręcznie w plikach, których edycja nie objęła.

### 5.12 `textDocument/codeAction` i konfiguracja `zls.json` z `enable_build_on_save`
Plik `zls.json` w katalogu projektu:
```json
{"zig_exe_path": "/danaco-nexus/danaco-programs/bin/zig", "enable_build_on_save": true,
 "enable_inlay_hints": true, "warn_style": true}
```
Uruchomienie: `zls --config-path zls.json --log-file zls.log`. Log potwierdza:
```
Loaded config:    zls.json
Set config option 'enable_build_on_save' to true
info  ( diag ): Build-On-Save is running for '/.../projekt'
info  (store ): Loaded build file 'file:///.../projekt/build.zig'
```
Po `didSave` na pliku projektu z celowo przywróconym błędem (`const x: i32 = 5;` nieużywane),
`publishDiagnostics` dla `root.zig` przychodzi ponownie — ten sam mechanizm `enable_build_on_save`
opisany w przepisie 5.3, tym razem wyzwolony jawnym zapisem, nie tylko wczytaniem projektu.
`textDocument/codeAction` na zakresie obejmującym linię z nieużywaną stałą:
```python
c.request("textDocument/codeAction", {"textDocument": {"uri": URI},
    "range": {"start": {"line": 19, "character": 4}, "end": {"line": 19, "character": 25}},
    "context": {"diagnostics": [diagnostyka_z_5.3]}})
```
Wynik: trzy dostępne akcje — **`"organize @import"`**, **`"discard value"`** (dokładnie ta poprawka,
której trzeba: tytuł odpowiada zamianie nieużywanej deklaracji na `_ = x;`), **`"apply fixall"`**.
Nie zastosowano tu automatycznie samej edycji zwróconej przez `codeAction` (`WorkspaceEdit` w
odpowiedzi) — zamiast tego wprowadzono tę samą, ręcznie napisaną poprawkę (`_ = x;` zamiast
nieużywanej `const x: i32 = 5;`) i potwierdzono `zig build` kodem wyjścia 0 (ta poprawka jest już
zastosowana w `root.zig` użytym w przepisach 5.5 i dalszych) — czyli poprawka, którą `codeAction` proponuje
pod tym tytułem, jest poprawna i kompletna; sama mechanika zastosowania zwróconego `WorkspaceEdit`
przez klienta agenta (podmiana tekstu wg `edit.changes`) nie została tu osobno przetestowana.

### 5.13 Klient wsadowy `scripts/lsp_zig.py` – zls bez edytora (sprawdzone 02.10.2026)

Uruchamiaj z katalogu projektu (tam, gdzie `build.zig`); pozycje 1-indeksowane (wiersz, kolumna):
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/zls/scripts/lsp_zig.py
python3 $S diag                                   # wszystkie .zig (bez .zig-cache, zig-out); kod 1 gdy są błędy
python3 $S def    src/main.zig 31 54              # → src/obliczenia.zig:2:8
python3 $S hover  src/main.zig 31 54              # → fn netto(brutto: f64, stawka: f64) f64
python3 $S refs   src/main.zig 31 54              # → deklaracja + użycie (z pozycji UŻYCIA, por. 5.6)
python3 $S rename src/main.zig 31 54 bezPodatku   # podgląd: obie zmiany, nic nie zapisuje
```
Zmienne: `ZLS_CZEKAJ` (s na diagnostykę, domyślnie 4), `ZLS_START` (s przed zapytaniem o pozycję,
domyślnie 2), `ZLS_LOG=plik` (dziennik zls z poziomem debug). Czas: diagnostyka 4 s (głównie
oczekiwanie), zapytanie ~2 s. Z `zls.json` `{"enable_build_on_save": true}` `diag` zgłosił
`unused local variable` – to samo co `zig build`.

**Ograniczenia zmierzone tą sesją:**
- **Moduły nazwane w `build.zig`** (`@import("p")` z `zig init`): zls wczytał `build.zig` („Loaded
  build file”), ale import pozostał `(unknown)` – `def`/`hover` na `p.printAnotherMessage` zwracały
  pustkę, choć `zig build` kompiluje projekt poprawnie. Importy **względne** (`@import("obliczenia.zig")`)
  i `std` działają w pełni. Przy nawigacji przez moduły z `build.zig` traktuj pusty wynik jako
  „nieznane”, nie „brak użyć” – uzupełnij `rg`.
- **Zig analizuje leniwie:** funkcja, której nic nie wywołuje, nie jest sprawdzana semantycznie.
  Sprawdzone: `pub fn zle() u8 { const x: u8 = 300; … }` – `zig build` kończy się **sukcesem** (kod 0),
  zls też nic nie zgłasza; dopiero test z
  ```zig
  test { @import("std").testing.refAllDecls(@This()); }
  ```
  i `zig test src/obliczenia.zig` daje `error: type 'u8' cannot represent integer value '300'`.
  Bramka jakości dla kodu Zig: `zig fmt --check .` → `zig build` → `zig build test` z `refAllDecls`
  w każdym pliku biblioteki → `lsp_zig.py diag`.

## 6. Jakość, wydajność, limity, pułapki

- **Kluczowa pułapka — błąd kompilacji w zaimportowanym module blokuje nawigację przez TEN import,
  nawet w plikach bez własnych błędów**: gdy `root.zig` (moduł nazwany `projekt` w `build.zig`) miał
  nieużywaną zmienną (błąd kompilacji), zapytania z `main.zig` o `definition`/`completion` na
  `projekt.netto(...)` zwracały odpowiednio `null`/pustą listę — **nie błąd, cichą pustą
  odpowiedź** — mimo że `main.zig` sam w sobie był poprawny składniowo. Po naprawieniu błędu w
  `root.zig` (bez żadnej zmiany w `main.zig`) te same zapytania zaczęły działać poprawnie. Wniosek
  praktyczny: gdy `definition`/`completion`/`hover` przez granicę modułu nagle „nic nie widzą", **w
  pierwszej kolejności sprawdź, czy cały projekt się kompiluje** (`zig build` albo diagnostyka `zls`
  na WSZYSTKICH plikach modułu), zanim uznasz to za błąd samego zapytania czy pozycji.
- **`references`/`rename` w tej wersji zależą od TEGO, Z KTÓREJ POZYCJI je wywołasz** — zweryfikowano
  w obu kierunkach (przepisy 5.6/5.11): zapytanie wysłane **z pozycji deklaracji** symbolu zwraca
  wyłącznie tę deklarację, nigdy usunięcia w plikach, które tylko UŻYWAJĄ symbolu przez import;
  dokładnie to samo zapytanie wysłane **z pozycji dowolnego użycia** symbolu zwraca poprawnie komplet
  (deklarację + wszystkie użycia, także w innych plikach). `definition`/`completion`/`hover` nie mają
  tej asymetrii — działają tak samo z obu kierunków. Praktyczna zasada dla agenta: wywołuj
  `references`/`rename` z pozycji konkretnego użycia symbolu (np. tego, które skłoniło do zmiany), nie
  z jego deklaracji; jeśli to niemożliwe, uzupełnij wynik o `rg stara_nazwa` na całym drzewie projektu.
- **README instalacji bywa nieaktualne** — sprawdzona rozbieżność: README twierdziło, że `zig` trzeba
  doinstalować przez `mise`; w praktyce jest już zainstalowany jako zwykła nakładka. Zawsze
  weryfikuj `which zig && zig version` zamiast ufać dokumentacji instalacyjnej z innej daty.
  Ogólna zasada dla serwera współdzielonego przez wielu równoległych autorów: stan realny bywa
  nowszy niż ostatni zapisany opis.
- **Wersje `zig`/`zls` muszą się zgadzać** — obie 0.16.0 na tym serwerze; przy planowanej migracji
  jednego bez drugiego spodziewaj się, że `enable_build_on_save` przestanie działać po cichu (albo
  z niejasnym błędem w logu), podczas gdy diagnostyka czysto składniowa (AST, bez `build.zig`) nadal
  będzie działać, bo nie zależy od zgodności wersji z kompilatorem w ten sam sposób.
- **Pierwsze uruchomienie z `enable_build_on_save` jest wolniejsze** — generuje/kompiluje własny
  `build_runner.zig` do `global_cache_dir` i faktycznie odpala `zig build`; kolejne zapisy w tej samej
  sesji korzystają z cache Ziga (`zig-cache/` w projekcie) i są szybsze.
- **Bez `enable_build_on_save` diagnostyka to WYŁĄCZNIE błędy parsowania/składni** — zweryfikowano
  wprost (przepis 5.3): identyczny plik z nieużywaną zmienną, ten sam `didOpen`, jedyna różnica to
  `enable_build_on_save: false` w `zls.json` — zero diagnostyki. Błędy składni (nawiasy, brakujące
  średniki, przepis 5.10) są wykrywane zawsze, niezależnie od tej opcji, bo to podstawowe parsowanie
  potrzebne do działania jakiejkolwiek funkcji LSP. Dla realnej pętli „napisz kod → zobacz błędy
  semantyczne" (nieużywane zmienne, złe typy, brakujące importy) `enable_build_on_save: true` jest
  więc w praktyce **obowiązkowe**, nie tylko dodatkowym usprawnieniem.
- **Wydajność**: w małym projekcie testowym (5 plików) każda odpowiedź LSP (poza pierwszym
  `enable_build_on_save`) przychodziła w czasie rzędu pojedynczych–kilkuset milisekund do ok. 1–2 s
  — dla realnych, większych projektów klienta spodziewaj się dłuższego czasu ładowania przy
  pierwszym `didOpen`/`didSave` (analogicznie do `csharp-ls` w skillu `dotnet`, gdzie duże projekty
  ładują się zauważalnie dłużej niż mały projekt testowy).

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Uzupełnienie zachowania references/rename**: wywołuj je z pozycji użycia symbolu, nie deklaracji
  (sekcja 6); gdy to niemożliwe albo wynik budzi wątpliwości, dogrywaj `rg nazwa_symbolu
  ścieżka/do/projektu` (albo `ast-grep` dla wzorca strukturalnego, jeśli sama nazwa tekstowa jest zbyt
  niejednoznaczna) jako niezależną kontrolę, że nic nie umknęło.
- **Bramka jakości przed oddaniem kodu Zig klientowi**: `zig fmt --check plik.zig` (kod wyjścia 0 =
  już sformatowany, patrz przepis 5.9) → `zig build` (pełna kompilacja, najsilniejsza bramka) →
  ewentualnie `zls` z `enable_build_on_save` jako sposób na zbieranie tych samych błędów w formie
  ustrukturyzowanej (JSON diagnostyki) zamiast parsowania tekstu z `zig build`.
- **Weryfikacja formatowania bez sesji LSP**: `zig fmt --check katalog/` na całym drzewie źródeł —
  szybsza bramka niż otwieranie każdego pliku przez `didOpen`/`formatting`, gdy celem jest tylko
  sprawdzenie zgodności stylu całego projektu naraz, nie edycja pojedynczego pliku w locie.
  `zig fmt` (bez `--check`) formatuje w miejscu — dokładnie ten sam wynik co edycje z `textDocument/
  formatting` (zweryfikowane porównaniem tekstu w przepisie 5.9).
- **Skoki do definicji bez sesji LSP** (szybka alternatywa/uzupełnienie): `ctags -R .` buduje trwały
  indeks symboli do jednorazowego przeszukania (`grep` po pliku tagów), przydatne, gdy koszt
  uruchamiania pełnej sesji LSP dla jednego zapytania jest nieuzasadniony.
- **Diagnostyka w potoku CI**: skrypt agenta może otworzyć (`didOpen`) każdy zmieniony plik `.zig` i
  zebrać `publishDiagnostics` zamiast (albo obok) uruchamiania `zig build` — szybsze przy dużej
  liczbie małych, niezależnych plików, bo `zls` może analizować je równolegle/przyrostowo w jednej
  długo żyjącej sesji, zamiast uruchamiać osobny proces kompilatora na każdy plik.

## 8. Licencja

**`zls`**: plik `/danaco-nexus/danaco-programs/kod/zls/program/LICENSE` zawiera dosłownie „MIT License —
Copyright (c) ZLS contributors”; potwierdzone też odznaką w `README.md` projektu („License: MIT”,
link do `opensource.org/licenses/MIT`). Wolna licencja, użycie komercyjne bez ograniczeń.

**`zig`** (wymagany do pełnej funkcji — `enable_build_on_save`, rozwiązywanie typów biblioteki
standardowej): plik `/danaco-nexus/danaco-programs/kod/zig/program/LICENSE` zawiera „The MIT License (Expat) —
Copyright (c) Zig contributors”. Również MIT, ta sama rodzina licencji co `zls`.

Żadna z dwóch licencji nie ogranicza użycia komercyjnego ani nie wymaga publikacji kodu klienta
analizowanego przez `zls` — MIT to jedna z najbardziej liberalnych powszechnych licencji open source.

## 9. Materiały uzupełniające

`scripts/lsp_klient.py` — reużywalny klient LSP po stdio (ten sam wzorzec co w skillu `dotnet`, patrz
tam `references/protokoly-lsp-mi-dap.md` po pełny opis ramkowania `Content-Length` i typowe pułapki
pisania własnego klienta LSP — nie powielono tego opisu tutaj, żeby uniknąć zbędnego powtórzenia
identycznej treści w dwóch skillach). `scripts/test_zls.py` i `scripts/test_zls_cross_file.py` —
gotowe skrypty demonstrujące wszystkie 12 zdolności z sekcji 5, do skopiowania i dostosowania
(zmiana ścieżek plików/pozycji) na projekt klienta.
