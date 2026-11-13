---
skill: swaks
danaco-id: danaco-id-1276
program: swaks
plik: references/pipeline-with-acceptance.md
temat: "Potok wysyłka swaks, serwer próbny, skrzynka Maildir, odczyt przez IMAP, imaptest i mailpit"
---

# Potok: wysyłka swaks do odbioru

Kiedy czytać ten plik: gdy test ma dowieść, że wiadomość wysłana SMTP trafia do skrzynki i jest czytelna przez IMAP, albo gdy trzeba zbudować środowisko prób bez wysyłki poza serwer.

## Środowisko próbne

`scripts/srodowisko-probne.sh start KATALOG PORT_SMTP PORT_IMAP` stawia trzy elementy, wszystkie na 127.0.0.1:

| Element | Port | Rola |
|---|---|---|
| serwer SMTP (`serwer-smtp-probny.py`) | PORT_SMTP (STARTTLS), PORT_SMTP+1000 (TLS od połączenia) | przyjmuje pocztę, stosuje odrzucenia z `smtp-conversation.md`, dostarcza do Maildir |
| certyfikat próbny | plik `KATALOG/certyfikat.pem` | samopodpisany, `CN=localhost`, ważny 2 dni |
| serwer IMAP (Dovecot z `testy/dovecot`) | PORT_IMAP | czyta te same skrzynki; użytkownicy `u1`, `u2`, `u3`, `jan`, `anna`, hasło `tajne` |

Dodatkowe opcje po porcie IMAP trafiają do serwera SMTP: `--wymagaj-tls-do-auth`, `--wymagaj-auth`, `--limit-rozmiaru BAJTY`. Zatrzymanie: `srodowisko-probne.sh stop KATALOG`. Dziennik rozmów: `KATALOG/smtp.log`; skrzynki: `KATALOG/poczta/UŻYTKOWNIK/Maildir`.

Wolne porty wybierz w zakresie 19000–29000 i sprawdź `ss -ltn`; porty z przepisów paczki są zajęte tylko na czas przepisu.

## Wysyłka i odbiór

```bash
swaks --server 127.0.0.1:19100 --tls --auth PLAIN --auth-user jan --auth-password tajne \
  --to u1@example.test --from jan@example.test --header "X-Zlecenie: 42" --attach-name raport.txt --attach @raport.txt
python3 "$SKILL_DIR/scripts/odbierz-imap.py" 127.0.0.1 19101 u1 tajne --oczekuj 1 --naglowek X-Zlecenie --czekaj 5
```

`odbierz-imap.py` wypisuje temat (zdekodowany z RFC 2047), nadawcę, typ, nazwy załączników i wskazane nagłówki, po czym `wiadomosci=N`. Kod wyjścia 1, gdy liczba wiadomości różni się od `--oczekuj`. Dzięki temu test brzmi: wysłano, odebrano, zgadza się temat, załącznik i nagłówek.

## Polskie znaki

Swaks wysyła nagłówki i treść bajt w bajt. Temat `Próba` wpisany wprost jest niezgodny z RFC 5322 (nagłówek nie może mieć znaków spoza ASCII bez kodowania), a treść bez `Content-Type: text/plain; charset=UTF-8` odbiorca może odczytać w złym kodowaniu. Zakoduj temat (`=?UTF-8?B?…?=`, base64 z `printf 'Próba' | base64`) i dodaj nagłówek `Content-Type`; gotowy szablon to `assets/wiadomosc-polska.eml` używany przez `--data @plik`.

## Obciążenie wysyłką

Swaks wysyła jedną wiadomość na wywołanie. Obciążenie SMTP to wiele wywołań naraz:

```bash
for i in 1 2 3 4 5 6 7 8; do
  swaks --server 127.0.0.1:19100 --to u1@example.test --from jan@example.test --header "Subject: obciazenie $i" --silent 2 &
done
wait
```

Po zakończeniu `odbierz-imap.py ... --oczekuj 8` potwierdza, że żadna wiadomość nie zginęła. Wiadomości o tej samej treści bez własnego `Message-ID` mają różne identyfikatory, bo swaks nadaje je przy każdym wywołaniu.

## imaptest po wysyłce

Serwer IMAP z tego samego katalogu można obciążyć `imaptest` po tym, jak skrzynka dostanie pocztę z SMTP. `imaptest` wymaga pliku mbox z końcami linii CRLF (paczka `imaptest` ma generator) i użytkowników według wzorca `u%d`:

```bash
imaptest host=127.0.0.1 port=19101 user=u%d pass=tajne users=1 clients=2 secs=5 mbox=probki.mbox
```

Przebieg zapisuje i kasuje wiadomości, więc wykonuj go po odczytach i asercjach, nie przed nimi.

## Własny serwer zamiast próbnego

Zamień `--server` na adres testowanego serwera SMTP, a `odbierz-imap.py` skieruj na jego IMAP. Serwer próbny stanowi wzorzec oczekiwanych odpowiedzi: ta sama kolejność prób na obu pokaże, gdzie zachowania się różnią.

## Mailpit zamiast skrzynki

Gdy wystarczy sprawdzić, że wiadomość dotarła do SMTP, a odczyt przez IMAP nie jest potrzebny, użyj `mailpit` jako celu: `swaks --server 127.0.0.1:PORT_SMTP ...`, odczyt `curl --noproxy '*' http://127.0.0.1:PORT_WWW/api/v1/search?query=subject:...`. Mailpit przyjmuje każdą pocztę, więc nie pokaże odrzuceń; do prób odrzuceń służy serwer próbny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `swaks` · danaco-id-1276 · plik `references/pipeline-with-acceptance.md`
