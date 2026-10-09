---
name: joern-scan
description: "joern-scan: skan podatności na grafie kodu (Joern CPG) gotowymi zapytaniami, Joern 4.0.640, kod C/C++, Java, JS, Python, Go, PHP, C#. Wypisuje zgłoszenia z wagą i lokalizacją plik:linia:funkcja; filtry --names i --tags, lista reguł --list-query-names, przebudowa grafu --overwrite. Sięgaj po ten skill przy zleceniach: podatności w kodzie C/C++, przepływ danych od wejścia do niebezpiecznej funkcji, audyt kodu źródłowego klienta, który wskazuje strcpy gets exec, uruchom konkretną regułę skanera. Uwaga: domyślny skan nie uruchamia wszystkich reguł. Szeroki skan SAST to zadanie dla semgrep lub codeql, własne zapytania dla joern."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program joern-scan (Joern): Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie joern-scan; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0068
  program: joern-scan
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "4.0.640"
---

# joern-scan — skan podatności na grafie kodu

Polecenie `joern-scan` buduje graf własności kodu (CPG) z podanego katalogu i uruchamia na nim
gotowe zapytania wykrywające niebezpieczne wzorce: użycie `strcpy`, `gets`, `exec`, brak
kontroli wyniku `malloc` i inne. Każde zgłoszenie ma wagę i dokładną lokalizację w formacie
`plik:linia:funkcja`. Nie trzeba pisać żadnego zapytania.

Najważniejsza wiedza z tego skilla jest prosta: domyślny skan nie uruchamia wszystkich 58 reguł.
Na pliku testowym pominął poważny błąd, który znalazł dopiero skan z jawnym `--names`. Dlatego
`joern-scan` traktuj jako uzupełnienie szerokich skanerów, a krytyczne wzorce uruchamiaj jawnie.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `joern-scan`, jak go wywoływać, jak czytać wynik
i jakie są pułapki. Pliki tematyczne, skrypt i dane przykładowe są wymienione w sekcji „Pliki
paczki” na końcu.

## 1. Do czego służy `joern-scan`

- Podatności w kodzie C/C++ (przepełnienia bufora, niebezpieczne funkcje, brak kontroli wyniku).
- Przepływ danych od wejścia do niebezpiecznej funkcji, wykryty regułą wzorcową.
- Audyt kodu źródłowego klienta jako szybka pierwsza bramka.
- Uruchomienie konkretnej reguły na wskazanym kodzie.

Obsługiwane języki to C/C++, Java, JS, Python, Go, PHP i C#, ale pokrycie regułami jest nierówne
(sekcja 8).

## 2. Kiedy inny program zamiast `joern-scan`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Szeroki skan SAST | `semgrep`, `codeql` | `joern-scan` ma mniej reguł |
| Własne zapytanie o przepływ danych | `joern` | pisze się zapytanie CPGQL |
| Sam graf kodu do ponownego użycia | `joern-parse` | plik `cpg.bin` |
| Java i Kotlin | `spotbugs` z `findsecbugs`, `pmd` | lepsze pokrycie tego języka |
| Analiza null, pamięci, wątków | `infer` | inny silnik |

Wybierz `joern-scan` jako szybką bramkę dla C/C++ albo uzupełnienie innych skanerów.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `joern-scan`, plik `/danaco-nexus/danaco-programs/bin/joern-scan` |
| Wersja | 4.0.640 |
| Środowisko | JVM (Scala 3) |
| Dział | bezpieczeństwo |
| Wywołanie | `joern-scan src/` |
| Sprawdzenie działania | `joern-scan --help` |
| Powiązane | `joern`, `semgrep` |
| Serwer | tylko danaco-nexus |

Pierwsze uruchomienie pobiera zapytania przez sieć. Katalog `workspace/` powstaje w katalogu
uruchomienia, więc skanuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest
zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-scan --language c kod_c < /dev/null
joern-scan --language c --names call-to-strcpy kod_c < /dev/null
```

Drugi wiersz to domyślny skan, trzeci skan z jawną regułą. Porównaj ich wyniki: to jest sedno
pracy z tym programem.

## 5. Opcje

| Opcja | Znaczenie |
|---|---|
| `--language <j>` | język kodu, np. `c`, `java`; lista przez `--list-languages` |
| `--names <wzorzec>` | tylko reguły pasujące nazwą |
| `--tags <wzorzec>` | tylko reguły z danym tagiem |
| `--list-languages` | lista obsługiwanych języków źródłowych |
| `--list-query-names` | lista wszystkich dostępnych reguł (58) |
| `--overwrite` | wymusza przebudowę grafu po zmianie źródeł |
| `--help` | pomoc; pierwszy wiersz to `Version: 4.0.640` |

Ostatnim argumentem jest katalog (albo plik) do skanu.

## 6. Dane przykładowe

Plik `assets/podatny.c`:

```c
void kopiuj(char *wejscie) {
    char bufor[16];
    strcpy(bufor, wejscie);
}
int main(int argc, char **argv) {
    if (argc > 1) { kopiuj(argv[1]); }
    char *p = malloc(10);
    free(p);
    free(p);
    return 0;
}
```

Zawiera przepełnienie bufora (`strcpy` z niekontrolowanego `argv[1]` do `bufor[16]`, linia 5),
`malloc` bez sprawdzenia wyniku (linia 11) i podwójne `free` (linie 12 i 13). Plik
`assets/PodatnaBaza.java` zawiera wstrzyknięcie SQL w Javie (sekcja 8).

## 7. Wyniki sprawdzone na serwerze

### 7.1. Skan domyślny

```
joern-scan --language c kod_c
Result: 3.0 : Unchecked read/recv/malloc: podatny.c:11:main
```

Jedno zgłoszenie: `malloc` użyty bez kontroli `NULL` (waga 3.0, linia 11).

### 7.2. Skan z jawną regułą

```
joern-scan --language c --names call-to-strcpy kod_c
Result: 4.0 : Dangerous functions `strcpy` or `strncpy` used: podatny.c:5:kopiuj
```

To jest realny, poważniejszy błąd (waga 4.0), który skan domyślny pominął.

### 7.3. Filtr po tagu

```
joern-scan --language c --tags default kod_c
Result: 3.0 : Unchecked read/recv/malloc: podatny.c:11:main
```

Wynik identyczny ze skanem domyślnym, więc zestaw domyślny odpowiada tagowi `default` i nie obejmuje
wszystkich reguł.

### 7.4. Wniosek

Nie traktuj `joern-scan` bez flag jako pełnego skanu. Dla krytycznych wzorców uruchom jawnie
`--names` z listy `--list-query-names` albo napisz własne zapytanie w skillu `joern`. Podwójne
`free` z przykładu nie zostało zgłoszone żadnym z uruchomień.

Reguły, filtry i strategia pełnego skanu: `references/reguly-i-filtry.md`.

## 8. Pokrycie języków

Zbudowanie grafu dla języka nie oznacza porównywalnego pokrycia regułami. Z 58 reguł większość to
wzorce C/C++, kilka dotyczy Androida, jedna Springa. Plik `assets/PodatnaBaza.java` z klasycznym
wstrzyknięciem SQL w pomiarze analogicznego pliku dał zero zgłoszeń z domyślnego skanu, a
narzędzia dla Javy (`spotbugs` z `findsecbugs`) wykrywają ten wzorzec.

Zasady:

1. Dla innych języków niż C/C++ sprawdź listę reguł przed poleganiem na wyniku.
2. Brak zgłoszeń nie dowodzi braku błędu.
3. Uzupełniaj skan narzędziem dedykowanym językowi albo własnym zapytaniem.

Szczegóły i wybór narzędzia według języka: `references/pokrycie-jezykow.md`.

## 9. Skrypt `scripts/skan-regul.sh`

Uruchamia `joern-scan --names` osobno dla każdej podanej reguły i wypisuje tylko wiersze `Result:`:

```bash
bash $SKILL_DIR/scripts/skan-regul.sh c kod_c call-to-strcpy call-to-gets
```

| Argument | Znaczenie |
|---|---|
| 1. język | wartość `--language` |
| 2. katalog | katalog ze źródłami |
| 3 i dalsze | nazwy reguł z `--list-query-names` |

Dla reguły bez zgłoszeń skrypt wypisuje `brak zgłoszeń`. Brak nazw reguł kończy się kodem 1.

## 10. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki. Każde uruchomienie JVM trwa kilkanaście sekund, dlatego przepisy
mają limit czasu 600 s. Pierwsze uruchomienie pobiera zapytania przez sieć.

### Przepis 1: wersja i pomoc

```bash przepis
joern-scan --help < /dev/null 2>&1
# oczekiwane: 4.0.640
# limit: 600
```

### Przepis 2: lista obsługiwanych języków

Lista ma 18 wpisów; niektóre są wariantami tego samego języka z innym frontendem.

```bash przepis
joern-scan --list-languages < /dev/null 2>&1
# oczekiwane: Available languages
# oczekiwane: golang
# oczekiwane: pythonsrc
# limit: 600
```

### Przepis 3: lista reguł

```bash przepis
joern-scan --list-query-names < /dev/null 2>&1
# oczekiwane: call-to-strcpy
# oczekiwane: call-to-gets
# oczekiwane: format-controlled-printf
# limit: 600
```

### Przepis 4: skan domyślny

Jedno zgłoszenie: `malloc` bez kontroli wyniku. Przepełnienie przez `strcpy` nie jest zgłoszone.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-scan --language c kod_c < /dev/null 2>&1
# oczekiwane: Unchecked read/recv/malloc: podatny.c:11:main
# limit: 600
```

### Przepis 5: skan z jawną regułą

Reguła `call-to-strcpy` znajduje przepełnienie bufora, którego skan domyślny nie zgłosił.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-scan --language c --names call-to-strcpy kod_c < /dev/null 2>&1
# oczekiwane: Dangerous functions `strcpy` or `strncpy` used: podatny.c:5:kopiuj
# limit: 600
```

### Przepis 6: filtr po tagu default

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-scan --language c --tags default kod_c < /dev/null 2>&1
# oczekiwane: Unchecked read/recv/malloc: podatny.c:11:main
# limit: 600
```

### Przepis 7: skrypt z kilkoma regułami

Skrypt zbiera wiersze `Result:` dla każdej reguły osobno.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
bash $SKILL_DIR/scripts/skan-regul.sh c kod_c call-to-strcpy
# oczekiwane: == reguła: call-to-strcpy
# oczekiwane: podatny.c:5:kopiuj
# limit: 600
```

### Przepis 8: pamięć podręczna grafu

Drugi skan tego samego katalogu korzysta z zapisanego grafu w `workspace/`.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-scan --language c kod_c < /dev/null >pierwszy.log 2>&1
joern-scan --language c kod_c < /dev/null 2>&1
# oczekiwane: Loading base CPG from
# limit: 600
```

### Przepis 9: przebudowa grafu po zmianie źródła

Flaga `--overwrite` wymusza budowę grafu od nowa, więc skan odzwierciedla bieżący stan plików.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-scan --language c kod_c < /dev/null >pierwszy.log 2>&1
joern-scan --overwrite --language c kod_c < /dev/null 2>&1
# oczekiwane: Unchecked read/recv/malloc: podatny.c:11:main
# limit: 600
```

### Przepis 10: Java bez zgłoszeń

Plik z wstrzyknięciem SQL nie daje zgłoszeń z `joern-scan`: pokrycie regułami Javy jest słabe.

```bash przepis
mkdir kod_java && cp $SKILL_DIR/assets/PodatnaBaza.java kod_java/
echo "zgloszenia: $(joern-scan --language java kod_java < /dev/null 2>&1 | grep -c '^Result:' || true)"
# oczekiwane: zgloszenia: 0
# limit: 600
```

## 11. Interpretacja wyniku

| Element | Jak czytać |
|---|---|
| `Result:` | początek zgłoszenia |
| liczba po `Result:` | waga; większa to poważniejsze znalezisko |
| opis reguły | co wykryto |
| `plik:linia:funkcja` | lokalizacja do sprawdzenia w źródle |
| `Run joern --for-input-path ...` | podpowiedź pracy interaktywnej dla człowieka |

Każde zgłoszenie potwierdź w kodzie źródłowym. Waga porządkuje wyniki jednego skanu, ale nie
zastępuje oceny. Format wyniku, katalog `workspace/`, `--overwrite` i czas uruchomienia:
`references/wyniki-i-workspace.md`.

## 12. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Domyślny skan nie zgłasza znanego błędu | uruchamia tylko zestaw `default` | `--names` z listy reguł |
| Brak zgłoszeń dla Javy | reguły zdominowane przez C/C++ | `spotbugs` z `findsecbugs`, własne zapytania `joern` |
| Wynik nie uwzględnia zmian w kodzie | graf zapisany w `workspace/` | `--overwrite` albo usunięcie `workspace/` |
| Skrypt powłoki wisi | polecenie czeka na wejście | `< /dev/null` |
| Błąd przy pierwszym uruchomieniu | pobieranie zapytań wymaga sieci | ponów, gdy sieć działa |
| Długi czas skanu | start JVM kilkanaście sekund na uruchomienie | łącz reguły tam, gdzie to możliwe; limity czasu |
| Zapis do `~` odrzucony | katalog domowy zamknięty do zapisu | skan w katalogu projektu albo `$TMPDIR` |
| Podwójne `free` niezgłoszone | żadna uruchomiona reguła go nie obejmuje | przegląd kodu albo własne zapytanie |
| Nieznana nazwa reguły | pomyłka w `--names` | `joern-scan --list-query-names` |
| Proces JVM został po przerwaniu | brak limitu czasu | zatrzymaj po PID; w przyszłości `timeout` |

## 13. Weryfikacja wyniku

1. Skan domyślny i skan z jawnymi regułami dla wzorców krytycznych zostały uruchomione.
2. Każde zgłoszenie potwierdzono w źródle (plik, linia, funkcja).
3. Wynik porównano z niezależnym narzędziem (`semgrep`, `codeql`, a dla Javy `spotbugs`).
4. Dla języka innego niż C/C++ sprawdzono listę reguł i opisano pokrycie.
5. Graf przebudowano (`--overwrite`) po zmianie kodu.
6. W raporcie jest informacja, że brak zgłoszeń nie dowodzi braku błędu.
7. Nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`; katalog `workspace/` jest w projekcie lub w
   `$TMPDIR`.

## 14. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Przeskanuj kod C klienta pod kątem podatności” | skan domyślny, potem `--names` dla `call-to-strcpy`, `call-to-gets`, `call-to-exec` i innych z listy |
| „Czy ten kod ma przepełnienia bufora?” | `--names call-to-strcpy`, `call-to-strcat`, `call-to-gets`, potem przegląd |
| „Przeskanuj kod w Javie” | `spotbugs` z `findsecbugs`; `joern-scan` tylko jako uzupełnienie |
| „Jakie reguły ma skaner?” | `joern-scan --list-query-names` |
| „Skan po poprawkach” | `--overwrite`, ten sam zestaw reguł, porównanie wyników |
| „Dlaczego skan niczego nie znalazł?” | sprawdź zestaw domyślny, listę reguł i pokrycie języka |
| „Prześledź skąd dane trafiają do funkcji” | skill `joern`, `reachableByFlows` |

## 15. Drzewo diagnostyczne

1. Czy `joern-scan --help` działa i pokazuje `4.0.640`? Jeśli nie, polecenie jest niedostępne.
2. Czy podano właściwy `--language`? Sprawdź `--list-languages`.
3. Czy katalog zawiera pliki tego języka? Jeśli nie, graf będzie pusty.
4. Czy skan uruchomiono po raz pierwszy? Jeśli tak, potrzebna jest sieć do pobrania zapytań.
5. Czy wynik odpowiada kodowi sprzed zmian? Użyj `--overwrite`.
6. Czy reguła, której oczekujesz, jest na liście `--list-query-names`? Jeśli nie, skan jej nie ma.
7. Czy reguła należy do zestawu `default`? Jeśli nie, uruchom ją przez `--names`.
8. Czy proces wisi? Dodaj `< /dev/null` i `timeout`.

## 16. Raport ze skanu

Raport dla właściciela zawiera:

1. katalogi i język objęte skanem;
2. polecenia (pełne wywołania) i wersję Joern 4.0.640;
3. reguły uruchomione: zestaw domyślny i wskazane przez `--names`;
4. zgłoszenia z wagą i lokalizacją `plik:linia:funkcja`, każde potwierdzone w źródle;
5. pokrycie: czy lista reguł obejmuje wzorce istotne dla zlecenia;
6. zastrzeżenie, że brak zgłoszeń nie dowodzi braku błędu;
7. narzędzia, którymi wynik zweryfikowano, albo rekomendację ich użycia;
8. następny krok (własne zapytanie w `joern`, skan innym narzędziem, poprawki w kodzie).

## 17. Bezpieczeństwo pracy

- Kod klienta jest poufny: wyniki skanu i katalog `workspace/` zostają na serwerze, w katalogu
  projektu.
- Nie wysyłaj wyników poza serwer bez decyzji właściciela.
- Skan nie modyfikuje analizowanego kodu; poprawki to osobne zadanie.
- Pierwsze uruchomienie łączy się z siecią tylko po zapytania; nie przesyła kodu.
- Katalog `workspace/` zawiera graf kodu: traktuj go jak kod źródłowy i usuń przez `rm`, gdy
  nie jest już potrzebny.

## 18. Dobór reguł do wzorców

Początek listy `--list-query-names` w Joern 4.0.640 zawiera reguły, których nazwy wskazują, czego
dotyczą. Opis w tabeli wynika z nazw reguł; jedyną regułą sprawdzoną na serwerze jest
`call-to-strcpy`, więc pozostałe uruchom próbnie na pliku z błędem, zanim zaufasz wynikowi.

| Reguła | Czego dotyczy (według nazwy) |
|---|---|
| `call-to-strcpy` | `strcpy` i `strncpy` (sprawdzona: zgłasza przepełnienie bufora) |
| `call-to-strcat` | `strcat` |
| `call-to-gets` | `gets` |
| `call-to-scanf` | `scanf` |
| `call-to-exec` | funkcje z rodziny `exec` |
| `format-controlled-printf` | `printf` z formatem pochodzącym z danych |
| `constant-array-access-no-check` | dostęp do tablicy stałym indeksem bez kontroli |
| `file-operation-race` | wyścig przy operacjach na plikach |
| `broadcast-to-file-write` | zapis do pliku po komunikacie rozgłoszeniowym (Android) |
| `external-storage-to-dex-classloader` | ładowanie kodu z pamięci zewnętrznej (Android) |
| `Spring-Expression-Language-Injection` | wstrzyknięcie wyrażeń Spring (Java) |

Plan doboru: wypisz niebezpieczne wzorce istotne dla zlecenia, dopasuj do nich nazwy reguł z
listy, uruchom je przez `--names` (skrypt `skan-regul.sh`), a dla wzorców bez reguły napisz własne
zapytanie w skillu `joern`.

## 19. Skan krok po kroku

1. Ustal katalog, język i cel skanu (jakie wzorce są ważne).
2. Pobierz listę reguł: `joern-scan --list-query-names`.
3. Skopiuj lub wskaż kod w katalogu roboczym; katalog `workspace/` powstanie obok.
4. Uruchom skan domyślny jako szybką bramkę.
5. Uruchom jawnie reguły dla wzorców krytycznych (`skan-regul.sh`).
6. Zanotuj zgłoszenia z wagą i lokalizacją.
7. Sprawdź każde zgłoszenie w źródle; odrzuć fałszywe alarmy z uzasadnieniem.
8. Dla wzorców bez reguły uruchom własne zapytanie (`joern`) albo inne narzędzie.
9. Po poprawkach w kodzie powtórz skan z `--overwrite`.
10. Opisz wynik w raporcie (sekcja 16).

## 20. Pytania i odpowiedzi

**Czy `joern-scan` kompiluje kod?** Nie. Buduje graf ze źródeł i uruchamia na nim reguły.

**Czy skan modyfikuje analizowany kod?** Nie. Wyniki trafiają na wyjście, a graf do katalogu
`workspace/` w miejscu uruchomienia.

**Dlaczego dwa uruchomienia dają różne wyniki?** Różnią się zestawem reguł (domyślny albo `--names`)
albo wersją kodu zapisaną w grafie (`--overwrite`).

**Co oznacza waga?** Większa liczba to poważniejsze znalezisko; w zmierzonych skanach 4.0 dla
`strcpy` i 3.0 dla `malloc` bez kontroli wyniku.

**Czy skan znajduje wszystkie błędy z przykładu?** Nie. Podwójne `free` nie zostało zgłoszone
żadnym z uruchomień. Skan jest bramką, nie dowodem poprawności kodu.

**Czy wynik dla Javy jest wiarygodny?** Brak zgłoszeń nie jest wiarygodny z powodu małego
pokrycia reguł; użyj narzędzi dla Javy (sekcja 8).

**Jak szybko zrobić skan wielu reguł?** Skrypt `skan-regul.sh` uruchamia je kolejno; kolejne
uruchomienia korzystają z zapisanego grafu, ale każde płaci narzut startu JVM.

## 21. Licencja programu

- Joern (w tym `joern-scan`): Apache License 2.0.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 22. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/reguly-i-filtry.md](references/reguly-i-filtry.md) | gdy wybierasz reguły, filtry `--names` i `--tags` albo planujesz pełny skan |
| [references/pokrycie-jezykow.md](references/pokrycie-jezykow.md) | gdy skanujesz kod inny niż C/C++ i oceniasz, czy brak zgłoszeń coś znaczy |
| [references/wyniki-i-workspace.md](references/wyniki-i-workspace.md) | gdy czytasz wynik, skan daje stary wynik, jest wolny albo pierwszy start kończy się błędem |
| [scripts/skan-regul.sh](scripts/skan-regul.sh) | gdy chcesz uruchomić kilka reguł osobno i zebrać zgłoszenia |
| [assets/podatny.c](assets/podatny.c) | gdy potrzebujesz kodu C z błędami do próby skanera |
| [assets/PodatnaBaza.java](assets/PodatnaBaza.java) | gdy chcesz sprawdzić pokrycie reguł w Javie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern-scan` · danaco-id-0068 · plik `SKILL.md`
