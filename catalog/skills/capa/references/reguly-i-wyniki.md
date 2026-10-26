---
skill: capa
danaco-id: danaco-id-1307
program: capa
plik: references/reguly-i-wyniki.md
temat: "capa: czytanie wyników (tabele, ATT&CK, MBC, adresy), przestrzenie nazw, filtrowanie, własne reguły w składni wersji 9, duże pliki"
---

# Reguły i wyniki capa

## Kiedy czytać ten plik

Czytaj, gdy trzeba zamienić wynik capa na wniosek w raporcie (tabele ATT&CK i MBC, adresy funkcji), gdy piszesz
własną regułę albo gdy analizujesz większy plik i musisz zawęzić zakres.

## Czytanie wyniku

Wynik tekstowy ma cztery bloki:

| Blok | Zawartość |
|---|---|
| nagłówek | skróty MD5, SHA-1, SHA-256, rodzaj analizy (`static`), system, format, architektura, ścieżka |
| MITRE ATT&CK | taktyki, techniki i identyfikatory (np. `T1059`) powiązane z dopasowanymi regułami; blok pojawia się, gdy reguły mają tagi ATT&CK |
| MBC (Malware Behavior Catalog) | cele i zachowania z identyfikatorami (np. `Writes File [C0052]`) |
| Capability i Namespace | nazwa reguły (w nawiasie liczba dopasowań) i grupa, np. `host-interaction/file-system/write` |

Przestrzeń nazw układa możliwości w drzewo: `host-interaction/` (plik, proces, sieć, rejestr), `communication/`
(HTTP, DNS, gniazda), `data-manipulation/` (szyfrowanie, kodowanie, skróty), `anti-analysis/`, `persistence/`,
`load-code/`, `executable/` (cechy samego pliku). Przy raporcie grupuj ustalenia według pierwszego członu.

`-v` dodaje do każdej możliwości zakres (`instruction`, `basic block`, `function`, `file`) i adresy dopasowań.
`-vv` pokazuje drzewo cech, które dały dopasowanie (`api: fopen @ 0x…`, `string: …`, `characteristic: loop`), czyli
dowód, na którym opiera się wniosek. Adresy są względne do obrazu pliku (adres wirtualny).

## Filtrowanie

- `-t SŁOWO` pozostawia reguły, których nazwa lub pole meta zawiera słowo (np. `-t "write"`).
- `--restrict-to-functions 0x401000,0x402000` ogranicza analizę do funkcji o podanych adresach (w analizie statycznej).
- `-f elf` albo `-f pe` wymusza format, gdy autodetekcja pomyliła plik; `-f sc64` czyta surowy kod 64-bitowy.
- `--os linux` wskazuje system, gdy nagłówek go nie zawiera.

## JSON

`capa -j plik` zwraca obiekt z kluczami `meta` i `rules`. W `meta` stoją m.in. `version`, `analysis.format`,
`analysis.os`, `analysis.arch`, `analysis.layout` (funkcje i bloki) i liczniki cech; w `rules` — obiekt na
dopasowaną regułę z `meta` (nazwa, `namespace`, `attack`, `mbc`, `scopes`) i `matches` (lista par: adres, drzewo
cech). Do raportu wystarczy lista nazw reguł z przestrzeniami nazw i identyfikatorami ATT&CK:

```bash
capa -j plik | python3 -c "
import json, sys
for nazwa, r in sorted(json.load(sys.stdin)['rules'].items()):
    print(nazwa, '|', r['meta'].get('namespace'), '|', [a['id'] for a in r['meta'].get('attack', [])])"
```

## Własne reguły (składnia capa 9)

Reguła to plik YAML z blokiem `rule` zawierającym `meta` i `features`:

```yaml
rule:
  meta:
    name: zapisuje plik przez fputs
    namespace: host-interaction/file-system/write
    authors:
      - Danaco
    scopes:
      static: function
      dynamic: process
  features:
    - and:
      - os: linux
      - api: fputs
```

- `scopes.static` wskazuje, w jakiej jednostce reguła ma zachodzić: `function`, `basic block`, `instruction`, `file`.
- Cechy łączysz spójnikami `and`, `or`, `not` i `N or more`. Typowe cechy: `api:` (import lub wywołanie), `string:`,
  `number:`, `mnemonic:`, `characteristic:`, `os:`, `arch:`, `format:`.
- Katalog z regułami wskazujesz opcją `-r katalog/`; capa wtedy stosuje **tylko** wskazane reguły. Reguły
  wbudowane do porównania trzeba skopiować z wydania reguł capa, którego tu nie ma.
- Błąd „legacy rule detected (rule.meta.scope)” oznacza zapis ze starej składni; zamień `scope:` na blok `scopes`.

## Duże pliki i czas

Czas analizy rośnie z liczbą funkcji. Dla pliku wielomegabajtowego uruchom najpierw `capa -q plik` z
`timeout 600 nice -n 10` i `TMPDIR` w katalogu projektu; przy niepowodzeniu zawęź zakres do wybranych funkcji.
Pliki Go, Rust i duże aplikacje .NET mają tysiące funkcji i długi czas; wynik traktuj jako wskazówkę, nie dowód.

## Rozsądny raport

Podaj: skróty pliku, format i architekturę, wersję capa (`9.4.0`), listę możliwości pogrupowaną według przestrzeni
nazw z identyfikatorami ATT&CK i MBC, cechy dowodowe dla najważniejszych ustaleń (`-vv`) oraz zastrzeżenie, że
analiza była statyczna. Nie wnioskuj o złośliwości z pojedynczej możliwości.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `capa` · danaco-id-1307 · plik `references/reguly-i-wyniki.md`
