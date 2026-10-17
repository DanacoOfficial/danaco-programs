---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/integracje.md
temat: "Współpraca z innymi programami: nuclei, semgrep, codeql, testssl, caddy, danaco-quality-check, playwright"
---

# Integracje i granice

Kiedy czytać ten plik: gdy zadanie wykracza poza dynamiczny skan aplikacji — odsyłaj, nie dubluj.

| Potrzeba | Program | Granica z ZAP |
|---|---|---|
| znane podatności i ekspozycje według szablonów (CVE, panele, pliki konfiguracyjne) | `nuclei` | ZAP bada logikę wejścia aplikacji (XSS, SQL injection), nuclei dopasowuje znane sygnatury; skanuj oba, nie powtarzaj w ZAP szablonów CVE |
| błąd w kodzie, zanim aplikacja ruszy; wskazanie linii | `semgrep`, `opengrep` | semgrep znajduje miejsce w kodzie, ZAP potwierdza, że luka jest osiągalna; alert ZAP → reguła semgrep dla całej klasy |
| przepływ danych między funkcjami, zapytania o kod | `codeql` | głębsza analiza statyczna; użyj, gdy ZAP znalazł luki w jednym miejscu, a podejrzewasz więcej |
| protokoły, szyfry, certyfikat | `testssl.sh` | ZAP nie ocenia TLS |
| nagłówki i HSTS na serwerze brzegowym | `caddy` | poprawkę nagłówków wdrażasz w Caddy; ZAP jest testem odbiorczym |
| zależności i obrazy z podatnościami | `trivy`, `osv-scanner` | ZAP nie czyta kodu ani manifestów |
| podgląd i modyfikacja ruchu | `mitmdump` | ZAP ma własne proxy, mitmdump służy do skryptowego ruchu |
| nagranie ruchu i klikanie aplikacji | `playwright` | test E2E przez proxy demona ZAP skanuje to, co przeglądarka naprawdę wysyła; zrzut weryfikuje, że CSP nie psuje strony |
| kontrola jakości zmiany (testy, lint, typy, mutanty) | `danaco-quality-check` | ZAP to jedno z wejść kontroli dla zmian w aplikacji, nie jej zamiennik |
| wydajność, dostępność | `lighthouse` | poza zakresem ZAP |
| API: testy losowe względem kontraktu | `schemathesis`, `hurl` | wykrywają błędy zgodności z opisem, ZAP — wstrzyknięcia |

## Kolejność w audycie aplikacji

1. `semgrep` i `trivy` na kodzie i zależnościach (przed uruchomieniem).
2. Uruchom aplikację na `127.0.0.1` lub w środowisku testowym.
3. `zap` pasywny, poprawka nagłówków (`caddy`), `zap` aktywny z polityką.
4. `nuclei` na ekspozycje i konfigurację, `testssl.sh` na TLS.
5. Raport zbiorczy: skan potwierdzający każdego narzędzia po poprawkach.

## Proxy ZAP i test E2E

```bash
HTTP_PROXY=http://127.0.0.1:$ZP HTTPS_PROXY=http://127.0.0.1:$ZP npx playwright test   # przykład; ruch testu trafia do ZAP
```

Alerty pasywne pojawią się dla każdej odpowiedzi, którą test pobrał, także z aplikacji jednostronicowej i zza logowania wykonanego w teście.
Przeglądarka przez proxy wymaga zaufania certyfikatowi CA ZAP albo ignorowania błędów TLS wyłącznie dla celu lokalnego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/integracje.md`
