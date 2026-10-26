---
skill: fontforge
danaco-id: danaco-id-0557
program: fontforge
plik: references/kerning-i-ligatury.md
temat: "Odczyt i dodawanie par kerningu oraz ligatur w krojach OpenType przez fontforge, sprawdzenie wyniku hb-shape, granice i błędy"
---

# Kerning i ligatury w fontforge

## Kiedy czytać ten plik

Czytaj go, gdy krój marki ma poprawić odstępy w parach liter logotypu, gdy po wariancie kroju (zwężeniu,
pochyleniu) pojawiają się luki w parach albo gdy trzeba dodać własną ligaturę. Zapisy sprawdzono na serwerze na
kroju Satoshi Regular (504 glify; FontForge 20251009, HarfBuzz 12.3.2).

## Co zawiera krój

Satoshi Regular ma w GPOS cechy `mark` i `kern`, a w GSUB m.in. `aalt`, `ccmp`, `locl`; ligatura `fi` jest
osobnym glifem. Glify z danymi kerningu to 327 z 504. Dane pary czyta `glyph.getPosSub('*')`, a każdy wpis ma
postać `(nazwa_podtablicy, 'Pair', drugi_glif, x1, y1, xadv1, yadv1, x2, y2, xadv2, yadv2)`; trzecia wartość
liczbowa po nazwie drugiego glifu (`xadv1`) to zmiana szerokości pierwszego glifu, czyli właściwy kerning (przykład: para `A` i `trademark` ma `-90`). Kerning klasowy krój zapisuje w tych samych
podtablicach, więc brak wpisu dla pary w `getPosSub` nie oznacza braku kerningu: para `Z`, `o` nie miała wpisu,
a `hb-shape` pokazał ją skróconą o 17 jednostek względem wersji bez cechy `kern`.

## Dodanie par kerningu

Najbezpieczniej dodać nową tablicę GPOS i wpisać w niej pary; nie zmieniaj istniejącej:

```python
kroj.addLookup("pary_dodatkowe", "gpos_pair", (), (("kern", (("latn", ("dflt",)),)),))
kroj.addLookupSubtable("pary_dodatkowe", "pary_dodatkowe_1")
kroj["T"].addPosSub("pary_dodatkowe_1", "y", 0, 0, -70, 0, 0, 0, 0, 0)
kroj.generate("wyjscie.otf")
```

`scripts/dodaj-pary-kerningu.py WEJŚCIE.otf WYJŚCIE.otf T,y,-70 V,a,-30` robi to dla dowolnej liczby par i
kończy się kodem 1 przy nieznanym glifie. Wynik sprawdzony przez `hb-shape`:

| Para | Przed | Po |
|---|---|---|
| `Ty` | `T=0+503` | `T=0+433` (−70) |
| `Va` | `V=0+567` | `V=0+537` (−30) |

Piąty argument `addLookup` to nazwa istniejącej tablicy, po której ma stanąć nowa; podanie nazwy cechy (`"kern"`)
kończy się błędem `No lookup named kern`.

Dopisanie pary do podtablicy istniejącej tablicy `kern` (`addPosSub` z jej nazwą) także działa: para `Z`, `o`
z wartością −60 dała łączną szerokość 520 zamiast 563. Wartość zastępuje wynik kerningu klasowego tej pary,
a nie dodaje się do niego, dlatego dla zmian przyrostowych użyj nowej tablicy i sprawdź `hb-shape`.

## Ligatura własna

```python
kroj.addLookup("moje_lig", "gsub_ligature", (), (("liga", (("latn", ("dflt",)),)),))
kroj.addLookupSubtable("moje_lig", "moje_lig_1")
kroj["fi"].addPosSub("moje_lig_1", ("f", "j"))
```

Glif docelowy (tu istniejący `fi`) musi już istnieć; ligaturę z nowego rysunku utworzysz glifem z
`scripts/glif-z-svg.py`. Po zapisie `hb-shape --no-positions wyjscie.otf "fj"` daje `[fi=0]`, a z wyłączoną
cechą (`--features=-liga`) `[f=0|j=1]`.

## Sprawdzenie i granice

1. Po każdej zmianie porównaj `hb-shape` przed i po (z kerningiem i z `--features=-kern`).
2. Podczas generowania pojawia się komunikat o glifie `Omega` (U+03A9 wobec U+2126) — informacyjny.
3. Zwężenie lub pochylenie nie skaluje kerningu; po `wariant-kroju.py` sprawdź pary logotypu i popraw je
   skryptem z tego pliku.
4. Kerning w krojach zmiennych zależy od osi — tę zmianę wykonuje się w narzędziach do kroju zmiennego, nie
   przez statyczny `addPosSub`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontforge` · danaco-id-0557 · plik `references/kerning-i-ligatury.md`
