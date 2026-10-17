---
name: zap
description: "Dynamiczny skan bezpieczeństwa działających stron i API (DAST, ZAP 2.17) bez okna, do pętli skan, poprawka, skan potwierdzający: kiedy skan pasywny, a kiedy aktywny z polityką reguł; plan Automation Framework (pająk klasyczny i AJAX, raporty HTML, JSON, SARIF, progi i kod wyjścia do CI); skan za logowaniem (formularz, token w nagłówku, weryfikacja sesji); API z OpenAPI i GraphQL; czytanie alertów, odróżnianie fałszywych trafień i poprawka przyczyny (nagłówki, CSP, ciasteczka, XSS, SQL injection); demon z REST API. Używaj przed wdrożeniem strony lub API, przy pytaniu o nagłówki i podatności aplikacji, jako kontroli bezpieczeństwa w CI. Skan aktywny wyłącznie na celu lokalnym albo za zgodą. Kod źródłowy to semgrep i codeql, szablony znanych podatności nuclei, TLS testssl.sh."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie zap (nakładka: JDK 21, katalog roboczy w katalogu konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0091
  program: zap
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "2.17.0"
---

# zap — dynamiczny skan bezpieczeństwa aplikacji WWW i API

ZAP wysyła żądania do **działającej** aplikacji i ocenia odpowiedzi. Skan pasywny tylko czyta odpowiedzi zebrane
przez pająka i nie atakuje; skan aktywny wysyła ładunki testowe (XSS, SQL injection) i może zmieniać dane.
Wartość paczki to nie obsługa polecenia, lecz **wynik**: aplikacja po poprawkach z udowodnioną różnicą przed i po.

## Jak myśleć o zadaniu

1. **Skan widzi tylko to, do czego dotarł.** Pająk bez logowania widzi stronę logowania; pająk bez opisu API nie
   zna `/api/*`. Zielony raport po płytkim skanie jest gorszy niż czerwony. Pokrycie liczysz i udowadniasz
   (test statystyki pająka, `requestor` na stronie chronionej, liczba operacji z opisu API). Zmierzone na celu
   próbnym: ten sam skan aktywny znalazł XSS, ale **nie** znalazł SQL injection, dopóki nie dołożono importu OpenAPI.
2. **Najpierw pasywny, aktywny świadomie.** Pasywny to sekundy i zero ryzyka; aktywny to ataki — tylko cel lokalny
   na `127.0.0.1` albo pisemna zgoda, z polityką reguł, limitami czasu i wykluczeniami (`references/pasywny-czy-aktywny.md`).
3. **Poprawiaj przyczynę, nie objaw.** Parametryzacja zapytań, kodowanie wyjścia, nagłówki na serwerze brzegowym;
   filtr słowa `script` to łatanie objawu (`references/poprawki.md`).
4. **Każda poprawka ma skan potwierdzający** tym samym planem i porównanie (`scripts/alerty.py --porownaj`).
5. **Alert to hipoteza z dowodem.** Czytaj `riskcode`, `confidence`, `instances` (`attack`, `evidence`), powtórz
   `curl`-em; fałszywe odrzuć z uzasadnieniem (`references/alerty-i-falszywe-trafienia.md`).
6. **Skan nie dowodzi bezpieczeństwa.** Autoryzacja między kontami, logika biznesowa i TLS są poza nim — raport mówi to wprost.

## Na tym serwerze

| Element | Wartość (sprawdzone 11.10.2026) |
|---|---|
| polecenie | `zap` → nakładka → ZAP 2.17.0 z JDK 21; katalog roboczy `-dir` w katalogu konta z zainstalowanymi dodatkami |
| dodatki | automation, spider, spiderAjax, openapi, graphql, reports (w tym `sarif-json`), authhelper, replacer, alertFilters |
| czas i pamięć | plan pasywny małej strony ok. 25 s i 700 MB; skan aktywny celu próbnego z polityką 4 reguł ok. 1 min; demon gotowy po ok. 20 s |
| kody wyjścia planu | 0 czysto, 2 powyżej `warnLevel`, 1 powyżej `errorLevel` albo błąd planu |
| cele próbne | wyłącznie `127.0.0.1`, port powyżej 20000 (system przydziela powyżej 32767); `scripts/aplikacja-podatna.py` |

## Zasady

- Nigdy `zap --version` ani `--help`: podwójny myślnik uruchamia GUI, które bez ekranu wisi. Flagi ZAP mają jeden myślnik; zawsze `-cmd` albo `-daemon` i `timeout`.
- Ścieżki w `-autorun`, `-quickout`, `reportDir` bezwzględne.
- Port jawnie (`-port`), wolny; wolny port: `python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'`.
- Procesy w tle (aplikacja próbna, demon) zatrzymujesz po zapisanym PID i `trap`, nigdy `pkill zap`.
- Skan aktywny na serwerze wspólnym: ciężka próba — w kolejce ciężkich prób, w tle, z limitem czasu; `delayInMs` i `threadPerHost` ograniczają tempo.
- Sekrety (hasło konta testowego, token API) tylko ze zmiennych środowiska (`${HASLO_ZAP}` w planie), nigdy w pliku planu ani raporcie.
- W skryptach `riskcode` (0–3), nie `riskdesc` (tłumaczony na język systemu).
- `Couldn't create user preferences directory` dotyczy preferencji Javy w zamkniętym `~` — nieszkodliwe.

## Przepływ pracy (skrót)

| Krok | Co | Plik |
|---|---|---|
| 1 | cel, zgoda, zakres, wykluczenia | `references/przeplyw-pracy.md` |
| 2 | wybór skanu: pasywny, aktywny, polityka | `references/pasywny-czy-aktywny.md` |
| 3 | plan YAML, raporty, testy pokrycia | `references/automation-framework.md` |
| 4 | logowanie albo API | `references/skan-za-logowaniem.md`, `references/api-openapi-graphql.md` |
| 5 | czytanie alertów | `references/alerty-i-falszywe-trafienia.md` |
| 6 | poprawka | `references/poprawki.md` |
| 7 | skan potwierdzający i raport | `references/kryteria-jakosci.md` |

## Przepisy

Przepisy skanują aplikację próbną `scripts/aplikacja-podatna.py` na wolnym porcie 127.0.0.1: strona z formularzem
wyszukiwania (XSS), logowanie z ciasteczkiem sesji, panel i API z SQL injection, opis OpenAPI, GraphQL. Z `--poprawiona`
te same ścieżki są naprawione. `scripts/kontrola-zap.sh` podstawia adresy w planie, wybiera port, uruchamia ZAP i drukuje tabelę alertów.

### Skan pasywny z kodem kontroli

```bash przepis
python3 "$SKILL_DIR/scripts/aplikacja-podatna.py" port.txt & SP=$!
trap 'kill $SP' EXIT
sleep 1
"$SKILL_DIR/scripts/kontrola-zap.sh" "$SKILL_DIR/assets/plan-pasywny.yaml" "http://127.0.0.1:$(cat port.txt)" przed || true
# oczekiwane: kod planu: 2
# oczekiwane: 10038
# oczekiwane: 10021
# oczekiwane: 10036
# limit: 900
```

Plan `assets/plan-pasywny.yaml`: `spider` → `passiveScan-wait` → `report` → `exitStatus` (`errorLevel: High`,
`warnLevel: Medium`). Bez `passiveScan-wait` raport bywa niepełny. Z `warnLevel: High` ten sam skan kończy się kodem 0.

### Poprawka i skan potwierdzający

```bash przepis
python3 "$SKILL_DIR/scripts/aplikacja-podatna.py" p1.txt & A=$!
python3 "$SKILL_DIR/scripts/aplikacja-podatna.py" p2.txt --poprawiona & B=$!
trap 'kill $A $B' EXIT
sleep 1
"$SKILL_DIR/scripts/kontrola-zap.sh" "$SKILL_DIR/assets/plan-pasywny.yaml" "http://127.0.0.1:$(cat p1.txt)" przed > /dev/null || true
"$SKILL_DIR/scripts/kontrola-zap.sh" "$SKILL_DIR/assets/plan-pasywny.yaml" "http://127.0.0.1:$(cat p2.txt)" po
python3 "$SKILL_DIR/scripts/alerty.py" --porownaj przed/zap-raport.json po/zap-raport.json
# oczekiwane: kod planu: 0
# oczekiwane: razem: 0 rodzajow alertow
# oczekiwane: naprawione: 5
# limit: 900
```

Nagłówki celu po poprawce: `Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; form-action 'self'`, `X-Frame-Options: DENY`,
`X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-*`, `Cache-Control: no-store`, `Server` bez wersji.

### Skan aktywny z polityką: pokrycie decyduje o wyniku

```bash przepis
python3 "$SKILL_DIR/scripts/aplikacja-podatna.py" port.txt & SP=$!
trap 'kill $SP' EXIT
sleep 1
nice -n 10 "$SKILL_DIR/scripts/kontrola-zap.sh" "$SKILL_DIR/assets/plan-pelny.yaml" "http://127.0.0.1:$(cat port.txt)" wyniki --limit 800 || true
echo "sql injection: $(jq '[.site[].alerts[].pluginid] | index("40018")' wyniki/zap-raport.json)"
ls wyniki
# oczekiwane: 40012
# oczekiwane: sql injection: null
# oczekiwane: zap-sarif.json
# limit: 900
```

`assets/plan-pelny.yaml`: pająk z testem pokrycia → `passiveScan-wait` → polityka `wstrzykniecia` (XSS, SQL injection, path
traversal) → `activeScan` z limitami → raporty HTML, JSON i SARIF (pod **różnymi** nazwami) → `exitStatus`. Skan znalazł XSS
(`/szukaj?q=`) w kilkadziesiąt sekund, ale **SQL injection pozostał niewidoczny**: `/api/produkty` nie ma odnośnika, a `/panel`
wymaga logowania. Pokrycie, nie moc skanera, decyduje o wyniku — dlatego następne przepisy.

### API z opisem OpenAPI i tokenem

```bash przepis
python3 "$SKILL_DIR/scripts/aplikacja-podatna.py" port.txt & SP=$!
trap 'kill $SP' EXIT
sleep 1
export TOKEN_API=token-api-jan
nice -n 10 "$SKILL_DIR/scripts/kontrola-zap.sh" "$SKILL_DIR/assets/plan-api.yaml" "http://127.0.0.1:$(cat port.txt)" wyniki --limit 800 || true
curl -s "http://127.0.0.1:$(cat port.txt)/_trafienia" | jq -r 'keys | join(" ")'
# oczekiwane: SQL Injection
# oczekiwane: /api/zamowienia
# oczekiwane: /api/produkty
# limit: 900
```

`assets/plan-api.yaml`: `replacer` dokłada `Authorization: Bearer ${TOKEN_API}`, `openapi` wprowadza operacje z opisu,
polityka ogranicza się do SQL injection. Pewność `niska` w alercie to polecenie weryfikacji ręcznej, nie dowód:
`curl "$CEL/api/produkty?kategoria='"` zwraca komunikat bazy (błąd składni), `kategoria=x' or '1'='1` zwraca wszystkie rekordy.
GraphQL: `assets/plan-graphql.yaml` + `assets/schemat.graphql` (`kontrola-zap.sh PLAN CEL WYNIKI --schemat plik`);
zmierzone: ok. 5 tysięcy żądań dla jednego zapytania, więc `maxQueryDepth: 3` i limit czasu.

### Skan za logowaniem

```bash przepis
python3 "$SKILL_DIR/scripts/aplikacja-podatna.py" port.txt & SP=$!
trap 'kill $SP' EXIT
sleep 1
export HASLO_ZAP=haslo123
nice -n 10 "$SKILL_DIR/scripts/kontrola-zap.sh" "$SKILL_DIR/assets/plan-logowanie.yaml" "http://127.0.0.1:$(cat port.txt)" wyniki --limit 800 || true
curl -s "http://127.0.0.1:$(cat port.txt)/_trafienia" | jq -r 'keys | join(" ")'
# oczekiwane: SQL Injection
# oczekiwane: Cookie No HttpOnly Flag
# oczekiwane: /panel/zamowienia
# limit: 900
```

Ten sam cel, ale pająk i skan aktywny działają jako użytkownik `jan`: znaleziony zostaje SQL injection w panelu
(`/panel/zamowienia?id=`) oraz ciasteczko sesji bez `HttpOnly` i `SameSite`. Szczegóły uwierzytelniania i weryfikacji
sesji: `references/skan-za-logowaniem.md`.

### Demon i REST API

```bash przepis
python3 "$SKILL_DIR/scripts/aplikacja-podatna.py" port.txt & SP=$!
ZP=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
timeout 600 zap -daemon -host 127.0.0.1 -port "$ZP" -config api.disablekey=true > d.log 2>&1 &
ZPID=$!
trap 'kill $SP $ZPID 2>/dev/null' EXIT
sleep 1
B=http://127.0.0.1:$ZP; C=http://127.0.0.1:$(cat port.txt)/
for i in $(seq 1 150); do curl -s $B/JSON/core/view/version/ | grep -q version && break; sleep 2; done
S=$(curl -s "$B/JSON/spider/action/scan/?url=$C" | jq -r .scan)
until [ "$(curl -s "$B/JSON/spider/view/status/?scanId=$S" | jq -r .status)" = 100 ]; do sleep 1; done
until [ "$(curl -s $B/JSON/pscan/view/recordsToScan/ | jq -r .recordsToScan)" = 0 ]; do sleep 1; done
curl -s "$B/JSON/alert/view/alerts/?baseurl=$C" | jq -r '[.alerts[].pluginId] | unique | join(" ")'
curl -s $B/JSON/core/action/shutdown/ >/dev/null
# oczekiwane: 10020 10021 10036 10038
# limit: 900
```

Zmierzone: `alertsSummary` liczy wystąpienia na adresach, raport planu — rodzaje alertów. Czekaj na
`recordsToScan = 0`, zanim pobierzesz alerty. Szczegóły i tabela wywołań: `references/demon-rest.md`.

### Skan jednorazowy z wiersza poleceń

```bash
timeout 900 zap -cmd -port PORT -quickurl http://127.0.0.1:PORT_CELU/ -quickout "$PWD/raport.md" -quickprogress
```

`-quickurl` robi pająka i **aktywny** skan domyślną polityką (format raportu z rozszerzenia). Do pracy powtarzalnej
używaj planu: polityka, limity, wykluczenia i testy pokrycia są wtedy w pliku, a nie w pamięci.

## Alerty najczęstsze i poprawka

| Alert (pluginid) | Ryzyko | Poprawka |
|---|---|---|
| CSP Header Not Set (10038) | średnie | nagłówek `Content-Security-Policy` z `frame-ancestors` i `form-action` |
| Missing Anti-clickjacking Header (10020) | średnie | `X-Frame-Options: DENY` albo `frame-ancestors 'none'` |
| X-Content-Type-Options Header Missing (10021) | niskie | `X-Content-Type-Options: nosniff` |
| Server Leaks Version Information (10036) | niskie | ukryj wersję (`-Server` w Caddy) |
| Cookie No HttpOnly (10010), without SameSite (10054) | niskie | `HttpOnly; SameSite=Strict` (i `Secure` na HTTPS) |
| Cross Site Scripting Reflected (40012) | wysokie | kodowanie wyjścia zależne od kontekstu |
| SQL Injection (40018) | wysokie | zapytania parametryzowane |
| Absence of Anti-CSRF Tokens (10202) | średnie | token CSRF lub `SameSite=Strict`; pewność niska, sprawdź ręcznie |

Poprawki z kodem i kontekstem: `references/poprawki.md`.

## Granice — odsyłaj, nie dubluj

`nuclei` — znane podatności z szablonów; `semgrep`, `codeql` — kod źródłowy; `testssl.sh` — TLS; `caddy` — wdrożenie nagłówków;
`danaco-quality-check` — kontrola jakości zmiany; `playwright` — ruch E2E przez proxy ZAP i kontrola wizualna po zmianie CSP;
`trivy`, `osv-scanner` — zależności. Szczegóły: `references/integracje.md`.

## Pliki paczki

- `scripts/aplikacja-podatna.py` — aplikacja próbna na `127.0.0.1` z XSS, SQL injection, logowaniem, OpenAPI i GraphQL; `--poprawiona` daje wersję naprawioną; użyj jako cel szkoleniowy i testowy.
- `scripts/kontrola-zap.sh` — uruchamia plan na celu, podstawia adresy, wybiera port, drukuje tabelę alertów i zwraca kod planu; odmawia celu spoza `127.0.0.1` bez jawnej zgody.
- `scripts/alerty.py` — tabela alertów z `riskcode` i `confidence`, szczegóły trafień, filtr ryzyka, porównanie dwóch skanów; użyj do czytania raportu i skanu potwierdzającego.
- `assets/plan-pasywny.yaml` — pająk, skan pasywny, raporty JSON i Markdown, kontrola; pierwszy plan każdego zlecenia.
- `assets/plan-pelny.yaml` — plan ze skanem aktywnym, polityką, testem pokrycia, raportami HTML, JSON, SARIF; wzór planu nocnego.
- `assets/plan-logowanie.yaml` — kontekst z uwierzytelnianiem formularzem, weryfikacją sesji i użytkownikiem; wzór dla aplikacji z panelem.
- `assets/plan-api.yaml` — import OpenAPI i token w nagłówku; wzór dla API.
- `assets/plan-graphql.yaml`, `assets/schemat.graphql` — import schematu GraphQL i skan zapytań.
- `references/przeplyw-pracy.md` — czytaj na początku zlecenia: kroki od zgody do raportu.
- `references/pasywny-czy-aktywny.md` — czytaj przed wyborem skanu: różnice, polityka reguł, ograniczanie szkód.
- `references/automation-framework.md` — czytaj przy pisaniu planu: zadania, parametry, szablony raportów, testy.
- `references/skan-za-logowaniem.md` — czytaj, gdy aplikacja ma panel albo token: uwierzytelnianie i weryfikacja sesji.
- `references/api-openapi-graphql.md` — czytaj, gdy celem jest API: import opisu, pokrycie, granice skanu.
- `references/alerty-i-falszywe-trafienia.md` — czytaj przy ocenie raportu: dowód, pewność, fałszywe, wyciszenia.
- `references/poprawki.md` — czytaj przy poprawce: nagłówki, CSP, ciasteczka, XSS, SQL injection z kodem.
- `references/ci-i-progi.md` — czytaj przy kontroli w CI: kody wyjścia, progi, SARIF, wyciszenia z terminem.
- `references/demon-rest.md` — czytaj, gdy sterujesz ZAP przez API: kolejność wywołań, sprzątanie procesu.
- `references/kryteria-jakosci.md` — czytaj przed oddaniem: progi skanu i raportu, lista kontrolna.
- `references/bledy-typowe-agenta.md` — czytaj przed pierwszym skanem: 22 błędy i ich naprawa.
- `references/diagnoza.md` — czytaj przy błędzie lub pustym raporcie: objaw, przyczyna, naprawa.
- `references/integracje.md` — czytaj, gdy zadanie wykracza poza dynamiczny skan: nuclei, semgrep, caddy, playwright.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi bez wyjścia | `--version` albo `--help` uruchomiły GUI | zakończ po PID; tylko `-cmd`, `-daemon` |
| `directory … is not writable` | ścieżka względna | ścieżki bezwzględne |
| raport JSON ma 0 alertów | SARIF nadpisał JSON (ta sama `reportFile`) | osobne nazwy |
| `Plan stopped after reaching maximum duration` | `maxDuration` planu liczone w sekundach | 900 i więcej |
| skan aktywny nie widzi SQL injection | cel nieosiągalny dla pająka (API, panel) | import OpenAPI, uwierzytelnianie |
| raport bez części alertów | brak `passiveScan-wait` | zadanie przed raportem |
| pierwszy start trwa minuty | pusty `-dir` pobiera dodatki | nakładka `zap` |
| demon zostaje po skrypcie | brak zatrzymania | `trap`, `core/action/shutdown`, `kill $ZPID` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `SKILL.md`
