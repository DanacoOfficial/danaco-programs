---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/integracje.md
temat: "Caddy w potoku z innymi programami serwera: docker, ansible-playbook, testssl-sh, lighthouse, websockify, curl, ect"
---

# Integracje

**Kiedy czytać ten plik.** Gdy zadanie wychodzi poza sam Caddyfile. Ta paczka nie powtarza treści sąsiednich; odsyła.

| Zadanie | Program (skill) | Co robi Caddy, co tamten |
|---|---|---|
| stos kontenerów za proxy | `docker` | aplikacja publikuje port tylko na `127.0.0.1` hosta (`127.0.0.1:PORT:PORT`), Caddy stoi przed nią; kontrola zdrowia Caddy używa tej samej ścieżki co `healthcheck` kontenera; budowa obrazu, compose i sieci wewnętrzne w skillu `docker` |
| wdrożenie pliku witryny na maszyny | `ansible-playbook` | Caddy dostarcza treść pliku i dowód (`validate`, pomiary); rozkładanie na serwery, walidacja przed przeładowaniem i `reload` w playbooku |
| audyt TLS | `testssl-sh` | próba lokalna z `tls internal` i `testssl -p -f -h host:port`; pełny skan i interpretacja ocen w skillu `testssl-sh` |
| ocena strony w przeglądarce | `lighthouse` | po wdrożeniu na domenie: wydajność, CSP, dostępność; Caddy ustawia nagłówki i kompresję |
| usługi WebSocket | `websockify` | proxy przekazuje `Upgrade`; most WebSocket-TCP i podprotokół `binary` w skillu `websockify` |
| nagłówki publicznej domeny | `mdn-http-observatory-scan` | tylko domena publiczna, port 443, własna lub za zgodą; w próbie zastępuje go `kontrola-naglowkow.sh` |
| obciążenie | `k6` | Caddy nie mierzy wydajności; `k6` na adresie próbnym |
| obrazy statyczne | `ect`, `oxipng`, `cwebp`, `avifenc` | przed wdrożeniem, nie w Caddy; `ect -gzip` robi pliki `.gz` (używa go `prekompresja.sh`) |
| dziennik JSON | `lnav` | tabela `caddy_log` |
| aplikacje PHP | `frankenphp` | Caddy z modułem PHP |
| serwer aplikacji Pythona | `gunicorn`, `granian`, `uvicorn` | zaplecze za `reverse_proxy` |
| DNS i domena | `dnscontrol`, `wrangler` | rekord musi wskazywać serwer Caddy, zanim Caddy pobierze certyfikat |

## Potok „strona od buildu do dowodu”

1. Build do katalogu `dist`.
2. `scripts/inline-csp.sh dist` → polityka CSP.
3. `scripts/prekompresja.sh dist`.
4. Instancja próbna z `assets/witryna-statyczna.Caddyfile`.
5. `kontrola-naglowkow.sh`, `pomiar-kompresji.sh`, `czasy-odpowiedzi.sh`, `testssl`.
6. Oddanie treści pliku i tabeli pomiarów właścicielowi; wdrożenie playbookiem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/integracje.md`
