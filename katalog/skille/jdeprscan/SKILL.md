---
name: jdeprscan
description: "Skanuje skompilowane klasy, katalogi i pliki JAR (JDK 21, Temurin 21.0.12.1) w poszukiwaniu użyć przestarzałego API Java SE, w tym przeznaczonego do usunięcia (--for-removal), względem listy wybranej wersji Javy (--release 8–21); wypisuje też całą listę przestarzałych API JDK. Używaj zawsze, gdy pada „czy ta biblioteka zadziała na nowszej Javie”, „migracja z Javy 8 albo 11 na 17 lub 21”, „przestarzałe API”, „deprecated for removal”, „audyt JAR-ów przed aktualizacją JDK”, także dla bibliotek bez źródeł i kodu Kotlina skompilowanego do bajtkodu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jdeprscan, JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0743
  program: jdeprscan
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jdeprscan — przestarzałe API Javy w bajtkodzie

jdeprscan czyta pliki `.class` (także w JAR-ach cudzych bibliotek, bez źródeł) i zgłasza wywołania API JDK
oznaczonego `@Deprecated`. Zgłoszenie z `forRemoval=true` oznacza API, które zniknie w nowszej Javie — kod
przestanie się uruchamiać (`NoSuchMethodError`); to blokada migracji. Zwykłe „deprecated” to ostrzeżenie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jdeprscan` → `kod/java/jdk-21/bin/jdeprscan` (Temurin 21.0.12.1+1) |
| listy wersji | `--release 8` do `21`; `--for-removal` nie działa z 6, 7 i 8 |
| kod wyjścia | 0 także przy zgłoszeniach — kontrolę w skrypcie buduj na liczbie wierszy |

## Przepisy

### Audyt JAR-a i kontrola na API do usunięcia

```bash przepis
printf 'public class Stare { public static void main(String[] a) { Integer i = new Integer(5); System.runFinalization(); System.out.println(i); } }\n' > Stare.java
javac -d k Stare.java 2> /dev/null
jar --create --file stare.jar -C k .
jdeprscan --for-removal stare.jar 2> /dev/null
n=$(jdeprscan --for-removal stare.jar 2> /dev/null | grep -c 'forRemoval=true' || true)
[ "$n" -eq 0 ] || echo "blokada migracji: $n użyć API do usunięcia"
# oczekiwane: class Stare uses deprecated method java/lang/Integer::<init>(I)V (forRemoval=true)
# oczekiwane: class Stare uses deprecated method java/lang/System::runFinalization()V (forRemoval=true)
# oczekiwane: blokada migracji: 2 użyć API do usunięcia
```

### Wersja odniesienia i zależności spoza skanu

```bash przepis
mkdir -p lib/pl/l
printf 'package pl.l; public class Baza { }\n' > lib/pl/l/Baza.java
javac -d libk lib/pl/l/Baza.java && jar --create --file baza.jar -C libk .
printf 'public class App extends pl.l.Baza { public static void main(String[] a) { System.out.println(new java.util.Date(126, 0, 1).getYear()); } }\n' > App.java
javac -cp baza.jar -d appk App.java 2> /dev/null
jdeprscan appk 2>&1 | grep error
jdeprscan --class-path baza.jar appk 2>&1 | grep -c 'uses deprecated'
jdeprscan --release 8 --class-path baza.jar appk 2> /dev/null | grep -c 'uses deprecated'
# oczekiwane: error: cannot find class pl/l/Baza
# oczekiwane: 2
```

Bez `--class-path` jdeprscan zgłasza „cannot find class” dla klas z bibliotek (wynik bywa niepełny) — podawaj
pełny classpath aplikacji. `--release N` porównuje z listą przestarzałych API wersji N: ustaw **docelową**
wersję migracji, bo API oznaczone dopiero w nowszej Javie (np. `new Integer(int)` od 9) nie pojawi się
na liście 8.

### Lista przestarzałych API wersji

```bash przepis
jdeprscan --list --for-removal --release 21 2> /dev/null | wc -l
jdeprscan --list --for-removal --release 21 2> /dev/null | grep -m1 'java.lang.Thread'
# oczekiwane: 103
# oczekiwane: java.lang.Thread
```

Ostrzeżenia `warning: unknown enum constant javax.jws…` na stderr dotyczą adnotacji z modułów usuniętych
z JDK — nie wpływają na wynik; kieruj stderr do `/dev/null`.

## Jak czytać i co dalej

- Skanuj **wszystkie JAR-y z classpath aplikacji** (`for j in lib/*.jar; do jdeprscan --for-removal --release 21 "$j"; done`),
  grupuj wynik po bibliotece i decyduj: nowsza wersja biblioteki, zamiana, poprawka własnego kodu.
- jdeprscan nie widzi refleksji (`Class.forName("…")`) ani API wewnętrznych JDK (`sun.misc.*`). Drugi
  częsty powód porażki migracji wykrywa `jdeps --jdk-internals app.jar`.
- Argumentem może być JAR, katalog z drzewem pakietów, plik `.class` albo nazwa klasy JDK
  (`java.lang.Thread$State` w apostrofach).
- Kod Kotlina i innych języków JVM skanuje się tak samo — to ten sam bajtkod.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error: cannot find class …` | zależność spoza `--class-path` | pełny classpath aplikacji |
| pusty wynik, a aplikacja pada na nowej Javie | refleksja albo API wewnętrzne | `jdeps --jdk-internals`, testy na docelowej JVM |
| brak zgłoszeń przy `--release 8` | API oznaczone później | `--release` = wersja docelowa |
| skrypt CI zawsze „zielony” | kod 0 przy zgłoszeniach | licz wiersze `forRemoval=true` |

## Kiedy nie jdeprscan

- ostrzeżenia już przy kompilacji źródeł — `javac -Xlint:deprecation,removal`;
- API wewnętrzne JDK i zależności modułów — `jdeps`;
- błędy i styl kodu — `spotbugs`, `pmd`, `checkstyle`; automatyczna migracja kodu — `openrewrite`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jdeprscan` · danaco-id-0743 · plik `SKILL.md`
