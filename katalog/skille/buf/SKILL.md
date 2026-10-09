---
name: buf
description: "Narzędzie do Protocol Buffers (buf 1.73.0) — lint (reguły stylu i spójności API), wykrywanie zmian łamiących zgodność (breaking change detection) między wersjami schematu, formatowanie, budowa obrazu, konwersja komunikatów i generowanie kodu z plików .proto. Sięgaj po ten skill przy „sprawdź plik .proto pod kątem stylu\", „czy ta zmiana API Protobuf złamie klientów\", „sformatuj/zbuduj definicje Protobuf\", „wygeneruj kod z .proto\", „konwertuj komunikat proto na JSON\". Standardowe narzędzie dla projektu używającego gRPC/Protocol Buffers jako kontraktu API. UWAGA: `buf generate` wymaga wtyczek `protoc-gen-*`, których na serwerze brak w PATH (sekcja 8)."
---

# buf — lint, breaking-change detection i budowa Protocol Buffers

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`buf` (wersja 1.73.0) to następca surowego `protoc` do pracy z plikami `.proto`: dodaje to, czego brak
w samym kompilatorze Google — lintowanie stylu i spójności API, WYKRYWANIE ZMIAN łamiących zgodność
wsteczną między wersjami schematu, formatowanie i wygodne zarządzanie zależnościami (przez `buf.yaml`/
rejestr BSR). Sięgaj po niego zawsze, gdy projekt Danaco definiuje kontrakt API przez Protocol Buffers/
gRPC — `buf lint` + `buf breaking` to standardowa bramka jakości takiego kontraktu, analogiczna do tego,
czym `kontrakt-zrodlo-prawdy` jest dla wewnętrznego API Danaco Console (`shared/contract.json`).

**Mocne strony (zweryfikowane):**
- **`buf breaking`** — porównuje bieżące `.proto` z poprzednią wersją (katalog, tag/branch git, obraz)
  i wypisuje DOKŁADNIE, co złamałoby klientów (zweryfikowano: wykrył usunięcie pola „nazwa" nr 2).
- **`buf lint`** — reguły stylu poza `protoc`: nazewnictwo, struktura katalogów zgodna z pakietem,
  wersjonowanie (zweryfikowano: realne uwagi o sufiksie „Service" i nazwach RPC request/response).
- **`buf build`/`format`/`convert`/`stats`/`ls-files`** — budowa obrazu, formatowanie, konwersja
  komunikatów (binpb↔JSON↔text), statystyki (wszystkie zweryfikowane).

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- **Generowanie kodu (`buf generate`)** wymaga wtyczek `protoc-gen-*`, których BRAK w PATH (sekcja 8) —
  bez zainstalowania wtyczki albo sieci (wtyczki zdalne BSR) generowanie się nie uda.
- **Wewnętrzny kontrakt Danaco Console** (Go↔TS) — to `shared/contract.json` i skill
  `kontrakt-zrodlo-prawdy`, nie Protobuf; `buf` dla API opartego NA Protobuf/gRPC.
- **Sam kompilator `.proto` do jednego pliku** — `protoc` (obecny), gdy nie potrzeba lint/breaking.
- **Bramka jakości kodu ogólnie** — `bramka` (Rust/Go/Python/JS) NIE obejmuje `.proto`; kontrakt proto
  pilnuje `buf lint`+`buf breaking` (sekcja 6).

## 2. Ścieżki na serwerze

| Element | Ścieżka |
|---|---|
| `buf` | nakładka `/danaco-nexus/danaco-programs/bin/buf` (`sh`: `exec /danaco-nexus/danaco-programs/kod/buf/program/bin/buf "$@"`) |
| Wersja | 1.73.0 (`buf --version`) |
| `protoc` | w PATH (surowy kompilator); wtyczki `protoc-gen-go` itd. — BRAK |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, dział `kod` |
| Uzupełnienie | `references/wzorce-produkcyjne.md` |

Praca bez okna, CPU. Sieć potrzebna tylko dla rejestru BSR (`push`/zdalne wtyczki/`dep`) — lint/build/
breaking/format/convert działają w pełni lokalnie.

## 3. Pliki tymczasowe, cache i konfiguracja (`buf.yaml` v2)

- **Konfiguracja projektu to `buf.yaml`** (wersja v2): `modules` (ścieżki z proto), `lint.use`
  (kategorie reguł), `breaking.use` (kategorie zgodności). `buf.gen.yaml` konfiguruje generowanie.
- Obrazy (`buf build -o obraz.binpb`), wyniki konwersji i eksporty kieruj do **`$TMPDIR`** =
  `/danaco-nexus/danaco-cache/konta/admin/tmp`; NIGDY do `~` (0750) ani `/danaco-nexus/danaco-programs`. Źródła `.proto` żyją
  w repozytorium projektu.
- **`buf breaking --against .git#branch=main`** czyta stan z gita bez tworzenia kopii — nie zaśmieca
  katalogu; do porównania z osobnym katalogiem/obrazem podaj ścieżkę/plik.
- Brak istotnej pamięci podręcznej lokalnej poza cache zależności BSR (gdy używasz `dep`); w środowisku
  offline nie polegaj na pobieraniu zależności.

## 4. Przegląd poleceń

`lint` (reguły stylu/spójności), `breaking` (zmiany łamiące zgodność, `--against`), `build` (obraz
`.binpb`), `format` (`-w` zapisz, `-d` diff), `convert` (binpb↔JSON↔text, `--type`), `generate`
(kod przez wtyczki — patrz sekcja 8), `export` (wyeksportuj proto z zależnościami), `ls-files`,
`stats`, `config` (`ls-lint-rules`/`ls-breaking-rules` — lista reguł i kategorii), `dep` (zależności),
`push`/`registry` (BSR — sieć), `curl` (wywołanie RPC), `convert`, `lsp` (serwer języka dla edytora),
`beta` (niestabilne). Flagi globalne: `--debug`, `--log-format`, `--timeout`, `--help-tree`.

Kategorie reguł (od najłagodniejszej): `MINIMAL` ⊂ `BASIC` ⊂ `STANDARD` (lint); `WIRE` ⊂ `WIRE_JSON` ⊂
`PACKAGE` ⊂ `FILE` (breaking — od poziomu bajtów po poziom pliku). `buf config ls-lint-rules` /
`ls-breaking-rules` pokazuje reguły i ich kategorie.

## 5. Przepisy krok po kroku (przetestowane)

Przed pracą: `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`. Próby: `$TMPDIR/buf/` z `buf.yaml` v2.

### Przepis 1 — lint (styl i spójność API) — ZWERYFIKOWANE
```bash
buf lint
```
Zweryfikowano realne uwagi, np. `Service name "Uslugi" should be suffixed with "Service"`, `RPC request
type "Klient" should be named "PobierzRequest"`. `buf lint` egzekwuje konwencje, które utrzymują API
spójne i przewidywalne dla klientów — uruchamiaj przed każdym commitem `.proto`. Kod wyjścia ≠ 0 przy
naruszeniach — nadaje się na bramkę.

### Przepis 2 — build (obraz Protobuf) — ZWERYFIKOWANE
```bash
buf build -o obraz.binpb
```
Zweryfikowano (obraz 403 B). `build` kompiluje `.proto` do jednego, samowystarczalnego obrazu binarnego
(FileDescriptorSet z zależnościami) — sprawdza poprawność składni i typów, i daje artefakt do
`breaking`/`generate`/`convert`. Pierwszy test „czy proto w ogóle się kompiluje".

### Przepis 3 — breaking change detection (`--against`) — ZWERYFIKOWANE
```bash
buf breaking --against stara/                 # porównaj z katalogiem poprzedniej wersji
buf breaking --against .git#branch=main       # porównaj z gałęzią main w git (bez kopii)
```
Zweryfikowano: po zmianie numeru pola `buf breaking --against stara/` zgłosił `Previously present field
"2" with name "nazwa" on message "Klient" was deleted.` To NAJWAŻNIEJSZA funkcja buf — chroni istniejących
klientów przed niezauważoną niezgodnością. `--against .git#branch=main` porównuje z gałęzią bazową bez
ręcznego kopiowania starej wersji. Zakres sprawdzania steruje `breaking.use` (FILE/PACKAGE/WIRE, sekcja 5b).

### Przepis 4 — formatowanie (`format`) — ZWERYFIKOWANE
```bash
buf format -d                     # pokaż diff (co by zmienił)
buf format -w                     # zapisz zmiany w miejscu
```
Zweryfikowano `-d` (diff). `-w` zapisuje sformatowane pliki. Spójny format `.proto` w całym projekcie
bez ręcznego dbania o wcięcia/kolejność — jak `gofmt`/`prettier`, ale dla Protobuf. Wpina się w
pre-commit obok `lint`.

### Przepis 5 — konwersja komunikatu (binpb↔JSON↔text) — ZWERYFIKOWANE
```bash
printf '{"id":"1","nazwa":"Danaco"}' | \
  buf convert proto/danaco/v1/usluga.proto --type danaco.v1.Klient \
  --from -#format=json --to -#format=json
```
Zweryfikowano round-trip JSON. `convert` tłumaczy komunikat między formatami (binarny wire, JSON, text)
wg schematu — do inspekcji zapisanych komunikatów, debugowania, testów. `--type` wskazuje typ komunikatu,
`--from`/`--to` z sufiksem `#format=` określa formaty.

### Przepis 6 — reguły i statystyki (`config`/`stats`/`ls-files`) — ZWERYFIKOWANE
```bash
buf config ls-lint-rules          # lista reguł lint z kategoriami (MINIMAL/BASIC/STANDARD)
buf config ls-breaking-rules      # lista reguł breaking
buf stats                          # Files/Types/Packages/Messages
buf ls-files                       # lista plików proto w module
```
Zweryfikowano `ls-lint-rules` (np. `PACKAGE_DEFINED ... STANDARD`), `stats` (Files 1, Types 2, Packages 1),
`ls-files`. `config ls-*` pokazuje, co dana kategoria egzekwuje — pomaga świadomie wybrać `lint.use`/
`breaking.use` w `buf.yaml`.

### Przepis 7 — bramka kontraktu proto (lint + breaking) — ZWERYFIKOWANE (wzorzec)
```bash
buf lint && buf breaking --against .git#branch=main
echo "kod: $?"
```
Wzorzec z rejestru: lint (styl) + breaking (zgodność) jednym łańcuchem. Niezerowy kod = wstrzymaj
scalenie/wdrożenie. To bramka kontraktu API Protobuf — analogiczna do walidacji `shared/contract.json`
w `kontrakt-zrodlo-prawdy`. Sprawdzaj `$?` bezpośrednio (nie po potoku).

### Przepis 8 — generowanie kodu — OGRANICZENIE (brak wtyczek)
```bash
buf generate            # Failure: plugin protoc-gen-go: executable file not found in $PATH
```
**Zweryfikowana blokada:** `buf generate` z lokalnymi wtyczkami (`buf.gen.yaml` → `local: protoc-gen-go`)
PADA, bo `protoc-gen-*` nie ma w PATH. Aby generować kod, trzeba albo zainstalować wtyczkę (`protoc-gen-go`
itd.), albo użyć wtyczek ZDALNYCH BSR (`remote: buf.build/...` — wymaga sieci). Bez tego generowanie na
serwerze offline się nie powiedzie — lint/build/breaking/format/convert działają, generate NIE.

### Przepis 9 — eksport proto z zależnościami (`export`) — WZORZEC
```bash
buf export . -o "$TMPDIR/eksport"
```
`export` kopiuje pliki `.proto` (z rozwiązanymi zależnościami) do katalogu — do przekazania schematu
innemu narzędziu/zespołowi albo zbudowania samowystarczalnego zestawu. Wynik do `$TMPDIR`.

### Przepis 10 — wywołanie RPC (`buf curl`) — WZORZEC
```bash
buf curl --schema . --data '{"id":"1"}' https://host/danaco.v1.Uslugi/Pobierz
```
`buf curl` wywołuje endpoint gRPC/Connect „jak cURL", używając schematu z `.proto` do zakodowania/
zdekodowania. Do szybkiego testu działającej usługi bez pisania klienta. Wymaga sieci do docelowego hosta.

## 5a. Konfiguracja `buf.yaml` v2 i kategorie lint (jak to działa)

`buf.yaml` (wersja v2) opisuje moduł(y) proto i reguły. `modules` wskazuje katalogi ze źródłami (`path:
proto`), `lint.use` i `breaking.use` wybierają KATEGORIE reguł zamiast wyliczać dziesiątki pojedynczych.
Lint ma trzy zagnieżdżone kategorie: `MINIMAL` (najważniejsze: pakiet zdefiniowany, katalog zgodny z
pakietem, brak cykli importów), `BASIC` (MINIMAL + konwencje nazewnictwa), `STANDARD` (BASIC + wymogi
wersjonowania pakietu i sufiksów usług/RPC — to domyślna, najbogatsza). Wybierając `STANDARD` dostajesz
komplet dobrych praktyk; jeśli któraś reguła przeszkadza w konkretnym projekcie, wyłączasz ją punktowo
(`lint.except`), zamiast schodzić do słabszej kategorii. `buf config ls-lint-rules` pokazuje, która
reguła należy do której kategorii — czytaj to, zanim zdecydujesz o poziomie.

Praktyczna zasada: dla NOWEGO API trzymaj `STANDARD` od początku (taniej egzekwować konwencje od razu
niż prostować później); dla ISTNIEJĄCEGO, dużego API wchodzącego pod buf zacznij od `BASIC`/`MINIMAL`,
by nie utonąć w setkach uwag, i podnoś poziom stopniowo. Struktura katalogów MUSI odpowiadać pakietowi
(`package danaco.v1` → pliki w `proto/danaco/v1/`) — to nie kosmetyka, tylko wymóg spójności, który
egzekwuje reguła `PACKAGE_DIRECTORY_MATCH`; naruszenie utrudnia rozwiązywanie importów i jest częstą
przyczyną „dziwnych" błędów lint na starcie.

## 5b. Breaking change detection — co jest łamiące i względem czego (dogłębnie)

To funkcja, dla której warto sięgnąć po buf. Idea: klient skompilowany ze STARĄ wersją `.proto` musi
dalej działać z usługą używającą NOWEJ — a niektóre zmiany schematu to łamią. `buf breaking` porównuje
bieżący stan ze wskazanym punktem odniesienia (`--against`) i wypisuje naruszenia. Punkt odniesienia
może być katalogiem (`--against ../poprzednia`), obrazem (`--against obraz.binpb`) albo — najwygodniej
w CI — stanem gita (`--against .git#branch=main` lub `#tag=v1.2.0`), co porównuje z gałęzią/tagiem bez
ręcznego kopiowania.

Zakres „co jest łamiące" ustala kategoria w `breaking.use`, od najostrzejszej do najłagodniejszej:
`FILE` (najostrzejsza — pilnuje nawet zmian, które nie łamią bajtów, ale psują generowany kod: zmiana
nazwy pola, przeniesienie do innego pliku), `PACKAGE` (podobnie, w granicach pakietu), `WIRE_JSON`
(zgodność na poziomie serializacji binarnej I JSON), `WIRE` (najłagodniejsza — tylko zgodność bajtów
wire). Typowe naruszenia (zweryfikowane na przykładzie): usunięcie pola/metody, zmiana NUMERU pola
(numer to tożsamość pola w formacie wire — zmiana = inne pole), zmiana typu pola, zmiana `label`
(repeated↔optional). Wybór kategorii zależy od tego, kto konsumuje API: dla wewnętrznego, gdzie klienci
i serwer aktualizują się razem, `WIRE`/`WIRE_JSON` bywa wystarczające; dla publicznego API z niezależnymi
klientami wybierz `FILE` (najostrożniej). Uruchamiaj `breaking` w CI na KAŻDYM PR dotykającym `.proto` —
to jedyny automatyczny sposób złapać niezgodność, zanim trafi do klientów; ludzkie oko przeoczy zmianę
numeru pola w dużym diffie, a buf nie.

## 5c. Katalog zmian łamiących i bezpiecznych (co wolno, czego nie)

Praktyczna wiedza, której `buf breaking` pilnuje maszynowo, ale którą warto rozumieć, projektując
zmianę schematu. ŁAMIĄCE (buf zgłosi, klienci ucierpią): usunięcie pola albo metody RPC (stary klient
odwoła się do nieistniejącego), zmiana NUMERU pola (numer to tożsamość w formacie wire — pole `nazwa = 2`
zmienione na `nazwa = 3` to dla protokołu USUNIĘCIE pola 2 i dodanie 3, co buf zweryfikował na przykładzie),
zmiana TYPU pola (`string` → `int32` psuje deserializację), zmiana `label` (`optional` ↔ `repeated`),
zmiana nazwy pola/komunikatu przy kategorii `FILE`/`PACKAGE` (psuje generowany kod, choć nie same bajty),
przeniesienie typu do innego pakietu, zmiana sygnatury RPC (typ żądania/odpowiedzi).

BEZPIECZNE (buf nie zgłosi, zgodne wstecz): DODANIE nowego pola z NOWYM numerem (stary klient je ignoruje),
dodanie nowej metody RPC, dodanie nowego komunikatu/enuma, dodanie wartości do enuma (o ile klient
obsługuje nieznane wartości), oznaczenie pola jako `deprecated` (to metadana, nie zmiana wire). Złota
zasada Protobuf: NIGDY nie zmieniaj ani nie odzyskuj numeru raz użytego pola — jeśli usuwasz pole,
zarezerwuj jego numer i nazwę (`reserved 2; reserved "nazwa";`), żeby nikt przypadkiem nie użył ich
ponownie do innego celu. buf ma na to regułę i ostrzeże, gdy zabraknie rezerwacji.

Jak to wygląda w praktyce zmiany: chcesz „zmienić typ pola" — zamiast łamać, DODAJ nowe pole z nowym
numerem i typem, oznacz stare `deprecated`, przeprowadź klientów, dopiero potem (w kolejnej, świadomej
zmianie) usuń stare z rezerwacją numeru. `buf breaking --against .git#branch=main` w CI wymusza tę
dyscyplinę: każda próba „skrótu" (zmiana numeru/typu/usunięcie bez rezerwacji) zapala się na czerwono
w PR, zanim trafi do klientów. To zamienia trudną do wyłapania okiem klasę błędów (kompatybilność API)
w automatyczną, deterministyczną bramkę — dokładnie tak, jak testy jednostkowe zamieniają regresje
logiki w czerwony build. Dla API konsumowanego przez niezależne zespoły/klientów to nie „miłe mieć",
tylko warunek, żeby móc bezpiecznie ewoluować schemat.

## 6. Łączenie z innymi programami serwera

- **`kontrakt-zrodlo-prawdy`** (skill) — wewnętrzny kontrakt Danaco Console (Go↔TS przez
  `shared/contract.json`); buf jest analogiczną bramką, ale dla API opartego na Protobuf/gRPC. Ten sam
  duch: kontrakt jako źródło prawdy + automatyczna kontrola zgodności.
- **`protoc`** — surowy kompilator (obecny); buf go zastępuje wygodą, ale generowanie kodu i tak
  potrzebuje wtyczek `protoc-gen-*` (sekcja 8).
- **`git`** — `buf breaking --against .git#branch=main` (porównanie z gałęzią bazową w CI).
- **`bramka`** — NIE obejmuje `.proto` (Rust/Go/Python/JS). Kontrakt proto pilnuje `buf lint`+`buf
  breaking`; wepnij je w pre-commit/CI obok `bramka`, tak jak `bramka` pilnuje kodu w swoich językach.
- **`buf lsp`** — serwer języka dla edytora (nawigacja/diagnostyka `.proto`), analogicznie do
  `typescript-language-server` dla TS.
- **`jq`** — obróbka `buf convert ... --to -#format=json` albo `buf ... --format json`.
- **Weryfikacja:** kod wyjścia (`lint`/`breaking` ≠ 0 przy problemach), `buf build` (czy się kompiluje),
  `buf stats` (zakres schematu).

## 7. Wydajność

- **Lint/build/breaking są szybkie** dla typowych schematów (setki plików) — koszt rośnie z liczbą
  plików i zależności, ale to sekundy, nie minuty.
- **`--against .git#...`** czyta z gita w pamięci — brak kosztu kopiowania; szybsze niż ręczne
  przygotowanie starej wersji.
- **Sieć tylko dla BSR** (`push`/`dep`/zdalne wtyczki) — lint/build/breaking/format/convert są lokalne
  i offline; nie planuj sieci tam, gdzie jej nie trzeba.
- **`generate`** (gdyby wtyczki były) skaluje się z liczbą plików × wtyczek; na serwerze i tak
  zablokowane brakiem wtyczek (sekcja 8).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `buf generate` → `plugin protoc-gen-go: executable file not found` | brak wtyczek `protoc-gen-*` w PATH | zainstaluj wtyczkę albo użyj zdalnych (BSR, sieć); generowanie na serwerze offline zablokowane |
| lint: „should be in directory matching package" | struktura katalogów ≠ pakiet | `proto/<pakiet>/<wersja>/plik.proto` (reguła PACKAGE_DIRECTORY_MATCH) |
| `breaking` nie zgłasza oczekiwanej zmiany | za łagodna kategoria (`WIRE`) | podnieś `breaking.use` do `FILE` (sekcja 5b) |
| `breaking --against .git#...` nic nie porównuje | zła referencja git albo brak zmian | sprawdź `branch=`/`tag=`; potwierdź, że są różnice |
| za dużo uwag lint na starym API | od razu `STANDARD` na dużym projekcie | zacznij `BASIC`/`MINIMAL`, podnoś stopniowo; `lint.except` punktowo |
| `buf.yaml` ignorowany / błąd wersji | pomylona wersja v1/v2 składni | użyj `version: v2` i składni v2 (`modules`) |
| `push`/`dep` nie działa | brak sieci do BSR | funkcje rejestru wymagają sieci; lint/build/breaking są lokalne |
| `Permission denied` przy zapisie obrazu | zapis do `~` (0750) | `-o "$TMPDIR/..."` |

## 9. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; obrazy/eksporty tam, źródła w repo, nie w `~`.
2. `buf.yaml` w wersji v2 (`modules`, `lint.use`, `breaking.use`); struktura katalogów = pakiet.
3. Przed commitem `.proto`: `buf lint` (styl) + `buf format -w` (format).
4. Zgodność: `buf breaking --against .git#branch=main`; kategoria `breaking.use` wg konsumenta (FILE dla
   publicznego API).
5. Bramka: `buf lint && buf breaking ...`; sprawdzaj `$?` bezpośrednio.
6. Kompilacja: `buf build -o "$TMPDIR/obraz.binpb"` (czy się buduje).
7. Generowanie kodu: sprawdź dostępność wtyczek — na serwerze `protoc-gen-*` BRAK (sekcja 8).
8. Reguły: `buf config ls-lint-rules`/`ls-breaking-rules` przed wyborem kategorii.
9. Sieć: tylko dla BSR (`push`/`dep`/zdalne wtyczki/`curl`); reszta offline.
10. Wpięcie w CI obok `bramka` (która nie obejmuje proto).

## 10. Ścieżka nauki

1. **Lint i build.** Przepisy 1–2: styl API i kompilacja; czytaj uwagi lint jako konwencje, nie szum.
2. **Konfiguracja.** Sekcja 5a + przepis 6: `buf.yaml` v2, kategorie MINIMAL/BASIC/STANDARD, struktura
   katalogów = pakiet.
3. **Breaking (rdzeń).** Sekcja 5b + przepis 3: co jest łamiące, kategorie FILE/PACKAGE/WIRE, `--against`
   git/dir/obraz. To dla tego sięga się po buf.
4. **Format i konwersja.** Przepisy 4–5: `format -w`, `convert` między formatami.
5. **Bramka.** Przepis 7: `lint && breaking` jako brama kontraktu; analogia do `kontrakt-zrodlo-prawdy`.
6. **Ograniczenie generowania.** Przepis 8/sekcja 8: brak wtyczek `protoc-gen-*` — co działa, co nie.
7. **Integracja.** Sekcja 6: git (`--against`), `bramka` (proto poza nią), `buf lsp`, BSR (sieć). buf to
   bramka kontraktu Protobuf — wpina się w CI jak lint/test w innych językach.

## Licencja

buf: **Apache-2.0** — bez ograniczeń użycia komercyjnego. Protocol Buffers (Google): **BSD**. Rejestr
BSR (buf.build) to osobna usługa z własnymi warunkami — samo narzędzie CLI i praca lokalna (lint,
build, breaking, format, convert) są wolne od ograniczeń i nie wymagają konta ani sieci — cała bramka
kontraktu Protobuf działa lokalnie, bez zależności od zewnętrznej usługi.
