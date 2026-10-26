---
skill: blender-launcher
danaco-id: danaco-id-0007
program: blender-launcher
plik: references/render-na-serwerze.md
temat: "Ciężki render na serwerze współdzielonym: limity, szacunek czasu, składanie wideo z klatek"
---

# Render na serwerze współdzielonym

**Kiedy czytać ten plik.** Przed każdym renderem dłuższym niż kilkanaście sekund: jak nie zająć
całego serwera, jak oszacować czas finału i jak złożyć klatki w wideo. Zasady dotyczą
`blender-launcher` i `blender` jednakowo.

## Dlaczego limity

Cycles bez opcji `-t` używa wszystkich wątków serwera (32). Jeden render bez limitu blokuje
pozostałe zadania, a czasy rosną nawet 3–4 razy, gdy serwer jest obciążony. Dlatego na
serwerze danaco-nexus każdy ciężki render ma:

- limit wątków `-t 8`,
- niski priorytet procesora i dysku (`nice -n 19`, `ionice -c3`),
- górną granicę czasu (`timeout`),
- katalogi robocze Blendera poza zamkniętym katalogiem domowym,
- `--python-exit-code 1`, żeby błąd skryptu był widoczny w kodzie wyjścia.

Wszystko to robi `$SKILL_DIR/scripts/ograniczony-start.sh`. Zmienne sterujące: `LIMIT`
(sekundy, domyślnie 1800) i `WATKI` (domyślnie 8). Jeden ciężki render naraz.

```bash
LIMIT=3600 WATKI=8 bash "$SKILL_DIR/scripts/ograniczony-start.sh" scena.blend -E CYCLES -o "$TMPDIR/r/k_####" -F PNG -a -- --cycles-device CPU
```

## Plan pracy

1. **Podgląd:** połowa rozdzielczości i 16–32 próbki; trwa sekundy. Służy do akceptacji kadru,
   światła i materiałów.
2. **Szacunek:** dwa małe pomiary w jednej czwartej rozdzielczości, z P i 2P próbkami.
3. **Finał:** docelowa rozdzielczość, `LIMIT` ustawiony z zapasem, uruchomienie w tle przy
   długich seriach.
4. **Kontrola:** plik wynikowy, obraz w pełnym rozmiarze i w detalu, liczba klatek.

## Szacunek czasu finału Cycles

Model: czas ≈ narzut (start, budowa BVH, ładowanie tekstur) + k · piksele · próbki. Dwa pomiary
rozdzielają narzut od kosztu próbkowania: z różnicy czasów przy P i 2P próbkach wyznacza się
k, a z reszty narzut. Szacunek liczy się dla docelowych pikseli i próbek.

Zasady:

- do szacunku dolicz 25%: odszumianie i pamięć rosną z liczbą pikseli szybciej, niż pokazuje
  mały test (zmierzone: szacunek 79 s, rzeczywisty finał 95 s, czyli o 17% więcej),
- przy animacji narzut sceny płaci się raz na uruchomienie, a nie na każdą klatkę,
- szkło z płynem albo wnętrze z wieloma światłami renderuje się 2–3 razy dłużej niż scena
  papierowa,
- czas zapisuj przy każdym pełnym renderze, razem z obciążeniem serwera.

Orientacyjne czasy mockupów w Cycles na CPU (1600×1067, 160 próbek, 32 wątki): scena papierowa
na wolnym serwerze 40–50 s, na serwerze współdzielonym 100–200 s.

## Pamięć

Finał 1600×1600 przy 128 próbkach zajął około 2,7 GB RAM. Przed większym kadrem albo wieloma
teksturami zaplanuj pamięć i nie uruchamiaj kilku renderów równolegle.

## Ustawienia Cycles sprawdzone w pracy produktowej

| Ustawienie | Wartość |
|---|---|
| `device` | `"CPU"` |
| `samples` | 128 (finał packshotu), 160 (mockup), 16–32 (podgląd) |
| `use_adaptive_sampling` | `True`, `adaptive_threshold` 0,01–0,012 |
| `use_denoising` | `True`, `denoiser = "OPENIMAGEDENOISE"` |
| `max_bounces` | 10–12 |
| `glossy_bounces` | 6–8 |
| `transmission_bounces` | 10–12 (szkło: 12) |
| `caustics_reflective`, `caustics_refractive` | `False` |
| `use_persistent_data` | `True` przy kilku ujęciach tej samej sceny |

## Składanie wideo z klatek

Po renderze sekwencji (`-a` albo `bpy.ops.render.render(animation=True)`) powstają pliki
`k_0001.png` i kolejne. Wideo składa program `ffmpeg`:

```bash
ffmpeg -framerate 24 -i k_%04d.png -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart wyj.mp4
ffmpeg -framerate 24 -i k_%04d.png -c:v libvpx-vp9 -crf 34 -b:v 0 wyj.webm
```

- H.264: `-crf 18` do `20` to jakość wysoka; `yuv420p` zapewnia odtwarzanie w przeglądarkach,
  `+faststart` przesuwa metadane na początek pliku.
- VP9 (WebM): `-crf 32` do `34` przy `-b:v 0`.
- Wideo z alfą (`film_transparent`): `-pix_fmt yuva420p` w VP9 albo ProRes 4444.
- Po złożeniu sprawdź `ffprobe`: kodek, `yuv420p`, liczbę klatek i czas trwania.

Dobór długości przy 24 klatkach na sekundę: 48 klatek to 2 s (dynamicznie), 72 klatki to 3 s
(spokojnie), 120 klatek to 5 s (luksus, biżuteria). Pętla obrotu 360° wymaga, by ostatnia
renderowana klatka nie powtarzała pierwszej: klucz 360° stawia się w klatce N+1, a interpolację
ustawia na `LINEAR`.

## Porządek po pracy

- Scenę `.blend` zachowaj w katalogu projektu, bo pozwala powtórzyć render po poprawce.
- Próby i klatki z `$TMPDIR` usuń poleceniem `rm` (trafiają do kosza serwera).
- Nie zostawiaj w projekcie plików roboczych skryptów jednorazowych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-launcher` · danaco-id-0007 · plik `references/render-na-serwerze.md`
