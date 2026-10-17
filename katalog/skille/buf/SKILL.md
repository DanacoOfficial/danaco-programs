---
name: buf
description: "Lintuje pliki Protobuf według reguł stylu, wykrywa zmiany łamiące zgodność kontraktu gRPC (względem katalogu, obrazu albo gałęzi gita), formatuje .proto, konwertuje komunikaty JSON↔binarny↔tekst i generuje kod wbudowanymi generatorami protoc (buf 1.73). Używaj zawsze, gdy pada „sprawdź pliki proto”, „czy ta zmiana API gRPC złamie klientów”, „breaking change w protobuf”, „sformatuj .proto”, „kontrola kontraktu proto w CI”, „wygeneruj kod z proto przez buf.gen.yaml”, także gdy użytkownik nie wymienia buf."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/buf); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0645
  program: buf
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.73.0"
---

# buf — lint, zgodność wsteczna i budowa kontraktów Protobuf

Pojedyncza binarka Go (`/danaco-nexus/danaco-programs/kod/buf/program/bin/buf`). Lint, `breaking`,
`build`, `format`, `convert` i `generate` z generatorami wbudowanymi w `protoc` działają offline.
Sieci potrzebują tylko rejestr BSR (`push`, `dep update`) i wtyczki zdalne `remote:`.

## Kiedy który podprogram

| Zadanie | Polecenie |
|---|---|
| styl i spójność API (nazwy, wersja pakietu, typy Request/Response) | `buf lint` |
| czy nowa wersja złamie klientów | `buf breaking --against '.git#branch=main'` albo `--against v1.binpb` |
| czy pliki się kompilują, obraz do porównań | `buf build -o obraz.binpb` |
| formatowanie | `buf format -w`; w CI `buf format -d --exit-code` |
| podgląd komunikatu w innym formacie | `buf convert proto --type pakiet.Typ --from -#format=json --to -#format=txtpb` |
| kod Pythona, C++, Javy… bez wtyczek | `buf generate` z `protoc_builtin:` w `buf.gen.yaml` |
| lista reguł i kategorii | `buf config ls-lint-rules`, `buf config ls-breaking-rules` |

Konfiguracja to `buf.yaml` w wersji `v2`: `modules[].path` (katalog z plikami `.proto`), `lint.use`
(`MINIMAL` ⊂ `BASIC` ⊂ `STANDARD`) i `breaking.use` (`WIRE` ⊂ `WIRE_JSON` ⊂ `PACKAGE` ⊂ `FILE`;
bez wpisu obowiązuje `FILE`). Struktura katalogów musi odpowiadać pakietowi: `package faktury.v1` →
`proto/faktury/v1/`, inaczej `PACKAGE_DIRECTORY_MATCH`.

## Przepisy

Lint pliku pisanego bez konwencji. Każde naruszenie to osobny wiersz `plik:wiersz:kolumna:opis`,
a kod wyjścia 100 zatrzymuje kontrolę:

```bash przepis
mkdir -p sklep && cat > sklep/sklep.proto <<'PROTO'
syntax = "proto3";
package sklep;
message produkt { string Nazwa = 1; }
service Uslugi { rpc Pobierz(produkt) returns (produkt); }
PROTO
buf lint && kod=0 || kod=$?
echo "kod wyjścia: $kod"
# oczekiwane: should be suffixed with a correctly formed version, such as "sklep.v1"
# oczekiwane: Field name "Nazwa" should be lower_snake_case
# oczekiwane: Service name "Uslugi" should be suffixed with "Service"
# oczekiwane: kod wyjścia: 100
```

Zmiana łamiąca względem zatwierdzonej wersji w gicie: zmiana typu pola i usunięcie pola bez
`reserved`. Tak wygląda krok CI na gałęzi PR (`--against '.git#branch=main'`):

```bash przepis
bash "$SKILL_DIR/scripts/modul-faktury.sh"
buf lint && echo "lint czysty"
git init -q && git add -A && git -c user.email=ci@danaco.pl -c user.name=ci commit -qm v1 && git branch -M main
sed -i 's/int64 kwota_groszy = 2;/string kwota = 2;/; /string waluta = 3;/d' proto/faktury/v1/faktury.proto
buf breaking --against '.git#branch=main' && kod=0 || kod=$?
echo "kod wyjścia: $kod"
# oczekiwane: lint czysty
# oczekiwane: changed type from "int64" to "string"
# oczekiwane: was deleted without reserving the number "3"
# oczekiwane: kod wyjścia: 100
```

Poprawna ewolucja (nowe pole z nowym numerem, `reserved` dla usuniętego) przechodzi porównanie
z obrazem poprzedniej wersji. Sama zmiana nazwy pola nie psuje formatu binarnego, ale zmienia nazwę
w JSON — `--error-format json` podaje identyfikator reguły do raportu:

```bash przepis
bash "$SKILL_DIR/scripts/modul-faktury.sh"
buf build -o v1.binpb
sed -i 's/  string waluta = 3;/  reserved 3;\n  reserved "waluta";\n  string nip = 4;/' proto/faktury/v1/faktury.proto
buf breaking --against v1.binpb && echo "zgodne z v1"
sed -i 's/kwota_groszy/kwota_brutto/' proto/faktury/v1/faktury.proto
buf breaking --against v1.binpb --error-format json > wynik.json || echo "kod wyjścia: $?"
cat wynik.json
# oczekiwane: zgodne z v1
# oczekiwane: "type":"FIELD_SAME_JSON_NAME"
# oczekiwane: kod wyjścia: 100
```

Formatowanie, konwersja komunikatu i generowanie kodu Pythona wbudowanym generatorem `protoc`
(bez wtyczek `protoc-gen-*`, które na serwerze nie są zainstalowane):

```bash przepis
bash "$SKILL_DIR/scripts/modul-faktury.sh"
buf format -d --exit-code >/dev/null && echo "format zgodny"
printf '{"numer":"FV/1/2026","kwotaGroszy":"12300"}' \
  | buf convert proto --type faktury.v1.Faktura --from -#format=json --to -#format=txtpb
printf 'version: v2\nplugins:\n  - {protoc_builtin: python, out: gen/py}\n  - {protoc_builtin: pyi, out: gen/py}\n' > buf.gen.yaml
buf generate && find gen -name '*.py*' | sort
# oczekiwane: format zgodny
# oczekiwane: kwota_groszy: 12300
# oczekiwane: gen/py/faktury/v1/faktury_pb2.py
# oczekiwane: gen/py/faktury/v1/faktury_pb2.pyi
```

## Kody wyjścia i wynik

- `0` — brak naruszeń; `100` — naruszenia lintu, zmiany łamiące albo różnice formatu przy
  `--exit-code`; `1` — błąd wywołania (zła ścieżka, błąd składni `.proto`, zły `buf.yaml`).
  W kontroli odróżniaj `1` od `100`, bo `1` to awaria narzędzia, a nie wynik.
- `--error-format`: `text` (domyślny), `json` (pole `type` = identyfikator reguły), `msvs`, `junit`,
  `github-actions` (adnotacje w PR).

## Pułapki

- **Porównanie bez `breaking.use`** działa w kategorii `FILE` — zgłasza też zmiany nazw i przeniesienia
  między plikami. Dla API z niezależnymi klientami to dobry wybór; gdy klient i serwer wdrażają się
  razem, wystarczy `WIRE_JSON` (binarny format i JSON).
- **Zmiana nazwy pola** nie psuje formatu binarnego, ale zmienia `json_name` — przy `WIRE_JSON`
  zgłaszana jako `FIELD_SAME_JSON_NAME`, bo klienci JSON (gRPC-Gateway, Connect) przestaną działać.
- **`buf format -d` kończy się kodem 0 mimo różnic** — w CI dodaj `--exit-code`.
- **Wtyczki `local: protoc-gen-go` i podobne nie istnieją na serwerze** (`executable file not found`).
  Offline generuj przez `protoc_builtin:` (python, pyi, cpp, java, kotlin, csharp, ruby, php, rust);
  kod Go i gRPC wymaga zainstalowania wtyczek (`go install` z `GOBIN` w katalogu projektu) albo
  `remote:` z siecią — kod źródłowy trafia wtedy do buf.build, więc nie używaj tego z kodem klienta
  bez zgody.
- **Pamięć podręczna** buf trafia do `$XDG_CACHE_HOME/buf` (`/danaco-nexus/danaco-cache/konta/<konto>/xdg`),
  bo `~` jest zamknięty do zapisu; nie zmieniaj tego ustawienia.
- **Obrazy i wyniki prób** zapisuj w katalogu projektu albo `$TMPDIR`; usuwasz przez `rm` (kosz).

## Kiedy nie buf

- Sam kompilator, `--decode_raw` binarnego komunikatu bez schematu, deskryptor do dystrybucji —
  `protoc`.
- Wywołanie działającej usługi gRPC — `grpcurl` (`buf curl` też istnieje, ale grpcurl lepiej
  obsługuje refleksję i protoset).
- Kontrakt REST/OpenAPI — `spectral` (lint) i `oasdiff` (zmiany łamiące); kontrakt JSON Schema —
  `jsonschema`.

## Powiązane programy

`protoc` (kompilator i kodowanie komunikatów), `grpcurl` (testy usług), `oasdiff` (to samo zadanie
co `buf breaking` dla OpenAPI), `go` (kompilacja wygenerowanego kodu Go).

## Pliki paczki

- `scripts/modul-faktury.sh` — tworzy w bieżącym katalogu moduł z `buf.yaml` v2 i
  `proto/faktury/v1/faktury.proto` zgodnym z regułami STANDARD; używaj do prób i w przepisach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `buf` · danaco-id-0645 · plik `SKILL.md`
