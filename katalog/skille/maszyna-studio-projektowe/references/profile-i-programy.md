---
skill: maszyna-studio-projektowe
danaco-id: danaco-id-1305
program: maszyna-studio-projektowe
plik: references/profile-i-programy.md
temat: "Profile i programy"
---

# Profile i programy

Kiedy czytać ten plik: wybierasz profil piaskownicy, szukasz programu do zadania albo nie wiesz, po co sięgnąć najpierw. Lista programów nie jest
zamknięta: w każdej sesji dostępny jest cały katalog `/danaco-nexus/danaco-programs` (tylko do odczytu) razem z serwerem MCP
`danaco-programs`. Profil wyznacza wyłącznie **narzędzie główne** startujące na ekranie i **programy domyślne**, po które
sięgasz najpierw.

## Zasada otwartej listy

1. Programy domyślne są punktem wyjścia, nie ograniczeniem. Gdy inny program katalogu da lepszy wynik, użyj go.
2. Szukanie: operacja studia `danaco-srodowisko studio-projektowe programy --profil <profil> [--dzial <dziedzina>]
   [--wszystkie]` (wykaz z rejestru katalogu: wspólne, domyślne profilu, dziedziny właściwe profilowi z krótkim opisem; z
   `--wszystkie` także pozostałe dziedziny, z `--dzial` jedna dziedzina w całości), narzędzie `szukaj` (temat zadania),
   `lista` (cała dziedzina: `grafika`, `obraz`, `3d`, `wideo`, `dzwiek`, `web`, `ai`), `opis` (opis i skill programu). Nowy
   program dodany do katalogu jest w studiu i w wykazie od razu, bez zmiany strefy; wykaz podaje też domyślne, których nie ma
   już w rejestrze.
3. Przed pierwszym użyciem każdego programu w sesji obowiązkowo `opis` z pełnym skillem — hook odrzuca polecenie bez tego,
   także gdy program uruchamiasz w piaskownicy poleceniem `shell`, bo polecenie jest sprawdzane na hoście.
4. Program, który próbuje pisać we własnym katalogu (tylko do odczytu), przestaw zmienną na `/praca` albo `/tmp`.

Programy wspólne dla wszystkich profili: `wzorce-przegladaj` (kategoria wzorców według profilu), `magick`, `ffmpeg`,
`ffprobe`, `danaco-zasoby`, `kroje-szukaj`, skille `myslenie-koncepcyjne` i `maszyna-studio-projektowe`.

## grafika

Znaki, identyfikacja, druk, ilustracje, obrazy.

| Element | Zawartość |
|---|---|
| narzędzie główne | Penpot z `penpot-mcp` w `chrome` na ekranie (rysowanie kodem wtyczki, plik `.penpot` w projekcie); Inkscape uruchamiany z `shell` |
| programy domyślne | `inkscape-mcp`, `krita` i `krita-mcp`, `gimp`, `scribus`, `fontforge`, `vtracer`, `potrace`, `sd-cpp`, `comfyui`, `flux-kontext`, `logo3d`, `python-ocena`, `apca-kontrast`, `resvg` |
| skille | `budowanie-marki`, `design-systemowy`, `myslenie-koncepcyjne` |
| wzorce | kategorie `logotypy`, `ikony-aplikacji`, `ksiegi-znaku`, `ilustracje`, `obrazy`, druki (`wzorce-przegladaj arkusz -k znak`, `-k obraz`, `-k druk`) |
| arkusz | duży rozmiar, 64, 32 i 16 px, jasne i ciemne tło, jeden kolor, obok 6 wzorców z galerii |
| ocena maszynowa | kontrast APCA, liczba kolorów i węzłów, czytelność w 16 px, `python-ocena` |

Znak sprawdzasz bez nazwy, w 16 px i w jednym kolorze (`budowanie-marki`, test sygnetu); arkusz robi to za Ciebie, ale
decyzja o idei należy do agenta.

## strony

Makiety i projekty wyglądu stron i aplikacji.

| Element | Zawartość |
|---|---|
| narzędzie główne | Penpot z `penpot-mcp` w `chrome` na ekranie; stronę z `/praca` renderuje usługa podglądu (projekt Vite przez serwer deweloperski Vite, reszta przez serwer statyczny) |
| programy domyślne | `tailwindcss`, `shadcn`, `vite`, `bloki-ui`, `danaco-web-katalog`, `playwright`, `lighthouse`, `backstop`, `apca-kontrast` |
| skille | `ui-ux-pro`, `standard-interfejsu`, `design-systemowy`, `myslenie-koncepcyjne` |
| wzorce | `strony-cale`, `strony-sekcje`, `interfejsy-aplikacji`, `komponenty`, `emaile` (`-k web`); w tym profilu hook wymaga właśnie ich |
| arkusz | zrzuty 375, 768 i 1280 px, tryb jasny i ciemny, stany zadeklarowane w `<meta name="studio-stany" content="pusty,blad">` (adres `?stan=<nazwa>`) |
| ocena maszynowa | pomiar skryptem `tailwindcss` (kontrast, przepełnienia, cele dotyku, fokus), Lighthouse |

Makieta kończy się zaakceptowanym projektem; jego wdrożenie w kodzie aplikacji odbywa się poza studiem (wyjątek hooka).

## 3d

Modele, sceny, wizualizacje produktów, render.

| Element | Zawartość |
|---|---|
| narzędzie główne | Blender z oknem (widok roboczy na żywo; `.blend` z projektu wczytywany przy `start`) |
| programy domyślne | `python-bpy`, `blenderproc`, `logo3d`, `mockup`, `python-mitsuba`, `pbrt`, `python-3d` (CadQuery, build123d), `freecad`, `gltf-transform`, `gltfpack`, `f3d`, `model-viewer-kadr`, `deepbump`, `godot` |
| skille | skill programu `blender` (`opis blender`), `myslenie-koncepcyjne` |
| wzorce | `ilustracje`, `obrazy`, opakowania (`wzorce-przegladaj arkusz -k obraz`, `-k druk`); hook zalicza je zamiast wzorców stron przy zapisie strony w tej piaskownicy |
| arkusz | EEVEE: kadr kamery sceny i widoki produktu (przód, ¾, bok, góra), siatka, obrót 360° jako GIF (24 klatki), porównanie z plikiem `referencja.*` (obraz w `/praca` albo `/projekt`) |
| ocena maszynowa | liczba trójkątów i materiałów, poprawność siatki, szacunek czasu renderu finalnego, `python-ocena` kadru |

## animacja

Ruch 2D i 3D, motion design, animacja logo, Lottie.

| Element | Zawartość |
|---|---|
| narzędzie główne | HyperFrames Studio (`hyperframes preview` w `chrome` sesji; wczytuje kompozycję HyperFrames z `/praca` i z projektu przy `start`); Blender dla ruchu 3D |
| programy domyślne | `hyperframes`, `remotion`, `manim`, `synfig`, `glaxnimate`, `python-lottie`, `tvg-lottie2gif`, `anim-klatki`, `scena-wideo`, `glslViewer`, `depthflow`, `gifski` |
| skille | `hyperframes` z katalogu programów (`opis hyperframes`), `myslenie-koncepcyjne` |
| wzorce | `logotypy`, `ikony-aplikacji`, plakaty, banery, wzory_podglad, ilustracje (`wzorce-przegladaj arkusz -k znak`, `-k druk`, `-k obraz`); zapis kompozycji HTML w tej piaskownicy zalicza każdy z tych przeglądów, wzorce stron nie są wymagane |
| arkusz | klatki co 0,5 s, krzywe ruchu kluczowych elementów, podgląd MP4 w niskiej rozdzielczości, pierwsza i ostatnia klatka |
| ocena maszynowa | płynność (klatki na sekundę, skoki), czytelność tekstu w ruchu, długość i rytm względem muzyki |

## wideo

Montaż, zwiastuny, filmy, napisy, dźwięk.

| Element | Zawartość |
|---|---|
| narzędzie główne | Kdenlive z oknem (oś czasu; projekt `.kdenlive` z projektu wczytywany przy `start`); render `melt` |
| programy domyślne | `ffmpeg`, `auto-editor`, `python-wideo` (z RIFE), `whisperx`, `pycaps`, `fastwan`, `sd-cpp` (Wan 2.2), `realesrgan`, `python-stable-audio`, `acestep-ace-synth`, `python-lektor-voxcpm`, `ffmpeg-normalize`, `uvq`, `ffmpeg-quality-metrics`, `audiobox-aesthetics` |
| skille | `opis kdenlive`, `hyperframes` dla kompozycji, `myslenie-koncepcyjne` |
| wzorce | plakaty, banery, wzory_podglad, ilustracje, obrazy, `logotypy` (`wzorce-przegladaj arkusz -k druk`, `-k obraz`, `-k znak`); hook zalicza je zamiast wzorców stron przy zapisie planszy tytułowej w HTML |
| arkusz | scenorys (klatka z każdego ujęcia), podgląd proxy MP4, fala dźwięku i głośność, napisy na klatkach; plik `referencja.*` (wideo) daje VMAF, PSNR i SSIM |
| ocena maszynowa | `uvq`, `ffmpeg-quality-metrics` wobec źródła, LUFS i true peak, `audiobox-aesthetics` |

Procesor bez GPU: generowanie obrazów i wideo oraz render fotorealistyczny trwają minutami; zmierz czas na krótkim
fragmencie, zanim uznasz coś za niewykonalne.

## Zmiana profilu

`zmien-profil <profil>` zmienia w otwartej piaskownicy narzędzie główne i arkusz w obrębie jej rodzaju (grafika i strony;
3D i animacja). Pliki w `/praca` zostają, zakres dostępu się nie zmienia. Profil innego rodzaju wymaga osobnej piaskownicy
(`kilka-piaskownic.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `maszyna-studio-projektowe` · danaco-id-1305 · plik `references/profile-i-programy.md`
