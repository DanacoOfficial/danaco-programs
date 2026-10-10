---
name: opengrok-indexer
description: "opengrok-indexer (OpenGrok 1.14.19, Java 21, Lucene) buduje indeks bardzo dużych drzew kodu: pełny tekst, definicje i odwołania z Universal Ctags, historię VCS oraz xref HTML dla przeglądarki kodu i REST API w Tomcat 10. Sięgaj po ten skill przy zleceniach: zaindeksuj repozytorium dla wyszukiwarki OpenGrok, wyszukiwarka kodu z odsyłaczami dla zespołu, odpytaj REST API OpenGrok o definicję lub pełny tekst, sprawdź spójność indeksu, zdiagnozuj brak definicji w wynikach. Bez opcji -c ze ścieżką do ctags indeks ma tylko pełny tekst, a wyszukiwanie wymaga uruchomionej aplikacji webowej. Do zwykłego szukania wybierz rg, zoekt albo global."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0808
  program: opengrok-indexer
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.14.19"
---

# opengrok-indexer — indeks OpenGrok dla wyszukiwarki kodu

OpenGrok to silnik wyszukiwania kodu klasy korporacyjnej: `opengrok-indexer` buduje indeks Lucene (pełny tekst,
definicje, odwołania, opcjonalnie historię VCS) oraz gotowe strony xref z podświetloną składnią, a zapytania obsługuje
aplikacja webowa w Tomcat z REST API. Jest ciężki; dla jednego zadania agenta zwykle wystarczy `rg`, `zoekt` albo `global`.
Sens ma przy dużych, wieloprojektowych repozytoriach i wspólnej wyszukiwarce.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `opengrok-indexer` → nakładka uruchamiająca `java -jar opengrok.jar` (JDK 21), OpenGrok v1.14.19 |
| pamięć JVM | domyślnie `-Xmx2g`; zmienna `OPENGROK_JAVA_OPTS` ją zastępuje |
| Universal Ctags | `/usr/bin/ctags` (6.2.1); bez `-c` indeks nie ma definicji ani odwołań |
| aplikacja webowa | `source.war` w `/danaco-nexus/danaco-programs/serwery/opengrok/program/opengrok-1.14.19/lib` i dołączony Tomcat 10.1.60 |
| wersja | `opengrok-indexer -V` (ostatni wiersz wyniku); `--version` nie jest szybką odpowiedzią |
| mały indeks | 5 plików w około 0,9 s |

## Zasady pracy

1. **Zawsze podawaj `-c /usr/bin/ctags`.** Bez niego powstaje tylko indeks pełnotekstowy i zapytania `def=` nic nie zwracają.
2. **Katalog danych `-d` trzymaj poza źródłami** (np. w `$TMPDIR` albo katalogu projektu) i zapisuj konfigurację
   `-W KATALOG_DANYCH/configuration.xml`; aplikacja webowa potrzebuje tego pliku.
3. **Wyszukiwanie nie ma polecenia CLI.** Zapytania obsługuje REST API aplikacji webowej; do pojedynczego pytania
   użyj `global`, `rg` albo `zoekt` zamiast stawiać Tomcata.
4. **Tomcat tylko tymczasowo i tylko na pętli zwrotnej.** Skrypt `tomcat-rest.sh` buduje własny `CATALINA_BASE`,
   wiąże `127.0.0.1` na wolnym porcie, odpytuje API i zatrzymuje serwer. Nie zostawiaj procesu po pracy.
5. **`override="false"` w kontekście Tomcata.** Bez niego wygrywa wartość z `web.xml` aplikacji
   (`/var/opengrok/etc/configuration.xml`, której tu nie ma) i aplikacja nie startuje.
6. **Historia VCS jest opcjonalna.** Dla zwykłego katalogu pomiń `-H`, `-S`, `-G`; dla repozytoriów git dodaj je
   i `-P` (każdy katalog najwyższego poziomu to osobny projekt).
7. **Ogranicz dziennik.** `-q` zmniejsza komunikaty, ale i tak wypisuje kilkanaście wierszy INFO; pełny dziennik `-v`
   kieruj do pliku.

## Procedura

1. Przygotuj katalog źródeł i pusty katalog danych.
2. `opengrok-indexer -c /usr/bin/ctags -s ŹRÓDŁA -d DANE -W DANE/configuration.xml -q`; sukces to wiersz
   `Indexer finished with success`.
3. Sprawdź spójność: `opengrok-indexer -R DANE/configuration.xml --checkIndex` (wiersz `passed`).
4. Zapytaj przez REST: `bash $SKILL_DIR/scripts/tomcat-rest.sh DANE/configuration.xml SYMBOL [FRAZA]`.
5. Dla stałej usługi dla zespołu zleć wdrożenie właścicielowi serwera; agent nie zostawia Tomcata na stałe.

## Przepisy

Drzewo próbne: pliki C, Python i Go z `assets/` (funkcja `oblicz_sume`, `przelicz_na_pln`, `ObsluzZadanie`).

### Przepis 1: wersja i opcje

```bash przepis
opengrok-indexer -V > wersja.txt 2>&1
tail -n 1 wersja.txt | cut -c1-17
opengrok-indexer --help > pomoc.txt 2>&1
for o in --ctags --dataRoot --source --writeConfig --checkIndex --projects; do grep -q -e "$o" pomoc.txt && echo "opcja $o"; done
# oczekiwane: OpenGrok v1.14.19
# oczekiwane: opcja --ctags
# oczekiwane: opcja --checkIndex
```

### Przepis 2: budowa indeksu małego drzewa

```bash przepis
mkdir zrodla && cp "$SKILL_DIR"/assets/* zrodla/
opengrok-indexer -c /usr/bin/ctags -s zrodla -d dane -W dane/configuration.xml -q > dziennik.txt 2>&1
grep -m1 -o 'Indexer finished with success' dziennik.txt
ls dane | sort | tr '\n' ' '
# oczekiwane: Indexer finished with success
# oczekiwane: configuration.xml index timestamp xref
```

### Przepis 3: indeks Lucene i strony xref

```bash przepis
mkdir zrodla && cp "$SKILL_DIR"/assets/* zrodla/
opengrok-indexer -c /usr/bin/ctags -s zrodla -d dane -W dane/configuration.xml -q > dziennik.txt 2>&1
ls dane/index | grep -c '^segments_'
ls dane/xref | wc -l
# oczekiwane: 1
# oczekiwane: 5
```

### Przepis 4: kontrola spójności indeksu

```bash przepis
mkdir zrodla && cp "$SKILL_DIR"/assets/* zrodla/
opengrok-indexer -c /usr/bin/ctags -s zrodla -d dane -W dane/configuration.xml -q > dziennik.txt 2>&1
opengrok-indexer -R dane/configuration.xml --checkIndex > kontrola.txt 2>&1
grep -m1 -o 'Index check for directory .* passed' kontrola.txt | cut -c1-30
grep -m1 -o 'passed' kontrola.txt
# oczekiwane: Index check for directory
# oczekiwane: passed
```

### Przepis 5: REST API — definicja i pełny tekst

```bash przepis
mkdir zrodla && cp "$SKILL_DIR"/assets/* zrodla/
opengrok-indexer -c /usr/bin/ctags -s zrodla -d dane -W dane/configuration.xml -q > dziennik.txt 2>&1
bash "$SKILL_DIR/scripts/tomcat-rest.sh" dane/configuration.xml przelicz_na_pln > rest.txt
grep -c '"resultCount":1' rest.txt
grep -m1 -o '"tag":"function"' rest.txt
grep -m1 -o 'przelicznik.py' rest.txt
# oczekiwane: 2
# oczekiwane: "tag":"function"
# oczekiwane: przelicznik.py
```

### Przepis 6: błędne użycie skryptu

```bash przepis
bash "$SKILL_DIR/scripts/tomcat-rest.sh" /nie/ma/pliku.xml symbol > /dev/null 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: użycie: tomcat-rest.sh CONFIGURATION_XML SYMBOL
```

### Przepis 7: znany błąd trybu pomocy `-h repos`

```bash przepis
opengrok-indexer -h repos > pomoc-repos.txt 2>&1 || true
grep -q 'NullPointerException' pomoc-repos.txt && echo "błąd trybu pomocy"
# oczekiwane: błąd trybu pomocy
```

### Przepis 8: wdrożenie stałej aplikacji webowej

```bash przepis-bez-uruchomienia
# powód: stała usługa Tomcat z OpenGrok to zadanie administracyjne właściciela serwera, nie próby agenta
catalina.sh start
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zapytania `def=` nic nie zwracają | indeks bez Universal Ctags | dodaj `-c /usr/bin/ctags` i zindeksuj ponownie |
| `-h repos` i `-h ctags` kończą się `NullPointerException` | błąd trybu pomocy w 1.14.19 | nie wpływa na indeksowanie; opcje czytaj z `--help` |
| aplikacja webowa pada przy starcie z `FileNotFoundException` | brak `override="false"` w `<Parameter>` | popraw plik kontekstu Tomcata |
| `/api/v1/projects` zwraca 401 | endpointy administracyjne wymagają uwierzytelniania | to zamierzone; `search` i `xref` są otwarte |
| `refs=` zwraca 400 | parametr nie jest przyjmowany samodzielnie przez REST w tej wersji | użyj `def=`, `full=`, `path=` |
| Tomcat zostaje po pracy | serwer uruchomiony bez zatrzymania | `catalina.sh stop` z ustawionym `CATALINA_PID`, usuń `CATALINA_BASE` |
| za mało pamięci przy dużym drzewie | domyślne `-Xmx2g` | `OPENGROK_JAVA_OPTS=-Xmx4g` |
| przeglądanie historii nie działa | brak `-H -S` przy indeksowaniu | dodaj opcje dla repozytoriów VCS |

Parametry REST i konfiguracja Tomcata: `references/rest-i-tomcat.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/rest-i-tomcat.md](references/rest-i-tomcat.md) | gdy odpytujesz REST API, budujesz kontekst Tomcata albo szukasz opcji indeksera spoza podstawowych |
| [scripts/tomcat-rest.sh](scripts/tomcat-rest.sh) | gdy chcesz jednym poleceniem zadać zapytania do indeksu i zatrzymać serwer |
| [assets/main.c](assets/main.c) | gdy potrzebujesz drzewa próbnego z wywołaniem funkcji C |
| [assets/narzedzia.c](assets/narzedzia.c) | gdy potrzebujesz definicji funkcji C do indeksu |
| [assets/narzedzia.h](assets/narzedzia.h) | gdy potrzebujesz nagłówka z deklaracjami |
| [assets/przelicznik.py](assets/przelicznik.py) | gdy próbujesz definicje w Pythonie |
| [assets/serwis.go](assets/serwis.go) | gdy próbujesz definicje w Go |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opengrok-indexer` · danaco-id-0808 · plik `SKILL.md`
