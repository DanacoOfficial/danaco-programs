---
name: struktura-rust-i-toml
description: "Analiza struktury skrzyni Rust (cargo-modules — drzewo modułów, graf zależności między nimi, wykrywanie plików niepodpiętych pod drzewo) i formatowanie/walidacja/serwer języka dla plików TOML (taplo — Cargo.toml, pyproject.toml, dowolna konfiguracja TOML). Sięgaj po ten skill, gdy trzeba zrozumieć organizację nieznanej skrzyni Rust przed refaktoryzacją, znaleźć osierocone pliki źródłowe zapomniane po scaleniu gałęzi, narysować graf zależności modułów do przeglądu architektury, albo ujednolicić/zwalidować pliki TOML w projekcie (niekoniecznie Rust — taplo działa z każdym TOML-em). Nie mylić z `depcruise`/`madge` (to samo dla JavaScript/TypeScript) ani z `cargo doc` (dokumentacja API, nie struktura wewnętrzna)."
---

# struktura-rust-i-toml — cargo-modules, taplo

## 1. Do czego to służy i kiedy sięgać

Dwa narzędzia bez wspólnego rdzenia technicznego, ale wspólnego miejsca w codziennej pracy nad
projektem Rust — jedno patrzy **do wewnątrz kodu**, drugie **na konfigurację obok kodu**:

- **`cargo-modules`** — analizuje **skompilowaną strukturę AST** skrzyni Rust (przez `rust-analyzer`
  jako bibliotekę, nie przez proste parsowanie tekstu) i pokazuje: **`structure`** — drzewo modułów/
  typów/funkcji z widocznością (`pub`, `pub(crate)`, `pub(super)`...), **`dependencies`** — graf DOT
  pokazujący, który moduł faktycznie **używa** czego (analiza realnych odwołań w kodzie, nie tylko
  deklaracji `use`), **`orphans`** — pliki `.rs` leżące na dysku w katalogu skrzyni, ale nigdzie nie
  wspomniane żadnym `mod` — klasyczny ślad po nieudanym rebase/scaleniu gałęzi albo zapomnianym
  eksperymencie.
- **`taplo`** — kompletne narzędzie do plików TOML: **formatowanie** (ujednolicenie spacji, cudzysłowów,
  zapisu tabel inline), **walidacja składniowa i semantyczna** (zdublowane klucze, źle zagnieżdżone
  tabele), **ekstrakcja wartości** przez ścieżkę w stylu `jq`, oraz **serwer języka** (LSP) do
  integracji z edytorem/agentem. Mimo nazwy kojarzącej się z Rustem (`Cargo.toml`), działa z
  **każdym** plikiem TOML — `pyproject.toml`, `.taplo.toml`, konfiguracje własnych narzędzi.

**Mocne strony grupy**: `cargo-modules` daje wgląd w architekturę bez czytania tysięcy linii kodu
ręcznie — graf zależności (przepis 3) pokazuje w kilka sekund to, na co przegląd kodu poświęciłby
godziny. `taplo` to jedyne dedykowane narzędzie TOML na serwerze (formattery ogólne jak `prettier`
nie obsługują TOML) — bez niego formatowanie/walidacja `Cargo.toml` odbywałaby się tylko "na oko".

## 2. Kiedy NIE używać i czym zastąpić

- **Graf zależności między pakietami/crate'ami** (nie modułami wewnątrz jednej skrzyni) → to inny
  poziom analizy, `cargo-modules` pokazuje wnętrze **jednej** skrzyni; do zależności między crate'ami
  w workspace lepszy `cargo tree`.
- **Wykrywanie martwego (nieużywanego) kodu wewnątrz modułów** (nie całych nieosiągniętych plików)
  → `cargo build`/`clippy` z ostrzeżeniami `dead_code` — `cargo-modules orphans` łapie tylko **pliki**
  niepodpięte pod drzewo, nie martwe funkcje wewnątrz podpiętych plików.
- **Formatowanie samego kodu Rust** (nie plików TOML) → `cargo fmt`/`rustfmt` — osobne narzędzie,
  zupełnie inna gramatyka.
- **Formatowanie JSON/YAML/innych formatów konfiguracji** → `taplo` obsługuje **wyłącznie** TOML;
  do JSON `jq`/`prettier`, do YAML `yq`/`prettier`.
- **Graf zależności modułów JavaScript/TypeScript** (odpowiednik konceptualny dla innego języka)
  → `depcruise` (dependency-cruiser)/`madge` — inny ekosystem, ten sam pomysł.

## 3. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja potwierdzona |
|---|---|---|
| `cargo-modules` | `/danaco-nexus/danaco-programs/bin/cargo-modules` | 0.27.0 |
| `taplo` | `/danaco-nexus/danaco-programs/bin/taplo` | 0.10.0 |

`cargo-modules` to podkomenda cargo (`cargo modules ...` też działa, jeśli wywołane przez `cargo` z
PATH zawierającym `/danaco-nexus/danaco-programs/kod/rust/cargo/bin`) — w tej partii testowane bezpośrednio jako
`cargo-modules SUBKOMENDA`, co działa identycznie i nie wymaga aktywnego kontekstu `cargo`. Wymaga
uruchomienia **wewnątrz** katalogu skrzyni (obok `Cargo.toml`) albo `--manifest-path` wskazującego na
niego wprost. Analiza korzysta z tego samego silnika co `rust-analyzer` — pierwsze uruchomienie na
nowej/dużej skrzyni może chwilę trwać (budowa indeksu semantycznego), kolejne są szybsze.

`taplo` nie wymaga żadnego kontekstu — działa na pojedynczych plikach albo wzorcach glob, bez
potrzeby bycia w konkretnym katalogu.

Oba działają w pełni na CPU, bez okna, bez sieci. Dla skrzyni testowej w tym skillu (4 pliki `.rs`,
kilkanaście linii) każda operacja `cargo-modules` zamknęła się w pojedynczych sekundach; dla dużych,
rzeczywistych skrzyń (tysiące linii, wiele zależności zewnętrznych) pierwsza analiza może zająć
dłużej — nie jest to jednak operacja klasy "ciężki proces" (nie trzeba `flock`/`nice`/`ionice`), bo
nie kompiluje kodu do postaci wykonywalnej, tylko buduje reprezentację semantyczną do analizy.

## 4. Przegląd opcji istotnych w praktyce

### 4.1 cargo-modules — wspólne dla wszystkich trzech podkomend

`--lib` (analizuj tylko bibliotekę pakietu) / `--bin NAZWA` (konkretny plik wykonywalny) — **jedno z
nich zwykle konieczne**, inaczej cargo-modules może nie wiedzieć, który cel analizować w pakiecie z
wieloma targetami. `-p`/`--package` (w workspace z wieloma pakietami). `--manifest-path` (gdy nie
jesteś w katalogu skrzyni). `--features`/`--all-features`/`--no-default-features` (analiza zależna od
aktywnych cech — moduł schowany za `#[cfg(feature = "x")]` pojawi się w drzewie tylko z odpowiednią
flagą). `--focus-on ŚCIEŻKA` (zawęź drzewo/graf do konkretnej gałęzi modułów zamiast całej skrzyni —
nieocenione w dużym projekcie). `--max-depth N` (ogranicz głębokość, podobnie przydatne dla dużych
drzew). `--cfg-test` (uwzględnij kod widoczny tylko przy `cargo test`, np. moduły `#[cfg(test)]`).

### 4.2 cargo-modules structure/dependencies — filtry treści

`--no-fns`/`--no-traits`/`--no-types` (structure) i odpowiedniki `--no-modules`/`--no-owns`/
`--no-uses`/`--no-externs`/`--no-sysroot` (dependencies) — każdy typ węzła/krawędzi osobno wyłączalny;
`--no-sysroot` niemal zawsze warto dodać (bez tego graf wypełnia się węzłami `std`/`core`, przesłaniając
własny kod). `--no-private`/`--no-pub-crate`/`--no-pub-super`/`--no-pub-module NAZWA` (dependencies) —
filtrowanie po widoczności, przydatne do pytania "jak wygląda **publiczne** API tej skrzyni bez
szczegółów wewnętrznych". `--acyclic` (dependencies) — każe narzędziu wymagać grafu bez cykli
(przydatne jako bramka architektoniczna: cykl między modułami to zwykle sygnał złego podziału).
`--layout`/`--splines` — parametry układu Graphviz w wygenerowanym DOT (`neato` domyślnie, `dot` dla
układu hierarchicznego czytelniejszego przy drzewiastych strukturach — przepis 6).

### 4.3 taplo — polecenia

`format` (alias `fmt`) — formatuje w miejscu (albo na stdout dla `-`); `-c`/`--config` wskazuje
`.taplo.toml` inny niż domyślny. `lint` (aliasy `check`/`validate`) — sprawdza składnię **i**
semantykę (zdublowane klucze, błędna struktura zagnieżdżenia) bez modyfikacji pliku. `get PATTERN`
— ekstrakcja wartości ścieżką w stylu `jq` (`tabela.klucz`, `tabela.tablica[0]`, `tabela.tablica[*].pole`,
glob `zaleznosci.pakiet-*.version`) — szybszy niż pisanie własnego parsera TOML do jednorazowego
odczytu wartości w skrypcie. `lsp stdio` — serwer języka po standardowym wejściu/wyjściu (integracja
edytor/agent). `config default`/`config schema` — miały pokazywać domyślną konfigurację/schemat JSON
(w testach do tego skilla `config default` nie wypisał nic w tej wersji — patrz pułapki, sekcja 6).
`toml-test` — tryb zgodności ze standardowym zestawem testów `toml-test` (dla autorów **innych**
parserów TOML, poza zakresem codziennej pracy agenta). `completions` — generuje skrypt uzupełniania
dla powłoki (bash/zsh/fish/itd.).

## 5. Przepisy krok po kroku (przetestowane na ns341156, 2026-09-28)

Skrzynia testowa `sklep-demo` (moduły `uzytkownicy`, `zamowienia` — celowo zależny od `uzytkownicy` —
`pomoce` prywatny, plus `src/nieuzywany.rs` celowo niepodpięty). Źródła w `proby/`, pełny log w
`proby/log-przebieg.txt`.

### cargo-modules (6 przepisów)

**1. Drzewo struktury całej biblioteki**
```bash
cargo-modules structure --lib
```
Wynik: pełne drzewo z widocznością każdego elementu (`crate sklep`, `mod pomoce: pub(crate)`,
`mod uzytkownicy: pub` → `struct Uzytkownik: pub`, `fn znajdz: pub`, itd.) — kolorowane ANSI w
terminalu; przy zapisie do pliku dodaj `--colors never` (opcja globalna) dla czystego tekstu.

**2. Drzewo bez funkcji — sama struktura modułów i typów**
```bash
cargo-modules structure --lib --no-fns
```
Wynik: to samo drzewo, ale bez węzłów funkcji — szybki przegląd "z czego składa się ta skrzynia" bez
szumu nazw metod, dobre pierwsze spojrzenie na nieznany projekt przed szczegółowym czytaniem.

**3. Pełny graf zależności (DOT)**
```bash
cargo-modules dependencies --lib --no-sysroot --no-uses
```
Wynik: kompletny graf DOT z węzłami wszystkich elementów i krawędziami `owns` (przynależność
hierarchiczna) — gotowy do wklejenia w narzędzie Graphviz.

**4. Graf tylko realnych zależności między modułami (bez szumu)**
```bash
cargo-modules dependencies --lib --no-sysroot --no-externs --no-traits --no-fns
```
Wynik: krawędź `"sklep::zamowienia" -> "sklep::uzytkownicy::Uzytkownik" [label="uses"]` — **dokładnie**
zależność celowo zaszyta w kodzie (`zamowienia.rs` używa `Uzytkownik` z `uzytkownicy.rs`). To
potwierdza, że `cargo-modules` analizuje **realne użycie** (typy w sygnaturach, wywołania), nie tylko
parsuje linie `use` tekstowo — wykryłby tę samą zależność, nawet gdyby `use` był w innej, mniej
oczywistej formie (pełna ścieżka bez `use` w ogóle, re-eksport itd.).

**5. Wykrycie osieroconego pliku**
```bash
cargo-modules orphans --lib
```
Wynik: `1 orphans found`, `warning: orphaned module 'nieuzywany' at src/nieuzywany.rs`, z gotową
podpowiedzią naprawy (`help: consider loading... | mod nieuzywany;`), **kod wyjścia `1`**.

**PUŁAPKA POTWIERDZONA TESTEM**: `cargo-modules orphans --lib --deny` daje **identyczny kod wyjścia
`1`** co bez `--deny` — jedyna różnica to etykieta w logu (`error` zamiast `warning`). `--deny` **nie
jest** przełącznikiem włączającym bramkę CI (ta działa domyślnie) — to tylko kosmetyka komunikatu.
Nie pisz logiki `if [ z --deny ] then exit 1` w skrypcie agenta — sam kod wyjścia `orphans` już to
robi.

**6. Renderowanie grafu do obrazu**
```bash
cargo-modules dependencies --lib --no-sysroot --layout dot > graf.dot
dot -Tpng graf.dot -o graf.png
```
Wynik: `graf.png` (66 KB) poprawnie utworzony, mimo ostrzeżeń Graphviz na stderr (`Warning: flat edge
between adjacent nodes...`, `Error: lost ... edge` — dotyczą tylko kosmetyki rysowania krawędzi
między sąsiadującymi węzłami w kształcie "record", nie treści danych). **Sprawdzaj istnienie i
rozmiar pliku wynikowego, nie tylko brak słowa "Error" na stderr** — tu komunikat zawierający
dosłownie "Error" nie oznaczał niepowodzenia całej operacji.

### taplo (6 przepisów)

**7. Formatowanie w miejscu**
```bash
taplo format messy.toml
```
Wejście (`proby/messy.toml`) miało niespójne spacje wokół `=`, wcięcia, tabelę inline bez spacji
wewnątrz `{}`. Wynik: `name="nexus-demo"` → `name = "nexus-demo"`, `serde={version="1.0",...}` →
`serde = { version = "1.0", features = ["derive"] }` — plik zmodyfikowany **w miejscu**, kod
wyjścia `0`.

**8. Walidacja poprawnego pliku**
```bash
taplo lint messy.toml
```
Wynik: brak błędów, kod wyjścia `0` — dobra bramka `pre-commit` dla `Cargo.toml`/`.taplo.toml` przed
commitem.

**9. Walidacja pliku z błędem semantycznym**
```bash
taplo lint zly.toml    # [package] z dwoma "name =" pod rząd
```
Wynik: `error: conflicting keys`, precyzyjne wskazanie **obu** miejsc (`duplicate found here` przy
pierwszym, `duplicate key` przy drugim), kod wyjścia `1`. Czytelniejsze niż wiele parserów TOML w
bibliotekach programistycznych, które przy zdublowanym kluczu czasem po cichu biorą ostatnią wartość.

**10. Ekstrakcja wartości ścieżką**
```bash
taplo get -f messy.toml "dependencies.serde.version"   # -> 1.0
taplo get -f messy.toml "package.authors[0]"            # -> Danaco
```
Wynik: dokładne wartości bez pisania własnego parsera — przydatne w skrypcie agenta czytającym jedno
pole z `Cargo.toml`/`pyproject.toml` (np. numer wersji przed automatycznym tagiem wydania).

**11. Domyślna konfiguracja — obserwacja graniczna**
```bash
taplo config default
```
Wynik: **całkowicie puste wyjście** (brak treści, brak błędu, kod wyjścia bez sygnału problemu) w tej
zainstalowanej wersji. Nie polegaj na tym poleceniu jako źródle szablonu `.taplo.toml` — napisz plik
ręcznie na podstawie dokumentacji (`taplo.tomllang.org`) albo `taplo config schema` (schemat JSON,
nie testowane osobno w tej partii, ale wg dokumentacji powinno działać niezależnie od `default`).

**12. Serwer języka — sprawdzenie startu**
```bash
echo "" | timeout 3 taplo lsp stdio
```
Wynik: proces zarejestrował 5 handlerów (`initialize`, `textDocument/foldingRange`,
`textDocument/documentSymbol`, `textDocument/formatting`, `textDocument/completion`) i **zakończył
się sam z kodem `0`** po zamknięciu stdin (EOF) — nie trzeba było czekać na `timeout`. To szybki,
tani sposób sprawdzenia "czy LSP w ogóle startuje poprawnie" bez pisania pełnej sesji JSON-RPC —
przydatne jako test dymny przy diagnozowaniu integracji edytora/agenta z tym serwerem języka.

**13. Filtrowanie po widoczności — tylko publiczne API skrzyni**
```bash
cargo-modules dependencies --lib --no-sysroot --no-private --no-pub-crate --no-pub-super
```
Wynik: węzeł **kontenera** `"sklep::pomoce"` (sam moduł, oznaczony `pub(crate)`) znika z grafu — ale
funkcja `"sklep::pomoce::zapisz_log"` (sama w sobie `pub fn`) **zostaje**, teraz jako element wprost
"posiadany" (`owns`) przez korzeń `sklep`, z zachowanymi krawędziami `uses` od `uzytkownicy`/
`zamowienia`. Wniosek praktyczny: filtry widoczności w `cargo-modules` działają **węzeł po węźle**,
nie „całą gałęzią” — element `pub` wewnątrz `pub(crate)` modułu przetrwa filtrowanie, nawet gdy jego
bezpośredni kontener zniknie. Przy przeglądzie "co jest prawdziwie prywatne" nie wystarczy spojrzeć na
widoczność samego modułu — trzeba sprawdzić też widoczność elementów w środku.

**14. `--focus-on` — zawężenie do jednej gałęzi w większym projekcie**
```bash
cargo-modules structure --lib --focus-on "sklep::zamowienia::*"
```
Wynik: drzewo ograniczone do modułu `zamowienia` i jego zawartości (`struct Zamowienie`, `fn utworz`)
— pozostałe moduły znikają z drzewa całkowicie.

**PUŁAPKA POTWIERDZONA TESTEM**: `--focus-on "zamowienia::*"` (bez nazwy skrzyni na początku) kończy
się błędem `Error: no items found matching use tree "zamowienia::*"` — wzorzec **musi** zaczynać się
od nazwy skrzyni (`sklep::zamowienia::*`) albo słowa kluczowego `crate::` (`crate::zamowienia::*`,
też potwierdzone działające); sam bare-name modułu bez żadnego z tych dwóch prefiksów nie zadziała,
niezależnie od tego, czy dodasz `::*` na końcu, czy nie. Na realnej skrzyni z dziesiątkami modułów
`--focus-on` (z poprawnym prefiksem) to jedyny praktyczny sposób zadania pytania "jak zbudowany jest
**konkretnie** ten jeden podsystem", zamiast przewijać drzewo całej skrzyni w poszukiwaniu
interesującego fragmentu.

## 5a. Architektura modułów i kontrola manifestów — przepisy z decyzjami (sprawdzone 01.10.2026)

**Zasada warstw:** moduły domenowe (`domena`) nie zależą od infrastruktury (`infra`: baza, HTTP,
pliki); infrastruktura implementuje cechy (`trait`) zdefiniowane w domenie. cargo-modules pokazuje
rzeczywiste krawędzie `uses`, więc da się to sprawdzać maszynowo.

**Przepis 15 — zależności między warstwami (krawędzie modułów najwyższego poziomu).**
Skrzynia `sklep`: `domena::zamowienie` używa `infra::baza::Baza`, a `infra::baza` zwraca
`domena::zamowienie::Zamowienie` (cykl).
```bash
cargo-modules dependencies --lib --no-externs --no-sysroot --no-fns --no-owns 2>/dev/null \
  | grep -- '->' | sed -E 's/^\s*"([^"]+)" -> "([^"]+)".*/\1 \2/' \
  | awk '{split($1,a,"::"); split($2,b,"::"); if (a[2]!=b[2]) print a[2] " -> " b[2]}' | sort | uniq -c
```
Wynik: `1 domena -> infra`, `2 infra -> domena` — naruszenie warstw i cykl. Po przeniesieniu
kontraktu do domeny (`pub trait Repozytorium { fn zapisz(&self, id: u32) -> bool; }`,
`zapisz(z, r: &impl Repozytorium)`; `impl Repozytorium for Baza` w `infra`) ten sam potok daje
tylko `3 infra -> domena`. W CI: `grep -q 'domena -> infra' && exit 1`.

**Pułapka `--acyclic`:** `cargo-modules dependencies … --no-types --no-fns --acyclic` zwrócił kod 1,
ale wskazał „cykl” `Baza` ↔ `Baza::zapisz` (metoda odwołująca się do własnego typu) zamiast
prawdziwego cyklu `domena` ↔ `infra` — opcja ocenia graf przed filtrami. Do kontroli architektury
używaj własnej reguły na krawędziach (wyżej), `--acyclic` traktuj jako wskazówkę.

**Przepis 16 — osierocone pliki jako bramka.**
```bash
cargo-modules orphans --lib; echo $?   # No orphans found. → 0
touch src/domena/stary.rs
cargo-modules orphans --lib; echo $?   # Error: Found 1 orphans in crate 'sklep' → 1
```
Plik `.rs` bez `mod` nie jest kompilowany ani testowany — kod „martwy po cichu” po refaktoryzacji.

**Przepis 17 — kontrola formatu i schematu plików TOML.**
```bash
taplo fmt --check plik.toml; echo $?      # 1, gdy plik nie jest sformatowany
taplo lint --schema file://$PWD/schemat.json Cargo.toml; echo $?
```
Schemat lokalny (fragment): `"edition": {"enum": ["2015","2018","2021","2024"]}`. Dla
`edition = 2024` (liczba zamiast napisu) wynik: `error: 2024 is not one of ["2015","2018","2021",
"2024"]` ze wskazaniem `Cargo.toml:4:11`, kod 1; po poprawie kod 0. Katalog schematów z internetu
(`taplo lint --default-schema-catalogs`) **nie działa** z taplo 0.10 (`failed to load schema
catalog: … did not match any variant of untagged enum SchemaCatalog`) — trzymaj schematy lokalnie
w repozytorium.

## 6. Jakość, wydajność, limity, typowe pułapki

- **Wydajność potwierdzona**: wszystkie operacje `cargo-modules` na 4-plikowej skrzyni — pojedyncze
  sekundy (dominuje jednorazowy koszt budowy indeksu semantycznego, nie rozmiar wyniku); `taplo` na
  pojedynczych plikach — poniżej sekundy każda operacja. Dla realnej, dużej skrzyni (dziesiątki
  tysięcy linii, wiele zależności) spodziewaj się dłuższego pierwszego `cargo-modules` (budowa
  indeksu porównywalna z otwarciem projektu w `rust-analyzer`) — nie jest to jednak kompilacja, więc
  nie skaluje się tak źle jak `cargo build` pełnego release.
- **PUŁAPKA `--deny` w `orphans`** (przepis 5): nie zmienia kodu wyjścia, tylko etykietę komunikatu.
  Potwierdzone bezpośrednim porównaniem obu wywołań.
- **PUŁAPKA "Error" na stderr Graphviza bez faktycznej awarii** (przepis 6): `dot` potrafi wypisać
  linię zaczynającą się od `Error:` dotyczącą **rysowania** jednej krawędzi, a mimo to zapisać
  poprawny plik wynikowy. Zawsze weryfikuj **plik wyjściowy** (istnienie, rozmiar > 0, ewentualnie
  `identify`/`magick identify` na PNG), nie samą obecność słowa "Error" w logu.
- **PUŁAPKA pustego `taplo config default`** (przepis 11): brak treści i brak błędu jednocześnie —
  łatwo błędnie zinterpretować jako "polecenie nic nie robi, bo już jest OK" zamiast "ta funkcja nie
  działa jak opisano w tej wersji".
- **Pułapka braku `--lib`/`--bin`**: w pakiecie z więcej niż jednym targetem (biblioteka + binarka),
  pominięcie obu flag może dać niejednoznaczny wynik albo błąd wyboru celu — zawsze jawnie wskazuj,
  co analizujesz.
- **Pułapka `--no-sysroot` pominiętego**: bez tej flagi graf `dependencies` wypełnia się węzłami
  `std`/`core`/`alloc`, co przy nawet małej skrzyni potrafi zdominować wizualnie własny kod — dodawaj
  ją niemal zawsze, chyba że świadomie analizujesz zależność od konkretnej części biblioteki
  standardowej.
- **Jakość na poziomie studia**: przy przeglądzie architektury dla zespołu/klienta generuj graf
  **dwustopniowo** — najpierw pełny (przepis 3) do własnej orientacji, potem świadomie odfiltrowany
  (przepis 4, tylko `uses`/`owns` własnego kodu, bez `externs`/`traits`/`fns`) do prezentacji, gdzie
  liczy się czytelność, nie kompletność.
- **Limit `cargo-modules`**: analizuje jedną skrzynię na raz (parametr `-p` wybiera pakiet w
  workspace, ale graf nie przekracza granicy skrzyni) — do zależności **między** crate'ami w dużym
  workspace potrzebny `cargo tree` albo osobna analiza per pakiet.
- **Limit `taplo`**: czysto składniowo-semantyczna walidacja TOML — nie sprawdza, czy wartości mają
  sens **biznesowy** (np. czy numer wersji w `Cargo.toml` jest zgodny z tagiem gita) — to zostaje po
  stronie własnego skryptu/CI.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`cargo-modules dependencies` → `dot`/`graphviz`**: standardowy łańcuch do wizualizacji (przepis
  6); dla bardzo dużych grafów rozważ `--layout dot` (hierarchiczny, czytelniejszy dla drzewiastych
  zależności) zamiast domyślnego `neato`.
- **`cargo-modules orphans` → CI/pre-commit**: kod wyjścia `1` przy znalezieniu choć jednego orphan —
  gotowa bramka wpinalna w `lefthook.yml` obok `cargo fmt --check`/`cargo clippy`.
- **`taplo format`/`taplo lint` → `lefthook`**: analogicznie do `reuse lint` (skill
  `zgodnosc-licencyjna-kodu`) — tanie, warte wpięcia jako krok `pre-commit` dla każdego repozytorium
  z plikami TOML, nie tylko projektów Rust.
- **`taplo get` → skrypty release'owe**: wyciągnięcie numeru wersji z `Cargo.toml`
  (`taplo get -f Cargo.toml package.version`) do automatycznego tagowania/publikacji bez pisania
  własnego parsera TOML w bashu (co zwykle kończy się kruchym `grep`/`sed` na pierwszej napotkanej
  linii z `version`).
- **Weryfikacja wyniku dla agenta**: `cargo-modules orphans` — kod wyjścia `0`/`1` bez potrzeby
  parsowania tekstu; `cargo-modules dependencies --acyclic` — kod wyjścia niezerowy, jeśli graf
  zawiera cykl (bramka architektoniczna: "moduły A i B nie powinny zależeć od siebie nawzajem");
  `taplo lint` — kod wyjścia `0`/`1`, komunikat na stderr ze współrzędnymi błędu (`wiersz:kolumna`)
  gotowymi do wskazania w raporcie bez dodatkowego parsowania.

- **Pułapka `--focus-on` bez prefiksu** (przepis 14): błąd komunikatu (`no items found matching use
  tree`) brzmi jak "taki moduł nie istnieje", a w rzeczywistości oznacza tylko "wzorzec ścieżki jest
  niekompletny" — zanim uznasz, że nazwa modułu jest błędna, spróbuj dodać nazwę skrzyni albo
  `crate::` na początku wzorca.

## 8. Licencja

`cargo-modules` — MIT OR Apache-2.0 (podwójna licencja, typowa dla ekosystemu Rust) — bez ograniczeń
użycia komercyjnego. `taplo` — MIT — bez ograniczeń. Oba w pełni open source, bez modeli AI ani
danych z osobną licencją.
