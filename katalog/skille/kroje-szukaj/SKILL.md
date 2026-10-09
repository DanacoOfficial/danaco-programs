---
name: kroje-szukaj
description: "Polecenie kroje-szukaj przeszukuje indeks 2448 rodzin krojów pisma zainstalowanych na serwerze (Google Fonts, Fontshare, Velvetyne, Fontsource, polskie kroje GUST) po nazwie, kategorii, polskich znakach, osiach zmiennych, źródle, licencji i dopuszczalności komercyjnej, a z opcją --pliki podaje ścieżki plików gotowe dla pyftsubset. Sięgaj po ten skill, gdy pada: dobierz krój z ąćęłńóśźż, jaki font do strony, krój zmienny, krój mono do kodu, ścieżka do pliku kroju, czy krój wolno użyć komercyjnie, zrób woff2 z polskim podzbiorem, polskie kroje GUST, krój szeryfowy lub bezszeryfowy dla klienta."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Kroje w bibliotece mają własne licencje (głównie OFL-1.1, także Apache-2.0, UFL-1.0, GUST Font License, ITF Free Font License); licencję każdego kroju podaje kolumna licencja indeksu"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0578
  program: kroje-szukaj
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.1"
---

# kroje-szukaj

Skill programu `kroje-szukaj`: wyszukiwarka krojów pisma w lokalnej bibliotece serwera. Ten plik jest rdzeniem i
mapą paczki; szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `kroje-szukaj`

`kroje-szukaj` przeszukuje indeks `/danaco-nexus/danaco-programs/zasoby/kroje/indeks-rodzin.tsv`, czyli 2448 rodzin krojów z
pięciu źródeł: Google Fonts, Fontshare, Velvetyne, Fontsource i polskich krojów GUST. Odpowiada na pytania:

- jaki krój ma komplet polskich znaków ą ć ę ł ń ó ś ź ż,
- który krój jest zmienny (osie wagi, szerokości, rozmiaru optycznego),
- który krój jest szeryfowy, bezszeryfowy, ozdobny, ręczny albo do kodu,
- z jakiego źródła pochodzi krój i na jakiej licencji,
- czy krój wolno użyć komercyjnie,
- gdzie leży plik kroju, który trzeba podać do `pyftsubset`, LibreOffice albo Typst.

Wejściem jest fragment nazwy i filtry. Wyjściem jest lista rodzin albo lista plików ze ścieżkami. Program tylko
czyta indeks i niczego nie zapisuje.

Czego `kroje-szukaj` nie robi:

- nie rozpoznaje kroju z obrazu (to `rozpoznaj-kroj`),
- nie wskazuje zamiennika kroju komercyjnego (to `kroj-zastepczy`),
- nie wyświetla przykładowego tekstu ani nie renderuje próbki (to `hb-view`),
- nie potwierdza pokrycia znaków w konkretnym pliku (to `hb-shape` albo `fontforge`),
- nie tworzy webfontów (to `pyftsubset`, patrz `scripts/podzbior-polski-woff2.sh`).

## 2. Kiedy `kroje-szukaj`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| dobór kroju z kompletem ąćęłńóśźż | `kroje-szukaj --pl` |
| krój zmienny, mono, szeryfowy, ręczny | `kroje-szukaj` z filtrem |
| ścieżka do pliku kroju | `kroje-szukaj nazwa --pliki` |
| tylko kroje wolne komercyjnie | `kroje-szukaj --komercyjne` |
| rozpoznanie kroju ze zrzutu | `rozpoznaj-kroj` |
| wolny zamiennik kroju komercyjnego | `kroj-zastepczy` |
| podgląd glifów | `hb-view` |
| sprawdzenie pokrycia znaków pliku | `hb-shape`, `fontforge` |
| liczenie użytych znaków strony | `glyphhanger` |
| WOFF2 z podzbiorem | `pyftsubset` |

Zasada wyboru: gdy pytanie brzmi „jaki krój”, zacznij od `kroje-szukaj`; gdy pytanie brzmi „co jest na obrazie”,
użyj `rozpoznaj-kroj`.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `kroje-szukaj` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/kroje-szukaj` |
| zależność | `/danaco-nexus/danaco-programs/zasoby/kroje/indeks-rodzin.tsv` |
| wersja programu | 1.1 |
| dziedzina w rejestrze | grafika |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `rozpoznaj-kroj`, `kroj-zastepczy`, `hb-view`, `glyphhanger`, `fontforge` |

Gdzie działa:

- na `danaco-nexus` polecenie `kroje-szukaj` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Biblioteka krojów jest tylko do odczytu dla kont. Wyniki pracy (webfonty, wybór kroju) zapisuj w katalogu
projektu, a pliki tymczasowe w `$TMPDIR`, nigdy w `~`.

## 4. Opcje

| Opcja | Znaczenie |
|---|---|
| fragment nazwy (argument) | dopasowanie częściowe, na przykład `inter` łapie też Inter Tight i Interlope |
| `--kategoria K` | `sans`, `serif`, `display`, `handwriting`, `mono`, `nieokreslona` |
| `--pl` | tylko rodziny z kompletem polskich znaków |
| `--zmienny` | tylko kroje zmienne |
| `--zrodlo Z` | źródło, na przykład `GUST` albo `Fontsource` |
| `--komercyjne` | tylko kroje dozwolone komercyjnie |
| `--pliki` | zamiast rodzin lista plików ze ścieżkami |
| `--json` | wynik w formacie JSON, dla skryptów |
| `-n N` | liczba wyników (domyślnie 40) |

Wynik zawiera wiersz z liczbą trafień (słowo „wynikow”). Nieznana kategoria nie jest błędem: program zwraca
„0 wynikow”.

## 5. Jak czytać wynik

Lista rodzin pokazuje dla każdej rodziny: nazwę, kategorię, informację o polskich znakach, o osiach zmiennych,
licencję, źródło i kolumnę „komercyjnie”. Ważne zasady czytania:

- „pl:tak” pochodzi z indeksu budowanego z tablicy znaków pliku, więc jest wiarygodne na poziomie rodziny.
- Pokrycie w konkretnym pliku potwierdź programem `hb-shape` albo `fontforge`, zwłaszcza przy wagach rzadkich.
- Kolumna „komercyjnie” rozstrzyga o pracach dla klienta; przy wątpliwości zawsze dodaj `--komercyjne`.
- Przy liście plików ścieżka prowadzi do biblioteki pod `/danaco-nexus/danaco-programs/zasoby`; nie kopiuj jej do `~`.

Opis źródeł, kolumn indeksu i licencji: `references/biblioteka-krojow-i-licencje.md`.

## 6. Zasady działania

1. Zawęź zapytanie: domyślnie program pokazuje 40 wyników, więc dodawaj `-n` i `--kategoria`.
2. Do prac dla klienta zawsze dodawaj `--komercyjne`.
3. Zawsze dodawaj `--pl`, gdy tekst jest po polsku.
4. Wynik traktuj jako propozycję: ostateczny wybór wymaga obejrzenia polskich znaków w realnym tekście.
5. Licencję wybranego kroju zapisz w dokumentacji projektu.
6. Webfont tworzysz z podzbiorem polskim, a nie z całego pliku.
7. Nie kopiuj całej biblioteki do projektu; kopiuj tylko pliki wybranych krojów.
8. Gdy lista jest pusta, poluzuj filtry po jednym, zamiast zgadywać nazwę.

## 7. Skala biblioteki

| Pozycja | Wartość |
|---|---|
| rodziny w indeksie | 2448 |
| pliki w indeksie | 5928 |
| rodziny z kompletem polskich znaków | 1749 (stan 2026-09-29) |
| rodziny Google Fonts na licencji OFL | 2006 |
| kroje Fontshare | 65 |
| kroje Fontsource spoza Google | 101 rodzin |
| kolekcje polskich krojów GUST | 5 |

Pełne zestawienie źródeł: `references/biblioteka-krojow-i-licencje.md`.

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Przepisy
tylko czytają indeks, a pliki wynikowe zapisują w bieżącym katalogu. Każdy przepis jest samodzielny.

### Przepis 1: kategoria i polskie znaki

```bash przepis
kroje-szukaj --kategoria serif --pl -n 1 | grep wynikow
# oczekiwane: wynikow
```

### Przepis 2: bezszeryfowe zmienne z kompletem polskich znaków

```bash przepis
kroje-szukaj --kategoria sans --pl --zmienny --komercyjne -n 3 | tee sans.txt | grep wynikow
# oczekiwane: wynikow
```

Pełna liczba trafień to 277 przy stanie z 2026-10-01. Zapisany wynik zostaje w `sans.txt`.

### Przepis 3: ścieżka do pliku kroju

```bash przepis
kroje-szukaj "Space Grotesk" --pliki | tee ste.txt
grep -c 'SpaceGrotesk' ste.txt
# oczekiwane: SpaceGrotesk[wght].ttf
```

### Przepis 4: nieznana kategoria nie jest błędem

```bash przepis
kroje-szukaj --kategoria xyz | tee brak.txt
echo "kod=$?"
# oczekiwane: 0 wynikow
```

### Przepis 5: krój do kodu

```bash przepis
kroje-szukaj --kategoria mono --pl -n 5 | tee mono.txt | grep wynikow
# oczekiwane: wynikow
```

### Przepis 6: polskie kroje GUST

```bash przepis
kroje-szukaj --zrodlo GUST -n 20 | tee gust.txt | grep wynikow
# oczekiwane: wynikow
```

### Przepis 7: kroje spoza Google z Fontsource

```bash przepis
kroje-szukaj --zrodlo Fontsource --pl -n 10 | tee fontsource.txt | grep wynikow
# oczekiwane: wynikow
```

### Przepis 8: wynik w formacie JSON

```bash przepis
kroje-szukaj inter --json -n 3 > inter.json
wc -c inter.json
```

### Przepis 9: nagłówek indeksu i filtrowanie bez polecenia

```bash przepis
I=/danaco-nexus/danaco-programs/zasoby/kroje/indeks-rodzin.tsv
head -n 1 "$I"
awk -F'\t' '$2=="handwriting" && $3=="tak"' "$I" | cut -f1,7,9 | head -n 5
# oczekiwane: rodzina
```

Pierwszy wiersz pokazuje nazwy kolumn; filtr awk wybiera pismo ręczne z komplet polskich znaków.

### Przepis 10: podzbiór WOFF2 z polskimi znakami

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/inter/'Inter[opsz,wght].ttf'
sh $SKILL_DIR/scripts/podzbior-polski-woff2.sh "$F" webfonty Inter
# oczekiwane: inter-pl.woff2
```

Zmienny Inter po podzbiorze ma około 95 KB. Skrypt tworzy też plik CSS z `@font-face`.

### Przepis 11: lista rodzin zmiennych szeryfowych do porównania

```bash przepis
for kategoria in serif sans mono; do
  echo "== $kategoria"
  kroje-szukaj --kategoria "$kategoria" --pl --zmienny --komercyjne -n 5
done | tee porownanie.txt
grep -c '==' porownanie.txt
# oczekiwane: 3
```

### Przepis 12: odbudowa indeksu (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: skrypt zapisuje pliki indeksu w /danaco-nexus/danaco-programs/zasoby, czyli w szafce programów tylko do odczytu
/danaco-nexus/danaco-programs/zasoby/kroje/program/zbuduj_indeks_krojow.py
```

Odbudowę wykonuje właściciel albo konto z prawem zapisu po zmianach w bibliotece.

### Przepis 13: sprawdzenie pokrycia konkretnego pliku (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: pokrycie znaków wymaga wyboru pliku i narzędzia hb-shape lub fontforge poza zakresem przepisów
hb-shape "$F" "Zażółć gęślą jaźń"
```

Wynik bez glifu `.notdef` potwierdza pokrycie.

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| za dużo wyników z jednej nazwy | nazwa działa jak fragment | dłuższa nazwa, `-n`, `--kategoria` |
| "0 wynikow" bez błędu | nieznana kategoria albo zbyt wąskie filtry | użyj jednej z sześciu kategorii, poluzuj filtry |
| krój wygląda dobrze, a plik nie ma ą | przeglądarka podstawiła glif | potwierdź `hb-shape` albo `fontforge` |
| krój niedozwolony w pracy klienta | brak `--komercyjne` | dodaj `--komercyjne`, sprawdź kolumnę licencji |
| WOFF2 się nie tworzy | brak `brotli` w użytym środowisku | `pyftsubset` z `/danaco-nexus/danaco-programs/bin` |
| brak ś ź ż na stronie | podzbiór `latin` bez `latin-ext` | własny podzbiór polski |
| pliki rodziny mają różne wagi | rodzina statyczna | wybierz wagi 400 i 700 z kursywą |
| ścieżka z nawiasami nie działa w powłoce | nazwy zmiennych krojów mają `[wght]` | ujmij ścieżkę w cudzysłów |

## 10. Mapa: cel i polecenie

| Cel zlecenia | Polecenie |
|---|---|
| krój do tekstu po polsku | `kroje-szukaj --kategoria sans --pl --komercyjne` |
| krój nagłówkowy | `kroje-szukaj --kategoria display --pl --komercyjne` |
| krój szeryfowy | `kroje-szukaj --kategoria serif --pl --komercyjne` |
| krój do kodu | `kroje-szukaj --kategoria mono --pl` |
| krój zmienny | `kroje-szukaj --zmienny --pl` |
| polski krój klasyczny | `kroje-szukaj --zrodlo GUST` |
| plik do `pyftsubset` | `kroje-szukaj "Nazwa" --pliki` |
| dane dla skryptu | `kroje-szukaj nazwa --json` |
| webfont WOFF2 | `scripts/podzbior-polski-woff2.sh` |
| zamiennik kroju komercyjnego | `kroj-zastepczy` |

## 11. Dobór kroju w skrócie

1. Ustal rolę: tekst, nagłówek, interfejs, kod.
2. Znajdź kandydatów: `kroje-szukaj` z kategorią, `--pl` i `--komercyjne`.
3. Sprawdź wagi i kursywę.
4. Obejrzyj polskie znaki w realnym tekście.
5. Zapisz licencję.
6. Przygotuj webfont.

Pełna procedura, zestawienia sprawdzone i konfiguracja CSS: `references/dobor-kroju-i-webfonty.md`.

## 12. Diagnoza: wynik nie zgadza się z oczekiwaniem

### Brak oczekiwanego kroju na liście

1. Sprawdź pisownię nazwy: wystarczy fragment bez spacji i znaków specjalnych.
2. Usuń filtr `--pl`: krój mógł nie mieć kompletu polskich znaków.
3. Usuń filtr `--komercyjne`: krój mógł mieć ograniczoną licencję.
4. Sprawdź, czy źródło jest w bibliotece: lista źródeł w `references/biblioteka-krojow-i-licencje.md`.

### Za mało wyników

1. Poluzuj kategorię.
2. Usuń `--zmienny`, jeśli statyczne wagi wystarczą.
3. Zwiększ `-n`.

### Plik nie otwiera się w programie

1. Sprawdź ścieżkę z opcją `--pliki` i ujmij ją w cudzysłów.
2. Sprawdź uprawnienia odczytu do biblioteki.
3. Dla kroju zmiennego pamiętaj, że jeden plik zawiera wiele wag.

## 13. Wzorce wywołań

Wzorzec doboru do strony po polsku:

```
kroje-szukaj --kategoria sans --pl --zmienny --komercyjne -n 20
```

Wzorzec ma zawsze część merytoryczną i część ograniczającą:

- część merytoryczna: `--kategoria`, `--pl`, `--zmienny`, `--zrodlo`,
- część ograniczająca: `--komercyjne` i `-n`,
- opcjonalnie fragment nazwy, gdy wiadomo, czego szukać,
- opcjonalnie `--pliki`, gdy potrzebne są ścieżki, albo `--json`, gdy wynik czyta skrypt.

## 14. Szablon notatki do zlecenia

Przy zleceniu na dobór kroju zapisz w notatce zadania (nie w repozytorium):

| Pole | Wartość |
|---|---|
| rola kroju | tekst, nagłówek, interfejs, kod |
| zapytanie | pełne polecenie `kroje-szukaj` z opcjami |
| liczba trafień | liczba z wiersza „wynikow” |
| wybór | rodzina, wagi, źródło |
| licencja | wartość z kolumny licencji |
| komercyjnie | tak, nie albo warunkowo |
| pokrycie znaków | wynik kontroli `hb-shape` lub `fontforge` |
| pliki | ścieżki użytych plików |

## 15. Decyzje, które podejmujesz sam

| Sytuacja | Decyzja |
|---|---|
| tekst po polsku | zawsze `--pl` |
| praca dla klienta | zawsze `--komercyjne` |
| brak wskazania kategorii | zaproponuj sans do tekstu i serif do nagłówków klasycznych |
| kilka równorzędnych krojów | pokaż 3 do 5 kandydatów z licencjami |
| krój bez kompletu polskich znaków | odrzuć, chyba że użytkownik wyraźnie chce |
| webfont | WOFF2 z podzbiorem polskim |

## 16. Czego nie robić

- Nie wybieraj kroju bez `--pl`, gdy tekst jest po polsku.
- Nie zakładaj, że krój wolny w jednej kolekcji jest wolny w innej: licencję czytaj z indeksu.
- Nie kopiuj całych katalogów krojów do projektu.
- Nie publikuj plików TTF bez sprawdzenia licencji (OFL zakazuje sprzedaży samych plików).
- Nie osadzaj wielu zestawów krojów bez potrzeby: każdy dodatkowy plik obciąża stronę.
- Nie zapisuj wyników w `~` ani w `/danaco-nexus/danaco-programs/zasoby`.
- Nie opieraj oceny pokrycia znaków na wyglądzie strony w przeglądarce.

## 17. Pytania do zleceniodawcy

Pytaj tylko wtedy, gdy odpowiedzi nie da się ustalić ze zlecenia:

1. Do czego krój: tekst ciągły, nagłówki, interfejs czy kod?
2. Czy projekt jest komercyjny?
3. Czy ma być jeden krój (zmienny), czy para nagłówek i tekst?
4. Czy ma być styl klasyczny, nowoczesny czy techniczny?
5. Czy krój ma trafić na stronę (webfont), czy do dokumentu (plik TTF lub OTF)?

## 18. Pomiary

| Zapytanie | Wynik |
|---|---|
| `--kategoria sans --pl --zmienny --komercyjne -n 3` | 277 wyników w całości |
| `"Space Grotesk" --pliki` | ścieżka `SpaceGrotesk[wght].ttf` |
| `--kategoria xyz` | 0 wyników, bez błędu |
| zmienny Inter po podzbiorze polskim | około 95 KB |

Program czyta jeden plik TSV, więc odpowiedź jest natychmiastowa.

## 19. Lista kontrolna przed oddaniem wyniku

- [ ] Zapytanie miało `--pl` dla tekstu polskiego.
- [ ] Zapytanie miało `--komercyjne` dla prac klienta.
- [ ] Licencja wybranego kroju zapisana.
- [ ] Pokrycie znaków potwierdzone programem do kontroli pliku.
- [ ] Wagi i kursywa zgodne z potrzebami.
- [ ] Webfont ma podzbiór polski i WOFF2.
- [ ] Wyniki w katalogu projektu; nic w `~`.

## 20. Scenariusze zleceń

### Strona firmowa po polsku

1. `kroje-szukaj --kategoria sans --pl --zmienny --komercyjne -n 20` daje kandydatów na tekst.
2. `kroje-szukaj --kategoria serif --pl --komercyjne -n 20` daje kandydatów na nagłówki klasyczne.
3. Wybierz jedną parę i zapisz licencje w notatce zadania.
4. `kroje-szukaj "Nazwa" --pliki` daje ścieżki plików do podzbioru.
5. `scripts/podzbior-polski-woff2.sh` tworzy WOFF2 i CSS.

### Aplikacja dla programistów

1. `kroje-szukaj --kategoria mono --pl -n 20` daje kroje do kodu.
2. Sprawdź, czy krój ma ligatury i wagi potrzebne w edytorze.
3. Dla interfejsu wybierz sans zmienny z `--zmienny`.

### Dokument drukowany lub PDF

1. `kroje-szukaj --zrodlo GUST` pokazuje polskie kroje klasyczne.
2. Kroje desktopowe z biblioteki są widoczne w LibreOffice, Inkscape, Typst i Chromium (PDF) bez instalacji.
3. Dla wolnego zamiennika Helvetiki lub Timesa sprawdź rodzinę TeX Gyre.

### Krój wskazany przez klienta

1. `kroje-szukaj "Nazwa"` sprawdza, czy krój jest w bibliotece.
2. Gdy krój jest komercyjny, a biblioteki nie ma, użyj `kroj-zastepczy`.
3. Gdy znasz tylko zrzut, użyj `rozpoznaj-kroj`.

### Sprawdzenie licencji

1. `kroje-szukaj "Nazwa" --komercyjne` zwraca krój tylko wtedy, gdy jest dozwolony komercyjnie.
2. Kolumna licencji wskazuje warunki (atrybucja, zmiana nazwy po modyfikacji).
3. Szczegóły licencji: `references/biblioteka-krojow-i-licencje.md`.

## 21. Pojęcia

| Pojęcie | Znaczenie |
|---|---|
| rodzina | zbiór plików o wspólnej nazwie (wagi i style) |
| krój zmienny | jeden plik z osiami, na przykład wagi `wght` |
| krój statyczny | osobny plik na każdą wagę i styl |
| podzbiór | plik z wybranymi znakami, mniejszy niż pełny krój |
| WOFF2 | skompresowany format webfontu |
| `unicode-range` | zakres znaków, dla którego przeglądarka pobiera plik |
| polskie znaki | komplet 18 liter: ą ć ę ł ń ó ś ź ż i wielkie odpowiedniki |
| OFL | otwarta licencja krojów SIL, dozwolone użycie komercyjne |
| GUST | polskie stowarzyszenie użytkowników systemu TeX; źródło polskich krojów z pełnymi znakami |
| Fontsource | zbiór krojów w pakietach npm z gotowym CSS |
| kolumna „komercyjnie” | wartość w indeksie rozstrzygająca o pracach dla klienta |

## 21a. Co zapisać po zakończeniu pracy

- polecenie `kroje-szukaj` z użytymi opcjami, żeby wynik dało się powtórzyć,
- wybraną rodzinę, wagi i źródło,
- licencję i wartość kolumny „komercyjnie”,
- ścieżki plików użytych do webfontu,
- wynik kontroli pokrycia polskich znaków,
- rozmiar wyniku WOFF2 w kilobajtach.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/biblioteka-krojow-i-licencje.md` | gdy trzeba znać źródła krojów, kolumny indeksu, znaczenie polskich znaków i licencje |
| `references/dobor-kroju-i-webfonty.md` | gdy trzeba wybrać krój, zbudować zestawienie albo przygotować webfont z podzbiorem polskim |
| `scripts/podzbior-polski-woff2.sh` | gdy z pliku kroju trzeba zrobić WOFF2 z polskim podzbiorem i plikiem CSS (przepis 10) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kroje-szukaj` · danaco-id-0578 · plik `SKILL.md`
