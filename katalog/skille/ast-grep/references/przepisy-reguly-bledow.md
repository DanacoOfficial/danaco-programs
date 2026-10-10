---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/przepisy-reguly-bledow.md
temat: "Reguły wykrywające klasy błędów: proces od jednego błędu do reguły z testem, strojenie fałszywych trafień na prawdziwym kodzie, skala skanu"
---

# Reguły wykrywające klasy błędów

Kiedy czytać ten plik: po naprawieniu błędu („ten sam wzorzec jest gdzie indziej?”), przy pisaniu
reguły do CI i przy ocenie, ile fałszywych trafień zestaw da na prawdziwym kodzie.

## Od błędu do reguły: pięć kroków

1. **Wyizoluj wzorzec błędu.** Dwa przypadki złe i dwa dobre, w tym jeden podchwytliwy (komentarz,
   napis, nazwa tylko podobna). Przykład: `wg.Add(1)` wewnątrz `go func() { … }()` jest błędem
   (Wait może wrócić przed Add), a `wg.Add(1)` przed instrukcją `go` nie.
2. **Najprostszy wzorzec, który trafia.** `$WG.Add($N)`. Jeśli nie trafia, drzewo
   (`skladnia-wzorcow.md`): w Go pojedynczy argument wymaga kontekstu z selektorem.
3. **Kontekst relacją.** `inside: { kind: go_statement, stopBy: end }` ogranicza do wnętrza gorutyny.
4. **Test, który potrafi paść.** `scripts/nowa-regula.py` dopisuje regułę i test jednym poleceniem,
   a przy porażce przywraca pliki. Dobry zestaw testów ma więcej przypadków `valid` niż `invalid`.
5. **Skan prawdziwego kodu i strojenie.** Liczba trafień, przegląd dziesięciu losowych, każde
   fałszywe trafienie to poprawka reguły (`not`, `constraints`, `ignores`), a nie wyłączenie reguły.

## Strojenie na prawdziwym kodzie: co się wydarzyło

Zestaw przeskanowano na dziewięciu klonach (Go, TypeScript, Python, Rust). Poprawki reguł, które z
tego wynikły i które widać w zestawie:

| Obserwacja | Reguła | Poprawka |
|---|---|---|
| 61 trafień `await` w pętli w projekcie `ky`, prawie wszystkie w testach, gdzie kolejność jest celowa | `ts-await-w-petli` | `ignores` dla plików testowych; pętle `while` (strumienie, ponawianie) pominięte |
| `console.log` w testach i przykładach | `ts-console` | `ignores` dla plików testowych, wyjątek wewnątrz `catch` |
| `pickle.loads(pickle.dumps(x))` w testach jednostkowych `httpx` | `py-pickle` | `ignores` dla testów |
| `requests.get(...)` bez `timeout` w 69 testach `requests` 2.9.0 | `py-requests-bez-timeout` | `ignores` dla testów; w kodzie biblioteki 0 trafień |
| `hashlib.sha1(...)` jako skrót nonce w `httpx` | `py-skrot-md5-sha1` | pozostaje trafieniem; komunikat każe dopisać `usedforsecurity=False` z komentarzem |
| `Optional['Wezel']` z odwołaniem w cudzysłowie po zamianie na `|` przestaje działać przy wykonaniu | `py-typing-optional` | `constraints` wyklucza argument zawierający napis |

Skan czterech nowoczesnych projektów daje mało trafień (zazwyczaj kilka do kilkudziesięciu), bo ich
autorzy używają lintera. Reguły zestawu zarabiają na starszym kodzie: skan całego drzewa serwera (164 689
plików, `-j 4`) trwał 46 s (19 s przy powtórzeniu, gdy pliki są w pamięci podręcznej systemu) i dał 41 814 trafień, z czego 6 434 z 6 474 plików z trafieniem leżało w katalogu `budowa/chromium` (kod zewnętrzny, który
w raporcie dla zespołu należy wykluczyć: `--globs '!**/chromium/**'`).

## Waga reguły a CI

| Waga | Zachowanie | Kiedy |
|---|---|---|
| `error` | `scan` kończy się kodem 1 | błąd poprawności lub bezpieczeństwa, dla którego nie ma wyjątków w kodzie |
| `warning` | kod 0, wpis w raporcie | ryzyko wydajnościowe, styl; podnieś do `error` flagą `--error` na nowym kodzie |
| `hint` | kod 0 | modernizacja |

Wprowadzanie reguły do starego projektu: najpierw `scan --json=stream | wc -l` (ile istniejących
trafień), potem albo poprawka masowa, albo `--warning=ID` na starym katalogu i `--error=ID` na zmienionych
plikach (`git diff --name-only`), żeby dług nie blokował pracy, a nowy kod go nie powiększał.

## Reguły a linter języka

| Potrzeba | Wybór |
|---|---|
| reguła istnieje w `ruff`, `eslint`, `golangci-lint`, `clippy` | linter: zna typy, ma dopracowane wyjątki |
| zasada własna projektu (zakazane wywołanie, konwencja, migracja) | ast-grep |
| jeden mechanizm dla kilku języków w jednym repozytorium | ast-grep (ten zestaw) |
| bezpieczeństwo z przepływem danych (SQL z żądania HTTP do zapytania) | `semgrep` |

Zestaw dubluje część reguł linterów celowo (np. `py-goly-except` ma odpowiednik w `ruff`), żeby
repozytorium bez konfiguracji lintera miało minimalną siatkę bezpieczeństwa; w projekcie z linterem
wyłącz duplikaty (`--off=ID`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/przepisy-reguly-bledow.md`
