---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/color-and-export.md
temat: "Kolor CMYK, czerń, TAC, profil ICC, wersje PDF/X i preflight w składzie Scribusa"
---

# Kolor i eksport do druku

## Kiedy czytać ten plik

Przy definiowaniu palety, wyborze wersji PDF/X i przed oddaniem pliku drukarni.

## Kolory

| Funkcja | Zakres | Uwaga |
|---|---|---|
| `defineColorCMYKFloat(nazwa, c, m, y, k)` | 0–100 (%) | używaj zawsze; `skladlib.kolory({"Nazwa": (C, M, Y, K)})` |
| `defineColorCMYK` | 0–255 | 70 oznacza tu 27%; kolor wychodzi za blady |
| `defineColorRGB` | 0–255 | w druku tylko dla podglądu, w pliku PDF/X zostanie przeliczony |

Paleta: 2–3 kolory marki plus czerń. Ciemne tło na całą stronę ma TAC 250–300%: nie dokładaj czerni do koloru
marki, jeśli nie trzeba. Wartości CMYK dla RGB marki policz `transicc` z profilem ISO Coated v2 i sprawdź, czy kolor mieści
się w gamucie (jaskrawy RGB zblednie; kolor Pantone/dodatkowy to osobne zlecenie z drukarnią).

| Element | CMYK | Powód |
|---|---|---|
| tekst czarny | 0 0 0 100 | nigdy czerń czterech farb: pasowanie |
| duże czarne pole | 60 40 40 100 (poniżej TAC) lub 0 0 0 100 | głębia czerni bez przekroczenia pokrycia |
| biały tekst na kolorze | 0 0 0 0 | 8 pt i więcej, kroje bez szeryfów, grubość ≥ półgruby |
| cienka linia | jeden kolor, ≥ 0,25 pt | cieńsze zanikają |

Mały tekst (poniżej 9 pt) i cienkie linie składaj w jednej farbie (czarna, albo kolor jednofarbowy), nie w mieszance
trzech farb: przesunięcie pasowania rozmywa literę.

## TAC (całkowite pokrycie farbą)

Limity papieru: powlekany 300–330%, niepowlekany 260–280%, gazetowy 240%. `danaco-preflight --tac-dokladny` liczy szczyt
z rastra. Znaczniki cięcia Scribusa rysowane są w kolorze pasowania, więc preflight pliku **ze znacznikami** pokazuje szczyt 400%:
to poza TrimBox, nie błąd. Pomiar treści: plik ze znacznikami wyłączonymi (`eksport(..., znaczniki=False)`).

## Profil ICC

Eksport Scribusa 1.6.6 wbudowuje OutputIntent „ISO Coated v2 300% (basICColor)” (rodzina FOGRA39) w PDF/X-4, X-3 i X-1a;
ustawienie `pdf.printprofc` nie zmienia profilu w pliku. Inny profil drukarni (np. PSO Uncoated, FOGRA47) uzyskasz
konwersją gotowego pliku `gs` z `-sColorConversionStrategy=CMYK` i definicją PDF/X drukarni (paczka `gs`; zdjęcia
konwertuj do CMYK wcześniej `tificc` / `magick` z profilem).

## Wersja PDF/X

| Wersja | `wersja=` w `eksport` | Kiedy |
|---|---|---|
| PDF/X-4 | `"x4"` | domyślnie: nowoczesny przepływ, przezroczystości zostają, osadzony profil |
| PDF/X-3 | `"x3"` | drukarnia żąda X-3:2002 (zgodność ze starszym RIP) |
| PDF/X-1a | `"x1a"` | drukarnia żąda X-1a: bez RGB i bez przezroczystości (spłaszczone); Scribus oznacza plik PDF/X-1:2001 |

Pytaj drukarnię, a gdy nie wie: X-4. Cienie i przezroczystości w X-1a i X-3 są spłaszczane, więc obejrzyj plik po eksporcie.
Parametry eksportu w `skladlib.eksport`: 300 dpi, kompresja bez utraty (`downsample` wyłączone), kroje osadzone,
znaczniki cięcia z odstępem spad + 0,5 mm.

## Preflight

```
bash scripts/kontrola-wyniku.sh plik.pdf [spad_mm] [dpi_podgladu]
danaco-preflight plik.pdf --spad-min 3 --dpi-min 300 --tac-max 300 --tac-dokladny
```

| Kontrola | Próg | Naprawa |
|---|---|---|
| znacznik PDF/X i OutputIntent z ICC | obecne | eksport z `wersja=` x4/x3/x1a |
| spad (BleedBox poza TrimBox) | ≥ 3 mm | `nowy_dokument(spad=3)`, tła z `tlo_na_spad` |
| kroje | wszystkie osadzone | kroje z `getFontNames()`, nie systemowe zamienniki |
| obrazy | ≥ 300 ppi, CMYK | więcej pikseli na ramkę; konwersja `tificc` |
| TAC | ≤ 300% (powlekany) | rozjaśnij tło, zmniejsz czerń bogatą |

`verapdf` sprawdza PDF/A i PDF/UA, nie PDF/X: używaj go tylko, gdy zlecenie wymaga też archiwizacji. Preflight nie wykrywa
wszystkich wektorów w RGB; w pliku ze składu wszystkie kolory są CMYK, bo `skladlib.kolory` tylko takie definiuje.
Plik nie ma zastępować próbnego wydruku: przy kolorze marki o dużym znaczeniu poproś drukarnię o proof.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/color-and-export.md`
