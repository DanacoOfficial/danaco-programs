---
skill: collink
danaco-id: danaco-id-0541
program: collink
plik: references/narzedzia-pakietu.md
temat: "Narzędzia pakietu ArgyllCMS obok collink: cctiff, xicclu, icclu, iccgamut, colprof; przeliczanie kolorów, liczba kanałów, potok do druku CMYK"
---

# Narzędzia pakietu ArgyllCMS obok collink

## Kiedy czytać ten plik

Czytaj go, gdy konwertujesz obraz TIFF przez profile, gdy przeliczasz pojedyncze kolory lub paletę marki przez profil, gdy analizujesz gamut profilu albo gdy budujesz potok
przygotowania materiału do druku w CMYK. Opcje samego `collink` opisuje `references/opcje-i-intencje.md`.

## Narzędzia

| Polecenie | Rola |
|---|---|
| `collink` | łączy dwa profile w device link |
| `cctiff` | stosuje profile lub gotowy device link do obrazu TIFF |
| `xicclu`, `icclu` | przeliczają kolory przez profil, wartości ze standardowego wejścia, jedna na wiersz |
| `iccgamut` | analiza gamutu profilu |
| `colprof` | tworzy profil z pomiarów; poza zakresem tego skilla |

Wszystkie leżą w `/usr/bin` i pochodzą z pakietu ArgyllCMS 3.3.0. Program nie łączy się z siecią i pracuje bez okna.

## cctiff: konwersja obrazu

```bash
cctiff sRGB-v2-magic.icc PSO_Uncoated_ISO12647_bas.ICC zrodlo.tiff wynik_cmyk.tiff
cctiff rgb2cmyk.icc zrodlo.tiff wynik_link.tiff
```

Pierwsze polecenie przelicza obraz przez dwa profile (0,027 s dla obrazu 200 na 150), a drugie przez gotowy device link (0,008 s, ponad trzy razy szybciej, bo wszystkie obliczenia
są zapieczone w jednej tabeli). Wynik przestrzeni CMYK potwierdza `identify -format '%[colorspace]'`. Przy wielu obrazach zawsze buduj link raz i stosuj go w pętli.
Dla JPEG wybierz `jpgicc` z pakietu LittleCMS, a dla jednego koloru `transicc`.

## xicclu i icclu: przeliczanie kolorów

```bash
echo "255 0 0" | xicclu -ff -ir sRGB-v2-magic.icc
printf '255 255 0\n0 0 255\n' | icclu -ff -ir sRGB-v2-magic.icc
```

| Opcja | Działanie |
|---|---|
| `-f {f,b,g}` | kierunek: forward (urządzenie do PCS), backward (PCS do urządzenia), kontrola gamutu |
| `-i {p,r,s,a}` | intencja renderowania |
| `-p {l,x,y}` | przestrzeń PCS: Lab, XYZ, xyY |

Czysta czerwień RGB przeliczona na XYZ daje `0.436035 0.222443 0.013901` (profil macierzowy). Adnotacja `(clip)` przy nasyconym kolorze podstawowym jest normalna.

### Liczba kanałów

`xicclu` po cichu dopełnia brakujące kanały zerem. Wartości `26 43 109` podane profilowi CMYK dały wiersz `26.000000 43.000000 109.000000 0.000000 [CMYK]`, czyli dane inne niż
zamierzone, bez ostrzeżenia. Podawaj dokładnie tyle wartości, ile kanałów ma przestrzeń profilu. Dla profilu CMYK opcja `-ff` przyjmuje wartości CMYK, a nie RGB.

### Kontrola gamutu

Sama opcja `-g` nie wystarcza do sprawdzenia przynależności koloru do gamutu: kończy się błędem `Must use -fb or -fif for grey axis plot`. Sprawdź składnię trybu kontroli gamutu
w pomocy programu przed użyciem.

## iccgamut: analiza gamutu

```bash
iccgamut -v PSO_Uncoated_ISO12647_bas.ICC
```

Polecenie (0,13 s) wypisuje podsumowanie profilu (datę, platformę, atrybuty, iluminant) oraz punkty biały i czarny gamutu w Lab. Służy do szybkiej oceny, jak szeroki jest gamut
profilu. Porównanie profilu źródłowego i docelowego pokazuje, jaka część gamutu źródła nie mieści się w gamucie druku, co wskazuje wagę świadomego wyboru intencji.

## Potok do druku offsetowego

1. Projekt w RGB (`magick`, `gimp`, `inkscape`).
2. `collink`: device link RGB do CMYK z profilem drukarni (Simple do iteracji, `-G` do wersji finalnej).
3. `cctiff`: zastosowanie linku do finalnych obrazów.
4. Złożenie do PDF z osadzonym profilem (`pdfcpu`, `gs`).
5. Kontrola końcowa (`verapdf`, `pdfcpu info`).

Dla krytycznych kolorów marki policz CMYK przez `xicclu` lub `transicc` (LittleCMS) i porównaj dwa niezależne silniki; rozbieżność ponad tolerancję wymaga korekty.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `collink` · danaco-id-0541 · plik `references/narzedzia-pakietu.md`
