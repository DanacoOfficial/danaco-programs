---
name: jshell
description: "REPL Javy 21 (JShell z JDK 21.0.12.1 Temurin): wykonuje wyrażenia, deklaracje i fragmenty kodu bez klasy i metody main — ze standardowego wejścia, z pliku skryptu .jsh albo interaktywnie — także z bibliotekami JAR na --class-path. Używaj zawsze, gdy trzeba szybko sprawdzić wyrażenie albo API Javy, policzyć coś w Javie ze skryptu powłoki, wypróbować bibliotekę JAR bez projektu, gdy pada „sprawdź w Javie”, „jak zachowa się ta metoda”, „REPL Javy”, „jshell”, także gdy użytkownik nie wymienia jshell."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jshell, nakładka ustawia preferencje Javy poza ~; JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0757
  program: jshell
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# jshell — fragmenty kodu Javy bez projektu

JShell wykonuje kod w **osobnej JVM** (agent wykonawczy), a sam jest drugą JVM. Start trwa około
1,3 s. Nakładka `/danaco-nexus/danaco-programs/bin/jshell` kieruje preferencje Javy (historia
poleceń) do `/danaco-nexus/danaco-cache/konta/<konto>/java-prefs`, bo `~` jest zamknięty do zapisu.

## Trzy sposoby podania kodu

| Sposób | Wywołanie | Co widać |
|---|---|---|
| skrypt ze stdin | `echo 'System.out.println(6*7);' \| jshell -q -` | **tylko** to, co program wypisze sam (`System.out`) |
| plik `.jsh` | `jshell -q skrypt.jsh < /dev/null` | wypisy programu; na końcu `/exit KOD` ustawia kod wyjścia |
| sesja interaktywna przez rurę | `printf 'int x = 5;\nx * 2\n' \| jshell -q` | także wartości wyrażeń (`$2 ==> 10`) i znaki zachęty |

Agent korzysta z dwóch pierwszych: wynik zawsze wypisuj jawnie `System.out.println(…)`.
Z `--startup PRINTING` dostępne są skróty `println(…)` i `printf(…)`.

## Opcje

- `--class-path biblioteka.jar` — klasy z JAR-ów; `--module-path`, `--add-modules` — moduły.
- `-R-Xmx256m` — sterta JVM wykonującej kod (bez tego 30 GB na tym serwerze);
  `-J-Xmx256m` — sterta samego jshell.
- `-q` cichy, `-s` bardzo cichy, `-v` szczegółowy — **tylko jedna** z opcji informacji zwrotnej.
- Polecenia sesji: `/vars`, `/methods`, `/imports`, `/list`, `/exit KOD`.

## Przepisy

Wyrażenie i API Javy ze skryptu powłoki — data za 30 dni z polskim formatem:

```bash przepis
cat <<'EOF2' | jshell -q -
var d = java.time.LocalDate.of(2026, 10, 10).plusDays(30);
System.out.println(d);
System.out.println(d.format(java.time.format.DateTimeFormatter.ofPattern("d MMMM yyyy", java.util.Locale.of("pl"))));
EOF2
# oczekiwane: 2026-11-09
# oczekiwane: 9 listopada 2026
```

Biblioteka JAR bez projektu i sterta JVM wykonującej kod. Bez `-R-Xmx` kod dostaje 30 GB:

```bash przepis
mkdir -p src/pl/danaco/util
echo 'package pl.danaco.util; public class Kwota { public static String slownie(int z) { return z + " zł"; } }' > src/pl/danaco/util/Kwota.java
javac -d klasy src/pl/danaco/util/Kwota.java && jar --create --file kwota.jar -C klasy .
echo 'System.out.println(pl.danaco.util.Kwota.slownie(150));' | jshell -q --class-path kwota.jar -
echo 'System.out.println("sterta MB: " + Runtime.getRuntime().maxMemory() / 1048576);' | jshell -q -R-Xmx64m -
# oczekiwane: 150 zł
# oczekiwane: sterta MB: 64
```

Skrypt `.jsh` z kodem wyjścia. Wyjątek w kodzie **nie** zmienia kodu wyjścia jshell (0) — do
skryptów z warunkiem używaj jawnego `/exit`:

```bash przepis
cat > sprawdz.jsh <<'EOF2'
int suma = java.util.stream.IntStream.rangeClosed(1, 4).sum();
System.out.println("suma " + suma);
/exit suma == 10 ? 0 : 1
EOF2
jshell -q sprawdz.jsh < /dev/null && echo "kod 0"
echo 'Integer.parseInt("x");' | jshell -q - 2>&1 | head -1
echo 'Integer.parseInt("x");' | jshell -q - >/dev/null 2>&1 && echo "po wyjątku kod 0"
# oczekiwane: suma 10
# oczekiwane: kod 0
# oczekiwane: NumberFormatException
# oczekiwane: po wyjątku kod 0
```

Sesja przez rurę bez `-` pokazuje wartości wyrażeń i zmienne (wynik zawiera znaki zachęty):

```bash przepis
printf 'int x = 5;\nx * 2\n/vars\n/exit\n' | jshell -q
# oczekiwane: $2 ==> 10
# oczekiwane: int x = 5
```

## Pułapki

- **W trybie `-` wartości wyrażeń nie są wypisywane** — tylko `System.out`.
- **Wyjątek nie zmienia kodu wyjścia** — warunek w skrypcie przez `/exit KOD`.
- **Bez `< /dev/null`** plik `.jsh` bez `/exit` kończy się czekaniem na terminal.
- **Dwie JVM**: `-R-Xmx` dla kodu, `-J-Xmx` dla narzędzia; obie domyślnie po 30 GB.
- Średnik na końcu instrukcji wymagany przy wielu instrukcjach w wierszu; samo wyrażenie
  (`x * 2`) w sesji interaktywnej może być bez średnika.
- Start 1,3 s — wiele obliczeń zbierz w jeden skrypt zamiast wielu wywołań.

## Kiedy nie jshell

- Program z klasą i `main`, także jednorazowy — `java Plik.java`.
- Kompilacja wielu plików — `javac`; projekt z zależnościami — `gradle`, `mvn`.
- Skrypt w Kotlinie — `kotlin`; obliczenia i dane — `python3`.
- Debugowanie działającego programu — `jdb`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jshell` · danaco-id-0757 · plik `SKILL.md`
