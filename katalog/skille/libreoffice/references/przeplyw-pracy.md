---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do gotowego pliku DOCX, XLSX, PPTX, ODT: wybór metody edycji, kolejność kroków, pętla kontroli i punkty decyzji"
---

# Przepływ pracy z plikami Office

Kiedy czytać ten plik: na początku każdego zlecenia dotyczącego gotowego pliku Office albo dokumentu, który
ma powstać i dobrze wyglądać; przed wyborem narzędzia edycji.

## 1. Zrozum, co faktycznie trzeba oddać

Zanim dotkniesz pliku, odpowiedz na cztery pytania. Odpowiedzi zmieniają wybór narzędzia bardziej niż
umiejętność obsługi którejkolwiek biblioteki.

| Pytanie | Dlaczego rozstrzyga |
|---|---|
| Kto będzie edytował wynik dalej? | Edytowalny plik ma mieć style i krój, który istnieje u odbiorcy (Calibri, Cambria, Arial, Times New Roman). Plik tylko do czytania to PDF i wtedy kroje są dowolne. |
| Czy plik źródłowy ma być zachowany co do struktury? | Tak: edycja bezpośrednia w XML albo python-docx, python-pptx. Nie: przebudowa przez UNO lub przelanie do szablonu. |
| Czy jest wzór (szablon, poprzedni dokument, identyfikacja klienta)? | Wzór wygrywa z Twoim pomysłem. Bez wzoru zacznij od wzorca z `assets/`, nie od pustego pliku. |
| Jaki jest cel: czytanie, podpis, archiwum, druk, ekran? | PDF/A dla archiwum, PDF/UA dla dostępności, A4 i marginesy dla druku, 16:9 dla ekranu. |

Brak odpowiedzi nie jest powodem do pytania, jeśli da się przyjąć rozsądne założenie: zapisz je w raporcie.

## 2. Wybór metody: tabela decyzji

| Zadanie | Narzędzie | Dlaczego tak |
|---|---|---|
| podmiana tekstu, pól `{{pole}}` w DOCX, PPTX, XLSX | `scripts/zamien-tekst.py` | działa w XML, znajduje tekst rozbity na przebiegi, reszta pliku bez zmian |
| zmiana treści i stylów akapitów, tabele, obrazy | python-docx, python-pptx (`python-dokumenty-2`) | zachowują strukturę; pełny model akapitów i stylów |
| komórki, formuły, formaty liczb w XLSX | openpyxl (po zmianach `lo.py przelicz`), przy złożonych plikach UNO | openpyxl gubi rozszerzenia formatowania warunkowego, nie liczy formuł |
| spis treści, pola, numery stron, przeliczenie | `lo.py spis`, `lo.py aktualizuj` | tylko silnik układu zna numery stron |
| porównanie dwóch wersji, zmiany śledzone | `lo.py porownaj`, `lista-zmian`, `zmiany` | porównanie na poziomie znaków z autorem i typem zmiany |
| łączenie plików DOCX | `docxcompose`; gdy trzeba zachować numerację stron i style, wzorzec z `przelej-do-szablonu.py` | `lo.py polacz` nie działa, gdy plik kończy się tabelą |
| dokument z danych, seria pism | `docxtpl` (python-dokumenty-2), `carbone-render`, albo pętla z `zamien-tekst.py` | szablon ma tylko wyświetlać; sumy licz w danych |
| zły plik przysłany przez klienta | `przelej-do-szablonu.py` do wzorca ze stylami | styl zamiast formatowania ręcznego |
| konwersja formatu, PDF, PDF/A, PDF/UA | `libreoffice --headless` (`konwertuj.sh`), przy serii `unoconvert` | pełny silnik układu |
| tekst z DOCX | `pandoc -t plain` | `--convert-to txt` zawiesza proces |
| Markdown do DOCX | `pandoc` z `--reference-doc` ze wzorca | style z `assets/` zamiast domyślnych |

Reguła nadrzędna: **im mniej plik przechodzi przez cudzy silnik, tym mniej się zmienia.** LibreOffice zapisujący
DOCX przepisuje cały pakiet (rozmiar `document.xml` rośnie z 10 do 18 KB na tym samym dokumencie, obraz traci
osobne pole tytułu i opisu). Używaj go tam, gdzie potrzebny jest silnik układu, nie jako ogólnego edytora.

## 3. Kolejność kroków

1. **Obejrzyj wejście, zanim je zmienisz.** `scripts/kontrola-struktury.py PLIK` (style, formatowanie ręczne,
   puste akapity, obrazy bez opisu, zmiany śledzone, formuły bez wyników) i `scripts/kontrola-wizualna.py PLIK`
   (strony jako PNG). Obejrzyj `arkusz.png` narzędziem Read. Nie zakładaj, że plik od klienta jest poprawny.
2. **Zapisz plan w jednym zdaniu na zmianę**: co, w ilu miejscach, jakim narzędziem, po czym poznasz sukces.
3. **Zmieniaj na kopii roboczej w `$TMPDIR`**, wynik zapisuj pod nową nazwą; oryginał zostaje nietknięty.
4. **Zmiana tekstu**: najpierw policz trafienia (`zamien-tekst.py` zwraca liczby). Zero trafień oznacza zły wzorzec
   albo tekst w polu, którego narzędzie nie widzi (pole formularza, obraz, WordArt).
5. **Zmiana wyglądu**: zmieniaj style, nie akapity. Jeden styl poprawiony naprawia wszystkie akapity.
6. **Pola i numery stron**: `lo.py aktualizuj` albo `lo.py spis` na końcu, po wszystkich zmianach treści.
7. **Typografia** (`typografia-dokumentu.py`) na samym końcu zmian treści, bo każda późniejsza edycja może
   wprowadzić proste cudzysłowy i zwykłe spacje.
8. **Kontrola** (rozdz. 4), poprawki, powtórzenie kontroli.
9. **Eksport** do PDF, jeśli zlecono, i walidacja PDF/A lub PDF/UA (`verapdf`).
10. **Raport**: co zmieniono (liczby), czego nie dało się zmienić i dlaczego, co wymaga decyzji człowieka.

## 4. Pętla wzroku: wygeneruj, zmierz, popraw, wybierz

Wynik dokumentu jest wizualny, więc kontrola maszynowa bez oglądania go nie wystarcza, a samo oglądanie bez
pomiaru nie wychwyci niczego, co wymaga liczby (kroje zastępcze, nagłówek na dole strony, kontrast).

```
kontrola-struktury.py   -> błędy budowy (kod 1 = błąd)
kontrola-wizualna.py    -> strony PNG, arkusz.png, pomiary (kod 1 = błąd)
Read arkusz.png         -> ocena całości: hierarchia, rytm, pustki, tabele
Read strona-N.png       -> szczegół strony, która budzi wątpliwość (110 ppi)
poprawka w stylu lub układzie -> ponowna kontrola
```

- Zrób **dwa lub trzy warianty układu**, gdy decyzja jest projektowa (gęsty i luźny, z serifem i bez, z okładką
  i bez). `kontrola-wizualna.py A.docx B.docx` zestawia ich pierwsze strony w `warianty.png`. Wybierz wariant
  po liczbach (liczba stron, znaków w wierszu, uwagi) i po oglądzie, nie po pierwszym wrażeniu.
- **Maksymalnie trzy iteracje poprawek.** Po trzeciej oddaj najlepszy wariant i wymień pozostałe uwagi w raporcie.
- Strona 1 jest oglądana zawsze w całości przy 110 ppi: tu widać, czy dokument ma hierarchię.

## 5. Gdzie zwykle wynik się psuje

| Etap | Typowy błąd | Zapobieganie |
|---|---|---|
| wejście | zaufanie, że plik jest czysty | kontrola struktury przed edycją |
| edycja | `Edit` po akapicie zamiast reguły | jedna reguła, liczba trafień przed i po |
| styl | formatowanie ręczne w akapitach | styl; po zmianie `kontrola-struktury.py` |
| układ | zła strona: Letter zamiast A4, margines 2,54 cm bez decyzji | `kontrola-struktury.py` zgłasza format papieru |
| kroje | Aptos, Segoe UI, Georgia bez zamiennika | `kontrola-wizualna.py` zgłasza krój bez zamiennika |
| eksport | PDF z nieaktualnym spisem treści | `lo.py aktualizuj` albo `spis` przed eksportem |
| oddanie | brak raportu z liczbami | raport: zmiany, kontrole, uwagi pozostałe |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/przeplyw-pracy.md`
