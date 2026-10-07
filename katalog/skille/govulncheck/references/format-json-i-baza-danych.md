# govulncheck — struktura wyjścia JSON i praca z bazą podatności (materiał uzupełniający)

## 1. Struktura strumienia `-format json`

Wyjście `-format json` to sekwencja niezależnych obiektów JSON zapisanych jeden za drugim (bez
przecinków między nimi, bez otaczającej tablicy) — trzeba je parsować strumieniowo, a nie jako
jeden dokument. Typy obiektów pojawiające się w strumieniu (na podstawie testu z tego serwera,
plik `wynik.json` ~400 KB dla modułu z 33 modułami-zależnościami):

- `{"config": {...}}` — dokładnie raz, na początku: wersje `scanner_name`, `scanner_version`,
  `db`, `db_last_modified`, `go_version`, `scan_level`, `scan_mode`.
- `{"SBOM": {"go_version": ..., "modules": [...]}}` — dokładnie raz: pełna lista modułów Go
  widocznych w grafie zależności (nie tylko podatnych) — to jest de facto uproszczony SBOM.
- `{"finding": {...}}` — jeden na każdą znalezioną podatność/trafienie pośrednie: pola `osv`
  (identyfikator GO-YYYY-NNNN), `fixed_version`, `trace` (lista klatek wywołania z `function`,
  `position` — plik:linia:kolumna — gdy dostępne w trybie `symbol`/`source`).
- `{"progress": {...}}` — komunikaty o postępie skanowania (opcjonalne, zależnie od wersji).

### 1.1. Parsowanie w Pythonie (dekoder wielokrotny)

```python
import json

decoder = json.JSONDecoder()
with open("wynik.json") as f:
    text = f.read()
pos = 0
obiekty = []
while pos < len(text):
    text_reszta = text[pos:].lstrip()
    if not text_reszta:
        break
    pos += len(text[pos:]) - len(text_reszta)
    obj, konec = decoder.raw_decode(text, pos)
    obiekty.append(obj)
    pos = konec

findings = [o["finding"] for o in obiekty if "finding" in o]
print(f"Liczba trafień: {len(findings)}")
for f in findings:
    osv = f["finding"]["osv"] if "finding" in f else f.get("osv")
```

### 1.2. Parsowanie w Go (dekoder strumieniowy — naturalny dla tego formatu)

```go
dec := json.NewDecoder(f)
for dec.More() {
    var msg struct {
        Config  *ConfigMessage  `json:"config,omitempty"`
        SBOM    *SBOMMessage    `json:"SBOM,omitempty"`
        Finding *FindingMessage `json:"finding,omitempty"`
    }
    if err := dec.Decode(&msg); err != nil {
        break
    }
    // przetwórz msg.Finding itd.
}
```

To jest właściwy, oficjalny sposób konsumowania wyjścia `govulncheck -format json` (biblioteka
`golang.org/x/vuln/exp/govulncheck` eksportuje dokładnie takie typy) — bezpieczniejszy niż
próba sklejenia tekstu w jedną tablicę JSON.

## 2. Praca z lokalną kopią bazy podatności

Domyślnie `govulncheck` pobiera dane z `https://vuln.go.dev` przy każdym uruchomieniu (z lokalnym
cache HTTP między uruchomieniami — stąd powtórne skany tego samego dnia bywają szybsze). Dla
środowisk bez zaufanego dostępu do internetu albo z restrykcyjną piaskownicą (jak Nexus, gdzie
sieć idzie przez pośrednika ograniczonego do adresów publicznych), dwie opcje:

1. **Zaufać pośrednikowi** (rozwiązanie obecne): `vuln.go.dev` jest adresem publicznym, ruch
   przechodzi przez `POSREDNIK` ustawiony przez `run_program` — to działa bez dodatkowej
   konfiguracji, potwierdzone testem (przepis 9 w SKILL.md, pełny skan z pobraniem świeżej bazy
   w 0,8 s).
2. **Lokalne lustro bazy** przez `-db file:///ścieżka`: baza `vuln.go.dev` jest publikowana też
   jako zwykłe repozytorium plików w formacie zgodnym z `x/vulndb`, które można sklonować i
   trzymać lokalnie, odświeżając np. raz dziennie zadaniem w tle. Zaleta: odporność na przerwę w
   łączności pośrednika; wada: trzeba pilnować aktualności lustra (podatności odkryte po dacie
   synchronizacji nie będą widoczne). Nie było potrzeby testować tego wariantu na tym serwerze,
   bo wariant 1 działa, ale warto go mieć przygotowanego jako plan B dla trybu pracy bez sieci.

## 3. Interpretacja kodów wyjścia

Sprawdzone empirycznie na tym serwerze (`echo $?` po każdym wywołaniu):

| Kod | Znaczenie |
|---|---|
| 0 | brak podatności dosięgalnych (na wybranym poziomie `-scan`) |
| 3 | znaleziono podatności dosięgalne z kodu — **to jest normalny, oczekiwany wynik przy realnym trafieniu, nie awaria** |
| inny (np. 1, 2) | błąd narzędzia — zły moduł Go, brak sieci, zły argument |

W `run_program` (i w każdej bramce CI zbudowanej na tym narzędziu) traktuj **3** jako "raport
gotowy, są ustalenia do pokazania użytkownikowi", a nie jako powód do przerwania zadania z
błędem — inaczej agent zgłosi awarię wykonania zamiast pokazać treściwy raport bezpieczeństwa.

Dla porównania: `go vet`/`go build` przy błędzie kompilacji zwracają kod 1 bez rozróżnienia
"są ustalenia" vs "narzędzie nie zadziałało" — `govulncheck` jest tu wyjątkowo precyzyjny i
warto to wykorzystać w logice agenta zamiast wrzucać wszystkie niezerowe kody do jednego worka
"błąd zadania".
