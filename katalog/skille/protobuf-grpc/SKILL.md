---
name: protobuf-grpc
description: "Kompilator protokołu `protoc` (definicje `.proto` → kod wielu języków: Python, C++, Java, C#, Kotlin, Ruby, PHP, Rust wbudowane; Go i gRPC przez doinstalowane wtyczki `protoc-gen-go`/`protoc-gen-go-grpc`) oraz `grpcurl` (wywoływanie usług gRPC z wiersza poleceń jak `curl` — JSON na wejściu i wyjściu, lista usług, opis schematu, z lub bez API refleksji serwera). Sięgaj po ten skill przy: „wygeneruj kod z pliku .proto”, „zbuduj klienta/serwer gRPC”, „sprawdź działającą usługę gRPC”, „wywołaj metodę gRPC z JSON-em”, „odzyskaj schemat z działającego serwera”, „opisz usługę bez uruchamiania serwera”."
license: >
  protoc — BSD-3-Clause (Google, protocolbuffers/protobuf). grpcurl — MIT (Fullstory,
  potwierdzone plikiem LICENSE obok binarki). Doinstalowane wtyczki Go: protoc-gen-go — BSD-3-Clause
  (część google.golang.org/protobuf), protoc-gen-go-grpc i biblioteka uruchomieniowa grpc-go —
  Apache-2.0 (google.golang.org/grpc).
---

# protobuf-grpc — protoc, grpcurl

## 1. Do czego służą i kiedy sięgać

**`protoc`** to kompilator Protocol Buffers: bierze definicję wiadomości i usług w pliku `.proto` i
generuje kod dostępu (klasy/struktury dla wiadomości, kliencki i serwerowy szkielet dla usług gRPC) w
konkretnym języku docelowym. To krok, który zamienia jedno źródło prawdy (schemat `.proto`) w typowany
kod dla każdego języka używanego w projekcie — bez ręcznego przepisywania pól i bez rozjazdu między
klientem a serwerem.

**`grpcurl`** to odpowiednik `curl` dla gRPC: wywołuje dowolną metodę usługi gRPC z wiersza poleceń,
przyjmując i zwracając JSON zamiast binarnego formatu protobuf. Może poznać schemat usługi na dwa
sposoby — z **plików `.proto`/protoset podanych lokalnie** (`-proto`/`-protoset`) albo przez **API
refleksji serwera** (`grpc.reflection.v1`/`v1alpha`, jeśli serwer je udostępnia przez
`reflection.Register`). To podstawowe narzędzie do ręcznego testowania, debugowania i eksploracji usług
gRPC bez pisania własnego klienta.

**Mocne strony:**
- `protoc` ma **wbudowane** generatory dla C++, C#, Java, Kotlin, Objective-C, PHP, Python (w tym pliki
  `.pyi` ze stubami typów), RBS, Ruby i (nowość) natywnego Rusta — bez żadnych dodatkowych wtyczek ani
  sieci.
- Go i pełne wiązania gRPC (klient+serwer) wymagają zewnętrznych wtyczek (`protoc-gen-go`,
  `protoc-gen-go-grpc`), ale raz zainstalowane w katalogu zadania działają identycznie jak wbudowane
  backendy.
- `grpcurl` działa **bez napisanego klienta** — dobry pierwszy krok do zweryfikowania, że usługa w ogóle
  odpowiada, zanim napiszesz właściwy kod klienta.
- `protoc --descriptor_set_out` + `grpcurl -protoset` pozwalają rozprowadzać schemat usługi jako
  pojedynczy plik binarny, bez potrzeby dystrybucji źródeł `.proto` ani włączania refleksji na produkcji.

**Kiedy NIE używać i czym zastąpić:**
- Wywołanie zwykłego REST/JSON API (nie gRPC) → `curl`/`httpx` — grpcurl rozumie tylko protokół gRPC
  (HTTP/2 + ramki protobuf), nie zwykłe REST.
- Generowanie klienta z opisu **OpenAPI** (REST), nie z `.proto` → `kiota` albo `openapi-generator`
  (skill `generatory-kodu`) — inny świat opisu API.
- Testy obciążeniowe usługi gRPC (nie pojedyncze wywołanie) → `k6`/`autocannon` obsługują głównie
  HTTP/1.1/REST; do gRPC potrzebny byłby dedykowany moduł/rozszerzenie, poza zakresem tego skilla —
  grpcurl w pętli powłoki nadaje się do małej skali, nie do miarodajnego testu wydajności.
- Edycja/transformacja już istniejącego kodu wygenerowanego przez `protoc` → nigdy ręcznie (plik ma
  nagłówek „DO NOT EDIT”) — zmień `.proto` i wygeneruj ponownie.

## 2. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka w PATH | Rzeczywiste położenie | Wersja (zweryfikowano 28.09.2026) |
|---|---|---|---|
| `protoc` | `/danaco-nexus/danaco-programs/bin/protoc` | `/danaco-nexus/danaco-programs/kod/protoc/program/bin/protoc` | `libprotoc 36.2` (`protoc --version`) |
| `grpcurl` | `/danaco-nexus/danaco-programs/bin/grpcurl` | `/danaco-nexus/danaco-programs/kod/grpcurl/program/grpcurl` | `grpcurl v1.9.4` (`grpcurl -version`) |

Typy dobrze znane (`google/protobuf/timestamp.proto`, `duration.proto`, `any.proto`...) leżą też jako
pliki źródłowe w `/danaco-nexus/danaco-programs/kod/protoc/program/include`, ale **nie trzeba** ich wskazywać przez
`-I`, żeby z nich korzystać — `protoc` ma ich opisy wbudowane w samą binarkę (potwierdzone testem,
przepis 5.3); katalog `include` przydaje się tylko wtedy, gdy jakieś narzędzie zewnętrzne (nie sam
`protoc`) potrzebuje surowego pliku źródłowego `.proto` tych typów. `protoc` sam w sobie nie potrzebuje
żadnych modeli ani zasobów z `/danaco-nexus/danaco-programs/modele`/`zasoby`.

**Wtyczki TypeScript/JavaScript nie są zainstalowane** (potwierdzone: `which protoc-gen-ts
protoc-gen-js` → brak) — w przeciwieństwie do Go, dla TS/JS nie ma ich w gotowej postaci na serwerze.
Doinstalowanie wymagałoby np. `npm install -D ts-proto` albo pakietu `grpc-tools` (zawiera
`protoc-gen-js`/wtyczkę grpc-web) w katalogu zadania — nieprzetestowane w tej partii, wymaga sieci do
rejestru npm; jeśli klient potrzebuje klienta TS/JS z `.proto`, rozważ też `kiota`/`openapi-generator`
(skill `generatory-kodu`), jeśli akceptowalny jest opis REST zamiast natywnego gRPC-Web.

**Wtyczki Go nie są preinstalowane** (potwierdzone: `which protoc-gen-go protoc-gen-go-grpc` → brak) —
trzeba je doinstalować per zadanie:
```
export GOBIN=$(pwd)/bin GOPATH=$(pwd)/gopath GOMODCACHE=$(pwd)/gomodcache GOCACHE=$(pwd)/gocache
go install google.golang.org/protobuf/cmd/protoc-gen-go@latest
go install google.golang.org/grpc/cmd/protoc-gen-go-grpc@latest
export PATH=$(pwd)/bin:$PATH
```
**Współdzielony `GOMODCACHE` domyślny (`/danaco-nexus/danaco-cache/go-mod`) należy do `root`** — próba instalacji bez
nadpisania `GOMODCACHE`/`GOPATH`/`GOCACHE`/`GOBIN` kończy się `mkdir ... permission denied`
(potwierdzone testem). Zawsze ustawiaj wszystkie cztery zmienne na katalogi w obrębie zadania **przed**
`go install`/`go build`. Dodaj też `GOTOOLCHAIN=local`, żeby Go nie próbował pobierać innej wersji
narzędziownika, jeśli `go.mod` poprosi o nowszą (obserwowane: `go mod tidy` sam podniósł `go 1.23` →
`go 1.24.0` w `go.mod` na podstawie wymagań zależności — nieszkodliwe przy zainstalowanym `go1.26.0`, ale
warto wiedzieć, że się zdarza).

## 3. Warunki pracy agenta

Dokładny tekst sekcji „Środowisko pracy” z instrukcji Nexusa:

> ## Środowisko pracy
> - run_program uruchamia program w piaskownicy. Widzi: katalog roboczy zadania (bieżący katalog, do
>   zapisu; znika po zadaniu, a nowe pliki wracają jako wyniki), /danaco-nexus/danaco-programs z programami, modelami
>   i materiałami, /usr i /etc — te trzy tylko do odczytu — oraz własny /tmp. Z parametrem `strona`
>   dochodzi szkic strony w `strona/`, z `projekt` projekt modułu Kod w `projekt/` (tylko do odczytu).
>   Nie widzi plików innych kont, danych i usług Nexusa (baza, chmura, poczta), kodu serwera ani kluczy
>   — nie szukasz ich.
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
>   dysku, bez pobierania. Materiały do projektów (kroje, ikony, szablony, grafika, dźwięki, 3D) leżą w
>   {zasoby}.
> - Ekranu serwera w piaskownicy nie ma: program z oknem uruchamiasz przez `xvfb-run -a`, który daje mu
>   własny ekran na czas wywołania.
> - Kosza też nie ma: `rm` kasuje od razu, ale tylko w katalogu roboczym. Pliki użytkownika dostajesz
>   jako kopie, więc oryginałów w rozmowie i w chmurze nie zmienisz ani nie usuniesz.

**Co to znaczy konkretnie dla `protoc`/`grpcurl`:**

- **Generowanie kodu z podanego lokalnie `.proto`** (dowolny wbudowany backend: Python, C++, Java, C#,
  Kotlin, Ruby, PHP, RBS, natywny Rust) działa **w 100% bez sieci** — potwierdzone testem, generowanie
  jest natychmiastowe (pojedyncze milisekundy dla małego pliku).
- **`go install protoc-gen-go`/`protoc-gen-go-grpc`** wymaga sieci do `proxy.golang.org` (rejestr modułów
  Go) — potwierdzone: działa przez bezpośrednie połączenie z powłoki SSH testowej (`curl` do
  `proxy.golang.org` zwrócił 200 bez pośrednika). **Nie testowano** przez pośrednik
  `127.0.0.1:3128` z piaskownicy agenta — moduł `go` domyślnie korzysta z klienta HTTP standardowej
  biblioteki, który **powinien** honorować `HTTP_PROXY`/`HTTPS_PROXY` dla żądań do `proxy.golang.org`
  (adres publiczny, port 443), ale to zastrzeżenie, nie potwierdzony fakt w piaskownicy — ustaw obie
  zmienne na `http://127.0.0.1:3128` i sprawdź, zanim założysz, że się uda. Jeśli sieć jest niedostępna,
  agent nadal może wygenerować kod **Pythona** (wbudowany, offline) i przekazać klientowi gotowy
  `.proto` + instrukcję doinstalowania wtyczek Go lokalnie.
- **`grpcurl` przeciw serwerowi na `127.0.0.1`** (własna, tymczasowa instancja uruchomiona przez agenta
  na czas testu) działa bez ograniczeń — to ruch lokalny, nie sieciowy w rozumieniu piaskownicy.
  **`grpcurl` przeciw zewnętrznemu hostowi na porcie innym niż 80/443** (np. popularne publiczne
  testery gRPC nasłuchujące na porcie `9000`) **nie zadziała** przez pośrednika — piaskownica przepuszcza
  tylko 80/443 do adresów publicznych, a typowe usługi gRPC nasłuchują na innych portach. Testowanie
  usług gRPC agent może więc realnie robić tylko na: (a) własnej tymczasowej instancji na `127.0.0.1`
  (jak w tym skillu), albo (b) usłudze klienta faktycznie wystawionej na 443 z TLS (bez `-plaintext`,
  poza zakresem testowanym tu).
- Serwer gRPC uruchomiony przez agenta jako `run_program` jest tymczasowy z natury piaskownicy (katalog
  roboczy znika po zadaniu) — wzorzec z przepisów 5.7–5.12 (uruchom → przetestuj → zabij proces w
  **jednym** wywołaniu) jest tu jedynym sensownym sposobem pracy, nie tylko wygodą.

## 4. Przegląd opcji istotnych w praktyce

### protoc

| Flaga | Działanie |
|---|---|
| `-IPATH`, `--proto_path=PATH` | Katalog wyszukiwania importów; można podać wielokrotnie, przeszukiwane w podanej kolejności. |
| `--python_out=DIR` / `--pyi_out=DIR` | Kod wiadomości Python / stuby typów `.pyi` — wbudowane, offline. |
| `--cpp_out` / `--java_out` / `--csharp_out` / `--kotlin_out` / `--ruby_out` / `--php_out` / `--rust_out` | Pozostałe wbudowane backendy — ta sama zasada, offline. |
| `--go_out=DIR --go_opt=module=MODUL` | Kod wiadomości Go przez wtyczkę `protoc-gen-go`; `module=` **obcina prefiks modułu** ze ścieżki wyjściowej — bez tego pliki lądują głęboko zagnieżdżone wg `go_package` (pułapka, przepis 5.4). |
| `--go-grpc_out=DIR --go-grpc_opt=module=MODUL` | Kod usługi (klient+serwer) Go przez `protoc-gen-go-grpc`, ta sama zasada `module=`. |
| `--descriptor_set_out=PLIK --include_imports` | Zapisuje skompilowany schemat (FileDescriptorSet) do jednego pliku binarnego — wejście dla `grpcurl -protoset` bez potrzeby dystrybucji źródeł `.proto`. |
| `--encode=TYP` / `--decode=TYP` | Koduje tekstowy format protobuf do binarnego (stdin→stdout) i odwrotnie — do debugowania nagrań/zrzutów binarnych bez pisania kodu. |
| `--decode_raw` | Dekoduje binarny protobuf **bez znajomości schematu** (numery pól zamiast nazw) — ratunkowe narzędzie, gdy `.proto` zaginął. |
| `--plugin=protoc-gen-NAZWA=ŚCIEŻKA` | Jawne wskazanie binarki wtyczki, gdy nie chcesz/nie możesz dodawać jej do `PATH`. |

### grpcurl

| Flaga | Działanie |
|---|---|
| `-plaintext` | HTTP/2 bez TLS — jedyny sensowny tryb dla własnej testowej instancji lokalnej bez certyfikatu. |
| `-proto PLIK` (z `-import-path`) | Schemat z lokalnych źródeł `.proto` zamiast pytania serwera o refleksję; wymusza `-use-reflection=false` domyślnie. |
| `-protoset PLIK` | Schemat z wcześniej skompilowanego `FileDescriptorSet` (z `protoc --descriptor_set_out`) — szybsze niż parsowanie `.proto` za każdym razem, dobre do dystrybucji. |
| `-d 'JSON'` / `-d @` | Treść żądania jako JSON w wierszu poleceń albo ze stdin. |
| `-msg-template` | Przy `describe` dodaje przykładowy szkielet JSON dla danego typu — **musi wystąpić przed** czasownikiem (`describe`/`list`), nie po (pułapka kolejności flag, przepis 5.11). |
| `-proto-out-dir KATALOG` | Zapisuje odzyskany `.proto` (z opisu przez refleksję albo protoset) jako plik tekstowy — odzyskiwanie schematu z działającego serwera bez dostępu do oryginalnych źródeł. |
| `list` / `describe` [symbol] | Bez `-proto`/`-protoset` wymaga włączonej refleksji po stronie serwera; z nimi działa zawsze, niezależnie od refleksji. |
| `service/method` (bez `list`/`describe`) | Wywołuje metodę — to domyślny „czasownik”, gdy nie podano `list` ani `describe`. |
| `-H 'klucz: wartość'` | Nagłówki gRPC (metadata) — uwierzytelnianie, identyfikatory żądania. |
| `-emit-defaults` | W odpowiedzi JSON pokazuje też pola z wartością domyślną (inaczej protobuf JSON je pomija). |

## 5. Przepisy krok po kroku (przetestowane na ns341156, 28.09.2026)

Katalog prób: `~/tmp/skille-proby/protobuf-grpc/`. Wspólny plik źródłowy `echo.proto` — jedna usługa
`Echo` z metodą `Powtorz(EchoRequest) returns (EchoResponse)`, pola `tekst` i `liczba_znakow`.

### protoc — generowanie kodu

**5.1. Wersja i przegląd wbudowanych backendów**
```
protoc --version
protoc --help | grep -E "_out="
```
Wynik: `libprotoc 36.2`; lista wbudowanych: `--cpp_out`, `--csharp_out`, `--java_out`, `--kotlin_out`,
`--objc_out`, `--php_out`, `--pyi_out`, `--python_out`, `--rbs_out`, `--ruby_out`, `--rust_out` — **Go
nie jest wśród nich**, wymaga zewnętrznej wtyczki (przepis 5.4).

**5.2. Generowanie kodu wiadomości Python (w pełni offline)**
```
protoc -I. --python_out=py --pyi_out=py echo.proto
```
Wynik próby: 2 ms, pliki `py/echo_pb2.py` i `py/echo_pb2.pyi` (stuby z pełnymi typami — `tekst: str`,
`liczba_znakow: int`, konstruktory z `Optional`). Zero zależności sieciowych, zero dodatkowych pakietów
— gotowe do importu w każdym środowisku Pythona z zainstalowanym pakietem `protobuf`.

**5.3. Import typów dobrze znanych (`google.protobuf.Timestamp`) — działa bez wskazywania katalogu `include`**
```
protoc -I. --python_out=py ze_znacznikiem.proto
```
(`ze_znacznikiem.proto` importuje `google/protobuf/timestamp.proto`.) Wynik potwierdzony dwukrotnie:
kod wyjścia 0 i poprawny plik `ze_znacznikiem_pb2.py`, **zarówno** z dodatkowym
`-I/danaco/programy/kod/protoc/program/include`, **jak i bez niego** — `protoc` ma opisy typów dobrze
znanych wbudowane w samą binarkę i rozwiązuje te importy sam, niezależnie od tego, czy pliki źródłowe
`google/protobuf/*.proto` są w ogóle widoczne na dysku przez `-I`. Wniosek praktyczny: katalog `include`
dokładany do `-I` „na wszelki wypadek” jest nieszkodliwy, ale w typowej pracy z samym `protoc` zwykle
zbędny — potrzebny dopiero, gdy inne narzędzie w łańcuchu (nie `protoc`) chce przeczytać surowy plik
źródłowy tego typu.

**5.4. Generowanie kodu Go i gRPC po zainstalowaniu wtyczek — pułapka ścieżki wyjściowej**
```
export PATH=$(pwd)/bin:$PATH   # bin z zainstalowanymi protoc-gen-go, protoc-gen-go-grpc
protoc -I.. --go_out=. --go_opt=module=przyklad.local/echo \
            --go-grpc_out=. --go-grpc_opt=module=przyklad.local/echo ../echo.proto
```
Wynik próby: 16 ms, pliki `echov1/echo.pb.go` i `echov1/echo_grpc.pb.go` **dokładnie** w oczekiwanym
katalogu. **Pułapka potwierdzona pierwszą próbą bez `--go_opt=module=...`**: z `option go_package =
"przyklad.local/echo/echov1"` w `.proto` i domyślnym trybem `paths=import`, wynik ląduje w
`<out>/przyklad.local/echo/echov1/echo.pb.go` — głęboko zagnieżdżonej ścieżce odzwierciedlającej cały
`go_package`, nie tam gdzie się go spodziewa ktoś patrzący tylko na strukturę katalogu docelowego
projektu. `module=` obcina ten prefiks, zostawiając tylko `echov1/...`. Alternatywa: `--go_opt=paths=source_relative`
(plik wyjściowy obok pliku `.proto`, niezależnie od `go_package`).

**5.5. Zbudowanie skompilowanego opisu schematu do dystrybucji (`descriptor_set_out`)**
```
protoc -I. -I/danaco/programy/kod/protoc/program/include \
  --descriptor_set_out=echo.protoset --include_imports echo.proto
```
Wynik: 2 ms, plik `echo.protoset` (238 B) — samowystarczalny opis schematu (z `--include_imports`
zawiera też transytywne zależności), gotowy do rozprowadzenia bez źródeł `.proto` (przepis 5.12).

**5.6. Kodowanie/dekodowanie pojedynczej wiadomości bez pisania kodu klienta**
```
echo 'tekst: "Nexus"' | protoc -I. echo.proto --encode=echo.v1.EchoRequest > zakodowane.bin
protoc -I. echo.proto --decode=echo.v1.EchoRequest < zakodowane.bin
protoc --decode_raw < zakodowane.bin
```
Wynik: plik binarny 7 B; `--decode` odtwarza `tekst: "Nexus"`; `--decode_raw` (bez schematu) pokazuje
`1: "Nexus"` — surowy numer pola i wartość. Przydatne do szybkiej inspekcji zrzuconego binarnego
payloadu gRPC/protobuf (np. z przechwyconego ruchu) bez pisania choćby linijki kodu.

### grpcurl — wywoływanie i inspekcja usług gRPC

Serwer testowy: minimalna usługa Echo w Go, zbudowana z kodu z przepisu 5.4 (pełny `main.go` w
`references/serwer-i-generowany-kod.md`), z przełącznikiem `WITH_REFLECTION=1` włączającym
`reflection.Register(s)`. Uruchamiana i zabijana w jednym wywołaniu powłoki (wzorzec z sekcji 3).

**5.7. Lista usług i wywołanie metody BEZ refleksji, przez lokalny `.proto`**
```
grpcurl -plaintext -import-path .. -proto echo.proto 127.0.0.1:47301 list
grpcurl -plaintext -import-path .. -proto echo.proto -d '{"tekst":"Nexus"}' \
  127.0.0.1:47301 echo.v1.Echo/Powtorz
```
Wynik próby (serwer BEZ `reflection.Register`): `list` → `echo.v1.Echo`; wywołanie →
`{"tekst": "Nexus", "liczbaZnakow": 5}`. **Uwaga**: pole `liczba_znakow` z `.proto` (snake_case) wraca w
JSON jako `liczbaZnakow` (camelCase) — to standardowe mapowanie protobuf-JSON, nie błąd.

**5.8. Ten sam serwer BEZ `-proto` i BEZ refleksji — błąd, którego można się spodziewać**
```
grpcurl -plaintext 127.0.0.1:47301 list
```
Wynik próby: `Failed to list services: server does not support the reflection API` — dokładny tekst
błędu do rozpoznania w skryptach agenta jako sygnał „ten serwer nie ma włączonej refleksji, dodaj
`-proto`/`-protoset` albo poproś o włączenie `reflection.Register` po stronie serwera”.

**5.9. Ten sam serwer Z `reflection.Register` — pełna eksploracja bez lokalnych źródeł**
```
grpcurl -plaintext 127.0.0.1:47301 list
grpcurl -plaintext 127.0.0.1:47301 describe echo.v1.Echo
grpcurl -plaintext -d '{"tekst":"Nexus przez reflection"}' 127.0.0.1:47301 echo.v1.Echo/Powtorz
```
Wynik próby: `list` pokazuje **trzy** usługi — `echo.v1.Echo`, `grpc.reflection.v1.ServerReflection`,
`grpc.reflection.v1alpha.ServerReflection` (grpc-go rejestruje obie wersje protokołu refleksji
jednocześnie); `describe` odtwarza pełną sygnaturę usługi; wywołanie zwraca
`{"tekst": "Nexus przez reflection", "liczbaZnakow": 22}` — bez podania ani jednego pliku `.proto` po
stronie klienta.

**5.10. Odzyskanie schematu `.proto` z działającego serwera (bez dostępu do źródeł)**
```
grpcurl -plaintext -proto-out-dir odzyskane 127.0.0.1:47301 describe echo.v1.Echo
```
Wynik: plik `odzyskane/echo.proto` z odtworzonymi definicjami `EchoRequest`/`EchoResponse`/`service
Echo` — semantycznie identyczne z oryginałem (drobne różnice formatowania, bez komentarzy źródłowych).
Praktyczne zastosowanie: klient ma tylko adres działającej usługi kolegi/zewnętrznego zespołu, bez
repozytorium ze źródłami `.proto` — refleksja + to polecenie odtwarza wystarczający schemat do dalszej
pracy.

**5.11. Szkielet żądania JSON bez zgadywania kształtu wiadomości**
```
grpcurl -import-path . -proto echo.proto -msg-template describe echo.v1.EchoRequest
```
Wynik: opis wiadomości **plus** gotowy szablon `{"tekst": ""}` do wypełnienia. **Pułapka kolejności
flag potwierdzona testem**: `-msg-template` podane **po** `describe` (`... describe -msg-template
TYP`) kończy się `Too many arguments` — grpcurl przestaje parsować flagi, gdy trafi na pierwszy
argument pozycyjny (czasownik `describe`/`list`); wszystkie flagi muszą poprzedzać czasownik i symbol.

**5.12. Dystrybucja i inspekcja schematu bez serwera i bez plików źródłowych (`-protoset`)**
```
grpcurl -protoset echo.protoset list
grpcurl -protoset echo.protoset describe echo.v1.Echo
```
Wynik: identyczne do 5.7, ale **bez adresu serwera i bez pliku `.proto`** — samowystarczalny
`echo.protoset` z przepisu 5.5 w zupełności wystarcza do `list`/`describe`. Dobry sposób na
rozprowadzenie „dokumentacji schematu” usługi bez dostępu do repozytorium źródłowego ani działającej
instancji.

## 5a. Ewolucja schematu bez łamania klientów (sprawdzone 02.10.2026, protoc 36.2, buf 1.73.0)

**Zasady:** na drucie liczy się **numer pola i typ**, nie nazwa. Dlatego:
1. Nigdy nie zmieniaj typu ani numeru istniejącego pola; nowa treść = nowe pole z nowym numerem.
2. Usunięte pole: `reserved <numer>;` i `reserved "<nazwa>";` — numer nie może wrócić z innym
   znaczeniem.
3. Zmiana nazwy jest bezpieczna dla binarnego formatu, ale łamie JSON (`json_name`) i kod
   klientów — traktuj jak zmianę API.
4. Każdą zmianę `.proto` sprawdzaj `buf breaking` względem ostatniej wydanej wersji.

**Przepis 13 — co się dzieje przy złej zmianie (dane z produkcji czytane nowym schematem).**
v1: `numer = 1`, `int64 kwota_groszy = 2`, `string waluta = 3`. v2: `string kwota = 2` (zmiana typu),
`waluta` usunięte, `string nip = 3` (numer użyty ponownie).
```bash
printf 'numer: "FV/1/2026" kwota_groszy: 12300 waluta: "PLN"\n' \
  | protoc -Iv1 --encode=danaco.v1.Faktura v1/faktura.proto > f.bin
protoc -Iv2 --decode=danaco.v1.Faktura v2/faktura.proto < f.bin
```
Wynik (kod 0, bez ostrzeżenia):
```
numer: "FV/1/2026"
nip: "PLN"
2: 12300
```
Stara waluta została odczytana jako NIP (**ciche zepsucie danych**), a kwota trafiła do pól
nieznanych (`2: 12300`). `protoc --decode_raw < f.bin` pokazuje zawartość bez schematu
(`1: "FV/1/2026"`, `2: 12300`, `3: "PLN"`) — pierwsze narzędzie diagnozy „co naprawdę jest w
bajtach”.

**Przepis 14 — `buf breaking` łapie to przed wdrożeniem.**
```yaml
# buf.yaml
version: v2
breaking:
  use:
    - WIRE_JSON
lint:
  use:
    - STANDARD
```
```bash
cd v2 && buf breaking --against ../v1; echo $?
```
Wynik: kod **100** i lista: `Field "2" … changed type from "int64" to "string"`, `changed name from
"kwota_groszy" to "kwota"`, `Field "3" … changed name from "waluta" to "nip"` (+ zmiany `json_name`).
Poziomy reguł: `WIRE` (tylko format binarny), `WIRE_JSON` (binarny i JSON — zalecany, gdy API
mówi JSON-em, np. przez gRPC-Gateway), `FILE`/`PACKAGE` (także zgodność wygenerowanego kodu).
`buf lint` dodatkowo pilnuje konwencji (np. `Files with package "danaco.v1" must be within a
directory "danaco/v1"`). Cache buf ustaw w `$TMPDIR` (`XDG_CACHE_HOME`).

**Przepis 15 — poprawna ewolucja i zgodność w obie strony.**
```proto
message Faktura {
  reserved 3;
  reserved "waluta";
  string numer = 1;
  int64 kwota_groszy = 2;
  string nip = 4;
  string kwota_tekst = 5;
}
```
`buf breaking --against ../v1` → kod 0. Stare dane czytane nowym schematem: `numer`, `kwota_groszy`
poprawnie, dawna waluta jako pole nieznane `3: "PLN"` (nie trafia do `nip`). Nowe dane czytane
starym schematem (stary klient): `numer`, `kwota_groszy`, nowe pole jako nieznane `4: "1234567890"`
— stary klient działa dalej.

## 6. Jakość, wydajność, limity, pułapki

- **Wydajność**: generowanie kodu przez `protoc` z małego pliku `.proto` to pojedyncze milisekundy
  (5.2: 2 ms, 5.4: 16 ms z dwiema wtyczkami) — narzut praktycznie niezauważalny nawet dla dziesiątek
  plików `.proto` naraz. `grpcurl` odpowiada w czasie rzędu pojedynczych milisekund do lokalnego serwera
  — cały test w przepisach 5.7–5.10 (dwa uruchomienia serwera, sześć wywołań grpcurl) trwa poniżej 3 s
  łącznie.
- **Koszt jednorazowy wtyczek Go**: instalacja `protoc-gen-go`+`protoc-gen-go-grpc` przez `go install`
  zajęła w testach **kilkanaście minut łącznego czasu rzeczywistego** na współdzielonym serwerze — ale
  to niemal wyłącznie czas oczekiwania w kolejce `flock` na inne, cudze procesy (rzeczywiste zużycie CPU
  to sekundy, potwierdzone `user 0m15s`/`user 0m3,9s` z `time`). Na mniej obciążonym serwerze albo w
  piaskownicy agenta (bez współdzielonej kolejki) spodziewaj się rzędu **sekund do niskich dziesiątek
  sekund**, zdominowanych przez pobranie modułów `google.golang.org/protobuf`/`grpc` z sieci.
- **Pułapka `--go_opt=module=`** (5.4) — najczęstszy pierwszy błąd przy generowaniu Go: pliki „gdzieś
  się wygenerowały”, ale nie tam, gdzie oczekiwano. Zawsze podawaj `module=` (albo
  `paths=source_relative`) jawnie.
- **Pułapka kolejności flag grpcurl** (5.11) — flagi zawsze przed czasownikiem/symbolem, nigdy po.
- **Pułapka „sukces” bez refleksji** — brak `-proto`/`-protoset` **i** brak `reflection.Register` po
  stronie serwera nie jest błędem konfiguracji klienta, tylko oczekiwanym stanem: grpcurl **wymaga**
  jednego z trzech źródeł schematu (refleksja, `-proto`, `-protoset`) i jasno o tym informuje (5.8) —
  nie trać czasu na szukanie „ukrytej” flagi włączającej odgadywanie schematu bez żadnego z nich, bo jej
  nie ma.
- **Jakość wygenerowanego kodu**: identyczna niezależnie od tego, czy `.proto` piszesz ręcznie, czy
  generujesz z innego źródła (np. `sqlc`/`kiota` dla innych warstw tego samego projektu) — sam `protoc`
  nie „psuje” jakości, jedyne ryzyko to niedopracowany schemat wejściowy (brakujące komentarze
  dokumentujące pola, złe numery pól przy edycji istniejącej wiadomości — nigdy nie zmieniaj/nie usuwaj
  numeru pola używanego już w produkcji, tylko dodawaj nowe).

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Kompilacja wygenerowanego kodu Go**: `protoc --go_out --go-grpc_out` → `go build ./...` (skill
  domyślnie dostępny na serwerze jako `go`) — najlepszy dowód, że wygenerowany kod jest poprawny; przy
  większym projekcie dodaj `golangci-lint run` (skill `golangci-lint`) na wynikowym module.
  Wygenerowany kod Go ma nagłówek „Code generated... DO NOT EDIT” — nigdy nie poprawiaj go ręcznie,
  tylko `.proto` źródłowe i generuj ponownie.
- **Weryfikacja wygenerowanego kodu Python**: `python3 -m py_compile plik_pb2.py` (sprawdzenie
  składniowe bez instalowania pakietu `protobuf`) albo pełny import w interpreterze z zainstalowanym
  `protobuf`, żeby sprawdzić zgodność wersji generatora z biblioteką uruchomieniową.
- **Weryfikacja działającej usługi gRPC bez pisania klienta**: `grpcurl -plaintext ADRES list` (czy
  usługa w ogóle odpowiada i co udostępnia) → `describe` (czy sygnatura zgadza się z oczekiwaną) →
  wywołanie z przykładowym payloadem (`-msg-template` do zbudowania szkieletu) → sprawdzenie kodu
  wyjścia grpcurl (0 = sukces, niezerowy z czytelnym komunikatem `rpc error: code = ...` przy błędzie
  aplikacyjnym).
- **Łańcuch pełnego cyklu**: `.proto` → `protoc` (kod Go+Python) → `go build` (serwer) → uruchomienie
  tymczasowe → `grpcurl` (weryfikacja ręczna) → `protoc --descriptor_set_out` (zamrożenie schematu do
  dystrybucji) → `grpcurl -protoset` (ten sam zestaw testów bez potrzeby dostępu do źródeł ani
  działającego serwera, np. w CI klienta).
- **Dokumentacja API dla zespołu bez dostępu do repozytorium**: `grpcurl ... describe` +
  `-proto-out-dir` (5.10) na działającej usłudze odtwarza wystarczający `.proto` do dalszej integracji.

## 8. Licencja

- **protoc**: **BSD-3-Clause** (Google, `protocolbuffers/protobuf`) — wolne użycie komercyjne. Plik
  `readme.txt` obok binarki na serwerze nie zawiera pełnego tekstu licencji (tylko opis pakietu), ale
  licencja projektu jest publicznie znana i jednoznaczna; brak ograniczeń.
- **grpcurl**: **MIT** — potwierdzone bezpośrednio treścią pliku `/danaco-nexus/danaco-programs/kod/grpcurl/program/LICENSE`
  na serwerze („The MIT License (MIT), Copyright (c) 2017 Fullstory, Inc”). Wolne użycie komercyjne.
- **Doinstalowane wtyczki Go** (potrzebne tylko do generowania kodu Go, nie do samego `protoc`):
  `protoc-gen-go` — **BSD-3-Clause** (część `google.golang.org/protobuf`, ta sama rodzina licencyjna co
  `protoc`); `protoc-gen-go-grpc` i biblioteka uruchomieniowa `google.golang.org/grpc`, od której zależy
  skompilowany serwer — **Apache-2.0**. Obie wolne komercyjnie, bez copyleft.
- Żaden z dwóch głównych programów nie korzysta z modeli AI ani danych z osobną licencją.

## 9. Materiały uzupełniające

`references/serwer-i-generowany-kod.md` — pełny kod źródłowy testowego serwera Go (`main.go` z
przełącznikiem `WITH_REFLECTION`), pełna treść wygenerowanego pliku `echo_grpc.pb.go` i odzyskanego
`odzyskane/echo.proto`, oraz pełny skrypt powłoki użyty do przepisów 5.7–5.10 (start serwera → seria
wywołań grpcurl → zabicie procesu, w jednym samowystarczalnym wywołaniu zgodnie z sekcją 3).

`scripts/test-serwer-grpcurl.sh` — ten sam skrypt gotowy do uruchomienia wprost (wymaga tylko
skompilowanego `serwer/serwer-echo` obok siebie, patrz przepis 5.4) — agent może go skopiować i
dostosować (adres portu, treść żądania) zamiast pisać sekwencję start→zapytania→`kill` od zera przy
każdym nowym teście usługi gRPC.
