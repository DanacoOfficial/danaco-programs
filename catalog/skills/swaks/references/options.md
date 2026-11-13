---
skill: swaks
danaco-id: danaco-id-1276
program: swaks
plik: references/options.md
temat: "Opcje swaksa pogrupowane według zadania, konfiguracja, zmienne środowiska i czytanie podręcznika"
---

# Opcje swaksa

Kiedy czytać ten plik: przy doborze opcji do zadania albo gdy `swaks --help` nie pokazuje podręcznika.

## Podręcznik

`swaks --help` na tym serwerze wypisuje tylko „Brak podręcznika dla swaks” (brak `man`). Pełny podręcznik jest w pliku programu:

```bash
pod2text /danaco-nexus/danaco-programs/tests/swaks/program/usr/bin/swaks | sed -n '/--quit-after/,+12p'
```

`swaks --support` wypisuje możliwości zainstalowanej kopii (TLS, AUTH CRAM-MD5, DIGEST-MD5, NTLM i podstawowe, MX, IPv6, gniazda unixowe).

## Cel i koperta

| Opcja | Znaczenie |
|---|---|
| `--server HOST[:PORT]` (`-s`) | serwer docelowy; bez niej swaks szuka MX adresata przez DNS |
| `--port`, `--protocol` | port; `SMTP`, `ESMTP`, `LMTP`, `SSMTP`, `ESMTPS`, `ESMTPA`, `ESMTPSA` |
| `--to` (`-t`), `--cc`, `--bcc` | adresaci koperty; przecinkami kilku |
| `--from` (`-f`) | nadawca koperty (`MAIL FROM`); domyślnie `użytkownik@host` lokalny |
| `--helo` (`--ehlo`, `--lhlo`) | nazwa podawana w EHLO |
| `--copy-routing DOMENA` | MX liczony dla domeny, wiadomość idzie na wskazany adres |

## Treść

| Opcja | Znaczenie |
|---|---|
| `--header "Nazwa: wartość"` | nagłówek; zastępuje domyślny o tej nazwie |
| `--add-header "Nazwa: wartość"` | dodatkowy nagłówek, nie zastępuje |
| `--body TEKST` albo `@plik` | treść; `-` czyta stdin |
| `--data @plik` | cała wiadomość z nagłówkami; tokeny `%DATE%`, `%TO_ADDRESS%`, `%FROM_ADDRESS%`, `%MESSAGEID%` (bez nawiasów `<>`) |
| `--attach @plik` | załącznik MIME; `--attach-type` i `--attach-name` stoją PRZED `--attach`, którego dotyczą |
| `--attach-body` | dodatkowa część treści |
| `--dump-mail` (`--dump`) | wypisuje wiadomość (albo ustawienia) i nie łączy się z serwerem |

## Szyfrowanie i logowanie

Pełny opis: `tls-and-auth.md`. Skrót: `--tls`, `--tls-optional`, `--tls-on-connect`, `--tls-verify`, `--tls-ca-path`, `--tls-sni`, `--tls-protocol`, `--tls-cipher`, `--tls-cert`, `--tls-key`, `--tls-get-peer-cert`; `--auth [MECHANIZM]`, `--auth-user`, `--auth-password`, `--auth-optional`, `--auth-hide-password`.

## Przebieg i wyjście

| Opcja | Znaczenie |
|---|---|
| `--quit-after ETAP` | kończy rozmowę poprawnym `QUIT` po etapie: `connect`, `first-helo`, `tls`, `helo`, `auth`, `mail`, `rcpt`, `xclient`; `data` i `dot` są niedozwolone |
| `--drop-after ETAP`, `--drop-after-send ETAP` | zrywa połączenie bez `QUIT` (próba odporności serwera); dopuszcza `data` i `dot` |
| `--pipeline` | PIPELINING, gdy serwer go ogłasza |
| `--timeout SEK` | limit odpowiedzi (domyślnie 30 s) |
| `--hide-send`, `--hide-receive`, `--hide-informational`, `--hide-all` | ukrywają kierunki rozmowy |
| `--silent [1-3]` | 1: wynik tylko po błędzie, 2: tylko błędy, 3: nic |
| `--suppress-data` | skraca wypis treści w rozmowie |
| `--show-time-lapse` | czasy między krokami (diagnoza opóźnień, greylisting) |
| `--output FILE`, `--output-file-stdout`, `--output-file-stderr` | zapis rozmowy do pliku |
| `--local-interface`, `--local-port` | adres i port źródłowy klienta (test list dostępu po IP) |
| `--xclient-*`, `--proxy-*` | podszywanie IP klienta wobec serwera, który ufa XCLIENT lub PROXY |

## Konfiguracja

`--config PLIK` czyta opcje z pliku (jedna opcja w wierszu, `#` to komentarz); wzór: `assets/swaksrc-lokalny`. Bez `--config` swaks szuka `.swaksrc` w `$SWAKS_HOME`, `$HOME`, `$LOGDIR`. Zmienne `SWAKS_OPT_nazwa=wartość` (myślniki jako podkreślniki: `SWAKS_OPT_auth_password`) ustawiają opcje bez śladu w wierszu poleceń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `swaks` · danaco-id-1276 · plik `references/options.md`
