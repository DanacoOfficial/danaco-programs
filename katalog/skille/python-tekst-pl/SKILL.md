---
name: python-tekst-pl
description: "python-tekst-pl to Python z Morfeuszem 2 (SGJP: lematy i odmiana przez przypadki) oraz Słowosiecią 4.2 w pakiecie wn: synonimy, hiperonimy, antonimy i definicje po polsku. Bazę Słowosieci wskazuje nakładka, więc wn działa bez konfiguracji. Sięgaj po ten skill, gdy zlecenie brzmi: synonimy do tekstu reklamowego we własnym skrypcie, odmiana nazwy firmy przez przypadki, lematy fraz kluczowych, kategorie nadrzędne do nawigacji sklepu, znaczenia słowa z definicjami, analiza morfologiczna słów polskich. Szybkie synonimy z wiersza poleceń daje tezaurus lub synonimy, gotową odmianę fraz odmiana, a składnię, encje i tematy python-nlp-pl."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Morfeusz 2 i SGJP: BSD-2-Clause; Słowosieć (plWordNet) 4.2: licencja plWordNet; pakiet wn: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie python-tekst-pl (nakładka ustawia bazę Słowosieci); pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0442
  program: python-tekst-pl
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "morfeusz2 1.99.15, plWN 4.2"
---

# python-tekst-pl — Morfeusz 2 i Słowosieć 4.2 w skryptach Pythona

## 1. Do czego służy i kiedy go użyć

`python-tekst-pl` uruchamia Pythona z gotowymi narzędziami do polskiej morfologii i słownictwa:

- **Morfeusz 2** (słownik SGJP, morfeusz2 1.99.15): lematy (formy podstawowe) i generowanie form, czyli odmiana przez przypadki;
- **Słowosieć 4.2** (plWordNet) w pakiecie `wn`: synonimy, hiperonimy (pojęcia nadrzędne), antonimy i definicje po polsku.

Nakładka sama wskazuje bazę Słowosieci programu, więc `import wn` działa bez ustawiania zmiennych. Program uruchamia się
poleceniem `python-tekst-pl skrypt.py` albo `python-tekst-pl -c "kod"`.

Użyj `python-tekst-pl`, gdy:

- potrzebne są synonimy do tekstu reklamowego we własnym skrypcie, a nie z wiersza poleceń;
- trzeba odmienić nazwę firmy lub produktu przez przypadki;
- trzeba sprowadzić frazy kluczowe do lematów (SEO, analiza);
- trzeba znaleźć kategorie nadrzędne dla nawigacji sklepu;
- trzeba przejrzeć znaczenia słowa wraz z definicjami.

## 2. Kiedy innego programu

| Pytanie | Program |
|---|---|
| szybkie synonimy z wiersza poleceń | `tezaurus` |
| synonimy w formie słowa z tekstu, z częstością i rejestrem | `synonimy` |
| gotowa odmiana fraz, liczebniki, wołacz | `odmiana` |
| składnia, encje i tematy | `python-nlp-pl` |
| typografia polskiego tekstu | `typograf` |
| pisownia | `hunspell`, `cspell` |

## 3. Instalacja, ścieżki i wersje

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-tekst-pl` |
| Morfeusz 2 | morfeusz2 1.99.15, słownik SGJP |
| Słowosieć | plWN 4.2 w pakiecie `wn` |
| baza Słowosieci | `/danaco-nexus/danaco-programs/tresci/tekst-pl/dane/slowosiec-4.2.sqlite` (ustawia nakładka) |
| test działania | `python-tekst-pl -c "import morfeusz2, wn; morfeusz2.Morfeusz().analyse('dom'); assert wn.Wordnet('plwn:4.2').synsets('dom')"` |

Nakładka zawsze ustawia `WN_DATA_DIR` na bazę Słowosieci programu; zmienna z otoczenia jest ignorowana. Inną bazę wskażesz
wyłącznie zmienną `TEKST_PL_WN_DATA_DIR`. Struktury wyników i pułapki API: `references/morfeusz-i-slowosiec.md`.

## 4. Najważniejsze wywołania

```python
import morfeusz2, wn
m = morfeusz2.Morfeusz()
m.analyse("domami")                     # interpretacje: (początek, koniec, (forma, lemat, tag, nazwy, kwalifikatory))
[f[0] for f in m.generate("dom") if f[2].startswith("subst")]   # formy rzeczownika
slowosiec = wn.Wordnet("plwn:4.2")
slowosiec.synsets("dom")[1].lemmas()    # synonimy w drugim znaczeniu: lokum, chata, własny kąt
```

| Element | Znaczenie |
|---|---|
| `x[2][1]` | lemat z wyniku `analyse`; bywa z dopiskiem po dwukropku („mieć:v1”), który odcinasz |
| `x[2][2]` | tag morfologiczny, na przykład `subst:pl:inst:f`; `ign` oznacza słowo nieznane |
| `generate(lemat)` | wszystkie formy; filtruj po tagu (`subst` to rzeczownik) |
| `synsets(słowo)` | znaczenia uporządkowane według znaczeń, nie według popularności |
| `lemmas()` | synonimy w danym znaczeniu |
| `definition()` | definicja znaczenia po polsku |
| `hypernyms()` | pojęcia nadrzędne (kategorie) |

## 5. Procedura: synonim do nagłówka z doborem znaczenia

1. Wypisz znaczenia: `python-tekst-pl $SKILL_DIR/scripts/synsety.py SŁOWO`.
2. Wybierz indeks znaczenia po definicji i lematach, a nie pierwszy z listy.
3. Odczytaj synonimy tego znaczenia (`lemmas()`), a kategorie nadrzędne przez `hypernyms()`.
4. Sprawdź częstość i rejestr wybranego synonimu programem `synonimy` (jeśli ma stanąć w tekście).
5. Odmień wybrany wyraz do formy z tekstu: `scripts/formy.py` dla słowa, `odmiana` dla frazy.
6. Zapisz w raporcie znaczenie (indeks i definicję), z którego pochodzi synonim.

## 6. Przepisy

Przepisy uruchamiane używają `python-tekst-pl` i skryptów paczki. Oczekiwane wartości pochodzą z wyników sprawdzonych 1 i
2 października 2026.

**Przepis 1. Test działania programu**

```bash przepis
python-tekst-pl -c "import morfeusz2, wn; morfeusz2.Morfeusz().analyse('dom'); assert wn.Wordnet('plwn:4.2').synsets('dom'); print('dziala')"
# oczekiwane: dziala
```

**Przepis 2. Lemat formy „domami”**

```bash przepis
python-tekst-pl -c "import morfeusz2; m=morfeusz2.Morfeusz(); print(sorted({x[2][1].split(':')[0] for x in m.analyse('domami')}))"
# oczekiwane: dom
```

**Przepis 3. Synonimy w drugim znaczeniu słowa „dom”**

```bash przepis
python-tekst-pl -c "import wn; print(wn.Wordnet('plwn:4.2').synsets('dom')[1].lemmas())"
# oczekiwane: lokum
# oczekiwane: chata
```

W drugim znaczeniu („miejsce zamieszkania”) synonimy to między innymi „lokum”, „chata” i „własny kąt”.

**Przepis 4. Słowo nieznane słownikowi ma tag ign**

```bash przepis
python-tekst-pl -c "import morfeusz2; m=morfeusz2.Morfeusz(); print([x[2][2] for x in m.analyse('Danaco')])"
# oczekiwane: ign
```

Takie nazwy odmienia się według ogólnych zasad (zakończenie, rodzaj). Przy nazwach firm ustal z klientem jedną formę, odmienną
albo nieodmienną, i trzymaj się jej.

**Przepis 5. Dopisek po dwukropku w lemacie**

```bash przepis
python-tekst-pl -c "import morfeusz2; m=morfeusz2.Morfeusz(); print(any(':' in x[2][1] for x in m.analyse('miał')), sorted({x[2][1].split(':')[0] for x in m.analyse('miał')}))"
# oczekiwane: True
# oczekiwane: mieć
```

Lemat bywa z dopiskiem po dwukropku („mieć:v1”). Dopisek odcinasz poleceniem `split(':')[0]`.

**Przepis 6. Formy rzeczownika wygenerowane z lematu**

```bash przepis
python-tekst-pl -c "import morfeusz2; m=morfeusz2.Morfeusz(); print(sorted({f[0] for f in m.generate('dom') if f[2].startswith('subst')}))"
# oczekiwane: domu
# oczekiwane: domowi
# oczekiwane: domach
```

**Przepis 7. Lematy skryptem paczki**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/lematy.py domami
# oczekiwane: domami	dom
```

**Przepis 8. Lematy fraz kluczowych**

```bash przepis
printf '%s\n' szybkiego samochodu | python-tekst-pl $SKILL_DIR/scripts/lematy.py
# oczekiwane: szybkiego	szybki
# oczekiwane: samochodu	samochód
```

Skrypt czyta słowa ze standardowego wejścia, jeśli nie podano argumentów. Dla fraz kluczowych (SEO) lematy pozwalają zliczać
formy tego samego słowa razem.

**Przepis 9. Nazwa własna jako nieznana**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/lematy.py Danaco
# oczekiwane: (nieznane)
```

**Przepis 10. Formy rzeczownika w dopełniaczu**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/formy.py dom --przypadek gen
# opcja-spoza-pomocy: --przypadek — scripts/formy.py (argparse, wartości nom, gen, dat, acc, inst, loc, voc)
# oczekiwane: domu
```

**Przepis 11. Tylko formy miejscownika**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/formy.py dom --przypadek loc
# opcja-spoza-pomocy: --przypadek — scripts/formy.py (argparse, wartości nom, gen, dat, acc, inst, loc, voc)
# oczekiwane: domach
```

**Przepis 12. Brak form dla słowa niebędącego rzeczownikiem**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/formy.py szybko 2>&1; echo kod=$?
# oczekiwane: brak form rzeczownikowych
# oczekiwane: kod=1
```

**Przepis 13. Znaczenia słowa z definicjami**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/synsety.py dom --limit 5
# opcja-spoza-pomocy: --limit — scripts/synsety.py (argparse, liczba całkowita, domyślnie 10)
# oczekiwane: lokum
```

Wynik zawiera indeks znaczenia, synonimy i definicję. Wybierz znaczenie po definicji, a nie po pozycji.

**Przepis 14. Pierwsze znaczenie nie musi być tym, o które chodzi**

```bash przepis
python-tekst-pl -c "import wn; z=wn.Wordnet('plwn:4.2').synsets('dom'); print('rozne-znaczenia' if z[0].definition() != z[1].definition() else 'te-same')"
# oczekiwane: rozne-znaczenia
```

Synsety są uporządkowane według znaczeń, więc `synsets('dom')[0]` nie musi oznaczać budynku. Zawsze sprawdzaj `definition()` i
`lemmas()`.

**Przepis 15. Nakładka ignoruje zmienną WN_DATA_DIR z otoczenia**

```bash przepis
WN_DATA_DIR=/nie/ma python-tekst-pl -c "import wn; print(len(wn.Wordnet('plwn:4.2').synsets('dom')) > 0)"
# oczekiwane: True
```

Nakładka zawsze ustawia bazę Słowosieci programu. Inną bazę wskażesz wyłącznie zmienną `TEKST_PL_WN_DATA_DIR`.

**Przepis 16. Słowo bez znaczeń w Słowosieci**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/synsety.py qwertyuiop 2>&1; echo kod=$?
# oczekiwane: brak znaczeń w Słowosieci
# oczekiwane: kod=1
```

**Przepis 17. Skrypt lematy.py bez słów kończy się błędem**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/lematy.py < /dev/null 2>&1; echo kod=$?
# oczekiwane: podaj słowa jako argumenty albo na standardowym wejściu
# oczekiwane: kod=1
```

Pusty strumień wejścia nie jest cichym sukcesem: skrypt zwraca kod 1 i komunikat po polsku.

**Przepis 18. Przypadek spoza listy jest odrzucany**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/formy.py dom --przypadek xyz 2>&1; echo kod=$?
# opcja-spoza-pomocy: --przypadek — scripts/formy.py (argparse, wartości nom, gen, dat, acc, inst, loc, voc)
# oczekiwane: invalid choice
# oczekiwane: kod=2
```

**Przepis 19. Limit znaczeń musi być dodatni**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/synsety.py dom --limit 0 2>&1; echo kod=$?
# opcja-spoza-pomocy: --limit — scripts/synsety.py (argparse, liczba całkowita, domyślnie 10)
# oczekiwane: --limit musi być dodatni
# oczekiwane: kod=2
```

**Przepis 20. Każda odmieniona forma wraca do lematu „dom”**

```bash przepis
python-tekst-pl -c "import morfeusz2; m=morfeusz2.Morfeusz(); formy={f[0] for f in m.generate('dom') if f[2].startswith('subst')}; print(all('dom' in {x[2][1].split(':')[0] for x in m.analyse(f)} for f in formy))"
# oczekiwane: True
```

Przepis sprawdza spójność obu kierunków: forma wygenerowana z lematu po analizie wskazuje ten sam lemat. Ten wzorzec nadaje się do
kontroli własnych szablonów odmiany, zanim trafią do tekstu klienta.

**Przepis 21. Wynik analizy ma strukturę krotek**

```bash przepis
python-tekst-pl -c "import morfeusz2; w=morfeusz2.Morfeusz().analyse('domami')[0]; print(len(w), len(w[2]) >= 3)"
# oczekiwane: 3 True
```

Pierwszy element to początek, drugi koniec, trzeci interpretacja `(forma, lemat, tag, nazwy, kwalifikatory)`.

**Przepis 22. Dwa wywołania dają ten sam wynik**

```bash przepis
python-tekst-pl $SKILL_DIR/scripts/lematy.py domami kotami > "$TMPDIR/lematy-1.txt"; python-tekst-pl $SKILL_DIR/scripts/lematy.py domami kotami > "$TMPDIR/lematy-2.txt"; cmp "$TMPDIR/lematy-1.txt" "$TMPDIR/lematy-2.txt" && echo identyczne
# oczekiwane: identyczne
```

Skrypt sortuje lematy, więc wynik nie zależy od kolejności interpretacji. Wyniki pomocnicze zapisuj w `$TMPDIR`, nie w katalogu
projektu.

## 7. Wzorce własnych skryptów

Poniższe wzorce są kodem Pythona do uruchomienia przez `python-tekst-pl skrypt.py`. Nie są przepisami do sprawdzenia w teście paczki.

### 7.1. Zliczanie fraz kluczowych po lematach

```python
import collections
import sys

import morfeusz2

morfeusz = morfeusz2.Morfeusz()
licznik = collections.Counter()
for wiersz in sys.stdin:
    for slowo in wiersz.split():
        lematy = {x[2][1].split(":")[0] for x in morfeusz.analyse(slowo) if x[2][2] != "ign"}
        licznik[min(lematy) if lematy else slowo.lower()] += 1
for lemat, ile in licznik.most_common(20):
    print(ile, lemat, sep="\t")
```

`min(lematy)` wybiera jeden lemat deterministycznie, gdy słowo ma kilka interpretacji. Dla analizy wyższej jakości wybieraj lemat
według kontekstu, bo Morfeusz nie rozstrzyga wieloznaczności.

### 7.2. Szablon z odmianą nazwy pospolitej

```python
import morfeusz2

morfeusz = morfeusz2.Morfeusz()
FORMY = {}
for forma in morfeusz.generate("oferta"):
    if forma[2].startswith("subst:sg:gen"):
        FORMY["dopelniacz"] = forma[0]
print(f"Szczegóły {FORMY['dopelniacz']} znajdziesz poniżej.")
```

Wybór formy po początku tagu (`subst:sg:gen`) zawęża wynik do liczby pojedynczej i dopełniacza. Dla lematu z kilkoma
równoległymi formami wypisz je wszystkie i wybierz świadomie.

### 7.3. Kategorie nadrzędne w nawigacji sklepu

```python
import wn

slowosiec = wn.Wordnet("plwn:4.2")
for indeks, znaczenie in enumerate(slowosiec.synsets("krzesło")):
    nadrzedne = [", ".join(n.lemmas()) for n in znaczenie.hypernyms()]
    print(indeks, znaczenie.definition(), nadrzedne, sep=" | ")
```

Wynik przeglądasz ręcznie: do nawigacji wybierasz znaczenie meblowe, a nie pierwsze z listy. Kategorie ze Słowosieci bywają zbyt
ogólne dla sklepu, więc traktuj je jako podpowiedź do struktury, a nie gotową taksonomię.

### 7.4. Synonimy bez powtórzeń z zachowaniem kolejności

```python
import wn

slowosiec = wn.Wordnet("plwn:4.2")
widziane = []
for znaczenie in slowosiec.synsets("dom")[:3]:
    for lemat in znaczenie.lemmas():
        if lemat not in widziane:
            widziane.append(lemat)
print(widziane)
```

Lista zawiera synonimy z kilku znaczeń naraz, więc przed użyciem w tekście wybierz z niej tylko te, które pasują do kontekstu.

## 8. Dobór narzędzia do zadania

| Cel | Narzędzie w paczce | Dlaczego |
|---|---|---|
| lemat jednego słowa | `scripts/lematy.py` | wszystkie interpretacje, bez dopisku po dwukropku |
| lista słów z pliku | `scripts/lematy.py` ze standardowym wejściem | jedno słowo w wierszu |
| formy jednego rzeczownika | `scripts/formy.py` | filtr przypadka, tylko `subst` |
| znaczenia słowa | `scripts/synsety.py` | indeks, synonimy, definicja |
| frazy i liczebniki | program `odmiana` | zgoda przymiotnika z rzeczownikiem |
| synonimy w formie z tekstu | program `synonimy` | częstość i rejestr |
| własna logika | `python-tekst-pl skrypt.py` | pełny dostęp do `morfeusz2` i `wn` |

## 9. Tabela tagów rzeczownika

| Człon tagu | Znaczenie | Przykład |
|---|---|---|
| `subst` | rzeczownik | `subst:pl:inst:m3` |
| `sg`, `pl` | liczba pojedyncza, mnoga | `subst:sg:gen:m3` |
| `nom` | mianownik | `subst:sg:nom:m3` |
| `gen` | dopełniacz | `subst:sg:gen:m3` |
| `dat` | celownik | `subst:sg:dat:m3` |
| `acc` | biernik | `subst:sg:acc:m3` |
| `inst` | narzędnik | `subst:sg:inst:m3` |
| `loc` | miejscownik | `subst:sg:loc:m3` |
| `voc` | wołacz | `subst:sg:voc:m3` |
| `ign` | słowo nieznane słownikowi | `ign` |

Przypadki o identycznej formie łączy kropka (`nom.voc`), więc filtr po przypadku rozbija tag po dwukropku i po kropce, jak robi to
`scripts/formy.py`. Rodzaj (`m1`, `m2`, `m3`, `f`, `n`) jest ostatnim członem tagu rzeczownika.

## 10. Czego nie robić

- Nie bierz pierwszego synsetu bez sprawdzenia definicji: kolejność wynika ze znaczeń, a nie z częstości użycia.
- Nie bierz pierwszej interpretacji z `analyse`: Morfeusz zwraca wszystkie, a pierwsza bywa nietypowa.
- Nie zostawiaj dopisku po dwukropku w lemacie przy zliczaniu: „mieć:v1” i „mieć” policzą się osobno.
- Nie ustawiaj `WN_DATA_DIR`, żeby zmienić bazę: nakładka ją zignoruje, użyj `TEKST_PL_WN_DATA_DIR`.
- Nie odmieniaj całych fraz funkcją `generate`: odmienia pojedyncze słowa, a zgodę wyrazów w frazie robi `odmiana`.
- Nie zakładaj odmiany nazwy firmy: słowo z tagiem `ign` odmieniasz według ustaleń z klientem.
- Nie cytuj definicji ze Słowosieci bez podania źródła.
- Nie uruchamiaj `pip install` ani nie buduj własnego środowiska: program ma je gotowe.

## 11. Lista kontrolna przed oddaniem tekstu

1. Zapisane, które znaczenie każdego synonimu wybrano (indeks i definicja).
2. Wszystkie lematy bez dopisku po dwukropku.
3. Formy odmienione sprawdzone w obu kierunkach (przepis 20).
4. Nazwy własne z tagiem `ign` omówione z klientem.
5. Wyniki pośrednie zapisane w `$TMPDIR`, a nie w katalogu projektu.
6. Skrypty końcowe zapisane w katalogu projektu klienta, nie w katalogu skilla.

## 12. Przykładowy przebieg zlecenia

Zlecenie: „Dobierz synonim słowa dom do nagłówka oferty i odmień go w dopełniaczu”.

1. `python-tekst-pl $SKILL_DIR/scripts/synsety.py dom` pokazuje znaczenia z definicjami.
2. W definicjach wybierasz znaczenie „miejsce zamieszkania” (indeks 1), a nie budynek (indeks 0).
3. Synonimy tego znaczenia to między innymi „lokum” i „chata”; wybierasz „lokum”.
4. `python-tekst-pl $SKILL_DIR/scripts/formy.py lokum --przypadek gen` podaje formę dopełniacza.
5. Sprawdzasz wybrany synonim programem `synonimy` pod kątem rejestru: „chata” jest potoczna, więc w ofercie nie pasuje.
6. W raporcie zapisujesz wybrane znaczenie, synonim, formę oraz źródło definicji.

Indeksy znaczeń w tym przykładzie pochodzą z przepisów 3 i 14. Przy innym słowie wyznacz je od nowa, bo kolejność zależy od słowa.

## 13. Pytania, które padają najczęściej

**Czym różni się od `odmiana`?**
`odmiana` odmienia całe frazy (zgoda przymiotnika z rzeczownikiem, liczebniki, wołacz). `python-tekst-pl` daje Morfeusza i Słowosieć do
własnych skryptów, na poziomie pojedynczych słów.

**Czy tekst wychodzi z serwera?**
Nie. Wszystko działa lokalnie.

**Jak znaleźć kategorię nadrzędną?**
`wn.Wordnet('plwn:4.2').synsets('dom')[0].hypernyms()` zwraca pojęcia nadrzędne wybranego znaczenia.

**Jak odmienić nazwę, której słownik nie zna?**
Zastosuj ogólne zasady (zakończenie, rodzaj) albo użyj nazwy po rzeczowniku pospolitym.

**Gdzie zapisać wyniki?**
W katalogu projektu klienta. Pliki pośrednie trzymaj w `$TMPDIR`.

**Czy skrypty paczki można zmieniać?**
Nie edytuj ich w katalogu skilla. Skopiuj do katalogu projektu i zmieniaj tam.

## 14. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| lemat „mieć:v1” zamiast „mieć” | dopisek po dwukropku | `lemat.split(":")[0]` |
| dziwny pierwszy wynik `analyse` | Morfeusz zwraca wszystkie interpretacje | przejrzyj wszystkie, nie tylko `[0]` |
| synonimy nie pasują do znaczenia | `synsets(słowo)[0]` nie jest głównym sensem | sprawdź `definition()` i `lemmas()` |
| `ign` przy nazwie firmy | słowo nieznane słownikowi | ustal z klientem formę odmienną lub nieodmienną |
| inna baza niż oczekiwana | nakładka ignoruje `WN_DATA_DIR` | `TEKST_PL_WN_DATA_DIR` |
| `generate` zwraca też formy niebędące rzeczownikami | brak filtra tagu | `f[2].startswith("subst")` |
| brak form dla przymiotnika w `formy.py` | skrypt filtruje rzeczowniki | użyj `generate` bez filtra lub `odmiana` |
| odmiana frazy zamiast słowa | `generate` odmienia pojedyncze słowo | `odmiana` dla fraz |

## 15. Scenariusze zleceń

| Zlecenie | Działanie |
|---|---|
| „lematy fraz kluczowych” | `scripts/lematy.py` |
| „odmień nazwę produktu” | pojedyncze słowo: `scripts/formy.py`; fraza: `odmiana` |
| „synonimy do nagłówka” | `scripts/synsety.py`, wybór znaczenia, potem `synonimy` do formy |
| „kategorie do nawigacji sklepu” | `hypernyms()` w skrypcie Pythona |
| „znaczenia słowa” | `scripts/synsety.py SŁOWO` |
| „czy słowo jest znane słownikowi” | tag `ign` w `analyse` |

## 16. Weryfikacja wyniku

1. Lematy: odcięty dopisek po dwukropku, rozważone wszystkie interpretacje.
2. Znaczenie synonimu: sprawdzona definicja, a nie tylko pozycja na liście.
3. Nazwy własne (`ign`): ustalona z klientem forma odmienna lub nieodmienna.
4. Odmienione formy zgodne z przypadkiem (tag).
5. Wybrane synonimy przeszły kontrolę częstości i rejestru (`synonimy`).
6. Przy cytowaniu definicji podane źródło (Słowosieć).

## 17. Łączenie z innymi programami

- `odmiana`: odmiana fraz przez przypadki, liczebniki, wołacz.
- `synonimy`: synonimy w formie słowa z tekstu z częstością i rejestrem.
- `tezaurus`: szybki słownik synonimów z wiersza poleceń.
- `python-nlp-pl`: składnia, encje i tematy.
- `typograf`, `hunspell`: typografia i pisownia.

## 18. Licencja programu

Morfeusz 2 (SGJP): licencja BSD-podobna z zachowaniem informacji o autorach. Słowosieć (plWordNet) 4.2: licencja plWordNet, która dopuszcza
użycie komercyjne; cytując definicje w materiale, podaj źródło. Pakiet `wn`: MIT. Dobór słowa bez cytowania nie rodzi obowiązków.

## 19. Pliki paczki

- `references/morfeusz-i-slowosiec.md` — sięgnij przy własnych skryptach: struktura wyników `analyse` i `generate`, tagi, nazwy nieznane, API `wn`, zmienne środowiska, licencje.
- `scripts/lematy.py` — lematy słów Morfeuszem 2 (argumenty lub standardowe wejście).
- `scripts/formy.py` — formy rzeczownika wygenerowane z lematu, z filtrem przypadka.
- `scripts/synsety.py` — znaczenia słowa w Słowosieci z synonimami i definicjami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-tekst-pl` · danaco-id-0442 · plik `SKILL.md`
