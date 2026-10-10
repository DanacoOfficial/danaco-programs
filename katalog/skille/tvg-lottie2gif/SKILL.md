---
name: tvg-lottie2gif
description: "Renderuje animację Lottie (plik JSON z After Effects i Bodymovin) do animowanego GIF silnikiem ThorVG 1.1.2 (tvg-lottie2gif), bez przeglądarki: rozdzielczość, liczba klatek na sekundę, kolor tła, wsadowo cały katalog. Używaj zawsze, gdy trzeba pokazać animację Lottie klientowi w wiadomości, mailu albo dokumencie, zrobić podgląd animacji znaku lub ikony, sprawdzić, czy plik Lottie w ogóle się odtwarza — także gdy użytkownik nie wymienia ThorVG. Animacja na stronę: odtwarzacz lottie-web albo wideo WebM; archiwum .lottie trzeba najpierw rozpakować."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0621
  program: tvg-lottie2gif
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "ThorVG 1.1.2"
---

# tvg-lottie2gif — Lottie do GIF bez przeglądarki

Lottie to animacja wektorowa w JSON; do obejrzenia zwykle potrzebna jest przeglądarka z odtwarzaczem.
`tvg-lottie2gif` renderuje ją silnikiem ThorVG wprost do GIF — taki plik otworzy każdy klient poczty,
komunikator i edytor dokumentów. To narzędzie podglądu, nie produkcji: GIF ma 256 kolorów i jest duży.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tvg-lottie2gif` (ThorVG 1.1.2) |
| składnia | `tvg-lottie2gif PLIK.json\|KATALOG [-r SZERxWYS] [-f FPS] [-b rrggbb]` |
| wynik | GIF **obok** pliku JSON pod tą samą nazwą; brak opcji `-o` |
| czas | animacja 3,2 s (80 klatek przy 25 kl./s) w 256×256 i 12 kl./s: 0,3 s, 39 klatek, 145 KB |
| błędy | nieprawidłowy plik: `Error: "…" is invalid.` **z kodem 0** |

## Przepisy

### 1. Podgląd animacji do wiadomości

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/motion/lottie/lottie-web-demo/data-2.json animacja.json
tvg-lottie2gif animacja.json -r 256x256 -f 12
echo "klatek: $(magick identify animacja.gif | wc -l)"
magick identify -format '%wx%h\n' 'animacja.gif[0]'
# oczekiwane: Generated Gif file
# oczekiwane: klatek: 39
# oczekiwane: 256x256
```

Liczba klatek = czas animacji × `-f`. Do podglądu wystarcza 256–400 px i 10–15 kl./s; wyższe wartości
mnożą rozmiar pliku (512×512 przy 24 kl./s to ok. 0,6 MB).

### 2. Wsad: cały katalog animacji

```bash przepis
mkdir -p ikony
cp /danaco-nexus/danaco-programs/zasoby/motion/lottie/lottie-web-demo/data-2.json ikony/a.json
cp ikony/a.json ikony/b.json
tvg-lottie2gif ikony -r 128x128 -f 10 > /dev/null
ls ikony/*.gif | wc -l
# oczekiwane: 2
```

### 3. Błędny plik nie zmienia kodu wyjścia

```bash przepis
printf 'PK' > zly.lottie
tvg-lottie2gif zly.lottie 2>&1; echo "kod=$?"
test -e zly.gif || echo "gif nie powstał"
# oczekiwane: is invalid
# oczekiwane: kod=0
# oczekiwane: gif nie powstał
```

W skryptach sprawdzaj istnienie pliku GIF, nie kod wyjścia. Archiwum `.lottie` (ZIP) rozpakuj
(`unzip plik.lottie -d lottie/`) i renderuj `lottie/animations/*.json`.

## Kiedy co innego

| Zadanie | Program |
|---|---|
| animacja Lottie na stronie z pętlą i sterowaniem | odtwarzacz `lottie-web` w stronie |
| animacja jako wideo (mniejsze i płynniejsze niż GIF) | GIF z tego programu → `ffmpeg9 -i a.gif -c:v libvpx-vp9 a.webm` |
| lżejszy GIF wysokiej jakości | `gifski` z klatek PNG, `gifsicle -O3` na gotowym GIF |
| statyczny znak SVG do PNG | `tvg-svg2png`, `resvg` |

## Pułapki

- GIF zapisuje się obok JSON — źródło tylko do odczytu najpierw skopiuj do katalogu roboczego.
- Paleta 256 kolorów: gradienty pasują się; GIF wystarcza do podglądu, ale finalną jakość oceniaj w odtwarzaczu Lottie.
- Animacje z osadzonymi obrazami rastrowymi, wyrażeniami After Effects i efektami spoza specyfikacji
  Lottie mogą się różnić od odtwarzacza w przeglądarce.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tvg-lottie2gif` · danaco-id-0621 · plik `SKILL.md`
