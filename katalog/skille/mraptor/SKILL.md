---
name: mraptor
description: "mraptor (MacroRaptor, oletools 0.60): szybkie sito, które ocenia, czy makra VBA w plikach Office (Word, Excel, PowerPoint, formaty OLE2 i OOXML) są złośliwe. Heurystyka flag A (autostart), W (zapis), X (uruchamianie); kod wyjścia 20 oznacza podejrzany plik, 2 makro bez oznak, 0 brak makr. OBOWIĄZKOWO użyj, gdy trzeba ocenić załącznik Office od klienta lub nieznanego nadawcy, przesiać wiele dokumentów w katalogu albo zbudować kontrolę w skrypcie opartą na kodzie wyjścia. Pełny kod makr i dekodowanie zaciemnienia to olevba, a łącza DDE bez makr wykrywa msodde."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0074
  program: mraptor
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "0.60"
---

# mraptor

Skill opisuje program `mraptor` (MacroRaptor) z pakietu oletools 0.60, zainstalowany na serwerze
danaco-nexus. Program ocenia, czy makra VBA w dokumentach Office wyglądają na złośliwe, i zgłasza wynik
kodem wyjścia, dzięki czemu nadaje się do kontroli w skryptach.

## Do czego służy

`mraptor` czyta plik Office i szuka w jego makrach VBA trzech rodzin zachowań:

- **A (autostart):** kod uruchamia się sam przy otwarciu dokumentu,
- **W (zapis):** kod zapisuje pliki lub inne dane na dysku,
- **X (uruchamianie):** kod uruchamia polecenia, programy lub skrypty.

Na podstawie połączenia tych flag program uznaje makro za podejrzane albo nie i zwraca kod
wyjścia: 20 dla podejrzanego pliku, 2 dla makra bez oznak złośliwości, 0 dla pliku bez makr.

Najważniejsze cechy programu:

- działa statycznie: czyta plik, niczego z niego nie uruchamia i nie wymaga aplikacji biurowej,
- obsługuje wiele plików naraz, także rekurencyjnie (`-r`),
- umie otwierać archiwa zip z hasłem (`-z`) i pokazać dopasowane ciągi (`-m`),
- zwraca stały kod wyjścia, więc nadaje się na szybkie sito dla dużej liczby dokumentów,
- działa na CPU, bez sieci i bez modeli.

`mraptor` jest sitem, a nie wyrokiem. Pokazuje, które pliki zatrzymać, ale nie pokazuje, co dokładnie
robi makro. Pełny kod i wskaźniki pokaże `olevba`.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| czy makra w załączniku Office są złośliwe | `mraptor` | szybka ocena, kod wyjścia |
| przesiew wielu dokumentów w katalogu | `mraptor` | opcja `-r` i kontrola w skrypcie |
| kontrola w skrypcie: kod 20 to podejrzany plik | `mraptor` | sprawdzaj kod, nie tylko tekst |
| pełny kod makr, dekodowanie zaciemnienia, wskaźniki | `olevba` | po kodzie 20 lub 2 przy nieznanym nadawcy |
| szybka ocena formatu, szyfrowania, makr VBA i XLM | `oleid` | przed oceną wyniku `mraptor` |
| łącza DDE i DDEAUTO uruchamiające polecenia bez makr | `msodde` | `mraptor` ich nie wykrywa |
| osadzone obiekty OLE w dokumentach OLE2 i OOXML | `oleobj` | pliki wykonywalne i skrypty w pakietach |
| obiekty w plikach RTF | `rtfobj` | `mraptor` na RTF kończy się wyjątkiem |
| konfiguracja poczty domeny (SPF, DMARC) | `checkdmarc` | zupełnie inny obszar |
| sekrety i podatności w kodzie | `gitleaks`, `opengrep`, `bandit` | `mraptor` bada tylko dokumenty |

Zasada rozstrzygania: `mraptor` odpowiada na pytanie „czy zatrzymać ten plik”, a `olevba` na pytanie
„co ten plik robi”. Jeżeli zlecenie brzmi „przeanalizuj makro”, zacznij od `mraptor` dla szybkiego
werdyktu i przejdź do `olevba` po treść.

### Czego mraptor nie robi

- Nie wykrywa łączy DDE ani DDEAUTO. Tym zajmuje się `msodde`.
- Nie wykonuje makr i nie jest piaskownicą uruchomieniową. Ocena jest statyczna.
- Nie dekoduje zaciemnienia tak, jak robi to `olevba` z opcją `--decode`.
- Nie obsługuje plików RTF. Na RTF pakiet 0.60 zgłasza wyjątek `AttributeError`.
- Nie gwarantuje bezpieczeństwa przy braku flag. Kod 2 nie oznacza „bezpieczny”.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `mraptor` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/mraptor` |
| Typ | nakładka wywołująca środowisko Pythona oletools |
| Środowisko | `/danaco-nexus/danaco-programs/bezpieczenstwo/oletools/srodowisko` |
| Wersja | oletools 0.60.2 (baner programu podaje wersję modułu: `MacroRaptor 0.56.2`) |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `mraptor --help` (nie ładuje dokumentów) |

Nie instaluj `oletools` osobno poleceniem `pip`. Wszystko jest już zainstalowane pod nazwami poleceń
w `/danaco-nexus/danaco-programs/bin`. `mraptor` pracuje w tym samym środowisku co `olevba`, `oleid`, `msodde`,
`oleobj` i `rtfobj`.

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Podejrzane dokumenty analizuj w `$TMPDIR` lub w
katalogu projektu, nigdy w katalogu domowym ani w katalogu programów.

## Zasady uruchamiania

1. **Statycznie i w katalogu tymczasowym.** Nigdy nie otwieraj podejrzanego dokumentu w aplikacji
   biurowej. Analizuj kopię w `$TMPDIR` i usuń ją po zakończeniu.
2. **Kod wyjścia ponad tekst.** Wynik sprawdzaj kodem wyjścia (`echo $?`) albo skryptem
   `scripts/ocena-kodu-mraptor.sh`.
3. **Wzorce plików w apostrofach.** Przy `-r` podawaj `'katalog/*'`, żeby powłoka nie rozwinęła
   wzorca przed programem.
4. **Typ pliku najpierw.** Rozpoznaj format (`oleid`: pola `File format` i `Container format`), zanim
   ocenisz wynik. Plik tekstowy daje kod 2, więc kod sam w sobie nie dowodzi, że to dokument Office.
5. **Brak RTF.** Pliki RTF kieruj do `rtfobj`.
6. **Hasła.** Archiwum zip z hasłem otwiera `-z HASŁO`. Hasło przekazuj ze zmiennej środowiskowej, nie
   wpisuj go w skrypcie ani w raporcie.

## Kody wyjścia

| Kod | Znaczenie | Werdykt skryptu |
|---|---|---|
| 0 | brak makr | `BRAK-MAKR` |
| 1 | plik nie jest dokumentem Office | `NIE-JEST-PLIKIEM-OFFICE` |
| 2 | makra bez oznak złośliwości | `MAKRO-BEZ-OZNAK` |
| 10 | błąd analizy | `BLAD-ANALIZY` |
| 20 | makro podejrzane | `PODEJRZANE` |

Pełny opis, ograniczenia heurystyki i odczyt flag: `references/kody-wyjscia-i-heurystyka.md`.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-r` | przeszukiwanie rekurencyjne, wzorzec w apostrofach |
| `-z HASŁO` | hasło do archiwum zip z dokumentami |
| `-m` | pokaż dopasowane ciągi, czyli fragmenty kodu, które wywołały flagi |
| `--help` | wypisuje pomoc bez ładowania dokumentów |

Opcje spoza tej tabeli sprawdź w pomocy programu przed użyciem.

## Przepisy

Przepisy uruchamiane nie wymagają prawdziwego dokumentu z makrem: kod VBA zapisany w pliku tekstowym
`mraptor` ocenia tak samo jak makro wyjęte z dokumentu, a dokument OOXML bez makr przepis buduje sam.
Przepisy z prawdziwym dokumentem `.xlsm` lub `.docm` i archiwum z hasłem są oznaczone jako bez uruchomienia.

### Przepis 1: pomoc programu bez ładowania dokumentów

```bash przepis
mraptor --help > pomoc.txt 2>&1
test -s pomoc.txt && echo pomoc-wypisana
# oczekiwane: pomoc-wypisana
```

### Przepis 2: makro z autostartem, zapisem i uruchomieniem daje kod 20

`mraptor` czyta także sam kod VBA zapisany w pliku tekstowym (typ `TXT:`), więc heurystykę da się
sprawdzić bez dokumentu Office. Makro `AutoOpen` z `Open … For Output` i `Shell` dostaje flagi `AWX`.

```bash przepis
printf 'Sub AutoOpen()\n  Open "C:\\\\x.bat" For Output As #1\n  Shell "cmd /c x.bat"\nEnd Sub\n' > makro.vba
kod=0
mraptor -m makro.vba > wynik.txt 2>&1 || kod=$?
grep -o 'SUSPICIOUS|AWX' wynik.txt
sh "$SKILL_DIR/scripts/ocena-kodu-mraptor.sh" "$kod"
# oczekiwane: SUSPICIOUS|AWX
# oczekiwane: PODEJRZANE
```

### Przepis 3: dokument OOXML bez makr daje kod 0

```bash przepis
python3 -I -c '
import zipfile
with zipfile.ZipFile("pismo.docx", "w") as z:
    z.writestr("[Content_Types].xml", "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"/>")
    z.writestr("word/document.xml", "<w:document xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\"/>")
'
kod=0
mraptor pismo.docx > wynik.txt 2>&1 || kod=$?
sh "$SKILL_DIR/scripts/ocena-kodu-mraptor.sh" "$kod"
# oczekiwane: BRAK-MAKR
```

### Przepis 4: kod wyjścia dla zwykłego pliku tekstowego

Zwykły plik tekstowy kończy się wynikiem „Macro OK” i kodem 2. Przepis pokazuje, dlaczego sam kod nie
dowodzi, że plik jest dokumentem Office.

```bash przepis
printf 'To jest zwykły tekst, nie dokument Office.\n' > notatka.txt
kod=0
mraptor notatka.txt > wynik.txt 2>&1 || kod=$?
echo "kod=$kod"
# oczekiwane: kod=2
```

### Przepis 5: kontrola z werdyktem dla pliku

```bash przepis
printf 'To jest zwykły tekst, nie dokument Office.\n' > notatka.txt
sh "$SKILL_DIR/scripts/kontrola-makr.sh" notatka.txt
echo "koniec=$?"
# oczekiwane: MAKRO-BEZ-OZNAK
```

### Przepis 6: przesiew katalogu z opcją rekurencyjną

```bash przepis
mkdir -p zalaczniki
printf 'Pierwszy plik.\n' > zalaczniki/pierwszy.txt
printf 'Drugi plik.\n' > zalaczniki/drugi.txt
mraptor -m -r 'zalaczniki/*' > raport.txt 2>&1 || true
test -s raport.txt && echo raport-zapisany
# oczekiwane: raport-zapisany
```

### Przepis 7: ocena dokumentu z makrem

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwego dokumentu Office z makrem VBA w pliku dokument.xlsm, którego nie da się utworzyć w przepisie
mraptor -m dokument.xlsm
echo "kod=$?"
```

Odczyt: kod 20 oznacza zatrzymanie pliku i analizę `olevba`, kod 2 wymaga decyzji według nadawcy i
treści wiadomości, kod 0 oznacza brak makr VBA.

### Przepis 8: archiwum zip z hasłem

```bash przepis-bez-uruchomienia
# powód: wymaga archiwum zip z hasłem w zmiennej HASLO_ARCHIWUM i dokumentami Office wewnątrz
mraptor -z "$HASLO_ARCHIWUM" zalacznik.zip
echo "kod=$?"
```

### Przepis 9: ocena podejrzanego pliku w pełnym łańcuchu

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwego dokumentu Office w pliku dokument.docm
oleid dokument.docm
mraptor -m dokument.docm
olevba dokument.docm
msodde dokument.docm
```

## Scenariusze zleceń

### A. Czy ten załącznik jest bezpieczny

1. Skopiuj plik do `$TMPDIR` i nie otwieraj go w aplikacji biurowej.
2. Uruchom `oleid` i odczytaj pola `File format`, `Container format`, `Encrypted`, `VBA Macros`.
3. Jeśli format to dokument Office, uruchom `mraptor -m plik`.
4. Zinterpretuj kod: 20 to kwarantanna i `olevba`, 2 to `olevba` przy nieznanym nadawcy, 0 to
   sprawdzenie `msodde` pod kątem DDE.
5. Zapisz w raporcie, że analiza była statyczna.

### B. Przesiew wielu dokumentów

1. Zbierz dokumenty w jednym katalogu w `$TMPDIR`.
2. Uruchom `mraptor -m -r 'katalog/*'` albo `scripts/kontrola-makr.sh katalog/*`.
3. Zatrzymaj pliki z kodem 20 i 10.
4. Dla zatrzymanych uruchom `olevba`.
5. Przygotuj tabelę: plik, werdykt, decyzja.

### C. Kontrola w skrypcie

1. Wywołaj `scripts/kontrola-makr.sh` i sprawdź jego kod wyjścia.
2. Kod 20 oznacza, że co najmniej jeden plik jest podejrzany; kod 10 oznacza błąd analizy; kod 0 oznacza,
   że żaden plik nie jest podejrzany.
3. Nie traktuj kodu 0 jako atestu. To znaczy tylko, że sito nie znalazło wzorców.

### D. Plik z kodem 1 lub 10

1. Kod 1: plik nie jest dokumentem Office. Ustal prawdziwy typ i nie przekazuj dalej na podstawie
   samego kodu.
2. Kod 10: plik uszkodzony lub zaszyfrowany. Jeśli zaszyfrowany, poproś nadawcę o hasło innym kanałem
   i użyj `-z` (dla zip) albo `-p` w `olevba` i `msodde`.

### E. Podejrzenie DDE zamiast makr

1. Gdy `mraptor` zwraca 0, a dokument nadal jest podejrzany, uruchom `msodde`.
2. Brak łączy w wyniku `msodde` oznacza brak DDE, a nie błąd.

## Jak czytać wynik

- Kod 20: makro łączy cechy autostartu z zapisem lub wykonaniem. Zatrzymaj plik i przeczytaj kod
  przez `olevba`.
- Kod 2: program znalazł makra, ale bez takiego połączenia. Zdecyduj według kontekstu: znany nadawca
  i zgodność z przeznaczeniem dokumentu przemawiają za przepuszczeniem, nieznany nadawca i ponaglenie do
  włączenia makr za analizą.
- Kod 0: plik nie ma makr VBA. Sprawdź jeszcze DDE (`msodde`) i obiekty (`oleobj`).
- Kod 1: plik nie jest dokumentem Office.
- Kod 10: analiza się nie udała; ustal przyczynę.

Wynik z opcją `-m` zawiera dopasowane ciągi, czyli fragmenty kodu, które wywołały flagi. Zapisz je w
raporcie jako uzasadnienie decyzji.

## Najczęstsze pułapki

1. **Brak flag to nie bezpieczeństwo.** Zaciemnione makro lub makro pobierające kod w trakcie pracy może
   przejść bez flag.
2. **Plik tekstowy daje kod 2.** Kod 2 nie dowodzi, że plik jest dokumentem Office.
3. **RTF kończy się wyjątkiem.** Użyj `rtfobj`.
4. **Wzorzec bez apostrofów.** Powłoka rozwija go przed programem i `-r` nie działa tak, jak zamierzono.
5. **Test kodu wyjścia pomijany.** Sprawdzanie samego tekstu może przepuścić plik z kodem 20.
6. **Ufanie rozszerzeniu.** Plik `.xls` może być tekstem, archiwum zip albo RTF.
7. **Pole `VBA Macros` w `oleid` dla pliku `Unknown`.** Bywa fałszywie `Yes`; czytaj najpierw format.
8. **Analiza w katalogu domowym.** Podejrzane pliki trzymaj w `$TMPDIR` i usuń po analizie.
9. **Hasło w skrypcie.** Przekazuj hasło ze zmiennej środowiskowej.
10. **Brak adnotacji o analizie statycznej.** Raport musi mówić, że plik nie był uruchamiany.

Szczegółowy opis ograniczeń: `references/kody-wyjscia-i-heurystyka.md`. Postępowanie z dużą liczbą
załączników: `references/przesiew-zalacznikow.md`.

## Weryfikacja wyniku

1. Potwierdź, że kod wyjścia został odczytany bezpośrednio po wywołaniu `mraptor`.
2. Zamień kod na werdykt skryptem `scripts/ocena-kodu-mraptor.sh`.
3. Przy kodzie 2 i 20 powtórz z `-m` i zapisz dopasowane ciągi.
4. Dla kodu 20 uruchom `olevba` i przeczytaj kod makra oraz tabelę `AutoExec`, `Suspicious`, `IOC`.
5. Sprawdź `msodde` pod kątem DDE.
6. Zachowaj wynik analizy obok pliku w katalogu projektu jako dowód decyzji.

## Łączenie z innymi programami

1. Pełna ocena załącznika: `oleid` → `mraptor` → `msodde` → `olevba`.
2. Obiekty osadzone: `oleobj` dla dokumentów OLE2 i OOXML, `rtfobj` dla RTF.
3. Wynik do kontroli w CI: `olevba -j` daje stabilny JSON z polem `type` (`AutoExec`, `Suspicious`, `IOC`),
   a `mraptor` daje kod wyjścia.
4. Poczta klienta: `checkdmarc` ocenia konfigurację domeny nadawcy, a `mraptor` załączniki.
5. Wiele plików równolegle: potoki powłoki i `parallel`, z ostrożnością co do zużycia procesora.

## Listy kontrolne

### Przed uruchomieniem

- [ ] Plik skopiowany do katalogu tymczasowego, nie otwierany w aplikacji biurowej.
- [ ] Typ pliku rozpoznany (`oleid`).
- [ ] Wzorce plików w apostrofach przy `-r`.
- [ ] Hasło archiwum w zmiennej środowiskowej, jeśli potrzebne.
- [ ] Wiadomo, jaką decyzję ma wesprzeć wynik.

### Po analizie

- [ ] Kod wyjścia odczytany i zamieniony na werdykt.
- [ ] Przy kodzie 2 i 20 zapisano dopasowane ciągi z `-m`.
- [ ] Kod 20 skierowany do `olevba`.
- [ ] `msodde` uruchomiony dla kodu 0.
- [ ] Plik usunięty z katalogu tymczasowego, wynik zachowany w projekcie.
- [ ] Raport zawiera adnotację o analizie statycznej.

## Wzór raportu

| Pole | Treść |
|---|---|
| Plik | nazwa pliku i skrót kontrolny, jeśli zlecenie go wymaga |
| Format | z `oleid` |
| Wynik `mraptor` | kod i werdykt |
| Dopasowane ciągi | z opcji `-m`, tylko dla kodów 2 i 20 |
| DDE | wynik `msodde` |
| Decyzja | przekazać, analiza kodu, kwarantanna |
| Zakres | analiza statyczna, bez uruchamiania |

Raport nie zawiera ocen, których nie potwierdziło żadne z narzędzi.

## Najczęstsze pytania

**Czy kod 2 znaczy, że plik jest bezpieczny?**
Nie. Znaczy, że sito nie znalazło wzorca autostartu połączonego z zapisem lub wykonaniem.

**Czy kod 20 znaczy, że plik jest złośliwy?**
Nie zawsze. Dokumenty z własnymi makrami firmowymi potrafią mieć takie połączenie. To powód do analizy
kodu przez `olevba`.

**Czy mogę sprawdzać dokumenty bez ich otwierania?**
Tak, taki jest cel programu. `mraptor` czyta plik statycznie.

**Co z plikami RTF?**
Użyj `rtfobj`. `mraptor` kończy się na nich wyjątkiem.

**Co z łączami DDE?**
Użyj `msodde`. `mraptor` ich nie wykrywa.

**Jak sprawdzić dużo plików?**
`mraptor -m -r 'katalog/*'` albo `scripts/kontrola-makr.sh katalog/*`.

## Słownik pojęć

- **Makro VBA:** program w dokumencie Office napisany w języku Visual Basic for Applications.
- **Autostart:** makro uruchamiane samoczynnie przy otwarciu dokumentu lub wystąpieniu zdarzenia.
- **Heurystyka:** reguła oceny oparta na wzorcach, nie dowód zachowania.
- **OLE2:** starszy format kontenera dokumentów Office (`.doc`, `.xls`, `.ppt`).
- **OOXML:** nowszy format dokumentów Office oparty na archiwum zip (`.docm`, `.xlsm`, `.pptm`).
- **Kwarantanna:** odizolowanie pliku od użytkowników do czasu decyzji.
- **Analiza statyczna:** ocena pliku bez uruchamiania zawartych w nim instrukcji.
- **DDE:** mechanizm wymiany danych, którym dokument może uruchamiać polecenia bez makr.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wyjątek `AttributeError` z `global_result` | plik RTF, usterka pakietu 0.60 | użyj `rtfobj` |
| kod 2 dla pliku, który nie wygląda na dokument | zwykły plik tekstowy | rozpoznaj typ przez `oleid` |
| `-r` nie przeszukuje katalogu | wzorzec bez apostrofów rozwinięty przez powłokę | podaj `'katalog/*'` w apostrofach |
| kod 10 przy zaszyfrowanym dokumencie | brak hasła | użyj `-z` dla zip albo hasła w `olevba` i `msodde` |
| kod 1 mimo rozszerzenia `.doc` | plik nie jest dokumentem Office | ustal prawdziwy typ, nie ufaj rozszerzeniu |
| tekst wyniku nie zgadza się z oczekiwaniem skryptu | skrypt czyta tekst zamiast kodu | czytaj kod wyjścia lub użyj `scripts/ocena-kodu-mraptor.sh` |
| skrypt oceny zwraca `NIEZNANY-KOD-N` | kod spoza opisanych | zapisz przypadek w raporcie, sprawdź pomoc programu |
| `oleid` zgłasza makra w pustym pliku | pole `VBA Macros` dla formatu `Unknown` jest niewiarygodne | oprzyj decyzję na formacie i treści kodu |

## Przykłady postępowania

### Załącznik „faktura” od nieznanego nadawcy

Plik `faktura.xlsm` przyszedł od nadawcy, którego nie ma w kontaktach, a wiadomość ponagla do włączenia
makr, żeby „zobaczyć dane”. To klasyczny wzorzec ataku przez makro. Kolejność działań:

1. Kopia do `$TMPDIR`, bez otwierania w aplikacji.
2. `oleid`, aby potwierdzić, że to skoroszyt Excel z makrami.
3. `mraptor -m faktura.xlsm`. Kod 20 oznacza kwarantannę i analizę kodu.
4. `olevba`, aby zobaczyć, czy makro pobiera dane z sieci albo uruchamia polecenia.
5. Decyzja: kwarantanna, raport dla zamawiającego, brak przekazania dalej.

### Arkusz firmowy ze znanymi makrami

Plik `raport-miesieczny.xlsm` pochodzi od znanego działu i ma makra, które eksportują dane do pliku. Kod
20 jest możliwy, bo autostart łączy się z zapisem. Postępowanie:

1. `olevba`, żeby przeczytać kod makra i sprawdzić, czy robi tylko to, do czego dokument służy.
2. Porównaj z poprzednią wersją pliku, jeśli istnieje, i sprawdź różnice w makrach.
3. Zapisz w raporcie, że kod 20 wynika z zadeklarowanej funkcji dokumentu, o ile kod to potwierdza.

### Seria dokumentów z kampanii

Do skrzynki dotarło kilkadziesiąt załączników o podobnych nazwach. Przesiej katalog jednym
wywołaniem, zatrzymaj pliki z kodem 20 i 10, a dla reszty wykonaj `msodde`. Wynik zbierz w tabeli:
plik, werdykt, DDE, decyzja. Nazwy plików i werdykty zdają się podobne, więc porównaj wyniki między
sobą: ten sam werdykt dla całej serii wskazuje na jedno źródło.

## Zasady dotyczące danych

Załączniki klientów mogą zawierać dane osobowe i tajemnicę zawodową.

- Analizuj lokalnie. Nie wysyłaj plików do zewnętrznych usług skanujących.
- W raporcie podawaj nazwę pliku i werdykt, nie treść dokumentu.
- Usuń kopię z `$TMPDIR` po analizie, a wynik zachowaj w katalogu projektu.
- Nie wklejaj kodu makra do wiadomości e-mail ani czatu bez potrzeby; kod niesie wskaźniki, które
  powinny trafić tylko do osób odpowiedzialnych za reakcję.

## Kolejność decyzji w skrócie

1. Czy plik jest dokumentem Office? Jeśli nie, `mraptor` nic o nim nie powie.
2. Czy ma makra? Kod 0 kończy ocenę makr VBA, ale zostaje `msodde`.
3. Czy makra mają cechy złośliwych? Kod 20 zatrzymuje plik.
4. Czy kontekst uzasadnia makra? Znany nadawca i zgodny cel dokumentu przemawiają za przepuszczeniem.
5. Czy kod makra potwierdza deklarowaną funkcję? To rozstrzyga `olevba`.
6. Czy decyzja jest zapisana? Raport z adnotacją o analizie statycznej zamyka sprawę.

## Granice zastosowania

`mraptor` jest pierwszą linią kontroli. Daje szybki, powtarzalny werdykt na podstawie kodu wyjścia,
ale nie zastępuje analizy kodu ani piaskownicy uruchomieniowej. Dla pliku wysokiego ryzyka od
nieznanego nadawcy traktuj wynik jako pierwszy sygnał, nie ostateczny werdykt. Jeżeli zlecenie wymaga
pewności co do zachowania dokumentu, zgłoś zamawiającemu, że statyczna analiza jej nie daje, i opisz,
jakie dodatkowe kroki są potrzebne.

## Pliki paczki

- `references/kody-wyjscia-i-heurystyka.md`: sięgnij po nią, gdy kod wyjścia jest niejasny, trzeba
  zinterpretować flagi A, W i X albo ocenić granice heurystyki i opcje programu.
- `references/przesiew-zalacznikow.md`: sięgnij po nią, gdy sprawdzasz wiele dokumentów, budujesz
  kontrolę, układasz kolejność narzędzi oletools i raport.
- `scripts/ocena-kodu-mraptor.sh`: uruchom go, żeby zamienić kod wyjścia `mraptor` na jednowyrazowy
  werdykt.
- `scripts/kontrola-makr.sh`: uruchom go na liście plików, żeby dostać wiersz werdyktu na plik i kod
  wyjścia dla całości.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mraptor` · danaco-id-0074 · plik `SKILL.md`
