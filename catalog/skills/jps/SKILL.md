---
name: jps
description: "Wypisuje działające maszyny wirtualne Javy bieżącego konta z PID, klasą główną albo plikiem JAR, argumentami main i opcjami JVM (jps z JDK 21.0.12.1 Temurin). Używaj zawsze jako pierwszego kroku diagnostyki Javy, gdy pada „jaki PID ma aplikacja Java”, „jakie procesy Java działają”, „z jakimi opcjami (-Xmx, -D) wystartowała JVM”, „znajdź proces Spring Boot/Gradle/Maven”, przed jcmd, jstack, jmap, jstat i jinfo, także gdy użytkownik nie wymienia jps."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jps, JDK 21 w /danaco-nexus/danaco-programs/code/java/jdk-21); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0754
  program: jps
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1+1"
---

# jps — lista działających JVM

`jps` czyta katalog danych wydajnościowych `/tmp/hsperfdata_<konto>` (zakłada go każda JVM
z domyślnym `-XX:+UsePerfData`) i wypisuje JVM **tego samego konta**. Nie dołącza się do procesu,
więc nie zatrzymuje go i działa w ułamku sekundy. Wynik to PID do dalszej diagnostyki.

Katalog `/tmp/hsperfdata_<konto>` jest zawsze w `/tmp`, niezależnie od `TMPDIR`
(`/danaco-nexus/danaco-cache/accounts/<konto>/tmp`) — HotSpot ma tę ścieżkę wpisaną na stałe.

## Opcje

| Opcja | Co dodaje |
|---|---|
| (brak) | PID i krótka nazwa klasy głównej |
| `-l` | pełna nazwa klasy (`pl.danaco.Magazyn`) albo ścieżka JAR |
| `-m` | argumenty przekazane do `main` |
| `-v` | opcje JVM z wiersza poleceń (`-Xmx`, `-D…`) |
| `-V` | opcje z pliku flag (`-XX:Flags=`) |
| `-q` | sam PID |

Najczęściej: `jps -lmv` — wszystko w jednym wierszu na proces.

## Przepisy

Przepisy uruchamiają małą aplikację `pl.danaco.Magazyn` (`assets/Magazyn.java`) w tle przez
`scripts/jvm-testowa.sh` i kończą ją przez `trap … EXIT`, żeby nie zostawiać procesów.

Pełny opis procesu: klasa, argumenty `main` i opcje JVM — tak sprawdzisz, z jakim `-Xmx`
i właściwościami wystartowała usługa, bez czytania jednostki systemd:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60 -Ddanaco.rola=magazyn)
trap 'kill $P 2>/dev/null || true' EXIT
jps -lmv | grep "^$P "
# oczekiwane: pl.danaco.Magazyn praca 60 -Xmx64m -Ddanaco.rola=magazyn
```

PID po pełnej nazwie klasy, nie po pozycji na liście. Na serwerze działa wiele JVM konta
(Gradle, Maven, serwery języka), więc „pierwszy wiersz” to zwykle zły proces:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
znaleziony=$(jps -l | awk '$2 == "pl.danaco.Magazyn" {print $1}')
[ "$znaleziony" = "$P" ] && echo "PID z jps zgodny: $znaleziony"
jps -q | grep -qx "$P" && echo "jps -q zwraca sam PID"
# oczekiwane: PID z jps zgodny
# oczekiwane: jps -q zwraca sam PID
```

JVM uruchomiona z `-XX:-UsePerfData` nie zakłada pliku w `/tmp/hsperfdata_<konto>`, więc `jps`
(i `jcmd -l`) jej nie widzą, choć proces działa i przyjmuje polecenia `jcmd <PID>`:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60 -XX:-UsePerfData)
trap 'kill $P 2>/dev/null || true' EXIT
echo "wierszy jps dla PID: $(jps -l | grep -c "^$P " || true)"
jcmd "$P" VM.uptime >/dev/null && echo "proces działa, jcmd po PID odpowiada"
# oczekiwane: wierszy jps dla PID: 0
# oczekiwane: proces działa, jcmd po PID odpowiada
```

## Pułapki

- **Tylko własne konto.** JVM innych kont (np. `danaco-nexus`) i usług nie pojawią się; do nich
  `ps -eo pid,user,args | grep java`, a diagnostykę wykonuj jako właściciel procesu.
- **Program z pliku źródłowego** (`java Plik.java`) jest widoczny jako
  `jdk.compiler/com.sun.tools.javac.launcher.Main Plik.java` — szukaj po argumencie (`-m`).
- **Kontenery Docker** mają własne `/tmp` i przestrzeń PID — `jps` z hosta ich nie widzi;
  użyj `docker exec <kontener> jps`.
- Zdalny `jps <host>` wymaga `jstatd` na drugiej maszynie (RMI bez uwierzytelniania) — na
  serwerach Danaco nie wystawiaj go poza `127.0.0.1`.

## Kiedy nie jps

- Polecenia diagnostyczne do znanego PID (wątki, sterta, flagi, JFR) — `jcmd`; `jcmd -l` daje
  tę samą listę co `jps -lm`.
- Ciągłe statystyki GC — `jstat`; flagi JVM z wartościami domyślnymi — `jinfo -flags`.
- Procesy innych kont i zużycie CPU/RAM przez JVM — `ps`, `top`, `htop`.

## Pliki paczki

- `scripts/jvm-testowa.sh` — kompiluje i uruchamia w tle aplikację testową, wypisuje PID; użyj
  w przepisach i do ćwiczenia diagnostyki bez dotykania usług.
- `assets/Magazyn.java` — źródło aplikacji testowej (tryby `praca`, `wyciek`, `zakleszczenie`,
  samoczynne zakończenie po zadanej liczbie sekund).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jps` · danaco-id-0754 · plik `SKILL.md`
