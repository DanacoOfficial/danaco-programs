---
name: grpcurl
description: "Klient gRPC z wiersza poleceń (grpcurl 1.9.4), odpowiednik curl dla gRPC: lista usług i opis metod przez refleksję serwera albo z plików .proto i protoset, wywołanie metody z JSON (-d, -d @ ze stdin), nagłówki metadanych, kody statusu gRPC w kodzie wyjścia, odzyskanie schematu .proto i protoset z działającego serwera, szablon żądania (-msg-template). Używaj zawsze, gdy pada „grpcurl”, „wywołaj metodę gRPC”, „sprawdź usługę gRPC”, „jakie metody ma ten serwer gRPC”, „health check gRPC”, „odzyskaj .proto z serwera”, „test API gRPC bez pisania klienta”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/grpcurl); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0727
  program: grpcurl
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.9.4"
---

# grpcurl — klient gRPC z JSON

grpcurl zamienia JSON na wiadomości protobuf, wywołuje metodę po HTTP/2 i wypisuje odpowiedź jako JSON.
Schemat bierze z jednego z trzech źródeł: refleksji serwera, plików `-proto` albo pliku `-protoset`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `grpcurl` → `kod/grpcurl/program/grpcurl` (binarka Go) |
| wersja | grpcurl v1.9.4 |
| kody wyjścia | 0 sukces; 1 błąd połączenia lub użycia; przy błędzie gRPC 64 + kod statusu (NotFound 5 → 69, InvalidArgument 3 → 67) |
| serwer do prób | `scripts/serwer-grpc.sh` uruchamia własną instancję Qdrant z refleksją (`qdrant` z katalogu programów) |

Flagi podawaj **przed** adresem i nazwą metody — grpcurl przestaje czytać flagi na pierwszym argumencie
pozycyjnym (`describe -msg-template X` kończy się „Too many arguments”).

## Przepisy

### Lista usług i health check przez refleksję

```bash przepis
# limit: 120
trap 'sh "$SKILL_DIR/scripts/serwer-grpc.sh" stop' EXIT
A=$(sh "$SKILL_DIR/scripts/serwer-grpc.sh" start 17594)
grpcurl -plaintext "$A" list
grpcurl -plaintext "$A" grpc.health.v1.Health/Check
grpcurl -plaintext "$A" describe qdrant.Collections.Create | head -3
# oczekiwane: grpc.health.v1.Health
# oczekiwane: qdrant.Points
# oczekiwane: "status": "SERVING"
# oczekiwane: rpc Create ( .qdrant.CreateCollection ) returns ( .qdrant.CollectionOperationResponse );
```

`-plaintext` jest potrzebne dla serwera bez TLS; przy TLS z własnym CA: `-cacert ca.pem`, przy certyfikacie
samopodpisanym tylko do prób `-insecure`.

### Wywołania z JSON, także ze stdin

```bash przepis
# limit: 120
trap 'sh "$SKILL_DIR/scripts/serwer-grpc.sh" stop' EXIT
A=$(sh "$SKILL_DIR/scripts/serwer-grpc.sh" start 17596)
grpcurl -plaintext -d '{"collection_name":"faktury","vectors_config":{"params":{"size":3,"distance":"Cosine"}}}' \
  "$A" qdrant.Collections/Create
grpcurl -plaintext -d '{"collection_name":"faktury","wait":true,"points":[{"id":{"num":1},"vectors":{"vector":{"dense":{"data":[0.1,0.2,0.3]}}},"payload":{"nr":{"string_value":"FV/1"}}}]}' \
  "$A" qdrant.Points/Upsert | grep status
echo '{"collection_name":"faktury","vector":[0.1,0.2,0.31],"limit":1,"with_payload":{"enable":true}}' \
  | grpcurl -plaintext -d @ "$A" qdrant.Points/Search | grep -E 'stringValue|"num"'
# oczekiwane: "result": true
# oczekiwane: "status": "Completed"
# oczekiwane: "num": "1"
# oczekiwane: "stringValue": "FV/1"
```

Pola w żądaniu możesz pisać w snake_case z `.proto` albo w camelCase; odpowiedź zawsze jest w camelCase
(`string_value` → `stringValue`). Liczby 64-bitowe wracają jako napisy (`"num": "1"`). Pola z wartością
domyślną są pomijane — `-emit-defaults` je pokazuje.

### Błąd gRPC jako kod wyjścia

```bash przepis
# limit: 120
trap 'sh "$SKILL_DIR/scripts/serwer-grpc.sh" stop' EXIT
A=$(sh "$SKILL_DIR/scripts/serwer-grpc.sh" start 17598)
grpcurl -plaintext -d '{"collection_name":"brak"}' "$A" qdrant.Collections/Get 2> blad.txt || echo "kod $?"
grep Code blad.txt
grpcurl -plaintext -format-error -d '{"collection_name":"brak"}' "$A" qdrant.Collections/Get 2>&1 | grep '"code"' || true
# oczekiwane: kod 69
# oczekiwane: Code: NotFound
# oczekiwane: "code": 5,
```

Kod wyjścia 64 + status gRPC pozwala w skrypcie odróżnić „nie ma zasobu” (69) od błędu połączenia (1).
`-format-error` wypisuje błąd jako JSON do dalszej obróbki.

### Schemat bez serwera: protoset i szablon żądania

```bash przepis
cat > faktura.proto <<'PROTO'
syntax = "proto3";
package faktury.v1;
message FakturaRequest { string numer = 1; int64 kwota_groszy = 2; }
message FakturaReply { bool przyjeta = 1; }
service Faktury { rpc Wystaw(FakturaRequest) returns (FakturaReply); }
PROTO
protoc --descriptor_set_out=faktury.protoset --include_imports faktura.proto
grpcurl -protoset faktury.protoset list
grpcurl -protoset faktury.protoset -msg-template describe faktury.v1.FakturaRequest | tail -4
# oczekiwane: faktury.v1.Faktury
# oczekiwane: "numer": "",
# oczekiwane: "kwotaGroszy": "0"
```

Protoset (z `protoc` albo `-protoset-out` z działającego serwera) to samowystarczalny opis schematu: do
dokumentacji i wywołań bez źródeł `.proto` i bez refleksji na produkcji. `-proto-out-dir KATALOG` odtwarza
z refleksji pliki `.proto` (bez komentarzy).

## Opcje warte zapamiętania

| Opcja | Kiedy |
|---|---|
| `list [USŁUGA]`, `describe SYMBOL` | usługi, metody, wiadomości |
| `-d JSON`, `-d @` | treść żądania; `@` czyta ze stdin (strumień wielu wiadomości) |
| `-proto PLIK -import-path KAT`, `-protoset PLIK` | schemat bez refleksji |
| `-H 'authorization: Bearer …'` | metadane do wywołania i refleksji; tylko do RPC: `-rpc-header` |
| `-max-time S`, `-connect-timeout S` | limit czasu całego wywołania i połączenia |
| `-emit-defaults`, `-format text` | pola domyślne; format tekstowy protobuf zamiast JSON |
| `-protoset-out PLIK`, `-proto-out-dir KAT` | zapis schematu odczytanego z serwera |
| `-v`, `-vv` | nagłówki i trailery odpowiedzi, czasy |

## Pułapki

- **Brak refleksji** — `list` kończy się „server does not support the reflection API”; podaj `-proto` albo
  `-protoset`.
- **Kolejność flag** — wszystkie przed adresem i metodą.
- **Tokeny w `-H`** trafiają do historii powłoki i listy procesów — czytaj je ze zmiennej (`-H "authorization:
  Bearer $TOKEN"`), nigdy nie wpisuj wartości wprost.
- **Porty** — nie łącz się na ślepo z 6333/6334 i portami usług Nexusa; własne próby prowadź na własnej
  instancji (`scripts/serwer-grpc.sh`) i zawsze ją zatrzymuj (`trap … EXIT`).
- **Liczby int64 jako napisy** w JSON odpowiedzi — nie porównuj ich jak liczb w `jq` bez `tonumber`.

## Kiedy nie grpcurl

- REST i zwykłe HTTP — `curl`, `hurl`; testy API z asercjami — `hurl` albo `newman`;
- kompilacja `.proto` i kodowanie bajtów — `protoc`; lint i zmiany łamiące — `buf`;
- obciążenie usługi gRPC — `k6` z modułem gRPC, nie pętla grpcurl.

## Pliki paczki

- `scripts/serwer-grpc.sh` — `start [PORT]` uruchamia w bieżącym katalogu instancję Qdrant z refleksją gRPC
  i czeka na health check, `stop` ją zatrzymuje; używaj do prób i nauki wywołań.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `grpcurl` · danaco-id-0727 · plik `SKILL.md`
