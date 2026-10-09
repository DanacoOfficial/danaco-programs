---
name: observable
description: "Observable Framework 1.13.4, generator statycznych raportów i pulpitów danych z Markdown i JavaScriptu (Observable Plot, D3, DuckDB-WASM, ładowarki danych w Pythonie, R, SQL), uruchamiany poleceniem observable: build zamienia katalog src na statyczną stronę w dist bez serwera aplikacji. Sięgaj po ten skill, gdy zlecenie brzmi: interaktywny raport danych jako strona, pulpit z wykresami bez backendu, nietypowa wizualizacja w Plot lub D3, strona z danymi przygotowanymi skryptem, Observable Framework. Raport oparty na SQL z gotowymi komponentami wykresów szybciej zrobi evidence-nowy, interaktywny pulpit z logowaniem to metabase."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program Observable Framework: ISC; Observable Plot i D3: ISC; DuckDB-WASM: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie observable, budowa wymaga sieci do cdn.jsdelivr.net; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0156
  program: observable
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "1.13.4"
---

# observable — statyczne raporty danych w Markdown i JavaScripcie

## 1. Do czego służy i kiedy go użyć

`observable` to Observable Framework 1.13.4: z plików Markdown, kodu JavaScript i ładowarek danych buduje statyczną
stronę (`dist/`), którą wystarczy wystawić na dowolnym serwerze plików. Odbiorca nie potrzebuje konta ani serwera
aplikacji. Dane są w paczce, więc są jawne dla każdego z dostępem do strony.

Użyj `observable`, gdy:

- trzeba zrobić interaktywny raport danych jako stronę WWW;
- potrzebny jest pulpit z wykresami bez backendu;
- wizualizacja jest nietypowa i wymaga pełnej kontroli w JavaScripcie (Observable Plot, D3);
- dane przygotowuje skrypt (ładowarka w Pythonie, R, SQL albo powłoce), a nie gotowy plik;
- raport ma osadzone zapytania DuckDB-WASM w przeglądarce.

## 2. Kiedy innego programu

| Potrzeba | Program |
|---|---|
| raport z SQL, typowe wykresy i tabele, filtr rozwijany | `evidence-nowy` |
| nietypowe wizualizacje, pełna kontrola w JS (Plot, D3) | `observable` |
| pulpit z logowaniem, uprawnieniami, dane na żywo z bazy | `metabase` |
| aplikacja z interakcją w Pythonie | `python-analiza` (Streamlit), `marimo` |
| jednorazowy wykres do dokumentu | `python-dane` (matplotlib) |
| raport w formacie dokumentu z kodem i tekstem | `quarto` |
| przygotowanie i agregacja danych przed raportem | `duckdb` |

## 3. Instalacja, ścieżki i warunki pracy

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/observable` |
| środowisko | `/danaco-nexus/danaco-programs/web/observable-framework/srodowisko` (Framework 1.13.4) |
| test działania | `observable --version >/dev/null 2>&1` |
| budowa | `observable build` w katalogu projektu; wynik w `dist/` |
| czas budowy | 4,5 s dla jednej strony z wykresem Plot |
| podgląd | `observable preview`, domyślnie port 3000 |

Polecenie to nakładka na środowisko Frameworka, więc działa bez `npm install` w projekcie. Zapis kieruj do katalogu
projektu; `/danaco-nexus/danaco-programs` jest tylko do odczytu.

Trzy fakty o środowisku, które decydują o pracy:

1. **Sieć jest potrzebna przy budowie.** Importy pakietów npm (`d3`, `Plot`, `duckdb-wasm`) Framework pobiera z
   `cdn.jsdelivr.net` do `src/.observablehq/cache`. Próba z wykresem `Plot.barY` zbudowała `dist/index.html` z 576 kB
   importów. Bez sieci `observable build` padnie.
2. **Kreator jest interaktywny.** `observable create` bez terminala kończy się `TTY initialization failed`
   (w potoku lub przez `script` także `unsettled top-level await`). Projekt zakłada się ręcznie: `src/index.md` i
   `observablehq.config.js`. Robi to `scripts/nowy-projekt.sh`.
3. **Część poleceń wysyła dane na zewnątrz.** `observable deploy` i `observable login` korzystają z chmury
   Observable; nie uruchamiaj ich bez zgody właściciela raportu i klienta.

`observable preview` uruchamia serwer: uruchamiaj go tylko w tle z `--port` powyżej 20000 na 127.0.0.1 i zatrzymaj
po pracy.

## 4. Struktura projektu

| Element | Rola |
|---|---|
| `observablehq.config.js` | konfiguracja: tytuł, katalog źródeł, motyw, `base` (sekcja 5.1) |
| `src/index.md` | strona główna: Markdown, bloki kodu JavaScript i wyrażenia `${…}` |
| `src/data/*.csv.py` | ładowarka danych: wynik jej standardowego wyjścia to plik `*.csv` |
| `src/data/*.csv` | zwykłe pliki danych czytane przez `FileAttachment` |
| `src/.observablehq/cache` | pamięć podręczna importów pobranych z sieci |
| `dist/` | statyczna strona po `observable build` |

## 5. Projekt bez kreatora

Strona `src/index.md` ma front matter, wykres Plot i podsumowanie z polskim formatem liczb:

````markdown
---
title: Sprzedaż
---
# Sprzedaż według miast

```js
const dane = FileAttachment("data/miasta.csv").csv({typed: true});
```

```js
Plot.plot({marginLeft: 80, x: {label: "Przychód (zł)"},
  marks: [Plot.barX(dane, {y: "miasto", x: "przychod", sort: {y: "-x"}})]})
```

Razem: ${d3.format(",.2f")(d3.sum(dane, d => d.przychod)).replace(/,/g, " ").replace(".", ",")} zł
````

Ładowarka `src/data/miasta.csv.py` wykonuje się przy budowie: wynik jej wyjścia to `miasta.csv`. Szablon ładowarki
z `assets/miasta.csv.py` sumuje kwoty z `zamowienia.csv` według miast. Budowa i podgląd:

```bash
observable build
observable preview --port 17012 --host 127.0.0.1
```

Sprawdzone w przeglądarce: słupki czterech miast i napis „Razem: 800 128,33 zł” (polski format przez `d3.format` i
zamiany).

### 5.1. Plik observablehq.config.js

Plik eksportuje obiekt konfiguracji. Minimalny działa z dwiema opcjami (`title`, `root`). Pozostałe opcje i ich
wartości domyślne (z pliku wygenerowanego przez kreator Frameworka, próba z 1 października 2026):

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `title` | tytuł w pasku bocznym i tytułach stron | brak |
| `pages` | strony i sekcje paska bocznego; bez niej strony są w kolejności alfabetycznej | wszystkie strony |
| `head` | treść dodawana do nagłówka strony, na przykład ikona | brak |
| `root` | katalog źródeł | `src` |
| `theme` | motyw, na przykład `light`, `dark`, `slate` | `default` |
| `header` | HTML w nagłówku | pusty |
| `footer` | HTML w stopce | „Built with Observable.” |
| `sidebar` | czy pokazywać pasek boczny | `true` |
| `toc` | czy pokazywać spis treści strony | `true` |
| `pager` | linki poprzednia i następna w stopce | `true` |
| `output` | katalog wyjściowy budowy | `dist` |
| `search` | wyszukiwarka | `true` |
| `linkify` | zamiana adresów URL w Markdown na linki | `true` |
| `typographer` | inteligentne cudzysłowy i inne poprawki typograficzne | `false` |
| `preserveExtension` | zachowuje `.html` w adresach | `false` |
| `preserveIndex` | zachowuje `/index` w adresach | `false` |
| `base` | ścieżka bazowa przy hostowaniu pod podkatalogiem | `/` |

Raport dla klienta powinien mieć ustawione `title` i `footer` (źródło danych, okres), a w `pages` warto wpisać strony
jawnie, żeby kolejność nie zależała od nazw plików.

### 5.2. Hostowanie i ścieżka bazowa

- Katalog `dist/` wystaw na dowolnym serwerze statycznym (`caddy file-server`, hosting plików). Lokalny podgląd gotowego
  wyniku: `python3 -m http.server PORT --bind 127.0.0.1` w tym katalogu; zatrzymanie po PID.
- Przy ścieżce bazowej innej niż `/` (na przykład `/raporty/`) ustaw w konfiguracji `base: "/raporty/"`. Bez tego
  linki i dane się nie załadują.
- Osie wykresów Plot mają separatory angielskie; użyj `tickFormat` z tą samą funkcją formatującą, co w tekście.

### 5.3. Aktualizacja raportu

Odświeżenie danych to ponowne `observable build` w harmonogramie i atomowa podmiana katalogu: nowy katalog z budową i
przełączenie dowiązania. Ładowarki wykonują się przy każdej budowie, więc nie ma osobnego kroku przygotowania źródeł.
Przy zadaniu cyklicznym zapisuj log budowy i sprawdzaj kod wyjścia oraz obecność `dist/index.html`.

## 6. Ładowarki danych

Ładowarka to plik w `src/` o nazwie wyniku z dopiskiem języka. Może być napisana w Pythonie, R, SQL (DuckDB) albo
powłoce; uruchamia ją interpreter z `PATH`. Dla `pandas` użyj `#!/usr/bin/env python-dane` i pliku wykonywalnego albo
przygotuj CSV wcześniej.

Zasady ładowarek:

- wynik trafia na standardowe wyjście, a błąd kończy się komunikatem i kodem różnym od zera;
- agregacja odbywa się w ładowarce: do przeglądarki powinny trafiać dane zagregowane, nie surowe rekordy;
- szablon z paczki sprawdza obecność kolumn i poprawność kwot, zanim cokolwiek wypisze.

## 7. Liczby po polsku

Osie Plot mają separatory angielskie (`50,000`). W tekście używaj wyrażenia
`d3.format(",.2f")(x).replace(/,/g, " ").replace(".", ",")`, a w osiach tej samej funkcji w `tickFormat`, jeśli ma być
spójnie. Wzorzec zapisu i kontrolę liczb daje `scripts/format-pl.py` (na przykład 800128.33 daje `800 128,33 zł`).
Raport ma zawierać okres w tytule, jednostkę przy liczbach i źródło danych w stopce.

## 8. Procedura pracy od zlecenia do raportu

1. Ustal odbiorcę, okres i pytania, na które raport ma odpowiadać.
2. Przygotuj dane: ładowarka w Pythonie albo gotowy CSV; agreguj, zanim dane trafią do przeglądarki.
3. Załóż projekt: `bash $SKILL_DIR/scripts/nowy-projekt.sh KATALOG "Tytuł" dane.csv`.
4. Uruchom `observable build` w katalogu projektu (potrzebna sieć) i sprawdź, że `dist/index.html` powstał.
5. Obejrzyj wynik w przeglądarce (`wdio` robi zrzut): wykresy, formaty liczb, brak błędów w konsoli.
6. Ustaw ścieżkę bazową `base`, jeśli raport trafi pod podkatalog.
7. Przekaż klientowi katalog `dist/` z instrukcją hostowania i datą danych.
8. Zapisz w raporcie z pracy: źródła, okres danych, polecenie budowy i wynik kontroli.

## 9. Przepisy

Przepisy uruchamiane nie wymagają sieci. Budowa strony (`observable build`) pobiera importy z internetu, dlatego jest
przepisem bez uruchomienia.

**Przepis 1. Wersja programu**

```bash przepis
observable --version
# opcja-spoza-pomocy: --version — test działania z rejestru programu
# oczekiwane: 1.13.4
```

**Przepis 2. Projekt bez kreatora**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' 'Łódź,250.5' 'Opole,50' 'Łódź,100' 'Kraków,75' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Sprzedaż Danaco" zamowienia.csv
test -s raport/src/index.md && test -s raport/observablehq.config.js && test -s raport/src/data/miasta.csv.py && echo struktura-ok
# oczekiwane: projekt-gotowy
# oczekiwane: struktura-ok
```

Skrypt zakłada `observablehq.config.js`, stronę `src/index.md` i ładowarkę oraz kopiuje dane do
`src/data/zamowienia.csv`.

**Przepis 3. Konfiguracja projektu**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Sprzedaż Danaco" zamowienia.csv
cat raport/observablehq.config.js
# oczekiwane: title: "Sprzedaż Danaco"
# oczekiwane: root: "src"
```

**Przepis 4. Ładowarka: agregacja według miast**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' 'Łódź,250.5' 'Opole,50' 'Łódź,100' 'Kraków,75' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Sprzedaż" zamowienia.csv
python3 raport/src/data/miasta.csv.py
# oczekiwane: miasto,przychod
# oczekiwane: Łódź,350.50
# oczekiwane: Opole,150.00
# oczekiwane: Kraków,75.00
```

Wynik jest posortowany malejąco po przychodzie, a przy remisie po nazwie miasta.

**Przepis 5. Ścieżka bazowa przy hostowaniu pod podkatalogiem**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Raport" zamowienia.csv /raporty/
grep base raport/observablehq.config.js
# oczekiwane: base: "/raporty/"
```

Bez opcji `base` linki i dane nie załadują się pod podkatalogiem.

**Przepis 6. Istniejący katalog nie jest nadpisywany**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' > zamowienia.csv
mkdir raport
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Raport" zamowienia.csv 2>&1; echo kod=$?
# oczekiwane: katalog juz istnieje
# oczekiwane: kod=2
```

**Przepis 7. Ładowarka odrzuca plik bez wymaganych kolumn**

```bash przepis
cp $SKILL_DIR/assets/miasta.csv.py .
printf '%s\n' 'a,b' '1,2' > zamowienia.csv
python3 miasta.csv.py 2>&1; echo kod=$?
# oczekiwane: brakuje kolumn: miasto, kwota
# oczekiwane: kod=1
```

**Przepis 8. Ładowarka odrzuca kwotę, która nie jest liczbą**

```bash przepis
cp $SKILL_DIR/assets/miasta.csv.py .
printf '%s\n' 'miasto,kwota' 'Opole,abc' > zamowienia.csv
python3 miasta.csv.py 2>&1; echo kod=$?
# oczekiwane: kwota nie jest liczbą: abc
# oczekiwane: kod=1
```

**Przepis 9. Liczby po polsku**

```bash przepis
python3 $SKILL_DIR/scripts/format-pl.py 800128.33 --jednostka zł
# oczekiwane: 800 128,33 zł
```

To ten sam wynik, który wyrażenie `d3.format` z zamianami daje na stronie.

**Przepis 10. Tytuł z cudzysłowem jest odrzucany**

```bash przepis
printf '%s\n' 'miasto,kwota' 'Opole,100' > zamowienia.csv
bash $SKILL_DIR/scripts/nowy-projekt.sh raport 'Raport "tajny"' zamowienia.csv 2>&1; echo kod=$?
# oczekiwane: tytul nie moze zawierac cudzyslowu
# oczekiwane: kod=2
```

Cudzysłów w tytule zepsułby plik `observablehq.config.js`, więc skrypt odmawia, zanim cokolwiek zapisze.

**Przepis 11. Brak pliku danych**

```bash przepis
bash $SKILL_DIR/scripts/nowy-projekt.sh raport "Raport" nie-ma.csv 2>&1; echo kod=$?
# oczekiwane: brak pliku danych
# oczekiwane: kod=2
test ! -e raport && echo nic-nie-zalozono
```

**Przepis 12. Pusty plik danych w ładowarce**

```bash przepis
cp $SKILL_DIR/assets/miasta.csv.py .
printf '%s\n' 'miasto,kwota' > zamowienia.csv
python3 miasta.csv.py 2>&1; echo kod=$?
# oczekiwane: nie zawiera danych
# oczekiwane: kod=1
```

**Przepis 13. Remis przychodów rozstrzyga nazwa miasta**

```bash przepis
cp $SKILL_DIR/assets/miasta.csv.py .
printf '%s\n' 'miasto,kwota' 'Zabrze,100' 'Opole,100' 'Kraków,300' > zamowienia.csv
python3 miasta.csv.py
# oczekiwane: Kraków,300.00
# oczekiwane: Opole,100.00
```

Kolejność wierszy: Kraków (najwyższy przychód), potem Opole przed Zabrzem przy równych przychodach.

**Przepis 14. Kilka liczb ze standardowego wejścia**

```bash przepis
printf '%s\n' 1234.5 0 9876543.219 | python3 $SKILL_DIR/scripts/format-pl.py --jednostka zł
# oczekiwane: 1 234,50 zł
# oczekiwane: 9 876 543,22 zł
```

**Przepis 15. Budowa strony**

```bash przepis-bez-uruchomienia
# powód: build pobiera importy (Plot, D3) z cdn.jsdelivr.net, więc wymaga sieci
cd raport && observable build
```

Wynik sprawdzony na stronie z jednym wykresem: `dist/index.html` w 4,5 s. Po budowie sprawdź `test -s dist/index.html`.

**Przepis 16. Podgląd na żywo**

```bash przepis-bez-uruchomienia
# powód: uruchamia serwer HTTP i wymaga sieci przy budowie importów
cd raport && observable preview --port 17012 --host 127.0.0.1
```

Serwer zatrzymaj po PID po zakończeniu pracy.

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `observable build` kończy się błędem pobierania | brak sieci do `cdn.jsdelivr.net` | zapewnij dostęp do sieci przez pośrednika; zbuduj ponownie |
| `observable create` wisi albo `TTY initialization failed` | kreator wymaga terminala | `scripts/nowy-projekt.sh` |
| `unsettled top-level await` | kreator w potoku | ten sam skrypt |
| po wystawieniu pod podkatalogiem brak danych | brak ścieżki bazowej | `base: "/podkatalog/"` w konfiguracji |
| liczby `50,000` na osi | format angielski w Plot | `tickFormat` z polską funkcją formatującą |
| ładowarka nie tworzy pliku | błąd w ładowarce lub zły interpreter | uruchom ją ręcznie (`python3 plik.csv.py`) i czytaj komunikat |
| port 3000 zajęty | domyślny port podglądu | `--port` powyżej 20000 |
| dane klienta w `dist/` | surowe rekordy w raporcie | agreguj w ładowarce, usuń kolumny poufne |
| `deploy` lub `login` pyta o konto | polecenia chmury Observable | nie uruchamiaj bez zgody właściciela |

### 10.1. Czego nie robić

- Nie uruchamiaj `observable deploy` ani `observable login` bez zgody właściciela raportu i klienta.
- Nie zostawiaj uruchomionego `observable preview` po zakończeniu pracy ani na domyślnym porcie 3000.
- Nie wkładaj surowych danych osobowych do `src/data`: wszystko z `dist/` może pobrać każdy odbiorca.
- Nie zakładaj, że budowa działa offline: importy z `cdn.jsdelivr.net` wymagają sieci.
- Nie polegaj na `observable create` w skryptach: jest interaktywny.
- Nie pomijaj ścieżki bazowej przy hostowaniu pod podkatalogiem.
- Nie ufaj formatom liczb Plot bez sprawdzenia: domyślne separatory są angielskie.

### 10.2. Jakość raportu dla odbiorcy

1. Tytuł niesie temat i okres, a stopka źródło danych i datę wygenerowania.
2. Każdy wykres ma opisane osie z jednostką; wartości w tekście są po polsku.
3. Liczba kategorii na wykresie jest czytelna; nazwy dłuższe układaj poziomo (`Plot.barX`).
4. Strona ładuje się szybko, bo dane są zagregowane w ładowarce, a nie w przeglądarce.
5. Kolejność stron w pasku bocznym jest jawna (`pages`), a nie przypadkowa.
6. Raport otwiera się z katalogu `dist/` na zwykłym serwerze statycznym, także pod podkatalogiem.
7. W raporcie nie ma komunikatów deweloperskich ani tekstu zastępczego.

### 10.3. Dodatkowe pytania

**Czy mogę użyć DuckDB w przeglądarce?**
Tak, `duckdb-wasm` jest jednym z importów pobieranych przy budowie z `cdn.jsdelivr.net`. Ładowarka SQL (DuckDB) może
też przygotować dane przy budowie.

**Jak sprawdzić, że ładowarka działa, zanim zbuduję całość?**
Uruchom ją jak zwykły skrypt, na przykład `python3 src/data/miasta.csv.py`, i obejrzyj wyjście.

**Dlaczego strona pod podkatalogiem nie wczytuje danych?**
Brakuje opcji `base` w `observablehq.config.js` (sekcja 5.2).

**Jak zmienić katalog wyjściowy?**
Opcją `output` w konfiguracji; domyślnie `dist`.

## 11. Weryfikacja przed oddaniem

1. `observable build` kończy się kodem 0, a `dist/index.html` istnieje.
2. Ładowarki uruchomione ręcznie dają oczekiwane wiersze (liczba miast, suma kontrolna).
3. Każda strona obejrzana w przeglądarce: wykresy, formaty liczb, brak błędów w konsoli.
4. W `dist/` brak danych poufnych; rozmiar sensowny.
5. Ścieżka bazowa ustawiona, jeśli raport trafi pod podkatalog.
6. Serwer podglądu zatrzymany.

## 12. Pytania, które padają najczęściej

**Kiedy `observable`, a kiedy `evidence-nowy`?**
`evidence-nowy`, gdy autor zna SQL i wystarczą typowe wykresy, tabele i filtr. `observable`, gdy wizualizacja jest
nietypowa albo dane przygotowuje skrypt.

**Czy raport ma dane na żywo?**
Nie. To strona statyczna; odświeżasz ją przez ponowne `observable build` i podmianę katalogu.

**Czy potrzebuję `npm install`?**
Nie w projekcie. Nakładka `observable` używa środowiska z `/danaco-nexus/danaco-programs/web/observable-framework/srodowisko`.

**Czy mogę użyć Pythona do przygotowania danych?**
Tak, w ładowarce `*.csv.py`. Dla `pandas` użyj `#!/usr/bin/env python-dane` albo przygotuj CSV wcześniej.

**Gdzie hostować wynik?**
Katalog `dist/` na dowolnym serwerze statycznym, na przykład `caddy file-server`; lokalnie
`python3 -m http.server`.

## 13. Łączenie z innymi programami

- `duckdb`, `python-dane`: przygotowanie i agregacja danych przed raportem.
- `wdio`: zrzuty stron do kontroli i porównań (skill `regresja-wizualna-obrazow`).
- `metabase`: gdy potrzebne logowanie i dane na żywo.
- `caddy`: hostowanie statyczne z HTTPS.
- `evidence-nowy`: raporty oparte na SQL.

## 14. Licencja programu

Observable Framework: ISC. Observable Plot i D3: ISC. DuckDB-WASM: MIT. Licencje programów nie obejmują
wygenerowanych raportów ani danych klienta, które pozostają jego własnością.

## 15. Pliki paczki

- `references/konfiguracja-i-hostowanie.md` — sięgnij przy pisaniu ładowarek w różnych językach, błędach budowy z powodu sieci i pamięci podręcznej importów, podglądzie na żywo oraz przy poleceniach wysyłających dane do chmury.
- `scripts/nowy-projekt.sh` — zakłada projekt bez kreatora z konfiguracją, stroną i ładowarką; użyj go zamiast `observable create`.
- `scripts/format-pl.py` — formatuje liczby po polsku; użyj do kontroli zapisu kwot.
- `assets/miasta.csv.py` — szablon ładowarki danych sumującej kwoty według miast; skrypt `nowy-projekt.sh` kopiuje go do projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `observable` · danaco-id-0156 · plik `SKILL.md`
