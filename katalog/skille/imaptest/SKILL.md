---
name: imaptest
description: "imaptest sprawdza zgodność i wydajność serwera IMAP: wiele równoległych klientów wykonuje losowe sesje (LIST, SELECT, FETCH, STORE, APPEND, EXPUNGE) i porównuje odpowiedzi z własnym modelem skrzynki, więc łapie błędy protokołu, których nie wykryje ręczny test. OBOWIĄZKOWO użyj przy budowie albo zmianie serwera poczty IMAP, do testu współbieżności i obciążenia skrzynek oraz do porównania odpowiedzi własnego serwera z serwerem referencyjnym Dovecot, który paczka potrafi uruchomić jednym skryptem. Tylko na własnym serwerze testowym."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1266
  program: imaptest
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "master 2026-10-10"
---

# imaptest

Serwer poczty, który przechodzi ręczne próby, zwykle pada na współbieżności: dwa klienty zmieniają tę samą skrzynkę, `EXPUNGE` zmienia numery sekwencyjne,
`UIDVALIDITY` się zmienia. `imaptest` odtwarza takie sytuacje setkami losowych sesji i sam wie, jaką odpowiedź powinien dać poprawny serwer.

## Droga pracy

1. **Próbki.** `python3 "$SKILL_DIR/scripts/probki-mbox.py" probki.mbox --ile 50` zapisuje wiadomości z końcami linii CRLF; bez `mbox=` program kończy się błędem.
2. **Serwer.** Własny serwer musi przyjmować użytkowników `u1…uN` z jednym hasłem. Referencyjny Dovecot: `sh "$SKILL_DIR/scripts/serwer-referencyjny.sh" "$TMPDIR/dovecot-ref" 19143`.
3. **Przebieg.** `imaptest host=127.0.0.1 port=19143 user=u%d pass=tajne users=5 clients=5 secs=30 mbox=probki.mbox`.
4. **Odczyt.** Tabela końcowa pokazuje, jaki procent klientów wykonał polecenie i ile razy; kolumny bez wykonań albo komunikaty `Error` wskazują, czego serwer nie obsłużył.
5. **Porównanie.** Ten sam przebieg na Dovecot i na własnym serwerze; różnica w odpowiedzi to kandydat na błąd własnego serwera. Spór rozstrzyga RFC 9051 (`dokumentacja-offline czytaj "rfc/rfc9051#section-6.4.9"`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `imaptest` z `testy/dovecot/bin/imaptest` |
| serwer referencyjny | Dovecot z `testy/dovecot/sbin/dovecot`, konfiguracja w `scripts/serwer-referencyjny.sh` (bez TLS, Maildir, `127.0.0.1`) |
| pomiar | 5 klientów, 8 s: 3709 logowań, ponad 3700 poleceń SELECT i FETCH, bez błędów |

## Przepisy

```bash przepis
python3 "$SKILL_DIR/scripts/probki-mbox.py" probki.mbox --ile 10
grep -c "^Subject:" probki.mbox
# oczekiwane: 10
```

```bash przepis
imaptest -h 2>&1 | head -1
# oczekiwane: Usage: imaptest
```

```bash przepis
trap 'kill $(cat "$PWD/ref/master.pid") 2>/dev/null' EXIT
python3 "$SKILL_DIR/scripts/probki-mbox.py" probki.mbox --ile 20 >/dev/null
sh "$SKILL_DIR/scripts/serwer-referencyjny.sh" "$PWD/ref" 19188
timeout 60 imaptest host=127.0.0.1 port=19188 user=u%d pass=tajne users=3 clients=3 secs=5 mbox=probki.mbox 2>&1 | grep Totals
# oczekiwane: Totals
# limit: 120
```

## Pułapki

| Pułapka | Co robić |
|---|---|
| `open(~/mail/dovecot-crlf) failed` | podaj `mbox=` z plikiem CRLF |
| wszystkie logowania odrzucone | użytkownicy według wzorca `user=u%d` i hasło `pass=` muszą istnieć na serwerze |
| wiadomości w mbox bez CRLF | generuj `probki-mbox.py`, nie ręcznie |
| Dovecot: `chroot() failed` | konto bez roota wymaga `chroot =` w `service imap-login` (skrypt to ustawia) |
| test niszczy dane | uruchamiaj tylko na serwerze testowym; zapisuje i kasuje wiadomości |

## Pliki paczki

- `scripts/probki-mbox.py`: uruchom przed pierwszym przebiegiem, żeby mieć plik mbox z poprawnymi końcami linii.
- `scripts/serwer-referencyjny.sh`: uruchom, gdy potrzebujesz poprawnego serwera IMAP do porównania odpowiedzi albo do sprawdzenia samego narzędzia.
- `references/scenariusze.md`: sięgnij po nią, gdy dobierasz parametry obciążenia, stany sesji i sposób odczytu błędów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `imaptest` · danaco-id-1266 · plik `SKILL.md`
