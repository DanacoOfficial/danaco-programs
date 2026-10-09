---
name: rymy
description: "rymy: rymy do sloganów i haseł – polskie z zapisu fonetycznego i akcentu (dokładne, męskie, przybliżone, asonanse; 228 tys. słów według częstości) oraz angielskie z CMUdict (--en). Sięgaj po rymy przy „rym do sloganu lub hasła”, „nazwa produktu, która się rymuje”, „asonans do rytmicznego hasła”, „rymy angielskie do claimu EN”, „wymyśl slogan z rymem”. Opcje: --rodzaj, --klasa (rzeczownik, przymiotnik, czasownik, przysłówek), --sylaby, --min-zipf, --limit, --nazwy, --obce, --json, --en. Brzmienie gotowego hasła ocenia rytm, ranking nagłówków copy-naglowki, prawną stronę claimów copy-claimy."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rymy (warsztat-copy): kod na potrzeby Danaco; dane: wordfreq (Apache-2.0, dane CC BY-SA 4.0), Morfeusz 2 (BSD), CMUdict (BSD-2-Clause)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0447
  program: rymy
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0"
---

# rymy — rymy polskie i angielskie do sloganów

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Polecenie `rymy` podaje rymy do słowa lub frazy.
Polskie rymy liczy z zapisu fonetycznego i akcentu, a angielskie bierze z CMUdict.

Co potrafi:

- rymy dokładne, męskie, przybliżone i asonanse;
- wybór części mowy (rzeczownik, przymiotnik, czasownik, przysłówek);
- filtr według częstości słowa i liczby sylab;
- wynik w formacie JSON dla skryptów;
- rymy angielskie (`--en`).

Słownik zawiera 228 tys. polskich słów uporządkowanych według częstości.
Wszystko działa lokalnie i w czasie krótszym niż sekunda.

### Kiedy użyć `rymy`

- rym do sloganu lub hasła;
- nazwa produktu, która się rymuje;
- asonans do rytmicznego hasła;
- rymy angielskie do claimu w języku angielskim.

### Kiedy nie używać

- Ocena brzmienia gotowego hasła: `rytm`.
- Ranking nagłówków pod kanał: `copy-naglowki`.
- Dobór pojedynczego słowa, synonimy, odmiana: `copy-slowo`.
- Prawna ocena claimu: `copy-claimy`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| ocena brzmienia hasła (sylaby, metrum, aliteracje) | `rytm` | osobny skill |
| ranking nagłówków, tematów e-maili, tytułów | `copy-naglowki` | osobny skill |
| synonimy i dobór słowa | `copy-slowo` | do wyrównania liczby sylab |
| prawna ocena claimu | `copy-claimy` | każdy finalista |
| limity znaków kanału | `copy-limity` | przed publikacją |
| ton marki | `copy-ton` | zgodność wariantów |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/rymy` |
| Program | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/rymy.py` |
| Słownik rymów | `dane/rymy.sqlite` (228 165 słów) |
| Fonetyka | `copylib/fonetyka.py` |
| Zależności | wordfreq, Morfeusz 2, pronouncing (CMUdict) |
| Wersja | 1.0 (warsztat-copy 2026-10-01) |
| Opis w rejestrze | `danaco-id-0447`, dział `dokumenty` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dokumenty`.

## 4. Opcje i wzorce wywołań

```
rymy SŁOWO [--rodzaj RODZAJ …] [--klasa KLASA] [--sylaby N] [--min-zipf X] [--limit N] [--nazwy] [--obce] [--json] [--en]
```

| Opcja | Działanie |
|---|---|
| `--rodzaj` | `dokladne`, `meskie`, `przyblizone`, `asonanse` (jeden lub kilka) |
| `--klasa` | `rzecz`, `przym`, `czas`, `przysł` |
| `--sylaby N` | liczba sylab rymowanych słów |
| `--min-zipf X` | próg częstości; domyślnie 2,5 |
| `--limit N` | liczba wyników |
| `--nazwy` | imiona i nazwy miast |
| `--obce` | słowa nieznane słownikowi |
| `--wulgarne` | domyślnie pomijane |
| `--json` | wynik maszynowy |
| `--en` | rymy angielskie z CMUdict |

Pełny opis rodzajów rymów i polskiej prozodii: `references/rodzaje-rymow-i-opcje.md`.

### Wzorce wywołań

Rymy do słowa:

```
rymy kawa
```

Rymy dokładne i przybliżone do przymiotników:

```
rymy promocja --rodzaj dokladne przyblizone --klasa przym
```

Rymy angielskie:

```
rymy price --en
```

Rymy dokładne i męskie, dwanaście wyników:

```
rymy smak --rodzaj dokladne meskie --limit 12
```

Rymy do frazy (liczony jest ostatni wyraz):

```
rymy "smak lata"
```

## 5. Zasady pracy

- **Rym liczony fonetycznie.** Zapis nie decyduje; ważne jest brzmienie od samogłoski akcentowanej.
- **Zaczynaj od rymów dokładnych.** Potem przybliżone i asonanse.
- **Szukaj rymów do słów niosących sens.** Rym łączy dwie strony obietnicy.
- **Unikaj rymów gramatycznych.** Ogranicz `--klasa`, by rymować różne części mowy.
- **Sprawdź brzmienie.** `rytm` ocenia regularność i symetrię członów.
- **Sprawdź claim.** Hasło zawierające superlatyw lub ocenę przechodzi `copy-claimy`.
- **Czytaj na głos.** Rym ma działać w mowie, nie tylko w zapisie.

### Polska prozodia w pigułce

- **Akcent** pada na przedostatnią sylabę (pa-MIĘ-ci, KA-wa).
- Wyjątki: czas przeszły 1. i 2. osoby liczby mnogiej (zro-BI-li-śmy), tryb przypuszczający (zro-BI-li-by-śmy) i część wyrazów z -yka/-ika (ma-te-MA-ty-ka; potocznie ma-te-ma-TY-ka).
- **Klityki**: jednosylabowe przyimki, spójniki, „się” i krótkie zaimki (mi, ci, go) nie mają akcentu.
- **Sylaby**: ich liczba równa się liczbie samogłosek (ą i ę też), ale „i” przed samogłoską po spółgłosce tylko zmiękcza (sia-no ma 2 sylaby, ka-wiar-nia ma 3).
- **Rym dokładny** liczy się od samogłoski akcentowanej: kawa to -awa (żeński), dom to -om (męski).
- Rym ortograficzny to nie to samo co fonetyczny: „chleb” i „sklep” rymują się dzięki ubezdźwięcznieniu (-ep).
- **Trochej** (Xx Xx) jest naturalnym rytmem polszczyzny, dlatego hasła trocheiczne brzmią gładko.

### Slogan, hasło kampanii, nagłówek: czym się różnią

| Rodzaj | Zadanie | Długość |
|---|---|---|
| slogan, tagline marki | pozycjonowanie, zapamiętanie na lata | 2–6 słów, najwyżej 12 sylab |
| hasło kampanii | jedna idea kampanii (sezon, premiera) | 3–8 słów |
| nagłówek hero (H1) | co dostaję i dlaczego teraz | 4–12 słów, 25–70 znaków |
| nagłówek sekcji (H2) | korzyść konkretnej sekcji | 3–8 słów |
| temat e-maila | otwarcie wiadomości | 25–50 znaków |
| nagłówek Google Ads | dopasowanie do zapytania i wyróżnik | najwyżej 30 znaków |

Rym przydaje się przede wszystkim w sloganie i haśle kampanii. W nagłówku liczy się korzyść i konkret.

### Bank kątów do burzy wariantów

| Kąt | Pytanie do briefu | Szkielet |
|---|---|---|
| Wynik | jaki mierzalny efekt? | „[Efekt liczbowy] w [czas]” |
| Ból | czego klient ma dość? | „Koniec z [ból]. [Rozwiązanie]” |
| Łatwość | ile wysiłku to zajmuje? | „[Efekt] jednym [kliknięciem]” |
| Oszczędność | ile zaoszczędzi? | „Oszczędź [kwota lub czas] na [czynność]” |
| Dowód | kto już korzysta? | „[Liczba] [klientów] [robi X] z [marka]” |
| Porównanie | z czym klient porównuje? | „[Cecha] jak [punkt odniesienia], [przewaga]” |
| Tożsamość | kim chce być klient? | „Dla tych, którzy [wartość]” |
| Ciekawość | co go zaskoczy? | „Dlaczego [nieoczywisty fakt]?” |

### Przykład: hasło z rymu „cena” i „ocena”

1. Obietnica: dobra jakość w niskiej cenie.
2. Słowa kluczowe: „cena” i „jakość”.
3. Rym do „cena”: `rymy cena --rodzaj dokladne --min-zipf 2 --limit 20` daje m.in. „ocena”.
4. Wariant pierwszy: „Niska cena, wysoka ocena”.
5. Ocena brzmienia: `rytm` daje 77/100 (człony 4 i 6 sylab).
6. Wariant drugi: „Niska cena, świetna ocena”, czyli 82/100 (człony 4 i 5 sylab).
7. Claim „świetna ocena” wymaga źródła oceny; sprawdź `copy-claimy`.

## 6. Przepisy

Przepisy nie wymagają plików wejściowych.

### 6.1. Próba działania z rejestru

```bash przepis
rymy kawa --limit 3 > /dev/null && echo rymy-dzialaja
# oczekiwane: rymy-dzialaja
```

### 6.2. Rymy dokładne do słowa „kawa”

```bash przepis
rymy kawa --rodzaj dokladne --limit 20 | awk '/sprawa/ {print "jest-sprawa"; exit}'
# oczekiwane: jest-sprawa
```

### 6.3. Rym do „cena”

```bash przepis
rymy cena --rodzaj dokladne --min-zipf 2 --limit 20 | awk '/ocena/ {print "jest-ocena"; exit}'
# oczekiwane: jest-ocena
```

Z rymu „cena” i „ocena” powstaje hasło „Niska cena, wysoka ocena”.

### 6.4. Rym do „zdrowie”

```bash przepis
rymy zdrowie --rodzaj dokladne --limit 20 | awk '/głowie/ {print "jest-glowie"; exit}'
# oczekiwane: jest-glowie
```

### 6.5. Rym do czasownika

```bash przepis
rymy oszczędzasz | awk '/spędzasz/ {print "jest-spedzasz"; exit}'
# oczekiwane: jest-spedzasz
```

### 6.6. Rymy angielskie

```bash przepis
rymy price --en | awk '/nice/ {print "jest-nice"; exit}'
rymy fun --en --limit 8 | awk '/sun/ {print "jest-sun"; exit}'
# oczekiwane: jest-nice
# oczekiwane: jest-sun
```

### 6.7. Rymy przymiotnikowe z kilku rodzajów

```bash przepis
rymy promocja --rodzaj dokladne przyblizone --klasa przym --limit 5 > /dev/null && echo klasa-ok
# oczekiwane: klasa-ok
```

### 6.8. Rym do frazy

```bash przepis
rymy "smak lata" --limit 3 > /dev/null && echo fraza-ok
# oczekiwane: fraza-ok
```

### 6.9. Wynik maszynowy

```bash przepis
rymy kawa --json --limit 3 | head -c 1 | awk '$0 ~ /[\[{]/ {print "json"}'
# oczekiwane: json
```

### 6.10. Rymy do nazwy własnej

```bash przepis-bez-uruchomienia
# powód: wynik zależy od zawartości słownika nazw własnych, bez stałej wartości do porównania
rymy Aroma --nazwy --rodzaj dokladne przyblizone asonanse --limit 15
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| mało wyników | słowo rzadkie albo nietypowa końcówka | `--rodzaj przyblizone asonanse`, `--min-zipf 1.5` |
| rymy „gramatyczne” (-anie z -anie) | ta sama końcówka fleksyjna | `--klasa` innej części mowy |
| akcent w złym miejscu | wyraz obcy albo wyjątek (-yka) | traktuj wzór orientacyjnie; czytaj na głos |
| brak rymów do nazwy własnej | nazwa spoza słownika | `--nazwy` albo `--obce` |
| rym psuje sens | rym wymuszony | wybierz rym łączący dwie strony obietnicy |
| rym bez rytmu | człony o różnej liczbie sylab | oceń `rytm` i wyrównaj sylaby |

## 8. Weryfikacja wyniku

- Rym brzmi na głos jak rym (rymy dokładne i męskie sprawdzaj słuchem).
- Hasło oceniono `rytm`: regularność metrum i symetria członów.
- Claim w haśle przeszedł `copy-claimy`.
- Slogan mieści się w limicie kanału (`copy-limity`).
- Wybrano 2–4 warianty różnych kątów do testu.

## 9. Licencja programu

Słownik rymów pochodzi z list wordfreq (Apache-2.0, dane CC BY-SA 4.0) i Morfeusza 2 (BSD).
CMUdict (BSD-2-Clause) jest używany przez pakiet pronouncing (BSD).
Kod warsztatu powstał na potrzeby Danaco.

Wygenerowane rymy nie są chronione licencją tych źródeł.

## 10. Procedury krok po kroku

### 10.1. Rym do sloganu

1. Ustal obietnicę i dwa lub trzy słowa kluczowe.
2. Dla każdego słowa: `rymy SŁOWO --rodzaj dokladne --limit 20`.
3. Jeśli wyników mało, dodaj `przyblizone` i `asonanse`.
4. Zestaw rym z drugim słowem kluczowym w sloganie dwuczłonowym.
5. Oceń: `rytm "slogan"`.
6. Sprawdź claim: `copy-claimy`.

### 10.2. Nazwa produktu, która się rymuje

1. Wybierz słowo opisujące produkt.
2. Znajdź rymy: `rymy SŁOWO --rodzaj dokladne przyblizone --limit 30`.
3. Zbuduj 5–10 nazw z rymem.
4. Sprawdź, czy nazwa nie jest zajęta (rejestry znaków, domena).
5. Przeczytaj nazwę na głos.

### 10.3. Rym angielski do claimu

1. Uruchom `rymy SŁOWO --en --limit 12`.
2. Sprawdź akcent i naturalność frazy.
3. Oceń brzmienie: `rytm "claim" --en`.

### 10.4. Rym z marką

1. Znajdź rymy do nazwy marki (`--nazwy`, `--obce` przy nazwach spoza słownika).
2. Dokładne rymy dają najsilniejszy efekt, asonanse słabszy, ale dopuszczalny.
3. Sprawdź, czy marka stoi w miejscu akcentowanym.
4. Oceń hasło: `rytm "hasło" --marka MARKA`.

### 10.5. Seria wariantów do wyboru

1. Zapisz warianty w pliku, jeden w wierszu.
2. Oceń je: `rytm --plik warianty.txt --sortuj`.
3. Wybierz 2–4 różne kąty do testu.

### 10.6. Zapis rymów do dalszej obróbki

1. Użyj `--json`.
2. Przekaż wynik do `jq` lub skryptu.
3. Filtruj według liczby sylab lub części mowy opcjami `--sylaby` i `--klasa`.

### 10.7. Hasło kampanii sezonowej

1. Zapisz ideę kampanii w jednym zdaniu (sezon, premiera, oferta).
2. Wybierz dwa słowa niosące sens i znajdź rymy dokładne.
3. Ułóż hasło dwuczłonowe o podobnej liczbie sylab w członach.
4. Oceń `rytm`, popraw symetrię krótszym lub dłuższym słowem.
5. Sprawdź, czy hasło nie zawiera claimu bez pokrycia.

### 10.8. Rym, gdy brakuje dokładnego

1. Zacznij od `--rodzaj przyblizone`.
2. Dodaj `asonanse` i zmniejsz `--min-zipf`, by dopuścić rzadsze słowa.
3. Spróbuj rymu męskiego (`--rodzaj meskie`) dla krótszego, mocniejszego zakończenia.
4. Zmień słowo kluczowe na synonim i szukaj ponownie (`synonimy` w `copy-slowo`).

### 10.9. Kontrola poprawności rymu na głos

1. Przeczytaj oba człony na głos, z naturalnym akcentem.
2. Sprawdź, czy akcent pada na rymowane sylaby.
3. Upewnij się, że rym nie jest „gramatyczny” (te same końcówki).
4. Porównaj z oceną `rytm` i wybierz wariant, który brzmi najlepiej.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| rym dokładny | identyczne brzmienie od samogłoski akcentowanej |
| rym męski | rym na ostatniej sylabie |
| rym przybliżony | te same samogłoski i podobne klasy spółgłosek |
| asonans | zgodność samogłosek od akcentu |
| akcent | w polszczyźnie zwykle na przedostatniej sylabie |
| klityka | wyraz bez własnego akcentu (przyimek, spójnik, „się”) |
| zipf | miara częstości słowa; wyższa to słowo częstsze |
| CMUdict | słownik wymowy angielskiej |
| asonans a rym | asonans zgadza samogłoski, rym także spółgłoski |

## 12. Najczęstsze pytania

**Jak znaleźć rym do słowa?**
`rymy SŁOWO`; dla ostrzejszego wyboru dodaj `--rodzaj`.

**Czym różni się rym męski od dokładnego?**
Męski dotyczy ostatniej sylaby, dokładny całego brzmienia od akcentu.

**Dlaczego rymy są „gramatyczne”?**
Te same końcówki fleksyjne; zmień `--klasa`.

**Czy działa dla angielskiego?**
Tak, z opcją `--en` (CMUdict).

**Jak dostać wynik w JSON?**
`--json`.

**Jak ograniczyć do słów znanych?**
Domyślnie `--min-zipf 2.5`; zwiększ próg, by dostać tylko częste słowa.

**Czy mogę rymować nazwę marki?**
Tak, z `--nazwy` albo `--obce`.

**Czy rym zastępuje ocenę brzmienia?**
Nie. Brzmienie ocenia `rytm`.

**Ile sylab powinny mieć człony hasła?**
Najlepiej tyle samo albo różnić się o jedną; symetria członów podnosi ocenę w `rytm`.

**Czy rymy wulgarne są pokazywane?**
Nie, domyślnie są pomijane (`--wulgarne` je włącza).

**Jak dopuścić słowa rzadsze?**
Obniż `--min-zipf`, na przykład do 1,5.

**Jak ograniczyć rymy do słów dwusylabowych?**
`--sylaby 2`.

**Czy słownik zawiera nazwy miast i imiona?**
Po dodaniu `--nazwy`.

**Czy rym angielski wymaga innej składni?**
Nie, tylko opcji `--en`.

**Gdzie zapisać wybrane warianty?**
W pliku w katalogu projektu, jeden wariant w wierszu, do oceny `rytm --plik`.

## 13. Lista kontrolna przed oddaniem

- [ ] Rym dobrany do słów niosących sens.
- [ ] Wybrano właściwy rodzaj rymu (dokładny przed asonansem).
- [ ] Hasło ocenione `rytm`.
- [ ] Claim sprawdzony `copy-claimy`.
- [ ] Hasło przeczytane na głos.
- [ ] Limit znaków kanału sprawdzony.
- [ ] Wyniki zapisane w katalogu projektu.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/rodzaje-rymow-i-opcje.md](references/rodzaje-rymow-i-opcje.md) | gdy wybierasz rodzaj rymu, ustawiasz opcje, rymujesz po angielsku albo chcesz zrozumieć polską prozodię |
| [references/rym-w-sloganie-proces.md](references/rym-w-sloganie-proces.md) | gdy budujesz slogan z rymem, rymujesz markę albo łączysz `rymy` z `rytm` i `copy-claimy` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rymy` · danaco-id-0447 · plik `SKILL.md`
