---
skill: logo3d
danaco-id: danaco-id-0021
program: logo3d
plik: references/materials-and-lighting.md
temat: "Materiały PBR, światło studia i kamera w logo3d"
---

# Materiały, światło i kamera – jak myśli fotograf produktowy

## Kiedy czytać ten plik

Czytaj, gdy wybierasz materiał (metal, szkło, plastik w barwie marki, neon), poprawiasz „tani” albo płaski render lub dobierasz HDRI i ujęcie.

## Zasada nadrzędna

**Metal pokazuje to, co odbija; dielektryk (plastik, mat) pokazuje światło, które na niego pada.**
Dlatego scena studyjna logo3d ma elementy widoczne tylko w odbiciach: blendę na podłodze (pionowe
czoło litery oglądane lekko z góry odbija to, co leży przed nim na podłodze), softboxy paskowe
(linie odblasków na fazach, light linking – oświetlają tylko logo), cykloramę (brak horyzontu),
podłogę z lakierem (rozmyte odbicie), poświatę na tle (separacja).

Konsekwencja zmierzona 01.10.2026: moce dobrane pod metal przepalały dielektryki – czarny `mat`
renderował się jasnoszary (lico 216/255), czerwony `plastik` różowy (255,216,212). Po dodaniu
mnożnika `LOGO3D_DIELEKTRYK` (domyślnie 0,05 dla plastik/mat/neon w scenach studyjnych):
plastik w barwie marki #2E7D4F (46,125,79) → lico (49,115,73) w ciemnym studiu i (62,126,86)
w jasnym; mat → 90/255 (ciemny grafit, czytelny na czarnym tle). Szkło wyłączone z mnożnika –
potrzebuje jasnych odbić (z mnożnikiem robiło się niewidoczne). Porównanie:
`assets/dielektryki-przed-poprawka.jpg` / `dielektryki-po-poprawce.jpg`.

## Materiały – przepisy

| Cel | Polecenie (fragment) | Uwagi |
|---|---|---|
| złoto premium | `--material zloto` (studio) | ciepła poświata domyślna; granatowe tło `--tlo '#0b1020' --poswiata '#3b5bdb'` |
| złoto różowe / antyczne | `--kolor '#e8b4a0'` / `--kolor '#c9a15a' --szorstkosc 0.35` | |
| chrom | `--material chrom --poswiata '#6bb8ff'` | idealne lustro: bez wyraźnego otoczenia jest płaski; w scenie przezroczystej `--hdri city --swiatla dramatyczne` |
| stal szczotkowana | `--material szczotkowany` | prawdziwa anizotropia – edycja `.blend` (`Anisotropic` 0,6–0,9) |
| plastik w barwie marki | `--material plastik --kolor '#2E7D4F'` | barwa w renderze ≈ HEX marki (zmierzone wyżej) |
| soft-touch | `--material mat --kolor '#1b1b1b' --szorstkosc 0.8` | |
| szkło | `--material szklo --glebokosc 0.12 --bevel 0.02 --probki 512` | grubość i faza tworzą załamania; barwienie delikatne (`#9fd8ff`) |
| neon | `--material neon --kolor '#ff2bd6' --scena przezroczysta --hdri night --hdri-moc 0.2 --swiatla brak --tlo '#0b0b14'` | kontur (obrys → kontur); blask dodaj w postprodukcji |

Przegląd materiałów na jednym znaku: `scripts/przeglad-materialow.sh` (8 materiałów 480×270/16
próbek: 17 s łącznie). Plansza: `assets/materialy-plansza.jpg`.

## Kamera i kompozycja

- `--kamera 3/4` (domyślna) – widać grubość bryły; najlepsza dla metali (czoła łapią gradient blendy).
- `--kamera front` – symetrycznie, do sygnetów i księgi znaku. Uwaga z planszy materiałów:
  w ujęciu frontalnym metale (chrom, srebro, stal) mają lico prawie jednolicie jasne – odbijają
  środek blendy; dla metali wybieraj 3/4 albo `nisko`.
- `--kamera nisko` – monumentalnie.
- Proporcje: 16:9 1920×1080 (hero), 1:1 2048×2048 (social, awatar), 4:5 1600×2000, 9:16
  1080×1920, OG 1200×630.
- Logo z elementami na różnych wysokościach (sygnet stoi na podłodze, napis wyżej) – napis „wisi”
  nad podłogą (widać w `assets/hero-zloto-podglad.jpg`); to zgodne z układem 2D. Jeśli ma stać –
  przygotuj osobny układ SVG z napisem na linii podstawy sygnetu.

## Oświetlenie sceny przezroczystej

HDRI daje odbicia; klucz (lewo-góra-przód) buduje bryłę; kontra (tył-prawo) odkleja od tła;
wypełnienie rozjaśnia cienie. Najtańsza poprawa wyglądu: obrót HDRI – seria
`TRYB=hdri przeglad-materialow.sh logo.svg kat "0 60 120 180 240 300" -- --scena przezroczysta --material chrom`
i wybór najlepszego refleksu przed finałem.

Wybór HDRI: `studio` – neutralny; `interior` – ciepłe, bogate odbicia (złoto, szkło); `city` –
kontrastowy horyzont (chrom); `sunset/sunrise` – kampanie; `night` – neon; `forest/courtyard` –
marki eko. 997 HDRI Poly Haven 2k: `ls /danaco-nexus/danaco-programs/assets/media/blender/polyhaven-hdri-pelne`.

## Kryteria „drogiego” wyglądu (oceniaj na renderze)

1. Na każdym czole przejście tonalne ciemny dół → jasna góra (nie jednolita plama).
2. Fazy rysują cienkie jasne linie (odblaski softboxów) – bryła czytelna.
3. Tło ciemniejsze od logo, bez jasnej podłogi; odbicie logo w podłodze rozmyte i gasnące.
4. Prześwietlenia < 0,5% pikseli, szum tła < 1,5% (`scripts/kontrola-renderu.sh`; hero: 0,30% i 0,09%).
5. Barwa marki (plastik/mat) w licu ±10 jednostek RGB od HEX.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo3d` · danaco-id-0021 · plik `references/materials-and-lighting.md`
