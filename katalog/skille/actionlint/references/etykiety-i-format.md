# actionlint — pełna lista etykiet runnerów, format JSON, checklista bezpieczeństwa

## Pełna lista etykiet GitHub-hosted potwierdzona testem (komunikat błędu `actionlint` 1.7.12)

Gdy `runs-on` wskazuje nieznaną etykietę, `actionlint` wypisuje PEŁNĄ, aktualną (wg wersji binarium)
listę poprawnych wartości — przechwycona bezpośrednio z testu na ns341156:

```
windows-latest, windows-latest-8-cores, windows-2025, windows-2025-vs2026, windows-2022,
windows-11-arm, ubuntu-slim, ubuntu-latest, ubuntu-latest-4-cores, ubuntu-latest-8-cores,
ubuntu-latest-16-cores, ubuntu-24.04, ubuntu-24.04-arm, ubuntu-22.04, ubuntu-22.04-arm,
macos-latest, macos-latest-xlarge, macos-latest-large, macos-26-intel, macos-26-xlarge,
macos-26-large, macos-26, macos-15-intel, macos-15-xlarge, macos-15-large, macos-15,
macos-14-xlarge, macos-14-large, macos-14, self-hosted, x64, arm, arm64, linux, macos, windows
```

Kilka wniosków praktycznych z tej listy:
- `self-hosted`, `x64`/`arm`/`arm64`, `linux`/`macos`/`windows` to etykiety **składowe** — self-hosted
  runnery deklaruje się zwykle jako LISTĘ kilku takich etykiet naraz (`runs-on: [self-hosted, linux,
  x64]`), nie jedną egzotyczną nazwą — dopiero własne, DODATKOWE etykiety (np. `moj-serwer`) trzeba
  zadeklarować w `actionlint.yaml` (patrz niżej), bo `actionlint` nie ma jak zgadnąć nazw nadanych
  przez administratora infrastruktury klienta.
- Lista zawiera zarówno bieżące (`-latest`), jak i przypięte wersje (`-24.04`, `-22.04`, `-2022`,
  `-2025`) — przy audycie starszego workflow klienta warto sprawdzić, czy używana przypięta wersja
  nadal jest na tej liście (GitHub okresowo wycofuje najstarsze obrazy).
- Ta lista jest wbudowana w binarium `actionlint` i aktualizuje się WYŁĄCZNIE przy aktualizacji samego
  narzędzia — jeśli GitHub doda nowy obraz systemowy nazajutrz po wydaniu używanej wersji
  `actionlint`, narzędzie będzie fałszywie zgłaszać go jako nieznany, dopóki nie zostanie
  zaktualizowane. Przy takim fałszywym alarmie na NOWĄ, prawdziwą etykietę GitHub — `-ignore
  'runner-label'` punktowo, nie ogólne zignorowanie wszystkich błędów.

## Pełny schemat pól JSON (`-format '{{json .}}'`)

Potwierdzony rzeczywistym wyjściem na ns341156:

```json
{
  "message": "label \"ubuntu-nieistnieje\" is unknown. available labels are ...",
  "filepath": ".github/workflows/zly-runner.yml",
  "line": 5,
  "column": 14,
  "kind": "runner-label",
  "snippet": "    runs-on: ubuntu-nieistnieje\n             ^~~~~~~~~~~~~~~~~~",
  "end_column": 31
}
```

Pole `kind` jest kluczowe do budowy własnej bramki jakości w skrypcie agenta — grupuje błędy wg
kategorii (`runner-label`, `expression`, `shellcheck`, `syntax-check` i inne) niezależnie od
dokładnej treści komunikatu, która może się zmieniać między wersjami. Przykładowy filtr w `jq`,
żeby wypisać tylko błędy dotyczące bezpieczeństwa (wyrażenia z niezaufanymi danymi):

```bash
actionlint -format '{{json .}}' .github/workflows/*.yml | \
  jq -s '[.[] | select(.message | contains("potentially untrusted"))]'
```

## Checklista bezpieczeństwa workflow (wyprowadzona z przetestowanych ustaleń)

1. **Żadne pole z danymi od użytkownika zewnętrznego** (`github.event.issue.title`,
   `github.event.pull_request.title`, `github.event.comment.body`, `github.head_ref` i podobne) **nie
   trafia bezpośrednio do treści `run:`** — zawsze przez zmienną środowiskową (`env:`), zgodnie z
   naprawą potwierdzoną w przepisie 5.4 głównego pliku skilla.
2. **Uruchom `actionlint` na KAŻDYM pliku w `.github/workflows/`**, nie tylko na tym, który akurat
   edytujesz — wstrzyknięcie może już istnieć w starszym, niedotykanym od dawna pliku.
3. **Sprawdź `permissions:` na poziomie workflow/joba** — `actionlint` sam tego nie ocenia
   (wykracza poza jego zakres), ale skoro już przeglądasz plik pod kątem bezpieczeństwa, brak
   jawnego `permissions: contents: read` (czyli domyślne, szerokie uprawnienia tokena) to osobne,
   warte sprawdzenia ryzyko przy okazji tej samej kontroli.
4. **`pull_request_target` z checkout kodu z forka** to osobna, poważna klasa ryzyka (token z
   uprawnieniami do repozytorium bazowego uruchamiający kod z niezaufanego forka) — `actionlint` nie
   wykrywa tego wprost jako oddzielnej reguły, ale każde użycie `pull_request_target` w pliku
   klienta zasługuje na ręczny przegląd niezależnie od czystego wyniku `actionlint`.
5. **Włącz kontrolę jako krok pre-commit/pre-push** (`lefthook`, patrz jego skill) w repozytoriach,
   gdzie `.github/workflows/` zmienia się choćby okazjonalnie — koszt (dziesiątki milisekund,
   sekcja 6 głównego pliku) jest znikomy wobec ceny wykrytego dopiero po fakcie wstrzyknięcia.

## Minimalny szablon `.github/actionlint.yaml`

Do generowania automatycznie: `actionlint -init-config` (nie testowane bezpośrednio w tej sesji, ale
udokumentowane jako opcja `--help`; bezpieczna, nieinteraktywna operacja tworząca plik). Ręczny
szablon z potwierdzonym polem `self-hosted-runner` (przepisy 5.7–5.8 głównego pliku):

```yaml
self-hosted-runner:
  labels:
    - moj-serwer
    - nazwa-innego-runnera
```

Pamiętaj o warunku z sekcji 3 głównego pliku: ten plik jest wykrywany automatycznie tylko wewnątrz
repozytorium git (`actionlint` bez argumentów) — w przeciwnym razie wskazuj go jawnie
`-config-file .github/actionlint.yaml`.

## Format `-oneline` do szybkiego przeglądu w terminalu

Alternatywa dla domyślnego wielolinijkowego formatu (z fragmentem kodu i strzałką `^~~~`), gdy
zależy na zwięzłości — jedna linia na błąd, wygodne przy wielu plikach naraz albo przy przekierowaniu
do `wc -l` w celu samego zliczenia problemów bez ich treści:

```bash
actionlint -oneline .github/workflows/*.yml
# .github/workflows/zly-runner.yml:5:14: label "ubuntu-nieistnieje" is unknown ... [runner-label]
```

Do samej liczby błędów bez treści: `actionlint -oneline .github/workflows/*.yml | wc -l` — szybka
metryka do raportu zbiorczego agenta ("N problemów w M plikach workflow"), bez potrzeby parsowania
pełnego JSON, gdy interesuje tylko sama liczba.
