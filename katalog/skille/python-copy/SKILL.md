---
name: python-copy
description: "python-copy to Python 3.12 warsztatu copywritera z bibliotekami morfeusz2, wordfreq, pronouncing, pyphen, textstat, trafilatura, fonttools, scipy i copylib (fonetyka polska, odmiana fraz przez przypadki i liczebniki, zdania, frekwencje, baza kolokacji) do własnych skryptów. Sięgaj po ten skill przy zleceniach: własny skrypt z odmianą nazw produktów w szablonie, masowa analiza fonetyczna lub frekwencyjna słów, generator wariantów z odmianą i rymami, dostęp do bazy kolokacji z kodu, liczebniki w koszyku, wołacz w mailingu. Gotowe polecenia dla jednej czynności to synonimy, kolokacje, odmiana, rymy i rytm; rozbudowana redakcja tekstu to copy-redakcja."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Python: PSF; Morfeusz 2 i SGJP: BSD-2-Clause; wordfreq: Apache-2.0; biblioteka copylib: własność Danaco"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0437
  program: python-copy
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "Python 3.12.14, morfeusz2 1.99.15, wordfreq 3.1.1"
---

# python-copy

Skill programu `python-copy`: Python warsztatu copywritera i biblioteka `copylib`. Ten plik jest rdzeniem i
mapą paczki; szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `python-copy`

`python-copy` to interpreter Python 3.12 ze środowiska warsztatu copywritera. Ma zainstalowane biblioteki do
pracy na polskim tekście: `morfeusz2` (morfologia), `wordfreq` (częstości słów), `pronouncing` i `pyphen`
(fonetyka i sylaby), `textstat` (czytelność), `trafilatura` (wyciąganie tekstu ze stron), `fonttools` i
`scipy`, a także bibliotekę `copylib` z odmianą fraz, zdaniami, frekwencjami i bazą kolokacji.

Co robi `python-copy`:

- odmienia frazy przez przypadki i liczebniki (`copylib.odmiana`),
- dopasowuje formę słowa do zdania (`dopasuj_forme`),
- podaje częstość słowa na skali Zipfa (`copylib.wspolne.zipf`),
- zapytuje bazę kolokacji (`copylib.wspolne.baza`),
- liczy sylaby i akcent, buduje klucze rymów (`copylib.fonetyka`),
- uruchamia własne skrypty copywritera.

Czego `python-copy` nie robi:

- nie jest gotowym poleceniem do jednej czynności (do tego `synonimy`, `kolokacje`, `odmiana`, `rymy`, `rytm`),
- nie sprawdza pisowni i interpunkcji (to `copy-sprawdz`, `languagetool`),
- nie ocenia całego tekstu (to `copy-redakcja`),
- nie ma dostępu do sieci poza tym, co udostępnia piaskownica.

## 2. Kiedy użyć `python-copy`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| własny skrypt: odmiana nazw w szablonie produktu | `python-copy skrypt.py` |
| masowa analiza fonetyczna lub frekwencyjna słów | `python-copy` z `copylib` |
| generator wariantów z odmianą i rymami | `python-copy` |
| dostęp do danych warsztatu (rymy, kolokacje) z kodu | `python-copy` |
| jedno słowo: synonim | `synonimy` |
| jedno słowo: z czym się łączy | `kolokacje` |
| jedna fraza: odmiana | `odmiana` |
| rymy, rytm, slogany | `rymy`, `rytm` (skill `copy-slogany-naglowki`) |
| redakcja całego tekstu | `copy-redakcja` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `python-copy` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/python-copy` |
| program i biblioteka | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/` |
| dane (tylko do odczytu) | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane` |
| wersje | Python 3.12.14, morfeusz2 1.99.15, wordfreq 3.1.1 |
| dziedzina w rejestrze | dokumenty |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `python-copy -c "import morfeusz2, wordfreq, copylib.odmiana"` |
| powiązane polecenia | `synonimy`, `kolokacje`, `odmiana`, `rymy`, `rytm` |

Gdzie działa:

- na `danaco-nexus` polecenie `python-copy` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Wszystko działa lokalnie: tekst klienta nie wychodzi z serwera, a klucze API nie są potrzebne.

## 4. Składnia

```bash
python-copy skrypt.py
python-copy -c "KOD"
python-copy -c "from copylib.odmiana import odmien_fraze; print(odmien_fraze('nowa kolekcja', 'loc')[0])"
```

### Najważniejsze funkcje `copylib`

| Funkcja | Działanie |
|---|---|
| `odmien_fraze(fraza, przypadek, liczba=None)` | odmiana frazy; przypadki `nom gen dat acc inst loc voc` |
| `z_liczebnikiem(n, fraza)` | fraza z liczebnikiem, na przykład `5 nowych produktów` |
| `dopasuj_forme(lemat, forma_wzorcowa)` | lemat w formie wzorcowej |
| `wspolne.zipf(słowo)` | częstość na skali Zipfa |
| `wspolne.baza("kolokacje.sqlite")` | połączenie z bazą kolokacji |
| `fonetyka.liczba_sylab`, `akcent`, `klucz_rymu`, `podzial_na_sylaby` | fonetyka polska |

Szczegóły odmiany, liczebników, nazw obcych i wołacza: `references/copylib-odmiana-i-szablony.md`. Dane,
tabele bazy kolokacji, skala Zipfa i licencje: `references/dane-warsztatu-i-kolokacje.md`.

## 5. Zasady działania

1. Skrypty uruchamiaj poleceniem `python-copy`, nie zwykłym `python3`: tylko środowisko warsztatu ma `copylib`.
2. Orzeczenie też zależy od liczebnika („Została 1 sztuka”, „Zostały 3 sztuki”, „Zostało 5 sztuk”): odmień
   rzeczownik i orzeczenie tą samą regułą.
3. Marki i nazwy obce zostaw w mianowniku po rzeczowniku pospolitym („z ekspresem Aroma 3000”).
4. W formalnej korespondencji używaj wołacza („Szanowna Pani Anno”), nie mianownika.
5. Dane są tylko do odczytu. Własne zestawienia zapisuj w katalogu zadania.
6. Mocne słowa (idealny, najlepszy) w tekście reklamowym sprawdź prawnie (`copy-claimy`).
7. Dane źródłowe (Wikisłownik, FineWeb-2) mają licencje wymagające atrybucji przy publikowaniu fragmentów.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: biblioteki środowiska

```bash przepis
python-copy -c "import morfeusz2, wordfreq, copylib.odmiana; print('importy-ok')"
# oczekiwane: importy-ok
```

### Przepis 2: wersja Pythona

```bash przepis
python-copy -c "import sys; print(sys.version.split()[0])"
# oczekiwane: 3.12
```

### Przepis 3: odmiana frazy w miejscowniku

```bash przepis
python-copy -c "from copylib.odmiana import odmien_fraze; print(odmien_fraze('nowa kolekcja', 'loc')[0])"
# oczekiwane: nowej kolekcji
```

### Przepis 4: odmiana nazwy produktu w dopełniaczu

```bash przepis
python-copy -c "from copylib.odmiana import odmien_fraze; print(odmien_fraze('ekspres do kawy', 'gen')[0])"
# oczekiwane: ekspresu do kawy
```

### Przepis 5: liczebnik z frazą

```bash przepis
python-copy -c "from copylib.odmiana import z_liczebnikiem; print(z_liczebnikiem(5, 'nowy produkt'))"
# oczekiwane: 5 nowych produktów
```

### Przepis 6: dopasowanie formy synonimu

```bash przepis
python-copy -c "from copylib.odmiana import dopasuj_forme; print(dopasuj_forme('błyskawiczny', 'szybkiego'))"
# oczekiwane: błyskawicznego
```

### Przepis 7: opisy z odmianą rzeczownika i orzeczenia

```bash przepis
python-copy $SKILL_DIR/scripts/opisy-z-odmiana.py
# oczekiwane: Zostały 3 ostatnie sztuki
# oczekiwane: Zostało 5 ostatnich sztuk
# oczekiwane: Została 1 ostatnia sztuka
```

### Przepis 8: częstość słowa

```bash przepis
python-copy -c "from copylib.wspolne import zipf; print('zipf-ok' if zipf('kawa') > 4 else 'zipf-blad')"
# oczekiwane: zipf-ok
```

### Przepis 9: kolokacje smaku z bazy

```bash przepis
python-copy $SKILL_DIR/scripts/zestawienie-kolokacji.py smak --limit 10
# oczekiwane: słodki
```

Skrypt zwraca przymiotniki najsilniej związane ze słowem „smak” (kolumny: lemat, liczba wystąpień, logDice).

### Przepis 10: własny produkt w szablonie

```bash przepis-bez-uruchomienia
# powód: wynik zależy od frazy i liczby podanych przez zleceniodawcę, nie ma stałej wartości kontrolnej
python-copy $SKILL_DIR/scripts/opisy-z-odmiana.py "kubek ceramiczny:4" "talerz głęboki:22"
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: copylib` | zwykły `python3` | `python-copy` |
| odmiana zostawia słowo bez zmian | marka lub nazwa obca | rzeczownik pospolity przed nazwą |
| zła odmiana homonimu (na przykład „zamek”) | wybrany homonim o częstszej formie | fraza z określeniem („zamek błyskawiczny”) |
| orzeczenie niezgodne z liczebnikiem | tylko rzeczownik odmieniony | funkcja `forma_czasownika` ze skryptu |
| „Pani Anna” w mailu formalnym | mianownik zamiast wołacza | `odmien_fraze('Pani Anna', 'voc')` |
| `brak danych: ...sqlite` | brak dostępu do katalogu danych | uprawnienia, ścieżka, `WARSZTAT_COPY` |
| zapytanie do bazy nic nie zwraca | `w2` nie jest lematem albo za wysokie `n` | forma podstawowa, niższe `--min-n` |
| tekst klienta w publikacji z danymi źródłowymi | brak atrybucji | podaj źródło Wikisłownika i korpusu |

## 8. Weryfikacja wyniku

1. `python-copy -c "import morfeusz2, wordfreq, copylib.odmiana"` kończy się bez błędu.
2. Odmiana sprawdzona na kilku przypadkach i liczbach (1, 2, 5, 12, 22, 25).
3. Orzeczenie zgodne z liczebnikiem w szablonach dynamicznych.
4. Nazwy obce po rzeczowniku pospolitym.
5. Wołacz w zwrotach grzecznościowych.
6. Słowa o niskiej częstości (Zipf poniżej 3) użyte świadomie.

## 9. Scenariusze zleceń

### Scenariusz A: szablon opisu produktu z odmianą

1. Zbierz nazwy produktów i liczby sztuk.
2. Użyj `odmien_fraze` dla przypadków i `z_liczebnikiem` dla liczebników.
3. Dobierz formę orzeczenia (`forma_czasownika`).
4. Sprawdź wynik na liczbach 1, 2, 5, 12, 22.

### Scenariusz B: personalizacja mailingu

1. Kolumna `imie_wolacz` z `odmien_fraze(imie, 'voc')`.
2. Zwroty „Szanowna Pani Anno”, „Drogi Panie Tomaszu”.
3. Dla zwrotu luźnego zdecyduj według karty tonu marki.

### Scenariusz C: analiza słów z listy

1. Wczytaj słowa z pliku.
2. Dla każdego `zipf(słowo)` i, jeśli trzeba, zapytanie do bazy kolokacji.
3. Zapisz wynik w katalogu zadania.

### Scenariusz D: paleta przymiotników dla produktu

1. `python-copy scripts/zestawienie-kolokacji.py SŁOWO --wzorzec przym+rzecz`.
2. Wybierz przymiotniki o wysokim logDice i znanej częstości.
3. Sprawdź prawnie mocne słowa.

## 10. Lista kontrolna

- [ ] uruchomienie przez `python-copy`,
- [ ] odmiana rzeczownika i orzeczenia zgodna z liczebnikiem,
- [ ] marki po rzeczowniku pospolitym,
- [ ] wołacz w korespondencji formalnej,
- [ ] częstość słów sprawdzona dla szerokiego odbiorcy,
- [ ] wyniki zapisane w katalogu zadania.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| lemat | forma podstawowa wyrazu |
| przypadek | mianownik, dopełniacz, celownik, biernik, narzędnik, miejscownik, wołacz |
| kolokacja | typowe połączenie wyrazów |
| logDice | miara siły związku wyrazów, od 0 do 14 |
| Zipf | skala częstości słowa, od 1 do 7 |
| homonim | wyraz o tej samej formie i innym znaczeniu |
| konkordancja | zdania z danym słowem z korpusu |
| SGJP | słownik gramatyczny języka polskiego używany przez Morfeusza |

## 12. Mapa: cel i funkcja

| Cel | Funkcja |
|---|---|
| nazwa w dopełniaczu | `odmien_fraze(fraza, 'gen')` |
| nazwa w miejscowniku | `odmien_fraze(fraza, 'loc')` |
| imię w wołaczu | `odmien_fraze(imie, 'voc')` |
| liczebnik z frazą | `z_liczebnikiem(n, fraza)` |
| synonim w formie ze zdania | `dopasuj_forme(lemat, forma)` |
| częstość słowa | `wspolne.zipf(słowo)` |
| kolokacje z bazy | `wspolne.baza('kolokacje.sqlite')` |
| liczba sylab | `fonetyka.liczba_sylab(słowo)` |
| klucz rymu | `fonetyka.klucz_rymu(słowo)` |

## 13. Wzorce wywołań

Odmiana jednej frazy:

```bash
python-copy -c "from copylib.odmiana import odmien_fraze; print(odmien_fraze('nowa kolekcja', 'loc')[0])"
```

Liczebnik z frazą:

```bash
python-copy -c "from copylib.odmiana import z_liczebnikiem; print(z_liczebnikiem(22, 'nowy produkt'))"
```

Szablon opisów z własnymi produktami:

```bash
python-copy scripts/opisy-z-odmiana.py "kubek ceramiczny:4" "talerz głęboki:22"
```

Zestawienie kolokacji czasowników z rzeczownikiem:

```bash
python-copy scripts/zestawienie-kolokacji.py oferta --wzorzec czas+rzecz --limit 10
```

Częstość listy słów z pliku:

```bash
python-copy -c "
from copylib.wspolne import zipf
for linia in open('slowa.txt', encoding='utf-8'):
    slowo = linia.strip()
    print(slowo, round(zipf(slowo), 2))
"
```

Nazwy plików i frazy zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Brak modułu.** Sprawdź, że używasz `python-copy`.
2. **Odmiana bez zmian.** Nazwa obca lub marka: dodaj rzeczownik pospolity.
3. **Zła forma homonimu.** Dodaj określenie do frazy.
4. **Niezgodne orzeczenie.** Użyj reguły liczebnika dla czasownika.
5. **Brak danych.** Sprawdź dostęp do katalogu danych i zmienną `WARSZTAT_COPY`.
6. **Puste zapytanie do bazy.** Podaj lemat i obniż próg `n`.

## 15. Szablon notatki ze skryptu

1. Cel skryptu i jego wejście.
2. Użyte funkcje `copylib`.
3. Wartości testowe (liczby 1, 2, 5, 12, 22, 25) i wyniki.
4. Znane ograniczenia (marki obce, homonimy).
5. Miejsce zapisu wyników.

Zasady notatki: dane klienta nie trafiają do notatki ani do repozytorium.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| jedna fraza do odmiany | polecenie `odmiana`, nie skrypt |
| wiele fraz w szablonie | `python-copy` ze skryptem |
| nazwa produktu to marka obca | rzeczownik pospolity przed marką |
| odbiorca szeroki | słowa o Zipf co najmniej 3,5 |
| ton luksusowy | świadomie rzadsze słowa |
| mocne słowo w reklamie | sprawdzenie prawne |

## 17. Czego nie robić

- Nie uruchamiaj skryptów zwykłym `python3`.
- Nie odmieniaj nazw obcych w nieoczywisty sposób: zostaw po rzeczowniku pospolitym.
- Nie wpisuj „produkt(y/ów)” w szablonach dynamicznych.
- Nie kopiuj akapitów z korpusu do tekstów klienta.
- Nie zapisuj wyników w katalogu danych (tylko do odczytu).

## 18. Pomiary

Sprawdzone 01.10.2026:

| Element | Wynik |
|---|---|
| `odmien_fraze('ekspres do kawy', 'gen')` | `ekspresu do kawy` |
| `z_liczebnikiem(5, 'nowy produkt')` | `5 nowych produktów` |
| `dopasuj_forme('błyskawiczny', 'szybkiego')` | `błyskawicznego` |
| zapytanie o przymiotniki słowa „smak” | słodki (2192; 8,24), niepowtarzalny (7,83), gorzki, wyrazisty (7,63) |
| polecenia `synonimy`, `kolokacje`, `odmiana` | około 0,3 s, 0,1 s i 0,3 s |

## 19. Łączenie z innymi programami

- `synonimy`, `kolokacje`, `odmiana`: gotowe polecenia na tych samych funkcjach.
- `rymy`, `rytm`: rymy i rytm (fonetyka z `copylib`).
- `copy-styl`, `czytelnosc`: redakcja tekstu po odmianie.
- `languagetool`, `copy-sprawdz`: pisownia i interpunkcja.
- `bielik`: generowanie wariantów lokalnym modelem, potem sprawdzanie słów.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Odmień nazwy produktów w szablonie” | `odmien_fraze` w skrypcie, test na liczbach |
| „Napraw »5 produkt« w koszyku” | `z_liczebnikiem` i `forma_czasownika` |
| „Wołacz w mailu” | `odmien_fraze(imie, 'voc')` |
| „Które przymiotniki pasują do smaku” | `zestawienie-kolokacji.py smak` |
| „Częstość słów z listy” | `wspolne.zipf` w pętli |

Po każdym zleceniu zapisz w raporcie: funkcje, wartości testowe i znane ograniczenia.

## 21. Kolejność pracy od początku

1. Ustal, jakie frazy i liczby występują w szablonie.
2. Sprawdź odmianę dla wszystkich przypadków i liczb.
3. Dopasuj orzeczenie.
4. Uruchom na danych zleceniodawcy i oceń wyniki.
5. Zapisz skrypt w katalogu zadania.

## 21a. Reguły liczebników do szablonów

| Liczba | Forma rzeczownika | Forma orzeczenia |
|---|---|---|
| 1 | mianownik liczby pojedynczej | „Została” |
| 2, 3, 4 (poza 12, 13, 14) | mianownik liczby mnogiej | „Zostały” |
| 22, 23, 24 | mianownik liczby mnogiej | „Zostały” |
| 0, 5 do 21, 25 i dalsze | dopełniacz liczby mnogiej | „Zostało” |
| ułamki | dopełniacz liczby pojedynczej | „Zostało” |

Test szablonu zawsze wykonuj na liczbach 1, 2, 5, 12, 22 i 25: tam najczęściej widać błędy.

## 21b. Skala Zipfa w pracy

| Zipf | Zastosowanie |
|---|---|
| co najmniej 3,5 | słowa dla szerokiego odbiorcy |
| od 3 do 3,5 | słowa znane, ale rzadsze, dopuszczalne |
| poniżej 3 | rzadkie: tylko świadomie (branżowe, luksusowe, dla efektu) |
| poniżej 2 | bardzo rzadkie lub specjalistyczne |

Wartość odczytasz funkcją `zipf(słowo)`. Przykłady ze skali: „kawa” i „oferta” to około 5, „ekspres” i
„rabat” około 4, „aromatyczny” około 3.

## 21c. Pytania do zleceniodawcy

1. Jakie frazy i nazwy produktów występują w szablonie, w tym marki obce?
2. Jaki jest zakres liczb (od 0 do ilu)?
3. Czy tekst jest formalny (wołacz, tytuły), czy swobodny?
4. Kto jest odbiorcą: szeroki czy specjalistyczny (próg Zipfa)?
5. Gdzie trafią wyniki i czy zawierają dane osobowe?

Odpowiedzi przesądzają o przypadkach, liczebnikach, progu częstości i miejscu zapisu.

## 21d. Typowe skutki pomyłek

| Pomyłka | Skutek |
|---|---|
| zapis „produkt(y/ów)” | niepoprawny tekst dla klienta |
| rzeczownik odmieniony, orzeczenie nie | „Zostało 3 sztuki” zamiast „Zostały 3 sztuki” |
| marka odmieniona na siłę | zmieniony znak towarowy |
| mianownik w zwrocie grzecznościowym | błąd w korespondencji formalnej |
| akapity z korpusu w tekście klienta | naruszenie praw autorów |
| zapis wyników w katalogu danych | błąd uprawnień (katalog tylko do odczytu) |

## 21e. Struktura skryptu szablonu

1. Dane wejściowe: lista nazw i liczb (plik albo argumenty).
2. Funkcje pomocnicze: orzeczenie, liczebnik, odmiana.
3. Funkcja budująca zdanie dla jednego rekordu.
4. Pętla po rekordach z wypisaniem wyniku.
5. Test na liczbach granicznych (1, 2, 5, 12, 22, 25).

Wzorzec: `scripts/opisy-z-odmiana.py`.

## 22. Licencja programu

Python: licencja PSF. Morfeusz 2 i SGJP: BSD-2-Clause. wordfreq: Apache-2.0 (dane CC BY-SA 4.0). Biblioteka
`copylib`: własność Danaco. Dane warsztatu: Wikisłownik CC BY-SA 3.0 i GFDL, FineWeb-2 ODC-BY 1.0, plWordNet
(użycie komercyjne dozwolone).

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/copylib-odmiana-i-szablony.md` | gdy piszesz szablon z odmianą, liczebnikami, markami obcymi lub wołaczem |
| `references/dane-warsztatu-i-kolokacje.md` | gdy zapytujesz bazę kolokacji, sprawdzasz częstość słów albo licencje danych |
| `scripts/opisy-z-odmiana.py` | gdy potrzebujesz wzorca generatora opisów z odmianą i zgodnym orzeczeniem (przepisy 7 i 10) |
| `scripts/zestawienie-kolokacji.py` | gdy potrzebujesz zestawienia kolokacji słowa z bazy (przepis 9) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-copy` · danaco-id-0437 · plik `SKILL.md`
