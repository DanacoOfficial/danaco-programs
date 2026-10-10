---
name: jfr
description: "Czyta i przetwarza nagrania Java Flight Recorder (.jfr): podsumowanie, ponad 60 gotowych widoków (najgorętsze metody, pauzy GC, alokacje, rywalizacja o blokady, wyjątki, I/O), eksport zdarzeń do JSON i XML, usuwanie danych wrażliwych (scrub), składanie i dzielenie nagrań (jfr z JDK 21.0.12.1 Temurin). Używaj zawsze, gdy jest plik .jfr albo pada „profil aplikacji Java”, „gdzie JVM traci czas”, „co alokuje”, „pauzy GC z nagrania”, „przeanalizuj nagranie JFR”, „usuń zmienne środowiskowe z nagrania”, także gdy użytkownik nie wymienia jfr."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jfr, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0746
  program: jfr
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jfr — analiza nagrań Java Flight Recorder

`jfr` **nie nagrywa** — czyta pliki `.jfr`. Nagranie powstaje w JVM na dwa sposoby:

- od startu: `java -Xmx512m -XX:StartFlightRecording=filename=/ścieżka/n.jfr,settings=profile …`
  (zapis przy zakończeniu JVM; `duration=60s` kończy wcześniej);
- w działającej JVM: `jcmd <PID> JFR.start name=p duration=60s filename=/ścieżka/n.jfr`.

Ustawienia `default` mają narzut poniżej 1%, `profile` (gęstsze próbkowanie, alokacje) około 2% —
oba nadają się na produkcję na kilka minut.

## Podpolecenia

| Polecenie | Do czego |
|---|---|
| `jfr summary n.jfr` | czas nagrania i liczba zdarzeń każdego typu — zawsze na początek |
| `jfr view <widok> n.jfr` | gotowa tabela; lista widoków: `jfr help view` |
| `jfr print --events <typ> [--json] [--stack-depth N] n.jfr` | surowe zdarzenia (tekst, JSON, XML) |
| `jfr scrub --exclude-events <typy> we.jfr wy.jfr` | kopia bez wskazanych zdarzeń, kategorii albo wątków |
| `jfr metadata n.jfr` | opis typów zdarzeń i pól |
| `jfr assemble <repozytorium> n.jfr` | złożenie nagrania z fragmentów po awarii JVM |
| `jfr disassemble --max-size <bajty> n.jfr` | podział dużego nagrania |

Najczęstsze widoki: `hot-methods` (CPU), `gc-pauses`, `gc`, `allocation-by-class`,
`allocation-by-site`, `contention-by-site` (blokady), `exception-by-site`, `file-reads-by-path`,
`socket-reads-by-host`, `thread-cpu-load`, `memory-leaks-by-class`, `jvm-flags`, `cpu-load`.
`--width 160` poszerza kolumny, `--verbose` pokazuje zapytanie widoku.

## Przepisy

Przepisy tworzą nagranie `nagranie.jfr` skryptem `scripts/nagranie-testowe.sh` (aplikacja testowa
`assets/Magazyn.java` przez kilka sekund z `-XX:StartFlightRecording`).

Pierwsze spojrzenie: podsumowanie, gdzie idzie CPU i jaki GC pracował (pauzy pokaże
`jfr view gc-pauses`; w krótkim nagraniu bywa ich zero):

```bash przepis
bash "$SKILL_DIR/scripts/nagranie-testowe.sh" praca 3
jfr summary nagranie.jfr | head -6
jfr view hot-methods nagranie.jfr | head -6
jfr view gc-configuration nagranie.jfr | grep -E "Young GC|Old GC"
# oczekiwane: Duration:
# oczekiwane: pl.danaco.Magazyn.przelicz(long)
# oczekiwane: Young GC:
```

Zdarzenia do dalszej obróbki: JSON z ograniczoną głębokością stosu (bez `--events` i
`--stack-depth` wynik ma setki MB). Tu: metoda najczęściej na szczycie stosu w próbkach CPU:

```bash przepis
bash "$SKILL_DIR/scripts/nagranie-testowe.sh" praca 3
jfr print --json --events jdk.ExecutionSample --stack-depth 1 nagranie.jfr > probki.json
jq -r '[.recording.events[].values.stackTrace.frames[0].method.name] | group_by(.) | max_by(length)
  | "najczęściej na szczycie: \(.[0])"' probki.json
# oczekiwane: najczęściej na szczycie: przelicz
```

Przed przekazaniem nagrania komukolwiek usuń zmienne środowiskowe i właściwości systemowe —
JFR zapisuje je w całości (tokeny, hasła z `-D`):

```bash przepis
bash "$SKILL_DIR/scripts/nagranie-testowe.sh" praca 2
jfr print --events jdk.InitialEnvironmentVariable nagranie.jfr | grep -c 'key =' | sed 's/^/zmiennych przed: /'
jfr scrub --exclude-events InitialEnvironmentVariable,InitialSystemProperty nagranie.jfr czyste.jfr
jfr print --events jdk.InitialEnvironmentVariable czyste.jfr | grep -c 'key =' | sed 's/^/zmiennych po: /' || true
# oczekiwane: Scrubbed recording file written to
# oczekiwane: zmiennych po: 0
```

Nieznany widok i brak pliku kończą się kodem 1 — w skrypcie sprawdzaj kod:

```bash przepis
bash "$SKILL_DIR/scripts/nagranie-testowe.sh" praca 2
jfr view nie-ma-takiego nagranie.jfr || echo "kod=$?"
# oczekiwane: Could not find a view or an event type named nie-ma-takiego
# oczekiwane: kod=1
```

## Pułapki

- **Nagranie zawiera zmienne środowiskowe, właściwości systemowe i listę procesów serwera**
  (`jdk.SystemProcess`). Przed wysłaniem poza serwer zawsze `jfr scrub`.
- **Liczby w widokach** mają przecinek dziesiętny w polskim locale (`7,14 ms`, `100,00%`); do
  przetwarzania używaj `jfr print --json`.
- `jfr print` bez filtra wypisuje wszystko — przy nagraniu z produkcji to setki MB w kontekście.
- Nazwy w `--events` i `--exclude-events` przyjmują krótką postać (`ExecutionSample`) albo pełną
  (`jdk.ExecutionSample`); kilka typów rozdzielaj przecinkiem.
- Nagrania i ich kopie zapisuj w `$TMPDIR` albo katalogu projektu (bezwzględna ścieżka w
  `filename=` — względna liczy się od katalogu roboczego JVM); nie w `~`.
- Krótkie nagranie ma mało próbek (`hot-methods` z 20 próbkami to statystyka, nie pomiar);
  nagrywaj co najmniej 30–60 s pod realnym obciążeniem.

## Kiedy nie jfr

- Nagranie trzeba dopiero zrobić albo zobaczyć widok z działającej JVM — `jcmd JFR.start`,
  `jcmd JFR.view` (paczka `jcmd`).
- Bieżące statystyki GC bez nagrania — `jstat`; zawartość sterty — `jmap`, `jcmd GC.heap_dump`.
- Zawieszenie i zakleszczenie w tej chwili — `jstack`.
- Profil procesów spoza JVM — `perf`, `py-spy`, `samply`.

## Pliki paczki

- `scripts/nagranie-testowe.sh [tryb] [sekundy]` — tworzy `nagranie.jfr` w bieżącym katalogu;
  użyj w przepisach i do nauki widoków bez dotykania usług.
- `scripts/jvm-testowa.sh` — uruchamia aplikację testową w tle z dodatkowymi opcjami JVM (wołany
  przez `nagranie-testowe.sh`; przydatny też z `jcmd JFR.start`).
- `assets/Magazyn.java` — źródło aplikacji testowej; `przelicz` to gorąca pętla widoczna w profilu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jfr` · danaco-id-0746 · plik `SKILL.md`
