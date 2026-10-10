---
name: javap
description: "Deasembluje skompilowane klasy Javy (.class, klasy w JAR, klasy JDK): sygnatury publicznych i prywatnych składowych, kod bajtowy metod, pula stałych, deskryptory, wartości stałych i wersja pliku class (javap z JDK 21.0.12.1 Temurin). Używaj zawsze, gdy pada „dla jakiej Javy skompilowano ten JAR”, „UnsupportedClassVersionError”, „jakie metody ma klasa bez źródeł”, „pokaż bajtkod”, „sygnatura metody w bibliotece”, także gdy użytkownik nie wymienia javap. Kodu źródłowego nie odtwarza — do tego dekompilator jadx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/javap, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0739
  program: javap
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# javap — co jest w pliku .class

`javap` czyta pliki klas i wypisuje ich strukturę. Klasę wskazujesz pełną nazwą z pakietem
i ścieżką klas (`-cp klasy` albo `-cp biblioteka.jar`), ścieżką do pliku `.class` albo adresem
`jar:file:///ścieżka/plik.jar!/pakiet/Klasa.class`. Klasy JDK podajesz samą nazwą
(`javap java.lang.Record`).

## Opcje

| Opcja | Co pokazuje |
|---|---|
| (brak) | pakietowe, chronione i publiczne składowe |
| `-p` | także prywatne |
| `-c` | kod bajtowy metod |
| `-s` | deskryptory typów (`(I)J` — przyjmuje `int`, zwraca `long`) |
| `-constants` | wartości stałych `static final` |
| `-l` | tablice numerów wierszy i zmiennych lokalnych |
| `-v` | wszystko: wersja pliku, flagi, pula stałych, atrybuty |
| `-sysinfo` | ścieżka, rozmiar, data i SHA-256 pliku klasy |
| `--multi-release 21` | wersja klasy z JAR wielowersyjnego |

## Wersja pliku class

`major version` w `javap -v`: 52 = Java 8, 55 = 11, 61 = 17, 65 = 21. Klasa z wyższą wersją niż
JVM uruchamiająca daje `UnsupportedClassVersionError`; naprawa to kompilacja z
`javac --release <wersja docelowa>`.

## Przepisy

Sygnatury i kod bajtowy metody — bez `-p` prywatna metoda `opis` jest niewidoczna:

```bash przepis
mkdir -p src/pl/danaco
cat > src/pl/danaco/Faktura.java <<'JAVA'
package pl.danaco;
public class Faktura {
    public static final String WALUTA = "PLN";
    private final long netto;
    public Faktura(long netto) { this.netto = netto; }
    public long brutto(int stawka) { return netto + netto * stawka / 100; }
    private String opis() { return "faktura " + netto + " " + WALUTA; }
}
JAVA
javac -d klasy src/pl/danaco/Faktura.java
javap -cp klasy pl.danaco.Faktura | grep -c opis || true
javap -p -c -cp klasy pl.danaco.Faktura | sed -n '/long brutto/,/lreturn/p'
javap -constants -cp klasy pl.danaco.Faktura | grep WALUTA
# oczekiwane: 0
# oczekiwane: getfield      #7                  // Field netto:J
# oczekiwane: lreturn
# oczekiwane: WALUTA = "PLN"
```

Dla jakiej Javy skompilowano klasę w JAR — pierwsze pytanie przy `UnsupportedClassVersionError`:

```bash przepis
mkdir -p src/pl/danaco
printf 'package pl.danaco;\npublic class Stara { public int x() { return 1; } }\n' > src/pl/danaco/Stara.java
javac --release 8 -Xlint:-options -d k8 src/pl/danaco/Stara.java
javac -d k21 src/pl/danaco/Stara.java
jar --create --file stara.jar -C k8 .
javap -v -cp stara.jar pl.danaco.Stara | grep 'major version'
javap -v k21/pl/danaco/Stara.class | grep 'major version'
# oczekiwane: major version: 52
# oczekiwane: major version: 65
```

Deskryptory metod (potrzebne w JNI, agentach i regułach ProGuard) i klasa JDK bez ścieżki klas;
brak klasy kończy się kodem 1:

```bash przepis
javap -s java.lang.Math | grep -A1 'static long abs(long)'
javap java.lang.Record | grep 'abstract class'
javap -cp . pl.danaco.Brak || echo "kod=$?"
# oczekiwane: descriptor: (J)J
# oczekiwane: public abstract class java.lang.Record
# oczekiwane: class not found: pl.danaco.Brak
# oczekiwane: kod=1
```

## Pułapki

- **Nie dekompiluje.** Kod bajtowy to nie źródło; czytelną Javę z JAR albo APK odtwarza `jadx`.
- **Klasa w JAR**: pełna nazwa z pakietem i `-cp plik.jar` — ścieżka `pl/danaco/X.class` bez
  `jar:file:` nie zadziała dla wnętrza archiwum.
- Klasy zagnieżdżone mają nazwę z `$` (`pl.danaco.Magazyn$Zamowienie`) — w powłoce w apostrofach.
- Łączenie napisów w Javie 9+ to `invokedynamic … makeConcatWithConstants`, nie `StringBuilder`
  — to normalne, nie błąd kompilacji.
- `-sysinfo` pokazuje datę w polskim formacie (`10 paź 2026`).

## Kiedy nie javap

- Odtworzenie kodu źródłowego — `jadx`.
- Zależności między pakietami i modułami JDK — `jdeps`.
- Użycie przestarzałego API w JAR — `jdeprscan`.
- Zawartość JAR (lista plików, manifest) — `jar --list`, `jar --describe-module`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `javap` · danaco-id-0739 · plik `SKILL.md`
