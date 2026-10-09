---
name: rytm
description: "rytm: analiza brzmienia sloganu i nagłówka po polsku i angielsku – sylaby z akcentem, metrum (trochej, jamb, daktyl, amfibrach, anapest), aliteracje, rymy wewnętrzne, asonanse, symetria członów i ocena zapamiętywalności 0–100. Sięgaj po rytm przy „czy slogan dobrze brzmi i łatwo go zapamiętać”, „porównanie wariantów hasła pod kątem rytmu”, „zderzenia akcentów i nierówne człony”, „ranking sloganów z pliku”. Opcje: --plik, --sortuj, --marka, --en, --json. Rymy do hasła podaje rymy, ranking nagłówków pod kanał copy-naglowki, prawną ocenę claimów copy-claimy."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rytm (warsztat-copy): kod na potrzeby Danaco; zależności: pronouncing (BSD, CMUdict BSD-2-Clause), pyphen (LGPL, GPL lub MPL)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0448
  program: rytm
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0"
---

# rytm — analiza brzmienia sloganów i nagłówków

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

Polecenie `rytm` mierzy to, co dotąd oceniano „na ucho”: brzmienie sloganu lub nagłówka.
Działa dla polskiego i angielskiego.

Co analizuje:

- sylaby z zaznaczonym akcentem;
- metrum (trochej, jamb, daktyl, amfibrach, anapest) i jego regularność;
- aliteracje, rymy wewnętrzne i asonanse;
- symetrię członów (czy części hasła mają podobną liczbę sylab);
- ocenę zapamiętywalności od 0 do 100.

Potrafi też uszeregować wiele wariantów z pliku od najlepszego.

### Kiedy użyć `rytm`

- czy slogan dobrze brzmi i łatwo go zapamiętać;
- porównanie wariantów hasła pod kątem rytmu;
- wykrycie zderzeń akcentów i nierównych członów;
- ranking sloganów z pliku.

### Kiedy nie używać

- Rymy do hasła: `rymy`.
- Ranking nagłówków pod kanał (długość, korzyść, 4U): `copy-naglowki`.
- Dobór pojedynczego słowa: `copy-slowo`.
- Prawna ocena claimu: `copy-claimy`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| rymy i asonanse do hasła | `rymy` | osobny skill |
| ranking nagłówków hero, SEO, Ads, e-mail | `copy-naglowki` | osobny skill |
| synonimy do wyrównania liczby sylab | `copy-slowo` | `synonimy` |
| prawna ocena claimu | `copy-claimy` | każdy finalista |
| limity znaków kanału | `copy-limity` | przed publikacją |
| ton marki | `copy-ton` | zgodność wariantów |
| statystyka testu A/B | `copy-ab` | po wyborze finalistów |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/rytm` |
| Program | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/rytm.py` |
| Fonetyka | `copylib/fonetyka.py` |
| Zależności | pronouncing (CMUdict), pyphen |
| Wersja | 1.0 (warsztat-copy 2026-10-01) |
| Opis w rejestrze | `danaco-id-0448`, dział `dokumenty` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dokumenty`.
- Wynik pojawia się w czasie krótszym niż sekunda.

## 4. Opcje i wzorce wywołań

```
rytm "slogan" ["slogan2" …] [--plik PLIK] [--sortuj] [--marka MARKA] [--en] [--json]
```

| Opcja | Działanie |
|---|---|
| `"slogan" …` | jeden lub kilka sloganów w cudzysłowach |
| `--plik PLIK` | warianty z pliku tekstowego, jeden w wierszu |
| `--sortuj` | ranking od najwyższej oceny |
| `--marka MARKA` | dodaje punkty za obecność marki w haśle |
| `--en` | język angielski (CMUdict) |
| `--json` | wynik maszynowy |

Szczegóły czytania wyniku: `references/czytanie-wyniku-i-ocena.md`. Rankingi z przykładami: `references/ranking-sloganow-przyklady.md`.

### Wzorce wywołań

Ocena dwóch sloganów:

```
rytm "Mocna kawa, dobra sprawa" "Kawa, która budzi zmysły"
```

Ranking wariantów z pliku:

```
rytm --plik slogany.txt --sortuj
```

Slogan angielski:

```
rytm "Taste the feeling" --en
```

Slogan z marką:

```
rytm "Aroma – kawa jak poema" --marka Aroma
```

### Co oznacza wynik

- Sylaby akcentowane są zapisane WIELKIMI literami.
- Wzór składa się z liter X (akcent) i x (brak akcentu).
- Metrum to najlepiej pasująca stopa z regularnością od 0 do 1.
- Człony to części rozdzielone przecinkiem lub myślnikiem z liczbą sylab.
- Środki to aliteracja, rym, asonans i powtórzenie.
- Ocena to suma: krótkość (30), rytm (30), brzmienie (25), symetria (15), opcjonalnie marka (+5).

## 5. Zasady pracy

- **Slogan do 12 sylab.** Dłuższe hasła tracą w ocenie krótkości.
- **Trochej jest naturalny.** Polszczyzna ma akcent na przedostatniej sylabie.
- **Unikaj zderzeń akcentów (XX).** Wstaw lub usuń krótkie słowo.
- **Symetria członów.** Rym między członami działa najlepiej przy podobnej liczbie sylab.
- **Jeden środek brzmieniowy wystarczy.** Rym albo aliteracja.
- **Ocena to filtr, nie wyrok.** Decyzja kreatywna należy do człowieka.
- **Symetria dotyczy sloganów dwuczłonowych.** Przecinek przed „który” bywa liczony jako granica członu.

### Slogan, hasło kampanii, nagłówek

| Rodzaj | Zadanie | Długość |
|---|---|---|
| slogan, tagline marki | pozycjonowanie, zapamiętanie na lata | 2–6 słów, najwyżej 12 sylab |
| hasło kampanii | jedna idea kampanii | 3–8 słów |
| nagłówek hero (H1) | co dostaję i dlaczego teraz | 4–12 słów, 25–70 znaków |
| nagłówek sekcji (H2) | korzyść konkretnej sekcji | 3–8 słów |
| temat e-maila | otwarcie wiadomości | 25–50 znaków |
| nagłówek Google Ads | dopasowanie i wyróżnik | najwyżej 30 znaków |

Slogan ocenia się przede wszystkim brzmieniem i prostotą (`rytm`), nagłówek korzyścią i konkretem (`copy-naglowki`).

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

### Przykład: dwa kandydaci na slogan

1. Brief: napój, który zostaje w pamięci na dłużej.
2. Kandydat A: „Smak, który zostaje”, ocena 50.
3. Kandydat B: „Mały łyk, wielki smak”, ocena 60 (symetria 3/3, ale zderzenie akcentów).
4. Poprawka B: „Mały łyk, a jaki smak”, ocena 66 (bez zderzenia akcentów).
5. Dalsza praca: szukaj rymu do „smak” (`rymy smak --rodzaj dokladne meskie`).
6. Wybór końcowy to decyzja kreatywna po teście na odbiorcach.

## 6. Przepisy

Przepisy nie wymagają plików wejściowych poza plikami tworzonymi w przepisie.

### 6.1. Próba działania z rejestru

```bash przepis
rytm "Mocna kawa, dobra sprawa" --json > /dev/null && echo rytm-dziala
# oczekiwane: rytm-dziala
```

### 6.2. Ocena sloganu wzorcowego

```bash przepis
rytm "Mocna kawa, dobra sprawa"
# oczekiwane: 99/100
# oczekiwane: trochej
```

Slogan o regularnym trocheju i rymie między członami dostaje 99/100.

### 6.3. Slogan z aliteracją

```bash przepis
rytm "Kawa, która koi"
# oczekiwane: 73/100
```

### 6.4. Wpływ długości członów

```bash przepis
rytm "Niska cena, wysoka ocena"
rytm "Niska cena, świetna ocena"
# oczekiwane: 77/100
# oczekiwane: 82/100
```

Skrócenie drugiego członu z 6 do 5 sylab poprawia symetrię.

### 6.5. Usunięcie zderzenia akcentów

```bash przepis
rytm "Mały łyk, a jaki smak"
# oczekiwane: 66/100
```

### 6.6. Ranking wariantów z pliku

```bash przepis
cat > slogany.txt <<'EOF'
Smak, który zostaje
Zostaje w pamięci smak
Smak zostaje na dłużej
Mały łyk, wielki smak
EOF
rytm --plik slogany.txt --sortuj
# oczekiwane: Zostaje w pamięci smak
```

### 6.7. Slogan z marką

```bash przepis
rytm "Aroma – kawa jak poema" --marka Aroma
# oczekiwane: marka: jest
```

### 6.8. Slogan angielski

```bash przepis
rytm "Taste the feeling" "Just do it" --en > /dev/null && echo angielski-ok
# oczekiwane: angielski-ok
```

### 6.9. Wynik maszynowy

```bash przepis
rytm "Mocna kawa, dobra sprawa" --json | head -c 1 | awk '$0 ~ /[\[{]/ {print "json"}'
# oczekiwane: json
```

### 6.10. Ranking haseł klienta

```bash przepis-bez-uruchomienia
# powód: wymaga pliku z hasłami klienta
rytm --plik hasla-klienta.txt --sortuj
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| symetria 0 przy „Kawa, która…” | przecinek przed „który” liczony jako granica członu | oceniaj symetrię tylko dla sloganów dwuczłonowych |
| akcent w złym miejscu | wyraz obcy albo wyjątek (-yka) | traktuj wzór orientacyjnie; czytaj na głos |
| niska ocena mimo rymu | nierówne człony albo zderzenie akcentów | wyrównaj sylaby, wstaw krótkie słowo |
| wysoka ocena, a hasło bez sensu | ocena mierzy brzmienie, nie ofertę | oceń sens i claim osobno |
| brak środków brzmieniowych | hasło bez rymu i aliteracji | `rymy` do słów kluczowych |
| marka bez efektu w ocenie | brak opcji `--marka` | dodaj `--marka MARKA` |

## 8. Weryfikacja wyniku

- Hasło przeczytano na głos; wzór (XX) wskazuje miejsca potknięć.
- Ocena nie zastępuje testu: finalistów różnych kątów sprawdź testem A/B.
- Claim w haśle przeszedł `copy-claimy`.
- Slogan mieści się w limicie kanału (`copy-limity`).
- Ranking zapisano w katalogu projektu razem z datą.

## 9. Licencja programu

Program `rytm` powstał na potrzeby Danaco.
Korzysta z pakietu pronouncing (BSD) z CMUdict (BSD-2-Clause) oraz z pyphen (LGPL, GPL lub MPL), który dostarcza wzorce dzielenia na sylaby.

Wynik analizy nie podlega licencjom zależności.

## 10. Procedury krok po kroku

### 10.1. Ocena jednego hasła

1. Zapisz hasło w cudzysłowie.
2. Uruchom `rytm "hasło"`.
3. Odczytaj ocenę, wzór i metrum.
4. Znajdź zderzenia akcentów (XX) i nierówne człony.
5. Popraw hasło i oceń ponownie.

### 10.2. Ranking wariantów

1. Zapisz warianty w pliku, jeden w wierszu.
2. Uruchom `rytm --plik warianty.txt --sortuj`.
3. Odrzuć dolną połowę.
4. Dla pozostałych sprawdź rymy (`rymy`) i synonimy.
5. Wybierz 2–4 warianty różnych kątów.

### 10.3. Poprawa brzmienia

1. Sprawdź, które składniki oceny są niskie.
2. Dla niskiej symetrii wyrównaj liczbę sylab w członach.
3. Dla niskiego brzmienia dodaj rym lub aliterację.
4. Dla niskiego rytmu usuń zderzenie akcentów.
5. Zapisz ocenę przed i po poprawce.

### 10.4. Hasło z marką

1. Uruchom `rytm "hasło" --marka MARKA`.
2. Sprawdź wiersz „marka: jest”.
3. Szukaj rymów do marki: `rymy MARKA --rodzaj dokladne przyblizone asonanse`.
4. Umieść markę w miejscu akcentowanym.

### 10.5. Slogan angielski

1. Uruchom `rytm "slogan" --en`.
2. Rymy: `rymy SŁOWO --en`.
3. Sprawdź, czy akcenty słów funkcyjnych (the, of, to) nie zaburzają rytmu.

### 10.6. Od briefu do zwycięzcy

1. Brief w jednym zdaniu: dla kogo, jaki problem, jaka obietnica, jaki dowód.
2. Kąty komunikacji (5–8): korzyść, ból, wynik liczbowy, szybkość, emocja, dowód, nowość, przeciwnik, ciekawość, oszczędność.
3. Warianty: 3–5 na kąt, razem 20–40, zapisane w pliku.
4. Selekcja nagłówków: `copy-naglowki`.
5. Szlif brzmienia: `rytm --plik finalisci.txt --sortuj` i `rymy`.
6. Kontrole: `copy-claimy`, `copy-limity`, `copy-ton`.
7. Test: 2–4 finalistów różnych kątów (`copy-ab`).

### 10.7. Hasło dwuczłonowe z rymem

1. Zbuduj pierwszy człon z obietnicą.
2. Znajdź rym do jego ostatniego słowa (`rymy`).
3. Zbuduj drugi człon z rymem i podobną liczbą sylab.
4. Oceń `rytm` i porównaj symetrię członów.
5. Skróć lub wydłuż drugi człon, jeśli symetria jest niska.

### 10.8. Sprawdzenie akcentów na głos

1. Wypisz sylaby z wyniku `rytm` i przeczytaj hasło na głos.
2. Sprawdź, czy akcent w czytaniu zgadza się z wielkimi literami.
3. Jeśli nie, hasło zawiera wyraz obcy lub wyjątek; traktuj wzór orientacyjnie.
4. Zaufaj uchu, gdy narzędzie się myli co do akcentu.

### 10.9. Porównanie przed i po poprawce

1. Zapisz ocenę wersji pierwszej.
2. Wprowadź jedną zmianę (słowo, kolejność, sylaby).
3. Oceń ponownie i zapisz różnicę.
4. Zatrzymaj zmianę, która poprawia ocenę, bez utraty sensu.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| sylaba akcentowana | sylaba zapisana WIELKIMI literami; w polskim zwykle przedostatnia |
| wzór | ciąg X (akcent) i x (brak akcentu) |
| metrum | powtarzalny układ sylab akcentowanych i nieakcentowanych |
| trochej | stopa Xx; najbardziej „polska” |
| jamb | stopa xX |
| daktyl | stopa X x x (akcent, potem dwie sylaby bez akcentu) |
| amfibrach | stopa x X x (akcent w środku) |
| anapest | stopa x x X (akcent na końcu) |
| człon | część hasła rozdzielona przecinkiem lub myślnikiem |
| aliteracja | powtórzenie tego samego dźwięku na początku słów |
| asonans | zgodność samogłosek |
| klityka | wyraz bez własnego akcentu |
| zderzenie akcentów | dwie sąsiednie sylaby akcentowane (XX) |

## 12. Najczęstsze pytania

**Skąd bierze się ocena?**
Z czterech składników: krótkość, rytm, brzmienie, symetria; opcjonalnie marka.

**Czy wysoka ocena gwarantuje dobry slogan?**
Nie. Mierzy brzmienie i zapamiętywalność, nie ofertę ani zgodność z prawem.

**Co to jest zderzenie akcentów?**
Dwie sąsiednie sylaby akcentowane (XX); utrudnia wymowę.

**Jak poprawić symetrię?**
Wyrównaj liczbę sylab w członach, skracając lub wydłużając jeden z nich.

**Jak porównać kilka wariantów?**
`--plik` z `--sortuj`.

**Czy narzędzie zna angielski?**
Tak, z opcją `--en`.

**Jak uzyskać wynik w JSON?**
`--json`.

**Czy ocenia nagłówki?**
Ocenia brzmienie. Ranking pod kanał robi `copy-naglowki`.

**Dlaczego symetria wynosi 0?**
Przecinek przed „który” bywa liczony jako granica członu; oceniaj symetrię dla sloganów dwuczłonowych.

**Czy mogę ocenić slogan angielski i polski w jednym wywołaniu?**
Nie. Język wybiera opcja `--en`; polskie i angielskie hasła oceniaj osobno.

**Jakie metrum jest najlepsze dla hasła?**
Trochej, bo odpowiada naturalnemu akcentowi polszczyzny.

**Ile sylab powinno mieć hasło?**
Najwyżej 12; krótsze dostaje więcej punktów za krótkość.

**Czy narzędzie pokaże rymy do mojego hasła?**
Pokaże rymy wewnętrzne i asonanse w tekście; rymy do słów podaje `rymy`.

**Czy mogę ocenić długi nagłówek?**
Tak, ale ocena krótkości będzie niska; nagłówki pod kanał rankinguje `copy-naglowki`.

**Jak zapisać wyniki rankingu?**
Przekieruj wynik do pliku w katalogu projektu albo użyj `--json`.

## 13. Lista kontrolna przed oddaniem

- [ ] Hasło ocenione `rytm` i przeczytane na głos.
- [ ] Zderzenia akcentów usunięte lub uzasadnione.
- [ ] Człony mają podobną liczbę sylab.
- [ ] Jest co najmniej jeden środek brzmieniowy (rym lub aliteracja).
- [ ] Claim sprawdzony `copy-claimy`.
- [ ] Limit znaków kanału sprawdzony.
- [ ] 2–4 warianty różnych kątów wybrane do testu.
- [ ] Wyniki zapisane w katalogu projektu.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/czytanie-wyniku-i-ocena.md](references/czytanie-wyniku-i-ocena.md) | gdy musisz zrozumieć wzór, metrum, człony, składniki oceny albo polską prozodię |
| [references/ranking-sloganow-przyklady.md](references/ranking-sloganow-przyklady.md) | gdy porównujesz warianty, szukasz poprawek podnoszących ocenę albo technik sloganu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rytm` · danaco-id-0448 · plik `SKILL.md`
