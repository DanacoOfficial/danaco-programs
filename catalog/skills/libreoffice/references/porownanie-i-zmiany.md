---
skill: libreoffice
danaco-id: danaco-id-0413
program: libreoffice
plik: references/porownanie-i-zmiany.md
temat: "Porównanie wersji dokumentu: zmiany śledzone z LibreOffice, różnice tekstu, różnice wyglądu; akceptacja zmian i sprzątanie pliku przed wysyłką"
---

# Porównanie wersji i zmiany śledzone

Kiedy czytać ten plik: gdy klient odesłał poprawioną wersję i trzeba ustalić, co się zmieniło; gdy trzeba
przygotować plik ze zmianami do recenzji albo go oczyścić przed wysyłką; gdy pada pytanie „co się różni między
tymi dwoma plikami”.

## Trzy rodzaje porównania, trzy narzędzia

| Pytanie | Narzędzie | Co wykrywa | Czego nie wykrywa |
|---|---|---|---|
| które słowa i akapity się zmieniły, kto i jak | `lo.py porownaj`, `lo.py lista-zmian` | wstawienia i usunięcia tekstu na poziomie znaków, akapity, tabele | sama zmiana wyglądu (pogrubienie, kolor, krój): zmierzone 0 zmian |
| szybki wgląd w różnicę tekstu, do skryptu | `pandoc -t plain --wrap=none` obu plików i `diff -u` | wiersze zmienionych akapitów | tabele upraszczane, wygląd |
| co się zmieniło w wyglądzie, czy poprawka dotarła do PDF | `diff-pdf` na PDF z obu wersji | każdą różnicę pikseli: układ, kolor, kroje, przesunięcia | nie mówi, co się zmieniło (tylko gdzie) |

Do pełnego obrazu użyj dwóch: tekst (kto, co) i wygląd (gdzie). Zmiana samego wyglądu przy identycznym tekście
daje `porownaj`: 0 zmian, a `diff-pdf`: „1 of 1 pages differ” (zmierzone na pogrubieniu jednego słowa).

## Porównanie z `lo.py`

```
/usr/bin/python3 -I $SKILL_DIR/scripts/lo.py porownaj STARY.docx NOWY.docx WYNIK.docx
/usr/bin/python3 -I $SKILL_DIR/scripts/lo.py lista-zmian WYNIK.docx
```

- `WYNIK.docx` to `NOWY.docx` z zaznaczonymi zmianami śledzonymi względem `STARY.docx`; otwórz go w dowolnym
  edytorze, a zmiany będą widoczne jako recenzja.
- `lista-zmian` wypisuje numer, typ (`Insert`, `Delete`), autora i tekst każdej zmiany; `--json` daje postać do skryptu.
  Zmiany w tabelach i nagłówkach mogą mieć zakres, którego nie da się odczytać jako tekst (oznaczone
  „zakres w tabeli lub nagłówku”); policz je jako zmiany i obejrzyj dokument.
- Porównanie jest na poziomie znaków: zamiana „B” na „C” to dwie zmiany (usunięcie i wstawienie), więc liczba
  zmian jest większa niż liczba zmienionych słów. Raportuj tekst zmian, nie samą liczbę.
- Autor zmian pochodzi z metadanych pliku (u dokumentów z python-docx to „python-docx”).
- Dokument musi być otwarty do zapisu, inaczej porównanie daje 0; `lo.py` robi to poprawnie.

Raport z porównania: liczba wstawień i usunięć, akapity dotknięte zmianą, zmiany w tabelach, zmiany liczb
i dat osobno (to one bywają błędami), rozbieżności wyglądu z `diff-pdf`.

## Akceptacja i sprzątanie przed wysyłką

Plik ze zmianami śledzonymi eksportowany do PDF pokazuje tekst wstawiony i usunięty naraz (zmierzone: „Firmą CB”
zamiast „Firmą C”). Dlatego przed eksportem i wysyłką:

1. `lo.py zmiany WE WY akceptuj` (albo `odrzuc`): wszystkie zmiany naraz; kod 1, gdy coś zostało.
2. `kontrola-struktury.py WY` nie zgłasza `zmiany-sledzone` ani `komentarze`.
3. Komentarze recenzenta usuń w edytorze lub zgłoś w raporcie; `kontrola-struktury.py` je wykrywa.
4. Właściwości dokumentu (autor, ostatnio zmieniał, organizacja) sprawdź przed wysyłką poza organizację:
   `python-dokumenty-2 -c "from docx import Document; p=Document('WY').core_properties; print(p.author, p.last_modified_by)"`.

Akceptacja częściowa (część zmian tak, część nie) wymaga pracy z pojedynczymi zmianami w edytorze lub kodu UNO na
`doc.getRedlines()`; nie rób jej w ciemno: pokaż człowiekowi `lista-zmian` i poproś o decyzję.

## Różnice wyglądu: PDF przez `diff-pdf`

```
libreoffice --headless … --convert-to pdf --outdir v1 stary.docx   # albo scripts/konwertuj.sh
diff-pdf -v -s -m --output-diff=roznice.pdf v1/stary.pdf v2/nowy.pdf
```

Kod 0: wygląd identyczny, 1: różnice, 3: błąd pliku. `-v` podaje strony z różnicą (numeracja od 0), `-s` zostawia
w wyniku tylko zmienione strony. Zmiana złamania wiersza przesuwa całą resztę strony i daje różnicę na każdej stronie
poniżej, więc czytaj `diff-pdf` razem z porównaniem tekstu.

## Czego nie wykryje żadne z narzędzi

- Zmiany w polach (spis treści, numery stron) bez zmiany treści widocznej na stronie.
- Zmiany w obrazach, jeśli plik obrazu ma ten sam rozmiar i opis: porównaj sumy (`sha256sum`) osadzonych plików
  `word/media/*`.
- Zmiany w arkuszu liczone formułą: porównuj wartości po `lo.py przelicz`, nie same formuły.

## Przepis: tekstowe porównanie zmiany słowa i oddzielnie zmiany wyglądu

```bash przepis
python-dokumenty-2 -c "
from docx import Document
a = Document(); a.add_paragraph('Termin płatności: 14 dni.'); a.save('a.docx')
b = Document(); b.add_paragraph('Termin płatności: 30 dni.'); b.save('b.docx')
c = Document(); c.add_paragraph().add_run('Termin płatności: 14 dni.').bold = True; c.save('c.docx')"
L="/usr/bin/python3 -I $SKILL_DIR/scripts/lo.py"
$L porownaj a.docx b.docx ab.docx
$L lista-zmian ab.docx
$L porownaj a.docx c.docx ac.docx
# oczekiwane: Delete
# oczekiwane: Insert
# oczekiwane: zmian śledzonych: 0
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `libreoffice` · danaco-id-0413 · plik `references/porownanie-i-zmiany.md`
