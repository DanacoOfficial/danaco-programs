---
name: jadx
description: "Dekompiluje APK, AAB, DEX, JAR, AAR i pojedyncze pliki .class do czytelnego kodu Javy razem z zasobami, AndroidManifest.xml i R.java (jadx 1.5.6): deobfuskacja nazw, pojedyncza klasa do pliku, eksport jako projekt Gradle, wynik JSON. Używaj, gdy trzeba zdekompilować APK albo JAR, ustalić, co robi aplikacja lub biblioteka bez źródeł, sprawdzić w gotowym APK uprawnienia, adresy API i zaszyte klucze, albo zdiagnozować awarię w zamkniętym JAR. Rozpakowanie i ponowne złożenie APK (smali, zasoby) robi apktool, binarki natywne .so i pliki ELF analizuje ghidra-headless."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie jadx (nakładka: JDK 21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0065
  program: jadx
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "1.5.6"
---

# jadx — dekompilacja Androida i JVM do Javy

jadx odtwarza kod Javy z bajtkodu Dalvik (DEX) i JVM (`.class`), dekoduje zasoby binarne APK
(`AndroidManifest.xml`, `resources.arsc`) i generuje `R.java` z identyfikatorami zasobów. Wynik jest
do czytania i analizy — nie da się go zwykle skompilować z powrotem bez poprawek.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `jadx` → nakładka (JDK 21) → `/danaco-nexus/danaco-programs/kod/jadx/program/bin/jadx` |
| wersja | 1.5.6; offline |
| pliki programu | `jadx --print-files`: pamięć `$XDG_CACHE_HOME/jadx`, konfiguracja `~/.config/jadx/cli.json` (tylko odczyt, gdy jest) |
| czas | mały JAR 4 s; duże APK minuty — ogranicz wątki `-j 4` (domyślnie 16) |
| narzędzia do materiału testowego | `javac`, `jar`, `d8` i `aapt2` z `/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0` |

Kiedy co innego: modyfikacja i ponowne złożenie APK (smali, zasoby, manifest) — `apktool`;
biblioteki natywne `.so`, pliki ELF i PE — `ghidra-headless`; błędy bezpieczeństwa w odtworzonym
kodzie — `semgrep` na katalogu `sources/`; sekrety w odtworzonym kodzie — `gitleaks dir`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-d KATALOG` | wynik: `sources/` (Java) i `resources/` (manifest, zasoby) |
| `-r` / `-s` | bez zasobów / bez kodu |
| `--single-class NAZWA --single-class-output PLIK` | tylko jedna klasa |
| `-e` | eksport jako projekt Gradle do otwarcia w IDE |
| `--deobf` | czytelniejsze nazwy dla kodu zaciemnionego (R8, ProGuard) |
| `-m auto\|restructure\|simple\|fallback` | tryb dekompilacji; niższy przy trudnych metodach |
| `--show-bad-code` | pokazuje kod, którego nie udało się poprawnie zdekompilować |
| `--output-format json` | wynik w JSON zamiast plików `.java` |
| `-j N` | liczba wątków |

## Przepisy

### JAR do Javy i szukanie zaszytych wartości

```bash przepis
mkdir -p src/pl/firma klasy
cat > src/pl/firma/Aktywacja.java <<'EOF'
package pl.firma;
public class Aktywacja {
    private static final String ADRES = "https://api.example.com/v1/aktywuj";
    public boolean sprawdz(String kod) {
        if (kod == null || kod.length() != 16) { return false; }
        int suma = 0;
        for (char c : kod.toCharArray()) { suma += c; }
        return suma % 7 == 0;
    }
}
EOF
javac -d klasy src/pl/firma/Aktywacja.java && jar cf app.jar -C klasy .
jadx -j 4 -d wynik app.jar >/dev/null 2>&1
grep -rhoE 'https?://[^"]+|% 7 == 0' wynik/sources
# oczekiwane: https://api.example.com/v1/aktywuj
# oczekiwane: % 7 == 0
# limit: 300
```

Nazwy parametrów i zmiennych lokalnych z bajtkodu bez informacji debugowych są odtwarzane jako
`str`, `i`; pola i stałe zostają. Klasa bez pakietu trafia do `sources/defpackage/`.

### DEX i pojedyncza klasa

```bash przepis
mkdir -p src/pl/firma klasy
printf 'package pl.firma;\npublic class Konto { public int saldo(int a, int b) { return a - b; } }\n' > src/pl/firma/Konto.java
javac --release 17 -d klasy src/pl/firma/Konto.java
/danaco-nexus/danaco-programs/kod/android/sdk/build-tools/36.0.0/d8 --output . klasy/pl/firma/Konto.class
jadx -j 4 --single-class pl.firma.Konto --single-class-output Konto.java classes.dex >/dev/null 2>&1
grep -c 'return i - i2' Konto.java
# oczekiwane: 1
# limit: 300
```

jadx czyta `classes.dex` wyjęty z APK bez całego archiwum. `--single-class` oszczędza czas na dużej
aplikacji, gdy wiadomo, którą klasę przeczytać (np. po `grep` w wyniku `apktool`).

### APK: manifest z uprawnieniami i kod

```bash przepis
SDK=/danaco-nexus/danaco-programs/kod/android/sdk
mkdir -p src/pl/firma klasy
printf 'package pl.firma;\npublic class Start { public String nazwa() { return "start"; } }\n' > src/pl/firma/Start.java
javac --release 17 -d klasy src/pl/firma/Start.java && "$SDK/build-tools/36.0.0/d8" --output . klasy/pl/firma/Start.class
printf '<?xml version="1.0" encoding="utf-8"?>\n<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="pl.firma.app">\n<uses-permission android:name="android.permission.READ_CONTACTS"/>\n<application android:label="Aplikacja"/>\n</manifest>\n' > AndroidManifest.xml
"$SDK/build-tools/36.0.0/aapt2" link -o app.apk --manifest AndroidManifest.xml -I "$SDK/platforms/android-36/android.jar"
zip -qj app.apk classes.dex
jadx -j 4 -d wynik app.apk >/dev/null 2>&1
grep -o 'android.permission.[A-Z_]*' wynik/resources/AndroidManifest.xml
ls wynik/sources/pl/firma/
# oczekiwane: android.permission.READ_CONTACTS
# oczekiwane: Start.java
# limit: 300
```

Przegląd aplikacji klienta: uprawnienia i komponenty eksportowane (`android:exported="true"`)
z `resources/AndroidManifest.xml`, adresy API i klucze z `sources/` (`grep -rE 'https?://|api[_-]?key'`,
potem `gitleaks dir wynik/sources --redact`), biblioteki natywne z `resources/lib/` do `ghidra-headless`.

## Kod zaciemniony

Aplikacje wydane z R8 mają klasy `a`, `b`, `c` i metody `a()`. `--deobf` nadaje unikalne, stabilne
nazwy (`C0123a`, `m45a`), co ułatwia nawigację, ale nie przywraca oryginału. Jeśli autor udostępnił
plik mapowania, podaj go `--mappings-path PLIK`; format jest wykrywany automatycznie (Tiny, Enigma,
a przez wtyczkę także ProGuard: `-Prename-mappings.format=PROGUARD_FILE` dla `mapping.txt` z R8).
Metody, których jadx nie zdekompilował, mają komentarz `/* JADX WARNING */` albo `Code decompiled
incorrectly`; spróbuj `-m simple` albo `--show-bad-code`, a w ostateczności czytaj smali z `apktool`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| oczekiwanej klasy brak w `sources/` | klasa bez pakietu | szukaj w `sources/defpackage/` |
| nazwy `a`, `b`, `c` | kod zaciemniony | `--deobf` albo `--mappings-path` |
| `JADX WARNING` w metodzie | nieudana restrukturyzacja | `-m simple`, `--show-bad-code`, smali z `apktool` |
| skompilowanie wyniku się nie udaje | dekompilacja nie jest odwracalna 1:1 | do zmian w APK używaj `apktool` |
| zajęte wszystkie rdzenie | domyślnie 16 wątków | `-j 4` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jadx` · danaco-id-0065 · plik `SKILL.md`
