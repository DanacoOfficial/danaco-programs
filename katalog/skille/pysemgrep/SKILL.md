---
name: pysemgrep
description: "Pythonowa część CLI Semgrep 1.177.0 (pysemgrep): scan z lokalnymi regułami tak jak semgrep, ślad błędu Pythona do diagnozy, a przede wszystkim serwer MCP Semgrep (pysemgrep mcp, stdio lub HTTP) z narzędziami semgrep_scan, semgrep_scan_with_custom_rule, get_abstract_syntax_tree, semgrep_rule_schema. Sięgaj po ten skill, gdy semgrep kończy się błędem i potrzebny jest ślad z Pythona, gdy agent albo aplikacja ma skanować kod przez protokół MCP własną regułą, albo gdy trzeba wyłączyć telemetrię serwera MCP. Do zwykłego skanu, testów reguł (semgrep test), walidacji i trybu PR używaj semgrep; ten sam format reguł w otwartym forku ma opengrep."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka: dziennik i ustawienia w katalogu konta, bez sprawdzania wersji); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0084
  program: pysemgrep
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.177.0"
---

# pysemgrep

`pysemgrep` → nakładka `/danaco-nexus/danaco-programs/bin/pysemgrep` → środowisko
`/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko`. Nakładka kieruje dziennik i
ustawienia do `/danaco-nexus/danaco-cache/konta/<konto>/semgrep` (inaczej `PermissionError` na `~/.semgrep`)
i wyłącza metryki skanu. Silnik dopasowania jest ten sam co w `semgrep`; różni się warstwa CLI.

## pysemgrep czy semgrep

| Potrzeba | Polecenie |
|---|---|
| skan, kontrola `--error`, SARIF, tryb PR | `semgrep scan` (skill semgrep) |
| testy i walidacja reguł | `semgrep test`, `semgrep validate` — pysemgrep nie ma tych poleceń |
| `show`, `lsp` | tylko `semgrep` |
| ślad błędu z Pythona, gdy `semgrep` zgłasza niejasny błąd | `pysemgrep scan … --debug` |
| serwer MCP dla agenta lub aplikacji | `pysemgrep mcp -t stdio` albo `-t streamable-http -p PORT` |

Polecenia pysemgrep: `scan`, `ci`, `mcp`, `login`, `publish`, `install-semgrep-pro`. Logowanie,
publikacja i silnik Pro wymagają konta semgrep.dev i sieci — na serwerze ich nie używaj.

## Telemetria serwera MCP

`pysemgrep mcp` włącza śledzenie OpenTelemetry do Semgrep (ślad z identyfikatorem w Datadog, metryki
skanu, informacje git o repozytorium) niezależnie od `SEMGREP_SEND_METRICS=off` z nakładki.
Wyłącza je wyłącznie zmienna `SEMGREP_MCP_DISABLE_TRACING=true` — ustawiaj ją zawsze; skrypt paczki
robi to sam. Kod klienta jest poufny i nie może opuszczać serwera w metadanych.

## Przepisy

### Skan lokalnymi regułami z kodem kontroli

```bash przepis
mkdir app && cp "$SKILL_DIR/assets/aplikacja-probna.py" app/app.py
nice -n 10 pysemgrep scan --metrics off --no-git-ignore -q --jobs 4 --config /danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly/python/flask --error --json -o w.json app || echo "kod=$?"
jq -r '.results[] | "\(.start.line) \(.check_id | split(".") | .[-1])"' w.json
# oczekiwane: kod=1
# oczekiwane: 8 tainted-sql-string
# oczekiwane: 11 subprocess-injection
# limit: 300
```

### Serwer MCP: lista narzędzi

```bash przepis
timeout 120 python3 "$SKILL_DIR/scripts/mcp-klient.py" narzedzia | sort | paste -sd' '
# oczekiwane: semgrep_scan semgrep_scan_supply_chain semgrep_scan_with_custom_rule
# limit: 300
```

### Serwer MCP: skan własną regułą bez telemetrii

```bash przepis
printf 'rules:\n- id: system-call\n  pattern: os.system(...)\n  message: os.system z danymi\n  languages: [python]\n  severity: ERROR\n' > r.yaml
printf 'import os\nos.system("ls " + x)\n' > b.py
timeout 120 python3 "$SKILL_DIR/scripts/mcp-klient.py" regula r.yaml b.py || echo "kod=$?"
# oczekiwane: b.py:2 system-call ERROR
# oczekiwane: kod=1
# limit: 300
```

Serwer w trakcie wywołania wysyła żądanie `roots/list` i czeka na odpowiedź klienta — prosty potok
`printf … | pysemgrep mcp` zawiesza się na nim; klient z paczki odpowiada katalogiem bieżącym.

### Rejestracja serwera MCP w kliencie

```bash przepis-bez-uruchomienia
# powód: zmienia konfigurację klienta MCP konta; wykonuj tylko na polecenie
claude mcp add semgrep --env SEMGREP_MCP_DISABLE_TRACING=true -- pysemgrep mcp -t stdio
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Tracing initialized … datadoghq.com` na stderr | telemetria MCP włączona | `SEMGREP_MCP_DISABLE_TRACING=true` |
| potok do `pysemgrep mcp` wisi | serwer czeka na odpowiedź `roots/list` | `scripts/mcp-klient.py` albo pełny klient MCP |
| `No such command 'test'` | pysemgrep nie ma `test`, `validate`, `show`, `lsp` | `semgrep` |
| kod 7 | brak lub błąd pliku reguł (`--config`) | ścieżka z lokalnego lustra reguł |
| kod 0 mimo trafień | brak `--error` | `--error` |
| `extra.lines` = `requires login` | wersja OSS bez konta | treść czytaj z pliku po `start.line` |
| ostrzeżenie `IncompleteFieldDefinitionWarning` przy starcie MCP | pydantic w środowisku | nieszkodliwe |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/aplikacja-probna.py` | mała, celowo podatna aplikacja Flask (SQL z f-stringa, `shell=True`) do sprawdzania reguł |
| `scripts/mcp-klient.py` | lista narzędzi serwera MCP albo skan plików własną regułą przez MCP, z wyłączoną telemetrią; wzór klienta z obsługą `roots/list` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pysemgrep` · danaco-id-0084 · plik `SKILL.md`
