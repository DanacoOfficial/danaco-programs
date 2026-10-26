---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/demon-rest.md
temat: "Tryb demona ZAP: REST API, kolejność wywołań, czekanie na skan, sprzątanie procesu"
---

# Demon ZAP i REST API

Kiedy czytać ten plik: gdy skanem steruje program zewnętrzny (testy, skrypt wdrożenia) albo potrzebujesz zapytań, których plan nie wyrazi.

## Start i zatrzymanie

```bash
timeout 1800 zap -daemon -host 127.0.0.1 -port "$ZP" -config api.disablekey=true > demon.log 2>&1 &
ZPID=$!
trap 'curl -s "http://127.0.0.1:$ZP/JSON/core/action/shutdown/" >/dev/null 2>&1; kill $ZPID 2>/dev/null' EXIT
```

- Demon nasłuchuje na `127.0.0.1` i porcie `-port` (ten sam port to API i proxy). Gotowość po około 20 s: odpytuj `core/view/version/`.
- `api.disablekey=true` tylko na `127.0.0.1` na czas zadania; w innych przypadkach klucz API w zmiennej (`-config api.key=$KLUCZ`), nigdy w dzienniku ani w poleceniu zapisanym w historii.
- Zatrzymanie: `core/action/shutdown`, a gdy nie odpowiada — `kill` po zapisanym PID. Nigdy `pkill zap`.
- `-host 0.0.0.0` wystawia API każdemu w sieci: zakazane.

## Kolejność wywołań (skan klasyczny)

| Krok | Wywołanie | Czekanie |
|---|---|---|
| kontekst (opcjonalnie) | `context/action/newContext`, `includeInContext` | — |
| pająk | `spider/action/scan/?url=…` → `scan` (id) | `spider/view/status/?scanId=` do 100 |
| skan pasywny | — (działa sam) | `pscan/view/recordsToScan/` do 0 |
| skan aktywny | `ascan/action/scan/?url=…&recurse=true&scanPolicyName=…` | `ascan/view/status/?scanId=` do 100 |
| import API | `openapi/action/importUrl/?url=…&hostOverride=…` | — |
| alerty | `alert/view/alerts/?baseurl=…`, `alert/view/alertsSummary/` | po `recordsToScan = 0` |
| raport | `reports/action/generate/?title=…&template=traditional-json&reportDir=…` | — |

Parametry zapisuj z kodowaniem adresu (`curl --data-urlencode -G`). Alerty pobrane przed końcem skanu pasywnego są niepełne.

## Odczyt alertów

```bash
curl -s "$B/JSON/alert/view/alerts/?baseurl=$CEL" | jq -r '.alerts[] | "\(.risk)\t\(.pluginId)\t\(.name)\t\(.url)"'
```

W API pole `risk` to tekst (tłumaczony na język systemu), `riskcode` w raporcie planu jest liczbą. W skryptach bierz
`pluginId` i `confidence`. `alertsSummary` liczy wystąpienia na adresach, a raport planu — rodzaje alertów, więc liczby się różnią.

## Polityki i reguły przez API

`ascan/view/scanners/` wypisuje reguły z identyfikatorem i progiem domyślnym; `ascan/action/setScannerAlertThreshold`
i `setScannerAttackStrength` zmieniają je w polityce. Tak dobierasz identyfikatory do planu.

## Plan Automation Framework w demonie

`automation/action/runPlan/?filePath=…` uruchamia plan YAML i zwraca `planId`; stan: `automation/view/planProgress/?planId=`.
Czasem wygodniejsze niż `-cmd -autorun`, gdy demon ma żyć dłużej niż jeden skan.

## Pułapki

- Port `-port` zajęty przez poprzedni demon: start kończy się błędem w `demon.log`. Sprawdź `ss -ltnp` i zakończ **swój** proces po PID.
- Zapomniany demon trzyma kilkaset MB; dopisz `trap` w każdym skrypcie.
- Pierwszy start na pustym katalogu `-dir` pobiera dodatki (minuty); nakładka `zap` używa katalogu konta z gotowymi.
- Demon i proxy: ruch przeglądarki lub testów przez `127.0.0.1:$ZP` jako proxy jest rejestrowany i skanowany pasywnie — sposób na skan aplikacji jednostronicowej klikanej testem `playwright`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/demon-rest.md`
