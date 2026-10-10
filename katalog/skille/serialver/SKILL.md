---
name: serialver
description: "Wylicza serialVersionUID klasy Serializable (JDK 21) i wypisuje gotową deklarację pola private static final long do wklejenia w kod; klasy z -classpath albo z JDK. Używaj zawsze, gdy pada „serialVersionUID”, „InvalidClassException: local class incompatible”, „po zmianie klasy nie wczytują się zapisane obiekty”, „zgodność serializacji Javy między wersjami”, „sesje albo cache przestały się deserializować po wdrożeniu”, także przy przeglądzie klas Serializable bez jawnego identyfikatora."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/serialver, JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0879
  program: serialver
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# serialver — serialVersionUID klasy

Serializacja Javy zapisuje w strumieniu `serialVersionUID` klasy. Przy odczycie JVM porównuje go z klasą
w pamięci; różnica kończy się `InvalidClassException: local class incompatible`. Bez jawnego pola JVM
wylicza identyfikator ze struktury klasy (pola, metody, interfejsy), więc **dodanie zwykłej metody
zmienia go** i stare dane przestają się wczytywać. serialver podaje tę wyliczoną wartość.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `serialver` → `kod/java/jdk-21/bin/serialver` (Temurin 21.0.12.1) |
| wejście | skompilowane klasy (`-classpath`), pełne nazwy z pakietem; klasy JDK bez classpath |
| kod wyjścia | 0; 1 dla klasy nieserializowalnej („is not Serializable”) |

## Przepisy

### Zmiana klasy psuje odczyt starych danych

```bash przepis
sh "$SKILL_DIR/scripts/faktura-wersje.sh" v1 k1
sh "$SKILL_DIR/scripts/faktura-wersje.sh" v2 k2
serialver -classpath k1 pl.danaco.Faktura
java -Xmx64m -cp k1 Zapis zapisz faktura.bin
java -Xmx64m -cp k2 Zapis czytaj faktura.bin 2>&1 | grep -o 'InvalidClassException: pl.danaco.Faktura; local class incompatible' || true
# oczekiwane: pl.danaco.Faktura:    private static final long serialVersionUID = 8137714263908531518L;
# oczekiwane: zapisano
# oczekiwane: InvalidClassException: pl.danaco.Faktura; local class incompatible
```

Wersja v2 różni się tylko metodą `opis()`, a dane zapisane przez v1 już się nie wczytują.

### Naprawa: jawne pole z wartością starej wersji

```bash przepis
sh "$SKILL_DIR/scripts/faktura-wersje.sh" v1 k1
java -Xmx64m -cp k1 Zapis zapisz faktura.bin
UID_V1=$(serialver -classpath k1 pl.danaco.Faktura | sed 's/.*= \(.*\);/\1/')
sh "$SKILL_DIR/scripts/faktura-wersje.sh" v2-uid k3 "$UID_V1"
grep serialVersionUID zrodla-v2-uid/pl/danaco/Faktura.java
java -Xmx64m -cp k3 Zapis czytaj faktura.bin
# oczekiwane: private static final long serialVersionUID = 8137714263908531518L;
# oczekiwane: odczytano: FV/1/2026
```

Wartość licz z **wersji, która zapisała dane produkcyjne** (z tagu w gicie albo z działającego JAR-a), nie
z klasy już zmienionej. Po wpisaniu pola zmiany zgodne — nowa metoda, nowe pole (dostanie wartość
domyślną) — nie psują odczytu. Zmiana typu pola albo hierarchii klas nadal jest niezgodna.

### Klasy JDK i klasy nieserializowalne

```bash przepis
serialver java.lang.String java.util.ArrayList
serialver java.lang.Thread || echo "kod $?"
# oczekiwane: java.lang.String:    private static final long serialVersionUID = -6849794470754667710L;
# oczekiwane: java.util.ArrayList:    private static final long serialVersionUID = 8683452581122892189L;
# oczekiwane: Class java.lang.Thread is not Serializable.
# oczekiwane: kod 1
```

## Pułapki

- **Czyta klasy, nie źródła** — najpierw `javac -d klasy`, potem `serialver -classpath klasy pakiet.Klasa`.
- **Klasa zagnieżdżona**: `'pl.danaco.Faktura$Pozycja'` w apostrofach, żeby powłoka nie rozwinęła `$`.
- **Zależności** — klasa dziedzicząca z biblioteki wymaga jej JAR-a w `-classpath` (separator `:`).
- **Rekordy** (`record`) mają zawsze `serialVersionUID = 0L` i serializują się po komponentach —
  pole jest dla nich zbędne.

## Kiedy nie serialver

- wykrycie klas Serializable bez pola w całym projekcie — `spotbugs` (reguła SE_NO_SERIALVERSIONID);
- nowy format danych na dysku lub w sieci — JSON albo Protobuf (`protoc`, `buf`) zamiast serializacji Javy;
- podgląd pól i metod klasy — `javap`.

## Pliki paczki

- `scripts/faktura-wersje.sh` — kompiluje klasę `pl.danaco.Faktura` w wersji `v1`, `v2` albo `v2-uid`
  (z jawnym UID) i program `Zapis` do zapisu i odczytu; używaj do prób zgodności serializacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `serialver` · danaco-id-0879 · plik `SKILL.md`
