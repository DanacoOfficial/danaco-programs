---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/druk.md
temat: "Druk z SVG – CMYK, spad, TAC, kontrola PDF"
---

# Druk z SVG – CMYK, spad, TAC, kontrola PDF

## Kiedy czytać ten plik

Czytaj ten plik przy przygotowaniu SVG do druku: CMYK przez profile ICC, spady, suma farb TAC, pułapki Ghostscripta z gradientami i dobór papieru.


Czytaj, gdy wynik idzie do drukarni (wizytówki, ulotki, naklejki, opakowania, banery). Skrypt:
`scripts/druk-cmyk.sh WEJ.svg WYJ.pdf [SPAD_MM]`.

## Model mentalny drukarza

Drukarnia sprawdza (preflight): format netto + spad, fonty (osadzone lub krzywe), przestrzeń barw
(CMYK/Pantone, bez RGB), rozdzielczość obrazów (≥ 300 ppi w skali 1:1), sumę farb (TAC), cienkie
linie (≥ 0,25 pt), drobny tekst w kontrze (≥ 6 pt, bez szeryfów włoskowatych), elementy ważne
≥ 3–5 mm od linii cięcia. Plik, który nie przejdzie preflightu, wraca – albo drukarnia „poprawia” go
po swojemu.

## Kroki i decyzje

1. **Format w mm w źródle**: `width="85mm" height="55mm" viewBox="0 0 85 55"` – jednostka
   użytkownika = 1 mm, łatwo liczyć marginesy. Tło do krawędzi rysuj od −spad do +spad
   (`x="-3" width="91"`).
2. **Spad** (zwykle 2–3 mm; wielkoformat 5–10 mm – pytaj drukarnię):
   `druk-cmyk.sh … 3` poszerza viewBox i width/height o spad. **`--export-margin` w Inkscape 1.4.3
   jest ignorowane** (sprawdzone 01.10.2026 dla PDF i PNG, także z `--export-area-drawing`
   i `--export-id`) – nie licz na nie. Skrypt sprawdza, czy pas spadu jest zadrukowany; „BIAŁY”
   przy grafice do krawędzi = tło w źródle nie wychodzi za format.
3. **Tekst w krzywych** (`-T`) – `pdffonts` ma pokazać 0 fontów. Alternatywa: osadzenie fontów
   (domyślne w PDF z Inkscape), ale krzywe są bezpieczniejsze dla kroju z nietypowymi funkcjami OpenType.
4. **RGB → CMYK** Ghostscriptem (`-sColorConversionStrategy=CMYK -dProcessColorModel=/DeviceCMYK`).
   Uwaga, sprawdzone: **gradienty (shading) Ghostscript 10.06 zamienia przy konwersji na obraz CMYK
   ~360 ppi** (`pdfimages -list` pokazuje obraz) – jakościowo poprawne do druku, ale plik nie jest już
   w pełni wektorowy. Barwy płaskie zostają wektorami (0 obrazów).
5. **Kontrola**: `pdfinfo` (format w pt: mm × 2,835), `pdffonts`, `pdfimages -list`,
   `gs -sDEVICE=ink_cov` (średnie % farb C M Y K na stronie), TAC z rastra 72 dpi.

## Liczby, które warto znać

| Parametr | Wartość |
|---|---|
| 1 mm | 2,8346 pt; 1 pt = 0,3528 mm |
| Wizytówka PL/UE | 85×55 mm (+3 mm spadu = 91×61 mm = 257,95×172,91 pt – zmierzone) |
| Rozdzielczość rastrów | 300 ppi offset, 150 ppi wielkoformat oglądany z > 2 m |
| TAC | offset powlekany ≤ 300–320%, niepowlekany ≤ 260–280%, gazeta ≤ 240% |
| Czerń tekstu | 100K (sama czarna) – nie „rich black” w drobnym tekście (pasowanie) |
| Czerń apli | rich black np. C60 M40 Y40 K100 (TAC 240%) – głębsza niż 100K |
| Najcieńsza linia | 0,25 pt (0,09 mm); w kontrze 0,5 pt |

Zmierzone 01.10.2026 (`references/przyklad-wizytowka-druk.md`): tło #1E2A23 po konwersji bez profilu daje
TAC 273% – mieści się w powlekanym, na granicy niepowlekanego. Wartości ink_cov wizytówki:
C 70,7% M 55,3% Y 69,0% K 65,1% (średnio na stronę – ciemne tło na całej powierzchni).

## Profil ICC i PDF/X

Profile CMYK są w systemie: `/usr/share/color/icc/` – m.in. `ISOcoated_v2_bas.ICC` (offset
powlekany, FOGRA39), `ISOcoated_v2_300_bas.ICC` (TAC 300), `PSO_Coated_NPscreen_ISO12647_bas.ICC`,
`PSO_Uncoated_ISO12647_bas.ICC` (niepowlekany), `ISOuncoatedyellowish_bas.ICC`.
(Pliki `/danaco-nexus/danaco-programs/assets/grafika/icc/*.zip` to w rzeczywistości strony HTML, nie archiwa –
nieużywalne, zgłoszone.) Użycie: `PROFIL=/usr/share/color/icc/ISOcoated_v2_bas.ICC bash
scripts/druk-cmyk.sh …`. Z `-dSAFER` Ghostscript wymaga `--permit-file-read=/usr/share/color/icc/`
(inaczej `Permission denied` i `/undefined in --runpdf--`) – skrypt to dodaje.

Zmierzone 02.10.2026 na wizytówce (tło #1E2A23):

| Profil | ink_cov C M Y K [%] | TAC max |
|---|---|---|
| domyślny gs | 70,0 54,6 68,5 64,1 | 273% |
| ISOcoated_v2 (powlekany) | 72,7 51,3 64,8 67,8 | 273% |
| PSO_Uncoated (niepowlekany) | 67,8 39,7 59,4 74,7 | 256% – profil sam ogranicza sumę farb i przenosi na K |

Wniosek: przy papierze niepowlekanym konwertuj profilem niepowlekanym – TAC mieści się w normie
bez ręcznej korekty barwy. PDF/X-3: dodaj `-dPDFX` i plik definicji PDFX (wymaga kopii
`PDFX_def.ps` z dystrybucji Ghostscripta z wpisaną ścieżką profilu) – bez tego drukarnia
przyjmie zwykły PDF CMYK z profilem, co w praktyce wystarcza większości drukarń cyfrowych.

## Typowe błędy druku

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| biała ramka przy krawędzi po cięciu | brak spadu albo tło nie wychodzi za format | tło od −spad; `druk-cmyk.sh … 3` → „spad zadrukowany” |
| tekst ucięty przy krawędzi | elementy ważne < 3 mm od cięcia | strefa bezpieczna 3–5 mm |
| inny krój w druku | font nieosadzony/brak w drukarni | `-T` (krzywe); `pdffonts` = 0 |
| zbyt ciemne, „zamazane” aple, odbijanie | TAC > 300% | jaśniejsza barwa tła lub mniej CMY pod K |
| drobny czarny tekst rozmyty kolorowo | rich black w tekście | tekst 100K |
| barwy „wyblakłe” vs ekran | RGB poza gamutem CMYK (jaskrawa zieleń, błękit, róż) | uprzedź klienta; proof; ewentualnie Pantone |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/druk.md`