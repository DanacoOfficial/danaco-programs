---
name: msmtp
description: "msmtp 1.8.32: wysyła pocztę przez serwer SMTP z wiersza poleceń i skryptów, w trybie zgodnym z sendmail (-t bierze odbiorców z nagłówków), z kontami w pliku konfiguracji, TLS i STARTTLS, hasłem z polecenia (passwordeval), dziennikiem wysyłek i kodami wyjścia sysexits (75 — ponów później). Paczka daje lokalny odbiornik Mailpit do bezpiecznej próby. Używaj zawsze, gdy trzeba wysłać e-mail ze skryptu albo zadania cyklicznego, powiadomienie z serwera, przetestować wiadomość z polskimi znakami przed wysyłką, sprawdzić możliwości serwera SMTP klienta albo zdiagnozować błąd wysyłki. Odczyt skrzynki to himalaya, test poczty aplikacji mailpit, newsletter listmonk."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0308
  program: msmtp
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.8.32"
---

# msmtp

msmtp przekazuje gotową wiadomość serwerowi SMTP — nie ma kolejki ani ponawiania. Wysłanej
poczty nie da się cofnąć, dlatego każdą nową wiadomość (temat z polskimi znakami, nagłówki,
odbiorcy) sprawdź najpierw na lokalnym Mailpit, a dopiero potem przełącz konto na prawdziwy serwer.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `msmtp` → nakładka `bin/msmtp` (pakiet w `poczta/msmtp/program`) |
| wersja | `msmtp version 1.8.32` |
| konfiguracja | `msmtp -C plik` (prawa 600, gdy zawiera sekrety); bez `-C` szuka `~/.msmtprc` (brak) |
| sieć | z sesji konta porty SMTP (25, 465, 587) są osiągalne |
| odbiornik próbny | `mailpit` na 127.0.0.1 (skrypt paczki) |

Kiedy co innego: odczyt, wyszukiwanie i wysyłka w jednym kliencie — `himalaya`; test poczty
wysyłanej przez aplikację — `mailpit`; kampanie i listy mailingowe — `listmonk`; kopia skrzynki —
`mbsync`; dostawca z API HTTP (SendGrid, Mailgun) — `curl`.

## Przepisy

### Wiadomość z polskim tematem do Mailpit

```bash przepis
bash "$SKILL_DIR/scripts/mailpit-proba.sh" start 28045 && . ./mailpit.env
sed -e "s#KATALOG#$PWD#g" -e "s#PORT#28045#" "$SKILL_DIR/assets/msmtprc" > msmtprc && chmod 600 msmtprc
printf 'To: odbiorca@danaco.test\nFrom: Sklep <nadawca@danaco.test>\nSubject: =?UTF-8?B?%s?=\nMIME-Version: 1.0\nContent-Type: text/plain; charset=UTF-8\nContent-Transfer-Encoding: 8bit\n\nTreść: zażółć gęślą jaźń\n' \
  "$(printf 'Potwierdzenie zamówienia nr 1024' | base64 -w0)" | msmtp -C msmtprc -t && echo wyslano
sleep 1
curl -s "$MAILPIT_API/messages" | jq -r '.messages[0] | .Subject + " -> " + .To[0].Address'
grep -o 'smtpstatus=250' msmtp.log
bash "$SKILL_DIR/scripts/mailpit-proba.sh" stop
# oczekiwane: wyslano
# oczekiwane: Potwierdzenie zamówienia nr 1024 -> odbiorca@danaco.test
# oczekiwane: smtpstatus=250
```

Temat z polskimi znakami koduj MIME (`=?UTF-8?B?…?=`), treść z `Content-Type: text/plain;
charset=UTF-8` — inaczej część klientów pokaże „krzaki”. `-t` bierze odbiorców z `To`, `Cc`, `Bcc`
(i usuwa `Bcc` z wiadomości). Brakujące `Date` i `Message-ID` msmtp dopisuje sam. Wiadomości z
HTML i załącznikami składaj biblioteką (Python `email.message.EmailMessage`), nie `printf`.

### Kod wyjścia: serwer niedostępny i plik z hasłem

```bash przepis
sed -e "s#KATALOG#$PWD#g" -e "s#PORT#28099#" "$SKILL_DIR/assets/msmtprc" > msmtprc && chmod 600 msmtprc
printf 'Subject: proba\n\nx\n' | timeout 30 msmtp -C msmtprc odbiorca@danaco.test 2>&1 | head -1 || true
printf 'Subject: proba\n\nx\n' | timeout 30 msmtp -C msmtprc odbiorca@danaco.test 2>/dev/null || echo "kod=$?"
printf 'password jawne\n' >> msmtprc && chmod 644 msmtprc
printf 'Subject: proba\n\nx\n' | msmtp -C msmtprc odbiorca@danaco.test 2>&1 | grep -o 'must have no more than user read/write permissions' || true
# oczekiwane: cannot connect to 127.0.0.1, port 28099
# oczekiwane: kod=75
# oczekiwane: must have no more than user read/write permissions
```

Kody wyjścia: 0 — wysłano; 75 (`EX_TEMPFAIL`) — połączenie, ponów później; 69 (`EX_UNAVAILABLE`) —
serwer odrzucił wiadomość; 77 (`EX_NOPERM`) — uwierzytelnianie; 78 (`EX_CONFIG`) — konfiguracja,
w tym plik z sekretem czytelny dla innych. W skrypcie ponawiaj tylko 75. Hasło trzymaj w osobnym
pliku 0600 (`passwordeval "cat …/haslo-smtp"`), nie w `msmtprc`.

### Podgląd konfiguracji konta bez wysyłki

```bash przepis
sed -e "s#KATALOG#$PWD#g" -e "s#PORT#28045#" "$SKILL_DIR/assets/msmtprc" > msmtprc && chmod 600 msmtprc
(umask 077; printf 'haslo-proby' > haslo-smtp)
msmtp -C msmtprc -a klient -P < /dev/null 2>&1 | grep -E '^(host|port|tls_starttls|password|remove_bcc_headers) '
# oczekiwane: host = smtp.klient.pl
# oczekiwane: port = 587
# oczekiwane: tls_starttls = on
# oczekiwane: password = *
# oczekiwane: remove_bcc_headers = on
```

`-P` wypisuje ustawienia wybranego konta i kończy pracę — czytaj je z `< /dev/null`, bo bez tego
msmtp czeka na treść wiadomości. Polecenie z `passwordeval` jest wtedy wykonywane (hasło widać
jako `*`), więc brak pliku z hasłem wyjdzie już na tym etapie.

### Możliwości serwera SMTP klienta

```bash przepis-bez-uruchomienia
# powód: łączy się z zewnętrznym serwerem pocztowym klienta
msmtp --host=smtp.klient.pl --port=587 --tls=on --tls-starttls=on --serverinfo
```

Wynik pokazuje TLS, certyfikat, `SIZE` (limit wiadomości), `SMTPUTF8` i metody `AUTH`. Z niego
dobierasz konto: 587 ze `tls_starttls on` albo 465 ze `tls_starttls off`, `auth on`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `account default not found: no configuration file available`, kod 78 | brak `-C` | `msmtp -C msmtprc` |
| polecenie wisi | czeka na wiadomość na stdin (`-P`, `--serverinfo` w skrypcie) | `< /dev/null` |
| `contains secrets and therefore must have no more than user read/write permissions` | plik z hasłem z prawami szerszymi niż 600 | `chmod 600`, hasło przez `passwordeval` |
| temat z `Ã³` zamiast `ó` | temat bez kodowania MIME | `=?UTF-8?B?…?=` albo biblioteka |
| `-t` wysyła też do adresu z `Bcc` widocznego w treści | wiadomość składana ręcznie z `Bcc` | `-t` usuwa `Bcc`; nie dopisuj odbiorców ukrytych do treści ręcznie |
| odbiorca nie dostał, kod 0 | serwer przyjął, ale odrzucił dalej (SPF, DKIM) | dziennik serwera i rekordy DNS domeny nadawcy |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/msmtprc` | wzór konfiguracji: konto `proba` (Mailpit) i `klient` (587, STARTTLS, hasło z pliku), dziennik w projekcie |
| `scripts/mailpit-proba.sh` | lokalny odbiornik próbny: `start PORT` (SMTP na PORT, API na PORT+1, plik `mailpit.env`), `stop` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `msmtp` · danaco-id-0308 · plik `SKILL.md`
