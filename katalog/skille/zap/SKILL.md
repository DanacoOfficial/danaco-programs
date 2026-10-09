---
name: zap
description: "OWASP ZAP 2.17 (Zed Attack Proxy) — dynamiczny skaner bezpieczeństwa aplikacji WWW (DAST) bez okna: pająk, skan pasywny (nagłówki bezpieczeństwa, ciasteczka, wycieki informacji), skan aktywny, plan Automation Framework (YAML) z raportami i kodem wyjścia do CI, tryb demona z REST API. Użyj przed wdrożeniem strony lub API własnego albo klienta (za jego pisemną zgodą): „sprawdź nagłówki bezpieczeństwa”, „bramka bezpieczeństwa w CI”, „audyt strony przed startem”. Uczy wyboru skanu (pasywny bez ataków vs aktywny tylko za zgodą), pętli poprawka→ponowny skan (CSP, X-Frame-Options, nosniff zmierzone do zera alertów), parsowania raportu po riskcode (opisy ryzyka są tłumaczone na polski), pułapek: --version/--help uruchamiają GUI i wiszą, -quickout i -autorun wymagają ścieżek bezwzględnych. Kod źródłowy: opengrep/joern; zależności: trivy; TLS: testssl.sh."
license: Apache License 2.0 — bez ograniczeń użycia komercyjnego.
---

# zap (OWASP ZAP) — dynamiczny skan bezpieczeństwa aplikacji WWW

## 1. Do czego służy, kiedy sięgać, a kiedy nie

ZAP wysyła żądania HTTP do **działającej** aplikacji i ocenia odpowiedzi. Dwa rodzaje skanu:
- **pasywny** — tylko obserwuje odpowiedzi zebrane przez pająka (brak nagłówków CSP, X-Frame-Options,
  X-Content-Type-Options, HSTS, flagi ciasteczek, wersja serwera w nagłówku, formularze haseł). Nie
  wysyła ataków — bezpieczny dla każdego środowiska, które wolno odwiedzać;
- **aktywny** — wysyła zmodyfikowane żądania z ładunkami testowymi w parametrach. Może zmieniać dane
  (formularze, zapisy w bazie) i obciążać serwer. **Tylko na własnych środowiskach testowych albo u
  klienta za pisemną zgodą, nigdy na produkcji bez uzgodnienia okna i kopii danych.**

Kiedy sięgać: przed wdrożeniem strony/API, jako bramka w CI (plan YAML + kod wyjścia), po zmianie
konfiguracji serwera (weryfikacja nagłówków).

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| błędy w kodzie źródłowym | `opengrep`, `joern` | analiza statyczna, bez uruchamiania |
| podatne wersje zależności i obrazów | `trivy`, `osv-scanner` | ZAP nie zna wersji bibliotek po stronie serwera |
| protokoły i szyfry TLS | `testssl.sh` | ZAP ocenia warstwę HTTP |
| podgląd/modyfikacja ruchu, atrapy API | `mitmproxy` | diagnostyka, nie ocena ryzyka |
| wydajność, dostępność, SEO | `lighthouse` | inna klasa oceny |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `zap` (nakładka) → `/danaco-nexus/danaco-programs/bezpieczenstwo/zap/program/zap.sh`, JDK 21 |
| Wersja | `ZAP 2.17.0` (z logu startu albo `/JSON/core/view/version/` w trybie demona) |
| Katalog roboczy | nakładka dodaje `-dir /danaco-nexus/danaco-cache/konta/<konto>/zap` (u admina zainicjalizowany, 183 MB, 46 dodatków) — nie podawaj nowego `-dir` bez potrzeby: pusty katalog pobiera wszystkie dodatki od nowa |
| Zasoby | plan pasywny na małej stronie: 13,4 s, 690 MB RAM; demon gotowy po ok. 16 s |
| Sieć celu | tylko adresy lokalne 127.0.0.1 albo środowiska objęte zgodą |

**Najważniejsza pułapka: `zap --version` i `zap --help` (podwójny myślnik) uruchamiają pełne GUI**,
które bez ekranu wisi bez końca (potwierdzone dwukrotnie, trzeba było zabić proces). ZAP ma własne
flagi z jednym myślnikiem: zawsze `-cmd` albo `-daemon`, zawsze z `timeout`.

Komunikat `WARNING: Couldn't create user preferences directory … java.io.IOException` dotyczy
preferencji Javy w zamkniętym `~` — nieszkodliwy.

## 3. Wiedza dziedzinowa: ustalenia, ryzyko, poprawki

Każde ustalenie (alert) ma `pluginid`, `name`, `riskcode` (0 informacyjne, 1 niskie, 2 średnie,
3 wysokie), `confidence` (1–3), `count` (liczba adresów), `cweid` i opis z rozwiązaniem.
**Pole `riskdesc` jest tłumaczone na język systemu** (tu: `Średni (Wysoki)`) — w skryptach używaj
`riskcode`.

Typowe ustalenia pasywne i poprawki (zmierzone na lokalnej stronie statycznej z formularzem):

| Alert (pluginid) | Ryzyko | Poprawka po stronie serwera |
|---|---|---|
| Content Security Policy (CSP) Header Not Set (10038) | średnie | nagłówek `Content-Security-Policy` |
| CSP: Failure to Define Directive with No Fallback | średnie | dopisz dyrektywy bez domyślnego zastępstwa, np. `form-action 'self'`, `frame-ancestors` |
| Missing Anti-clickjacking Header | średnie | `X-Frame-Options: DENY` lub `frame-ancestors 'none'` w CSP |
| X-Content-Type-Options Header Missing | niskie | `X-Content-Type-Options: nosniff` |
| Server Leaks Version Information via "Server" | niskie | ukryj wersję (`server_tokens off` w nginx, `-Header` w Caddy) |

Pomiar pętli poprawek: strona bez nagłówków — 4 alerty (2 średnie, 2 niskie); po dodaniu CSP
`default-src 'self'; frame-ancestors 'none'`, `nosniff`, `X-Frame-Options` i ukryciu wersji — 1 alert
(`CSP: Failure to Define Directive with No Fallback`); po dopisaniu `form-action 'self'` — **0
alertów**. Tak wygląda praca z ZAP: skan → poprawka konfiguracji → ponowny skan tym samym planem.

**Interpretacja:**
- `confidence` niskie = sprawdź ręcznie, zanim zgłosisz klientowi;
- `count` mówi, ile adresów dotyczy — jeden błąd konfiguracji serwera daje alert na każdej stronie;
- brak alertów ≠ bezpieczna aplikacja: pasywny skan nie testuje logiki, uprawnień ani uwierzytelniania;
- aktywny skan bez zalogowania widzi tylko część publiczną.

**Dobry raport:** cel i zakres (adresy, rodzaj skanu, zgoda), data i wersja ZAP, tabela alertów wg
`riskcode` z liczbą adresów, poprawka dla każdego, wynik ponownego skanu, czego nie testowano.

## 4. Tryby i flagi

| Tryb/flaga | Działanie |
|---|---|
| `-cmd -autorun /ścieżka/plan.yaml` | plan Automation Framework, kod wyjścia z zadania `exitStatus` |
| `-cmd -quickurl URL -quickout /ścieżka/raport.{html,json,xml,md}` | szybki skan: pająk + **aktywny** (tylko za zgodą); format z rozszerzenia |
| `-daemon -host 127.0.0.1 -port N` | demon z REST API |
| `-port N` | port proxy/API — zawsze jawnie, z puli zadania |
| `-config klucz=wartość` | np. `api.disablekey=true` (tylko lokalnie, krótko) |
| `-dir KATALOG` | inny katalog roboczy (nakładka podaje własny) |

## 5. Przepisy krok po kroku (sprawdzone 02.10.2026)

Cel: statyczna strona lokalna (`python3 -m http.server 10051 --bind 127.0.0.1 --directory www`) z
odnośnikiem i formularzem.

### Przepis 1. Plan pasywny z raportami i kodem wyjścia (bramka CI)

Gotowy plan: `references/plan-pasywny.yaml` (podmień adres celu i katalog raportu na ścieżkę
bezwzględną). Zadania: `spider` → `passiveScan-wait` → `report` (traditional-json, traditional-md) →
`exitStatus` (`errorLevel: High`, `warnLevel: Medium`).

```bash
timeout 300 zap -cmd -port 10052 -autorun "$PWD/plan.yaml" > af.log 2>&1; echo "kod=$?"
# kod=2 … Automation plan warnings: An alert has been raised with a risk of at least: Medium
jq -r '.site[].alerts[] | "\(.riskcode) \(.name) (\(.count))"' zap-raport.json
# 2 Content Security Policy (CSP) Header Not Set (3)
# 2 Missing Anti-clickjacking Header (2)
# 1 Server Leaks Version Information via "Server" HTTP Response Header Field (5)
# 1 X-Content-Type-Options Header Missing (2)
```

Z `warnLevel: High` ten sam skan dał kod 0. Ścieżka do planu i `reportDir` — bezwzględne.

### Przepis 2. Pętla: poprawka → ponowny skan

Po dodaniu nagłówków (sekcja 3) uruchom **ten sam plan** z innym `reportFile` i porównaj:

```bash
jq '[.site[].alerts[]] | length' zap-raport.json po-poprawce.json    # 4 → 0
```

### Przepis 3. Demon i REST API (integracja z własnym skryptem)

```bash
timeout 600 zap -daemon -host 127.0.0.1 -port 10054 -config api.disablekey=true > d.log 2>&1 &
B=http://127.0.0.1:10054
until curl -s $B/JSON/core/view/version/ | grep -q version; do sleep 2; done   # {"version":"2.17.0"} po ok. 16 s
S=$(curl -s "$B/JSON/spider/action/scan/?url=http://127.0.0.1:10051/" | jq -r .scan)
until [ "$(curl -s "$B/JSON/spider/view/status/?scanId=$S" | jq -r .status)" = 100 ]; do sleep 1; done
until [ "$(curl -s $B/JSON/pscan/view/recordsToScan/ | jq -r .recordsToScan)" = 0 ]; do sleep 1; done
curl -s "$B/JSON/alert/view/alertsSummary/?baseurl=http://127.0.0.1:10051/"
# {"alertsSummary":{"High":0,"Low":7,"Medium":7,"Informational":0}}
curl -s $B/JSON/core/action/shutdown/
```

Liczby w demonie są per adres (7/7), w raporcie planu — per alert (4 rodzaje). Czekaj na
`recordsToScan = 0` — inaczej pobierzesz niepełną listę. `api.disablekey=true` tylko na 127.0.0.1 i na
czas zadania; demon u klienta ma klucz API (sekret: tylko ze zmiennej, nigdy w logu).

### Przepis 4. Skan aktywny (tylko własne środowisko testowe lub zgoda klienta)

```bash
timeout 900 zap -cmd -port 10052 -quickurl http://127.0.0.1:PORT/ -quickout "$PWD/raport.md" -quickprogress
```

Sprawdzone wcześniej na stronie statycznej: ok. 14 s, raporty HTML/JSON/XML/Markdown (format z
rozszerzenia). `-quickout` ze ścieżką względną próbuje pisać do katalogu instalacji i kończy się
`directory … is not writable`. W planie YAML odpowiednik to zadanie `activeScan` po
`passiveScan-wait`, z `maxScanDurationInMins`. Przed skanem aktywnym: kopia danych, środowisko
nieprodukcyjne, uzgodnione okno, wykluczenia adresów, które coś usuwają lub wysyłają (np. formularze
zamówień, wylogowanie).

## 6. Pułapki

- **`--version`/`--help` → GUI i zawieszenie** — tylko `-cmd`/`-daemon`, zawsze `timeout`.
- **Ścieżki względne** w `-quickout`, `-autorun`, `reportDir` — używaj bezwzględnych.
- **`riskdesc` po polsku** — parsuj `riskcode`.
- **Nowy pusty `-dir`** — pełne pobieranie dodatków (minuty, setki MB); używaj katalogu nakładki.
- **`passiveScan-wait`** jest konieczne przed raportem — bez niego raport bywa niepełny.
- **Skan aktywny zmienia stan aplikacji** — nigdy bez zgody i nie na produkcji.
- **Procesy demona** — zatrzymuj `core/action/shutdown` albo po PID; sprawdź `ss -ltnp`.

## 7. Łączenie z innymi programami

- `trivy` (obraz i zależności), `opengrep` (kod), `testssl.sh` (TLS) — razem z ZAP pełny przegląd
  przed wdrożeniem.
- `mitmproxy` — podgląd ruchu skanera albo atrapa zależnego API podczas skanu środowiska testowego.
- `jq` — bramki i zestawienia z raportu JSON; raport Markdown — wprost do dokumentacji dla klienta.
- `lighthouse` — wydajność i dostępność tej samej strony.

## 8. Licencja

OWASP ZAP — Apache 2.0.
