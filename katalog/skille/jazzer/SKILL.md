---
name: jazzer
description: "Fuzzing kodu JVM (Java, Kotlin, Scala) sterowany pokryciem (Jazzer 0.30.0, silnik zgodny z libFuzzer): instrumentuje bajtkod w locie, mutuje dane wejściowe metody fuzzerTestOneInput (surowe bajty albo FuzzedDataProvider z typami), przechodzi porównania napisów i liczb krok po kroku i zapisuje wejście wywołujące wyjątek razem z gotowym reproducerem Javy; tryb regresji jednego pliku z kodem 77, limity czasu i liczby uruchomień, korpus, słownik. Używaj zawsze, gdy trzeba sprawdzić odporność parsera, importu danych albo deserializacji w Javie lub Kotlinie na zepsute i złośliwe dane, znaleźć nieobsłużony wyjątek w nieoczywistym miejscu albo zamienić znalezisko fuzzera w test regresji — także gdy użytkownik nie wymienia Jazzera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie jazzer; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1028
  program: jazzer
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.30.0"
---

# jazzer — fuzzing kodu JVM z pokryciem

Fuzzing nie sprawdza, czy kod liczy dobrze — szuka danych, przy których kod się wywraca. Jazzer
uruchamia statyczną metodę `fuzzerTestOneInput` klasy celu miliony razy, śledzi pokrycie gałęzi
i porównania (`startsWith`, `==` na liczbach) i zapamiętuje wejścia, które otwierają nowe ścieżki.
Dzięki temu dochodzi do błędów ukrytych za kilkoma warunkami, których losowe mutowanie nie trafi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jazzer` → nakładka ustawiająca JDK 21 (`JAVA_HOME`) → `kod/jazzer/program/jazzer` |
| wersja | Jazzer v0.30.0 |
| jar API | `/danaco-nexus/danaco-programs/kod/jazzer/program/jazzer_standalone.jar` — do `--cp` i do kompilacji celów z `FuzzedDataProvider` |
| kompilacja celów | `javac` z JDK 21 (`kod/java/jdk-21/bin/javac`); klasy z nowszego JDK dają `UnsupportedClassVersionError` |
| kody wyjścia | 0 limit osiągnięty bez awarii; 77 znaleziony wyjątek (także w trybie regresji jednego pliku) |
| zasoby | ok. 0,9 GB pamięci na proces; start JVM 5–15 s na obciążonym serwerze |

## Cel fuzzingu

```java
public class Cel {
    public static void fuzzerTestOneInput(byte[] dane) { … }                 // surowe bajty
    public static void fuzzerTestOneInput(FuzzedDataProvider dane) { … }     // typy: consumeInt, consumeString…
}
```

Wyjątek, który wyleci z metody, to znalezisko. Wyjątki oczekiwane (np. `NumberFormatException` przy
złym formacie) łap w celu — inaczej fuzzer zgłosi je jako błąd i zatrzyma się na pierwszym.

## Opcje (z `jazzer --help`)

| Opcja | Znaczenie |
|---|---|
| `--cp=ŚCIEŻKI` | ścieżka klas: klasy celu i kodu testowanego, `jazzer_standalone.jar` (dwukropki) |
| `--target_class=KLASA` | klasa z `fuzzerTestOneInput` |
| `-max_total_time=S` | limit czasu sesji (styl libFuzzer: **jeden** myślnik) |
| `-runs=N` | limit liczby uruchomień |
| `-artifact_prefix=ŚCIEŻKA/` | gdzie zapisać wejście powodujące awarię |
| `--reproducer_path=KATALOG` | gdzie zapisać `Crash_<skrót>.java` (domyślnie katalog bieżący) |
| `-dict=PLIK` | słownik tokenów formatu (słowa kluczowe, nazwy pól) |
| `KATALOG` (argument) | korpus: najpierw odtwarzany w całości, potem mutowany i rozbudowywany |
| `PLIK` (argument) | tryb regresji: tylko to wejście, kod 77 przy awarii |
| `--autofuzz=Klasa::metoda` | fuzzing istniejącej metody bez pisania celu |

## Przepisy

`scripts/cele-probne.sh KATALOG` zakłada i kompiluje trzy cele: `CelBoom` (płytki błąd),
`CelParser` (dzielenie przez zero ukryte za prefiksem rekordu i warunkiem na liczbie) i
`CelBezpieczny` (bez błędów), oraz korpus z dwoma ziarnami. Wypisuje ścieżkę do `--cp`.

### Awaria z korpusu, artefakt i reproducer

```bash przepis
# limit: 300
CP=$(sh "$SKILL_DIR/scripts/cele-probne.sh" c); mkdir -p korpus awarie
printf 'BOOMxyz1' > korpus/boom
nice -n 10 jazzer --cp="$CP" --target_class=CelBoom -max_total_time=30 -artifact_prefix=awarie/ --reproducer_path=awarie korpus > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'Java Exception|Test unit written' wynik.txt
ls awarie
# oczekiwane: kod=77
# oczekiwane: java.lang.IllegalStateException: sygnatura BOOM w danych wejściowych
# oczekiwane: crash-44c76d7ea3b56fbe21f1a31bc961325ab7db4f9d
# oczekiwane: Crash_44c76d7ea3b56fbe21f1a31bc961325ab7db4f9d.java
```

Jazzer najpierw odtwarza korpus — ziarno z błędem wywraca cel od razu. `Crash_*.java` to gotowy
test do wklejenia w zestaw regresji.

### Głęboki błąd znaleziony przez pokrycie

```bash przepis
# limit: 400
CP=$(sh "$SKILL_DIR/scripts/cele-probne.sh" c); mkdir -p korpus awarie
cp c/korpus/* korpus/
nice -n 10 jazzer --cp="$CP" --target_class=CelParser -max_total_time=180 -artifact_prefix=awarie/ --reproducer_path=awarie korpus > wynik.txt 2>&1 || echo "kod=$?"
grep -o 'java.lang.ArithmeticException: / by zero' wynik.txt | head -1
cat awarie/crash-*
# oczekiwane: kod=77
# oczekiwane: java.lang.ArithmeticException: / by zero
# oczekiwane: KWOTA:1234;
```

Fuzzer musiał trafić prefiks `KWOTA:`, końcowy `;`, liczbę powyżej 1000 i dokładnie 1234 — przeszedł
te warunki krok po kroku dzięki śledzeniu porównań (na obciążonym serwerze 30–40 s).

### Tryb regresji jednego pliku

```bash przepis
# limit: 300
CP=$(sh "$SKILL_DIR/scripts/cele-probne.sh" c)
printf 'BOOM' > zgloszenie.bin
nice -n 10 jazzer --cp="$CP" --target_class=CelBoom zgloszenie.bin > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'Running 1 inputs' wynik.txt
# oczekiwane: jazzer: Running 1 inputs 1 time(s) each.
# oczekiwane: kod=77
```

Trzymaj pliki zgłoszeń w repozytorium testów i uruchamiaj je tak przy każdej zmianie: kod 77 —
błąd nadal jest, 0 — naprawiony (albo test przestał trafiać w tę ścieżkę; sprawdź ręcznie).

### Cel bez błędów kończy się limitem

```bash przepis
# limit: 300
CP=$(sh "$SKILL_DIR/scripts/cele-probne.sh" c)
nice -n 10 jazzer --cp="$CP" --target_class=CelBezpieczny -runs=200000 > wynik.txt 2>&1; echo "kod=$?"
grep -o 'Done 200000 runs' wynik.txt
# oczekiwane: kod=0
# oczekiwane: Done 200000 runs
```

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| sesja nie kończy się | brak `-max_total_time` i `-runs` | zawsze limit w wywołaniu, `timeout` z zewnątrz tylko jako siatka |
| limit „nie działa” | `--max_total_time` z dwoma myślnikami jest ignorowany | flagi libFuzzera z jednym myślnikiem |
| `ClassNotFoundException` celu | klasa poza `--cp` | `--cp=klasy:jazzer_standalone.jar` |
| `UnsupportedClassVersionError` | klasy skompilowane nowszym JDK | `javac` z JDK 21 |
| zatrzymanie na oczekiwanym wyjątku | cel nie łapie wyjątków walidacji | łap w celu wyjątki, które są poprawnym odrzuceniem danych |
| pliki `crash-*` i `Crash_*.java` w katalogu projektu | domyślne ścieżki zapisu | `-artifact_prefix=` i `--reproducer_path=` |
| obciążenie wspólnego serwera | fuzzing zajmuje CPU przez cały limit | `nice -n 10`, jedna sesja naraz, krótkie limity w CI |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/cele-probne.sh](scripts/cele-probne.sh) | gdy potrzebujesz wzoru celu (`byte[]` i `FuzzedDataProvider`) albo chcesz sprawdzić działanie Jazzera |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jazzer` · danaco-id-1028 · plik `SKILL.md`
