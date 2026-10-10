---
name: jstat
description: "Próbkuje statystyki działającej JVM w zadanym odstępie: zajętość generacji sterty i metaspace, liczbę i czas odśmiecania (GC), przyczynę ostatniego GC, ładowanie klas i kompilację JIT (jstat z JDK 21.0.12.1 Temurin, dane perfdata, bez dołączania do procesu). Używaj zawsze, gdy pada „czy GC nadąża”, „aplikacja Java zwalnia”, „pauzy GC”, „pamięć JVM rośnie”, „zbliża się OutOfMemoryError”, „ile razy działał Full GC”, także gdy użytkownik nie wymienia jstat."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jstat, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0760
  program: jstat
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1+1"
---

# jstat — statystyki GC i sterty na żywo

`jstat` czyta liczniki z pliku `/tmp/hsperfdata_<konto>/<PID>` (te same, z których korzysta `jps`),
więc nie zatrzymuje aplikacji i można go zostawić na minuty. Składnia:
`jstat -<widok> [-t] [-h<n>] <PID> [odstęp [liczba_próbek]]`. Odstęp bez jednostki to milisekundy
(`500`), z jednostką — `1s`.

## Widoki

| Widok | Kolumny | Do czego |
|---|---|---|
| `-gcutil` | `S0 S1 E O M CCS` w %, `YGC YGCT FGC FGCT CGC CGCT GCT` | codzienny przegląd: zapełnienie generacji i czas GC |
| `-gccause` | jak `-gcutil` + `LGCC` (ostatnia przyczyna) i `GCC` (bieżąca) | dlaczego GC się uruchomił (`Allocation Failure`, `System.gc()`, `Diagnostic Command`) |
| `-gc` | pojemności i zajętość w KB | liczby bezwzględne zamiast procentów |
| `-class` | załadowane i wyładowane klasy | wyciek klas, metaspace |
| `-compiler` | metody skompilowane przez JIT | rozgrzewanie aplikacji |

Pełna lista: `jstat -options`. `-t` dodaje kolumnę `Timestamp` (sekundy od startu JVM), `-h<n>`
powtarza nagłówek co n wierszy.

Litery: `E` Eden, `O` stara generacja, `M` metaspace, `YGC/YGCT` młode GC (liczba/sekundy),
`FGC/FGCT` pełne GC, `CGC/CGCT` współbieżne fazy G1, `GCT` łączny czas GC. Myślnik zamiast
liczby oznacza obszar nieużywany przez bieżący GC (np. `S0`/`S1` przy G1).

## Przepisy

Przepisy uruchamiają aplikację testową `pl.danaco.Magazyn` (`assets/Magazyn.java`) przez
`scripts/jvm-testowa.sh` i kończą ją przez `trap … EXIT`.

Seria próbek z czasem od startu. Zawsze podawaj liczbę próbek — bez niej `jstat` działa bez końca:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" wyciek 60)
trap 'kill $P 2>/dev/null || true' EXIT
LC_ALL=C jstat -gcutil -t "$P" 500 3
# oczekiwane: Timestamp
# oczekiwane: YGCT
```

Przyczyna ostatniego GC. Tu pełne GC wymusza `jcmd GC.run`, więc `LGCC` to „Diagnostic Command”;
w usłudze zobaczysz zwykle `Allocation Failure` albo `G1 Evacuation Pause`:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60 -XX:+UseSerialGC)
trap 'kill $P 2>/dev/null || true' EXIT
jcmd "$P" GC.run >/dev/null
LC_ALL=C jstat -gccause "$P"
LC_ALL=C jstat -gcutil "$P" | awk 'NR == 2 {print "pełnych GC: " $9}'
# oczekiwane: Diagnostic Command
# oczekiwane: pełnych GC: 1
```

Liczby do skryptu: w polskim locale `jstat` pisze przecinek dziesiętny (`17,39`). Przed `awk`
ustaw `LC_ALL=C`, inaczej porównania liczbowe dają bzdury:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
pl=$(LC_ALL=pl_PL.UTF-8 jstat -class "$P" | awk 'NR == 2 {print $2}')
c=$(LC_ALL=C jstat -class "$P" | awk 'NR == 2 {print $2}')
case "$pl" in *,*) echo "pl_PL: przecinek ($pl)" ;; esac
case "$c" in *.*) echo "C: kropka ($c)" ;; esac
# oczekiwane: pl_PL: przecinek
# oczekiwane: C: kropka
```

JVM uruchomiona z `-XX:-UsePerfData` nie ma liczników — `jstat` kończy się wyjątkiem
`MonitorException: Could not attach` i kodem 1:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60 -XX:-UsePerfData)
trap 'kill $P 2>/dev/null || true' EXIT
jstat -gcutil "$P" 2>&1 | head -1 || true
# oczekiwane: Could not attach
```

## Jak czytać wynik

- **Zdrowo:** `E` rośnie i spada przy każdym `YGC`, `O` stabilne, `GCT` przyrasta o ułamki
  sekundy na minutę.
- **Wyciek albo za mała sterta:** `O` po każdym pełnym GC wraca coraz wyżej, `FGC` szybko rośnie,
  `GCT` zajmuje znaczną część czasu z `Timestamp`. Wtedy `jmap -histo:live` wskaże klasę.
- **Metaspace:** `M` blisko 100% przy rosnącej liczbie klas w `-class` — wyciek class loaderów
  (przeładowania aplikacji, generowane proxy).

## Pułapki

- Bez liczby próbek po odstępie `jstat` nie kończy się — w skryptach zawsze `1s 10`.
- Przecinek dziesiętny w polskim locale; do parsowania `LC_ALL=C`.
- Tylko JVM własnego konta i z włączonym perfdata (domyślnie włączone).
- Plik perfdata jest zawsze w `/tmp/hsperfdata_<konto>`, niezależnie od `TMPDIR`.

## Kiedy nie jstat

- Lista JVM i PID — `jps`; przyczyny pojedynczych pauz z czasem trwania — nagranie JFR
  (`jcmd JFR.start`) i `jfr view gc-pauses`.
- Co zajmuje stertę — `jmap -histo`; flagi GC i `-Xmx` — `jinfo -flags` albo `jcmd VM.flags`.
- Stała obserwacja wielu usług z wykresami — system monitoringu (eksporter JMX), nie pętla jstat.

## Pliki paczki

- `scripts/jvm-testowa.sh` — kompiluje i uruchamia w tle aplikację testową (`praca`, `wyciek`,
  `zakleszczenie`) z dodatkowymi opcjami JVM, wypisuje PID; użyj w przepisach i do ćwiczeń.
- `assets/Magazyn.java` — źródło aplikacji testowej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jstat` · danaco-id-0760 · plik `SKILL.md`
