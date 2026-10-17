---
name: actionlint
description: "Sprawdza pliki workflow GitHub Actions (.github/workflows/*.yml): składnię, etykiety runnerów, wyrażenia ${{ }}, wstrzyknięcia niezaufanych danych do kroków run i skrypty powłoki przez wbudowany shellcheck (actionlint 1.7.12). Używaj zawsze przy tworzeniu albo zmianie workflow GitHub Actions, przed PR-em zmieniającym CI, przy audycie bezpieczeństwa potoku CI klienta i gdy job pada na błędzie wyrażenia lub etykiety, nawet jeśli użytkownik mówi tylko o poprawieniu CI."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/actionlint), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0628
  program: actionlint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.7.12"
---

# actionlint — kontrola workflow GitHub Actions

Analizator statyczny rozumiejący semantykę GitHub Actions, a nie tylko YAML: zna pola kontekstów
(`github`, `matrix`, `needs`, `steps`), listę etykiet runnerów GitHub-hosted, typy wyrażeń
`${{ }}` i wie, które pola zdarzeń są niezaufane. Treść każdego kroku `run:` przepuszcza przez
`shellcheck` (jest w PATH). Działa offline, w milisekundach, niczego nie zapisuje.

## Kiedy sięgać, a kiedy po inny program

- Każda zmiana w `.github/workflows/` przed commitem albo PR-em — to podstawowa kontrola w CI.
- Audyt bezpieczeństwa potoku: wstrzyknięcie przez `github.event.*.title/body` w `run:`.
- Bezpieczeństwo głębiej (uprawnienia `GITHUB_TOKEN`, akcje bez przypiętego SHA, `pull_request_target`)
  sprawdza `zizmor` — uruchom oba, uzupełniają się.
- Zwykły YAML spoza Actions: `yamllint`. Sam skrypt `.sh`: `shellcheck`. Przebieg na GitHubie
  (logi, status): `gh run view`. GitLab CI, Jenkins: actionlint ich nie rozumie.

## Sposób użycia

Podawaj pliki wprost — działa w każdym katalogu, także poza repozytorium:

```bash przepis
mkdir -p .github/workflows
printf 'on: pull_request\njobs:\n  t:\n    runs-on: ubuntu-latst\n    steps:\n      - run: echo "${{ github.event.pull_request.title }}"\n' > .github/workflows/ci.yml
actionlint -oneline .github/workflows/ci.yml || echo "kod=$?"
# oczekiwane: label "ubuntu-latst" is unknown
# oczekiwane: is potentially untrusted
# oczekiwane: kod=1
```

Bez argumentów actionlint szuka `.github/workflows` w korzeniu repozytorium git. Poza repozytorium
kończy się komunikatem „no project was found” i kodem 3 — niczego nie sprawdził, więc w skrypcie
nie traktuj tego jak wyniku kontroli.

```bash przepis
mkdir -p .github/workflows && cp "$SKILL_DIR/assets/poprawny.yml" .github/workflows/
actionlint || echo "poza repozytorium kod=$?"
git init -q && actionlint && echo "w repozytorium: czysto"
# oczekiwane: no project was found
# oczekiwane: poza repozytorium kod=3
# oczekiwane: w repozytorium: czysto
```

Kody wyjścia: 0 — brak uwag, 1 — znalezione problemy, 2 — błędne wywołanie, 3 — błąd
krytyczny (brak projektu, zły plik konfiguracji). Brak wyjścia przy kodzie 0 to potwierdzenie
czystego pliku.

## Naprawa wstrzyknięcia

Pole kontrolowane przez autora issue albo PR wstawione wprost do `run:` jest interpretowane przez
powłokę jako kod (tytuł `$(curl …|sh)` wykona się w jobie). Przekaż je przez `env:` — zmienna
środowiskowa jest dla powłoki daną, nie kodem. Samo `-ignore` niczego nie naprawia.

```yaml
- env:
    TYTUL: ${{ github.event.pull_request.title }}
  run: echo "$TYTUL"
```

## Shellcheck w krokach run

```bash przepis
printf 'on: push\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - run: |\n          F=a\n          echo $F/$B\n' > sc.yml
actionlint -format '{{range $e := .}}{{$e.Kind}} {{$e.Line}}:{{$e.Column}} {{$e.Message}};{{end}}' sc.yml || true
actionlint -ignore 'SC2086' sc.yml && echo "po wyciszeniu SC2086: czysto"
# oczekiwane: shellcheck 6:9 shellcheck reported issue in this script: SC2086
# oczekiwane: po wyciszeniu SC2086: czysto
```

`-shellcheck=` (pusta wartość) wyłącza integrację całkowicie, `-ignore 'wzorzec'` ukrywa uwagi,
których treść pasuje do wyrażenia regularnego — wyciszaj punktowo, nigdy całą kategorię
bezpieczeństwa.

## Etykiety runnerów self-hosted

Własne etykiety (`runs-on: moj-serwer`) zgłasza jako nieznane, dopóki nie wpiszesz ich do
`.github/actionlint.yaml`. Plik jest wykrywany automatycznie tylko w repozytorium git; w katalogu
bez `.git` wskaż go jawnie przez `-config-file`.

```bash przepis
mkdir .github && printf 'self-hosted-runner:\n  labels:\n    - moj-serwer\n' > .github/actionlint.yaml
printf 'on: push\njobs:\n  a:\n    runs-on: moj-serwer\n    steps:\n      - run: echo ok\n' > s.yml
actionlint s.yml >/dev/null || echo "bez repozytorium i bez -config-file kod=$?"
actionlint -config-file .github/actionlint.yaml s.yml && echo "z -config-file: czysto"
# oczekiwane: bez repozytorium i bez -config-file kod=1
# oczekiwane: z -config-file: czysto
```

`actionlint -init-config` tworzy wzorcowy plik konfiguracji w bieżącym repozytorium.

## Pułapki

- Lista etykiet GitHub-hosted jest wbudowana w binarium 1.7.12; nowy obraz GitHuba, wydany po tej
  wersji, będzie zgłaszany jako nieznany — wtedy `-ignore 'runner-label'` dla tego jednego
  przypadku i zgłoszenie aktualizacji programu.
- Nie sprawdza, czy akcja z `uses:` istnieje ani czy wersja jest przypięta do SHA — to `zizmor`.
- Wynik do dalszej obróbki kieruj do potoku albo `$TMPDIR`; katalog domowy jest zamknięty do zapisu.

## Pliki paczki

- `references/format-i-konfiguracja.md` — czytaj, gdy budujesz raport z wielu plików (pola JSON,
  szablony `-format`), konfigurujesz `actionlint.yaml` (zmienne konfiguracji, ignorowanie per
  plik) albo wpinasz actionlint w pre-commit lub CI.
- `assets/poprawny.yml` — wzorcowy, czysty workflow do prób i jako punkt odniesienia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `actionlint` · danaco-id-0628 · plik `SKILL.md`
