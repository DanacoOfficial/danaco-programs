---
name: h2spec
description: "Sprawdza, czy serwer HTTP/2 zachowuje się zgodnie ze specyfikacją: 147 przypadków z RFC 9113 (ramki, strumienie, przepływ, błędy połączenia) i RFC 7541 (kompresja nagłówków HPACK), po h2c bez TLS albo przez TLS (-t, -k). Używaj zawsze, gdy trzeba ocenić serwer lub odwrotne proxy HTTP/2 (Caddy, nginx, własny serwer Go lub Rust), zdiagnozować zerwane połączenia, GOAWAY, RST_STREAM, błędy HPACK albo przygotować raport zgodności, także gdy użytkownik mówi tylko „sprawdź HTTP/2” albo „czy serwer jest zgodny z RFC”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1282
  program: h2spec
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.6.0"
---

# h2spec: zgodność serwera HTTP/2 z RFC 9113 i HPACK

h2spec wysyła do serwera celowo wadliwe i skrajne ramki HTTP/2 i porównuje reakcję z wymaganiami RFC 9113 (rozdziały 3–8) oraz RFC 7541 (HPACK). Wynik to lista przypadków z oczekiwaną i rzeczywistą odpowiedzią (GOAWAY, RST_STREAM, zamknięcie połączenia) — nie ocena wydajności. Program jest jedną binarką Go bez zależności.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| zgodność serwera lub proxy HTTP/2 z RFC, przypadki skrajne | **h2spec** |
| zgodność WebSocket (RFC 6455) | `wstest` |
| wydajność i opóźnienia HTTP | `k6`, `locust` |
| nagłówki bezpieczeństwa, TLS domeny | `testssl.sh`, `lighthouse` |
| pojedyncze żądanie i protokół | `curl --http2-prior-knowledge` |

## Przepisy

### Wykaz przypadków bez serwera

`--dryrun` wypisuje tytuły przypadków i nie łączy się z siecią — tak wybierasz zakres przed przebiegiem.

```bash przepis
h2spec --dryrun | head -n 3
h2spec --dryrun hpack | tail -n 2
# oczekiwane: Generic tests for HTTP/2 server
# oczekiwane: dynamic table size update
```

### Pełny przebieg wobec Caddy po h2c

Caddy z `protocols h1 h2 h2c` odpowiada na HTTP/2 bez TLS, więc nie potrzeba certyfikatu. Port powyżej 20000, proces zamykany w `trap`.

```bash przepis
printf '{\n\tadmin off\n\tauto_https off\n\tservers {\n\t\tprotocols h1 h2 h2c\n\t}\n}\n:23580 {\n\trespond "ok" 200\n}\n' > Caddyfile
XDG_DATA_HOME=$PWD/d XDG_CONFIG_HOME=$PWD/c caddy run --config Caddyfile --adapter caddyfile > caddy.log 2>&1 &
trap 'kill $!' EXIT
curl -s --retry 15 --retry-connrefused --retry-delay 1 --http2-prior-knowledge -o /dev/null -w '%{http_version}\n' http://127.0.0.1:23580/
h2spec -p 23580 -S -o 3 -j junit.xml > wynik.txt || echo "kod=$?"
grep -E '^[0-9]+ tests' wynik.txt
# limit: 120
# oczekiwane: 2
# oczekiwane: kod=1
# oczekiwane: 147 tests
```

### Jeden rozdział RFC i raport JUnit

Identyfikator rozdziału (`http2/5.1`, `hpack/2.3`) zawęża przebieg do kilku sekund; `-j` zapisuje raport dla CI.

```bash przepis
printf '{\n\tadmin off\n\tauto_https off\n\tservers {\n\t\tprotocols h1 h2 h2c\n\t}\n}\n:23581 {\n\trespond "ok" 200\n}\n' > Caddyfile
XDG_DATA_HOME=$PWD/d XDG_CONFIG_HOME=$PWD/c caddy run --config Caddyfile --adapter caddyfile > caddy.log 2>&1 &
trap 'kill $!' EXIT
curl -s --retry 15 --retry-connrefused --retry-delay 1 --http2-prior-knowledge -o /dev/null http://127.0.0.1:23581/
h2spec -p 23581 -o 3 -j junit.xml http2/5.1 | tail -n 2
grep -c '<testcase' junit.xml
# limit: 120
# oczekiwane: 16 passed
# oczekiwane: 16
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-h` nie jest pomocą | w h2spec `-h` to host, pomoc to `--help` | adres podawaj `-h host -p port`, pomoc `--help` |
| połączenie odrzucone albo brak odpowiedzi | serwer nie mówi h2c, a h2spec domyślnie łączy się bez TLS | serwer z TLS testuj `-t -k` (`-k` pomija weryfikację certyfikatu próbnego) |
| krótszy limit czasu niż serwera | domyślny limit przypadku to 2 s, a skrót to `-o` | `-o 3` albo więcej dla serwerów za proxy |
| kod wyjścia 1 mimo działającego serwera | przypadki ostre (`-S`) wykrywają łagodniejszą obsługę niż nakazuje RFC | czytaj listę ×; część to świadoma tolerancja serwera, nie błąd |

## Pliki paczki

- `references/interpretacja-wyniku.md` — kiedy czytać wynik przebiegu: mapa rozdziałów RFC na grupy przypadków, typowe niezaliczone przypadki i ich znaczenie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `h2spec` · danaco-id-1282 · plik `SKILL.md`
