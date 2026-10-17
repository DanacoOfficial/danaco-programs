---
name: javadoc
description: "Generuje dokumentację API w HTML z komentarzy /** */ w źródłach Javy — pakiety, moduły, @param, @return, wyszukiwarka, indeks — i sprawdza kompletność oraz poprawność komentarzy (-Xdoclint, -Werror jako kontrola w CI). javadoc z JDK 21.0.12.1 Temurin. Używaj zawsze, gdy pada „wygeneruj dokumentację Javy”, „javadoc biblioteki”, „brakujące komentarze dokumentacji”, „sprawdź @param i @return”, „dokumentacja API do opublikowania”, także gdy użytkownik nie wymienia javadoc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/javadoc, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0738
  program: javadoc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1"
---

# javadoc — dokumentacja API z komentarzy

`javadoc` kompiluje źródła (jak `javac`, więc zależności muszą być na `-cp`) i z komentarzy
`/** */` tworzy statyczną witrynę HTML: `index.html`, strony klas, indeks, wyszukiwarkę
(`search.html`). Wynik jest samodzielny — można go wystawić dowolnym serwerem plików.

## Wywołania

| Zadanie | Polecenie |
|---|---|
| całe drzewo pakietów | `javadoc -quiet -d dok -sourcepath src -subpackages pl.danaco` |
| wskazane pakiety | `javadoc -d dok -sourcepath src pl.danaco.faktury pl.danaco.klienci` |
| z zależnościami | dodaj `-cp lib/*` (inaczej „package … does not exist”) |
| także prywatne składowe (dokumentacja wewnętrzna) | `--show-members private` |
| kontrola kompletności komentarzy | `-Xdoclint:all -Werror` (kod 1 przy brakach) |
| tytuł witryny | `-doctitle 'API faktur' -windowtitle 'API faktur'` |
| powtarzalny wynik (bez znacznika czasu w HTML) | `-notimestamp` |

## Przepisy

Przepisy tworzą źródła skryptem `scripts/zrodla-przykladowe.sh` (`Faktura` z polskimi znakami
i jedną metodą bez komentarza, `Stawka` z kompletnymi komentarzami).

Witryna dokumentacji z polskimi znakami. JDK 21 czyta źródła i zapisuje HTML w UTF-8 domyślnie;
brak komentarza to ostrzeżenie, nie błąd:

```bash przepis
sh "$SKILL_DIR/scripts/zrodla-przykladowe.sh"
javadoc -quiet -notimestamp -doctitle 'API faktur' -d dok -sourcepath src -subpackages pl.danaco 2>&1
echo "kod=$?"
grep -o 'zażółć gęślą jaźń' dok/pl/danaco/faktury/Faktura.html | head -1
grep -o 'charset=utf-8' dok/index.html | head -1
test -f dok/search.html && echo "wyszukiwarka jest"
# oczekiwane: warning: no comment
# oczekiwane: kod=0
# oczekiwane: zażółć gęślą jaźń
# oczekiwane: charset=utf-8
# oczekiwane: wyszukiwarka jest
```

Kontrola w CI: każdy brak komentarza i błędny znacznik przerywa budowę:

```bash przepis
sh "$SKILL_DIR/scripts/zrodla-przykladowe.sh"
# opcja-spoza-pomocy: -Xdoclint — javadoc --help-extra
javadoc -Xdoclint:all -Werror -quiet -d dok -sourcepath src -subpackages pl.danaco 2>&1 || echo "kontrola: kod $?"
# oczekiwane: Faktura.java:20: warning: no comment
# oczekiwane: error: warnings found and -Werror specified
# oczekiwane: kontrola: kod 1
```

Dokumentacja wewnętrzna z prywatnymi polami i brak zależności na ścieżce klas:

```bash przepis
sh "$SKILL_DIR/scripts/zrodla-przykladowe.sh"
javadoc -quiet --show-members private -d dok -sourcepath src pl.danaco.faktury 2>/dev/null
grep -c 'private final long' dok/pl/danaco/faktury/Faktura.html
printf 'package pl.danaco.faktury;\nimport org.example.Brak;\n/** X. */ public class Zla { /** Y. */ public Brak b; }\n' > src/pl/danaco/faktury/Zla.java
javadoc -quiet -d dok2 -sourcepath src pl.danaco.faktury > bledy.txt 2>&1 || echo "brak zależności: kod $?"
grep -m1 'does not exist' bledy.txt
# oczekiwane: 1
# oczekiwane: brak zależności: kod 1
# oczekiwane: package org.example does not exist
```

## Pułapki

- **`-d` nie czyści katalogu** — strony usuniętych klas zostają. Przed budową usuń stary katalog
  (`rm -r dok`, trafia do kosza) albo generuj do nowego.
- **Zależności**: javadoc analizuje typy, więc brak biblioteki na `-cp` kończy się błędem.
  W projektach Gradle i Maven używaj zadań `javadoc` / `javadoc:javadoc`, które znają ścieżkę klas.
- **`-locale pl` nie tłumaczy** etykiet witryny (JDK 21 nie ma polskich zasobów) — tytuły ustaw
  `-doctitle` i `-windowtitle`, treść pisz w komentarzach.
- **Kodowanie**: JDK 21 domyślnie UTF-8 (JEP 400); `-encoding` potrzebne tylko dla starych
  źródeł w ISO-8859-2 albo Windows-1250.
- `-Xdoclint` jest w `javadoc --help-extra`, nie w zwykłej pomocy.
- Wynik zapisuj w katalogu projektu (`build/dok`) albo `$TMPDIR`, nie w `~`.

## Kiedy nie javadoc

- API biblioteki bez źródeł — `javap`.
- Dokumentacja projektu (przewodniki, README, strony) — generatory stron z dziedziny web
  (Starlight, Hugo) albo `pandoc`.
- Dokumentacja Kotlina — Dokka w projekcie Gradle.
- Dokumentacja C i C++ — `doxygen`.

## Pliki paczki

- `scripts/zrodla-przykladowe.sh` — tworzy `src/pl/danaco/faktury` z dwiema udokumentowanymi
  klasami (jedna metoda bez komentarza); użyj w przepisach i do próby opcji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `javadoc` · danaco-id-0738 · plik `SKILL.md`
