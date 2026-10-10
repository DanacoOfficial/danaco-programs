---
name: jconsole
description: "Graficzna konsola JMX z JDK 21.0.12.1 (Temurin): wykresy pamięci, wątków, klas i CPU działającej JVM, wykrywanie zakleszczeń przyciskiem, podsumowanie VM i operacje MBean; na serwerze bez ekranu działa na wirtualnym ekranie Xvfb, a wynik to zrzut okna PNG. Używaj, gdy trzeba pokazać człowiekowi wykresy JVM jako obraz, gdy pada „zrzut ekranu jconsole”, „wykres pamięci aplikacji Java”, „połącz się przez JMX”, „pokaż wątki w oknie”, „MBeany”; do samych liczb wybieraj jcmd i jstat."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jconsole, nakładka z xvfb-run; JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); wymaga Xvfb, xdotool i ImageMagick; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0741
  program: jconsole
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1+1"
---

# jconsole — okno JMX na wirtualnym ekranie

`jconsole` to program okienkowy (Swing). Nakładka `/danaco-nexus/danaco-programs/bin/jconsole`
bez zmiennej `DISPLAY` sama uruchamia go pod `xvfb-run -a`, a z ekranem — wprost. Na serwerze
nikt nie patrzy na okno, więc praktyczny wynik to **zrzut PNG** z wykresami, który można pokazać
człowiekowi albo dołączyć do raportu. Liczby do analizy bierz z `jcmd` i `jstat` — są dokładniejsze
i nie wymagają ekranu.

Okno ma tytuł „Java Monitoring & Management Console” i klasę `sun-tools-jconsole-JConsole`.
Zakładki: Overview, Memory, Threads (z przyciskiem Detect Deadlock), Classes, VM Summary, MBeans.

## Zrzut okna skryptem

`scripts/zrzut-okna.sh CEL PLIK.png [zakładka]` robi wszystko za jednym razem: własny ekran Xvfb
1280×1024, start jconsole (`-J-Xmx256m`, odświeżanie co 1 s), kliknięcie „Insecure connection”
w pytaniu o połączenie bez SSL (pojawia się przy każdym połączeniu lokalnym), wybór zakładki,
zrzut ekranu i zamknięcie okna. `CEL` to PID albo `host:port` JMX. Zakładki: `przeglad`
(domyślna), `pamiec`, `watki`, `klasy`, `podsumowanie`, `mbeany`, `zakleszczenia` (wątki
z naciśniętym Detect Deadlock). Skrypt kończy się kodem 1 i komunikatem „połączenie: brak”, gdy
ikona połączenia w rogu okna nie jest zielona.

Skrypt klika w stałe współrzędne okna 900×750 — po zmianie rozmiaru ekranu albo wersji JDK
sprawdź zrzut wzrokiem (narzędzie Read na pliku PNG).

## Przepisy

Przepisy uruchamiają aplikację testową `pl.danaco.Magazyn` (`assets/Magazyn.java`) przez
`scripts/jvm-testowa.sh` i kończą ją przez `trap … EXIT`. Każdy trwa około 20 s.

Wykres wątków lokalnej JVM po PID:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 90)
trap 'kill $P 2>/dev/null || true' EXIT
bash "$SKILL_DIR/scripts/zrzut-okna.sh" "$P" "$PWD/watki.png" watki
magick identify -format '%wx%h\n' watki.png
# limit: 120
# oczekiwane: okno: Java Monitoring & Management Console
# oczekiwane: połączenie: nawiązane
# oczekiwane: 1280x1024
```

Zakleszczenie pokazane w oknie: zakładka Threads, przycisk Detect Deadlock, nowa karta
Deadlock z wątkami `kasjer` i `magazynier` (obraz dla człowieka; tekstowo to samo daje `jstack`):

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" zakleszczenie 90)
trap 'kill $P 2>/dev/null || true' EXIT
bash "$SKILL_DIR/scripts/zrzut-okna.sh" "$P" "$PWD/zakleszczenie.png" zakleszczenia
test -s zakleszczenie.png && echo "zrzut zapisany"
# limit: 120
# oczekiwane: połączenie: nawiązane
# oczekiwane: zrzut zapisany
```

Połączenie przez port JMX (tak łączysz się z usługą uruchomioną w kontenerze albo pod innym
kontem). Port RMI musi być ten sam co port JMX, a `java.rmi.server.hostname` wskazany jawnie —
bez tego okno zgłasza „Connection Failed”:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 90 \
  -Dcom.sun.management.jmxremote.port=17391 -Dcom.sun.management.jmxremote.rmi.port=17391 \
  -Djava.rmi.server.hostname=127.0.0.1 -Dcom.sun.management.jmxremote.local.only=true \
  -Dcom.sun.management.jmxremote.authenticate=false -Dcom.sun.management.jmxremote.ssl=false)
trap 'kill $P 2>/dev/null || true' EXIT
bash "$SKILL_DIR/scripts/zrzut-okna.sh" 127.0.0.1:17391 "$PWD/pamiec.png" pamiec
# limit: 120
# oczekiwane: połączenie: nawiązane
```

Sama nakładka bez ekranu: okno pojawia się na wirtualnym ekranie (sprawdzenie, czy program
w ogóle startuje):

```bash przepis
timeout -k 2 40 xvfb-run -a sh -c '/danaco-nexus/danaco-programs/kod/java/jdk-21/bin/jconsole -J-Xmx128m >/dev/null 2>&1 & p=$!
for i in $(seq 60); do xdotool search --class sun-tools-jconsole-JConsole >/dev/null 2>&1 && { echo "okno jest"; break; }; sleep 0.5; done
kill $p'
# limit: 60
# oczekiwane: okno jest
```

## Pułapki

- **`jconsole -version` i `jconsole -help` nie kończą się** (zawieszają się bez wyjścia, także
  pod Xvfb). Wersję sprawdza `jconsole -J-version` albo `java -version`.
- **Okno trzeba zamknąć** — sam się nie kończy. Uruchamiaj w tle i kończ `kill`; skrypt paczki
  robi to w `trap`.
- **Port JMX bez uwierzytelnienia** słucha na wszystkich interfejsach (`*:17391` w `ss -ltn`);
  `local.only=true` odrzuca klientów spoza maszyny, a w usługach produkcyjnych włącz
  `authenticate=true` i plik haseł. Nigdy nie wystawiaj takiego portu na zewnątrz.
- Tylko JVM własnego konta po PID (Attach API); inne konta — przez port JMX.
- Zrzuty PNG zapisuj w katalogu roboczym albo `$TMPDIR`, nie w `~`.

## Kiedy nie jconsole

- Liczby do analizy i raportu — `jstat` (GC), `jcmd` (wątki, sterta, flagi, JFR), `jinfo`.
- Zakleszczenie tekstowo — `jstack`; lista JVM — `jps`.
- Profil w czasie z historią — nagranie JFR i `jfr`.

## Pliki paczki

- `scripts/zrzut-okna.sh CEL PLIK.png [zakładka]` — zrzut wybranej zakładki okna jconsole
  połączonego z PID albo portem JMX; użyj zawsze, gdy potrzebny jest obraz.
- `scripts/jvm-testowa.sh` — uruchamia w tle aplikację testową z dodatkowymi opcjami JVM i wypisuje
  PID; użyj w przepisach i do ćwiczeń.
- `assets/Magazyn.java` — źródło aplikacji testowej (tryby `praca`, `wyciek`, `zakleszczenie`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jconsole` · danaco-id-0741 · plik `SKILL.md`
