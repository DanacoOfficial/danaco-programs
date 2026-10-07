# Wzorce produkcyjne: buf w projekcie Danaco

## Naprawiony plik .proto zgodny z regułami STANDARD (po wszystkich uwagach z przepisu 2)

```proto
syntax = "proto3";

package danaco.przyklad.v1;

option go_package = "pl.danaco.group/przyklad/v1;przykladv1";

message Klient {
  int32 id = 1;
  string imie = 2;
  string miasto = 3;
}

message PobierzKlientaRequest {
  int32 id = 1;
}

message PobierzKlientaResponse {
  Klient klient = 1;
}

service KlientService {
  rpc PobierzKlienta(PobierzKlientaRequest) returns (PobierzKlientaResponse);
}
```

Ten plik, umieszczony w katalogu `danaco/przyklad/v1/przyklad.proto` (struktura katalogów zgodna z
pakietem — pierwsza uwaga z przepisu 2), przechodzi `buf lint --config STANDARD` bez żadnych uwag:
nazwa pakietu z sufiksem wersji (`v1`), pola `lower_snake_case`, osobne typy `Request`/`Response`
dla metody RPC, oraz dodane `option go_package` (rozwiązujące też pułapkę z przepisu 11 przy
generowaniu kodu Go).

## buf.yaml z regułami breaking dostosowanymi do etapu projektu

```yaml
version: v2
breaking:
  use:
    - WIRE_JSON_COMPATIBLE
  ignore:
    - danaco/przyklad/v1/wewnetrzne.proto
```

`WIRE_JSON_COMPATIBLE` (zamiast domyślnego `FILE`) sprawdza zgodność na poziomie **przewodowym i
JSON** (czy zmiana złamie serializację binarną ORAZ kodowanie JSON używane np. przez gRPC-Web/
grpc-gateway), nie tylko strukturę samych plików `.proto` — istotne, gdy API jest konsumowane
zarówno przez klientów gRPC natywnych (binarne), jak i przeglądarkę (JSON przez bramkę).
`ignore` wyklucza pliki oznaczone jako **wewnętrzne**, nieczęść publicznego kontraktu (np. typy
używane tylko wewnątrz jednego serwisu, nigdy nieeksponowane klientom) z kontroli zgodności wstecznej.

## Integracja z CI: bramka przed merge

```bash
#!/bin/sh
set -e
buf lint
buf breaking --against '.git#branch=main'
buf build -o /dev/null
echo "Kontrakt Protobuf: OK"
```

W prawdziwym repozytorium git (w odróżnieniu od testowego katalogu bez historii w tym skillu)
`--against '.git#branch=main'` porównuje bieżącą gałąź (np. pull request) wprost z gałęzią główną
bez potrzeby ręcznego tworzenia osobnego katalogu `baseline/` — `buf` sam wyciąga poprzednią wersję
plików `.proto` z historii git wskazanej gałęzi.

## Generowanie kodu TypeScript (typowy cel dla frontendu/Danaco Console)

```yaml
version: v2
plugins:
  - remote: buf.build/bufbuild/es
    out: gen/ts
    opt: target=ts
```

Analogicznie do generatora Go z przepisu 11 głównego pliku, ale dla TypeScript (`bufbuild/es` —
popularny, nowoczesny generator kodu Protobuf dla ekosystemu JS/TS) — przydatne przy integracji
kontraktu Protobuf z klientem webowym pisanym w TypeScript, w duchu podobnym do generowanego
kontraktu `shared/contract.ts` w projektach z własnym kontraktem JSON (`kontrakt-zrodlo-prawdy`),
tyle że dla API opartego o Protocol Buffers zamiast własnego formatu JSON.

## Diagnostyka: różnica między `buf lint` a walidacją samego `protoc`

`protoc --proto_path=. proto/przyklad.proto -o /dev/null` (sam kompilator, bez `buf`) sprawdza
**wyłącznie poprawność składniową i semantyczną** (czy plik się w ogóle kompiluje) — nie zgłosi
żadnej z sześciu uwag stylu z przepisu 2 głównego pliku (błędna struktura katalogów, brak
wersjonowania, camelCase zamiast snake_case, współdzielony typ request/response). `buf lint` to
**warstwa dodatkowa nad** samą poprawnością składniową, nie jej zamiennik — plik może być
jednocześnie w pełni poprawny dla `protoc` i pełen uwag stylu dla `buf lint`.

## Struktura katalogów zalecana przez regułę `DIRECTORY_SAME_PACKAGE`

Reguła z przepisu 2 głównego pliku (`Files with package "X" must be within a directory "X"`)
wymusza konwencję, w której ścieżka katalogu **odzwierciedla** nazwę pakietu kropka-po-kropce
zamienioną na ukośniki:

| Nazwa pakietu | Wymagana ścieżka katalogu |
|---|---|
| `danaco.przyklad.v1` | `danaco/przyklad/v1/` |
| `danaco.console.kontrakt.v2` | `danaco/console/kontrakt/v2/` |

Ta konwencja (identyczna z Javą/Go dla pakietów) ułatwia nawigację po dużym repozytorium z wieloma
usługami — ścieżka pliku od razu mówi, do jakiego pakietu/wersji API należy, bez otwierania pliku.

## Uwaga o koszcie sieciowym generatorów zdalnych

Przepis 11 głównego pliku potwierdził, że `buf generate` z `remote: buf.build/...` faktycznie
łączy się z siecią (rejestr BSR) przy każdym wywołaniu, żeby pobrać/zweryfikować wskazaną wersję
pluginu — w piaskownicy produkcyjnego agenta (sieć tylko przez pośrednik HTTP(S) na porcie 443)
powinno to przejść bez dodatkowej konfiguracji, bo `buf.build` odpowiada po zwykłym HTTPS. Dla
w pełni offline pracy (bez żadnego zapytania sieciowego) rozważ lokalne pluginy zainstalowane jako
zwykłe programy (`protoc-gen-go` w `PATH`) zamiast wariantu `remote:` w `buf.gen.yaml`.

## Podsumowanie testowanego środowiska

Wszystkie przepisy tego skilla przetestowano na `buf 1.73.0` na serwerze ns341156, w katalogu bez
prawdziwej historii git (stąd wariant `--against KATALOG`, nie `--against '.git#...'`, w przepisie
6 głównego pliku) — w repozytorium produkcyjnym z historią git wariant oparty na tagu/gałęzi jest
wygodniejszy i nie wymaga ręcznego utrzymywania osobnego katalogu `baseline/`.
Sam plik binarny `buf` nie wymaga żadnej dodatkowej konfiguracji poza `buf.yaml` w katalogu roboczym
zadania, co czyni go łatwym do włączenia w dowolny istniejący skrypt powłoki agenta bez zależności
od reszty środowiska projektu.
To istotna zaleta przy wdrażaniu `buf` jako jednorazowej bramki jakości w zadaniu agenta, bez
potrzeby wcześniejszej, złożonej konfiguracji środowiska.
