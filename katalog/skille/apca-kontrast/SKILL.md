---
name: apca-kontrast
description: "apca-kontrast apca-w3 0.1.9: liczy kontrast koloru tekstu na tle według algorytmu APCA (wartość Lc) i podaje klasyfikację słowną wraz z minimalnym rozmiarem i grubością pisma; uzupełnia współczynnik WCAG 2 przy doborze kolorów. Sięgaj po apca-kontrast przy „czy kolor tekstu marki jest czytelny na tle”, „dobór koloru tekstu w trybie ciemnym”, „sprawdź całą paletę marki”, „czy ten szary nadaje się na placeholder”. Zawsze podawaj najpierw kolor tekstu, potem tła (kolejność zmienia wynik), jasny tekst na ciemnym tle daje ujemne Lc, literówka w kolorze nie daje błędu (liczona jak czerń), kanał alfa jest pomijany. Formalny wynik WCAG 2 (4,5:1) i audyt strony dają pa11y i lighthouse, skalę tonalną okolors i pastel."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program apca-kontrast: narzędzie Danaco oparte na bibliotece apca-w3 0.1.9; algorytm APCA opublikowany do swobodnego użycia w projektowaniu"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-grafika, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0537
  program: apca-kontrast
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "apca-w3 0.1.9"
---

# apca-kontrast — kontrast tekstu i tła według APCA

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

`apca-kontrast` liczy kontrast koloru tekstu na tle według algorytmu APCA (Accessible Perceptual Contrast Algorithm).
Wynik to wartość Lc oraz klasyfikacja słowna z progami dla rozmiaru i grubości pisma.
APCA lepiej niż klasyczny współczynnik WCAG 2 odzwierciedla percepcję kontrastu przez oko.

Program jest szybką, statyczną kontrolą: liczy wyłącznie na podanych kolorach, bez przeglądarki i bez sieci.
Należy do rodziny kontroli jakości stron przed publikacją.
Drugi program rodziny to `html-validate`.

### Kiedy użyć `apca-kontrast`

- czy kolor tekstu marki jest czytelny na tle;
- dobór koloru tekstu w trybie ciemnym;
- audyt całej palety systemu projektowego;
- wybór kolorów dla elementów drugorzędnych (placeholder, tekst pomocniczy);
- uzupełnienie wyniku WCAG 2 przy doborze kolorów.

### Kiedy nie używać

- Formalny wynik WCAG 2 (4,5:1) albo audyt całej strony: `pa11y` lub `lighthouse`.
- Budowa skali tonalnej palety: `okolors` lub `pastel`.
- Walidacja struktury HTML: `html-validate`.
- Wynik wymagany prawnie według WCAG 2.1: APCA jest tylko uzupełnieniem.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| formalny współczynnik WCAG 2 | `pa11y`, `lighthouse` | audyt strony |
| skala tonalna palety | `okolors`, `pastel` | przed sprawdzaniem kontrastu |
| propozycje palet | `colormind` | kolory do sprawdzenia |
| walidacja HTML | `html-validate` | druga kontrola rodziny |
| regresja wizualna | `reg-cli`, `odiff`, `dssim` | po kontroli kolorów |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/apca-kontrast` |
| Wersja | apca-w3 0.1.9 |
| Opis w rejestrze | `danaco-id-0537`, dział `grafika` |
| Rodzina | kontrola jakości stron web |

### Gdzie działa

- Program działa na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-grafika`.
- Nie renderuje strony; liczy na podanych kolorach, więc odpowiedź jest natychmiastowa.
- Nie zapisuje plików; wynik trafia na standardowe wyjście.

## 4. Opcje i wzorce wywołań

```
apca-kontrast TEKST TŁO [TEKST TŁO …]
```

| Argument | Znaczenie |
|---|---|
| `TEKST` | kolor tekstu, np. `'#E8E6F0'` |
| `TŁO` | kolor tła, np. `'#0B0D14'` |
| kolejne pary | dodatkowe pary tekst/tło w tym samym wywołaniu |

Kolory podawaj w apostrofach, żeby powłoka nie traktowała znaku `#` jako komentarza.
Progi i klasyfikacje: `references/progi-i-klasyfikacje-apca.md`.
Audyt palety i pułapki: `references/audyt-palety-i-pulapki.md`.

### Wzorce wywołań

Jedna para (jasny tekst na ciemnym tle):

```
apca-kontrast '#E8E6F0' '#0B0D14'
```

Kilka par jednym wywołaniem:

```
apca-kontrast '#E8E6F0' '#0B0D14' '#7C5CFF' '#0B0D14' '#E0662A' '#FFFFFF'
```

Audyt palety z pliku par:

```
while read -r tekst tlo; do apca-kontrast "$tekst" "$tlo"; done < tokeny.txt
```

### Odczyt wyniku

| Element wyniku | Znaczenie |
|---|---|
| `Lc` z liczbą | wartość kontrastu; znak ujemny dla jasnego tekstu na ciemnym tle |
| klasyfikacja po strzałce | zastosowanie: tekst ciągły, tekst treści, tekst pomocniczy, za słaby kontrast |
| wymóg w nawiasie | minimalny rozmiar i grubość pisma dla danego poziomu |

## 5. Zasady pracy

- **Najpierw tekst, potem tło.** Zamiana kolejności zmienia wynik, nie tylko znak.
- **Wartość bezwzględna do progów.** Jasny tekst na ciemnym tle daje ujemne Lc.
- **Kolory w apostrofach.** Znak `#` bez apostrofów jest w powłoce komentarzem.
- **Sprawdzaj stderr.** Literówka w kolorze daje tylko komunikat `colorParsley` i wynik jak dla czerni z kodem 0.
- **Półprzezroczysty tekst zmieszaj z tłem.** Kanał alfa `#RRGGBBAA` jest pomijany.
- **Sprawdzaj całą paletę.** Pary tekst/tło zapisz w pliku i przetwórz pętlą.
- **Ufaj klasyfikacji słownej.** Orientacyjne progi liczbowe nie zastępują komunikatu programu.
- **APCA to uzupełnienie.** Gdy wymagany jest WCAG 2, policz formalny wynik osobnym narzędziem.

### Jak działa program

1. Program wczytuje kolor tekstu i kolor tła.
2. Liczy Lc według algorytmu APCA z biblioteki apca-w3.
3. Dobiera klasyfikację słowną i wymagany minimalny rozmiar oraz grubość pisma.
4. Wypisuje wiersz wyniku dla każdej pary.

### Progi klasyfikacji

| Zakres |Lc| | Klasyfikacja | Zastosowanie |
|---|---|---|
| poniżej 15 | za słaby kontrast | nie używaj |
| około 15–30 | tekst pomocniczy, placeholder | elementy drugorzędne |
| około 45–60 | tekst treści | z minimalnym rozmiarem i wagą |
| powyżej około 75–90 | tekst ciągły, najlepiej | dowolny rozmiar |

## 6. Przepisy

Przepisy liczą kontrast dla znanych par kolorów i sprawdzają zachowanie programu.
Wartości oczekiwane pochodzą z pomiarów programu w wersji apca-w3 0.1.9.

### 6.1. Próba działania z rejestru

```bash przepis
apca-kontrast '#000' '#fff' > /dev/null && echo apca-dziala
# oczekiwane: apca-dziala
```

### 6.2. Jasny tekst na ciemnym tle daje ujemne Lc

```bash przepis
apca-kontrast '#E8E6F0' '#0B0D14' 2>&1 | awk '/-92\.1/ {print "lc-ujemne-92.1"}'
# oczekiwane: lc-ujemne-92.1
```

### 6.3. Czarny tekst na białym tle

```bash przepis
apca-kontrast '#000000' '#FFFFFF' 2>&1 | awk '/106\.0/ {print "lc-106"}'
# oczekiwane: lc-106
```

### 6.4. Zamiana kolejności zmienia wynik

```bash przepis
apca-kontrast '#0B0D14' '#E8E6F0' 2>&1 | awk '/91\.6/ {print "lc-91.6"}'
# oczekiwane: lc-91.6
```

### 6.5. Zbyt słaby kontrast

```bash przepis
apca-kontrast '#888888' '#999999' 2>&1 | awk '/slaby/ {print "za-slaby"}'
# oczekiwane: za-slaby
```

### 6.6. Trzy pary w jednym wywołaniu

```bash przepis
apca-kontrast '#E8E6F0' '#0B0D14' '#7C5CFF' '#0B0D14' '#E0662A' '#FFFFFF' 2>&1 | awk 'END {print "wierszy: " NR}'
# oczekiwane: wierszy: 3
```

### 6.7. Audyt palety z pliku

```bash przepis
printf '%s\n' '#E8E6F0 #0B0D14' '#7C5CFF #0B0D14' '#E0662A #0B0D14' '#E8E6F0 #7C5CFF' > tokeny.txt
while read -r tekst tlo; do apca-kontrast "$tekst" "$tlo"; done < tokeny.txt 2>&1 | awk 'END {print "wierszy: " NR}'
# oczekiwane: wierszy: 4
```

### 6.8. Niepoprawny kolor nie zmienia kodu wyjścia

```bash przepis
apca-kontrast zly '#fff' > /dev/null 2>&1 && echo kod-zero
# oczekiwane: kod-zero
```

### 6.9. Audyt palety klienta

```bash przepis-bez-uruchomienia
# powód: wymaga par kolorów z palety klienta
while read -r tekst tlo; do apca-kontrast "$tekst" "$tlo"; done < paleta-klienta.txt
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Lc około 106 dla błędnie wpisanego koloru | niepoprawny kolor liczony jak czerń, kod wyjścia 0 | sprawdź stderr (`colorParsley`) i pisownię |
| wynik ujemny | jasny tekst na ciemnym tle | porównuj wartość bezwzględną |
| inny wynik po zamianie kolorów | asymetria APCA | najpierw tekst, potem tło |
| zły wynik dla półprzezroczystego tekstu | kanał alfa jest pomijany | zmieszaj kolor z tłem przed pomiarem |
| `#` traktowane jako komentarz | kolor bez apostrofów | `'#E8E6F0'` |
| progi z WCAG 2 nie pasują | inna skala | nie przenoś progów między systemami |
| brak formalnego dowodu WCAG 2 | APCA to uzupełnienie | `pa11y` lub `lighthouse` |
| tylko jedna para w wyniku | dopisano za mało argumentów | liczba argumentów musi być parzysta |

## 8. Weryfikacja wyniku

- Kolejność argumentów to tekst, potem tło.
- Stderr nie zawiera komunikatu `colorParsley`.
- Lc porównano z progiem w wartości bezwzględnej.
- Klasyfikacja słowna odpowiada zastosowaniu koloru.
- Wymagany rozmiar i grubość pisma uwzględniono w projekcie.
- Półprzezroczyste kolory zmieszano z tłem.
- Wszystkie pary palety sprawdzono.
- Formalny wymóg WCAG 2 sprawdzono osobnym narzędziem, jeśli obowiązuje.

## 9. Licencja programu

`apca-kontrast` jest narzędziem Danaco opartym na bibliotece apca-w3 w wersji 0.1.9.
Algorytm APCA opublikowano do swobodnego użycia w projektowaniu.

Status formalny:

- APCA jest częścią projektowanego WCAG 3, wciąż w opracowaniu;
- wynik jest wskazówką projektową, a nie automatycznym dowodem zgodności z WCAG 2.1;
- gdy umowa lub przepisy wymagają WCAG 2, policz formalny współczynnik osobnym narzędziem.

Program nie zawiera modeli ani danych z osobną licencją.
Wyniki to tekst diagnostyczny, który wolno kopiować do dokumentacji.

## 10. Procedury krok po kroku

### 10.1. Czy kolor marki jest czytelny

1. Ustal kolor tekstu i kolor tła.
2. Uruchom `apca-kontrast 'TEKST' 'TŁO'`.
3. Odczytaj Lc i klasyfikację.
4. Dla tekstu głównego oczekuj „tekst ciągły, najlepiej”.
5. Przy niższej klasyfikacji zwiększ rozmiar i grubość pisma albo zmień kolor.

### 10.2. Audyt palety systemu projektowego

1. Zapisz wszystkie planowane pary tekst/tło w pliku, po jednej parze w wierszu.
2. Przetwórz plik pętlą z `apca-kontrast`.
3. Wskaż wiersze z klasyfikacją „za slaby”.
4. Popraw kolory i powtórz audyt.
5. Zatwierdź paletę dopiero, gdy wszystkie pary mają wystarczający kontrast.

### 10.3. Tryb ciemny

1. Wpisz jasny kolor tekstu i ciemne tło.
2. Odczytaj ujemne Lc i klasyfikację.
3. Dla tekstu głównego wymagaj klasyfikacji „tekst ciągły, najlepiej”.
4. Dla elementów drugorzędnych wystarcza „tekst pomocniczy, placeholder”.
5. Sprawdź także odwrotną parę, jeśli aplikacja ma tryb jasny.

### 10.4. Półprzezroczysty tekst

1. Zmieszaj kolor tekstu z tłem według jego krycia.
2. Użyj otrzymanego koloru jako koloru tekstu.
3. Uruchom `apca-kontrast` z tak otrzymaną parą.
4. Zapisz wynik w dokumentacji palety.

### 10.5. Dobór koloru placeholdera

1. Wybierz kandydata na kolor placeholdera.
2. Sprawdź jego kontrast względem tła pola.
3. Oczekuj klasyfikacji nie niższej niż „tekst pomocniczy, placeholder”.
4. Odrzuć kolor z klasyfikacją „za słaby kontrast”.

### 10.6. Wymóg WCAG 2

1. Uruchom `apca-kontrast` do wstępnego doboru kolorów.
2. Policz formalny współczynnik osobnym narzędziem (`pa11y`, `lighthouse`).
3. Gdy wyniki się rozchodzą, spełnij wymóg formalny.
4. Zapisz oba wyniki w raporcie dostawy.

### 10.7. Kontrola literówek w kolorach

1. Uruchom polecenie bez przekierowania stderr.
2. Szukaj komunikatu `colorParsley`.
3. Popraw kolor i powtórz pomiar.
4. Nie polegaj na kodzie wyjścia 0 jako dowodzie poprawnego wejścia.

### 10.8. Raport dla klienta

1. Zbierz wiersze wyniku dla wszystkich par palety.
2. Dodaj opis klasyfikacji w zrozumiałym języku.
3. Wskaż pary do poprawy i proponowane zamienniki.
4. Dołącz raport do dokumentacji projektu.

### 10.9. Kontrola przed oddaniem

1. Sprawdź kolejność argumentów w każdym wywołaniu.
2. Sprawdź stderr każdego wywołania.
3. Porównaj klasyfikacje z zastosowaniem kolorów.
4. Zapisz parametry w raporcie dostawy.

### 10.10. Sprzątanie

1. Usuń pliki par kolorów próbnych poleceniem `rm`.
2. Zostaw plik par palety, jeśli ma być używany w kolejnych audytach.

### 10.11. Kolor przycisku

1. Sprawdź kontrast napisu na przycisku względem jego tła.
2. Sprawdź kontrast przycisku względem tła strony.
3. Dla napisu oczekuj klasyfikacji nie niższej niż „tekst treści”.
4. Dobierz rozmiar i grubość pisma zgodnie z wymogiem w nawiasie wyniku.
5. Powtórz sprawdzenie dla stanu najechania i stanu wyłączonego.

### 10.12. Kolor odnośnika w tekście

1. Sprawdź kontrast koloru odnośnika względem tła.
2. Sprawdź kontrast koloru odnośnika względem koloru otaczającego tekstu.
3. Jeśli kolory są zbyt podobne, podkreśl odnośnik.
4. Zapisz decyzję w dokumentacji palety.

### 10.13. Tekst na zdjęciu

1. Wybierz kolor tła z obszaru zdjęcia pod tekstem.
2. Sprawdź kontrast koloru tekstu względem najjaśniejszego i najciemniejszego miejsca.
3. Jeśli któryś pomiar wypada „za slaby”, dodaj półprzezroczystą nakładkę pod tekstem.
4. Zmieszaj kolor nakładki z kolorem tła i zmierz ponownie.

### 10.14. Kolory komunikatów błędu i sukcesu

1. Zapisz pary tekst/tło dla komunikatów błędu, ostrzeżenia i sukcesu.
2. Sprawdź je pętlą z pliku.
3. Nie polegaj wyłącznie na kolorze: dodaj ikonę lub słowo.
4. Zapisz wyniki w raporcie dostawy.

### 10.15. Porównanie dwóch wariantów palety

1. Zapisz pary obu wariantów w osobnych plikach.
2. Przetwórz oba pliki pętlą.
3. Porównaj liczbę wierszy z klasyfikacją „za slaby”.
4. Wybierz wariant z mniejszą liczbą problemów.

### 10.16. Dobór koloru tekstu na tle marki

1. Ustal kolor tła marki.
2. Sprawdź kolor biały i kolor czarny jako tekst.
3. Wybierz ten, który daje wyższą wartość bezwzględną Lc.
4. Gdy oba są słabe, zmień ton tła marki.

### 10.17. Powtarzalny audyt

1. Zachowaj plik par kolorów w katalogu projektu.
2. Po każdej zmianie palety powtórz pętlę audytu.
3. Porównaj wynik z poprzednim.
4. Zapisz różnice w raporcie dostawy.

### 10.18. Przekazanie wyniku projektantowi

1. Dołącz wiersze wyniku dla pól tekstowych interfejsu.
2. Dopisz wymagany rozmiar i grubość pisma z nawiasu wyniku.
3. Zaznacz pary, które wymagają zmiany koloru.
4. Dołącz proponowane zamienniki wraz z ich pomiarem.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| APCA | Accessible Perceptual Contrast Algorithm, algorytm kontrastu |
| Lc | Lightness Contrast, wartość kontrastu w APCA |
| WCAG 2 | obecna wersja wytycznych dostępności ze współczynnikiem 4,5:1 |
| WCAG 3 | projektowana wersja wytycznych, która ma zawierać APCA |
| polaryzacja | jasny tekst na ciemnym tle albo odwrotnie |
| kanał alfa | przezroczystość koloru, zapisywana jako dwie ostatnie cyfry |
| placeholder | tekst podpowiedzi w polu formularza |
| paleta | zestaw kolorów projektu |
| `colorParsley` | komunikat o niepoprawnym kolorze na stderr |
| klasyfikacja | słowny opis zastosowania danego Lc |

## 12. Najczęstsze pytania

**Czy program wymaga sieci?**
Nie. Liczy lokalnie na podanych kolorach.

**W jakiej kolejności podawać kolory?**
Najpierw tekst, potem tło.

**Dlaczego wynik jest ujemny?**
Jasny tekst na ciemnym tle daje ujemne Lc. Porównuj wartość bezwzględną.

**Dlaczego zamiana kolorów zmienia liczbę?**
APCA jest asymetryczna: ciemny tekst na jasnym tle i odwrotnie mają różny kontrast percepcyjny.

**Co oznacza „za slaby kontrast”?**
Lc poniżej 15; tekstu nie wolno używać.

**Czy mogę sprawdzić wiele par naraz?**
Tak. Podaj kolejne pary jako kolejne argumenty albo użyj pętli z pliku.

**Dlaczego literówka w kolorze nie daje błędu?**
Niepoprawny kolor jest liczony jak czerń, a komunikat trafia tylko na stderr. Kod wyjścia to 0.

**Jak sprawdzić półprzezroczysty tekst?**
Zmieszaj kolor z tłem, a potem policz kontrast.

**Czy APCA zastępuje WCAG 2?**
Nie. To uzupełnienie. Formalny wynik policz osobnym narzędziem.

**Czy mogę przenieść progi WCAG 2 na APCA?**
Nie. To różne skale.

**Jak wpisać kolor w powłoce?**
W apostrofach, np. `'#E8E6F0'`.

**Które programy dobiorą kolory?**
`pastel`, `okolors` i `colormind`.

## 13. Lista kontrolna przed oddaniem

- [ ] Kolory podano w kolejności tekst, tło.
- [ ] Kolory zapisano w apostrofach.
- [ ] Stderr nie zawiera komunikatu o niepoprawnym kolorze.
- [ ] Lc porównano w wartości bezwzględnej.
- [ ] Klasyfikacje odpowiadają zastosowaniu kolorów.
- [ ] Półprzezroczyste kolory zmieszano z tłem.
- [ ] Sprawdzono wszystkie pary palety.
- [ ] Wymóg WCAG 2 sprawdzono osobno, jeśli obowiązuje.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/progi-i-klasyfikacje-apca.md](references/progi-i-klasyfikacje-apca.md) | gdy interpretujesz Lc, wyjaśniasz asymetrię albo porównujesz APCA z WCAG 2 |
| [references/audyt-palety-i-pulapki.md](references/audyt-palety-i-pulapki.md) | gdy sprawdzasz całą paletę, wynik budzi wątpliwości albo dobierasz kolory trybu ciemnego |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `apca-kontrast` · danaco-id-0537 · plik `SKILL.md`
