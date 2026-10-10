---
name: zap
description: "Dynamicznie skanuje działające strony i API pod kątem bezpieczeństwa (DAST) bez okna (ZAP 2.17.0): pająk, skan pasywny (brakujące nagłówki CSP, X-Frame-Options, nosniff, HSTS, flagi ciasteczek, wersja serwera), skan aktywny z ładunkami testowymi (XSS, SQL injection), plan Automation Framework w YAML z raportami JSON, Markdown, HTML i kodem wyjścia do CI, tryb demona z REST API. Używaj przed wdrożeniem strony lub API, przy pytaniu o nagłówki bezpieczeństwa, jako bramki bezpieczeństwa w CI i do pętli poprawka i ponowny skan; skan aktywny tylko na własnym środowisku testowym albo za zgodą klienta. Kod źródłowy to semgrep i opengrep, zależności i obrazy trivy, TLS testssl.sh, szablony znanych podatności nuclei."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie zap (nakładka: JDK 21, katalog roboczy w katalogu konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0091
  program: zap
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "2.17.0"
---

# zap — dynamiczny skan bezpieczeństwa aplikacji WWW

ZAP wysyła żądania do **działającej** aplikacji i ocenia odpowiedzi. Skan pasywny tylko obserwuje
odpowiedzi zebrane przez pająka i nie wysyła ataków. Skan aktywny wysyła zmodyfikowane żądania
z ładunkami testowymi — może zmieniać dane i obciążać serwer, dlatego tylko na własnym środowisku
testowym albo u klienta za pisemną zgodą, w uzgodnionym oknie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `zap` → nakładka → `bezpieczenstwo/zap/program/zap.sh` z JDK 21 |
| katalog roboczy | nakładka dodaje `-dir /danaco-nexus/danaco-cache/konta/<konto>/zap` (dodatki zainstalowane); nowy pusty `-dir` pobiera wszystkie dodatki od nowa — minuty i setki MB |
| czas i pamięć | plan pasywny na małej stronie 24 s, około 700 MB RAM; demon gotowy po około 20 s |
| kody wyjścia planu | 0 — czysto, 2 — przekroczony `warnLevel`, 1 — przekroczony `errorLevel` albo błąd planu |

Kiedy co innego: błędy w kodzie źródłowym — `semgrep`, `opengrep`, `codeql`; podatne wersje
bibliotek i obrazów — `trivy`, `osv-scanner`; protokoły i szyfry TLS — `testssl.sh`; znane
podatności z szablonów — `nuclei`; podgląd i modyfikacja ruchu — `mitmdump`; wydajność
i dostępność — `lighthouse`.

## Zasady

- Nigdy `zap --version` ani `zap --help`: podwójny myślnik uruchamia pełne GUI, które bez ekranu
  wisi bez końca. Flagi ZAP mają jeden myślnik; zawsze `-cmd` albo `-daemon` i zawsze `timeout`.
- Ścieżki w `-autorun`, `-quickout` i `reportDir` podawaj bezwzględne — względne wskazują katalog
  instalacji (`directory … is not writable`).
- Port proxy i API zawsze jawnie (`-port`), wolny; dwie instancje na tym samym porcie się wykluczają.
- W skryptach czytaj `riskcode` (0–3), nie `riskdesc` — opis ryzyka jest tłumaczony na język systemu.
- Komunikat `Couldn't create user preferences directory` dotyczy preferencji Javy w zamkniętym `~` — nieszkodliwy.

## Przepisy

Przepisy skanują lokalny cel `scripts/serwer-testowy.py` (dwie strony z odnośnikiem i formularzem
na wolnym porcie 127.0.0.1; z `--naglowki` wysyła komplet nagłówków bezpieczeństwa).

### Plan pasywny z raportem i kodem bramki

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-testowy.py" port.txt & SP=$!
sleep 1
sed "s|ADRES_CELU|http://127.0.0.1:$(cat port.txt)/|; s|KATALOG_RAPORTU|$PWD|" "$SKILL_DIR/assets/plan-pasywny.yaml" > plan.yaml
ZP=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
timeout 600 zap -cmd -port "$ZP" -autorun "$PWD/plan.yaml" > af.log 2>&1 || echo "kod=$?"
kill $SP
jq -r '.site[].alerts[] | "\(.riskcode) \(.pluginid) \(.name)"' zap-raport.json | sort -r
# oczekiwane: kod=2
# oczekiwane: 2 10038 Content Security Policy (CSP) Header Not Set
# oczekiwane: 1 10021 X-Content-Type-Options Header Missing
# limit: 900
```

Plan `assets/plan-pasywny.yaml`: `spider` → `passiveScan-wait` → `report` (traditional-json,
traditional-md) → `exitStatus` (`errorLevel: High`, `warnLevel: Medium`). Bez `passiveScan-wait`
raport bywa niepełny. Z `warnLevel: High` ten sam skan kończy się kodem 0.

### Ponowny skan po poprawce nagłówków

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-testowy.py" port.txt --naglowki & SP=$!
sleep 1
sed "s|ADRES_CELU|http://127.0.0.1:$(cat port.txt)/|; s|KATALOG_RAPORTU|$PWD|" "$SKILL_DIR/assets/plan-pasywny.yaml" > plan.yaml
ZP=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
timeout 600 zap -cmd -port "$ZP" -autorun "$PWD/plan.yaml" > af.log 2>&1 && echo "kod=0"
kill $SP
echo "alertow: $(jq '[.site[].alerts[]] | length' zap-raport.json)"
# oczekiwane: kod=0
# oczekiwane: alertow: 0
# limit: 900
```

Nagłówki celu: `Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; form-action 'self'`,
`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, nagłówek `Server` bez wersji. Tak wygląda
praca z ZAP: skan → poprawka konfiguracji serwera → ten sam plan → porównanie liczby alertów.

### Demon i REST API

```bash przepis
python3 "$SKILL_DIR/scripts/serwer-testowy.py" port.txt & SP=$!
sleep 1
ZP=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
timeout 600 zap -daemon -host 127.0.0.1 -port "$ZP" -config api.disablekey=true > d.log 2>&1 &
B=http://127.0.0.1:$ZP; C=http://127.0.0.1:$(cat port.txt)/
for i in $(seq 1 150); do curl -s $B/JSON/core/view/version/ | grep -q version && break; sleep 2; done
S=$(curl -s "$B/JSON/spider/action/scan/?url=$C" | jq -r .scan)
until [ "$(curl -s "$B/JSON/spider/view/status/?scanId=$S" | jq -r .status)" = 100 ]; do sleep 1; done
until [ "$(curl -s $B/JSON/pscan/view/recordsToScan/ | jq -r .recordsToScan)" = 0 ]; do sleep 1; done
curl -s "$B/JSON/alert/view/alerts/?baseurl=$C" | jq -r '[.alerts[].pluginId] | unique | join(" ")'
curl -s $B/JSON/core/action/shutdown/ >/dev/null; kill $SP
# oczekiwane: 10020 10021 10036 10038
# limit: 900
```

`alertsSummary` w demonie liczy wystąpienia na adresach, raport planu — rodzaje alertów. Czekaj na
`recordsToScan = 0`, zanim pobierzesz alerty. `api.disablekey=true` tylko na 127.0.0.1 i na czas
zadania; w innych przypadkach demon ma klucz API ze zmiennej, nigdy w dzienniku.

## Skan aktywny

```bash
timeout 900 zap -cmd -port PORT -quickurl http://127.0.0.1:PORT_CELU/ -quickout "$PWD/raport.md" -quickprogress
```

`-quickurl` wykonuje pająka i **aktywny** skan; format raportu wynika z rozszerzenia (`.html`, `.json`,
`.xml`, `.md`). W planie YAML odpowiednik to zadanie `activeScan` po `passiveScan-wait`, z
`maxScanDurationInMins`. Przed skanem aktywnym: kopia danych, środowisko nieprodukcyjne, uzgodnione
okno, wykluczenia adresów, które coś usuwają lub wysyłają (zamówienia, wylogowanie). Bez
zalogowania skan widzi tylko część publiczną.

## Ustalenia i poprawki

| Alert (pluginid) | Ryzyko | Poprawka po stronie serwera |
|---|---|---|
| CSP Header Not Set (10038) | średnie | nagłówek `Content-Security-Policy` |
| CSP: Failure to Define Directive with No Fallback | średnie | dopisz `form-action`, `frame-ancestors` |
| Missing Anti-clickjacking Header (10020) | średnie | `X-Frame-Options: DENY` albo `frame-ancestors 'none'` |
| X-Content-Type-Options Header Missing (10021) | niskie | `X-Content-Type-Options: nosniff` |
| Server Leaks Version Information (10036) | niskie | ukryj wersję (`server_tokens off` w nginx, `-Server` w Caddy) |

`confidence` niskie — sprawdź ręcznie, zanim zgłosisz; `count` — ilu adresów dotyczy. Dobry raport:
cel i zakres (adresy, rodzaj skanu, zgoda), data i wersja ZAP, alerty według `riskcode` z poprawkami,
wynik ponownego skanu i lista tego, czego nie testowano (logika, uprawnienia, uwierzytelnianie).

## Pliki paczki

- `assets/plan-pasywny.yaml` — plan Automation Framework z raportami i bramką; podmień `ADRES_CELU`
  i `KATALOG_RAPORTU` (ścieżka bezwzględna).
- `scripts/serwer-testowy.py` — lokalny cel do prób i szkolenia (`PLIK_PORTU [--naglowki]`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi bez wyjścia | `--version` albo `--help` uruchomiły GUI | zabij proces; tylko `-cmd`, `-daemon` |
| `directory … is not writable` | ścieżka względna w `-quickout` lub planie | ścieżki bezwzględne |
| pierwszy start trwa minuty | nowy pusty `-dir` pobiera dodatki | katalog z nakładki |
| raport bez części alertów | brak `passiveScan-wait` albo pobranie przed `recordsToScan = 0` | czekaj na koniec skanu pasywnego |
| demon zostaje po skrypcie | brak zatrzymania | `core/action/shutdown`, sprawdź `ss -ltnp` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `SKILL.md`
