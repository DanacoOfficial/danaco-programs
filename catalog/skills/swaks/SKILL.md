---
name: swaks
description: "Swaks wysyła wiadomość SMTP krok po kroku i pokazuje całą rozmowę z serwerem: STARTTLS i TLS od połączenia, AUTH PLAIN, LOGIN, CRAM-MD5, własne nagłówki, załączniki MIME, kody odrzucenia, zatrzymanie po wybranym etapie. Używaj zawsze, gdy trzeba przetestować serwer poczty wychodzącej, sprawdzić, dlaczego wiadomość odpada (nadawca, adresat, relay, TLS, logowanie, rozmiar, greylisting), zweryfikować konfigurację SMTP aplikacji klienta albo zbudować potok wysyłka SMTP, skrzynka, odbiór IMAP z imaptest. Paczka ma lokalny serwer SMTP do prób, bez wysyłki poza 127.0.0.1."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1276
  program: swaks
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "20240103.0"
---

# swaks

Wysyłka z aplikacji kończy się „nie dotarło”, a przyczyn jest kilkanaście: DNS, port, TLS, logowanie, adres nadawcy, adresat, relay, rozmiar, filtr treści, kolejka. Swaks rozbija wysyłkę na kroki SMTP, pokazuje odpowiedź serwera na każdy i zwraca kod wyjścia zależny od etapu, na którym zawiódł. Dzięki temu rozmowa z serwerem zastępuje zgadywanie.

## Droga pracy

1. **Cel.** Do prób podaj zawsze `--server HOST:PORT`. Bez niego swaks szuka MX adresata w DNS, a w piaskownicy zwykłe zapytania DNS nie przechodzą.
2. **Środowisko próbne** (gdy nie masz serwera do testów): `sh "$SKILL_DIR/scripts/srodowisko-probne.sh" start "$TMPDIR/poczta-probna" 19100 19101` stawia serwer SMTP (STARTTLS na 19100, TLS od połączenia na 20100), serwer IMAP Dovecot na 19101 i certyfikat próbny. Zatrzymanie: `... stop "$TMPDIR/poczta-probna"`.
3. **Wysyłka.** `swaks --server 127.0.0.1:19100 --to u1@example.test --from jan@example.test`. Wypis pokazuje rozmowę; kod wyjścia 0 oznacza przyjęcie.
4. **Odczyt błędu.** `sh "$SKILL_DIR/scripts/diagnoza-smtp.sh" ...` z tymi samymi opcjami podaje etap, odpowiedź serwera i rodzaj błędu (4xx tymczasowy, 5xx trwały). Tabele kodów: `references/smtp-conversation.md`.
5. **Dowód dostarczenia.** `python3 "$SKILL_DIR/scripts/odbierz-imap.py" 127.0.0.1 19101 u1 tajne --oczekuj 1` czyta skrzynkę przez IMAP i sprawdza temat, załączniki, nagłówki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `swaks` → nakładka `bin/swaks`, program w `testy/swaks/program`, moduł Net::DNS dołączony |
| wersja | 20240103.0; `swaks --support`: TLS, AUTH (CRAM-MD5, DIGEST-MD5, NTLM, podstawowe), MX, IPv6 |
| `swaks --help` | wypisuje „Brak podręcznika dla swaks”; podręcznik: `pod2text .../testy/swaks/program/usr/bin/swaks` (`references/options.md`) |
| serwer próbny | `scripts/serwer-smtp-probny.py` (Python, bez zależności), IMAP: Dovecot z `testy/dovecot` |
| domyślny nadawca | `użytkownik@danaco-nexus`; w próbach zawsze podawaj `--from` |

## Co robi serwer próbny

Domeny `example.test` i `localhost`; użytkownicy `u1`, `u2`, `u3`, `jan`, `anna`, hasło `tajne` (PLAIN, LOGIN). Odrzucenia wywołuje nazwa: adresat `nieznany@` 550, `pelna@` 452, `szara@` 451, `zablokowany@` 554, obca domena 554 (relay), nadawca `spamer@` 553, treść z `XSPAM` 554, rozmiar powyżej limitu 552. Opcje `--wymagaj-auth` (530 bez logowania) i `--wymagaj-tls-do-auth` (AUTH dopiero po STARTTLS) przekazujesz po portach do `srodowisko-probne.sh start`.

## Przepisy

### Wersja i możliwości

```bash przepis
swaks --version | head -1
swaks --support | grep -E "TLS|MX Routing"
# oczekiwane: swaks version 20240103.0
# oczekiwane: === TLS supported
# oczekiwane: === MX Routing supported
```

### Rozmowa SMTP z STARTTLS, weryfikacją certyfikatu i AUTH

```bash przepis
trap 'sh "$SKILL_DIR/scripts/srodowisko-probne.sh" stop "$PWD/e"' EXIT
sh "$SKILL_DIR/scripts/srodowisko-probne.sh" start "$PWD/e" 19310 19311 >/dev/null
swaks --server localhost:19310 --tls --tls-verify --tls-ca-path "$PWD/e/certyfikat.pem" --auth LOGIN \
  --auth-user jan --auth-password tajne --to u1@example.test --from jan@example.test --hide-send 2>&1 | grep -E "passed CA verification|235|250 2.0.0"
# oczekiwane: passed CA verification
# oczekiwane: 235 2.7.0 Uwierzytelniono
# oczekiwane: 250 2.0.0 Przyjęto do kolejki
# limit: 120
```

### TLS od połączenia i odmowa przy niezaufanym certyfikacie

```bash przepis
trap 'sh "$SKILL_DIR/scripts/srodowisko-probne.sh" stop "$PWD/e"' EXIT
sh "$SKILL_DIR/scripts/srodowisko-probne.sh" start "$PWD/e" 19320 19321 >/dev/null
swaks --server 127.0.0.1:20320 --tls-on-connect --to u1@example.test --from jan@example.test --quit-after rcpt --hide-send 2>&1 | grep -E "250 2.1.5"
swaks --server 127.0.0.1:20320 --tls-on-connect --tls-verify --to u1@example.test --quit-after rcpt >/dev/null 2>&1 || echo "kod=$?"
# oczekiwane: 250 2.1.5 Adresat przyjęty
# oczekiwane: kod=29
# limit: 120
```

### Kody odrzucenia i diagnoza etapu

```bash przepis
trap 'sh "$SKILL_DIR/scripts/srodowisko-probne.sh" stop "$PWD/e"' EXIT
sh "$SKILL_DIR/scripts/srodowisko-probne.sh" start "$PWD/e" 19330 19331 >/dev/null
D="sh $SKILL_DIR/scripts/diagnoza-smtp.sh --server 127.0.0.1:19330 --from jan@example.test"
$D --to nieznany@example.test | grep -E "etap|550" || true
$D --to pelna@example.test | grep -E "rodzaj" || true
$D --to ofiara@obca.invalid | grep -E "relay" || true
$D --to u1@example.test --from spamer@example.test | grep -E "etap" || true
# oczekiwane: etap: RCPT TO: adresat odrzucony
# oczekiwane: 550 5.1.1 Użytkownik nieznany
# oczekiwane: rodzaj: tymczasowy (4xx)
# oczekiwane: odmowa przekazywania poczty (relay)
# oczekiwane: etap: MAIL FROM: nadawca odrzucony
# limit: 120
```

### Załącznik i własne nagłówki do skrzynki, odczyt przez IMAP

```bash przepis
trap 'sh "$SKILL_DIR/scripts/srodowisko-probne.sh" stop "$PWD/e"' EXIT
sh "$SKILL_DIR/scripts/srodowisko-probne.sh" start "$PWD/e" 19340 19341 >/dev/null
echo "dane raportu" > raport.txt
swaks --server 127.0.0.1:19340 --tls --auth PLAIN --auth-user jan --auth-password tajne --to u1@example.test --from jan@example.test \
  --header "Subject: Raport" --header "X-Zlecenie: 42" --attach-type text/plain --attach-name raport.txt --attach @raport.txt --silent 2
python3 "$SKILL_DIR/scripts/odbierz-imap.py" 127.0.0.1 19341 u1 tajne --oczekuj 1 --naglowek X-Zlecenie --czekaj 5
# oczekiwane: temat=Raport
# oczekiwane: zalaczniki=raport.txt
# oczekiwane: X-Zlecenie=42
# oczekiwane: wiadomosci=1
# limit: 120
```

### Polskie znaki z szablonu i przegląd serwera

```bash przepis
trap 'sh "$SKILL_DIR/scripts/srodowisko-probne.sh" stop "$PWD/e"' EXIT
sh "$SKILL_DIR/scripts/srodowisko-probne.sh" start "$PWD/e" 19350 19351 >/dev/null
swaks --server 127.0.0.1:19350 --to u1@example.test --from jan@example.test --data @"$SKILL_DIR/assets/wiadomosc-polska.eml" --silent 2
python3 "$SKILL_DIR/scripts/odbierz-imap.py" 127.0.0.1 19351 u1 tajne --oczekuj 1 --czekaj 5
sh "$SKILL_DIR/scripts/przeglad-serwera.sh" 127.0.0.1:19350 example.test u1@example.test nieznany@example.test
# oczekiwane: temat=Zażółć gęślą jaźń
# oczekiwane: ZGODNE   obca domena odrzucona (brak open relay)
# limit: 120
```

### Serwer wymagający logowania po STARTTLS

```bash przepis
trap 'sh "$SKILL_DIR/scripts/srodowisko-probne.sh" stop "$PWD/e"' EXIT
sh "$SKILL_DIR/scripts/srodowisko-probne.sh" start "$PWD/e" 19360 19361 --wymagaj-auth --wymagaj-tls-do-auth >/dev/null
D="sh $SKILL_DIR/scripts/diagnoza-smtp.sh --server 127.0.0.1:19360 --to u1@example.test --from jan@example.test"
$D | grep -E "530" || true
$D --auth PLAIN --auth-user jan --auth-password tajne | grep -E "did not advertise" || true
$D --tls --auth PLAIN --auth-user jan --auth-password tajne | grep -E "kod-swaksa" || true
# oczekiwane: 530 5.7.0 Wymagane uwierzytelnienie
# oczekiwane: Host did not advertise authentication
# oczekiwane: kod-swaksa: 0
# limit: 120
```

### Potok swaks, skrzynka, imaptest i audyt TLS

```bash przepis
trap 'sh "$SKILL_DIR/scripts/srodowisko-probne.sh" stop "$PWD/e"' EXIT
sh "$SKILL_DIR/scripts/srodowisko-probne.sh" start "$PWD/e" 19370 19371 >/dev/null
for i in 1 2 3; do swaks --server 127.0.0.1:19370 --to u1@example.test --from jan@example.test --header "Subject: potok $i" --silent 2; done
python3 "$SKILL_DIR/scripts/odbierz-imap.py" 127.0.0.1 19371 u1 tajne --oczekuj 3 --czekaj 5 | tail -1
printf 'From a@b Sat Oct 10 12:00:00 2026\r\nFrom: a@example.test\r\nTo: u1@example.test\r\nSubject: probka\r\nDate: Sat, 10 Oct 2026 12:00:00 +0000\r\nMessage-ID: <p1@example.test>\r\n\r\ntresc\r\n' > probki.mbox
timeout 60 imaptest host=127.0.0.1 port=19371 user=u%d pass=tajne users=1 clients=2 secs=3 mbox=probki.mbox 2>&1 | grep Totals
timeout 100 testssl.sh --quiet --color 0 --warnings batch -t smtp -p 127.0.0.1:19370 2>&1 | grep -E "TLS 1.3"
# oczekiwane: wiadomosci=3
# oczekiwane: Totals
# oczekiwane: TLS 1.3    offered (OK): final
# limit: 300
```

### Przechwycenie przez mailpit

```bash przepis
mailpit --listen 127.0.0.1:38961 --smtp 127.0.0.1:38962 --database "$PWD/mp.db" --disable-version-check > mp.log 2>&1 & m=$!
trap 'kill $m 2>/dev/null; wait $m 2>/dev/null || true' EXIT
for _ in $(seq 50); do curl -s --noproxy '*' -o /dev/null http://127.0.0.1:38961/readyz && break; sleep 0.1; done
swaks --server 127.0.0.1:38962 --to odbiorca@example.test --from nadawca@example.test --header "Subject: Zamówienie nr 7" --silent 2
curl -s --noproxy '*' 'http://127.0.0.1:38961/api/v1/messages' | python3 -c 'import json, sys; d = json.load(sys.stdin); print(d["total"], d["messages"][0]["Subject"])'
# oczekiwane: 1 Zamówienie nr 7
```

## Pułapki

| Pułapka | Co robić |
|---|---|
| `swaks --help` nic nie pokazuje | czytaj podręcznik przez `pod2text` na pliku programu (`references/options.md`) |
| bez `--server` swaks szuka MX w DNS | w piaskownicy DNS nie przechodzi; podawaj `--server`, a do prób MX użyj resolvera klienta |
| domyślny nadawca `użytkownik@danaco-nexus` | serwery odrzucają go (553, 550, relay); podaj `--from` |
| `--attach-type` i `--attach-name` nie działają | stoją PRZED `--attach`, którego dotyczą |
| polskie znaki w temacie | zakoduj RFC 2047 i dodaj `Content-Type` z `charset=UTF-8` (`assets/wiadomosc-polska.eml`) |
| `%MESSAGEID%` w szablonie | token bez nawiasów; zapisz `<%MESSAGEID%>` |
| `--tls` na porcie 465 | port 465 to TLS od połączenia: `--tls-on-connect` |
| `--auth` bez `--tls` kończy się kodem 28 | serwer ogłasza AUTH dopiero po STARTTLS |
| certyfikat samopodpisany „przechodzi” | swaks nie weryfikuje domyślnie; wymuś `--tls-verify` z `--tls-ca-path` |
| hasło w wierszu poleceń | widoczne w `ps`; użyj `SWAKS_OPT_auth_password` |
| kod 0 mimo odrzuconego adresata | przy kilku adresatach kod 24 oznacza tylko, że żaden nie został przyjęty |
| wysyłka przez cudzy serwer | swaks wysyła prawdziwą wiadomość; na serwerach klienta używaj adresów kontrolnych i `--quit-after rcpt` do prób bez wysyłki |

## Pliki paczki

- `references/options.md`: sięgnij po nią, gdy dobierasz opcje albo potrzebujesz podręcznika programu.
- `references/smtp-conversation.md`: sięgnij po nią, gdy czytasz wypis rozmowy, kody SMTP i kody wyjścia swaksa.
- `references/tls-and-auth.md`: sięgnij po nią przy STARTTLS, TLS od połączenia, weryfikacji certyfikatu i mechanizmach AUTH.
- `references/dropout-diagnosis.md`: sięgnij po nią, gdy poczta „nie dochodzi” i trzeba wskazać etap.
- `references/pipeline-with-acceptance.md`: sięgnij po nią przy testach od wysyłki do odbioru IMAP, obciążeniu i polskich znakach.
- `references/integrations.md`: sięgnij po nią, gdy potrzebny jest audyt TLS, DNS domeny lub inne narzędzie obok swaksa.
- `scripts/serwer-smtp-probny.py`: serwer SMTP do prób z odrzuceniami wywoływanymi nazwą adresata.
- `scripts/serwer-imap-probny.sh`: Dovecot nad skrzynkami serwera próbnego.
- `scripts/srodowisko-probne.sh`: jednym poleceniem stawia i zatrzymuje całe środowisko prób.
- `scripts/diagnoza-smtp.sh`: tłumaczy kod swaksa na etap i rodzaj błędu.
- `scripts/odbierz-imap.py`: czyta skrzynkę i sprawdza temat, załączniki, nagłówki, liczbę wiadomości.
- `scripts/przeglad-serwera.sh`: sprawdza open relay, odrzucanie nieznanych adresatów, ogłaszanie STARTTLS i AUTH.
- `assets/wiadomosc-polska.eml`: szablon wiadomości z polskimi znakami do `--data @plik`.
- `assets/swaksrc-lokalny`: wzór pliku `--config` dla prób na lokalnym serwerze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `swaks` · danaco-id-1276 · plik `SKILL.md`
