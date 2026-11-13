---
skill: swaks
danaco-id: danaco-id-1276
program: swaks
plik: references/integrations.md
temat: "Współpraca swaksa z testssl.sh, checkdmarc, openssl s_client, imaptest, mailpit i msmtp"
---

# Integracje

Kiedy czytać ten plik: gdy problem wykracza poza rozmowę SMTP: audyt szyfrowania, DNS domeny, odbiór wiadomości albo porównanie z innym klientem.

| Zadanie | Program | Wywołanie |
|---|---|---|
| audyt TLS portu SMTP | `testssl.sh` | `testssl.sh --quiet --color 0 --warnings batch -t smtp -p 127.0.0.1:19100` |
| tylko certyfikat portu SMTP | `openssl` | `openssl s_client -starttls smtp -connect 127.0.0.1:19100 -servername localhost </dev/null` |
| certyfikat portu 465 | `openssl` | `openssl s_client -connect 127.0.0.1:20100 </dev/null` |
| SPF, DMARC, MX, MTA-STS domeny | `checkdmarc` | `checkdmarc -n https://1.1.1.1/dns-query domena.pl` |
| pojedyncze rekordy DNS | `dig` | `dig +short TXT _dmarc.domena.pl` |
| odbiór i obciążenie IMAP | `imaptest` | `pipeline-with-acceptance.md` |
| przechwycenie poczty aplikacji | `mailpit` | `swaks --server 127.0.0.1:PORT_SMTP ...` |
| wysyłka prawdziwa, nie próbna | `msmtp` | poza zakresem swaksa |

## testssl.sh na SMTP

`-t smtp` każe `testssl.sh` wykonać `EHLO` i `STARTTLS` przed negocjacją TLS. Wystarczy `-p` (protokoły, kilkanaście sekund); `-S -f` dodaje certyfikat i wymianę kluczy. Samopodpisany certyfikat próbny da `CRITICAL (self signed)` i krótka ważność `HIGH`, co jest oczekiwane. Swaks odpowiada na pytanie „czy wiadomość przejdzie”, `testssl.sh` na pytanie „jak silne jest szyfrowanie”: oba przed wdrożeniem serwera.

## checkdmarc

Wymaga dostępu do DNS (w piaskownicy przez resolver DoH `-n https://1.1.1.1/dns-query`), więc nie działa przeciw lokalnemu serwerowi próbnemu. Używaj go dla domeny klienta, gdy swaks pokazuje odrzucenie 5.7.x po `MAIL FROM` albo po treści. Brak DKIM w wyniku jest normalny, bo program nie zna selektora.

## Porównanie z innym klientem

Gdy swaks przechodzi, a aplikacja nie, różnicą bywa EHLO (nazwa), kodowanie nagłówków albo brak STARTTLS. Wyślij przez swaks ten sam komplet nagłówków i porównaj rozmowy w `smtp.log` serwera próbnego z rozmową aplikacji skierowanej na ten serwer.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `swaks` · danaco-id-1276 · plik `references/integrations.md`
