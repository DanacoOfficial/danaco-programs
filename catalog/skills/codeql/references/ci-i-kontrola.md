---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/ci-i-kontrola.md
temat: "Integracja CodeQL z CI (GitHub), ze skryptem kontrola-codeql.sh i ze skanami semgrep, trivy, zap"
---

# CI i kontrola

Kiedy czytać ten plik: gdy analiza ma działać automatycznie przy każdej zmianie albo blokować scalenie.

## Trzy poziomy

| Poziom | Co | Pliki |
|---|---|---|
| kontrola lokalna, kod wyjścia | `kontrola-codeql.sh JĘZYK KATALOG [--blokuj error lub warning]`: baza, analiza, SARIF, `KONTROLA CODEQL: miejsca=N`, kod 1 przy wyniku o wadze ≥ progu | `scripts/kontrola-codeql.sh` |
| CI na GitHub | akcje `github/codeql-action` (init, analyze), macierz języków, SARIF na karcie bezpieczeństwa | `assets/ci-github.yml`, `assets/codeql-config.yml` |
| przed scaleniem w całym potoku | kolejność z innymi skanerami | poniżej |

`kontrola-codeql.sh` zwraca: 0 — brak wyników o wadze ≥ `--blokuj`, 1 — są, 3 — błąd uruchomienia (baza lub analiza).
Przykład z zestawem bez szumu i zapisem SARIF:

```bash
scripts/kontrola-codeql.sh javascript src --zestaw assets/zestaw-bez-szumu.qls --sarif codeql.sarif
# KONTROLA CODEQL: miejsca=4 (error 4, warning 0) ... kod 1
```

Katalog roboczy (baza, dzienniki) zakłada skrypt w `$TMPDIR` i usuwa po pracy, gdy podasz `--sarif` poza nim; `--katalog-roboczy KAT` zostawia go do oglądu.
Opcje: `--polecenie` (język kompilowany), `--threat-model all` (narzędzia CLI), `--model-packs PAKIET@WERSJA --pakiety KATALOG` (model frameworka).

## CI na GitHub (`assets/ci-github.yml`)

- macierz języków z `build-mode: none` dla Pythona, JavaScript/TypeScript i Javy/Kotlina oraz `autobuild` dla Go;
- `queries: security-extended` i `config-file` z `query-filters` do wyłączenia szumu;
- harmonogram tygodniowy: pełny audyt poza PR, bo analiza trwa dłużej niż skan wzorcami;
- uprawnienie `security-events: write` wymagane do wysłania SARIF; w zapytaniach własnych `uses: ./zapytania`.

W CI, które nie ma dostępu do serwera Danaco, workflow GitHub jest jedyną ścieżką; na danaco-nexus i w hakach gita używasz `kontrola-codeql.sh`.

## Kolejność przed scaleniem (odsyłacze, bez powtarzania)

1. `gitleaks` na zmianie i historii;
2. `semgrep` tylko na nowe trafienia (`--baseline-commit`) — szybka odpowiedź w PR;
3. `osv-scanner` albo `trivy` na zależności i obraz;
4. `danaco-quality-check --przed-scaleniem` — testy, lint, typy, mutanty zmiany (paczka `danaco-quality-check`);
5. **CodeQL**: na gałęzi głównej i w nocy (`schedule`), przed wydaniem jako kontrola `--blokuj error`;
6. po wdrożeniu na test: `zap`.

`danaco-quality-check` i CodeQL nie wywołują się nawzajem; wpinasz je obok siebie w haku lub CI. CodeQL odpowiada na pytanie „czy kod jest podatny”,
`danaco-quality-check` na pytanie „czy zmiana jest sprawdzona testami”; zielona jedna nie zastępuje drugiej.

## Zasady kontroli

- Próg zmieniasz osobnym commitem z powodem, nie przy okazji naprawy.
- Wyciszenie klasy szumu musi mieć pomiar (`pomiar-trafien.py`), nie przeczucie.
- Wyniki liczysz jako miejsca (ujście plik:linia). SARIF z wielu przebiegów scalasz `jq -s` i sumujesz miejsca bez duplikatów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/ci-i-kontrola.md`
