---
skill: danaco-assets
danaco-id: danaco-id-0100
program: danaco-assets
plik: references/photos-illustrations-textures.md
temat: "Zdjęcia, ilustracje, tekstury, 3D i ruch: dobór do koncepcji i przygotowanie do użycia"
---

# Zdjęcia, ilustracje, tekstury, 3D i ruch

## Kiedy czytać ten plik

Gdy projekt potrzebuje obrazów. Wyszukują je: `zdjecia-szukaj` (zdjęcia), `danaco-assets` (ilustracje, tekstury,
3D, Lottie, wzory, sceny mockupów), `pixabay`, `szukaj-zdjec`, `muzea-cc0`, `europeana` (poza zbiorem lokalnym).
Ten plik uczy wyboru i przygotowania.

## Zdjęcia: wybór oczami, nie słowami kluczowymi

Opis zdjęć w indeksie jest automatyczny. Pomiar z 10.10.2026: fraza `pottery clay` daje 356 trafień, a wśród
pierwszych są sukulent w doniczce, zielona roślina w dłoniach i miska z kokosem. Na 9 obejrzanych kandydatów
do projektu „ręka zostawia ślad w glinie” pasowały dwa (dłonie w glinie na stole, rząd matowych naczyń).
Reguła: **nigdy nie wybieraj zdjęcia po podpisie; zrób arkusz miniatur i obejrzyj.**

```bash
zdjecia-szukaj pottery hands --orientacja pozioma --min-szer 4000 -n 12     # kandydaci, ID w pierwszej kolumnie
/danaco-nexus/danaco-programs/catalog/skills/danaco-zasoby/scripts/arkusz-zdjec.sh arkusz.png ID1 ID2 ID3 ...
```

Obejrzyj PNG (Read). Miniatury 640 px są mocno skompresowane: oceniasz kadr, światło, nastrój i kolor, nie
ostrość. Kryteria wyboru, w tej kolejności:

| Kryterium | Dobre | Słabe |
|---|---|---|
| Idea | zdjęcie niesie myśl projektu (dłonie w glinie = ślad ręki) | „ładne”, ale o czymś innym (ogień, misa dźwiękowa) |
| Kadr | jeden bohater, wyraźna strefa na tekst, linie prowadzą do treści | równomierny chaos, bohater w rogu bez powodu |
| Światło i temperatura | zgodne z paletą projektu (ciepłe z gliną, zimne z technologią) | zdjęcie zimne w ciepłym projekcie bez celu |
| Nasycenie | zbliżone do palety; jedno zdjęcie może być akcentem | kolory konkurujące z kolorem marki |
| Ludzie | twarze obce, anonimowe, nierozpoznawalne w reklamie | pozowane uśmiechy „zespołu” |
| Rozdzielczość | oryginał co najmniej 2× szerzej niż wyświetlany obraz | oryginał 1000 px na pełnoekranowe hero |

Filtr koloru (`--kolor`) łapie fragment nazwy (`brown` łapie `saddlebrown`, `rosybrown`) i oparty jest na
kolorach dominujących; jest narzędziem zawężania, nie oceny. Zbiór lokalny ma mało ludzi przy pracy i
biznesu: wtedy `pixabay`; dzieła dawne i ornament: `muzea-cc0`, `europeana`.

### Zestaw zdjęć jako całość

Na stronie 3 zdjęcia z jednej sesji światła wyglądają jak sesja, 3 zdjęcia z różnych jak katalog stocków.
Dobierz zdjęcia o podobnej temperaturze, głębi ostrości i skali (zbliżenie, plan średni, ogólny) albo
ujednolicić je jednym zabiegiem: ta sama korekta koloru, ten sam kadr 3:2, ten sam promień rogów.

## Przygotowanie zdjęcia do użycia

Zbiór lokalny wydaje 1920 px JPG bez sieci (`zdjecia-szukaj --pobierz ID -o public/img`, zawsze z
plikiem opisu `.txt` obok). Z tego pliku robisz warianty w `magick`:

```bash
J=public/img/unsplash-ID-1920.jpg
magick "$J" -resize 1280x -quality 55 hero-1280.avif   # AVIF
magick "$J" -resize 1280x -quality 78 hero-1280.webp   # WebP
magick "$J" -resize 1280x -quality 82 -strip -interlace Plane hero-1280.jpg   # zapas
```

Pomiar z 10.10.2026 (dłonie w glinie, oryginał 1920 px = 265 KB):

| Wariant 1280 px | Rozmiar | Uwagi |
|---|---|---|
| JPG q82 | 99 KB | zapas dla starych przeglądarek |
| WebP q78 | 41 KB | −85 % wobec 1920 JPG |
| AVIF q55 | 23,6 KB | −91 %, po obejrzeniu bez widocznych artefaktów |

Reguły: hero do 200 KB w największym wariancie, zdjęcia w treści do 120 KB; `<picture>` z AVIF, WebP, JPG;
atrybuty `width` i `height` (bez skoków układu), `loading="lazy"` poza pierwszym ekranem, `fetchpriority="high"`
na hero. Jakość mierz, nie zgaduj: `ssimulacra2` (skill grafiki `obraz`) porównuje oryginał z wariantem;
orientacyjnie poniżej 70 widać artefakty, powyżej 85 obraz jest praktycznie nieodróżnialny. Pełny `<picture>` i `blur_hash`:
`zdjecia-szukaj/references/zdjecie-hero-na-stronie.md`.

Plik opisu `.txt` kopiuj razem ze zdjęciem; miniatur `podglad/` i katalogu `1920/` nie publikuj, wydawaj
tylko przez `--pobierz`.

## Ilustracje

Ilustracje (`danaco-assets szukaj ILUSTRACJA --rodzaj grafika`) to najczęstsze źródło generyczności:
rozpoznawalny styl „startup” zdradza brak koncepcji. Używaj ich tam, gdzie nikt nie oczekuje oryginału:
puste stany, błędy 404, onboarding. W miejscach marki (hero, o nas) preferuj zdjęcie, własną grafikę lub
ilustrację dopasowaną do palety.

- **Dopasuj do palety**: policz kolory w SVG i podmień dominujący akcent na kolor marki.

```bash
grep -oE '#[0-9a-fA-F]{6}' ilustracja.svg | sort | uniq -c | sort -rn | head -3   # które kolory dominują
sed -i 's/#6c63ff/#b5603a/gI' ilustracja.svg                                          # podmiana akcentu
```

- Jeden styl na produkt: nie mieszaj płaskich postaci z ilustracjami liniowymi.
- Zestawy postaci (`open-peeps`, `humaaans`) składa się z części; dopasuj skórę, odzież i tło do palety.
- Awatary: `awatar` (generator) zamiast losowych zdjęć osób.
- SVG po edycji przepuść przez `svgo` i obejrzyj w docelowym rozmiarze.

## Tekstury, wzory i tła

| Potrzeba | Gdzie |
|---|---|
| tło sekcji inne niż plama koloru | `tlo-svg`, `grafika/wzory/hero-patterns`, `css-pattern` (bez bajtu obrazu, kolor w zmiennej CSS) |
| tło animowane | `grafika/wzory/tla-animowane` (vanta, granim); pomiar wydajności przed użyciem |
| powierzchnia PBR do renderu 3D | `grafika/tekstury/ambientcg`, `polyhaven` |
| ziarno i szum | `grafika/tekstury/szum-svg`; nakładka o krycie 3–6 % |
| paleta lub gradient wyprowadzony z koloru | `grafika/gradienty` (tailwind-colors, open-color, nice-color-palettes) |

Faktura ma być wyczuwalna, nie widoczna: nakładka przy kryciu powyżej 8 % zaczyna konkurować z treścią.
Wzór powtarzalny sprawdź na krawędziach (szew) i w dwóch skalach.

## 3D, Lottie, dźwięk

`danaco-assets szukaj character --rodzaj 3d` (opisy po angielsku), `--rodzaj animacja` dla Lottie,
`--rodzaj dzwiek` dla dźwięków interfejsu. Przetwarzanie: `gltf-transform optimize` (rozmiar modelu),
`f3d` (podgląd), `ffmpeg` (dźwięk); sceny mockupów: program `mockup` (dziś jedna scena: wizytówka).
Model 3D na stronie: do 1 MB po kompresji, plakat (obraz zastępczy) widoczny przed załadowaniem. Animacja
Lottie: do 100 KB i zatrzymanie przy `prefers-reduced-motion`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `references/photos-illustrations-textures.md`
