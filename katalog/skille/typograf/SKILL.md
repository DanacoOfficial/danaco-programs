---
name: typograf
description: "typograf (typograf-cli 6.2.1) poprawia typografię polskiego tekstu: twarde spacje po jednoliterowych słowach (sierotki), polskie cudzysłowy „”, wielokropek, spacje przy liczbach i jednostkach, encje HTML dla twardych spacji. Zawsze z opcją -l pl, bo bez niej stosuje reguły rosyjskie i cudzysłowy «». Sięgaj po ten skill przy zleceniach: sierotki i cudzysłowy w treści strony, końcowa obróbka tekstu przed składem, półpauzy w zakresach, twarde spacje po skrótach i przy jednostkach (skrypt uzupełniający), kontrola typografii pliku. Pisownia i gramatyka to languagetool albo hunspell, styl i terminologia to vale, adres URL z tytułu to slugify."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program typograf (typograf-cli): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0462
  program: typograf
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "6.2.1"
---

# typograf

Skill programu `typograf`: polska typografia tekstu. Ten plik jest rdzeniem i mapą paczki; szczegóły
tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `typograf`

`typograf` (typograf-cli 6.2.1) przetwarza tekst według reguł typograficznych wybranego języka. Dla polskiego
zamienia cudzysłowy proste na polskie, trzy kropki na wielokropek i wstawia twarde spacje po krótkich słowach,
żeby pojedyncza litera nie zawisła na końcu wiersza.

Co robi `typograf -l pl`:

- zamienia `"test"` na `„test”`,
- zamienia `...` na `…`,
- wstawia twarde spacje po jednoliterowych i krótkich słowach (sierotki),
- skraca `50 %` do `50%`,
- grupuje cyfry z regułą `-e common/number/digitGrouping`,
- zapisuje twarde spacje jako encje HTML z `--html-entity-type name`.

Czego `typograf -l pl` nie robi (uzupełnia to skrypt `scripts/typografia_pl.py`):

- nie zamienia dywizów w zakresach i myślnikach na półpauzy,
- nie obsługuje cudzysłowu zagnieżdżonego,
- nie wstawia twardych spacji po skrótach (`ul.`, `s.`, `godz.`) ani przy jednostkach (`5 km`, `20 tys.`).

## 2. Kiedy użyć `typograf`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| sierotki i cudzysłowy w treści strony | `typograf -l pl` |
| końcowa obróbka tekstu przed składem | `typograf -l pl` i skrypt uzupełniający |
| półpauzy, twarde spacje po skrótach i przy jednostkach | `scripts/typografia_pl.py` |
| pisownia i gramatyka | `languagetool`, `hunspell` |
| styl i terminologia | `vale` |
| adres URL z tytułu | `slugify` |
| szerszy zestaw reguł (półpauza, znak ×) | `typografia-pl` |
| miękkie dzielenie wyrazów | `dziel-wyrazy` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `typograf` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/typograf` |
| wersja | typograf-cli 6.2.1 |
| dziedzina w rejestrze | dokumenty |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `typograf --version` |
| powiązane programy | `languagetool`, `hunspell`, `vale`, `tezaurus` |

Gdzie działa:

- na `danaco-nexus` polecenie `typograf` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
typograf [opcje] PLIK
typograf -l pl,en-US --no-color tekst.txt > gotowy.txt
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `-l JĘZYKI` | języki reguł, na przykład `pl` albo `pl,en-US` |
| `--no-color` | bez kolorów |
| `-e REGUŁA` | włącz regułę, na przykład `common/number/digitGrouping` |
| `--html-entity-type name` | twarda spacja jako `&nbsp;` |
| `--version` | wersja programu |

Zasady typografii polskiej i podział pracy narzędzi: `references/zasady-typografii-polskiej.md`. Opcje, pułapki
i kontrola: `references/opcje-pulapki-i-kontrola.md`.

## 5. Zasady działania

1. Zawsze podawaj `-l pl` (albo `pl,en-US`). Bez niego `typograf` używa reguł rosyjskich i wstawia `«»`.
2. `typograf` czyta plik, nie standardowe wejście (`-` daje „no such file”). Wynik nie kończy się znakiem
   nowego wiersza.
3. Nie zapisuj wyniku do pliku wejściowego (`typograf plik > plik` daje plik pusty).
4. Twarde spacje to znak U+00A0. W HTML, gdzie potrzebna encja, dodaj `--html-entity-type name`.
5. Typografia na końcu: każda redakcja treści po niej wymaga powtórki.
6. Nie stosuj do kodu, nazw plików, adresów URL ani danych (CSV, JSON).

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: test działania

```bash przepis
typograf --version > /dev/null 2>&1 && echo dziala
# oczekiwane: dziala
```

### Przepis 2: polskie cudzysłowy

```bash przepis
printf 'To jest "cytat".\n' > t.txt
typograf -l pl --no-color t.txt
# oczekiwane: „cytat”
```

### Przepis 3: wielokropek

```bash przepis
printf 'Czekaj...\n' > t.txt
typograf -l pl --no-color t.txt
# oczekiwane: Czekaj…
```

### Przepis 4: brak -l daje cudzysłowy rosyjskie

```bash przepis
printf 'To jest "cytat".\n' > t.txt
typograf --no-color t.txt
# oczekiwane: «cytat»
```

### Przepis 5: twarda spacja po jednoliterowym słowie

```bash przepis
printf 'Ala i kot.\n' > t.txt
typograf -l pl --no-color t.txt | od -An -tx1 | tr -d ' \n' | grep -q c2a0 && echo twarda-spacja
# oczekiwane: twarda-spacja
```

### Przepis 6: twarda spacja jako encja HTML

```bash przepis
printf 'Ala i kot.\n' > t.txt
typograf -l pl --no-color --html-entity-type name t.txt
# oczekiwane: &nbsp;
```

### Przepis 7: standardowe wejście nie jest obsługiwane

```bash przepis
echo test | typograf -l pl --no-color - 2>&1 | grep -qi 'no such file' && echo stdin-nieobslugiwane
# oczekiwane: stdin-nieobslugiwane
```

### Przepis 8: grupowanie cyfr

```bash przepis
printf 'Kwota 1000000 zl.\n' > n.txt
typograf -l pl --no-color -e common/number/digitGrouping n.txt | od -An -tx1 | tr -d ' \n' | grep -q e280af && echo grupowanie-cyfr
# oczekiwane: grupowanie-cyfr
```

### Przepis 9: półpauza w zakresie (skrypt uzupełniający)

```bash przepis
printf 'W latach 2020-2026 firma urosła.\n' > z.txt
typograf -l pl --no-color z.txt | python3 $SKILL_DIR/scripts/typografia_pl.py
# oczekiwane: 2020–2026
```

### Przepis 10: kod wyjścia trybu kontrolnego

```bash przepis
printf 'W latach 2020-2026 firma urosła.\n' > z.txt
python3 $SKILL_DIR/scripts/typografia_pl.py --sprawdz < z.txt > /dev/null; echo kod=$?
typograf -l pl --no-color z.txt | python3 $SKILL_DIR/scripts/typografia_pl.py > gotowy.txt
python3 $SKILL_DIR/scripts/typografia_pl.py --sprawdz < gotowy.txt > /dev/null; echo po-poprawie=$?
# oczekiwane: kod=1
# oczekiwane: po-poprawie=0
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| cudzysłowy `«»` | brak `-l pl` | `-l pl` |
| plik pusty po przetworzeniu | `typograf plik > plik` | nowy plik wynikowy |
| „no such file” | wejście ze stdin | zapisz tekst do pliku |
| `2020-2026` bez zmian | typograf `pl` nie ma reguły półpauz | skrypt uzupełniający |
| `ul. Polna` rozdzielone w wierszu | brak twardej spacji po skrócie | skrypt uzupełniający |
| zepsuty kod w Markdown | typograf przetwarza wszystko | nie przetwarzaj plików z kodem |
| znak zamiast encji w HTML | brak opcji | `--html-entity-type name` |
| twarda spacja niewidoczna | to znak U+00A0 | `od -An -tx1`, szukaj `c2 a0` |

## 8. Weryfikacja wyniku

1. Cudzysłowy polskie `„”`, nie `""` ani `«»`.
2. Wielokropek `…` zamiast `...`.
3. Twarde spacje po jednoliterowych słowach (bajty `c2 a0`).
4. Półpauzy w zakresach i myślnikach.
5. `python3 scripts/typografia_pl.py --sprawdz < gotowy.txt` zwraca kod 0.
6. Kod i adresy URL nietknięte.

## 9. Scenariusze zleceń

### Scenariusz A: tekst na stronę

1. Zapisz tekst do pliku.
2. `typograf -l pl --no-color --html-entity-type name tekst.html > tekst-typ.html`.
3. Sprawdź wynik w przeglądarce.

### Scenariusz B: tekst przed składem

1. `typograf -l pl --no-color -e common/number/digitGrouping tekst.txt | python3 scripts/typografia_pl.py > skład.txt`.
2. Kontrola: `--sprawdz` zwraca kod 0.

### Scenariusz C: kontrola pliku

1. `python3 scripts/typografia_pl.py --sprawdz < plik.txt`.
2. Przy kodzie 1 przejrzyj wypisane wiersze (twarda spacja jako `⍽`).

### Scenariusz D: tekst z kodem

1. Podziel plik: treść osobno, kod osobno.
2. Przetwarzaj tylko treść.

## 10. Lista kontrolna

- [ ] `-l pl` w każdym wywołaniu,
- [ ] wynik do nowego pliku,
- [ ] typografia jako ostatni krok,
- [ ] skrypt uzupełniający po `typograf`,
- [ ] kontrola `--sprawdz`,
- [ ] encje HTML, jeśli tekst trafia do HTML.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| sierotka | jednoliterowe słowo na końcu wiersza |
| twarda spacja | spacja niełamiąca wiersza, znak U+00A0 |
| półpauza | znak `–` używany w zakresach i myślnikach |
| wielokropek | jeden znak `…` zamiast trzech kropek |
| encja HTML | zapis znaku w HTML, na przykład `&nbsp;` |
| digitGrouping | reguła grupowania cyfr tysięcy |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| polskie cudzysłowy i wielokropek | `typograf -l pl --no-color plik` |
| grupowanie cyfr | dodaj `-e common/number/digitGrouping` |
| encje HTML | dodaj `--html-entity-type name` |
| półpauzy i twarde spacje po skrótach | `... \| python3 scripts/typografia_pl.py` |
| kontrola | `python3 scripts/typografia_pl.py --sprawdz < plik` |
| wersja | `typograf --version` |

## 13. Wzorce wywołań

Przygotowanie tekstu do składu:

```bash
typograf -l pl,en-US --no-color tekst.txt > gotowy.txt
```

Z grupowaniem cyfr i uzupełnieniem:

```bash
typograf -l pl --no-color -e common/number/digitGrouping tekst.txt \
  | python3 scripts/typografia_pl.py > gotowy.txt
```

Tekst HTML z encjami:

```bash
typograf -l pl --no-color --html-entity-type name strona.html > strona-typ.html
```

Kontrola po przetworzeniu:

```bash
python3 scripts/typografia_pl.py --sprawdz < gotowy.txt
```

Nazwy plików zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Cudzysłowy `«»`.** Dodaj `-l pl`.
2. **Plik pusty.** Wynik zapisano do pliku wejściowego; użyj nowego pliku.
3. **„no such file”.** Wejście ze stdin; zapisz do pliku.
4. **Brak półpauz.** Uruchom skrypt uzupełniający.
5. **Rozdzielone skróty.** Skrypt uzupełniający wstawia twarde spacje po skrótach.
6. **Zepsuty kod.** Usuń kod z przetwarzanego pliku.

## 15. Szablon notatki z obróbki tekstu

1. Plik wejściowy i wyjściowy.
2. Pełne wywołanie `typograf` z opcjami.
3. Czy użyto skryptu uzupełniającego.
4. Wynik kontroli `--sprawdz`.
5. Uwagi (kod w pliku, encje HTML).

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| tekst na stronę | `--html-entity-type name` |
| tekst do druku | cyfry z `digitGrouping`, skrypt uzupełniający |
| mieszany język tekstu | `-l pl,en-US` |
| plik z kodem | rozdziel treść i kod |
| wątpliwość co do reguły | `references/zasady-typografii-polskiej.md` |

## 17. Czego nie robić

- Nie uruchamiaj `typograf` bez `-l pl`.
- Nie zapisuj wyniku do pliku wejściowego.
- Nie przetwarzaj kodu, adresów URL i danych.
- Nie poprawiaj typografii przed zakończeniem redakcji treści.
- Nie zakładaj, że `typograf` poprawia pisownię.

## 18. Pomiary

Sprawdzone 01 i 02.10.2026:

| Wywołanie | Wynik |
|---|---|
| `typograf -l pl,en-US --no-color ty.txt` | `"test"` na `„test”`, `...` na `…`, twarde spacje po „i”, „z”, „w” |
| `typograf` bez `-l` | `«test»` |
| `typograf -l pl -e common/number/digitGrouping` | `1000000` na `1 000 000` |

## 19. Łączenie z innymi programami

- `languagetool`, `hunspell`: pisownia i gramatyka.
- `vale`: styl i terminologia.
- `fog-pl`: zrozumiałość tekstu przed typografią.
- `pandoc`, `weasyprint`, `typst`: skład po obróbce typograficznej.
- `slugify`: adres URL z tytułu.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Popraw sierotki i cudzysłowy” | `typograf -l pl --no-color` |
| „Tekst na stronę z twardymi spacjami” | dodaj `--html-entity-type name` |
| „Zakresy lat z półpauzą” | skrypt uzupełniający |
| „Sprawdź typografię pliku” | `--sprawdz`, kod wyjścia |
| „Duże liczby z grupowaniem” | `-e common/number/digitGrouping` |

Po każdym zleceniu zapisz w raporcie: pliki, opcje i wynik kontroli.

## 21. Kolejność pracy od początku

1. Redakcja treści, pisownia, gramatyka.
2. `typograf -l pl` do nowego pliku.
3. Skrypt uzupełniający.
4. Kontrola `--sprawdz`.

## 21a. Wynik na zdaniach testowych

Pomiar z 02.10.2026 (⍽ oznacza twardą spację):

| Wejście | Wynik po `typograf -l pl` i skrypcie uzupełniającym |
|---|---|
| `W latach 2020-2026 firma - jak mówi prezes - urosła o 50 %.` | `W⍽latach 2020–2026 firma – jak mówi prezes – urosła o⍽50%.` |
| `ul. Polna 5, nr 12, s. 34` | `ul.⍽Polna 5, nr⍽12, s.⍽34` |
| `To jest "cytat" w 'cytacie'` | `„To⍽jest «cytat» w⍽cytacie”` |
| `ok. 5 km, ok. 20 tys. zł` | `ok.⍽5⍽km, ok.⍽20⍽tys. zł` |

Wyniki pokazują podział pracy: `typograf -l pl` robi cudzysłowy, wielokropek i twarde spacje po krótkich
słowach, a skrypt uzupełniający półpauzy, skróty i jednostki.

## 21b. Kontrola przed oddaniem tekstu

1. Cudzysłowy: brak `"`, `'`, `“`, `«`, poza zagnieżdżonymi `«»`.
2. Zakresy: brak `2020-2026`, są `2020–2026`.
3. Myślniki w zdaniach: półpauza ze spacjami, nie dywiz.
4. Twarde spacje: po `a`, `i`, `o`, `u`, `w`, `z`, po skrótach przed liczbą lub nazwą i przed jednostką.
5. Liczby: grupy tysięcy oddzielone spacją, przecinek dziesiętny, procent bez spacji.
6. Daty i telefony: bez zmian (daty ISO i numery z wieloma członami skrypt pomija).
7. Kod i adresy: nietknięte.

## 21c. Podział pracy według typu pliku

| Plik | Postępowanie |
|---|---|
| tekst zwykły | `typograf -l pl` i skrypt uzupełniający |
| HTML | `typograf -l pl --html-entity-type name`; kod HTML bez zmian |
| Markdown z blokami kodu | tylko skrypt (pomija bloki kodu); `typograf` przetwarza wszystko |
| dane (CSV, JSON) | nie przetwarzaj |
| tekst dwujęzyczny | `-l pl,en-US` |

## 21d. Pytania do zleceniodawcy

1. Dokąd trafia tekst: strona, druk, e-book?
2. Czy w tekście są fragmenty kodu, adresy lub dane?
3. Czy potrzebne są encje HTML dla twardych spacji?
4. Czy liczby mają być grupowane?
5. Czy tekst jest dwujęzyczny?

Odpowiedzi przesądzają o opcjach `typograf` i o tym, czy użyć skryptu uzupełniającego.

## 21e. Typowe skutki pomyłek

| Pomyłka | Skutek |
|---|---|
| brak `-l pl` | cudzysłowy `«»` w polskim tekście |
| zapis do pliku wejściowego | utrata pliku |
| typografia przed redakcją treści | konieczność powtórzenia |
| przetwarzanie kodu | zmiana znaków w kodzie |
| encje bez potrzeby | widoczne `&nbsp;` w tekście zwykłym |

## 21f. Co sprawdzić przy przekazaniu klientowi

- w pliku nie ma prostych cudzysłowów w tekście polskim,
- twarde spacje są na swoim miejscu (kontrola bajtów lub `--sprawdz`),
- przetworzony plik ma nową nazwę, a oryginał pozostał,
- plik nie zawiera przypadkowych znaków narzędzia (kolorów, komunikatów),
- tekst został przeczytany przez człowieka po obróbce.

## 21g. Gdy tekst ma wiele języków

Dla tekstu z fragmentami angielskimi użyj `-l pl,en-US`. Reguły dla każdego języka stosują się do swoich
fragmentów. Dla języków innych niż polski i angielski sprawdź listę języków `typograf` przed użyciem.

## 21h. Procedura awaryjna

1. Wynik nieoczekiwany: sprawdź, czy podano `-l pl`.
2. Plik pusty: wynik zapisano do wejścia; odtwórz plik z kopii (git, kosz `/danaco-nexus/danaco-trash`).
3. Komunikat „no such file”: zapisz tekst do pliku.
4. Znaki dziwne w wyniku: sprawdź kodowanie pliku (UTF-8).
5. Rozbieżność z oczekiwaną regułą: porównaj z `references/zasady-typografii-polskiej.md`.
6. Dalsze problemy: sprawdź wersję `typograf --version` (6.2.1).

## 22. Licencja programu

`typograf` (typograf-cli): MIT, bez ograniczeń użycia komercyjnego.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/zasady-typografii-polskiej.md` | gdy oceniasz typografię tekstu albo ustalasz, co robi `typograf`, a co skrypt uzupełniający |
| `references/opcje-pulapki-i-kontrola.md` | gdy dobierasz opcje, wynik jest nieoczekiwany albo trzeba sprawdzić twarde spacje |
| `scripts/typografia_pl.py` | gdy trzeba dodać półpauzy i twarde spacje po skrótach i przy jednostkach (przepisy 9 i 10) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typograf` · danaco-id-0462 · plik `SKILL.md`
