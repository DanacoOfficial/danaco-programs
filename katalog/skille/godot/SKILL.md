---
name: godot
description: "Godot Engine 4.7.2 na serwerze Danaco – silnik gier i aplikacji 2D/3D używany bez okna: uruchamianie logiki i narzędzi GDScript (`--headless`, `--script`), testy mechanik, walidacja scen; zrzuty ekranu scen pod Xvfb z rendererem OpenGL (llvmpipe); eksport gotowych gier i aplikacji dla Linuksa, Windows i przeglądarki (Web/WASM) z ręcznie pisanego export_presets.cfg – szablony eksportu 4.7.2 zainstalowane w katalogu programu, nakładka podpina je kontu. Sprawdzone 01.10.2026: eksport Linux/Web/Windows, wersja Web uruchomiona w Chromium (playwright), .exe na maszynie testowej Windows. Sięgaj po ten skill przy grach i aplikacjach interaktywnych, prototypach, wersjach przeglądarkowych gier, narzędziach w GDScript. Nie dla pomiarów wydajności renderowania (brak GPU); filmy i rendery 3D – blender; animacje do wideo – manim/remotion."
---

# godot — silnik gier/aplikacji 2D/3D (tryb bez okna)

## 1. Do czego służy, mocne strony, kiedy NIE używać

Godot to darmowy, open source'owy silnik do gier i interaktywnych aplikacji 2D/3D, ze skryptowym
językiem GDScript (składnia zbliżona do Pythona) osadzonym bezpośrednio w silniku. Wersja na serwerze:
**4.7.2.stable.official** (`godot --headless --version`).

**To, co na tym serwerze DZIAŁA i zostało potwierdzone testami:**
- **Uruchomienie sceny głównej projektu bez okna** — `godot --headless --path KATALOG` ładuje
  `project.godot`, uruchamia scenę wskazaną w `run/main_scene`, wykonuje jej logikę GDScript
  (`_ready()` i dalej) i kończy działanie, gdy skrypt wywoła `get_tree().quit()`.
- **Samodzielne skrypty narzędziowe bez sceny/projektu** (`--script plik.gd`, klasa rozszerzająca
  `SceneTree`) — sprawdzone: skrypt bez żadnej sceny wypisał `Engine.get_version_info()` i zakończył się
  czysto. To NAJLEPSZY sposób użycia Godota na tym serwerze do zadań niewizualnych — pisania i
  uruchamiania logiki/narzędzi w GDScript bez potrzeby pełnego projektu z zasobami graficznymi.
- **Czytelne komunikaty błędów parsowania** — sprawdzone: błąd składni w pliku `.tscn` dał precyzyjny
  komunikat z numerem linii (`Parse Error... at: _parse_node_tag`), ułatwiający naprawę bez zgadywania.

**Aktualizacja 01.10.2026 – eksport i zrzuty DZIAŁAJĄ (sprawdzone):**
- **Szablony eksportu 4.7.2 są zainstalowane** w `/danaco/programy/kod/godot/program/4.7.2/export_templates/4.7.2.stable`
  (2,0 GB: Linux, Windows, macOS, Web, Android); nakładka `/danaco/programy/bin/godot` zakłada dowiązanie
  w `$XDG_DATA_HOME/godot/export_templates/` konta. `export_presets.cfg` **można napisać ręcznie**
  (przepis 9) – eksport Linux, Web i Windows przeszedł bez edytora graficznego.
- **Zrzuty ekranu działają pod Xvfb** z prawdziwym (programowym) rendererem OpenGL – `xvfb-run -a godot
  --rendering-driver opengl3 …` (przepis 8). W trybie `--headless` (sterownik „dummy”) zrzutów nadal nie
  ma – przechwycenie obrazu zawiesza proces (przepis 5).

**Kiedy NIE używać / czym zastąpić:**
- **Do gier 3D z ciężką grafiką i testów wydajności renderowania** — renderer programowy (llvmpipe) pod
  Xvfb wystarcza do zrzutów i testów, nie do pomiaru FPS; to zadanie dla maszyny z GPU.
- **Do prostych animacji 2D bez interaktywności gry** — `manim`/`blender`/`remotion` (osobne skille) są
  właściwszym narzędziem, gdy celem jest gotowy plik wideo, nie interaktywna aplikacja/gra.
- **Do zadań niewymagających logiki gry** — jeśli zadanie to tylko „napisz skrypt w jakimś języku”,
  zwykły Python/Node jest prostszy niż uruchamianie GDScript w Godot bez realnego powodu związanego z
  projektem gry.

## 2. Uruchamianie na serwerze Nexusa

```
/danaco/programy/bin/godot --headless --version
# 4.7.2.stable.official.ed1daf0bf
```
Polecenie jest w PATH jako `godot`. Program leży pod `/danaco/programy/kod/godot/program/`.

**`--headless` jest OBOWIĄZKOWE na tym serwerze** (bez wyświetlacza) — bez tej flagi Godot próbuje
zainicjować okno/kontekst graficzny i zawodzi. Nawet z `--headless` pamiętaj o ograniczeniach z
sekcji 1 (brak realnego renderowania obrazu, brak eksportu).

**Praca bez okna, tylko CPU, piaskownica:** logika GDScript (obliczenia, struktury danych, `SceneTree`
bez renderowania) działa w pełni na CPU bez GPU. Bez sieci w typowym użyciu (chyba że skrypt jawnie
łączy się z siecią przez `HTTPRequest` — wtedy przez pośrednika piaskownicy jak każdy inny ruch sieciowy).

## 3. Przegląd flag istotnych w praktyce

| Flaga | Działanie |
|---|---|
| `--headless` | Tryb bez okna/GPU (dummy-renderer) — obowiązkowe na tym serwerze. |
| `--path KATALOG` | Wskazuje katalog projektu (z `project.godot`) do uruchomienia. |
| `--script PLIK.gd` | Uruchamia pojedynczy plik GDScript jako samodzielny program (klasa rozszerzająca `SceneTree` albo `MainLoop`), bez potrzeby pełnego projektu z zasobami. |
| `--check-only` | **Sprawdzone zachowanie:** mimo nazwy sugerującej „tylko sprawdź składnię bez uruchamiania”, w praktyce w tej wersji scena i tak WYKONAŁA SIĘ w pełni (wypisała `_ready()`) — nie polegaj na tej fladze jako czystym trybie suchego przebiegu bez efektów ubocznych; zweryfikuj rzeczywiste zachowanie na konkretnej wersji przed poleganiem na nim w automatyzacji. |
| `--export-release PRESET PLIK` / `--export-debug` | Eksport finalnej gry — NIE działa na tym serwerze (sekcja 1). |
| `--quit` | Uruchamia i natychmiast kończy (przydatne do samego sprawdzenia, czy projekt się ładuje bez błędu, bez czekania na logikę gry). |
| `--verbose` | Więcej szczegółów diagnostycznych na wyjściu. |
| `--` (po tej fladze) | Wszystko po `--` trafia do `OS.get_cmdline_user_args()` w GDScript — sposób przekazania własnych argumentów do skryptu/gry. |

## 4. Przepisy krok po kroku (minimalny projekt próbny)

Przepisy niżej pochodzą z etapu przed przeprowadzką serwera (ścieżki i przykłady zaktualizowane 28.09.2026); w tej weryfikacji ponownie sprawdzono tylko, że polecenie się uruchamia (`--version`), nie każdy przepis od nowa.

### Przepis 1 — sprawdzić wersję silnika (diagnostyka środowiska)

```bash
godot --headless --version
```
Wynik: `4.7.2.stable.official.ed1daf0bf`. Zawsze pierwszy krok przy pracy z projektem klienta — wersja
silnika musi być zgodna (albo kompatybilna) z wersją, w której projekt został utworzony (Godot 4.x nie
gwarantuje pełnej zgodności wstecznej/w przód projektów między różnymi wersjami mniejszymi).

### Przepis 2 — uruchomić scenę główną minimalnego projektu

```bash
timeout 30 godot --headless --path .
```
Plik `project.godot` z `run/main_scene="res://glowna.tscn"`, scena z węzłem `Node` i skryptem:
```gdscript
extends Node
func _ready():
	print("Witaj z Godota, Danaco!")
	get_tree().quit()
```
Wynik próby: `Witaj z Godota, Danaco!` na stdout, proces zakończył się czysto po `get_tree().quit()`.
**Zawsze wywołuj `get_tree().quit()` (albo `SceneTree.quit()` w trybie `--script`) na końcu logiki** —
bez tego proces Godot w trybie headless czeka w nieskończoność na kolejną klatkę pętli gry, mimo braku
faktycznego renderowania (patrz też Przepis 5 — inny scenariusz zawieszenia).

### Przepis 3 — samodzielny skrypt narzędziowy bez projektu/sceny (najbezpieczniejszy wzorzec)

```gdscript
# narzedzie.gd
extends SceneTree
func _init():
	print("Skrypt narzędziowy działa, wersja silnika: ", Engine.get_version_info())
	quit()
```
```bash
godot --headless --script narzedzie.gd
```
Wynik próby: pełny słownik wersji silnika wypisany poprawnie, czyste zakończenie. **To zalecany wzorzec
dla dowolnej logiki niewymagającej sceny/zasobów graficznych** — narzędzia wsadowe, konwertery danych,
generatory pisane z wykorzystaniem API GDScript, testy logiki niezwiązanej z renderowaniem. Prostsze i
bezpieczniejsze (mniej ruchomych części, mniej ryzyka zawieszenia jak w Przepisie 5) niż uruchamianie
pełnego projektu przez `--path`.

### Przepis 4 — diagnostyka błędu składni pliku sceny

```bash
godot --headless --path .
```
Wynik na celowo uszkodzonym pliku `.tscn` (niepoprawna składnia węzła): `ERROR: Parse Error: Parse
error. [Resource file res://glowna.tscn:12]` z dokładnym numerem linii. Zawsze czytelny, wskazuje
dokładne miejsce błędu — dobry pierwszy krok diagnozowania problemu z plikiem sceny/zasobu edytowanym
ręcznie/programowo (np. wygenerowanym skryptem) poza edytorem graficznym.

### Przepis 5 — czego NIE robić: próba przechwycenia obrazu w trybie headless

```gdscript
extends SceneTree
func _init():
	await process_frame
	var img = get_root().get_texture().get_image()   # ZAWIESZA PROCES w trybie --headless
	img.save_png("res://zrzut.png")
	quit()
```
Wynik próby: proces **zawiesił się** (musiał zostać zabity przez `timeout 20`), plik `zrzut.png` NIGDY
nie powstał. Tryb `--headless` używa dummy-renderera, który nie produkuje faktycznej klatki do
przechwycenia przez standardowe API `get_texture()` — `await process_frame` czeka na klatkę, która
nigdy realnie się nie kończy w oczekiwany sposób. **Udokumentowane tu jako ostrzeżenie, nie jako
działający przepis** — jeśli zadanie faktycznie wymaga zrzutu z żywej sceny Godota, wykonaj to na
maszynie z prawdziwym środowiskiem graficznym, nie na tym serwerze.

### Przepis 6 — błąd eksportu bez `export_presets.cfg` (historyczny; rozwiązanie – przepis 9)

```bash
godot --headless --path . --export-release "Linux/X11" wynik.x86_64
```
Wynik próby: `ERROR: This project doesn't have an 'export_presets.cfg' file at its root. Create an
export preset from the "Project > Export" dialog and try again.` — potwierdzenie ograniczenia z sekcji 1.
Nawet gdyby `export_presets.cfg` został ręcznie przygotowany (np. skopiowany z innego środowiska), sam
serwer nie ma zainstalowanych szablonów eksportu binarnego dla żadnej platformy docelowej — eksport
finalny pozostawał poza zasięgiem – **stan sprzed 01.10.2026**; obecnie szablony są zainstalowane i eksport
działa (przepis 9).

### Przepis 7 — przekazanie własnych argumentów do skryptu

```bash
godot --headless --script narzedzie.gd -- --tryb=test --wejscie=dane.json
```
```gdscript
func _init():
	var argumenty = OS.get_cmdline_user_args()   # ["--tryb=test", "--wejscie=dane.json"]
	print(argumenty)
	quit()
```
Wzorzec do parametryzowania narzędzi wsadowych pisanych w GDScript (Przepis 3) bez modyfikowania samego
skryptu przy każdym uruchomieniu — argumenty po `--` trafiają wyłącznie do `OS.get_cmdline_user_args()`,
nie mieszają się z flagami samego silnika Godot.

### Przepis 8 — zrzut ekranu sceny pod Xvfb z rendererem OpenGL (sprawdzone 01.10.2026)

```gdscript
# zrzut.gd
extends SceneTree
func _init():
	var scena = load("res://glowna.tscn").instantiate()
	get_root().add_child(scena)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var img = get_root().get_texture().get_image()
	img.save_png("res://zrzut.png")
	print("zapisano ", img.get_width(), "x", img.get_height())
	quit()
```
```bash
timeout -k 3 60 xvfb-run -a -s "-screen 0 1280x720x24" godot --rendering-driver opengl3 \
  --resolution 640x360 --path . --script zrzut.gd
# OpenGL API 4.5 (Core Profile) Mesa 26.0.8 - Compatibility - Using Device: Mesa - llvmpipe (LLVM 21.1.8, 256 bits)
# zapisano 640x360                                       (0,44 s)
```
Projekt z `renderer/rendering_method="gl_compatibility"`, scena z `ColorRect` i `Label` – zrzut
(obejrzany) pokazał niebieskie tło i napis „Zażółć gęślą jaźń” z poprawnymi polskimi znakami. Kluczowe:
**bez `--headless`**, z `xvfb-run` i `--rendering-driver opengl3` (Vulkan na llvmpipe jest wolny/niepewny);
`await RenderingServer.frame_post_draw` przed `get_image()`. Komunikat `ERROR: Condition "status < 0" is
true. Returning: ERR_CANT_OPEN` przy starcie jest nieszkodliwy (zrzut powstaje). Tak przygotujesz
miniatury, materiały do sklepów z grami i testy regresji wizualnej (`magick compare`).

### Przepis 9 — eksport gry/aplikacji: Linux, Web, Windows z ręcznego `export_presets.cfg`

```ini
[preset.0]
name="Linux"
platform="Linux"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/linux/gra.x86_64"

[preset.0.options]
binary_format/architecture="x86_64"
binary_format/embed_pck=true

[preset.1]
name="Web"
platform="Web"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/web/index.html"

[preset.1.options]
variant/thread_support=false

[preset.2]
name="Windows"
platform="Windows Desktop"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/win/gra.exe"

[preset.2.options]
binary_format/architecture="x86_64"
binary_format/embed_pck=true
application/modify_resources=false
```
```bash
mkdir -p build/linux build/web build/win
godot --headless --path . --export-release Linux   build/linux/gra.x86_64   # 73,5 MB, kod 0
godot --headless --path . --export-release Web     build/web/index.html     # index.wasm 39,5 MB + index.js/pck/html
godot --headless --path . --export-release Windows build/win/gra.exe         # 109,3 MB
./build/linux/gra.x86_64 --headless --quit-after 30          # Godot Engine v4.7.2.stable… kod 0
```
Weryfikacja: wersja Web podana przez `python3 -m http.server` i sfotografowana `playwright screenshot
--wait-for-timeout 8000 … index.html` – gra uruchomiła się w Chromium (ten sam obraz co w przepisie 8);
`gra.exe --headless --quit-after 30` na maszynie testowej Windows 11 (skill `maszyna-windows`) – kod 0.
Bez kluczy `include_filter`/`exclude_filter` eksport działa, ale wypisuje `ERROR: Couldn't find the given
section "preset.0" and key "include_filter"`. `variant/thread_support=false` – wersja Web bez wątków działa
na zwykłym hostingu (z wątkami serwer musi wysyłać nagłówki COOP/COEP). `application/modify_resources=false`
– bez `rcedit` (ikona i zasób wersji .exe; do tego potrzebny `rcedit` albo `llvm-rc`, patrz skill
`msvc-pakiet-chromium`).

### Przepis 10 — testy logiki gry w GDScript z kodem wyjścia dla CI (sprawdzone)

```gdscript
# logika.gd
class_name Koszyk
extends RefCounted
var pozycje: Array = []
func dodaj(cena: float, ilosc: int) -> void:
	assert(ilosc > 0, "ilość musi być dodatnia")
	pozycje.append({"cena": cena, "ilosc": ilosc})
func suma() -> float:
	var s := 0.0
	for p in pozycje:
		s += p.cena * p.ilosc
	return snappedf(s, 0.01)
```
```gdscript
# testy.gd
extends SceneTree
var bledy := 0
func sprawdz(nazwa: String, warunek: bool) -> void:
	print(("OK   " if warunek else "BŁĄD ") + nazwa)
	if not warunek: bledy += 1
func _init():
	var K = load("res://logika.gd")
	var k = K.new()
	k.dodaj(39.99, 2); k.dodaj(4.5, 10)
	sprawdz("suma koszyka = 124.98", is_equal_approx(k.suma(), 124.98))
	sprawdz("pusty koszyk = 0", is_equal_approx(K.new().suma(), 0.0))
	print("wynik: ", bledy, " błędów")
	quit(1 if bledy > 0 else 0)
```
```bash
timeout -k 3 30 godot --headless --path . --script testy.gd
# OK   suma koszyka = 124.98 / OK   pusty koszyk = 0 / wynik: 0 błędów      (0,15 s, kod 0)
# po celowej zmianie oczekiwanej wartości na 124.97: BŁĄD suma koszyka = 124.98 / wynik: 1 błędów (kod 1)
```
`quit(kod)` przekazuje kod wyjścia do powłoki – test nadaje się do `lefthook`/CI bez dodatkowych
wtyczek. Kwoty porównuj `is_equal_approx` i zaokrąglaj `snappedf(…, 0.01)` (float). Większe projekty:
framework GUT lub gdUnit4 jako dodatki w `addons/` projektu (instalacja przez repozytorium projektu, nie
globalnie).

## Checklista

- [ ] Każde wywołanie z `timeout -k 3 N`; skrypty kończą się jawnym `quit(kod)`.
- [ ] Logika i testy w `--headless --script`; obraz tylko pod `xvfb-run` z `--rendering-driver opengl3`.
- [ ] Projekt z `renderer/rendering_method="gl_compatibility"`, gdy ma działać w przeglądarce i na słabym sprzęcie.
- [ ] `export_presets.cfg` w repozytorium (z `include_filter`/`exclude_filter`), eksport dla platform klienta.
- [ ] Weryfikacja eksportów: Linux `--headless --quit-after`, Web – `playwright screenshot`, Windows – maszyna testowa.
- [ ] Rozmiar wersji Web (WASM ok. 40 MB) uwzględniony w hostingu: kompresja, cache, nagłówki.
- [ ] Licencje zasobów gry (grafika, dźwięk, czcionki) sprawdzone – silnik MIT, zasoby osobno; w grze
      plik z listą autorów i licencji (wymóg wielu licencji CC BY).

## Ścieżka nauki

1. Przepisy 1–3, 7 – uruchamianie, skrypty narzędziowe, argumenty.
2. Przepisy 4, 10 – walidacja scen, testy logiki.
3. Przepis 8 – zrzuty ekranu pod Xvfb.
4. Przepisy 6, 9 – eksport (historia problemu i działające rozwiązanie).

Zasada: każdą wersję gry sprawdzaj na platformie docelowej (Web w przeglądarce, `.exe` na Windows),
nie tylko po kodzie wyjścia eksportu – eksport „udany” bywa grą, która się nie uruchamia.

## 5. Jakość, wydajność, limity i pułapki

- **Wydajność:** start silnika i wykonanie trywialnego skryptu — poniżej sekundy w każdej próbie. To
  lekka operacja dla logiki bez renderowania; `nice`/`ionice`/`timeout` warte stosowania głównie jako
  zabezpieczenie przed przypadkowym zawieszeniem (Przepis 5), nie z powodu realnego obciążenia CPU.
- **Eksport (od 01.10.2026 działa)** – szablony 2,0 GB w katalogu programu, presety pisane ręcznie
  (przepis 9). Pliki wynikowe są duże (Linux 73,5 MB, Windows 109 MB, Web: `index.wasm` 39,5 MB) – do
  stron WWW kompresuj `wasm` (Brotli/gzip po stronie serwera, np. Caddy `encode zstd gzip`).
- **Obraz tylko pod Xvfb z OpenGL** (przepis 8); w `--headless` przechwycenie obrazu zawiesza proces
  (przepis 5) – zawsze `timeout -k`.
- **Pułapka — `--check-only` nie robi tego, czego nazwa sugeruje** (Przepis 2, tabela flag) — zweryfikuj
  rzeczywiste zachowanie przed poleganiem na nim jako trybie bez efektów ubocznych.
- **Pułapka — brak `get_tree().quit()`/`quit()`** — proces headless czeka w nieskończoność na kolejną
  klatkę pętli gry; zawsze jawne zakończenie w logice skryptu, zawsze `timeout` jako dodatkowe
  zabezpieczenie w automatyzacji.
- **Zakres bezpiecznego użycia na tym serwerze:** logika gry/aplikacji niewymagająca renderowania —
  testy jednostkowe mechanik gry, narzędzia konwertujące dane projektu, walidacja plików scen/zasobów,
  skrypty wsadowe operujące na strukturach danych Godota (`Dictionary`, `Array`, zasoby `.tres`) przez
  `--script`; eksport binarek i wersji Web (przepis 9), zrzuty pod Xvfb (przepis 8). Poza zasięgiem –
  pomiary wydajności renderowania (brak GPU).

## 6. Łączenie z innymi programami serwera

- **`blender`** – renderowany materiał wideo/obraz wysokiej jakości z treści 3D (render offline na CPU);
  Godot – interaktywne aplikacje i gry (eksport – przepis 9).
- **`playwright`** – test wersji Web gry w Chromium (zrzut, interakcje); **`maszyna-windows`** – test `.exe`.
- **`git`** — projekty Godota to zwykłe drzewa plików tekstowych (`.tscn`, `.gd`, `project.godot`) plus
  zasoby binarne — dobrze się wersjonują, standardowe `git diff` czytelnie pokazuje zmiany w plikach
  tekstowych scen/skryptów.
- **`ffmpeg9`** — jeśli materiał wideo z gry/aplikacji Godot powstaje na INNEJ maszynie (z realnym
  renderowaniem) i trafia na ten serwer do dalszej obróbki (cięcie, kodowanie, napisy) — ten serwer
  może przetworzyć GOTOWY plik wideo, nawet jeśli nie może go sam wyrenderować z Godota.

## 7. Weryfikacja wyniku

1. **Kod wyjścia procesu** — `0` po jawnym `quit()`; brak zakończenia w rozsądnym czasie (złapane przez
   `timeout`) sygnalizuje zawieszenie (patrz Przepis 5) — zawsze owijaj wywołania w `timeout` w skryptach
   automatycznych.
2. **Treść stdout** — komunikaty `print()` ze skryptu jako podstawowy kanał weryfikacji logiki.
3. **Brak `ERROR:`/`Parse Error:` w wyjściu** — dla plików scen/zasobów edytowanych programowo, zawsze
   sprawdź, że silnik faktycznie je wczytał bez błędu (Przepis 4) przed dalszym przetwarzaniem.
4. **Obraz**: zrzut pod Xvfb (przepis 8) i obejrzenie go; wersja Web – `playwright screenshot`; wersja
   Windows – uruchomienie na maszynie testowej (przepis 9).

## 8. Licencja

Godot Engine jest udostępniony na licencji **MIT** — wolna, w pełni permisywna, bez żadnych ograniczeń
komercyjnych ani opłat licencyjnych (w odróżnieniu od niektórych innych silników gier) — bezpieczne do
pełnego użycia produkcyjnego i komercyjnego w projektach klienta Danaco bez zastrzeżeń.
