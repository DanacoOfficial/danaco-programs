---
name: remotion
description: "Tworzenie wideo z kodu React (animacje, wideo programistyczne, generowane automatycznie materiały) poleceniem `remotion` na serwerze Danaco Nexus. Użyj tego skilla, gdy trzeba: wyrenderować kompozycję React do pliku MP4/WebM/GIF (`remotion render`), wygenerować pojedynczą klatkę/miniaturę (`remotion still`), sprawdzić dostępne kompozycje w projekcie (`remotion compositions`), sparametryzować render danymi (np. tekst, liczby, kolory z zewnętrznego źródła przez `--props` albo wsadowo z JSON/CSV), dobrać przestrzeń barw i współbieżność, renderować bez sieci (czcionki lokalne zamiast Google Fonts). Sięgaj po ten skill, gdy zadanie to „wideo z danych/szablonu” — napisy z animacją, karty produktowe jako krótkie klipy, zestawienia liczbowe jako animowana grafika — czyli programistyczne generowanie wideo, różne od montażu gotowego materiału (to `ffmpeg`/`kdenlive`/`shotcut`) i od animacji matematycznej (to `manim`)."
---

# Remotion na serwerze Danaco Nexus

## 1. Do czego służy i kiedy sięgać

Remotion zamienia komponenty React w wideo: każda klatka to render komponentu dla numeru klatki
(`useCurrentFrame()`), animacja to funkcja czasu (`interpolate`, `spring`), a dane wchodzą jako props –
jeden szablon daje dziesiątki wariantów (karty produktów, wyniki, zapowiedzi) bez ręcznego montażu.

**Kiedy NIE:** montaż nagrań → `ffmpeg`/`kdenlive`/`melt` (Remotion może je tylko osadzić przez
`<OffthreadVideo>`); animacja matematyczna → `manim`; plansza HTML/GSAP bez Reacta → `hyperframes`;
animacja do aplikacji (Lottie) → `lottie-narzedzia`. Polecenie `remotiond` (Deno) usunięto 30.09.2026 –
używaj `remotion` (Node) albo `remotionb` (Bun).

## 2. Instalacja i przygotowanie projektu

```
/danaco-nexus/danaco-programs/bin/remotion → /danaco-nexus/danaco-programs/kod/node/lib/node_modules/@remotion/cli   (4.0.524)
export PATH=/danaco-nexus/danaco-programs/kod/node/bin:$PATH        # node v26.8.2 – potrzebny także do skryptów wsadowych
```
Szablon z kompletem pakietów `@remotion/*` (bundler, renderer, transitions, motion-blur, lottie,
three, captions, google-fonts, noise, shapes, paths, tailwind-v4…): `/danaco-nexus/danaco-programs/wideo/remotion/szablon`
(`node_modules` 522 MB).

**Zasada krytyczna: kopiuj `node_modules`, nigdy nie linkuj.** Pierwsze `compositions`/`render`
pobiera Chrome Headless Shell do `node_modules/.remotion/` (**220 MB**, 02.10.2026) i zapisuje cache
webpacka w `node_modules/.cache/`. Dowiązanie do szablonu zapisałoby to w `/danaco-nexus/danaco-programs`.
```bash
mkdir -p projekt/src projekt/public && cd projekt
cp -r /danaco-nexus/danaco-programs/wideo/remotion/szablon/node_modules .      # 1,3 s (reflink)
cp /danaco-nexus/danaco-programs/wideo/remotion/szablon/package.json .
```
Pierwsze `remotion compositions src/index.jsx` w nowej kopii: 9 s (pobranie przeglądarki + bundle);
dalej offline. Kopia waży ok. 750 MB – usuń ją (`rm -r`) po zadaniu.

Gotowy, sprawdzony projekt przykładowy: `references/przyklad/` (karta produktu 1920×1080 5 s ze
zdjęciem i Ken Burns, napis z czcionką lokalną, skrypt wsadowy, dane wariantów).

## 3. Wiedza: co odróżnia dobry klip od przeciętnego

**Czas i czytelność.** Tekst musi zostać na ekranie co najmniej tyle, ile trwa jego dwukrotne
przeczytanie: ok. 0,3 s na słowo + 1 s, nie mniej niż 1,5 s po zakończeniu animacji wejścia.
Wejścia elementów 0,4–0,8 s (12–24 klatki przy 30 fps); wyjście krótsze niż wejście. Elementy
pojawiają się kolejno z przesunięciem 4–8 klatek (stagger), a nie wszystkie naraz.

**Ruch.** `spring({ damping: 200 })` – płynne wejście bez odbicia (paski, tła); `damping 10–20`,
`stiffness 100–150` – lekkie sprężyste wejście tekstu/kart; ruch liniowy (`interpolate` bez easing)
tylko dla stałych przesunięć w tle (Ken Burns 1,00→1,08 na całą długość). Każdy `interpolate` z
zakresem krótszym niż kompozycja potrzebuje `extrapolateLeft/Right: "clamp"`, inaczej wartości
„uciekają” poza zakres.

**Kadr i format.** Marginesy bezpieczne: 5 % szerokości dla grafiki, 10 % dla tekstu (TV/odtwarzacze
przycinają brzegi, interfejs platform zasłania dół). Pionowe 1080×1920 to osobna kompozycja z innym
układem, nie przeskalowana pozioma. Tekst minimum ~40 px przy 1080p (na telefonie mniej jest nieczytelne).

**Determinizm.** Wszystko liczone z `frame`: żadnego `Math.random()` bez ziarna (`random('ziarno')` z
`remotion`), żadnego `Date.now()`, animacji CSS ani `setTimeout`. Zasoby (obrazy, czcionki) ładowane
przez `staticFile()`/`<Img>`; asynchroniczne ładowanie zawsze z `delayRender()`/`continueRender()` –
inaczej klatki powstają przed załadowaniem i migają.

## 4. Przepisy (sprawdzone 02.10.2026)

### 4.1 Lista kompozycji, klatka kontrolna, render
```bash
remotion compositions src/index.jsx           # Karta 30 1920x1080 150 (5.00 sec)
remotion still src/index.jsx Karta k75.png --frame=75 --log=error
remotion render src/index.jsx Karta wynik.mp4 --concurrency=4 --color-space=bt709 --log=error
```
`still` na 3–4 klatkach (początek, koniec wejść, środek, przed wyjściem) przed pełnym renderem –
tańsze niż poprawianie po renderze.

### 4.2 Współbieżność na serwerze współdzielonym (karta 1920×1080, 150 klatek)

| `--concurrency` | Czas | CPU |
|---|---|---|
| 1 | 11,3 s | 7,9 s |
| 2 | 6,3 s | 7,9 s |
| 4 | 4,4 s | 8,5 s |
| 8 | 3,9 s | 9,6 s |

Powyżej 4 zysk jest znikomy, a rośnie obciążenie – używaj `--concurrency=4` i `nice -n 19`
(≈ 34 klatki/s dla tej sceny). Ciężkie sceny (WebGL/three, wideo w kompozycji) – 2.

### 4.3 Przestrzeń barw – sprawdź, zanim oddasz
Domyślny render daje **`yuvj420p`, pełny zakres, macierz `bt470bg` (BT.601)** – zapis w stylu JPEG.
`--color-space=bt709` daje standard HD: **`yuv420p`, zakres TV, `bt709`** (sprawdzone `ffprobe
-show_entries stream=pix_fmt,color_range,color_space`). Do publikacji na platformach wideo, telewizji i
dalszego montażu używaj `bt709` – odtwarzacze, które ignorują pełny zakres, pokażą wariant domyślny ze
zmienionym kontrastem. Różnica wobec zrzutu z przeglądarki (`still`) po dekodowaniu ffmpeg: RMSE 0,9 %
(domyślny) i 1,4 % (bt709) – obie niewidoczne gołym okiem; decyduje zgodność z odbiorcą.
Jakość: `--crf` (h264: 18 – archiwum/montaż, 23 – publikacja), `--x264-preset`, `--image-format=png`
przy gradientach (mniej pasów niż pośrednie JPEG).

### 4.4 Warianty z danych (wsad)
```bash
remotion render src/index.jsx Karta wynik.mp4 --props='{"nazwa":"Sofa Łódź","cena":"3 450 zł","akcent":"#0e7490"}'
node references/przyklad/wsad.mjs src/index.jsx Karta warianty.json wyniki 4   # jeden bundle, renderMedia w pętli
```
Pomiar dla 4 wariantów po 5 s: skrypt z jednym `bundle()` – 18,2 s (bundle 3,1 s + 4 × 3,7 s); pętla
CLI – 19,1 s (CLI korzysta z cache webpacka). Przy kilku wariantach wybierz prostszą pętlę CLI; skrypt
z API ma sens przy setkach wariantów, obsłudze błędów per wariant i nazwach plików z danych. Polskie
znaki w props działają bez dodatkowych ustawień. Długie nazwy – mierz tekst (`@remotion/layout-utils`
`fitText`/`measureText`) zamiast liczyć na to, że się zmieści.

### 4.5 Czcionki bez sieci – Google Fonts psuje cały projekt
`loadFont()` z `@remotion/google-fonts` pobiera pliki z `fonts.gstatic.com`. Sprawdzone w izolacji
sieciowej (`unshare -n`): `ERR_INTERNET_DISCONNECTED`, `NetworkError` – i **nie renderuje się żadna
kompozycja projektu**, także ta bez tej czcionki, bo `loadFont()` wykonuje się przy imporcie modułu.
Rozwiązanie (sprawdzone offline, polskie znaki poprawne) – plik czcionki w `public/`:
```jsx
import { continueRender, delayRender, staticFile } from "remotion";
const uchwyt = delayRender("czcionka");
const font = new FontFace("Marka", `url('${staticFile("marka.ttf")}') format('truetype')`);
font.load().then(() => { document.fonts.add(font); continueRender(uchwyt); });
// potem style={{ fontFamily: "Marka" }}
```
Czcionki z licencją do użycia: `/danaco-nexus/danaco-programs/zasoby/kroje/` (np. Playfair Display) oraz
systemowe (`fc-list`; Inter jest w systemie – `fontFamily: "Inter"` działa bez plików). Online,
gdy zostajesz przy Google Fonts: ładuj tylko potrzebne grubości i podzbiory
(`loadFont("normal", { weights: ["400","700"], subsets: ["latin-ext"] })`) – bez tego Lora wykonała
56 zapytań.

### 4.6 Inne wyjścia
```bash
remotion render src/index.jsx Karta klatki --sequence            # katalog PNG (bez rozszerzenia w nazwie!)
remotion render src/index.jsx Karta wynik.webm --codec=vp9
remotion render src/index.jsx Karta wynik.mov --codec=prores --prores-profile=4444 \
  --image-format=png --pixel-format=yuva444p10le                                     # z alfą do montażu
remotion render src/index.jsx Karta wynik.gif --codec=gif --every-nth-frame=2
```
`--sequence` z `klatki.png` kończy się błędem „output directory … cannot have an extension”.
Sam `--prores-profile=4444` **nie daje alfy** (sprawdzone: `yuv422p12le`); alfa wymaga
`--image-format=png --pixel-format=yuva444p10le` (wynik `yuva444p12le`) i przezroczystego tła kompozycji.
GIF z `--every-nth-frame=2` – 30 klatek → 15.

## 5. Kontrola wyniku

1. `ffprobe -v error -show_entries stream=codec_name,pix_fmt,color_range,color_space,width,height,nb_frames,r_frame_rate -show_entries format=duration -of compact wynik.mp4`
   – `nb_frames` = `durationInFrames`, wymiary, `yuv420p`/`bt709` dla publikacji.
2. Arkusz ruchu: `ffmpeg -i wynik.mp4 -vf "fps=2,scale=480:-1,tile=5x2" -frames:v 1 arkusz.png` –
   kolejność wejść, puste klatki, element wychodzący za kadr.
3. Klatki kontrolne w pełnej rozdzielczości (`still`) – polskie znaki, ucięty tekst, czcionka
   zastępcza (inny krój niż zamówiony = czcionka się nie załadowała).
4. Wariant najdłuższy z danych – czy najdłuższa nazwa mieści się w kadrze.
5. Ostrzeżenia w logu (`--log=verbose` przy problemach): `delayRender` przekroczone, błędy sieci.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zapis w `/danaco-nexus/danaco-programs/wideo/remotion/szablon` | dowiązanie `node_modules` | kopia (sekcja 2) |
| `ERR_INTERNET_DISCONNECTED`, nic się nie renderuje | Google Fonts / zasoby z URL offline | 4.5, zasoby w `public/` |
| tekst w czcionce zastępczej | czcionka nie załadowana przed zrzutem | `delayRender`/`continueRender` |
| migające obrazy | ładowanie bez `<Img>`/`delayRender` | `<Img src={staticFile(...)}>` |
| wartości animacji poza zakresem | brak `clamp` | `extrapolateRight: "clamp"` |
| różny kontrast w odtwarzaczach | `yuvj420p` / BT.601 | `--color-space=bt709` |
| render zajmuje serwer | domyślna współbieżność | `--concurrency=4`, `nice -n 19` |

## 7. Łączenie z innymi programami

Lektor (`piper`, `python-lektor-*`) → `<Audio src={staticFile("glos.wav")}>` w kompozycji albo
dołożenie `ffmpeg -i wynik.mp4 -i glos.wav -c:v copy -c:a aac`; napisy słowo po słowie –
`whisperx` → `@remotion/captions`; Lottie – `@remotion/lottie` z plikiem z `lottie-narzedzia`;
sekwencja PNG → `gifski`/`ffmpeg`. Zdjęcia do kart: `/danaco-nexus/danaco-programs/zasoby/zdjecia/` (sprawdź licencję).
Więcej wzorców animacji (`<Series>`, `<TransitionSeries>`, wsad z CSV): `references/wzorce-animacji-i-danych.md`.

## 8. Licencja

Remotion ma własną licencję firmową: bezpłatnie dla osób prywatnych i małych firm, płatna licencja
firmowa powyżej progu wielkości zespołu – sprawdź aktualne warunki na remotion.dev przed użyciem w
projekcie komercyjnym klienta. Czcionki i zdjęcia w kompozycji – osobne licencje.
