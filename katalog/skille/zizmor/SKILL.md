---
name: zizmor
description: "Wykrywa luki bezpieczeństwa w workflow i akcjach GitHub Actions oraz w konfiguracji Dependabot (zizmor 1.30.1): wstrzyknięcie kodu przez szablon ${{ }} w run:, niebezpieczne wyzwalacze (pull_request_target, workflow_run), nadmiarowe permissions, akcje nieprzypięte do hasha, poświadczenia zostawione przez checkout, sekrety; poprawki automatyczne --fix, wynik JSON, SARIF i adnotacje GitHub. Używaj zawsze przy przeglądzie katalogu .github/workflows, przed scaleniem zmian w CI, przy audycie repozytorium klienta i gdy pada pytanie, czy CI lub GitHub Actions są bezpieczne. Poprawność składni workflow sprawdza actionlint, sekrety w historii gitleaks, błędy w kodzie semgrep."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie zizmor (z --offline bez sieci i tokenu); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0092
  program: zizmor
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.30.1"
---

# zizmor — bezpieczeństwo GitHub Actions

zizmor czyta `.github/workflows/*.yml`, `action.yml`, `dependabot.yml` i konfiguracje pre-commit i
zgłasza wzorce prowadzące do przejęcia CI: kod z PR uruchomiony z uprawnieniami repozytorium
bazowego, wstrzyknięcie powłoki przez tytuł PR, akcje podmienialne przez autora (tag zamiast hasha).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `zizmor` → `/danaco-nexus/danaco-programs/bezpieczenstwo/zizmor/srodowisko/bin/zizmor` (natywna binarka) |
| wersja | 1.30.1 |
| sieć | bez `--offline` część audytów pyta `api.github.com` (i chce tokenu); pliki lokalne skanuj zawsze z `--offline` |
| czas | 0,1 s na workflow |
| kody wyjścia | 0 — brak ustaleń; inne niezerowe (próba: 14) — są ustalenia, wartość koduje wagi, nie liczbę; 3 — nic nie zebrano |

Kiedy co innego: składnia i typy wyrażeń w workflow — `actionlint`; sekrety w historii git —
`gitleaks`, `trufflehog`; błędy w kodzie aplikacji — `semgrep`, `opengrep`; Dockerfile — `hadolint`,
`trivy config`; IaC (Terraform, Kubernetes) — `checkov`, `trivy config`.

## Najważniejsze audyty

| Identyfikator | Co znaczy | Naprawa |
|---|---|---|
| `template-injection` | `${{ github.event… }}` wstawione w `run:` — tytuł PR staje się kodem powłoki | przekaż przez `env:` i używaj `$ZMIENNA` |
| `dangerous-triggers` | `pull_request_target`, `workflow_run` z sekretami repozytorium bazowego | `pull_request`; jeśli konieczne — bez checkoutu kodu PR |
| `unpinned-uses` | `uses: akcja@v4` zamiast pełnego SHA | `uses: akcja@<40 znaków SHA> # v4.3.0` |
| `artipacked` | checkout bez `persist-credentials: false` zostawia token w `.git/config` | `persist-credentials: false` |
| `excessive-permissions` | `write-all` albo brak `permissions:` | `permissions: {}` na górze, minimalne na zadaniu |
| `cache-poisoning`, `secrets-inherit`, `bot-conditions` | zatrute cache wydań, dziedziczenie wszystkich sekretów, warunek po nazwie bota | według opisu ustalenia (`--show-audit-urls always`) |

## Przepisy

### Audyt workflow i liczby według wagi

```bash przepis
mkdir -p .github/workflows && cp "$SKILL_DIR/assets/workflow-podatny.yml" .github/workflows/pr.yml
zizmor --offline --format json .github/workflows/pr.yml > wynik.json 2>/dev/null || echo "kod=$?"
jq -r '.[] | "\(.ident) \(.determinations.severity) \(.determinations.confidence)"' wynik.json | sort
# oczekiwane: kod=14
# oczekiwane: template-injection High High
# oczekiwane: dangerous-triggers High Medium
# oczekiwane: unpinned-uses High High
```

Domyślna persona `regular` ukrywa ustalenia o niskiej pewności (w podsumowaniu „N suppressed”).
`--persona auditor` pokazuje wszystko (audyt repozytorium klienta), `--persona pedantic` dokłada
uwagi stylistyczne. W kontroli traktuj kod `!= 0` jako „są ustalenia”, liczby bierz z JSON.

### Poprawki automatyczne

```bash przepis
mkdir -p .github/workflows && cp "$SKILL_DIR/assets/workflow-podatny.yml" .github/workflows/pr.yml
zizmor --offline --fix=all . >/dev/null 2>&1 || true
grep -E 'persist-credentials|GITHUB_EVENT_PULL_REQUEST_TITLE: ' .github/workflows/pr.yml
# oczekiwane: persist-credentials: false
# oczekiwane: GITHUB_EVENT_PULL_REQUEST_TITLE: ${{ github.event.pull_request.title }}
```

`--fix` (domyślnie `safe`, `all` także niebezpieczne) nadpisuje pliki w miejscu — uruchamiaj
w repozytorium git i przejrzyj `git diff`. Poprawki istnieją tylko dla części audytów: wyzwalacza,
uprawnień i przypięcia hasha nie naprawi sam.

### Poprawny workflow przechodzi czysto

```bash przepis
mkdir -p .github/workflows
cat > .github/workflows/ci.yml <<'EOF'
on:
  pull_request:
permissions: {}
jobs:
  test:
    runs-on: ubuntu-latest
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@08eba0b27e820071cde6df949e0beb9ba4906955 # v4.3.0
        with:
          persist-credentials: false
      - env:
          TYTUL: ${{ github.event.pull_request.title }}
        run: 'echo "PR - $TYTUL"'
EOF
zizmor --offline . 2>&1 | tail -1
# oczekiwane: No findings to report
```

Wzór bezpiecznego workflow: `pull_request`, `permissions: {}` na górze i minimalne na zadaniu, akcja
przypięta do SHA z wersją w komentarzu, `persist-credentials: false`, dane zdarzenia przez `env:`.

### Wyjątki: komentarz w linii i plik konfiguracji

```bash przepis
sed 's|      - uses: actions/checkout@v4|      - uses: actions/checkout@v4 # zizmor: ignore[unpinned-uses]|' "$SKILL_DIR/assets/workflow-podatny.yml" > w.yml
zizmor --offline --format json w.yml 2>/dev/null | jq -r '[.[].ident] | sort | join(" ")' || true
printf 'rules:\n  dangerous-triggers:\n    disable: true\n' > zizmor.yml
zizmor --offline --config zizmor.yml --format json w.yml 2>/dev/null | jq -r '[.[].ident] | sort | join(" ")' || true
# oczekiwane: artipacked dangerous-triggers template-injection
# oczekiwane: artipacked template-injection
```

`# zizmor: ignore[audyt]` wycisza jedno miejsce; `zizmor.yml` (wykrywany w katalogu repozytorium albo
`.github/`, albo `--config`) wyłącza audyty lub konfiguruje je. Każdy wyjątek uzasadnij w przeglądzie;
`--no-ignores` pokazuje także wyciszone.

## Raport i CI

- `--format sarif` — do code scanning; `--format github` — komendy `::warning file=…,line=…::` jako
  adnotacje na diffie PR.
- `--min-severity high`, `--min-confidence medium` — zawężenie kontroli (kod wyjścia nadal niezerowy,
  jeśli coś zostało).
- Wejście: plik, katalog (zbiera workflow, akcje, dependabot; `--collect=workflows,actions`), albo
  `właściciel/repo@ref` — to ostatnie wymaga sieci i tokenu GitHub, tylko na wyraźne zlecenie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no inputs collected`, kod 3 | błąd YAML (np. `run: echo "PR: $X"` — dwukropek ze spacją) jest tylko ostrzeżeniem | popraw YAML, w kontroli `--strict-collection` |
| bez `--offline` błędy sieci albo żądanie tokenu | audyty online | `--offline` |
| po scaleniu nadal `unpinned-uses` | tag zamiast SHA | pełny SHA z komentarzem wersji; aktualizacje przez Dependabot |
| `--fix` zmienił pliki bez przeglądu | poprawki w miejscu | uruchamiaj w repozytorium git, `git diff` |
| „N suppressed” w podsumowaniu | persona `regular` | `--persona auditor` przy audycie |

## Pliki paczki

- `assets/workflow-podatny.yml` — workflow z czterema typowymi lukami; użyj do sprawdzenia działania
  i jako przykład „przed” przy wyjaśnianiu ustaleń klientowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zizmor` · danaco-id-0092 · plik `SKILL.md`
