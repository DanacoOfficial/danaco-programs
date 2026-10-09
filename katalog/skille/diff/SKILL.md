---
name: diff
description: "GNU diff 3.12 (diffutils) porównuje pliki albo całe katalogi wiersz po wierszu: -u daje łatkę unified dla patch i git apply, -r porównuje katalogi, -N obejmuje nowe i usunięte pliki, -q mówi tylko, czy się różnią, --strip-trailing-cr i -w ignorują końce wierszy i białe znaki. Sięgaj po ten skill, gdy zlecenie brzmi: pokaż różnice między dwiema wersjami pliku, zrób łatkę z dwóch katalogów projektu, sprawdź czy dwa pliki lub katalogi są identyczne, porównaj wynik programu z oczekiwanym wzorcem, zastosuj lub cofnij łatkę. Zmianę kodu według składni pokazuje difft, czytelny podgląd diffu git to delta, a porównanie w repozytorium to git diff."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program diff (GNU diffutils): GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie diff; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0689
  program: diff
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.12"
---

# diff — porównywanie plików i katalogów, łatki

## 1. Do czego służy i kiedy go użyć

`diff` (GNU diffutils 3.12) porównuje dwa pliki wiersz po wierszu albo dwa katalogi plik po pliku i wypisuje różnice.
Wynik w formacie unified (`-u`) przyjmują `patch` i `git apply`, więc to podstawowe narzędzie do przenoszenia zmian
między kopiami projektu.

Użyj `diff`, gdy:

- trzeba pokazać różnice między dwiema wersjami pliku (unified diff);
- trzeba zrobić łatkę z dwóch katalogów projektu (`diff -ruN`);
- trzeba sprawdzić, czy dwa pliki albo katalogi są identyczne (`diff -q`, kod wyjścia);
- trzeba porównać wynik programu z wzorcem oczekiwanym (test regresji);
- trzeba zastosować, sprawdzić albo cofnąć cudzą łatkę (`patch`, `git apply`).

Mocne strony: jest wszędzie, daje przewidywalne kody wyjścia, obsługuje całe drzewa katalogów i tworzy łatki w formacie,
który rozumieją wszystkie narzędzia.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| zmiana w kodzie według składni (przesunięcia, zmiany nazw) | `difft` |
| czytelny, kolorowy podgląd diffu git | `delta` |
| porównanie w repozytorium, historia, gałęzie | `git diff` |
| zastosowanie łatki na plikach | `patch` albo `git apply` |
| równość dwóch plików binarnych bajt po bajcie | `cmp` |
| porównanie dwóch posortowanych list (co doszło, co zniknęło) | `comm` |
| porównanie danych tabelarycznych według kolumn | `duckdb`, `mlr` lub `qsv` |

Reguła: `diff` porównuje wiersze tekstu. Gdy ważniejsza jest struktura (składnia kodu, kolumny CSV, drzewo JSON),
sięgnij po narzędzie, które ją zna.

## 3. Instalacja, ścieżki i wersja

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/diff` |
| wersja | GNU diffutils 3.12 |
| test działania | `diff --version >/dev/null 2>&1` |
| lokalizacja komunikatów | `LANG=pl_PL.UTF-8`: komunikaty są tłumaczone na polski |

Program działa lokalnie, bez sieci i bez limitów. Zapis wyników kieruj do katalogu roboczego lub projektu; `/danaco-nexus/danaco-programs`
jest tylko do odczytu. Wersję GNU diff zapewnia pakiet diffutils: sprawdza ją `diff --version`.

Uwaga o komunikatach: w locale `pl_PL.UTF-8` komunikaty typu „Files a and b differ” są tłumaczone, a skrypt szukający
angielskiego tekstu przestaje działać. W skryptach ustaw `LC_ALL=C` przed `diff`, albo opieraj się na kodzie wyjścia,
który nie zależy od locale.

## 4. Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | brak różnic |
| 1 | różnice istnieją (to nie jest błąd) |
| 2 | błąd: brak pliku, brak uprawnień, zła opcja |

Konsekwencje:

- W skrypcie z `set -e` kod 1 przerwie skrypt. Dopisz `|| true` albo sprawdzaj kod jawnie:
  `diff a b > /dev/null; kod=$?; [ "$kod" -le 1 ] || exit "$kod"`.
- W potoku z `set -o pipefail` kod 1 z `diff` staje się kodem potoku. Rozróżniaj 1 od 2.
- Test „czy identyczne” to `diff -q a b > /dev/null && echo identyczne`.
- Przy wyjściu ucinanym przez `| head` pod `pipefail` może pojawić się kod 141 (SIGPIPE): `head` zamknął wejście.
  Zaakceptuj go jawnie albo zapisz wynik do pliku i ucinaj plik.

## 5. Format unified w pigułce

Format unified (`-u`) wygląda tak:

```
--- a.txt	2026-10-07 10:00:00.000000000 +0200
+++ b.txt	2026-10-07 10:00:00.000000000 +0200
@@ -1,3 +1,3 @@
 alfa
-beta
+BETA
 gamma
```

- Wiersze `---` i `+++` wskazują stary i nowy plik wraz z czasem modyfikacji.
- Nagłówek `@@ -1,3 +1,3 @@` oznacza blok: w starym pliku od wiersza 1 po 3 wiersze, w nowym tak samo.
- Wiersz ze spacją na początku to kontekst, `-` to wiersz usunięty, `+` to wiersz dodany.
- Domyślnie diff dodaje 3 wiersze kontekstu; `-U N` zmienia tę liczbę.
- `\ No newline at end of file` informuje, że poprzedni wiersz nie kończy się znakiem nowej linii.

Pozostałe formaty (normalny, kontekstowy, dwie kolumny, `ed`, dyrektywy preprocesora): `references/formaty-wyjscia.md`.

## 6. Opcje

### 6.1. Wybór formatu

| Opcja | Format |
|---|---|
| bez opcji, `--normal` | normalny (`2c2`, `<`, `>`) |
| `-u`, `-U N` | unified z N wierszami kontekstu |
| `-c`, `-C N` | kontekstowy |
| `-y`, `--side-by-side` | dwie kolumny; `-W N` ustawia szerokość |
| `--suppress-common-lines` | w trybie dwóch kolumn pomija wiersze wspólne |
| `-e` | skrypt dla edytora `ed` |
| `-D NAZWA` | połączony plik z dyrektywami `#ifdef` |
| `--label NAZWA` | zastępuje nazwę pliku i datę w nagłówku (podawane dwa razy) |

### 6.2. Ignorowanie różnic

| Opcja | Ignoruje |
|---|---|
| `-i` | różnice wielkości liter |
| `-w` | wszystkie białe znaki |
| `-b` | zmiany ilości białych znaków |
| `-B` | różnice w pustych wierszach |
| `-Z` | białe znaki na końcu wiersza |
| `-E` | różnice w rozwinięciu tabulatorów |
| `--strip-trailing-cr` | znak powrotu karetki (CR) na końcu wiersza, czyli różnicę CRLF i LF |
| `-I RE` | zmiany, w których wszystkie zmienione wiersze pasują do wyrażenia regularnego |

### 6.3. Katalogi

| Opcja | Działanie |
|---|---|
| `-r` | rekurencyjnie |
| `-N` | brakujący plik traktuje jako pusty; dzięki temu nowe i usunięte pliki trafiają do łatki |
| `-x WZORZEC` | pomija pasujące nazwy (powtarzalne) |
| `-X PLIK` | wzorce do pominięcia czytane z pliku |
| `--no-dereference` | nie śledzi dowiązań symbolicznych |

### 6.4. Raport i diagnostyka

| Opcja | Działanie |
|---|---|
| `-q`, `--brief` | tylko informacja, czy pliki się różnią |
| `-s`, `--report-identical-files` | wypisuje komunikat także dla plików identycznych |
| `-a`, `--text` | traktuje pliki jako tekst nawet wtedy, gdy wyglądają na binarne |
| `-p` | w plikach C pokazuje funkcję, w której jest zmiana |
| `--color` | koloruje wynik |
| `-d` | szuka mniejszego zestawu zmian (wolniej) |
| `--speed-large-files` | przyspiesza porównanie bardzo dużych plików kosztem dokładności |
| `--version` | wersja programu |

Pełne opisy opcji dla katalogów i łatek: `references/lataki-i-katalogi.md`.

## 7. Przepisy

Wszystkie przepisy działają w pustym katalogu i tworzą dane wejściowe sami. Tam, gdzie sprawdzamy angielski komunikat,
dodajemy `LC_ALL=C`, bo domyślne locale tłumaczy komunikaty na polski.

**Przepis 1. Różnice w formacie unified**

```bash przepis
printf '%s\n' alfa beta gamma > a.txt
printf '%s\n' alfa BETA gamma > b.txt
diff -u a.txt b.txt || true
# oczekiwane: @@ -1,3 +1,3 @@
# oczekiwane: -beta
# oczekiwane: +BETA
```

Blok obejmuje 3 wiersze w obu plikach. Wiersz `beta` został usunięty, a `BETA` dodany. Kod wyjścia 1 oznacza różnice,
dlatego dopisano `|| true`.

**Przepis 2. Format normalny**

```bash przepis
printf '%s\n' alfa beta gamma > a.txt
printf '%s\n' alfa BETA gamma > b.txt
diff a.txt b.txt || true
# oczekiwane: 2c2
```

Wiersz 2 pierwszego pliku został zmieniony na wiersz 2 drugiego.

**Przepis 3. Kody wyjścia: różnice, identyczność i błąd**

```bash przepis
printf '%s\n' alfa beta gamma > a.txt
printf '%s\n' alfa BETA gamma > b.txt
cp a.txt a2.txt
diff -q a.txt b.txt > /dev/null; echo rozne=$?
diff -q a.txt a2.txt > /dev/null; echo identyczne=$?
diff a.txt nie-ma.txt > /dev/null 2>&1; echo blad=$?
# oczekiwane: rozne=1
# oczekiwane: identyczne=0
# oczekiwane: blad=2
```

**Przepis 4. Raport o różnicy i o identyczności**

```bash przepis
printf '%s\n' alfa beta gamma > a.txt
printf '%s\n' alfa BETA gamma > b.txt
cp a.txt a2.txt
LC_ALL=C diff -q a.txt b.txt || true
LC_ALL=C diff -s a.txt a2.txt
# oczekiwane: Files a.txt and b.txt differ
# oczekiwane: Files a.txt and a2.txt are identical
```

**Przepis 5. Etykiety zamiast nazw i dat (łatka powtarzalna)**

```bash przepis
printf '%s\n' alfa beta gamma > a.txt
printf '%s\n' alfa BETA gamma > b.txt
diff -u --label stare --label nowe a.txt b.txt || true
# oczekiwane: --- stare
# oczekiwane: +++ nowe
```

Dzięki `--label` nagłówek nie zawiera nazw plików ani czasów modyfikacji, więc dwie łatki z tej samej zmiany są
identyczne.

**Przepis 6. Bez kontekstu: nagłówek jednowierszowego bloku**

```bash przepis
printf '%s\n' alfa beta gamma > a.txt
printf '%s\n' alfa BETA gamma > b.txt
diff -U0 a.txt b.txt || true
# oczekiwane: @@ -2 +2 @@
```

Gdy blok ma jeden wiersz, długość w nagłówku jest pomijana. Łatka bez kontekstu jest krucha, więc `patch` stosuje ją
mniej niezawodnie niż domyślną z trzema wierszami kontekstu.

**Przepis 7. Porównanie katalogów: nowe pliki tylko z opcją -N**

```bash przepis
mkdir -p stary/src nowy/src
printf '%s\n' 'x=1' 'y=2' > stary/src/a.conf
printf '%s\n' 'x=1' 'y=3' > nowy/src/a.conf
printf '%s\n' 'nowy plik' > nowy/src/b.conf
LC_ALL=C diff -ru stary nowy | grep -c '^Only in' || true
diff -ruN stary nowy > zmiany.patch || true
grep -c '^+++ ' zmiany.patch
# oczekiwane: 1
# oczekiwane: 2
```

Bez `-N` nowy plik `b.conf` jest zgłoszony jako „Only in nowy/src” i nie trafia do łatki (jeden wiersz „Only in”).
Z `-N` łatka zawiera oba pliki (dwa nagłówki `+++`).

**Przepis 8. Lista plików tylko po jednej stronie**

```bash przepis
mkdir -p stary/src nowy/src
printf '%s\n' 'x=1' > stary/src/a.conf
printf '%s\n' 'x=1' > nowy/src/a.conf
printf '%s\n' 'nowy plik' > nowy/src/b.conf
LC_ALL=C diff -rq stary nowy || true
# oczekiwane: Only in nowy/src: b.conf
```

**Przepis 9. Zastosowanie łatki i dowód identyczności**

```bash przepis
mkdir -p stary/src nowy/src
printf '%s\n' 'x=1' 'y=2' > stary/src/a.conf
printf '%s\n' 'x=1' 'y=3' > nowy/src/a.conf
printf '%s\n' 'nowy plik' > nowy/src/b.conf
diff -ruN stary nowy > zmiany.patch || true
(cd stary && patch -p1 -s < ../zmiany.patch)
diff -r stary nowy && echo identyczne
# oczekiwane: identyczne
```

Opcja `-p1` zdejmuje pierwszy człon ścieżki (`stary/`). Po zastosowaniu łatki katalog `stary` ma te same pliki co `nowy`.

**Przepis 10. Łatka sprawdzona na kopii skryptem paczki**

```bash przepis
mkdir -p stary/src nowy/src
printf '%s\n' 'x=1' 'y=2' > stary/src/a.conf
printf '%s\n' 'x=1' 'y=3' > nowy/src/a.conf
printf '%s\n' 'nowy plik' > nowy/src/b.conf
printf '%s\n' 'log' > nowy/src/debug.log
bash $SKILL_DIR/scripts/zrob-latke.sh stary nowy zmiany.patch '*.log'
grep -c 'debug.log' zmiany.patch || true
# oczekiwane: latka-poprawna
# oczekiwane: 0
```

Skrypt tworzy łatkę z wykluczeniem `*.log`, stosuje ją na kopii katalogu `stary` i porównuje wynik z `nowy`. Plik
`debug.log` nie trafia do łatki.

**Przepis 11. Raport różnic dwóch drzew**

```bash przepis
mkdir -p stary/src nowy/src
printf '%s\n' 'x=1' 'y=2' > stary/src/a.conf
printf '%s\n' 'x=1' 'y=3' > nowy/src/a.conf
printf '%s\n' 'nowy plik' > nowy/src/b.conf
bash $SKILL_DIR/scripts/raport-roznic.sh stary nowy
# oczekiwane: tylko-w-pierwszym=0 tylko-w-drugim=1 rozne=1
```

**Przepis 12. Końce wierszy CRLF**

```bash przepis
printf 'a\r\nb\r\n' > crlf.txt
printf 'a\nb\n' > lf.txt
diff -q crlf.txt lf.txt > /dev/null; echo bez=$?
diff -q --strip-trailing-cr crlf.txt lf.txt > /dev/null; echo z=$?
# oczekiwane: bez=1
# oczekiwane: z=0
```

Pliki z Windows różnią się w każdym wierszu. `--strip-trailing-cr` ignoruje powrót karetki na końcu wiersza.

**Przepis 13. Białe znaki**

```bash przepis
printf 'a  b\n' > s1.txt
printf 'a b\n' > s2.txt
diff -q s1.txt s2.txt > /dev/null; echo bez=$?
diff -w s1.txt s2.txt > /dev/null; echo z_w=$?
# oczekiwane: bez=1
# oczekiwane: z_w=0
```

**Przepis 14. Wykluczenia przy porównaniu katalogów**

```bash przepis
mkdir d1 d2
echo 1 > d1/x.log; echo 2 > d2/x.log
echo takie-samo > d1/f; echo takie-samo > d2/f
diff -rq d1 d2 > /dev/null; echo bez=$?
diff -rq -x '*.log' d1 d2; echo z_x=$?
# oczekiwane: bez=1
# oczekiwane: z_x=0
```

**Przepis 15. Test regresji: wynik programu względem wzorca**

```bash przepis
printf '%s\n' a b > oczekiwany.txt
diff -u oczekiwany.txt <(printf '%s\n' a b) && echo ZGODNE
# oczekiwane: ZGODNE
```

Podstawienie procesu `<(...)` porównuje wynik polecenia z plikiem wzorcowym bez pliku pośredniego. Przepis wymaga basha.

**Przepis 16. Pułapka set -e: kod 1 przerywa skrypt**

```bash przepis
printf '%s\n' alfa beta gamma > a.txt
printf '%s\n' alfa BETA gamma > b.txt
bash -c 'set -e; diff a.txt b.txt > /dev/null; echo dalej'; echo bez_true=$?
bash -c 'set -e; diff a.txt b.txt > /dev/null || true; echo dalej'
# oczekiwane: bez_true=1
# oczekiwane: dalej
```

**Przepis 17. Wersja programu**

```bash przepis
diff --version | head -n 1
# oczekiwane: 3.12
```

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt z `set -e` kończy się po `diff` | kod 1 oznacza różnice | `|| true` albo jawna obsługa kodu (2 to błąd) |
| łatka z katalogów pomija nowe pliki | brak `-N` | `diff -ruN` |
| `diff -r` pisze „Only in …” zamiast łatki | brak `-N` | `-N`, jeśli chcesz łatkę; bez niego to raport |
| każdy wiersz pliku z Windows różni się | końce wierszy CRLF | `--strip-trailing-cr` |
| różnice tylko w odstępach | tabulatory i spacje | `-w`, `-b` lub `-Z` |
| skrypt nie znajduje „Files … differ” | locale `pl_PL` tłumaczy komunikaty | `LC_ALL=C diff` |
| `patch` zgłasza „can't find file to patch” | zły `-p` | policz człony prefiksu; `-p1` dla `stary/…` |
| łatka różni się przy każdym uruchomieniu | daty w nagłówkach | `--label` |
| łatka z `-U0` nie stosuje się | brak kontekstu | domyślne 3 wiersze kontekstu |
| nieoczekiwane pliki w łatce | katalogi generowane (`.git`, `node_modules`, logi) | `-x WZORZEC` |
| `Binary files … differ` | pliki binarne | `cmp`; `-a` tylko dla tekstu |
| kod 141 | SIGPIPE przy `| head` z `pipefail` | zapisz wynik do pliku, ucinaj plik |

### 8.1. Scenariusz: łatka dla klienta

1. Zrób kopię katalogu z wersją wyjściową pod nazwą `stary` i pracuj w katalogu `nowy` (nazwy bez ukośników).
2. Wprowadź zmiany w `nowy`. Katalogi generowane (`.git`, `node_modules`, logi, kompilaty) pomiń wykluczeniami.
3. Uruchom `bash $SKILL_DIR/scripts/zrob-latke.sh stary nowy zmiany.patch '*.log' node_modules`.
4. Skrypt wypisze `latka-poprawna`, jeśli łatka zastosowana na kopii `stary` odtwarza `nowy`.
5. Zajrzyj do łatki i sprawdź liczbę plików: `grep -c '^+++ ' zmiany.patch`.
6. Przekaż klientowi razem z instrukcją: `cd projekt && patch -p1 --dry-run < zmiany.patch`, a potem
   `patch -p1 < zmiany.patch`.
7. Zapisz w raporcie, które pliki zmieniono i jakie wzorce wykluczono.

### 8.2. Czego nie robić

- Nie ufaj rozmiarowi łatki jako miarze zmiany: dodane pliki i kontekst zwiększają ją bez znaczenia.
- Nie wysyłaj łatki wygenerowanej bez `-N`, jeśli w projekcie są nowe pliki.
- Nie stosuj cudzej łatki bez `--dry-run`.
- Nie porównuj plików z różnymi końcami wierszy bez `--strip-trailing-cr`, jeśli liczy się treść, a nie bajty.
- Nie czytaj komunikatów `diff` w locale polskim w skrypcie: używaj `LC_ALL=C` albo kodów wyjścia.
- Nie używaj `diff` do struktury kodu (`difft`) ani do historii (`git diff`).

### 8.3. Pytania, które padają najczęściej

**Czy kod 1 to błąd?**
Nie. Kod 1 oznacza, że różnice istnieją. Błąd to kod 2.

**Jak porównać dwa pliki, ignorując wielkość liter i odstępy?**
`diff -i -w a.txt b.txt`. Dla samych końców wierszy z Windows `--strip-trailing-cr`.

**Jak zobaczyć tylko nazwy plików, które się różnią?**
`diff -rq stary nowy`. Dla liczb: `scripts/raport-roznic.sh`.

**Czemu łatka nie ma nowego pliku?**
Brakuje `-N`. Bez niego `diff -r` zgłasza tylko „Only in …”.

**Jak odtworzyć stare wersje po zastosowaniu łatki?**
`patch -p1 -R < zmiany.patch` na tym samym katalogu, po `--dry-run`.

**Jak zrobić łatkę, która nie zmienia się przy każdym uruchomieniu?**
`diff -u --label stare --label nowe`, żeby nagłówki nie niosły dat.

## 9. Weryfikacja wyniku

1. Kod wyjścia: 0 brak różnic, 1 są różnice, 2 błąd. Nie myl 1 z błędem.
2. Łatkę sprawdź na kopii: `patch -p1 --dry-run < zmiany.patch`, a pełny dowód daje `scripts/zrob-latke.sh`.
3. Po zastosowaniu łatki `diff -rq stary nowy` powinien zwrócić kod 0.
4. Liczba plików w łatce: `grep -c '^+++ ' zmiany.patch` powinna odpowiadać liczbie zmienionych plików.
5. Wykluczenia: łatka nie zawiera katalogów generowanych ani logów.
6. Komunikaty czytane przez skrypt: zawsze `LC_ALL=C`.
7. Test regresji wyniku programu: `diff -u oczekiwany.txt <(polecenie)` kończy się kodem 0.

## 10. Łączenie z innymi programami

- `patch` i `git apply`: stosowanie, sprawdzanie (`--dry-run`, `--check`) i cofanie (`-R`) łatek.
- `difft`: różnice według składni kodu; `delta`: czytelny podgląd diffu git.
- `git diff`: porównanie w repozytorium; `diff` służy poza repozytorium albo do porównania katalogów.
- `comm`, `sort`, `uniq`: porównanie list; `sort` i `diff` w tym samym locale dają powtarzalny wynik.
- `cmp`, `sha256sum`: porównanie bajtowe i sumy kontrolne plików binarnych.
- `duckdb`, `mlr`, `qsv`: porównanie danych tabelarycznych według kolumn.

## 11. Licencja programu

GNU diffutils (diff, cmp, diff3, sdiff): GPL-3.0-or-later. Wolne oprogramowanie; użycie komercyjne jest dozwolone.
Licencja narzędzia nie obejmuje porównywanych plików ani wygenerowanych łatek.

## 12. Pliki paczki

- `references/formaty-wyjscia.md` — sięgnij, gdy trzeba dobrać format różnic do odbiorcy albo rozpoznać format cudzej łatki.
- `references/lataki-i-katalogi.md` — sięgnij przy porównywaniu drzew, robieniu, sprawdzaniu, stosowaniu i cofaniu łatek oraz przy doborze `-p`.
- `scripts/zrob-latke.sh` — tworzy łatkę z wykluczeniami i dowodzi na kopii, że odtwarza katalog docelowy.
- `scripts/raport-roznic.sh` — podsumowuje różnice dwóch katalogów trzema liczbami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `diff` · danaco-id-0689 · plik `SKILL.md`
