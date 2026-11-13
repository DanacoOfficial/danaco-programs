---
name: model-viewer-kadr
description: "Robi kadr produktu 3D z pliku GLB lub glTF przez komponent model-viewer w Chrome bez okna: tło przezroczyste albo w kolorze marki, cień kontaktowy, kąt kamery (orbita), mapa oświetlenia, mapowanie tonalne oraz efekty bloom, SSAO i SMAA, wynik to PNG. OBOWIĄZKOWO użyj go, gdy potrzebujesz miniatury produktu 3D do sklepu, kadru modelu do moodboardu lub oferty, serii kątów do galerii produktu albo podglądu modelu przed publikacją na stronie. Nie zastępuje renderu fotorealistycznego z oświetleniem studyjnym i szkłem (to blender, Cycles). Wymaga Chrome."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, zależność chrome; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0023
  program: model-viewer-kadr
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "4.3.1"
---

# model-viewer-kadr

Polecenie `model-viewer-kadr` ładuje model GLB albo glTF do komponentu `<model-viewer>` w przeglądarce Chrome uruchomionej bez okna i zapisuje obraz sceny jako PNG. Daje szybki, wystarczająco dobry kadr produktu: miniaturę do karty w sklepie, obraz do oferty lub moodboardu, podgląd przed publikacją na stronie. Pojedynczy kadr trwa kilka sekund, bo większość czasu zajmuje start Chrome; sam render jest szybki.

Polecenie `model-viewer-kadr` sterujesz opcjami wiersza poleceń: tło (kolor albo przezroczystość), kąt kamery, światło otoczenia, ekspozycja, cień, mapowanie tonalne i efekty obrazu. Jedno wywołanie produkuje jeden obraz. Seria kątów to pętla wywołań (gotowy skrypt `scripts/seria-azymutow.sh`).

## Kiedy użyć model-viewer-kadr, a kiedy innego programu

Użyj polecenia `model-viewer-kadr`, gdy:

- potrzebujesz miniatury produktu 3D do sklepu albo do karty produktu;
- chcesz obrazu modelu z tłem przezroczystym i cieniem, do dalszej kompozycji na stronie lub w materiale reklamowym, bez osobnego wycinania tła;
- robisz serię kątów (galeria produktu) tego samego modelu;
- sprawdzasz wygląd modelu po kompresji lub optymalizacji, zanim trafi na stronę;
- potrzebujesz kadru do moodboardu lub oferty w kolorze marki.

Nie używaj go, gdy:

- potrzebny jest render fotorealistyczny z oświetleniem studyjnym, szkłem i pełnymi materiałami: użyj `blender` (Cycles);
- chcesz tylko szybkiego podglądu z dowolnego kąta bez efektów i bez Chrome: lżejszy jest `f3d`;
- model trzeba najpierw sprawdzić albo zmniejszyć: `gltf-waliduj` sprawdza poprawność, `gltf-transform` i `gltfpack` optymalizują; duże pliki GLB ładują się w kadrze długo;
- potrzebujesz animacji lub wideo obracającego się modelu: to inne programy z działów 3d i wideo.

## Instalacja i ścieżki na serwerze

Polecenie leży w `/danaco-nexus/danaco-programs/bin/model-viewer-kadr` i jest w `PATH` na serwerze danaco-nexus. Wersja w rejestrze to 4.3.1, zależność to `chrome`. Programy Danaco działają wyłącznie na danaco-nexus; z innych serwerów używaj serwera MCP `danaco-programy` i narzędzia `uruchom`. Przed pierwszym użyciem w sesji przeczytaj opis narzędziem `opis` tego serwera, bo bez tego hook blokuje uruchomienie.

Polecenie `model-viewer-kadr` zawsze uruchamiaj jako `env -u DISPLAY model-viewer-kadr …`. Na tym serwerze współdzielony ekran wirtualny bywa zawieszony przez inne zadania; wyczyszczenie zmiennej `DISPLAY` wymusza tryb bezokienny niezależny od jego stanu. Każde wywołanie to osobny proces z własnym startem Chrome (około 3 s), więc przy wielu kadrach licz czas liniowo.

## Składnia

```
model-viewer-kadr model.glb [-o kadr.png] [--szer 1200 --wys 900] [--tlo transparent|#12112a]
  [--orbita "30deg 75deg auto"] [--otoczenie neutral|legacy|plik.hdr] [--ekspozycja 1]
  [--cien 1] [--cien-miekkosc 0.8] [--ton neutral|aces|agx|commerce]
  [--efekty bloom,ssao,smaa,kolor]
```

Opis każdej opcji, zalecane wartości i wpływ na czas renderu zawiera `references/framing-options.md`. Dobór ustawień do rodzaju materiału (karta sklepowa, oferta, moodboard) opisuje `references/product-framing.md`. Modele skompresowane i wydajność wsadu: `references/compressed-models-and-performance.md`.

Najważniejsze zasady:

- `--tlo transparent` zachowuje kanał alfa w PNG; kolor podajesz w postaci `#rrggbb`.
- `--orbita "AZYMUT ELEWACJA auto"` ustawia kamerę; `auto` oznacza dystans dopasowany do wymiarów modelu. Wartość domyślna (`30deg 75deg auto`) jest sensownym kątem 3/4 z lekkiego nadwidoku.
- Podawaj `--szer` i `--wys` jawnie, gdy wymiar wyniku ma znaczenie dla układu strony.
- Efekty (`bloom`, `ssao`, `smaa`) wydłużają render i powiększają plik.

## Przepisy sprawdzalne

Wszystkie przepisy budują model skryptem `$SKILL_DIR/scripts/zbuduj-model.sh` (zapisuje `trojkat.glb`, pomarańczowy dwustronny trójkąt). Skrypty uruchamiaj przez `bash`.

Przepis 1: kadr z tłem w kolorze marki i sprawdzenie wymiarów.

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
env -u DISPLAY model-viewer-kadr trojkat.glb -o kadr1.png --tlo "#12112a" --szer 800 --wys 600
magick identify -format '%wx%h\n' kadr1.png
# oczekiwane: 800x600
```

Przepis 2: tło przezroczyste, cień kontaktowy i pełny zestaw efektów.

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
env -u DISPLAY model-viewer-kadr trojkat.glb -o kadr2.png --tlo transparent --cien 1 --efekty bloom,ssao,smaa --szer 800 --wys 600
test -s kadr2.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Przepis 3: wpływ kąta kamery. Polecenie `magick compare` zwraca kod 1, gdy obrazy się różnią, dlatego jest osłonięte przez `|| true`; liczba różniących się pikseli trafia na stderr.

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
env -u DISPLAY model-viewer-kadr trojkat.glb -o kadr-a.png --tlo "#12112a" --szer 800 --wys 600
env -u DISPLAY model-viewer-kadr trojkat.glb -o kadr-b.png --tlo "#12112a" --orbita "90deg 60deg auto" --szer 800 --wys 600
magick compare -metric AE kadr-a.png kadr-b.png rozni.png 2> ae.txt || true
test "$(cut -d' ' -f1 ae.txt | cut -d. -f1)" -gt 0 && echo kadry-rozne
# oczekiwane: kadry-rozne
```

Przepis 4: porównanie wbudowanych map oświetlenia przy tej samej ekspozycji.

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
env -u DISPLAY model-viewer-kadr trojkat.glb -o neutral.png --tlo "#12112a" --otoczenie neutral --ekspozycja 1.4 --szer 800 --wys 600
env -u DISPLAY model-viewer-kadr trojkat.glb -o legacy.png --tlo "#12112a" --otoczenie legacy --ekspozycja 1.4 --szer 800 --wys 600
test -s neutral.png && test -s legacy.png && echo dwa-kadry
# oczekiwane: dwa-kadry
```

Przepis 5: seria czterech kątów skryptem (krok 90 stopni).

```bash przepis
# limit: 400
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
bash "$SKILL_DIR/scripts/seria-azymutow.sh" trojkat.glb seria 90
ls seria-*.png | wc -l
# oczekiwane: 4
```

Przepis 6: ustawienia katalogowe do karty sklepowej: mapowanie `commerce` i cień.

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
env -u DISPLAY model-viewer-kadr trojkat.glb -o karta.png --ton commerce --cien 1 --tlo transparent --szer 1200 --wys 900
magick identify -format '%wx%h\n' karta.png
# oczekiwane: 1200x900
```

Przepis 7: kontrola modelu po kompresji meshopt i KTX2 (`gltfpack`) wobec oryginału.

```bash przepis
# limit: 300
H=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb
gltfpack -i "$H" -o helmet-web.glb -cc -tc -tl 512 > /dev/null 2>&1
env -u DISPLAY model-viewer-kadr "$H" -o przed.png --szer 512 --wys 512
env -u DISPLAY model-viewer-kadr helmet-web.glb -o po.png --szer 512 --wys 512
magick compare -metric PSNR przed.png po.png null: 2> psnr.txt || true
test "$(cut -d' ' -f1 psnr.txt | cut -d. -f1)" -ge 20 && echo "PSNR co najmniej 20 dB"
# oczekiwane: PSNR co najmniej 20 dB
```

Model 3,8 MB po `gltfpack -cc -tc -tl 512` ma około 0,55 MB, a `<model-viewer>` czyta zarówno
kompresję meshopt, jak i tekstury KTX2 (`KHR_texture_basisu`). Spadek PSNR poniżej 20 dB oznacza
widoczną utratę detalu tekstur — podnieś `-tl` albo `-tq` w `gltfpack`.

## Najczęstsze pułapki

- Pominięcie `env -u DISPLAY` może zawiesić wywołanie, gdy ekran wirtualny serwera jest zajęty przez inne zadanie.
- Duże GLB ładują się długo. Najpierw zmniejsz model poleceniami `gltf-transform` lub `gltfpack`, potem sprawdź go poleceniem `gltf-waliduj`, potem rób kadr.
- Efekty `bloom` i `ssao` wydłużają render; mapa oświetlenia inna niż domyślna też (kadry z `--otoczenie` trwały około 5,6 s wobec 3,2 do 3,9 s bez niej).
- `magick compare` zwraca kod 1 przy różnicy obrazów; w skryptach z `set -e` osłaniaj go przez `|| true`.
- Mapy `--otoczenie legacy` i własne HDR zmieniają nastrój i kolor; do karty produktu, na której kolor musi być wierny, zostań przy `neutral` i `--ton commerce`.
- Bloom zafałszowuje kolor i dodaje poświatę: używaj go do materiałów wizerunkowych, nie do karty produktu.
- Tekstury KTX2 (`KHR_texture_basisu`) wytwarza `gltfpack -tc`; kadr z nich działa (przepis 7).
- Wyniki zależą od modelu: czasy i rozmiary plików podane w referencjach pochodzą z pomiarów na modelu kaczki i hełmu, więc traktuj je jako rząd wielkości.

## Weryfikacja wyniku

Po każdym kadrze sprawdź: plik istnieje i ma niezerowy rozmiar (`test -s`), wymiary zgadzają się z żądanymi (`magick identify -format '%wx%h\n' kadr.png`), a przy tle przezroczystym kanał alfa jest zachowany (na złożeniu z kolorowym tłem model jest widoczny, a tło widać wokół niego). Gdy parametr ma realnie zmienić obraz (kąt kamery, mapa oświetlenia), porównaj dwa kadry poleceniem `magick compare -metric AE a.png b.png rozni.png`: liczba różniących się pikseli większa od zera potwierdza, że opcja zadziałała. Ocenę wizualną wykonaj, otwierając plik PNG; sam kod wyjścia polecenia `model-viewer-kadr` nie mówi nic o jakości kadru.

## Pliki paczki

- `references/framing-options.md` — sięgnij po niego, gdy musisz dobrać wartość opcji (tło, orbita, otoczenie, ekspozycja, cień, ton, efekty) i znać jej wpływ na wygląd i czas.
- `references/product-framing.md` — sięgnij po niego, gdy projektujesz wygląd kadru: karta sklepu, oferta, moodboard, seria do galerii, dalsza kompozycja.
- `references/compressed-models-and-performance.md` — sięgnij po niego, gdy model ma kompresję Draco, Meshopt, WebP lub AVIF, gdy kadrujesz wiele modeli albo diagnozujesz niepowodzenie ładowania.
- `scripts/zbuduj-model.sh` — buduje model testowy `trojkat.glb`; używany przez przepisy do wytworzenia danych wejściowych.
- `scripts/seria-azymutow.sh` — robi serię kadrów z obracaną kamerą (galeria produktu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `model-viewer-kadr` · danaco-id-0023 · plik `SKILL.md`
