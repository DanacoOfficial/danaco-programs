---
name: wstest
description: "Sprawdza zgodność serwera lub klienta WebSocket z RFC 6455 zestawem Autobahn Testsuite (wstest 25.10.1): ponad 500 przypadków ramek, fragmentacji, UTF-8, zamykania połączenia i kompresji, tryby fuzzingclient, fuzzingserver i echoserver, raport HTML i JSON. Używaj zawsze, gdy trzeba ocenić poprawność kanału WebSocket (serwer Go, Rust, Node, Python, proxy), zdiagnozować błędne zamykanie połączenia, złą walidację UTF-8 albo przygotować raport zgodności, także gdy użytkownik mówi tylko „sprawdź WebSocket”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1283
  program: wstest
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "25.10.1"
---

# wstest: zgodność WebSocket z RFC 6455 (Autobahn Testsuite)

wstest to polecenie Autobahn Testsuite — standardowego zestawu zgodności RFC 6455. W trybie `fuzzingclient` łączy się z badanym serwerem i uruchamia przypadki, w trybie `fuzzingserver` czeka na badanego klienta, a `echoserver` daje serwer odniesienia. Zestaw jest napisany w Pythonie 2.7, więc działa na odizolowanym PyPy 2.7 w katalogu programu; nakładka `wstest` ukrywa tę różnicę. Bez Dockera i bez dostępu do TLS (adresy `wss://` nie są obsługiwane).

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| zgodność serwera lub klienta WebSocket z RFC 6455 | **wstest** |
| zgodność HTTP/2 | `h2spec` |
| zachowanie WebSocket w przeglądarce | `playwright`, testy WPT (`wpt`) |
| jedno połączenie WebSocket ręcznie | `websocat`, `websockify` |
| obciążenie WebSocket | `k6`, `locust` |

## Przepisy

### Serwer odniesienia i przebieg przypadków 1.1 i 6.1

`echoserver` jest serwerem zgodnym z RFC dostarczonym przez zestaw; `-u 0` wyłącza stronę WWW. Specyfikacja to plik JSON z adresem badanego serwera.

```bash przepis
wstest -m echoserver -w ws://127.0.0.1:23591 -u 0 > serwer.log 2>&1 &
trap 'kill $!' EXIT
printf '{"outdir": "./raport", "servers": [{"agent": "odniesienie", "url": "ws://127.0.0.1:23591"}], "cases": ["1.1.*", "6.1.*"], "exclude-cases": [], "exclude-agent-cases": {}}\n' > spec.json
curl -s --retry 15 --retry-connrefused --retry-delay 1 -o /dev/null http://127.0.0.1:23591/ || true
wstest -m fuzzingclient -s spec.json 2>&1 | grep -E '^Ok, will run'
ls raport | grep -c '^odniesienie_case_'
# limit: 120
# oczekiwane: Ok, will run 11 test cases
# oczekiwane: 11
```

### Podsumowanie raportu skryptem

Skrypt czyta `index.json` i wypisuje liczby przypadków według wyniku oraz identyfikatory niezaliczonych.

```bash przepis
wstest -m echoserver -w ws://127.0.0.1:23592 -u 0 > serwer.log 2>&1 &
trap 'kill $!' EXIT
printf '{"outdir": "./raport", "servers": [{"agent": "odniesienie", "url": "ws://127.0.0.1:23592"}], "cases": ["2.*", "3.*"], "exclude-cases": [], "exclude-agent-cases": {}}\n' > spec.json
curl -s --retry 15 --retry-connrefused --retry-delay 1 -o /dev/null http://127.0.0.1:23592/ || true
wstest -m fuzzingclient -s spec.json > /dev/null 2>&1
python3 -I "$SKILL_DIR/scripts/podsumuj-raport.py" raport/index.json
# limit: 120
# oczekiwane: odniesienie: 18 przypadków
# oczekiwane: niezaliczone: brak
```

Podział między `OK` a `NON-STRICT` w grupach 2 i 3 zależy od czasu odpowiedzi serwera i zmienia się między
przebiegami (np. 15 i 3 albo 16 i 2); o zgodności decyduje brak przypadków niezaliczonych.

### Wykluczenie przypadku i wybór grupy

`exclude-cases` pomija wskazane przypadki (np. wolne albo znane odstępstwa serwera); `cases` przyjmuje wzorce z gwiazdką.

```bash przepis
wstest -m echoserver -w ws://127.0.0.1:23593 -u 0 > serwer.log 2>&1 &
trap 'kill $!' EXIT
printf '{"outdir": "./raport", "servers": [{"agent": "odniesienie", "url": "ws://127.0.0.1:23593"}], "cases": ["7.1.*"], "exclude-cases": ["7.1.5"], "exclude-agent-cases": {}}\n' > spec.json
curl -s --retry 15 --retry-connrefused --retry-delay 1 -o /dev/null http://127.0.0.1:23593/ || true
wstest -m fuzzingclient -s spec.json 2>&1 | grep -E '^Ok, will run'
# limit: 120
# oczekiwane: Ok, will run 5 test cases
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ImportError: No module named OpenSSL` | zestaw pracuje na PyPy 2.7 bez pyOpenSSL; moduł TLS jest ładowany tylko dla `wss://` | badaj serwer po `ws://` (za terminatorem TLS), nie po `wss://` |
| `Connection ... failed` i zero przypadków | badany serwer nie nasłuchuje albo adres w `servers[].url` jest błędny | sprawdź adres `curl`-em i uruchom serwer przed `wstest` |
| przebieg trwa minutami | grupy 9 (wydajność) i 12–13 (kompresja) wysyłają duże ładunki | wyłącz je `exclude-cases: ["9.*", "12.*", "13.*"]` albo zawęź `cases` |
| `UNIMPLEMENTED` zamiast `OK` | serwer nie obsługuje funkcji opcjonalnej (np. permessage-deflate) | to nie błąd; zalicza się `OK`, `NON-STRICT` i `INFORMATIONAL` |
| katalog `raport` pełen plików | jeden plik HTML i JSON na przypadek | raport pisz do `outdir` w `$TMPDIR` albo katalogu projektu |

## Pliki paczki

- `scripts/podsumuj-raport.py` — gdy trzeba policzyć wyniki z index.json i wypisać niezaliczone przypadki.
- `references/interpretacja-raportu.md` — kiedy czytać raport: grupy przypadków, znaczenie wyników i zasada oceny, pomiar serwera odniesienia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wstest` · danaco-id-1283 · plik `SKILL.md`
