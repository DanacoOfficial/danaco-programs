---
skill: logo3d
danaco-id: danaco-id-0021
program: logo3d
plik: references/animation.md
temat: "Animacja logo 3D: typy ruchu, czasy, skrypt animuj.sh, kodowanie MP4 i WebM"
---

# Animacja logo 3D

## Kiedy czytać ten plik

Czytaj, gdy zlecenie dotyczy animacji logo 3D (intro, logo sting, pętla, reveal, obrót): wybór typu ruchu, liczby klatek, czasu renderu i kontroli płynności.

Narzędzia: `scripts/animuj.sh` (logo3d → `.blend` → klatki → MP4 + WebM [+ GIF]) i
`scripts/animacja-logo.py` (ruch w scenie). Typy:

| Typ | Ruch | Pętla | Zastosowanie | Długość |
|---|---|---|---|---|
| `blysk` | smuga światła przejeżdża po logo (pas na podłodze przed logo, odbija się w licach); blenda przygaszona do 20% w trakcie i pełna na końcu; klucz rozjaśnia się 15% → 100% | nie | intro/outro wideo, „logo sting”, ekran startowy | 2–3 s |
| `kolysanie` | ±20° (`--kat`) sinus wokół osi pionowej | tak, bez szwu | tło strony, ekran oczekiwania, social | 3–4 s |
| `wjazd` | obrót 75° → 0° z wyhamowaniem i lekkim przestrzeleniem (BACK, EASE_OUT), kamera dojeżdża 12%; ostatnie 30% – logo stoi | nie | otwarcie prezentacji, reveal | 2–3 s |
| `obrot` | 360° liniowo | tak | sygnety symetryczne (napisy pokazują lustrzany tył) | 4–6 s |

## Zasady ruchu (co odróżnia animację profesjonalną)

- **Wyhamowanie** (ease-out) na wejściu, przyspieszenie (ease-in) na wyjściu; ruch liniowy tylko
  w pętlach obrotowych.
- **Czas na odczytanie**: logo nieruchome min. 0,7–1 s na końcu intro (w `wjazd` – 30% klatek).
- **Jeden ruch naraz**: obrót ALBO błysk ALBO dojazd kamery – logo marki to nie pokaz efektów.
- **24/25 fps** wystarcza (film), 30 fps – interfejsy/social; 60 fps tylko dla UI.
- **Szum między klatkami**: stały seed (`use_animated_seed = False`) + odszumianie – mniej
  „mrówek”. Kontrola: `animuj.sh` liczy RMSE między kolejnymi klatkami; skoki > 3× mediany
  w środku ruchu = migotanie lub szarpnięcie. W `wjazd` skoki w klatkach 1–5 są zamierzone
  (najszybsza faza ruchu) – rozważ `--rozmycie-ruchu`.

## Formaty wyjściowe

- MP4 H.264, `yuv420p`, `+faststart`, CRF 18 – uniwersalny (wszystkie przeglądarki, PowerPoint).
- WebM VP9 CRF 32 – zwykle większy od H.264 przy tych ustawieniach (zmierzone niżej); używaj, gdy
  potrzebna przezroczystość (VP9 z alfą: `-pix_fmt yuva420p` z klatek RGBA sceny przezroczystej).
- GIF (`GIF=1`, 480 px, 15 fps, paleta) – tylko poczta/komunikatory.
- Lottie (wektor) – inna technika: skill `lottie-narzedzia` (animacja płaskiego SVG).

## Zmierzone 01.10.2026 (8 wątków)

| Typ | Klatki | Rozdz. / próbki | Czas | MP4 | WebM | RMSE klatka→klatka (mediana / max) |
|---|---|---|---|---|---|---|
| blysk (złoto, logo) | 48 | 640×360 / 16 | 85 s (1,77 s/kl.) | 90 779 B | 139 784 B | 1,00% / 5,73% (pierwsza wersja z pasem z przodu) |
| blysk (wersja końcowa) | 24 | 480×270 / 16 | 29 s (1,20 s/kl.) | 44 126 B | 85 905 B | 2,18% / 4,42%, bez skoków |
| kolysanie (chrom, sygnet) | 24 | 480×270 / 12 | 21 s | 33 307 B | 58 927 B | 5,57% / 10,18%, bez skoków |
| wjazd (chrom, sygnet) | 24 | 480×270 / 12 | 22 s | 31 663 B | 46 639 B | 2,98% / 14,69%, skoki kl. 1–5 |

Szacunek finału: 1920×1080 = 16× pikseli 480×270; przy 64 próbkach ~4× próbek → ~70–80 s/klatkę
na 8 wątkach → 72 klatki ≈ 1,5 h. Dlatego: podgląd ruchu zawsze w 480×270/12–16 próbek, finał
dopiero po akceptacji; finał uruchamiaj w tle z `LIMIT` dopasowanym do liczby klatek.

## Ewolucja efektu `blysk` (lekcja)

1. Przesuwanie istniejącej kontry – efekt niewidoczny.
2. Pas światła przed logo, skierowany na logo – prawie niewidoczny: pionowe czoło metalu odbija
   PODŁOGĘ przed sobą, a nie światło z przodu.
3. Pas leżący na podłodze, świecący w górę + przygaszona blenda – smuga wyraźnie wędruje
   (`assets/animacja-blysk-klatki.jpg`). Wniosek ogólny: ruch odblasku na metalu projektuje się
   przez to, CO się odbija, nie przez to, co oświetla.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo3d` · danaco-id-0021 · plik `references/animation.md`
