---
name: protoc
description: "Kompiluje pliki .proto do kodu wiadomości Protobuf wbudowanymi generatorami (Python z .pyi, C++, Java, Kotlin, C#, PHP, Ruby, Objective-C), koduje i dekoduje komunikaty binarne (także bez schematu przez --decode_raw) i zapisuje deskryptor schematu (protoset) do dystrybucji (protoc 36.2). Używaj zawsze, gdy pada „wygeneruj klasy z pliku .proto”, „kod protobuf dla Pythona albo C++”, „co jest w tym binarnym komunikacie protobuf”, „zrób protoset dla grpcurl”, „sprawdź, czy .proto się kompiluje”, także gdy użytkownik nie wymienia protoc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/protoc); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0823
  program: protoc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "36.2"
---

# protoc — kompilator Protocol Buffers

Binarka `/danaco-nexus/danaco-programs/kod/protoc/program/bin/protoc` (`libprotoc 36.2`), działa
offline. Typy well-known (`google/protobuf/timestamp.proto`, `any.proto`, `struct.proto`…) są wbudowane
— importy działają bez dodatkowego `-I`; surowe pliki leżą w
`/danaco-nexus/danaco-programs/kod/protoc/program/include` dla narzędzi, które ich potrzebują.

## Generatory na serwerze

| Wyjście | Stan |
|---|---|
| `--python_out`, `--pyi_out`, `--cpp_out`, `--java_out`, `--kotlin_out`, `--csharp_out`, `--php_out`, `--ruby_out`, `--rbs_out`, `--objc_out` | wbudowane, działają |
| `--rust_out` | eksperymentalny: bez `--rust_opt=experimental-codegen=enabled` kończy się kodem 1 |
| `--go_out`, `--go-grpc_out`, wtyczki TS/JS i gRPC | brak `protoc-gen-*` w PATH: „program not found or is not executable” |

Kod Pythona wymaga biblioteki `protobuf` w tej samej linii wersji (protoc 36 ↔ Python `protobuf` 7.36);
ma ją `python-analiza` (7.36.2), systemowy `python3` jej nie ma. Kod Go i gRPC: zainstaluj wtyczki do
katalogu projektu (`GOBIN=$PWD/bin go install google.golang.org/protobuf/cmd/protoc-gen-go@latest`,
wymaga sieci) i dodaj `--go_opt=paths=source_relative`, bo bez tego pliki trafiają do ścieżki
z `go_package`.

## Przepisy

Generowanie kodu Pythona i C++ oraz sprawdzenie, że wygenerowany moduł działa z biblioteką
`protobuf` (serializacja, odczyt, JSON z nazwami camelCase):

```bash przepis
bash "$SKILL_DIR/scripts/faktura-proto.sh"
mkdir -p py cpp
protoc -I. --python_out=py --pyi_out=py --cpp_out=cpp faktura.proto
ls py cpp
cd py && python-analiza -c "
import faktura_pb2 as f
from google.protobuf import json_format
x = f.Faktura(numer='FV/1/2026', kwota_groszy=12300)
print(len(x.SerializeToString()), json_format.MessageToJson(x, indent=None))"
# oczekiwane: faktura_pb2.pyi
# oczekiwane: faktura.pb.h
# oczekiwane: {"numer": "FV/1/2026", "kwotaGroszy": "12300"}
```

Kodowanie komunikatu z formatu tekstowego, odczyt z przyjętym schematem i bez schematu.
`--decode_raw` pokazuje numery pól — pierwsze narzędzie, gdy nie wiadomo, co jest w bajtach:

```bash przepis
bash "$SKILL_DIR/scripts/faktura-proto.sh"
printf 'numer: "FV/1/2026" kwota_groszy: 12300 waluta: "PLN"\n' \
  | protoc -I. --encode=faktury.v1.Faktura faktura.proto > f.bin
wc -c < f.bin
protoc -I. --decode=faktury.v1.Faktura faktura.proto < f.bin
protoc --decode_raw < f.bin
# oczekiwane: 19
# oczekiwane: kwota_groszy: 12300
# oczekiwane: 3: "PLN"
```

Ciche zepsucie danych przy złej ewolucji schematu: nowa wersja ponownie użyła numeru 3 dla innego pola.
Dane zapisane starym schematem czytają się bez błędu, ale waluta trafia do pola `nip`:

```bash przepis
bash "$SKILL_DIR/scripts/faktura-proto.sh"
mkdir -p v2 && sed 's/string waluta = 3;/string nip = 3;/' faktura.proto > v2/faktura.proto
printf 'numer: "FV/1/2026" waluta: "PLN"\n' | protoc -I. --encode=faktury.v1.Faktura faktura.proto > f.bin
protoc -Iv2 --decode=faktury.v1.Faktura v2/faktura.proto < f.bin && echo "kod wyjścia: $?"
protoc -I. --print_free_field_numbers faktura.proto | grep Faktura
# oczekiwane: nip: "PLN"
# oczekiwane: kod wyjścia: 0
# oczekiwane: free: 5-INF
```

Deskryptor schematu (protoset) z zależnościami i typowe błędy wywołania — brak katalogu wyjściowego
i brak wtyczki Go:

```bash przepis
bash "$SKILL_DIR/scripts/faktura-proto.sh"
protoc -I. --descriptor_set_out=faktury.protoset --include_imports faktura.proto && echo "protoset: $(wc -c < faktury.protoset) B"
protoc -I. --python_out=brak faktura.proto 2>&1 || true
# opcja-spoza-pomocy: --go_out — wyjście wtyczki protoc-gen-go (pomoc wymienia tylko generatory wbudowane)
protoc -I. --go_out=. faktura.proto 2>&1 || true
# oczekiwane: protoset:
# oczekiwane: brak/: No such file or directory
# oczekiwane: protoc-gen-go: program not found or is not executable
```

## Opcje warte zapamiętania

- `-I KATALOG` (`--proto_path`) — korzeń importów; ścieżka pliku w wywołaniu musi leżeć pod jednym
  z `-I`, inaczej „File does not reside within any path specified using --proto_path”.
- `--descriptor_set_out=PLIK --include_imports` — samowystarczalny schemat dla
  `grpcurl -protoset` i narzędzi bez dostępu do źródeł.
- `--dependency_out=PLIK` — lista zależności w formacie make (przebudowa w `Makefile`).
- `--error_format=msvs` — błędy w formacie rozpoznawanym przez edytory; `--fatal_warnings` — ostrzeżenia
  kończą się kodem 1 (do CI).
- `--print_free_field_numbers` — wolne numery pól przy dopisywaniu nowych.

## Pułapki

- **Katalog wyjściowy musi istnieć** — `protoc` go nie tworzy („No such file or directory”).
- **Numer pola to jego tożsamość** — zmiana typu albo ponowne użycie numeru nie daje żadnego błędu
  przy odczycie (przepis 3). Usunięte pole zawsze zastępuj `reserved N; reserved "nazwa";`, a każdą
  zmianę sprawdzaj `buf breaking`.
- **Wersja biblioteki** — kod z protoc 36 wymaga `protobuf` ≥ 7.36 w Pythonie; starsza biblioteka
  zgłasza `VersionError` przy imporcie.
- **Wygenerowany kod** ma nagłówek „DO NOT EDIT” — zmiany rób w `.proto` i generuj ponownie.
- Wyniki generowania trzymaj w katalogu projektu, próby w `$TMPDIR`; `~` jest zamknięty do zapisu.

## Kiedy nie protoc

- Lint stylu, zgodność wsteczna, formatowanie i generowanie z pliku konfiguracji — `buf`
  (ma też `protoc_builtin:` z tymi samymi generatorami).
- Wywołanie działającej usługi gRPC — `grpcurl` (przyjmuje protoset z tego programu).
- Klient REST z OpenAPI — `openapi-generator` albo `kiota`; typy z przykładowego JSON — `quicktype`.

## Powiązane programy

`buf`, `grpcurl`, `python-analiza` (biblioteka `protobuf` 7.36 do uruchamiania kodu Pythona), `go`.

## Pliki paczki

- `scripts/faktura-proto.sh` — tworzy w bieżącym katalogu `faktura.proto` (wiadomość z polem
  `Timestamp` i usługa); używaj do prób i w przepisach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `protoc` · danaco-id-0823 · plik `SKILL.md`
