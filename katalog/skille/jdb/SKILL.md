---
name: jdb
description: "Tekstowy debuger Javy z JDK 21.0.12.1 (Temurin): uruchamia klasę pod debugerem albo dołącza się do działającej JVM przez JDWP, ustawia pułapki w wierszu i metodzie, przechwytuje wyjątki, pokazuje stos, argumenty i zmienne lokalne, krokuje i wylicza wyrażenia. Sesję prowadzi nieinteraktywnie skrypt paczki z plikiem poleceń. Używaj, gdy pada „zdebuguj program Java”, „jaka wartość zmiennej w tej metodzie”, „gdzie leci wyjątek”, „podłącz debuger do działającej usługi”, „breakpoint bez IDE”, także gdy użytkownik nie wymienia jdb."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jdb, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0742
  program: jdb
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1+1"
---

# jdb — debuger Javy bez IDE

`jdb` jest interaktywny: czyta polecenia z klawiatury i odpowiada, gdy maszyna wirtualna dojdzie
do pułapki. Polecenia podane zwykłą rurą (`printf … | jdb`) docierają, zanim VM wystartuje, i giną
(„Nothing suspended”, „No thread specified”). Dlatego sesję prowadź skryptem
`scripts/sesja-jdb.sh`: wysyła kolejne wiersze pliku poleceń, a wiersz `czekaj: TEKST` wstrzymuje
wysyłanie, aż `TEKST` pojawi się w wyjściu debugera.

## Sposoby uruchomienia

| Sytuacja | Wywołanie |
|---|---|
| program uruchamiany przez debuger (start po `run`) | `jdb -classpath klasy -sourcepath src Klasa argumenty` |
| program startuje od razu (`-launch`), zatrzyma go dopiero pułapka albo wyjątek | `jdb -launch -classpath klasy Klasa` |
| działająca JVM z agentem JDWP | `jdb -attach 127.0.0.1:5005` |

Agent JDWP w usłudze: `java -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=127.0.0.1:5005 …`
(`suspend=y` czeka z `main` na debuger). Opcje dla JVM debugera: `-J-Xmx128m`; dla uruchamianego
programu: `-R-Xmx64m`.

Zmienne lokalne widać tylko w klasach skompilowanych z `javac -g` — bez tego `locals` odpowiada
„Local variable information not available”.

## Polecenia w sesji

| Polecenie | Co robi |
|---|---|
| `stop at Klasa:wiersz`, `stop in Klasa.metoda` | pułapka (odroczona, jeśli klasa jeszcze nie załadowana) |
| `catch java.lang.ArithmeticException` | zatrzymanie przy wyjątku |
| `run`, `cont` | start programu, wznowienie |
| `where`, `locals`, `print wyrażenie`, `dump obiekt` | stos, zmienne, wartość wyrażenia |
| `step`, `next`, `step up` | krok do wnętrza, krok nad, wyjście z metody |
| `threads`, `thread <id>` | wątki i przełączenie |
| `clear Klasa:wiersz` | usunięcie pułapki |
| `quit` | koniec; przy `-attach` odłącza się, a JVM działa dalej |

## Przepisy

Pułapka w wierszu pętli: stos, argumenty i zmienne lokalne, wyliczenie wyrażenia, dokończenie
programu (`assets/Licz.java`, wiersz 11 to `wynik += i`):

```bash przepis
javac -g -d klasy "$SKILL_DIR/assets/Licz.java"
cat > polecenia.txt <<'EOF'
stop at Licz:11
run
czekaj: Breakpoint hit
where
locals
print wynik * 2
clear Licz:11
cont
czekaj: The application exited
EOF
bash "$SKILL_DIR/scripts/sesja-jdb.sh" polecenia.txt -- -J-Xmx128m -R-Xmx64m -classpath klasy Licz
# oczekiwane: Breakpoint hit: "thread=main", Licz.suma(), line=11
# oczekiwane: n = 4
# oczekiwane: wynik = 0
# oczekiwane: suma=10
```

Skąd leci wyjątek i jakie były wartości w chwili błędu — `catch` zatrzymuje program w miejscu
dzielenia przez zero (`assets/Dziel.java`):

```bash przepis
javac -g -d klasy "$SKILL_DIR/assets/Dziel.java"
cat > polecenia.txt <<'EOF'
czekaj: VM Started
catch java.lang.ArithmeticException
czekaj: Set all java.lang.ArithmeticException
cont
czekaj: Exception occurred
where
locals
cont
czekaj: The application exited
EOF
bash "$SKILL_DIR/scripts/sesja-jdb.sh" polecenia.txt -- -J-Xmx128m -classpath klasy -launch Dziel
# oczekiwane: Exception occurred: java.lang.ArithmeticException
# oczekiwane: Dziel.srednia (Dziel.java:13)
# oczekiwane: s = 0
```

Dołączenie do działającej JVM z agentem JDWP: lista wątków, pułapka w metodzie wątku roboczego,
odłączenie — proces działa dalej:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60 -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=127.0.0.1:17392)
trap 'kill $P 2>/dev/null || true' EXIT
cat > polecenia.txt <<'EOF'
czekaj: Initializing jdb
threads
czekaj: pracownik-1
stop in pl.danaco.Magazyn.spij
czekaj: Breakpoint hit
where
clear pl.danaco.Magazyn.spij
EOF
bash "$SKILL_DIR/scripts/sesja-jdb.sh" polecenia.txt -- -J-Xmx128m -attach 127.0.0.1:17392
sleep 1; kill -0 "$P" && echo "aplikacja działa po odłączeniu"
# oczekiwane: Breakpoint hit: "thread=pracownik-1", pl.danaco.Magazyn.spij()
# oczekiwane: pl.danaco.Magazyn.praca (Magazyn.java
# oczekiwane: aplikacja działa po odłączeniu
```

## Pułapki

- **Port JDWP to pełna kontrola nad JVM** (wykonanie dowolnego kodu). Zawsze
  `address=127.0.0.1:port`, nigdy `*:port` ani sam numer na serwerze z publicznym adresem.
- **Pułapka zatrzymuje wątek usługi** — w produkcji klienci czekają. Ustaw ją, zbierz dane,
  usuń (`clear`) i wznów (`cont`) albo odłącz się (`quit`).
- **Rura zamiast skryptu** gubi polecenia; używaj `scripts/sesja-jdb.sh` z wierszami `czekaj:`.
- Numery wierszy w stosie dla dużych liczb mają w polskim locale spację nierozdzielającą
  (`Thread.java:1 596`) — nie parsuj ich jako liczb.
- Klasy bez `-g` — brak zmiennych lokalnych; biblioteki z Maven Central zwykle mają tylko numery
  wierszy.

## Kiedy nie jdb

- Zawieszenie albo zakleszczenie bez zatrzymywania programu — `jstack`, `jcmd Thread.print`.
- Gdzie program traci czas — nagranie JFR i `jfr view hot-methods`.
- Pamięć — `jmap`, `jcmd GC.class_histogram`.
- Sprawdzenie wyrażenia albo API bez programu — `jshell`.
- Debugowanie Kotlina, Go, C — odpowiednio IDE z JDWP, `dlv`, `gdb`.

## Pliki paczki

- `scripts/sesja-jdb.sh PLIK_POLECEN [-- ARGUMENTY_JDB]` — nieinteraktywna sesja z wierszami
  `czekaj: TEKST` (limit oczekiwania `SESJA_JDB_LIMIT`, domyślnie 60 s); używaj zawsze zamiast rury.
- `assets/Licz.java` — pętla do ćwiczenia pułapek i zmiennych lokalnych.
- `assets/Dziel.java` — dzielenie przez zero do ćwiczenia `catch`.
- `scripts/jvm-testowa.sh`, `assets/Magazyn.java` — aplikacja testowa w tle (z dodatkowymi opcjami
  JVM, np. agentem JDWP) do ćwiczenia `-attach`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jdb` · danaco-id-0742 · plik `SKILL.md`
