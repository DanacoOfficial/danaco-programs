---
skill: gimp
danaco-id: danaco-id-0564
program: gimp
plik: references/profile-performance-integration.md
temat: "Profil, pamięć, wydajność i współpraca GIMP z innymi programami"
---

# Profil, pamięć, wydajność i współpraca GIMP z innymi programami

## Kiedy czytać ten plik

Czytaj go, gdy GIMP działa na współdzielonym serwerze i trzeba ograniczyć wątki, gdy chcesz izolować profil użytkownika,
gdy planujesz seryjną obróbkę (ile kosztuje start procesu) albo wybierasz, kiedy zamiast GIMP-a użyć `magick`, `vips`
lub `gmic`.

## Profil i pliki tymczasowe

- Profil: domyślnie `~/.config/GIMP/3.2` — katalog istnieje i pozostaje zapisywalny mimo zamkniętego
  `~`; przy każdym uruchomieniu GIMP przepisuje tam `gimprc`, `pluginrc`, `colorrc`, `unitrc` i inne.
  Do prób i izolacji: `GIMP3_DIRECTORY="$TMPDIR/gimp-profil" gimp-console …` — świeży profil (436 KB)
  powstał przy pierwszym starcie (5,6 s zamiast 2,4 s — rejestracja wtyczek), kolejne starty już
  normalnie; domyślny profil nie został dotknięty.
- `gimp-console --dump-gimprc` pokazuje: `temp-path "${gimp_temp_dir}"`, `swap-path "${gimp_cache_dir}"`,
  `tile-cache-size 65746014k` (połowa RAM), `num-processors 32`. Przy obrazach z testów (do 6000×4000)
  GIMP nie założył katalogu w `$XDG_CACHE_HOME` (`/danaco-nexus/danaco-cache/accounts/$USER/xdg`) — swap nie był
  potrzebny.
- Własne skrypty `.scm` trzymaj w projekcie albo w `$TMPDIR` i ładuj pełną ścieżką przez `(load "…")`
  (plik pdb-and-diagnostics.md); nie kopiuj ich do `~/.config/GIMP/3.2/scripts`.
- Wyniki prób w `$TMPDIR` (`/danaco-nexus/danaco-cache/accounts/$USER/tmp`), nigdy w `~` ani w `/usr`.

## Izolowany profil do prób

```bash
GIMP3_DIRECTORY="$TMPDIR/gimp-profil" gimp-console -i -d -f --batch-interpreter=plug-in-script-fu-eval -b '(gimp-message "ok")' --quit
du -sh "$TMPDIR/gimp-profil"
```

Wynik: profil 436 KB (`gimprc`, `pluginrc`, `scripts`, `plug-ins`, `tmp`…), pierwszy start 5,6 s,
drugi 2,4 s. Przydatne, gdy skrypt zmienia ustawienia (`gimprc`), gdy testujesz własne wtyczki albo
gdy konto nie ma jeszcze `~/.config/GIMP`.

## Ograniczenie wątków przez gimprc

```bash
echo '(num-processors 4)' > "$TMPDIR/gimp/gimprc-4"
gimp-console -i -d -f -g "$TMPDIR/gimp/gimprc-4" --batch-interpreter=plug-in-script-fu-eval -b '…' --quit
```

Wynik na obrazie 6000×4000 z `gegl:gaussian-blur` σ = 20 i eksportem PNG: domyślnie (32 wątki) 5,45 s,
208% CPU, 784 MB; z `num-processors 4` — 10,7 s, 128% CPU, 779 MB. Pamięć zależy od obrazu, nie od
wątków. `-g` podmienia cały gimprc użytkownika — dopisz do pliku inne potrzebne ustawienia.

## Wydajność

| Pomiar (29.09.2026, load average 26–30) | Wynik |
|---|---|
| start `gimp -i -d -f` / `gimp-console -i -d -f` | 2,2 s / 2,2 s, ok. 420 MB RAM |
| start `gimp-console -i -d` (z czcionkami) / `-i` (z danymi) | 2,2–2,3 s, 461 MB / 2,6–2,7 s, 484 MB |
| pierwszy start ze świeżym profilem | 5,6 s |
| 6 plików 1200×800 → JPEG: jeden proces / proces na plik | 5,2 s / 17,3 s |
| 6000×4000, gauss σ 20 + PNG: 32 wątki / 4 wątki | 5,45 s / 10,7 s, ok. 780 MB |

- Koszt startu dominuje przy małych obrazach — grupuj pliki w jednym uruchomieniu.
- `-d -f` skracają start i pamięć, ale `-f` wyłącza tekst, a `-d` pędzle i gradienty.
- GIMP domyślnie bierze 32 wątki i do połowy RAM na pamięć kafelków; na współdzielonym serwerze
  ogranicz `num-processors` i uruchamiaj przez `nice -n 19 timeout …`.
- Eksport PNG dużych obrazów jest jednowątkowy — przy ogromnych plikach to on bywa wąskim gardłem.

## Integracja z innymi programami

- **`magick`**: przygotowanie wejścia (np. obraz testowy `magick -size 640x400 gradient:…`), kontrola
  wyniku (`identify`, `compare -metric AE`, jakość `%Q`, alfa piksela `%[fx:p{x,y}.a]`), proste operacje
  przed i po GIMP-ie.
- **`vips`**: miniatury i skalowanie dużych serii po retuszu w GIMP-ie.
- **`oxipng`/`pngquant`**: kompresja PNG z GIMP-a (GIMP zapisuje PNG bez agresywnej optymalizacji).
- **`python-druk`** (psd-tools): gdy wejściem jest PSD — rozbicie warstw w Pythonie, kompozycja w GIMP-ie.
- **`krita`**: pliki `.kra` konwertuj Kritą (`xvfb-run -a`), dalszą obróbkę rób w GIMP-ie lub magick.
- **`inkscape`**: grafika wektorowa → PNG, potem warstwy i efekty rastrowe w GIMP-ie.
- **`gmic`**: filtry, których GEGL nie ma; wynik wczytuje GIMP jako warstwę.
- `danaco-quality-check` nie dotyczy (GIMP nie jest narzędziem do kodu). Skrypty `.scm` trzymaj w repozytorium
  projektu i testuj przepisem „Czy procedura istnieje w tej wersji” (`defined?`) po aktualizacji GIMP-a.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gimp` · danaco-id-0564 · plik `references/profile-performance-integration.md`