---
name: lottie-narzedzia
description: "Pakiet kompetencji animacji Lottie na bazie python-lottie (lottie-convert, python-lottie): animacja logo z SVG gotowymi stylami ruchu (wejście ze staggerem i przestrzeleniem, rysowanie konturu, kołysanie, puls – pętle bez szwu), podgląd klatek i porównanie z prawdziwym odtwarzaczem webowym, audyt zgodności i wagi z bezpiecznym odchudzaniem, eksport do wideo (H.264, WebM z alfą, ProRes 4444), naklejki Telegram TGS 512×512, konwersje Lottie ↔ SVG/TGS/dotLottie/GIF/WebP/PNG, budowa animacji kodem. Sięgaj po ten skill, gdy pada „animowane logo na stronę”, „animacja logo Lottie”, „logo reveal”, „loader z logo”, „przekonwertuj Lottie na GIF/MP4/WebP”, „naklejka Telegram”, „zmniejsz plik Lottie”, „czy ta animacja zadziała na iOS/Androidzie”, „wygeneruj animację Lottie kodem”; w odróżnieniu od pakowania wielu animacji w jeden plik (`lottie-pakuj`) i logo 3D (`logo3d`)."
license: python-lottie (biblioteka i lottie-convert) — licencja MIT. Użycie komercyjne bez ograniczeń.
---

# Lottie – pakiet animacji logo i konwersji

## Kiedy i po co

Lottie to wektorowa animacja w JSON: logo animowane na stronie waży kilka kB (logo „Brzoza”: 3,5 kB
w gzip wobec 126 kB GIF-a), skaluje się bez utraty ostrości i odtwarza w lottie-web, aplikacjach
Android/iOS i Telegramie. Ten pakiet zamienia płaskie logo SVG w animację o jakości motion designu,
mierzy ją i eksportuje do formatów, które klient faktycznie użyje.

Użyj, gdy: animowane logo w nagłówku/ekranie startowym, loader z sygnetem, logo reveal do wideo,
naklejka, konwersja Lottie ↔ inne formaty, audyt cudzego pliku Lottie (waga, zgodność).
Nie używaj do: logo 3D i animacji fotorealistycznej (→ `logo3d`), edycji wizualnej krzywych ruchu
(→ `glaxnimate`), animacji na stronie wymagającej interakcji złożonej (→ Rive, `anim-klatki`),
montażu wideo (→ `ffmpeg`).

## Model mentalny specjalisty

1. **Ruch służy czytelności marki.** Krótko (1,2–2,4 s), od znaku do nazwy, wyhamowanie, stan
   końcowy ≥ 35% czasu, jeden pomysł na ruch (`references/ruch-i-jakosc.md`).
2. **Źródło w krzywych i z nazwanymi grupami.** Import SVG zachowuje `id` grup jako nazwy –
   `<g id="sygnet">`, `<g id="logotyp">` to uchwyty do animacji. Tekst w SVG = problem w każdym
   odtwarzaczu.
3. **Odtwarzacz docelowy decyduje.** Wyrażenia, efekty, merge paths, tekst działają tylko
   w części odtwarzaczy – audyt przed oddaniem.
4. **Mierz zamiast oglądać jedną klatkę**: pasek klatek, pierwsza vs ostatnia (pętla), render
   referencyjny vs przeglądarkowy, waga po gzip, `ffprobe` wideo.
5. **Najlżejszy format, który działa**: JSON (gzip na serwerze) / dotLottie > WebM > MP4 > GIF.

## Uruchamianie

- `lottie-convert WEJ WYJ [opcje]` – konwersje (format z rozszerzenia).
- `python-lottie skrypt.py` – Python z biblioteką `lottie` 0.7.2; skrypty pakietu uruchamiaj tak.
- `anim-klatki plik.json -o kat -r 512x512 -t 0,0.8 --tlo '#FFFFFF'` – klatki z prawdziwego
  odtwarzacza webowego (Chromium) – odbiór zgodności.
- Wszystko CPU, bez sieci; animacje logo renderują się w sekundach.

## Przepisy

### A. Animowane logo na stronę (najczęstsze)
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/lottie-narzedzia/scripts
python-lottie $S/animuj-logo.py logo-krzywe.svg logo.json --styl wejscie --grupy sygnet,logotyp
bash $S/podglad-lottie.sh logo.json podglad 6 --web
python3 $S/kontrola-lottie.py logo.json --zaokraglij 2 -o logo.min.json
```
Decyzje: marka poważna → `--opoznienie 0.1`, krótszy `--czas 1.2`; marka lekka → `wejscie`
z przestrzeleniem (domyślne). Kolejność `--grupy` = kolejność opowiadania (znak → nazwa).
Ostrzeżenie „mniej niż 35% czasu na odczytanie” → wydłuż `--czas`. Kod HTML z
`prefers-reduced-motion` – `references/ruch-i-jakosc.md` (sprawdzony zrzutem strony).
Przykład z liczbami: `examples/01-logo-wejscie-na-strone.md`.

### B. Logo reveal (rysowanie) i pętle
`--styl rysowanie` (kontur 0 → 100%, potem wypełnienie), `--styl kolysanie` (±6° od podstawy znaku),
`--styl puls` (100 → 106 → 100%). Pętle: `podglad-lottie.sh` musi pokazać pierwsza vs ostatnia
< 1% (zmierzone 0,00–0,04%). `examples/02-rysowanie-i-petle.md`.

### C. Wideo do social/montażu
```bash
python-lottie $S/lottie-do-wideo.py logo.json wideo --szerokosc 1920 [--tlo "#F4F1EA"] [--powtorz 3]
```
MP4 H.264 (wszędzie), WebM VP9 z alfą (nakładka na stronę), MOV ProRes 4444 z alfą (DaVinci,
Premiere). Nie `lottie-convert x.mp4` – daje kodek mpeg4, którego przeglądarki nie odtwarzają.

### D. Naklejka Telegram
```bash
python-lottie $S/naklejka-tgs.py anim.json naklejka.tgs
```
512×512, wyśrodkowanie z marginesem, 30/60 fps, ≤ 3 s, ≤ 64 KB, kontrola rastrów i wyrażeń.

### E. Audyt i odchudzenie cudzego pliku
```bash
python3 $S/kontrola-lottie.py animacja.json                       # zgodność i waga
python3 $S/kontrola-lottie.py animacja.json --zaokraglij 2 -o min.json   # −6…−45%, RMSE < 0,5%
```
Kod 2 = renderer referencyjny nie obsługuje pliku (np. warstwy tekstowe) – sprawdź `anim-klatki`.

### F. Konwersje i budowa kodem
Tabela formatów, polecenia i pułapki: `references/konwersje-i-formaty.md`.
API (klatki kluczowe, easing, Trim, anchor): `references/api-python-lottie.md`.

## Kryteria jakości efektu

| Kryterium | Próg / metoda |
|---|---|
| czas | intro 1,2–2,4 s; stan końcowy ≥ 35% czasu |
| pętla | pierwsza vs ostatnia klatka RMSE < 1% |
| zgodność | `kontrola-lottie.py` bez ostrzeżeń dla docelowych odtwarzaczy |
| wierność | python-lottie vs przeglądarka < 1% w klatkach statycznych |
| waga logo | JSON po zaokrągleniu < 30 kB, gzip < 10 kB; render przed/po < 0,5% RMSE |
| wideo | `ffprobe`: h264/yuv420p, liczba klatek = op − ip, parzyste wymiary |
| dostępność | `prefers-reduced-motion`, `aria-label`, pętla > 5 s – zatrzymywalna |

## Lista kontrolna przed oddaniem

- [ ] SVG w krzywych, grupy nazwane; pasek klatek obejrzany (klatka 0, środek, koniec).
- [ ] Ruch: kolejność znak → nazwa, wyhamowanie, czas na odczytanie.
- [ ] Pętle bez szwu (pomiar), intro kończy się stanem identycznym z logo statycznym.
- [ ] `kontrola-lottie.py` – brak funkcji spoza zakresu docelowego odtwarzacza; plik zaokrąglony.
- [ ] Porównanie z `anim-klatki` (prawdziwy odtwarzacz).
- [ ] Wideo przez `lottie-do-wideo.py`, sprawdzone `ffprobe`.
- [ ] Kod osadzenia z `prefers-reduced-motion`; pliki próbne usunięte (`rm`).

## Łańcuchy z innymi programami katalogu

`inkscape` (`zestaw-logo.sh` → `logo-krzywe.svg` z grupami `sygnet`/`logotyp`) → **ten pakiet** →
strona (lottie-web/dotlottie-web z `zasoby/web-biblioteki`), `ffmpeg` (montaż z dźwiękiem),
`lottie-pakuj` (wiele animacji w jeden `.lottie`), `glaxnimate` (ręczna korekta krzywych,
animowany SVG), `logo3d` (wersja 3D tego samego logo), `shot-scraper`/`playwright` (zrzut strony
z animacją). Gotowe animacje do inspiracji i testów: `/danaco-nexus/danaco-programs/zasoby/motion/lottie/`.

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| animacja logo z SVG | `scripts/animuj-logo.py` → `examples/01-…`, `examples/02-…` |
| podgląd, pętla, zgodność z przeglądarką | `scripts/podglad-lottie.sh` |
| audyt, waga, zaokrąglenie | `scripts/kontrola-lottie.py` |
| wideo MP4/WebM/ProRes | `scripts/lottie-do-wideo.py` → `examples/03-wideo-i-naklejka.md` |
| naklejka Telegram | `scripts/naklejka-tgs.py` |
| zasady ruchu, waga, odtwarzacze, kod HTML | `references/ruch-i-jakosc.md` |
| konwersje formatów i ich pułapki | `references/konwersje-i-formaty.md` |
| budowa i modyfikacja kodem (API) | `references/api-python-lottie.md` |
| coś nie działa | `references/bledy.md` |
| pliki wzorcowe | `examples/logo-krzywe.svg`, `examples/logo-wejscie.min.json`, `examples/style-paski.jpg` |

Wszystkie skrypty i przykłady uruchomione na tym serwerze 01–02.10.2026.
