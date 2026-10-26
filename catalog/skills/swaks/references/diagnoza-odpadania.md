---
skill: swaks
danaco-id: danaco-id-1276
program: swaks
plik: references/diagnoza-odpadania.md
temat: "Procedura ustalania, na którym etapie wiadomość odpada: od DNS i połączenia po dostarczenie do skrzynki"
---

# Gdzie wiadomość odpada

Kiedy czytać ten plik: gdy poczta „nie dochodzi”, serwer odrzuca wiadomość albo trzeba wskazać, który etap zawodzi.

## Zasada

Ścieżka wiadomości to ciąg etapów, a każdy ma własny kod wyjścia swaksa. Najpierw uruchom pełną wysyłkę przez `scripts/diagnoza-smtp.sh`, który z kodu i odpowiedzi serwera podaje etap i rodzaj błędu (tymczasowy 4xx, trwały 5xx). Dopiero gdy etapem jest „wysłano, ale nie dotarło”, szukaj po stronie serwera.

```bash
sh "$SKILL_DIR/scripts/diagnoza-smtp.sh" --server 127.0.0.1:19025 --to pelna@example.test --from jan@example.test
```

## Etapy i miejsce szukania

| Etap | Kod swaksa | Co sprawdzić |
|---|---|---|
| nazwa i MX | 2 przy `--to` bez `--server` | rekordy MX domeny (`dig MX domena`); w piaskownicy zwykłe DNS nie przechodzi, więc w próbach zawsze podawaj `--server` |
| połączenie | 2 albo 21 | czy usługa słucha (`ss -ltn`), zapora, port (25, 465, 587); baner 421 oznacza przeciążenie lub blokadę adresu |
| EHLO | 22 | serwer odrzuca nazwę z `--helo`; użyj nazwy z DNS |
| TLS | 29, 32 | `--tls` na porcie TLS od połączenia i odwrotnie; wygasły certyfikat przy `--tls-verify`; audyt: `testssl.sh -t smtp` |
| AUTH | 28 | AUTH ogłaszany po STARTTLS; mechanizm; hasło; konto zablokowane |
| MAIL FROM | 23 | 530: serwer wymaga AUTH przed `MAIL`; 553/550: nadawca spoza dozwolonych; rekord SPF nadawcy przy odrzuceniu po adresie IP |
| RCPT TO | 24 | 550 adresat nieznany; 554 relay (domena adresata nie jest obsługiwana, a klient nie jest uwierzytelniony); 451 greylisting; 452 skrzynka pełna |
| DATA i treść | 25, 26 | 552 za duża wiadomość (porównaj `SIZE` z EHLO); 554 treść uznana za spam lub wirusa; brak `Message-ID` albo `Date`, które wymusza polityka |
| po przyjęciu | 0 | wiadomość przyjęta do kolejki, ale nie ma jej w skrzynce: dziennik serwera, filtr, folder spamu; sprawdź skrzynkę przez IMAP (`scripts/odbierz-imap.py`) |

## Zawężanie

`--quit-after ETAP` kończy rozmowę po wybranym kroku bez wysyłania wiadomości, więc bezpiecznie sprawdza kolejne etapy na serwerze produkcyjnym klienta: najpierw `--quit-after connect`, potem `first-helo`, `tls`, `auth`, `mail`, `rcpt`. Ostatni etap, który kończy się kodem 0, wskazuje, że zawodzi następny.

```bash
for etap in connect first-helo tls auth mail rcpt; do
  swaks --server 127.0.0.1:19025 --tls --to u1@example.test --from jan@example.test --quit-after "$etap" --silent 3
  echo "$etap kod=$?"
done
```

Na serwerze produkcyjnym używaj adresów kontrolnych klienta i zawsze `--quit-after rcpt` albo wcześniejszego: dalszy etap wysyła prawdziwą wiadomość.

## Opóźnienia i greylisting

`--show-time-lapse` dopisuje czasy między krokami; odpowiedź 451 `4.7.1` na `RCPT` z komunikatem o późniejszej próbie to greylisting, a ponowienie po kilku minutach przechodzi. Serwer, który odpowiada na `RCPT` kilkanaście sekund, wykonuje zapytania DNS (SPF, odwrotne DNS) przed odpowiedzią.

## SPF, DKIM, DMARC

Odrzucenie z kodem 5.7.x po `MAIL FROM` albo po treści z napisem o SPF, DKIM lub DMARC wskazuje na DNS nadawcy, nie na swaksa. Rekordy domeny sprawdź `checkdmarc` (patrz `integracje.md`); selektor DKIM sprawdzisz `dig TXT selektor._domainkey.domena`. Swaks nie podpisuje DKIM, więc wysyłka próbna z domeny wymagającej podpisu zostanie odrzucona tam, gdzie polityka DMARC to `reject`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `swaks` · danaco-id-1276 · plik `references/diagnoza-odpadania.md`
