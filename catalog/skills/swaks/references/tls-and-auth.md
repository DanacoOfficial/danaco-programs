---
skill: swaks
danaco-id: danaco-id-1276
program: swaks
plik: references/tls-and-auth.md
temat: "STARTTLS, TLS od połączenia, weryfikacja certyfikatu próbnego, mechanizmy AUTH i bezpieczne podawanie haseł"
---

# TLS i uwierzytelnianie

Kiedy czytać ten plik: przy próbach STARTTLS, TLS od połączenia, certyfikatów, AUTH PLAIN, LOGIN i innych mechanizmów oraz przy podawaniu haseł w skryptach.

## Dwa sposoby szyfrowania

| Tryb | Opcja swaksa | Port | Zachowanie |
|---|---|---|---|
| STARTTLS | `--tls` | 25, 587 | połączenie jawne, po `EHLO` polecenie `STARTTLS`; brak STARTTLS w odpowiedzi to błąd (kod 29) |
| STARTTLS opcjonalny | `--tls-optional` | 25, 587 | jak wyżej, ale bez STARTTLS wysyła jawnie; `--tls-optional-strict` przerywa przy błędzie negocjacji |
| TLS od połączenia | `--tls-on-connect` | 465 | uścisk TLS przed banerem; na porcie jawnym kończy się kodem 29 (`wrong version number`) |

Odwrotna pomyłka (`--tls` na porcie TLS od połączenia) kończy się po `--timeout` kodem 21 (`Timeout waiting for server response`), bo serwer czeka na uścisk TLS, a klient na baner.

## Weryfikacja certyfikatu

Domyślnie swaks NIE weryfikuje certyfikatu: `=== TLS peer certificate failed CA verification` to tylko informacja. Wymuszają ją `--tls-verify` (łańcuch i nazwa) albo osobno `--tls-verify-ca`, `--tls-verify-host`.

- Certyfikat próbny (samopodpisany) nie przejdzie `--tls-verify`: `certificate verification failed (self-signed certificate)`. Podaj go jako zaufany: `--tls-ca-path certyfikat.pem`.
- Nazwa w certyfikacie musi pasować do celu połączenia. Certyfikat z `scripts/srodowisko-probne.sh` ma `CN=localhost` i SAN `localhost`, `127.0.0.1`, więc łącz się `--server localhost:PORT` albo `127.0.0.1:PORT`.
- `--tls-verify-target NAZWA` ustawia nazwę do porównania, gdy łączysz się po IP.
- `--tls-sni NAZWA` wybiera certyfikat serwera obsługującego wiele domen.
- `--tls-protocol tlsv1_2` albo `tlsv1_3` wymusza wersję (sprawdzenie, czy serwer odrzuca starsze); `--tls-cipher` zawęża szyfry.
- `--tls-get-peer-cert` wypisuje certyfikat serwera w PEM w wierszach `===`; `--tls-get-peer-chain` cały łańcuch.
- Certyfikat klienta (uwierzytelnianie wzajemne): `--tls-cert`, `--tls-key`, `--tls-chain`.

Pełny audyt szyfrów i protokołów to nie praca swaksa, tylko `testssl.sh -t smtp` (patrz `integrations.md`).

## AUTH

`--auth` bez argumentu wybiera najlepszy mechanizm wspólny z serwerem; `--auth PLAIN`, `LOGIN`, `CRAM-MD5`, `DIGEST-MD5`, `NTLM` wymuszają konkretny. Zainstalowana kopia obsługuje je wszystkie (`swaks --support`).

- Serwer ogłasza AUTH dopiero po STARTTLS, jeśli tak skonfigurowano. Wtedy `--auth` bez `--tls` kończy się `*** Host did not advertise authentication` (kod 28), nie błędem hasła. Lekarstwo: dodaj `--tls`.
- `--auth-optional` próbuje AUTH tylko, gdy serwer go ogłasza; bez ogłoszenia przechodzi dalej (kod 0). Do testów, które mają działać na serwerach z AUTH i bez.
- Serwer próbny przyjmuje użytkowników `u1`, `u2`, `u3`, `jan`, `anna` z hasłem `tajne`; mechanizmy PLAIN i LOGIN.
- `PLAIN` i `LOGIN` niosą hasło w base64, czyli jawnie: używaj ich tylko po TLS. Wypis rozmowy pokazuje dane base64; `--auth-hide-password` zastępuje hasło w wypisie napisem `PROVIDED_BUT_REMOVED` (wysyłane jest prawdziwe).

## Hasła w skryptach

`--auth-password` w wierszu poleceń jest widoczne w liście procesów. W skryptach używaj zmiennej: `SWAKS_OPT_auth_password="$HASLO" swaks ...` albo pliku `--config` z prawami 0600. `--protect-prompt` ukrywa wpisywane hasło przy pytaniu interaktywnym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `swaks` · danaco-id-1276 · plik `references/tls-and-auth.md`
