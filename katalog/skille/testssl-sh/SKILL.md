---
name: testssl-sh
description: "Audytuje konfigurację TLS serwera HTTPS i usług ze STARTTLS (SMTP, IMAP, POP3, FTP, PostgreSQL, MySQL, LDAP): protokoły od SSLv2 do TLS 1.3, szyfry, forward secrecy i wymianę kluczy postkwantową, certyfikat i łańcuch zaufania, nagłówki HSTS, znane podatności (Heartbleed, ROBOT, POODLE, BREACH), ocenę końcową; wynik JSON, CSV, HTML (testssl.sh 3.2.2). Używaj zawsze przed uruchomieniem strony klienta na produkcji, przy audycie TLS serwera WWW lub poczty, przy pytaniu, czy certyfikat i konfiguracja HTTPS są poprawne, oraz do cyklicznej kontroli własnych domen. Sam certyfikat i data wygaśnięcia szybciej przez openssl s_client, SPF i DMARC to checkdmarc, aplikacja WWW to zap."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie testssl.sh albo testssl; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0088
  program: testssl.sh
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "3.2.2"
---

# testssl.sh — audyt konfiguracji TLS

Skrypt bash negocjuje TLS przez surowe gniazda i lokalny OpenSSL i sprawdza, co serwer naprawdę
akceptuje. Jest dokładniejszy niż pojedyncze `openssl s_client`: przechodzi przez wszystkie protokoły,
szyfry, krzywe, certyfikat i testy podatności.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `testssl.sh` → `testssl` (alias) → `/danaco-nexus/danaco-programs/bezpieczenstwo/testssl/program` |
| wersja | 3.2.2, z systemowym OpenSSL 3.5.5 |
| czas | `-p` 10 s; `-S -f` 1–2 min pod obciążeniem; pełny skan około minuty na szybkim celu, dłużej na wolnym |
| kody wyjścia | 0 — skan wykonany (także z ustaleniami MEDIUM); inne wartości przy części ustaleń; 246 — brak połączenia |

Skanuj własne serwery, serwery klienta za jego zgodą albo lokalne cele testowe. Kod wyjścia nie jest
oceną — kontrolę buduj na JSON (`severity`, `overall_grade`).

Kiedy co innego: tylko certyfikat i daty — `openssl s_client … | openssl x509 -noout -dates`; SPF,
DKIM, DMARC domeny — `checkdmarc`; podatności aplikacji WWW — `zap`, `nuclei`; nagłówki CSP
i bezpieczeństwo strony w przeglądarce — `lighthouse`.

## Wybór testów

| Opcja | Co sprawdza |
|---|---|
| `-p` | protokoły SSLv2–TLS 1.3, ALPN, HTTP/2 |
| `-S` | domyślne wybory serwera, certyfikat, łańcuch, OCSP, CAA |
| `-E` / `-e` | szyfry według protokołu (szybko) / każdy szyfr osobnym połączeniem (dokładnie, wolno) |
| `-f` | forward secrecy, krzywe, KEM postkwantowe (`X25519MLKEM768`) |
| `-h` | nagłówki HTTP: HSTS, ciasteczka, baner (tylko gdy cel mówi HTTP) |
| `-U` | wszystkie testy podatności |
| `-t smtp\|imap\|pop3\|ftp\|postgres\|mysql\|ldap…`, `--mx DOMENA` | usługi ze STARTTLS, rekordy MX domeny |
| `--jsonfile`, `--csvfile`, `--htmlfile`, `--severity LOW` | raporty; `--severity` filtruje tylko pliki, nie ekran |
| `--quiet --color 0 --warnings batch` | tryb nieinteraktywny do skryptów |
| `--connect-timeout N`, `--openssl-timeout N`, `--file LISTA --mode parallel` | wiele celów bez zawieszania |

`--fast` jest przestarzałe (program sam ostrzega o skutkach ubocznych) — wybieraj konkretne testy.

## Przepisy

Przepisy uruchamiają lokalny cel `scripts/cel-tls.sh` (OpenSSL `s_server` z certyfikatem
samopodpisanym na wolnym porcie 127.0.0.1) i zatrzymują go po teście.

### Protokoły

```bash przepis
P=$("$SKILL_DIR/scripts/cel-tls.sh" start cel)
testssl.sh --quiet --color 0 --warnings batch -p "127.0.0.1:$P" | grep -E 'SSLv3|TLS 1\.(2|3)'
"$SKILL_DIR/scripts/cel-tls.sh" stop cel
# oczekiwane: SSLv3      not offered (OK)
# oczekiwane: TLS 1.2    offered (OK)
# oczekiwane: TLS 1.3    offered (OK): final
# limit: 300
```

Na produkcji oczekiwane są tylko TLS 1.2 i 1.3; SSLv3, TLS 1.0 i 1.1 obniżają ocenę.

### Certyfikat, łańcuch i wymiana kluczy z raportu JSON

```bash przepis
P=$("$SKILL_DIR/scripts/cel-tls.sh" start cel 20)
testssl.sh --quiet --color 0 --warnings batch -S -f --jsonfile wynik.json "127.0.0.1:$P" >/dev/null 2>&1 || true
"$SKILL_DIR/scripts/cel-tls.sh" stop cel
jq -r '.[] | select(.id=="cert_chain_of_trust" or .id=="cert_expirationStatus" or .id=="FS_KEMs") | "\(.id) \(.severity) \(.finding)"' wynik.json
# oczekiwane: cert_chain_of_trust CRITICAL failed (self signed).
# oczekiwane: cert_expirationStatus HIGH expires < 30 days
# oczekiwane: FS_KEMs OK X25519MLKEM768
# limit: 900
```

Każdy wpis JSON ma `id` (stabilny między wersjami), `ip`, `port`, `severity` (`OK`, `INFO`, `WARN`,
`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) i `finding`. Certyfikat ważny krócej niż 30 dni to HIGH — przy
Let's Encrypt oznacza zepsute odnawianie. Samopodpisany certyfikat obniża ocenę do `T` (problem
zaufania, nie siły kryptografii).

### Cel nieosiągalny

```bash przepis
testssl.sh --quiet --color 0 --warnings batch --connect-timeout 5 -p 127.0.0.1:1 >/dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=246
```

Przy liście celów (`--file`) jawne limity czasu chronią przed jednym martwym hostem; komunikaty błędów
są w języku z `LANG` — skrypty nie powinny parsować ich tekstu.

### Ustalenia do raportu bez pozycji OK i INFO

```bash przepis
P=$("$SKILL_DIR/scripts/cel-tls.sh" start cel 20)
testssl.sh --quiet --color 0 --warnings batch -S --severity HIGH --jsonfile wazne.json "127.0.0.1:$P" >/dev/null 2>&1 || true
"$SKILL_DIR/scripts/cel-tls.sh" stop cel
jq -r '[.[].severity] | unique | join(" ")' wazne.json
# oczekiwane: CRITICAL HIGH
# limit: 600
```

`--severity` skraca raport, ale wycina też ocenę i daty certyfikatu — do pełnego obrazu zapisz
osobno pełny JSON.

## Audyt domeny produkcyjnej

```bash
testssl.sh --quiet --color 0 --warnings batch --jsonfile pelny.json https://domena.pl
jq -r '.[] | select(.severity|test("LOW|MEDIUM|HIGH|CRITICAL|WARN")) | "\(.id) \(.severity) \(.finding)"' pelny.json
jq -r '.[] | select(.id=="overall_grade" or .id=="cert_expirationStatus") | "\(.id) \(.finding)"' pelny.json
```

Kryteria „gotowe do produkcji”: ocena A lub A+; brak SSLv3, TLS 1.0 i 1.1; brak HIGH i CRITICAL;
certyfikat ważny co najmniej 30 dni; HSTS z `max-age` co najmniej rok; rekord CAA. Typowe ustalenia
i decyzje:

| Ustalenie | Ocena |
|---|---|
| `BREACH` MEDIUM (kompresja gzip) | realne tylko, gdy odpowiedź zawiera jednocześnie sekret (token CSRF w HTML) i dane od użytkownika; inaczej akceptowalne z opisem |
| `DNS_CAArecord` LOW | dodaj `CAA 0 issue "letsencrypt.org"` |
| `OCSP_stapling` not offered | Let's Encrypt wycofał OCSP w 2025 — oczekiwane |
| `engine_problem` WARN | dotyczy lokalnego OpenSSL (brak GOST), nie serwera |

Serwer Caddy danaco-nexus.pl (01.10.2026): ocena A+, TLS 1.2 i 1.3, `X25519MLKEM768`, ustalenia jak w tabeli.

## Pliki paczki

- `scripts/cel-tls.sh` — uruchamia i zatrzymuje lokalny cel TLS; użyj do prób opcji i do szkolenia
  bez dotykania cudzej infrastruktury.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 0 mimo MEDIUM | kod wyjścia to nie ocena | czytaj `severity` i `overall_grade` z JSON |
| `-h` pomija wszystkie nagłówki | cel nie odpowiada HTTP | testuj adres strony, nie gołego portu TLS |
| skan trwa wiele minut | pełny zestaw, `-e`, obciążony serwer | wybierz `-p`, `-S`, `-f`, `-U` |
| ostrzeżenie o `--fast` | opcja przestarzała | konkretne testy |
| `doesn't seem to be a TLS/SSL enabled server` | zły port | sprawdź port usługi; dla poczty `-t smtp` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `testssl-sh` · danaco-id-0088 · plik `SKILL.md`
