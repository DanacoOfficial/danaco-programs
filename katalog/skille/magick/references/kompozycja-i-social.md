# Kompozycja grafik i formaty social media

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
6. **Logo na zdjęciu**: wariant zależny od tła (ciemne tło → negatyw/mono białe, skill `inkscape`
   `warianty-logo.py`); kontrast znaku ≥ 3:1, inaczej podkładka lub inne miejsce.
7. **Krój marki**, polskie znaki – sprawdź `magick -list font | grep Nazwa`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst nieczytelny na fragmencie | kontrast liczony średnio / gradient za nisko | pomiar najjaśniejszego bloku, przejście nad tekstem |
| twarz ucięta w story | kadr środkowy | FX/FY na twarz |
| logo ginie na niebie | ciemne logo na jasnym, jasne na ciemnym | `LOGO_NEGATYW`, raport „logo ~X:1” |
| tekst w strefie UI story | brak stref bezpiecznych | 250/340 px |
| rozmazany tekst | grafika skalowana z mniejszej | renderuj w docelowym rozmiarze |
