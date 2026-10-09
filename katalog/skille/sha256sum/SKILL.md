---
name: sha256sum
description: "sha256sum: liczy i sprawdza (-c) sumy SHA-256, uutils coreutils 0.10: weryfikacja pobranych wydań z plikiem SHA256SUMS (--ignore-missing), integralność kopii i manifest sum wyników. Dla bardzo dużych plików szybszy jest b3sum (BLAKE3). Sięgaj po ten skill przy zleceniach: weryfikacja pobranego pliku (checksum SHA-256), lista sum SHA-256 wyników do przekazania klientowi, sprawdź kopię po przeniesieniu, czy pliki się nie zmieniły, porównaj dwa katalogi, dlaczego sha256sum -c zgłasza brakujące pliki. Zgodność z sumami producenta sprawdzaj algorytmem, który on publikuje."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program sha256sum (uutils coreutils): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie sha256sum; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0338
  program: sha256sum
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.10"
---

# sha256sum — sumy kontrolne SHA-256

Polecenie `sha256sum` liczy skrót SHA-256 zawartości plików i sprawdza go względem listy (`-c`). Służy do
weryfikacji pobranych wydań (plik `SHA256SUMS` wydawcy), do dowodu integralności kopii po przeniesieniu i
do listy sum wyników zadania przekazywanej klientowi.

Najważniejsza wiedza: ścieżki w pliku sum są względne, więc `sha256sum -c` uruchamia się w tym samym
katalogu, w którym policzono sumy; plik sum z cudzego wydania zawiera nazwy wielu plików, więc potrzebuje
`--ignore-missing`; a suma pobrana z tego samego miejsca co plik wykrywa uszkodzenie, ale nie podmianę.

Na serwerze `sha256sum` pochodzi z uutils coreutils 0.10 (Rust). Ten plik jest rdzeniem paczki: mówi, kiedy
użyć `sha256sum`, jak go uruchamiać, jakie są pułapki i gdzie szukać szczegółów. Pliki tematyczne i
skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `sha256sum`

- Weryfikacja pobranego pliku (checksum SHA-256).
- Lista sum SHA-256 wyników do przekazania klientowi.
- Sprawdzenie kopii po przeniesieniu (`-c SHA256SUMS`).
- Dowód, że zestaw plików się nie zmienił (manifest).
- Porównanie dwóch katalogów po treści plików.

## 2. Kiedy inny program zamiast `sha256sum`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Szybka kontrola własnych dużych kopii | `b3sum` | BLAKE3 jest szybszy |
| Zgodność z sumą MD5 producenta | `md5sum` | algorytm, który producent publikuje |
| Drzewa z różnicami, wznowienie, zdalny host | `rsync` | synchronizacja, nie sumy |
| Metadane plików (prawa, czasy) | `stat` | suma nie obejmuje metadanych |
| Pobieranie plików | `curl`, `wget` | `sha256sum` tylko sprawdza |

Zgodność z sumami producenta sprawdzaj algorytmem, który on publikuje.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `sha256sum`, plik `/danaco-nexus/danaco-programs/bin/sha256sum` |
| Implementacja | uutils coreutils 0.10 |
| Dział | devops |
| Wywołanie | `sha256sum -c --ignore-missing SHA256SUMS` |
| Sprawdzenie działania | `echo -n abc \| sha256sum \| grep -q '^ba7816bf8f01cfea...'` |
| Powiązane | `b3sum`, `md5sum`, `wget`, `curl` |
| Serwer | tylko danaco-nexus |

Pliki sum i wyniki zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do
zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
echo -n abc | sha256sum
mkdir dane && echo test > dane/a.txt
bash $SKILL_DIR/scripts/zrob-manifest.sh dane SUMY.sha256
bash $SKILL_DIR/scripts/sprawdz-manifest.sh dane SUMY.sha256
```

Pierwsze polecenie wypisuje skrót `ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad`. Kolejne
tworzą katalog z plikiem, manifest sum i sprawdzają zgodność.

## 5. Opcje

| Opcja | Znaczenie |
|---|---|
| (brak) | liczy skrót plików z argumentów lub standardowego wejścia |
| `-c` | sprawdza sumy z podanego pliku |
| `--ignore-missing` | z `-c` pomija pliki z listy, których nie ma |
| `--quiet` | z `-c` wypisuje tylko niezgodne pliki |
| `--` | koniec opcji; chroni nazwy zaczynające się od `-` |

Wiersz wyniku: `<64 znaki>  <nazwa>` (dwie spacje). Kody wyjścia przy `-c`: 0, gdy wszystko zgodne; 1, gdy
są niezgodne lub brakujące pliki.

## 6. Trzy pułapki

1. **Ścieżki są względne.** `-c` uruchamiaj w tym samym katalogu, w którym policzono sumy. Z innego katalogu
   wszystkie pliki będą nieznalezione.
2. **Cudzy plik sum ma wiele nazw.** Bez `--ignore-missing` brakujące pliki dają błąd mimo poprawnych
   pobranych.
3. **Suma z tego samego miejsca co plik nie dowodzi autentyczności.** Kto podmieni plik, podmieni sumę. Weź
   sumę z niezależnego źródła.

Szczegóły: `references/manifest-i-weryfikacja.md` i `references/pobrane-wydania.md`.

## 7. Zmierzone zachowania

| Sytuacja | Wynik |
|---|---|
| `sha256sum a/sub/l.txt > S`, potem `sha256sum -c S` | `a/sub/l.txt: OK`, kod 0 |
| zmieniona treść pliku `1.txt` | `1.txt: FAILED`, `WARNING: 1 computed checksum did NOT match`, kod 1 |
| nazwa pliku ze spacją (`z spacją.txt`) | obsłużona poprawnie |
| skrót pustego wejścia | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

## 8. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/zrob-manifest.sh` | `KATALOG PLIK_MANIFESTU` | manifest sum wszystkich plików katalogu (ścieżki względne); odmawia zapisu manifestu wewnątrz katalogu |
| `scripts/sprawdz-manifest.sh` | `KATALOG PLIK_MANIFESTU [--ignore-missing]` | weryfikacja z `--quiet` w katalogu; wiersz `wynik: ...` |
| `scripts/porownaj-kopie.sh` | `ZRODLO KOPIA` | porównanie dwóch katalogów po sumach; kod 0 dla identycznych |

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR` wskazuje
katalog tej paczki.

### Przepis 1: test działania

```bash przepis
echo -n abc | sha256sum | grep -q '^ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad' && echo sha256-dziala
# oczekiwane: sha256-dziala
```

### Przepis 2: skrót pustego wejścia

```bash przepis
printf '' | sha256sum
# oczekiwane: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```

### Przepis 3: suma i sprawdzenie pojedynczego pliku

```bash przepis
mkdir -p a/sub && echo przyklad > a/sub/l.txt
sha256sum a/sub/l.txt > S
sha256sum -c S
echo "kod=$?"
# oczekiwane: a/sub/l.txt: OK
# oczekiwane: kod=0
```

### Przepis 4: plik sum zapisany ręcznie

Skrót tekstu `abc` zapisany w pliku sum zgadza się z plikiem `abc.txt`.

```bash przepis
printf 'abc' > abc.txt
printf 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  abc.txt\n' > S
sha256sum -c S
# oczekiwane: abc.txt: OK
```

### Przepis 5: zmiana pliku jest wykrywana

```bash przepis
mkdir dane && echo jeden > dane/1.txt && echo dwa > dane/2.txt
bash $SKILL_DIR/scripts/zrob-manifest.sh dane SUMY.sha256
echo zmiana >> dane/1.txt
bash $SKILL_DIR/scripts/sprawdz-manifest.sh dane SUMY.sha256 || echo "kod-$?"
# oczekiwane: 1.txt: FAILED
# oczekiwane: kod-1
```

### Przepis 6: manifest katalogu i weryfikacja bez zmian

```bash przepis
mkdir dane && echo jeden > dane/1.txt && echo dwa > dane/2.txt
bash $SKILL_DIR/scripts/zrob-manifest.sh dane SUMY.sha256
bash $SKILL_DIR/scripts/sprawdz-manifest.sh dane SUMY.sha256
# oczekiwane: manifest SUMY.sha256: 2 plików
# oczekiwane: wynik: wszystkie sumy zgodne
```

### Przepis 7: nazwa ze spacją

```bash przepis
mkdir dane && echo test > "dane/z spacją.txt"
bash $SKILL_DIR/scripts/zrob-manifest.sh dane SUMY.sha256
bash $SKILL_DIR/scripts/sprawdz-manifest.sh dane SUMY.sha256
# oczekiwane: wynik: wszystkie sumy zgodne
```

### Przepis 8: cudzy plik sum i --ignore-missing

Lista zawiera dwa pliki, ale pobrano tylko jeden. Bez opcji `-c` kończy się błędem, z opcją sprawdza obecny
plik.

```bash przepis
printf 'abc' > obecny.bin
printf 'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  obecny.bin\n' > SHA256SUMS
printf 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  nieobecny.bin\n' >> SHA256SUMS
sha256sum -c SHA256SUMS > /dev/null 2>&1 || echo "bez-opcji: blad"
sha256sum -c --ignore-missing SHA256SUMS
# oczekiwane: bez-opcji: blad
# oczekiwane: obecny.bin: OK
```

### Przepis 9: sprawdzenie z innego katalogu nie znajduje plików

Ścieżki w manifeście są względne wobec katalogu liczenia.

```bash przepis
mkdir dane && echo test > dane/1.txt
(cd dane && sha256sum 1.txt > ../S)
sha256sum -c S > /dev/null 2>&1 || echo "z-innego-katalogu: blad"
(cd dane && sha256sum -c ../S)
# oczekiwane: z-innego-katalogu: blad
# oczekiwane: 1.txt: OK
```

### Przepis 10: porównanie dwóch katalogów

Kopia wierna daje zgodność, kopia ze zmienionym plikiem pokazuje różnicę.

```bash przepis
mkdir zrodlo && echo jeden > zrodlo/1.txt && echo dwa > zrodlo/2.txt
cp -a zrodlo kopia
bash $SKILL_DIR/scripts/porownaj-kopie.sh zrodlo kopia
echo zmiana >> kopia/2.txt
bash $SKILL_DIR/scripts/porownaj-kopie.sh zrodlo kopia || echo "kod-$?"
# oczekiwane: kopia identyczna: 2 plików
# oczekiwane: kopia różni się od źródła
# oczekiwane: kod-1
```

### Przepis 11: tryb --quiet nie wypisuje poprawnych plików

```bash przepis
printf 'abc' > abc.txt
sha256sum abc.txt > S
sha256sum -c --quiet S
echo "kod=$?"
# oczekiwane: kod=0
```

### Przepis 12: duplikaty plików po sumie

Pliki o tej samej treści mają ten sam skrót, niezależnie od nazwy. `awk` grupuje pliki według skrótu.

```bash przepis
printf 'a' > 1.txt
printf 'a' > 2.txt
printf 'b' > 3.txt
sha256sum 1.txt 2.txt 3.txt | awk '{ ile[$1]++; pliki[$1] = pliki[$1] " " $2 } END { for (s in ile) if (ile[s] > 1) print "duplikat:" pliki[s] }'
# oczekiwane: duplikat: 1.txt 2.txt
```

### Przepis 13: ta sama treść pod inną nazwą daje ten sam skrót

```bash przepis
printf 'tresc' > pierwszy.txt
cp pierwszy.txt drugi.txt
echo "unikalne skróty: $(sha256sum pierwszy.txt drugi.txt | cut -d' ' -f1 | sort -u | wc -l)"
# oczekiwane: unikalne skróty: 1
```

### Przepis 14: weryfikacja pobranego wydania

```bash przepis-bez-uruchomienia
# powód: wymaga pobranego z sieci pliku wydania i pliku SHA256SUMS od wydawcy
sha256sum -c --ignore-missing SHA256SUMS
```

## 10. Wzorce użycia

| Chcę | Zapis |
|---|---|
| skrót jednego pliku | `sha256sum plik` |
| skrót tekstu | `printf 'tekst' \| sha256sum` |
| manifest katalogu | `bash $SKILL_DIR/scripts/zrob-manifest.sh katalog SUMY.sha256` |
| sprawdzić manifest | `bash $SKILL_DIR/scripts/sprawdz-manifest.sh katalog SUMY.sha256` |
| tylko niezgodne pliki | `sha256sum -c --quiet SUMY.sha256` |
| pominąć brakujące pliki | `sha256sum -c --ignore-missing SHA256SUMS` |
| porównać kopię z oryginałem | `bash $SKILL_DIR/scripts/porownaj-kopie.sh zrodlo kopia` |
| plik zaczynający się od `-` | `sha256sum -- -plik` |

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Wszystkie pliki „nie znaleziono” | `-c` w innym katalogu | przejdź do katalogu manifestu |
| Błąd mimo poprawnie pobranego pliku | cudzy `SHA256SUMS` z wieloma nazwami | `--ignore-missing` |
| Manifest zawiera sam siebie | zapis w liczonym katalogu | manifest poza katalogiem |
| `FAILED` po poprawnym pobraniu | uszkodzony transfer albo inny algorytm | pobierz ponownie, sprawdź algorytm |
| Inna kolejność wierszy między przebiegami | brak sortowania | `sort -z` (skrypt paczki sortuje) |
| Błąd na nazwie z `-` na początku | brak `--` | `sha256sum -- plik` |
| Różne sumy tego samego pliku | plik zmieniany w trakcie liczenia | licz po zakończeniu zapisu |
| Suma zgodna, ale plik podejrzany | suma z tego samego miejsca co plik | sumę z niezależnego źródła |
| Sprawdzanie trwa bardzo długo | duży zbiór | `nice -n 19 ionice -c3`, BLAKE3 dla własnych kopii |
| Zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |

## 12. Weryfikacja wyniku

1. Wynik `-c` to wiersze `OK` (albo cisza z `--quiet`) i kod 0.
2. Dla pobranego pliku widać wiersz `OK` właśnie dla niego (nie tylko brak błędu przy `--ignore-missing`).
3. Manifest policzono z `.` jako korzenia, poza liczonym katalogiem, w stałej kolejności.
4. Liczba wierszy manifestu równa się liczbie plików (`find katalog -type f | wc -l`).
5. Sumę porównano ze źródłem niezależnym od pliku, jeśli chodzi o autentyczność.
6. Wynik weryfikacji zapisano w raporcie: plik, algorytm, źródło sumy, wynik, data.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Sprawdź pobrany plik” | `sha256sum -c --ignore-missing SHA256SUMS` w katalogu z plikami |
| „Przekaż klientowi sumy wyników” | `zrob-manifest.sh`, plik obok katalogu, instrukcja `sha256sum -c` |
| „Czy kopia jest wierna?” | `porownaj-kopie.sh zrodlo kopia` |
| „Czy coś się zmieniło od wczoraj?” | `sprawdz-manifest.sh` względem wczorajszego manifestu |
| „Mam tylko skrót ze strony” | wiersz `skrót  nazwa` do pliku i `sha256sum -c` |
| „Duże pliki, szybko” | `b3sum` dla własnych kopii |
| „Skrót MD5 od producenta” | `md5sum` |

## 14. Raport z użycia

Raport dla właściciela zawiera: polecenie, algorytm (SHA-256), liczbę plików, wynik (zgodne, niezgodne,
brakujące), źródło sumy, ścieżkę manifestu i zastrzeżenia (suma z tego samego miejsca co plik, pliki
pominięte przez `--ignore-missing`).

## 15. Scenariusze krok po kroku

### 15.1. Weryfikacja pobranego wydania

1. Pobierz plik wydania i `SHA256SUMS` do jednego katalogu.
2. Przejdź do tego katalogu.
3. `sha256sum -c --ignore-missing SHA256SUMS`.
4. Upewnij się, że wiersz `OK` dotyczy właśnie pobranego pliku.
5. Dopiero potem rozpakuj lub uruchom plik.
6. Zapisz w raporcie nazwę pliku, źródło sumy i wynik.

### 15.2. Sumy wyników dla klienta

1. Zbierz wyniki w jednym katalogu (np. `wyniki/`).
2. `bash $SKILL_DIR/scripts/zrob-manifest.sh wyniki SUMY.sha256`.
3. Sprawdź manifest: `bash $SKILL_DIR/scripts/sprawdz-manifest.sh wyniki SUMY.sha256`.
4. Dołącz `SUMY.sha256` obok katalogu wyników i instrukcję: w katalogu z plikami
   `sha256sum -c SUMY.sha256`.

### 15.3. Kopia po przeniesieniu

1. Przed przeniesieniem policz manifest źródła.
2. Przenieś lub skopiuj katalog.
3. W kopii uruchom `sprawdz-manifest.sh kopia SUMY.sha256`.
4. Albo użyj `porownaj-kopie.sh zrodlo kopia`, gdy oba katalogi są pod ręką.
5. Dopiero po zgodności usuń źródło.

### 15.4. Co się zmieniło od ostatniego razu

1. Przechowuj stary manifest.
2. Policz nowy manifest tego samego katalogu.
3. `diff stary.sha256 nowy.sha256` wskazuje zmienione i nowe pliki; usunięte pliki widać jako brak
   wiersza.
4. Metadane (prawa, czasy) sprawdź osobno `stat`.

## 16. Pytania i odpowiedzi

**Czy `sha256sum` sprawdza nazwy plików?** Tylko jako klucze w pliku sum. Skrót dotyczy zawartości.

**Czy zmiana praw pliku zmienia sumę?** Nie. Suma obejmuje wyłącznie zawartość.

**Dlaczego dwa takie same pliki mają tę samą sumę?** Bo skrót zależy tylko od zawartości.

**Czy mogę zaufać sumie z pliku obok pobranego pliku?** Wykryje uszkodzenie transferu, ale nie podmianę
pliku wraz z sumą. Weź sumę z niezależnego źródła.

**Jak sprawdzić plik, gdy wydawca podaje MD5?** `md5sum`, nie `sha256sum`.

**Czy `sha256sum -c` zmienia pliki?** Nie. Tylko czyta.

**Dlaczego `-c` pyta o pliki, których nie pobrałem?** Cudzy `SHA256SUMS` zawiera nazwy wszystkich plików
wydania; użyj `--ignore-missing`.

**Czy manifest może leżeć w katalogu wyników?** Nie; sam trafiłby do listy. Skrypt paczki odmawia takiego
zapisu.

## 17. Czego nie robić

- Nie uruchamiaj ani nie rozpakowuj pliku przed weryfikacją sumy.
- Nie porównuj skrótu SHA-256 z sumą innego algorytmu.
- Nie ufaj sumie z tego samego miejsca co plik jako dowodowi autentyczności.
- Nie licz sumy pliku, który ktoś właśnie zapisuje.
- Nie zapisuj manifestu w liczonym katalogu.
- Nie uruchamiaj `-c` w innym katalogu niż policzono sumy.
- Nie zostawiaj plików pośrednich po pracy; usuń je przez `rm`.

## 18. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| suma kontrolna, skrót | wartość wyliczona z zawartości pliku |
| SHA-256 | algorytm skrótu o długości 256 bitów (64 znaki szesnastkowe) |
| manifest | plik z listą `skrót  ścieżka` dla wielu plików |
| `SHA256SUMS` | konwencjonalna nazwa pliku sum publikowanego przez wydawców |
| integralność | brak niezamierzonej zmiany zawartości |
| autentyczność | pewność, że plik pochodzi od wydawcy |
| BLAKE3 | szybszy algorytm skrótu (`b3sum`) |

## 19. Kolejność działań przy każdym zleceniu

1. Ustal, czy zadanie dotyczy integralności (kopia, przeniesienie), czy autentyczności (pobrane wydanie).
2. Wybierz algorytm zgodny ze źródłem sumy.
3. Przejdź do katalogu, względem którego liczone są ścieżki.
4. Policz lub sprawdź sumy; dla wielu plików użyj skryptów paczki.
5. Odczytaj kod wyjścia i wiersze `FAILED`.
6. Zapisz wynik w raporcie z nazwą pliku, algorytmem i źródłem sumy.

## 20. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| pliki wejściowe | tam, gdzie leżą (tylko odczyt) |
| manifesty i wyniki | katalog projektu albo `$TMPDIR`, poza liczonym katalogiem |
| skrypty robocze | katalog sesji `$DANACO_SESJA/robocze` |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 21. Lista kontrolna przed oddaniem wyniku

1. Algorytm zgodny ze źródłem sumy.
2. Weryfikacja w katalogu, w którym policzono sumy.
3. Wynik zawiera wiersze `OK` dla wszystkich oczekiwanych plików.
4. Pominięte pliki (`--ignore-missing`) opisane w raporcie.
5. Manifest poza liczonym katalogiem, z kolejnością posortowaną.
6. Źródło sumy wskazane w raporcie.
7. Pliki pośrednie usunięte.

## 22. Wskazówki dla dużych katalogów

- Manifest dużego katalogu liczy się długo, bo `sha256sum` czyta wszystkie pliki. Uruchamiaj go z niskim
  priorytetem: `nice -n 19 ionice -c3 bash $SKILL_DIR/scripts/zrob-manifest.sh katalog SUMY.sha256`.
- Zapisz czas rozpoczęcia i zakończenia w raporcie, żeby było wiadomo, kiedy stan katalogu został
  zamrożony.
- Jeśli pliki zmieniają się w trakcie, wykonaj liczenie na migawce lub po zatrzymaniu procesu zapisującego.
- Dla katalogów powyżej kilku GB rozważ sumy `b3sum` do kontroli wewnętrznej, a SHA-256 tylko dla
  listy przekazywanej klientowi.
- Nie przerywaj liczenia w połowie manifestu: niepełny plik sum wygląda poprawnie, ale pomija pliki.
  Sprawdź liczbę wierszy.

## 23. Licencja programu

- `sha256sum` z uutils coreutils: licencja MIT.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 24. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/manifest-i-weryfikacja.md](references/manifest-i-weryfikacja.md) | gdy tworzysz manifest, sprawdzasz kopię albo `-c` zgłasza problemy |
| [references/pobrane-wydania.md](references/pobrane-wydania.md) | gdy weryfikujesz pobrane wydanie z plikiem `SHA256SUMS` |
| [references/algorytmy-i-wydajnosc.md](references/algorytmy-i-wydajnosc.md) | gdy wybierasz algorytm, liczysz duże zbiory albo przekazujesz sumy klientowi |
| [scripts/zrob-manifest.sh](scripts/zrob-manifest.sh) | gdy tworzysz manifest sum katalogu |
| [scripts/sprawdz-manifest.sh](scripts/sprawdz-manifest.sh) | gdy sprawdzasz katalog względem manifestu |
| [scripts/porownaj-kopie.sh](scripts/porownaj-kopie.sh) | gdy porównujesz dwa katalogi po treści plików |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sha256sum` · danaco-id-0338 · plik `SKILL.md`
