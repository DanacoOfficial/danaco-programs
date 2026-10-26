---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/tls-przekierowania-spa.md
temat: "TLS w próbach (certyfikat wewnętrzny), przekierowania, czyste adresy i SPA w Caddy, z audytem testssl"
---

# TLS w próbach, przekierowania, czyste adresy i SPA

**Kiedy czytać ten plik.** Gdy trzeba sprawdzić HTTPS bez domeny i bez portu 443, ułożyć przekierowania (HTTP na HTTPS, `www`, stare adresy) albo obsłużyć aplikację jednostronicową. Wzorce: `assets/witryna-statyczna.Caddyfile`, `assets/witryna-spa.Caddyfile`.

## Automatyczny TLS w próbach lokalnych

Na produkcji Caddy sam pobiera certyfikaty Let's Encrypt dla domen z bloku adresu. W próbach używasz własnego urzędu Caddy:

```
{
	admin off
	http_port 21380
	https_port 21381
	auto_https disable_redirects
	skip_install_trust
}

localhost:21381 {
	tls internal
	…
}
```

- `tls internal` wystawia certyfikat z lokalnego urzędu w `$XDG_DATA_HOME/caddy/pki/authorities/local/root.crt`.
- `skip_install_trust` wyłącza próbę instalacji urzędu w systemie (bez niego: komunikat o `sudo`, nieszkodliwy, ale hałaśliwy).
- Klient: `curl --cacert "$XDG_DATA_HOME/caddy/pki/authorities/local/root.crt" --resolve localhost:21381:127.0.0.1 https://localhost:21381/`. Weryfikacja jest pełna; `-k` nie jest potrzebne.
- Dla nazw innych niż `localhost` użyj `--resolve nazwa:21381:127.0.0.1` i nazwy w bloku; urząd wystawia certyfikat na dowolną nazwę.
- Wersja HTTP/3 działa na UDP tego samego portu; `Alt-Svc` ogłasza go automatycznie.

### Audyt `testssl` instancji próbnej

`testssl --quiet --color 0 --warnings batch -p -f -h localhost:21381` (około 20 s) zwrócił: TLS 1.2 i 1.3 oferowane, SSLv2/v3, TLS 1.0 i 1.1 wyłączone, tylko szyfry z forward secrecy, krzywe `prime256v1 X25519`, KEM `X25519MLKEM768`, ALPN `h2, http/1.1`, HSTS 365 dni, brak baneru `Server`. Domyślny Caddy spełnia te progi bez dostrajania; nie dopisuj `tls { protocols … ciphers … }` bez powodu (zwykle pogarsza wynik). Pełny skan i interpretacja ocen: skill `testssl-sh`. Certyfikat wewnętrzny daje ustalenie o łańcuchu zaufania; to oczekiwane w próbie.

## Przekierowania

| Cel | Zapis | Uwagi |
|---|---|---|
| HTTP na HTTPS | automatyczne na portach 80/443; w próbie jawny `http://host:21380 { redir https://host:21381{uri} permanent }` | automat gubi niestandardowy port (zob. `bledy-typowe-agenta.md`) |
| `www` na domenę bez `www` | osobny blok `www.domena { redir https://domena{uri} permanent }` | zachowuje ścieżkę i zapytanie: sprawdzone `/kontakt?a=1` zwraca ten sam adres z `?a=1` |
| stary adres na nowy | `redir /stara-strona /kontakt 301` | `permanent` daje 301; `temporary` 302; `308`/`307` zachowują metodę |
| czyste adresy | `try_files {path} {path}.html` | `/kontakt` zwraca `kontakt.html` (200), a nieistniejący `/nie-ma` 404 |
| usunięcie końcowego ukośnika | `@slash path_regexp ^(.+)/$` + `redir @slash {re.1} permanent` | |

Zawsze sprawdź `curl -s -o /dev/null -w '%{http_code} %{redirect_url}\n'` i brak pętli (`-L --max-redirs 3`).

## Strona błędu

`handle_errors { respond "{err.status_code} {err.status_text}" {err.status_code} }` lub `rewrite * /404.html` + `file_server`. Odpowiedzi błędów też mają mieć nagłówki bezpieczeństwa (`import naglowki` w bloku witryny obejmuje je).

## SPA

```
handle /api/* { reverse_proxy 127.0.0.1:PORT }
handle {
	try_files {path} /index.html
	file_server { precompressed br zstd gzip }
}
```

- `try_files {path} /index.html` oddaje plik, jeśli istnieje, a w przeciwnym razie `index.html` (status 200). Próba: `/plany` → 200, `no-cache`; plik z odciskiem → 200, `immutable`.
- `/api/*` musi być przed fallbackiem, inaczej błąd API wraca jako HTML. `/api/nieznane` powinno zwracać 404 z zaplecza, nie stronę.
- Cache: `index.html` `no-cache`, pliki z odciskiem `immutable`. Reguły muszą być rozłączne (ten sam wzorzec w `path_regexp` i w `not path_regexp`), inaczej jedna nadpisze drugą.
- Prawdziwe 404 dla zasobów (`.js`, `.css`, obrazów) zamiast `index.html`: `@zasob path_regexp \.[a-z0-9]+$` i `respond @zasob 404` przed fallbackiem, żeby brak pliku nie zwracał HTML w miejscu skryptu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/tls-przekierowania-spa.md`
