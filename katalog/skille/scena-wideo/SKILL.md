---
name: scena-wideo
description: "Renderuje scenę three.js z poświatą (bloom), winietą i aberracją w Chrome bez okna wprost do MP4 H.264 przez WebCodecs, bez GPU i bez klatek PNG. Paczka ma gotowe sceny z pętlą bez szwu (węzeł torusowy, pole cząstek, falująca siatka), parametry w wierszu poleceń (rozmiar, czas, kolory) i kontrolę zapętlenia. Zmierzone: 640×360 3 s w 5 s, 1920×1080 4 s w 31 s, 3840×2160 1 s w 18 s. Używaj przy: animowane tło marki, pętla do strony, intro, abstrakcyjna scena z kodu, tło pod napisy. Animacja tekstu i grafiki 2D to hyperframes, ruch ze zdjęcia depthflow, model 3D blender."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1168
  program: scena-wideo
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "postprocessing 6.39.5, mediabunny 1.60.0"
---

# scena-wideo — scena three.js do MP4

`scena-wideo` otwiera stronę HTML w Chrome bez okna (WebGL przez Mesa llvmpipe), uruchamia z niej funkcję
`window.uruchom(parametry)` i zapisuje zwrócone pliki. Strona sama rysuje klatki na płótnie i koduje je do MP4
koderem WebCodecs (biblioteka mediabunny), więc wynik powstaje w jednym przebiegu, bez zapisu klatek na dysk.
Czas klatki wynika z numeru klatki, nie z zegara, więc wynik jest powtarzalny i niezależny od szybkości CPU.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `scena-wideo STRONA.html [-o KATALOG] [-p JSON] [--limit S] [--gl gl-egl\|swiftshader\|vulkan]` |
| silnik | Node + Playwright + `chrome`; three.js, postprocessing 6.39.5, mediabunny 1.60.0 pod adresem `/node_modules/` serwera strony |
| serwer strony | korzeniem jest katalog pliku HTML; zasoby (moduły, tekstury, modele) podawaj ścieżką względną |
| wynik | `scena.mp4` (H.264, WebM przy braku kodera) i `kadr.png` (klatka 0) w katalogu `-o`; nazwy stałe, kolejny render nadpisuje |
| wyjście programu | wiersz JSON: `kodek`, `klatki`, `szerokosc`, `wysokosc`, `ms` |
| czasy (4 rdzenie, `nice`) | 640×360 3 s: 5 s; 1920×1080 4 s falująca siatka: 31 s; 3840×2160 1 s: 18 s |

## Koncepcja przed wykonaniem

Tło w ruchu niesie nastrój marki; liczy się pomysł na ruch, nie liczba efektów.

1. **Jaki ruch?** Wybierz jeden: obrót czegoś jednego (węzeł, logo), krążenie rzeszy drobnych elementów, fala
   przesuwająca się przez płaszczyznę. Ruch ma mieć sens: spokój (powolna fala), energia (szybkie krążenie),
   precyzja (jeden obracający się kształt).
2. **Trzy kierunki różniące się ideą**, nie kolorami: kształt (jedno ciało), rój (wiele drobnych), pole (płaszczyzna).
   Gotowe sceny `torus`, `czastki` i `fale` to właśnie te trzy; zacznij od jednej i zmień bryłę, a nie tylko barwę.
3. **Gdzie będzie tekst?** Zostaw pole pod hasło (środek `fale`, lewa połowa kadru) i tekst dołóż `ffmpeg` po renderze.
4. **Test koncepcji:** 640×360, 2–3 s (kilka sekund pracy), obejrzyj `kadr.png` i siatkę klatek; dopiero potem rozmiar docelowy.

Banały do ominięcia: obracający się neonowy torus z fioletową poświatą (to jest szablon i wszyscy go znają),
poświata na wszystkim, tło o tej samej jasności co tekst, ruch bez zapętlenia w tle odtwarzanym w kółko.

## Szybki start

```bash
bash $SKILL_DIR/scripts/scena.sh czastki wynik '{"sekundy":8,"fps":30,"szerokosc":1920,"wysokosc":1080,"kolor":"#ff7a1a","kolor2":"#ffd23f"}'
bash $SKILL_DIR/scripts/siatka-klatek.sh wynik/scena.mp4 siatka.png 6
```

`scena.sh` kopiuje scenę i `nagranie.js` do katalogu tymczasowego, uruchamia `scena-wideo` z `nice` i `timeout`,
wypisuje parametry filmu i sprawdza zapętlenie (`petla-ok` albo `petla-ze-skokiem`). Własną scenę podaj jako ścieżkę
do `.html`; przy niej leży `nagranie.js` skopiowany z `assets/`.

## Parametry gotowych scen (`-p`)

| Parametr | Domyślnie | Scena |
|---|---|---|
| `sekundy`, `fps` | 6, 30 | wszystkie |
| `szerokosc`, `wysokosc` | 1280, 720 | wszystkie |
| `tlo`, `poswiata` | `#0b0a1f`, 1.6 | wszystkie (poświata 1–2,5; przy jasnym tle mniej) |
| `kolor` | fiolet / turkus | wszystkie |
| `obroty` | 1 | `torus` (całkowita liczba obrotów w filmie) |
| `kolor2`, `ilosc`, `wielkosc` | turkus, 2500, 0.05 | `czastki` |
| `gestosc`, `amplituda`, `fale` | 140, 0.5, 3 | `fale` |

Pętla bez szwu wymaga, by każda zmienna w czasie wykonała całkowitą liczbę okresów w `sekundy`; gotowe sceny tak robią
(`references/wlasna-scena.md` opisuje, jak to zapewnić we własnej).

## Pułapki

- Szablon serwera (`biblioteki-scen/program/szablon/scena.html`) obraca bryłę bez powrotu do pozycji startowej:
  film się nie zapętli, a rozmiar jest zaszyty w `<canvas>`. Sceny paczki mają rozmiar w parametrach i pętlę.
- Strona musi ustawić `window.gotowe = true` i zdefiniować `async window.uruchom(parametry)`; bez tego program czeka
  do `--limit` (domyślnie 600 s) i kończy się błędem.
- Uruchamiaj z `env -u DISPLAY`: przy ustawionym ekranie Chrome próbuje GPU przez X i nie tworzy kontekstu WebGL.
- Dźwięku nie ma; podkład dołóż `ffmpeg -shortest`. Napis i logo też `ffmpeg` (`drawtext`, `overlay`), nie w scenie.
- Strona widzi tylko pliki z katalogu swojego HTML i `/node_modules/`; ścieżki bezwzględne dysku nie działają.
- Jasne tło z poświatą „wybiela” obraz; zmniejsz `poswiata` albo zaciemnij tło.
- Na współdzielonym serwerze ogranicz wątki: `LP_NUM_THREADS=4` (domyślne w `scena.sh`), `nice`.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| animacja tekstu, wykresy, grafika z HTML i GSAP | `hyperframes` |
| kompozycja z komponentów React | `remotion` |
| ruch kamery ze zdjęcia | `depthflow` |
| model 3D z materiałami, render fotorealistyczny | `blender` |
| napisy, dźwięk, montaż wyniku | `ffmpeg` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/wlasna-scena.md` | pisanie własnej sceny: kontrakt strony, `nagranie.js`, modele i tekstury, pętla, powtarzalność |
| `references/koncepcje-i-jakosc.md` | kierunki ruchu różniące się ideą, kolor i poświata, kryteria oceny, rozmiary i czasy |
| `references/diagnoza.md` | objaw → przyczyna → naprawa, lista kontrolna, łączenie z innymi programami |
| `assets/nagranie.js` | wspólny moduł scen: `przygotuj` (scena, kamera, poświata) i `nagraj` (kodowanie do MP4) |
| `assets/scena-torus.html` | jeden obracający się kształt z poświatą |
| `assets/scena-czastki.html` | rój cząstek krążących wokół osi |
| `assets/scena-fale.html` | falująca siatka punktów |
| `scripts/scena.sh` | render gotowej lub własnej sceny z kontrolą wyniku i pętli |
| `scripts/kontrola-petli.sh` | sprawdzenie zapętlenia dowolnego filmu |
| `scripts/siatka-klatek.sh` | siatka klatek do oglądania wyniku |

## Przepisy

### Pomoc programu i komplet bibliotek

```bash przepis
# opcja-spoza-pomocy: --help — program wypisuje użycie zamiast listy opcji
scena-wideo --help | head -1
for m in three/build/three.module.js postprocessing/build/index.js mediabunny/dist/bundles/mediabunny.mjs; do
  test -s /danaco-nexus/danaco-programs/web/biblioteki-scen/program/node_modules/$m && echo "ok $(basename $m)"
done
# oczekiwane: scena-wideo strona.html
# oczekiwane: ok three.module.js
# oczekiwane: ok mediabunny.mjs
```

### Scena z parametrami: rozmiar, czas, kolor

```bash przepis
bash $SKILL_DIR/scripts/scena.sh torus wynik '{"sekundy":2,"fps":24,"szerokosc":640,"wysokosc":360,"kolor":"#ff7a1a"}'
test -s wynik/kadr.png && echo kadr-gotowy
# oczekiwane: h264,640,360,48
# oczekiwane: petla-ok
# oczekiwane: kadr-gotowy
```

### Rój i fala zapętlają się bez szwu

```bash przepis
bash $SKILL_DIR/scripts/scena.sh czastki roj '{"sekundy":2,"fps":20,"szerokosc":480,"wysokosc":270}'
bash $SKILL_DIR/scripts/scena.sh fale fala '{"sekundy":2,"fps":20,"szerokosc":480,"wysokosc":270,"gestosc":80}'
# oczekiwane: h264,480,270,40
# oczekiwane: petla-ok
```

### Szablon serwera nie zapętla się, kontrola to wykrywa

```bash przepis
cp /danaco-nexus/danaco-programs/web/biblioteki-scen/program/szablon/scena.html .
env -u DISPLAY LP_NUM_THREADS=4 scena-wideo scena.html -o szablon -p '{"sekundy":1}' >/dev/null 2>&1
(bash $SKILL_DIR/scripts/kontrola-petli.sh szablon/scena.mp4 || true) | tail -1
# oczekiwane: petla-ze-skokiem
```

### Błędne wywołania są odrzucane

```bash przepis
(bash $SKILL_DIR/scripts/scena.sh nieistniejaca wynik 2>&1 || true) | tail -1
echo '<html><body>pusta</body></html>' > pusta.html
(LIMIT_S=8 bash $SKILL_DIR/scripts/scena.sh pusta.html wynik 2>&1 || true) | tail -1
# oczekiwane: nieznana scena
# oczekiwane: przekroczył limit 8 s
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scena-wideo` · danaco-id-1168 · plik `SKILL.md`
