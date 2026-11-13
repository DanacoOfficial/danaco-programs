---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/composition-and-social.md
temat: "Kompozycja grafik i formaty social media"
---
# Kompozycja grafik i formaty social media

Kiedy czytać ten plik: przygotowujesz grafikę z tekstem albo logo na zdjęciu, zwłaszcza komplet
formatów mediów społecznościowych skryptem `scripts/social-grafiki.sh`.

## Formaty (piksele) i strefy

| Format | Rozmiar | Uwagi |
|---|---|---|
| link / OG (Facebook, LinkedIn, X, komunikatory) | 1200×630 | tekst duży – podgląd bywa 500 px szer. |
| Instagram kwadrat | 1080×1080 | |
| Instagram pion (feed) | 1080×1350 | najwięcej miejsca w feedzie |
| Story / Reels / TikTok | 1080×1920 | strefy: górne 250 px (profil), dolne 340 px (odpowiedź) – bez tekstu i logo |
| YouTube miniatura | 1280×720 | |

## Zasady kompozycji (co odróżnia grafikę profesjonalną)

1. **Hierarchia**: jeden nagłówek (≤ 7–8 słów), logo małe (≈ 20% szerokości), bez akapitów.
2. **Kontrast tekstu ≥ 4,5:1 w najjaśniejszym miejscu pod tekstem**, nie średnio. Średnia zawyża
   (zdjęcie z niebem: średnio OK, nad chmurą – nieczytelnie). `social-grafiki.sh` mierzy bloki 24×8.
3. **Przyciemnienie tylko tam, gdzie tekst**: przejście kończy się NAD tekstem, pod tekstem pełne
   krycie. Gradient liniowy na całą wysokość zostawiał górne wiersze na jasnym tle (zmierzone 2,9:1
   przy kryciu 0,92); z przejściem nad tekstem wystarczyło krycie 0,45–0,55 (4,8–5,7:1) – mniej
   „zabrudzone” zdjęcie.
4. **Punkt zainteresowania** (FX, FY) – kadr cover przesuwany do niego; twarze i produkty nie mogą
   być ucięte ani przykryte tekstem.
5. **Marginesy 5–8%** szerokości; tekst i logo wyrównane do jednej linii (lewa krawędź).
6. **Logo na zdjęciu**: wariant zależny od tła (ciemne tło → negatyw albo mono białe, przygotuj
   w `inkscape` i podaj zmienną `LOGO_NEGATYW`); kontrast znaku ≥ 3:1, inaczej podkładka lub inne miejsce.
7. **Krój marki**, polskie znaki – sprawdź `magick -list font | grep Nazwa`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst nieczytelny na fragmencie | kontrast liczony średnio / gradient za nisko | pomiar najjaśniejszego bloku, przejście nad tekstem |
| twarz ucięta w story | kadr środkowy | FX/FY na twarz |
| logo ginie na niebie | ciemne logo na jasnym, jasne na ciemnym | `LOGO_NEGATYW`, raport „logo ~X:1” |
| tekst w strefie UI story | brak stref bezpiecznych | 250/340 px |
| rozmazany tekst | grafika skalowana z mniejszej | renderuj w docelowym rozmiarze |

## Przykład z pomiarem kontrastu

```bash
LOGO_NEGATYW=logo-negatyw.svg bash scripts/social-grafiki.sh zdjecie.jpg logo.svg \
  "Meble z litego drewna – projekt i wykonanie" social 62 55
```

Wynik na zdjęciu wnętrza 2400 px (02.10.2026):

```
og     1200x630   kadr 2400x1260+0+90  | gradient 0.45 | tekst 4.9:1 OK | logo ~2.9:1 | 195568 B
ig     1080x1080  kadr 1350x1350+813+0 | gradient 0.55 | tekst 4.8:1 OK | logo ~3.5:1 | 289633 B
story  1080x1920  kadr 759x1350+1108+0 | gradient 0.55 | tekst 5.7:1 OK | logo ~3.9:1 | 364008 B
```

Pierwsze wersje skryptu (gradient stały 0,72, kontrast liczony średnio) raportowały 2,5–4,3:1; dopiero
przejście kończące się nad tekstem dało 4,8–5,7:1 przy kryciu 0,45–0,55. Logo poniżej 3:1 (tu OG na
jasnym niebie) przesuń w ciemniejsze miejsce albo daj mu podkładkę. Próba 10.10.2026 na zdjęciu
z lotu ptaka (1920×3417, formaty og i story): 12 s, tekst 5,6:1 i 6,7:1; ciemne logo na ciemnej
zieleni dostało ~2,0:1 i skrypt to zgłosił.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/composition-and-social.md`
