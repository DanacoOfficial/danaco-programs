---
name: msodde
description: "msodde (oletools 0.60.2): wykrywa i wyciąga łącza DDE oraz DDEAUTO, którymi dokument uruchamia polecenia bez użycia makr, z plików Word, Excel (także XLSB i CSV), RTF i OpenXML; wynik tekstowy albo JSON (opcja j), hasło do zaszyfrowanych plików (opcja p). OBOWIĄZKOWO użyj, gdy trzeba sprawdzić, czy dokument ma łącza DDE uruchamiające polecenia, gdy podejrzany załącznik Word lub Excel nie ma makr, albo gdy w pliku RTF lub CSV mogą być pola DDEAUTO. Makra VBA bada olevba i mraptor, a osadzone obiekty oleobj i rtfobj."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program msodde (oletools): BSD 2-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0075
  program: msodde
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.60.2"
---

# msodde

Skill opisuje program `msodde` z pakietu oletools 0.60.2, zainstalowany na serwerze danaco-nexus. Program
wyszukuje w dokumentach Office łącza DDE i DDEAUTO, czyli mechanizm, którym dokument może uruchomić
polecenie bez użycia makr.

## Do czego służy

`msodde` czyta plik i wypisuje pola DDE oraz DDEAUTO, które w nim znajdzie. Odpowiada na pytanie,
które pomijają narzędzia do makr: czy dokument bez makr VBA może mimo to uruchamiać polecenia.

Najważniejsze cechy programu:

- obsługuje Word, Excel (także XLSB i CSV), RTF i pakiety OpenXML,
- działa statycznie: czyta plik, niczego z niego nie uruchamia i nie wymaga aplikacji biurowej,
- zwraca wynik tekstowy albo JSON (`-j`),
- umie otworzyć plik zaszyfrowany hasłem (`-p HASŁO`),
- pozwala zawęzić raport do pól DDE i DDEAUTO (`-d`) albo rozszerzyć go (`-f`, `-a`),
- działa na CPU, bez sieci i bez modeli.

Pole DDEAUTO uruchamia się samoczynnie po otwarciu dokumentu i zatwierdzeniu ostrzeżeń. Dokument z takim
polem nie musi mieć żadnych makr, więc ostrzeżenie o makrach go nie obejmuje.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| czy dokument ma łącza DDE uruchamiające polecenia | `msodde` | pierwszy wybór dla dokumentu bez makr |
| podejrzany załącznik Word lub Excel bez makr | `msodde` | uzupełnij o `mraptor` |
| pola DDEAUTO w pliku RTF albo CSV | `msodde` | RTF wymaga dodatkowo `rtfobj` dla obiektów |
| makra VBA złośliwe czy nie | `mraptor` | kod wyjścia 20 oznacza podejrzany plik |
| pełny kod makr i dekodowanie zaciemnienia | `olevba` | po kodzie 20 lub 2 przy nieznanym nadawcy |
| szybka ocena formatu i szyfrowania | `oleid` | przed oceną wyniku `msodde` |
| osadzone obiekty w OLE2 i OOXML | `oleobj` | pliki wykonywalne i skrypty w pakietach |
| osadzone obiekty w RTF | `rtfobj` | także zaciemnione |
| konfiguracja poczty domeny | `checkdmarc` | zupełnie inny obszar |

Zasada rozstrzygania: `msodde` odpowiada na pytanie „czy dokument ma łącza, które uruchamiają polecenia”.
Pytanie o makra należy do `mraptor` i `olevba`, a pytanie o osadzone obiekty do `oleobj` i `rtfobj`. Pełna
ocena załącznika zwykle wymaga kilku z nich po kolei.

### Czego msodde nie robi

- Nie wykrywa makr VBA. Do tego służą `mraptor` i `olevba`.
- Nie wykonuje łączy i nie sprawdza, czy wskazane polecenie zadziałałoby.
- Nie wyciąga osadzonych obiektów OLE.
- Nie otwiera zaszyfrowanych plików bez hasła (`-p`).
- Nie gwarantuje bezpieczeństwa przy braku łączy. Pusty wynik znaczy tylko, że łączy nie znaleziono.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `msodde` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/msodde` |
| Typ | nakładka wywołująca środowisko Pythona oletools |
| Środowisko | `/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko` |
| Wersja | oletools 0.60.2 |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `msodde --help` (nie ładuje dokumentów) |

Nie instaluj `oletools` osobno poleceniem `pip`. Wszystko jest już zainstalowane pod nazwami poleceń w
`/danaco-nexus/danaco-programs/bin`. `msodde` pracuje w tym samym środowisku co `olevba`, `oleid`, `mraptor`, `oleobj`
i `rtfobj`.

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Podejrzane dokumenty analizuj w `$TMPDIR`, nigdy w
katalogu domowym ani w katalogu programów.

## Zasady uruchamiania

1. **Statycznie i w katalogu tymczasowym.** Nie otwieraj podejrzanego dokumentu w aplikacji biurowej.
   Analizuj kopię w `$TMPDIR` i usuń ją po zakończeniu.
2. **Typ pliku najpierw.** Rozpoznaj format przez `oleid`, bo rozszerzenie bywa fałszywe.
3. **Wynik JSON do raportu.** Opcja `-j` daje strukturę przetwarzalną programowo. Przed napisaniem filtru
   obejrzyj kształt na własnym pliku (`jq 'keys'`).
4. **Hasła ze zmiennej środowiskowej.** Opcja `-p HASŁO` dla plików zaszyfrowanych. Nie wpisuj hasła w
   skrypcie ani w raporcie.
5. **Pusty wynik to nie błąd.** Brak wierszy pod nagłówkiem `DDE Links:` znaczy brak łączy.
6. **Jeden plik, jeden werdykt.** Dla wielu plików użyj `scripts/przesiew-dde.sh`.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-j` | wynik w formacie JSON |
| `-d` | tylko pola DDE i DDEAUTO |
| `-f` | wszystkie pola poza nieszkodliwymi |
| `-a` | wszystkie pola |
| `-p HASŁO` | hasło do zaszyfrowanego pliku |
| `--help` | pomoc bez ładowania dokumentów |

Opcje spoza tej tabeli sprawdź w pomocy programu przed użyciem. Opis formatów i odczyt wyniku:
`references/lacza-dde-i-formaty.md`.

## Przepisy

Przepisy uruchamiane nie wymagają prawdziwego dokumentu z łączem. Tworzą minimalny plik RTF bez pól, który
`msodde` obsługuje i raportuje jako pustą listę łączy, oraz sprawdzają skrypt paczki. Przepisy z dokumentem
zawierającym łącze są oznaczone jako bez uruchomienia.

### Przepis 1: pomoc programu bez ładowania dokumentów

```bash przepis
msodde --help > pomoc.txt 2>&1
test -s pomoc.txt && echo pomoc-wypisana
# oczekiwane: pomoc-wypisana
```

### Przepis 2: minimalny plik RTF bez łączy

Program wypisuje nagłówek `DDE Links:` bez wierszy pod spodem. Brak wierszy oznacza brak łączy.

```bash przepis
printf '{\\rtf1\\ansi Zwykly tekst bez pol.}' > pusty.rtf
msodde pusty.rtf
# oczekiwane: DDE Links:
```

### Przepis 3: wynik w formacie JSON

```bash przepis
printf '{\\rtf1\\ansi Zwykly tekst bez pol.}' > pusty.rtf
msodde -j pusty.rtf > wynik.json 2>&1
test -s wynik.json && echo json-zapisany
# oczekiwane: json-zapisany
```

### Przepis 4: werdykt skryptu dla pliku bez łączy

```bash przepis
printf '{\\rtf1\\ansi Zwykly tekst bez pol.}' > pusty.rtf
sh "$SKILL_DIR/scripts/przesiew-dde.sh" pusty.rtf
# oczekiwane: pusty.rtf: BRAK-LACZ-DDE
```

### Przepis 5: przesiew katalogu

```bash przepis
mkdir -p zalaczniki
printf '{\\rtf1\\ansi Pierwszy.}' > zalaczniki/pierwszy.rtf
printf '{\\rtf1\\ansi Drugi.}' > zalaczniki/drugi.rtf
sh "$SKILL_DIR/scripts/przesiew-dde.sh" zalaczniki/* | grep -c BRAK-LACZ-DDE
# oczekiwane: 2
```

### Przepis 6: dokument Word z podejrzanym polem

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwego dokumentu faktura.docx z polem DDEAUTO, którego nie da się utworzyć w przepisie
msodde -j faktura.docx > faktura-dde.json
```

### Przepis 7: plik zaszyfrowany hasłem

```bash przepis-bez-uruchomienia
# powód: wymaga zaszyfrowanego dokumentu zaszyfrowany.docx i hasła w zmiennej HASLO_DOKUMENTU
msodde -p "$HASLO_DOKUMENTU" zaszyfrowany.docx
```

### Przepis 8: tylko pola DDE i DDEAUTO w arkuszu

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwego skoroszytu raport.xlsx i znajomości jego zawartości
msodde -d raport.xlsx
```

### Przepis 9: pełna ocena załącznika

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwego dokumentu Office w pliku dokument.docx
oleid dokument.docx
msodde -j dokument.docx
mraptor -m dokument.docx
olevba dokument.docx
```

## Scenariusze zleceń

### A. Czy ten dokument uruchamia polecenia bez makr

1. Skopiuj plik do `$TMPDIR` i nie otwieraj go w aplikacji biurowej.
2. Uruchom `oleid`, żeby ustalić format i szyfrowanie.
3. Uruchom `msodde -j plik > wynik.json`.
4. Jeśli pod `DDE Links:` są wiersze, plik zatrzymaj, łącza zapisz w raporcie.
5. Uzupełnij o `mraptor`, żeby wykluczyć makra.

### B. Przesiew katalogu załączników

1. Zbierz dokumenty w jednym katalogu w `$TMPDIR`.
2. Uruchom `scripts/przesiew-dde.sh katalog/*`.
3. Pliki z werdyktem `LACZA-DDE` przenieś do kwarantanny.
4. Dla pozostałych wykonaj `mraptor`.
5. Przygotuj tabelę: plik, werdykt DDE, kod `mraptor`, decyzja.

### C. Plik CSV z nieznanego źródła

1. Uruchom `msodde plik.csv`.
2. Jeśli pojawiają się łącza, nie otwieraj pliku w arkuszu.
3. Zaleć nadawcy lub właścicielowi systemu eksportu czyszczenie wartości zaczynających się od `=`, `+`,
   `-` i `@`.

### D. Plik RTF

1. `msodde` obsługuje pola w RTF.
2. Dla osadzonych obiektów dodaj `rtfobj`.
3. Nie używaj `mraptor` ani `oleobj` na RTF.

### E. Plik zaszyfrowany

1. Poproś nadawcę o hasło innym kanałem niż wiadomość z plikiem.
2. Uruchom `msodde -p "$HASLO_DOKUMENTU" plik`.
3. Bez hasła zapisz w raporcie, że plik nie został sprawdzony, a wynik „brak łączy” nie ma wartości.

## Jak czytać wynik

- Pod nagłówkiem `DDE Links:` są wiersze: program znalazł łącza. Plik jest podejrzany.
- Pod nagłówkiem nie ma wierszy: łączy nie znaleziono. To nie jest błąd.
- Wynik JSON zawiera te same informacje w formie strukturalnej.
- Przy `-f` i `-a` raport jest szerszy; więcej pól nie znaczy większego ryzyka, bo część pól jest
  nieszkodliwa.

Znalezione łącze zapisz w raporcie jako dowód. Nie wklejaj jego treści do powłoki ani do wyszukiwarki.

## Najczęstsze pułapki

1. **Brak makr to nie bezpieczeństwo.** `mraptor` z kodem 0 nie wyklucza DDE.
2. **Pusty wynik to nie błąd.** Brak wierszy pod `DDE Links:` znaczy brak łączy.
3. **Szyfrowanie.** Bez `-p` zaszyfrowany plik nie jest sprawdzony.
4. **CSV.** Plik CSV nie ma makr, a formuły w komórkach mogą być groźne po otwarciu w arkuszu.
5. **Ufanie rozszerzeniu.** Format ustal przez `oleid`.
6. **Przeklejanie łącza.** Znalezione polecenie jest dowodem, nie poleceniem do sprawdzenia.
7. **Analiza w katalogu domowym.** Trzymaj podejrzane pliki w `$TMPDIR` i usuń po analizie.
8. **Hasło w skrypcie.** Przekazuj hasło ze zmiennej środowiskowej.
9. **Brak adnotacji o analizie statycznej.** Raport musi mówić, że plik nie był uruchamiany.
10. **Zbyt wąski zakres.** Gdy `-d` nic nie pokazuje, a dokument nadal budzi podejrzenia, powtórz z `-f`
    lub `-a`.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusta lista pod `DDE Links:` | brak łączy | to wynik poprawny; sprawdź inne zagrożenia |
| brak odczytu zaszyfrowanego pliku | brak hasła | użyj `-p` z hasłem ze zmiennej |
| wynik nie zgadza się z oczekiwaniem skryptu | skrypt czyta wiersze pod nagłówkiem | użyj `scripts/przesiew-dde.sh` albo `-j` |
| dokument bez łączy, ale nadal podejrzany | zagrożenie w makrach lub obiektach | `mraptor`, `olevba`, `oleobj`, `rtfobj` |
| plik CSV bez łączy | formuły w komórkach nie są polami DDE | wyczyść dane przed otwarciem w arkuszu |
| rozszerzenie nie zgadza się z zawartością | plik ma fałszywy typ | rozpoznaj format przez `oleid` |
| `msodde` nie reaguje na wzorzec plików | wzorzec rozwinięty przez powłokę przy jednym pliku | podaj listę plików albo użyj skryptu |

## Weryfikacja wyniku

1. Potwierdź, że plik jest dokumentem rozpoznanego formatu (`oleid`).
2. Odczytaj wynik `msodde` i sprawdź, czy pod `DDE Links:` są wiersze.
3. Zapisz wynik JSON (`-j`) obok pliku w katalogu projektu.
4. Uzupełnij o `mraptor`, jeśli plik ma makra lub nadawca jest nieznany.
5. Dla zaszyfrowanych plików potwierdź, że użyto hasła; bez hasła zapisz brak sprawdzenia.
6. Usuń kopię z `$TMPDIR` i zachowaj wynik.

## Łączenie z innymi programami

1. Pełna ocena załącznika: `oleid` → `msodde` → `mraptor` → `olevba`.
2. Osadzone obiekty: `oleobj` dla OLE2 i OOXML, `rtfobj` dla RTF.
3. Wynik do bramki CI: `msodde -j` daje JSON, `mraptor` daje kod wyjścia, `olevba -j` daje JSON z polem
   `type`.
4. Poczta klienta: `checkdmarc` ocenia konfigurację domeny nadawcy, a `msodde` załączniki.
5. Wiele plików: `scripts/przesiew-dde.sh` lub potok powłoki.

## Listy kontrolne

### Przed uruchomieniem

- [ ] Plik skopiowany do katalogu tymczasowego, nieotwierany w aplikacji biurowej.
- [ ] Format rozpoznany (`oleid`).
- [ ] Hasło w zmiennej środowiskowej, jeśli plik jest zaszyfrowany.
- [ ] Wiadomo, czy wynik ma być tekstowy, czy JSON.
- [ ] Wiadomo, jaką decyzję ma wesprzeć wynik.

### Po analizie

- [ ] Odczytano wiersze pod nagłówkiem `DDE Links:`.
- [ ] Wynik JSON zapisano w katalogu projektu.
- [ ] Znalezione łącza opisano w raporcie, bez ich wykonywania.
- [ ] Uzupełniono o `mraptor`, gdy plik ma makra.
- [ ] Kopię usunięto z katalogu tymczasowego.
- [ ] Raport zawiera adnotację o analizie statycznej.

## Wzór raportu

| Pole | Treść |
|---|---|
| Plik | nazwa pliku |
| Format | z `oleid` |
| Łącza DDE | liczba i zapis znalezionych łączy |
| `mraptor` | kod i werdykt, jeśli wykonano |
| Szyfrowanie | czy użyto hasła |
| Decyzja | przekazać, analiza, kwarantanna |
| Zakres | analiza statyczna, bez uruchamiania |

Raport nie zawiera ocen, których nie potwierdziło żadne z narzędzi.

## Przykłady postępowania

### Faktura bez makr, a mimo to podejrzana

Dokument `faktura.docx` przyszedł od nieznanego nadawcy z prośbą o zatwierdzenie komunikatów po otwarciu.
Aplikacja nie zgłasza makr, ale prośba o zatwierdzanie komunikatów jest sygnałem alarmowym. Postępowanie:

1. Kopia do `$TMPDIR`, bez otwierania.
2. `oleid`, żeby potwierdzić format.
3. `msodde -j faktura.docx`. Wiersze pod `DDE Links:` oznaczają łącza i kwarantannę.
4. `mraptor`, żeby wykluczyć makra.
5. Raport z zapisem łącza i decyzją.

### Eksport z systemu do CSV

System firmowy eksportuje dane klientów do CSV, a pracownik otwiera plik w arkuszu. Jeżeli pole z danymi
klienta zaczyna się od znaku formuły, arkusz może je potraktować jako polecenie. `msodde` sprawdzi plik, ale
trwałe rozwiązanie leży po stronie eksportu: poprzedzanie wartości znakiem ucieczki. Zgłoś to właścicielowi
systemu jako obserwację poza zakresem zlecenia.

### Seria załączników z jednej kampanii

Do skrzynek dotarło kilkanaście dokumentów o podobnych nazwach. Przesiej katalog skryptem, zatrzymaj pliki
z łączami, a dla reszty wykonaj `mraptor`. Ten sam werdykt dla całej serii wskazuje na jedno źródło;
poinformuj osobę odpowiedzialną za pocztę.

## Zasady dotyczące danych

Załączniki klientów mogą zawierać dane osobowe i tajemnicę zawodową.

- Analizuj lokalnie i nie wysyłaj plików do zewnętrznych usług skanujących.
- W raporcie podawaj nazwę pliku i werdykt, nie treść dokumentu.
- Usuń kopię z `$TMPDIR` po analizie, a wynik zachowaj w katalogu projektu.
- Wskaźniki z łączy (adresy, nazwy plików) przekazuj tylko osobom odpowiedzialnym za reakcję.

## Kolejność decyzji w skrócie

1. Czy plik jest dokumentem rozpoznanego formatu? Ustal to przez `oleid`.
2. Czy plik jest zaszyfrowany? Bez hasła wynik nie ma wartości dowodowej.
3. Czy pod `DDE Links:` są wiersze? Jeśli tak, plik idzie do kwarantanny.
4. Czy dokument ma makra? Jeśli tak lub nadawca jest nieznany, wykonaj `mraptor` i `olevba`.
5. Czy dokument ma osadzone obiekty? Sprawdź `oleobj` lub `rtfobj`.
6. Czy decyzja jest zapisana? Raport z adnotacją o analizie statycznej zamyka sprawę.

## Rozstrzyganie niejasności w zleceniu

- Zlecenie „sprawdź załącznik” obejmuje DDE, makra i obiekty. Sam `msodde` zamyka tylko jedną trzecią
  tego zakresu, więc zaplanuj pozostałe narzędzia oletools.
- Zlecenie „czy plik ma makra” jest zleceniem dla `mraptor` i `olevba`, a nie dla `msodde`.
- Zlecenie „czy otworzenie pliku jest bezpieczne” nie ma odpowiedzi w analizie statycznej. Zgłoś, że
  wynik pokazuje znalezione wskaźniki, a nie gwarantuje bezpieczeństwa.
- Zlecenie dotyczące pliku zaszyfrowanego bez hasła wymaga hasła od nadawcy innym kanałem.
- Zlecenie dotyczące eksportu CSV z systemu jest zleceniem dla właściciela systemu, a `msodde` tylko
  potwierdza stan pliku.

## Najczęstsze pytania

**Czym DDE różni się od makra?**
Makro to kod VBA zapisany w dokumencie. Łącze DDE to pole, które wskazuje polecenie do wykonania przez
aplikację. Dokument może mieć jedno bez drugiego.

**Czy brak wierszy pod `DDE Links:` znaczy, że plik jest bezpieczny?**
Znaczy tylko, że łączy DDE nie znaleziono. Makra, osadzone obiekty i inne zagrożenia wymagają innych
narzędzi.

**Czy `msodde` wykona znalezione polecenie?**
Nie. Program czyta plik i wypisuje pola, niczego nie uruchamia.

**Czy mogę sprawdzić plik CSV?**
Tak, `msodde` obsługuje CSV. Pamiętaj, że groźne mogą być formuły w komórkach po otwarciu w arkuszu.

**Co z plikami RTF?**
`msodde` obsługuje pola w RTF. Osadzone obiekty RTF sprawdza `rtfobj`.

**Jak sprawdzić wiele plików?**
`scripts/przesiew-dde.sh katalog/*` albo potok powłoki z `msodde -j`.

**Czy muszę mieć aplikację Office?**
Nie. Program analizuje plik statycznie i nie potrzebuje aplikacji biurowej.

**Czy wynik JSON jest stały między wersjami?**
Nie zakładaj tego. Przed napisaniem filtru obejrzyj kształt wyniku na własnym pliku.

## Przykłady odczytu wyniku tekstowego

| Wynik | Odczyt | Decyzja |
|---|---|---|
| nagłówek `DDE Links:` bez wierszy | brak łączy DDE | sprawdź makra i obiekty |
| nagłówek `DDE Links:` i wiersze pod nim | znaleziono łącza | kwarantanna, raport |
| brak nagłówka i komunikat o błędzie | plik nie został odczytany | ustal format i szyfrowanie |
| wynik pusty dla zaszyfrowanego pliku | brak hasła | użyj `-p` |

W raporcie opisz wynik własnymi słowami i dołącz zapis łącza tylko wtedy, gdy zamawiający ma prawo go
zobaczyć. Zapis łącza bywa wskaźnikiem kompromitacji, który trafia do osób odpowiedzialnych za reakcję.

## Uwagi dla zamawiającego

Zamawiający zwykle nie zna terminu DDE. Raport tłumaczy wynik w trzech zdaniach:

1. Co sprawdzono: czy dokument zawiera pola, którymi aplikacja mogłaby uruchomić polecenie po otwarciu.
2. Co znaleziono: liczba łączy albo informacja, że nie znaleziono żadnego.
3. Co zrobić: pozostawić plik w kwarantannie albo przekazać go dalej z zastrzeżeniem o analizie statycznej.

Zamawiający nie powinien otwierać plików z kwarantanny w celu „zobaczenia, co tam jest”. Jeżeli potrzebna
jest treść dokumentu, przygotuj ją osobno bez uruchamiania pól.

## Granice zastosowania

`msodde` jest jednym z kilku narzędzi pierwszej linii kontroli. Daje powtarzalny werdykt o obecności łączy,
ale nie zastępuje analizy makr, obiektów ani piaskownicy uruchomieniowej. Dla pliku wysokiego ryzyka od
nieznanego nadawcy traktuj wynik jako pierwszy sygnał, nie ostateczny werdykt. Jeżeli zlecenie wymaga pewności
co do zachowania dokumentu, zgłoś zamawiającemu, że statyczna analiza jej nie daje.

## Słownik pojęć

- **DDE:** dawny mechanizm wymiany danych między programami, wykorzystywany w polach dokumentów Office.
- **DDEAUTO:** pole DDE uruchamiane samoczynnie po otwarciu dokumentu.
- **Pole dokumentu:** element Office, który wstawia lub oblicza treść; może wskazywać polecenie.
- **OpenXML:** nowszy format dokumentów Office oparty na archiwum zip.
- **Kwarantanna:** odizolowanie pliku od użytkowników do czasu decyzji.
- **Analiza statyczna:** ocena pliku bez uruchamiania zawartych w nim instrukcji.
- **Wskaźnik kompromitacji:** adres lub nazwa pliku z łącza, który pozwala zablokować zagrożenie.

## Pliki paczki

- `references/lacza-dde-i-formaty.md`: sięgnij po nią, gdy dobierasz opcję do formatu pliku, odczytujesz
  wynik tekstowy lub JSON albo tłumaczysz różnicę między DDE a makrem.
- `references/postepowanie-z-dokumentami.md`: sięgnij po nią, gdy `msodde` znalazł łącza, układasz
  kolejność narzędzi i macierz decyzji albo przygotowujesz raport.
- `scripts/przesiew-dde.sh`: uruchom go na liście plików, żeby dostać wiersz werdyktu na plik i kod
  wyjścia 20, gdy którykolwiek ma łącza.

## Licencja programu

`msodde` należy do pakietu oletools wydawanego na licencji BSD 2-Clause (autor Philippe Lagadec,
decalage.info). Licencja jest wolna, a użycie komercyjne dozwolone bez ograniczeń. Projekt jest
rozwijany, a baner programów oznacza go jako „work in progress”, co dotyczy rozwoju wykrywania, a nie
stabilności interfejsu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `msodde` · danaco-id-0075 · plik `SKILL.md`
