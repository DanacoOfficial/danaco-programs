---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/wlasne-zapytanie-ql.md
temat: "Własne zapytanie QL z testem codeql test run: przepływ danych, metadane, pakiet, oczekiwany wynik"
---

# Własne zapytanie QL z testem

Kiedy czytać ten plik: gdy zestawy standardowe milczą o Twoim frameworku albo firmowym opakowaniu, a wzorzec wymaga przepływu danych.
Najpierw sprawdź, czy wystarczy model źródła i ujścia (`references/modele-ramy-wlasne.md`): to krótsza droga, bo używa gotowych zapytań.

## Układ pakietu

```
assets/zapytania/
  codeql-workspace.yml          provide: ["*/qlpack.yml", "qlpack.yml"]
  qlpack.yml                    name: danaco/zapytania-python, dependencies: codeql/python-all
  surowe-sql-z-parametru.ql     zapytanie
  testy/
    qlpack.yml                  extractor: python, zależność od pakietu zapytań
    Test.py                     kod z adnotacjami [V:] i [S:]
    oczekiwany-wynik.txt        wynik zapytania z wierszami komentarza (nagłówek, stopka)
    Test.qlref                  jeden wiersz: surowe-sql-z-parametru.ql (tworzysz sam)
    Test.expected               oczekiwany wynik: oczekiwany-wynik.txt bez wierszy `//` i pustych
```

Zapytanie to konfiguracja przepływu (`DataFlow::ConfigSig` z `isSource` i `isSink`), instancja `TaintTracking::Global<...>`
i `select` w kształcie `path-problem`: ujście, początek ścieżki, koniec ścieżki, wiadomość. Wymagane metadane:
`@kind path-problem`, `@id`, `@problem.severity`; dla bezpieczeństwa także `@security-severity` i tag `external/cwe/cwe-NNN`.

```ql
module ParametrDoSurowegoSql implements DataFlow::ConfigSig {
  predicate isSource(DataFlow::Node zrodlo) {
    zrodlo = API::moduleImport("wewnetrzne_ramy").getMember("pobierz_parametr").getACall()
  }
  predicate isSink(DataFlow::Node ujscie) {
    ujscie = API::moduleImport("wewnetrzne_ramy").getMember("surowe_sql").getACall().getArg(0)
  }
}
```

`API::moduleImport(...).getMember(...).getACall()` opisuje wywołanie funkcji z modułu bez znajomości jego kodu; działa także
dla biblioteki, której nie ma w bazie.

## Test

```bash
cd assets/zapytania
printf 'surowe-sql-z-parametru.ql\n' > testy/Test.qlref
grep -v '^//' testy/oczekiwany-wynik.txt | sed '/^$/d' > testy/Test.expected
codeql test run testy --threads=4
```

`Test.qlref` i `Test.expected` nie mogą mieć wierszy komentarza, dlatego w paczce leży ich treść z nagłówkiem (`oczekiwany-wynik.txt`).

Pierwsze uruchomienie kompiluje zapytanie (ok. 50 s) i wypisuje różnicę między `Test.expected` a wynikiem. Gdy wynik jest
zamierzony: `mv testy/Test.actual testy/Test.expected` (albo `codeql test accept`). **Najpierw przeczytaj wynik**: oczekiwany
plik ma zawierać dokładnie jedno ujście (linia `[V:sqli]`), a bezpieczne sobowtóry (`sql_z_parametrami`, stałe zapytanie) nie mogą się pojawić.
Test, którego oczekiwanie zaakceptowałeś bez czytania, potwierdza tylko, że zapytanie jest deterministyczne.

Katalog `testy/NAZWA.testproj` powstaje przy teście i jest wynikiem pracy; usuń go po teście i nie dodawaj do repozytorium.

## Zapytanie proste (typ problem)

Wzorzec bez przepływu (np. każde `os.system`) zapisujesz jako `@kind problem` z `from API::CallNode c where ... select c, "komunikat"`;
przykład w `SKILL.md` (przepis „Własne zapytanie”). Jednorazowy podgląd bez metadanych:
`codeql query run --database=BAZA --output=w.bqrs plik.ql` i `codeql bqrs decode --format=csv w.bqrs`.

## Uruchomienie własnego pakietu na projekcie

```bash
codeql database analyze BAZA assets/zapytania/surowe-sql-z-parametru.ql --format=sarif-latest --output=w.sarif
```

W CI pakiet dołączasz w `codeql-config.yml` (`queries: - uses: ./zapytania`; plik `assets/codeql-config.yml`).

## Czego unikać

- Źródło zbyt szerokie (`isSource` = każde wywołanie) daje szum nie do przeczytania; ogranicz do jednego API.
- Brak testu negatywnego: zapytanie, które zgłasza wszystko, przechodzi test z samym przypadkiem prawdziwym.
- `@id` bez przestrzeni nazw firmy: koliduje z zapytaniami standardowymi w SARIF.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/wlasne-zapytanie-ql.md`
