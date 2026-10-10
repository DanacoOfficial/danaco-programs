---
name: jstack
description: "Zrzuca stosy wszystkich wątków działającej JVM (thread dump) z ich stanami, monitorami i blokadami oraz sam wykrywa zakleszczenia (jstack z JDK 21.0.12.1 Temurin, przez Attach API, bez restartu procesu). Używaj zawsze, gdy pada „aplikacja Java wisi”, „usługa przestała odpowiadać”, „deadlock”, „zakleszczenie”, „na czym czekają wątki”, „thread dump”, „zrzut wątków”, „wątek zużywa CPU”, także gdy użytkownik nie wymienia jstack."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jstack, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0759
  program: jstack
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1+1"
---

# jstack — zrzut wątków działającej JVM

`jstack <PID>` dołącza się do JVM przez Attach API i wypisuje stos każdego wątku: nazwę, stan
(`RUNNABLE`, `BLOCKED`, `WAITING`, `TIMED_WAITING`), czas CPU, ramki i monitory. Na końcu zrzutu
sam szuka zakleszczeń i wypisuje „Found one Java-level deadlock” z cyklem wątków. Proces działa
dalej — zrzut trwa ułamek sekundy.

PID weź z `jps -l` (po pełnej nazwie klasy). Attach API działa tylko dla JVM tego samego konta.

## Opcje

| Opcja | Co daje |
|---|---|
| (brak) | stosy wszystkich wątków i wykrycie zakleszczeń monitorów |
| `-l` | dodatkowo „Locked ownable synchronizers” — blokady `java.util.concurrent` (`ReentrantLock`) |
| `-e` | dodatkowo `allocated=` i `defined_classes=` dla każdego wątku |

Więcej opcji nie ma: `-F` (wymuszenie) i `-m` (ramki natywne) usunięto z JDK — do zrzutu z pliku
core służy `jhsdb jstack --core`.

## Przepisy

Przepisy uruchamiają aplikację testową `pl.danaco.Magazyn` (`assets/Magazyn.java`) przez
`scripts/jvm-testowa.sh` i kończą ją przez `trap … EXIT`.

Zakleszczenie dwóch wątków: `jstack` nazywa oba wątki, monitor i wiersz kodu, w którym stoją.
Tak potwierdzasz, że „wisząca” usługa naprawdę się zakleszczyła, a nie czeka na bazę:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" zakleszczenie 60)
trap 'kill $P 2>/dev/null || true' EXIT
sleep 1
jstack -l "$P" | grep -A16 'Found one Java-level deadlock'
# oczekiwane: Found one Java-level deadlock
# oczekiwane: which is held by "magazynier"
# oczekiwane: at pl.danaco.Magazyn.zablokuj(Magazyn.java
```

Stan jednego wątku po nazwie. Pierwsza linia wątku ma `cpu=` (czas procesora) i `elapsed=`;
następna — `java.lang.Thread.State`:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
jstack "$P" | grep -A2 '^"pracownik-1"'
jstack "$P" | head -2
# oczekiwane: "pracownik-1"
# oczekiwane: java.lang.Thread.State:
# oczekiwane: Full thread dump OpenJDK 64-Bit Server VM (21.0.12.1
```

Seria zrzutów co kilka sekund — jedyny pewny sposób odróżnienia zawieszenia (te same wątki w tym
samym miejscu) od wolnej pracy (stosy się zmieniają). Pliki zapisuj w katalogu roboczym, nie w `~`:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" zakleszczenie 60)
trap 'kill $P 2>/dev/null || true' EXIT
for i in 1 2 3; do jstack "$P" > "watki-$i.txt"; sleep 1; done
for i in 1 2 3; do grep -c 'waiting for monitor entry' "watki-$i.txt"; done | sort -u | sed 's/^/zablokowanych w każdym zrzucie: /'
# oczekiwane: zablokowanych w każdym zrzucie: 2
```

Błędy dołączenia kończą się kodem 1 — w skrypcie sprawdzaj kod, nie tylko wyjście:

```bash przepis
jstack 999999 || echo "kod=$?"
# oczekiwane: non existent JVM pid
# oczekiwane: kod=1
```

## Jak czytać zrzut

- Wiele wątków `BLOCKED` na tym samym `<0x…>` — rywalizacja o jeden zamek; szukaj wątku, który go
  trzyma (`- locked <0x…>`).
- `WAITING (parking)` w puli wątków (`pool-…`, `http-nio-…`) to zwykle bezczynność, nie problem.
- Wątek `RUNNABLE` z rosnącym `cpu=` w kolejnych zrzutach to pętla obliczeniowa — porównaj z
  `top -H -p <PID>`; `nid=` to systemowy identyfikator wątku (dziesiętnie).
- Nadawaj wątkom nazwy w kodzie (`new Thread(…, "kasjer")`) — anonimowe `Thread-7` są nieczytelne.

## Pułapki

- **Tylko JVM własnego konta.** Proces innego konta: zrzut wykonuje właściciel procesu.
- **`-XX:+DisableAttachMechanism`** w opcjach usługi blokuje jstack („The VM does not support the
  attach mechanism”, kod 1) — wtedy `kill -QUIT <PID>` wypisze zrzut na standardowe wyjście
  procesu (do jego logu albo `journalctl`).
- **Jeden zrzut nie rozstrzyga** zawieszenia; zrób trzy w odstępie kilku sekund.
- Liczby w nagłówku wątku (`cpu=0,80ms`) mają przecinek dziesiętny w polskim locale.
- Zakleszczenie na `ReentrantLock` widać w pełni dopiero z `-l`.

## Kiedy nie jstack

- Wiele poleceń diagnostycznych naraz (wątki, sterta, flagi, JFR) — `jcmd <PID> Thread.print`
  daje ten sam zrzut; `jcmd` zapisze też zrzut w JSON (`Thread.dump_to_file -format=json`).
- Pamięć i wycieki — `jmap -histo` albo `jcmd GC.class_histogram`; GC na żywo — `jstat`.
- Gdzie aplikacja spędza czas przez dłuższy okres — nagranie JFR (`jcmd JFR.start`, potem `jfr`).
- Proces już nie żyje, jest tylko plik core — `jhsdb jstack --core`.

## Pliki paczki

- `scripts/jvm-testowa.sh` — kompiluje i uruchamia w tle aplikację testową (`praca`, `wyciek`,
  `zakleszczenie`), wypisuje PID; użyj w przepisach i do ćwiczeń bez dotykania usług.
- `assets/Magazyn.java` — źródło aplikacji testowej z nazwanymi wątkami `kasjer` i `magazynier`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jstack` · danaco-id-0759 · plik `SKILL.md`
