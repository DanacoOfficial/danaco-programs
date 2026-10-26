---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/pasywny-czy-aktywny.md
temat: "Kiedy skan pasywny, kiedy aktywny, jak ustawić politykę i ograniczyć szkody"
---

# Skan pasywny czy aktywny

Kiedy czytać ten plik: przed wyborem rodzaju skanu i przed każdym skanem aktywnym.

## Różnica w jednym zdaniu

Pasywny **czyta** odpowiedzi, które i tak przeszły przez ZAP (pająk, przeglądarka, import); aktywny **wysyła**
własne żądania z ładunkami ataku. Pasywny nie zmienia stanu aplikacji, aktywny może: zakłada rekordy, wypełnia
formularze, wywołuje błędy, obciąża bazę.

| | pasywny | aktywny |
|---|---|---|
| wykrywa | brak CSP, HSTS, `nosniff`, ciasteczka bez `HttpOnly` i `SameSite`, wersja serwera, komentarze z danymi, ujawnienie błędów | XSS odbity, SQL injection, path traversal, wstrzyknięcie poleceń, SSRF, otwarte przekierowania |
| ryzyko dla celu | żadne | zmiana danych, lawina błędów, blokada konta, wysyłka poczty |
| gdzie wolno | wszędzie, gdzie masz zgodę na ruch | cel testowy albo lokalny; produkcja i cudze hosty tylko za pisemną zgodą i w oknie |
| czas | sekundy po pająku | minuty do godzin, rośnie z liczbą adresów i parametrów |

Skan pasywny ogląda tylko to, co pająk znalazł. Pająk, który nie przeszedł logowania, nie pokazuje wnętrza
aplikacji (`references/skan-za-logowaniem.md`).

## Kiedy co

- Pierwsze podejście, produkcja, strona klienta bez zgody na ataki: **tylko pasywny**.
- Pętla poprawek nagłówków i ciasteczek: **pasywny** (kilkadziesiąt sekund).
- Przed wdrożeniem aplikacji z formularzami, parametrami i bazą, na kopii testowej: **pasywny, potem aktywny** z polityką.
- Kontrola w CI na każdym zatwierdzeniu: pasywny; aktywny nocą na stałym środowisku testowym.

## Polityka skanu aktywnego

Domyślna polityka uruchamia kilkadziesiąt reguł, z których część jest nieistotna dla Twojej aplikacji i
zajmuje czas. Własna polityka w planie (`activeScan-policy` albo `policyDefinition` w zadaniu):

```yaml
policyDefinition:
  defaultStrength: Medium      # Low szybki, Medium zwykły, High dokładny, Insane nie na serwerze współdzielonym
  defaultThreshold: "Off"      # reguły poza listą wyłączone (cudzysłów: gołe Off to w YAML wartość logiczna)
  rules:
    - {id: 40018, name: "SQL injection", threshold: Medium}
    - {id: 40012, name: "XSS odbity", threshold: Medium}
```

- `threshold` to próg pewności alertu: Low zgłasza więcej (i więcej fałszywych), High tylko pewne.
- Identyfikatory reguł: SQL injection 40018 (warianty czasowe: MySQL 40019, PostgreSQL 40022, MsSQL 40027, Oracle 40021), XSS odbity 40012,
  XSS trwały 40014, path traversal 6 (domyślnie wyłączona), zdalne włączanie plików 7, przekierowanie zewnętrzne 20019, wstrzyknięcie poleceń 90020,
  SSTI 90035. Pełną listę z progami domyślnymi wypisuje demon: `curl "$B/JSON/ascan/view/scanners/"` (nazwy bywają tłumaczone na język systemu, identyfikatory nie). Część reguł jest domyślnie wyłączona (path traversal, Log4Shell) — włącz je `threshold` w polityce.
- Technologia kontekstu (`technology.include` / `exclude`) wyklucza reguły nietrafione, np. bazy, której nie ma.

## Ograniczanie szkód

1. Kopia danych i środowisko nieprodukcyjne; w pracy tutaj cel to wyłącznie aplikacja próbna na `127.0.0.1`.
2. `excludePaths` dla wylogowania, usuwania, płatności, wysyłki poczty i zmiany hasła.
3. `delayInMs` i `threadPerHost` ograniczają tempo, gdy cel jest słaby.
4. `maxScanDurationInMins`, `maxRuleDurationInMins` i `maxAlertsPerRule` zamykają skan, który się rozlewa.
5. Konto testowe z najmniejszymi uprawnieniami, nie administrator.
6. Skan aktywny zawsze w tle z limitem czasu; po nim sprawdź, czy dane testowe nie zmieniły stanu aplikacji.

## Odsyłacze

Znane podatności z gotowych szablonów (CVE, ekspozycje): `nuclei`. Błąd w kodzie, zanim aplikacja ruszy: `semgrep`, `codeql`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/pasywny-czy-aktywny.md`
