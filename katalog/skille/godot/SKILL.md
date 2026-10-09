---
name: godot
description: "Godot Engine 4.7.2 na danaco-nexus: silnik gier i aplikacji 2D i 3D używany bez okna. Uruchamia logikę i narzędzia w GDScript (--headless, --script), testy mechanik z kodem wyjścia dla CI, kontrolę składni, import zasobów, zrzuty i filmy ze scen pod Xvfb z rendererem OpenGL oraz eksport gier dla Linuksa, Windows i przeglądarki (Web, WASM) z ręcznie pisanego export_presets.cfg. Sięgaj po ten skill przy zleceniach: gra, prototyp gry, mechanika, scena Godot, GDScript, plik .gd .tscn .tres, project.godot, eksport gry, wersja przeglądarkowa gry, test logiki gry, zrzut sceny. Nie do pomiaru wydajności renderowania (brak GPU), nie do filmów i renderów offline (blender), nie do animacji z kodu (manim, remotion)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program godot: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0020
  program: godot
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "4.7.2"
---

# godot — silnik gier i aplikacji 2D i 3D bez okna

## Spis treści

1. Do czego służy i kiedy użyć, a kiedy innego programu
2. Instalacja i ścieżki na serwerze
3. Najważniejsze opcje
4. Jak godot uruchamia kod: trzy tryby i cykl życia
5. Przepisy krok po kroku
6. Eksport gier: presety, filtry, pliki wynikowe
7. Pułapki: objaw, przyczyna, naprawa
8. Wydajność
9. Łączenie z innymi programami
10. Weryfikacja wyniku
11. Licencja programu

## 1. Do czego służy i kiedy użyć, a kiedy innego programu

`godot` to silnik gier i interaktywnych aplikacji 2D i 3D z własnym językiem skryptowym GDScript
(składnia zbliżona do Pythona, wbudowana w silnik). Na serwerze danaco-nexus działa wersja
**4.7.2.stable.official** w wydaniu edytorowym: ten sam plik wykonywalny uruchamia edytor, scenę,
samodzielny skrypt i eksport. Serwer nie ma ekranu ani karty graficznej, dlatego polecenie `godot`
pracuje w dwóch bezpiecznych trybach: bez okna (`--headless`, sterownik atrapa, bez obrazu) albo
pod wirtualnym ekranem `xvfb-run` z programowym rendererem OpenGL (Mesa llvmpipe), który tworzy
prawdziwe klatki.

Sięgaj po `godot`, gdy zlecenie dotyczy:

- logiki gry lub aplikacji w GDScript, którą trzeba uruchomić i sprawdzić bez okna: obliczenia,
  struktury danych, wyszukiwanie dróg (`AStarGrid2D`), matematyka 3D (`Basis`, `Transform3D`),
  generowanie i zapisywanie zasobów (`.tres`, `.tscn`), odczyt i zapis JSON;
- testów mechanik gry z kodem wyjścia nadającym się do CI (`quit(1)` przy błędzie);
- kontroli składni plików `.gd` (`--check-only`) i diagnozy błędów w scenach;
- zrzutów ekranu scen 2D i 3D oraz krótkich filmów AVI (`--write-movie`) pod Xvfb;
- eksportu gotowej gry: Linux (x86_64), Windows (.exe), Web (WASM, do uruchomienia w przeglądarce)
  oraz samego pliku danych `.pck`;
- pracy wsadowej na projektach Godot: import zasobów, zrzut API silnika do JSON.

Kiedy użyć innego programu z serwera:

| Zadanie | Program |
|---|---|
| render offline 3D, animacja filmowa, modelowanie organiczne | `blender` |
| parametryczny model CAD z kodu, STL do druku 3D | `openscad` |
| animacja matematyczna lub wideo z kodu | `manim`, `remotion` |
| obróbka gotowego pliku wideo (cięcie, kodowanie, napisy) | `ffmpeg` |
| sprawdzenie wersji Web w prawdziwej przeglądarce | `playwright` |
| uruchomienie wyeksportowanego pliku .exe | maszyna `maszyna-windows` |
| pomiar liczby klatek na sekundę na GPU | maszyna z kartą graficzną, nie ten serwer |

Czego ten skill nie obiecuje: renderer programowy llvmpipe wystarcza do zrzutów, testów wyglądu
i regresji wizualnej, ale nie do pomiaru wydajności grafiki. Eksport na Androida i iOS ma szablony
w katalogu programu, lecz wymaga Android SDK, klucza podpisu i certyfikatów, więc nie jest tu
opisany ani sprawdzany.

## 2. Instalacja i ścieżki na serwerze

| Co | Gdzie |
|---|---|
| polecenie w PATH | `/danaco-nexus/danaco-programs/bin/godot` (nakładka) |
| plik wykonywalny silnika | `/danaco-nexus/danaco-programs/kod/godot/program/4.7.2/Godot_v4.7.2-stable_linux.x86_64` |
| szablony eksportu 4.7.2 | `/danaco-nexus/danaco-programs/kod/godot/program/4.7.2/export_templates/4.7.2.stable` |
| dowiązanie szablonów dla konta | `$XDG_DATA_HOME/godot/export_templates/4.7.2.stable` |
| dane gry `user://` | `$XDG_DATA_HOME/godot/app_userdata/<nazwa projektu>/` |
| zrzut API silnika | tworzony w bieżącym katalogu: `--dump-extension-api` daje `extension_api.json` |

Sprawdzona wersja:

```bash
godot --headless --version
# 4.7.2.stable.official.ed1daf0bf
```

Nakładka `/danaco-nexus/danaco-programs/bin/godot` robi jedną rzecz poza uruchomieniem silnika: jeśli w katalogu
danych konta nie ma dowiązania do szablonów eksportu, zakłada je. Dzięki temu `--export-release`
działa na każdym koncie bez ręcznej instalacji szablonów. Katalog szablonów zawiera pliki dla
Linuksa (x86_32, x86_64, arm32, arm64), Windows (x86_32, x86_64, arm64, także wersje `_console`),
Webu (`web_release.zip`, `web_nothreads_release.zip`, `web_dlink_*`), macOS, iOS i Androida.

Na serwerze katalog domowy konta jest zamknięty do zapisu, a `XDG_DATA_HOME` wskazuje pamięć konta
(`/danaco-nexus/danaco-cache/konta/<konto>/local/share`). Godot zapisuje tam dane `user://`, więc projekty nie
próbują pisać w `~`. Pliki robocze prób trzymaj w `$TMPDIR`, a wyniki w katalogu projektu.

Programy pomocnicze, których używają przepisy poniżej: `timeout` (zabezpieczenie przed zawieszeniem),
`xvfb-run` (wirtualny ekran), `file` (rozpoznanie typu pliku), `python3` (tylko serwer HTTP do podglądu
wersji Web).

## 3. Najważniejsze opcje

Opcje sprawdzone w `godot --help` wersji 4.7.2 (legenda w pomocy: R tryb wydania, D debug, E tylko
edytor; na serwerze działa wydanie edytorowe, więc dostępne są wszystkie).

| Opcja | Działanie |
|---|---|
| `--headless` | tryb bez okna i dźwięku (`--display-driver headless --audio-driver Dummy`); obowiązkowy dla logiki i eksportu |
| `--no-header` | pomija nagłówek z wersją i sterownikiem; czyste wyjście do porównań |
| `--path KATALOG` | katalog projektu z plikiem `project.godot` |
| `--script PLIK.gd` | uruchamia samodzielny skrypt (klasa dziedzicząca po `SceneTree` albo `MainLoop`) |
| `--check-only` | tylko parsuje skrypt i kończy; używane razem z `--script` |
| `--import` | importuje zasoby, rejestruje klasy `class_name` i kończy |
| `--scene ŚCIEŻKA` | uruchamia wskazaną scenę zamiast `run/main_scene` |
| `--quit` | kończy po pierwszej iteracji pętli |
| `--quit-after N` | kończy po N iteracjach pętli głównej (0 wyłącza) |
| `--rendering-driver opengl3` | wybiera renderer OpenGL (wymagany pod Xvfb) |
| `--rendering-method gl_compatibility` | wybiera metodę renderowania zamiast ustawienia z projektu |
| `--resolution SZERxWYS` | rozmiar okna |
| `--write-movie PLIK.avi` | zapisuje film z klatek gry (wymusza stałą liczbę klatek) |
| `--fixed-fps N` | stała liczba klatek na sekundę, niezależnie od zegara |
| `--export-release PRESET ŚCIEŻKA` | eksport w trybie wydania według presetu z `export_presets.cfg` |
| `--export-debug PRESET ŚCIEŻKA` | eksport w trybie debug |
| `--export-pack PRESET ŚCIEŻKA` | eksport samych danych do `.pck` lub `.zip` (rozszerzenie wybiera format) |
| `--main-pack PLIK.pck` | uruchamia grę z pliku danych |
| `--log-file PLIK` | zapisuje dziennik w pliku |
| `--quiet` | wycisza zwykłe komunikaty (błędy zostają) |
| `--verbose` | więcej komunikatów diagnostycznych |
| `--dump-extension-api` | zapisuje `extension_api.json` z pełnym opisem API silnika |
| `--` | od tego miejsca argumenty trafiają do `OS.get_cmdline_user_args()` |

Dodatkowe opcje przydatne przy testach wydajności i powtarzalności: `--max-fps N`, `--time-scale X`,
`--disable-vsync`, `--print-fps`, `--single-threaded-scene`, `--debug`, `--profiling`.

## 4. Jak godot uruchamia kod: trzy tryby i cykl życia

### 4.1. Trzy tryby

1. **Scena główna projektu**: `godot --headless --path katalog`. Silnik wczytuje `project.godot`,
   ładuje scenę z `run/main_scene` i pracuje, dopóki skrypt nie wywoła `get_tree().quit()`.
2. **Samodzielny skrypt**: `godot --headless --script narzedzie.gd`. Skrypt dziedziczy po
   `SceneTree`; kod wykonuje się w `_init()` lub `_initialize()`. Nie potrzeba sceny ani
   zasobów. To najprostszy i najbezpieczniejszy tryb dla narzędzi i testów.
3. **Samodzielny skrypt w projekcie**: `godot --headless --path katalog --script testy.gd`.
   Skrypt ma dostęp do zasobów projektu (`res://`), klas `class_name` i ustawień z
   `project.godot`.

### 4.2. Cykl życia i zakończenie

Silnik działa w pętli klatek. Proces kończy się tylko wtedy, gdy kod wywoła `quit()` (w skrypcie
dziedziczącym po `SceneTree`) albo `get_tree().quit()` (w węźle sceny), albo gdy podano
`--quit` lub `--quit-after`. Bez tego proces czeka na kolejną klatkę w nieskończoność. Dlatego
każde wywołanie w automatyzacji owijaj w `timeout -k 3 N`, a skrypty kończ jawnym `quit(kod)`.
`quit(kod)` przekazuje kod wyjścia do powłoki, co pozwala budować testy dla CI.

### 4.3. Import i klasy globalne

Klasy zadeklarowane przez `class_name` trafiają do rejestru w katalogu `.godot/` projektu dopiero
po imporcie. W świeżym projekcie, w którym skrypt używa `class_name` z innego pliku, przed pierwszym
uruchomieniem wykonaj:

```bash
godot --headless --path . --import
```

Bez tego parser zgłasza `Identifier "Koszyk" not declared in the current scope`. Import tworzy
też pliki `.uid` obok skryptów i scen oraz katalog `.godot/` z pamięcią podręczną; katalog `.godot/`
nie należy do repozytorium (dodaj go do `.gitignore`), a pliki `.uid` należy zatwierdzać razem
ze skryptami, bo zapewniają stabilne odwołania między zasobami.

### 4.4. Gdzie jest `_init`, a gdzie `_initialize`

W skrypcie dziedziczącym po `SceneTree` oba punkty wejścia działają dla zwykłej logiki. Węzły
dodawane do `root` w `_init()` nie są jeszcze w drzewie sceny, więc na przykład `Timer`
uruchomiony po `root.add_child(...)` zgłasza błąd „not inside the scene tree”. Dla opóźnień używaj
`create_timer(sekundy)`, który nie wymaga węzła, a dla scen z węzłami — skryptu sceny z `_ready()`.

## 5. Przepisy krok po kroku

Każdy przepis tworzy własne dane w pustym katalogu. Wiersz `# oczekiwane:` podaje fragment wyjścia,
który przepis musi wypisać. W GDScript wcięcia są tabulatorami.

### 5.1. Skrypt narzędziowy z argumentami

Najprostszy sposób użycia silnika: skrypt bez projektu i bez sceny. Argumenty po `--` trafiają do
`OS.get_cmdline_user_args()` i nie mieszają się z opcjami silnika.

```bash przepis
cat > narzedzie.gd <<'EOF'
extends SceneTree

func _init():
	var argumenty := OS.get_cmdline_user_args()
	var suma := 0
	for a in argumenty:
		suma += int(a)
	print("argumenty: ", argumenty)
	print("suma: ", suma)
	print("wersja: ", Engine.get_version_info()["string"])
	quit()
EOF
timeout -k 3 30 godot --headless --no-header --script narzedzie.gd -- 5 7 30
# oczekiwane: suma: 42
# oczekiwane: 4.7.2-stable
```

### 5.2. Kontrola składni bez uruchamiania

`--check-only` razem z `--script` parsuje skrypt i kończy, nie wykonując jego kodu. Poprawny skrypt
kończy się kodem 0 i nic nie wypisuje, błędny daje kod 1 i komunikat z numerem wiersza.

```bash przepis
cat > dobry.gd <<'EOF'
extends SceneTree

func _init():
	print("ten wiersz nie powinien się wypisać")
	quit()
EOF
cat > zly.gd <<'EOF'
extends SceneTree

func _init():
	var x :=
	quit()
EOF
timeout -k 3 30 godot --headless --no-header --check-only --script dobry.gd
echo "dobry: kod=$?"
timeout -k 3 30 godot --headless --no-header --check-only --script zly.gd 2>&1 | grep -c "zly.gd:4"
timeout -k 3 30 godot --headless --no-header --check-only --script zly.gd > /dev/null 2>&1
echo "zly: kod=$?"
# oczekiwane: dobry: kod=0
# oczekiwane: zly: kod=1
```

### 5.3. Testy logiki z kodem wyjścia dla CI

Klasa `Koszyk` w osobnym pliku i skrypt testowy, który zlicza błędy i zwraca `quit(1)`, gdy
jakikolwiek test zawiedzie. Krok `--import` rejestruje `class_name`.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Koszyk"
EOF
cat > logika.gd <<'EOF'
class_name Koszyk
extends RefCounted

var pozycje: Array = []

func dodaj(cena: float, ilosc: int) -> void:
	pozycje.append({"cena": cena, "ilosc": ilosc})

func suma() -> float:
	var s := 0.0
	for p in pozycje:
		s += p.cena * p.ilosc
	return snappedf(s, 0.01)
EOF
cat > testy.gd <<'EOF'
extends SceneTree

var bledy := 0

func sprawdz(nazwa: String, warunek: bool) -> void:
	print(("OK    " if warunek else "BŁĄD  ") + nazwa)
	if not warunek:
		bledy += 1

func _init():
	var koszyk := Koszyk.new()
	koszyk.dodaj(39.99, 2)
	koszyk.dodaj(4.5, 10)
	sprawdz("suma koszyka", is_equal_approx(koszyk.suma(), 124.98))
	sprawdz("pusty koszyk", is_equal_approx(Koszyk.new().suma(), 0.0))
	print("wynik: ", bledy, " błędów")
	quit(1 if bledy > 0 else 0)
EOF
timeout -k 3 60 godot --headless --no-header --path . --import > /dev/null 2>&1
timeout -k 3 30 godot --headless --no-header --path . --script testy.gd
echo "kod=$?"
# oczekiwane: OK    suma koszyka
# oczekiwane: wynik: 0 błędów
# oczekiwane: kod=0
```

Po celowej zmianie oczekiwanej kwoty na `124.97` ten sam test wypisuje `BŁĄD  suma koszyka`,
`wynik: 1 błędów` i zwraca kod 1. Kwoty porównuj przez `is_equal_approx` i zaokrąglaj
`snappedf(wartość, 0.01)`, bo `float` nie jest dokładny. Większe projekty mogą użyć dodatku GUT albo
gdUnit4 z katalogu `addons/` projektu, instalowanego z repozytorium projektu, nie globalnie.

### 5.4. Uruchomienie sceny głównej

Projekt z jedną sceną i skryptem w węźle. Skrypt wypisuje wynik i kończy proces przez
`get_tree().quit()`.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Scena glowna"
run/main_scene="res://glowna.tscn"
EOF
cat > glowna.gd <<'EOF'
extends Node

func _ready():
	var promien := 2.5
	print("pole koła: ", snappedf(PI * promien * promien, 0.01))
	get_tree().quit()
EOF
cat > glowna.tscn <<'EOF'
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://glowna.gd" id="1"]

[node name="Glowna" type="Node"]
script = ExtResource("1")
EOF
timeout -k 3 30 godot --headless --no-header --path .
echo "kod=$?"
# oczekiwane: pole koła: 19.63
# oczekiwane: kod=0
```

### 5.5. Wyszukiwanie drogi na siatce (AStarGrid2D)

Typowa logika gry sprawdzana bez okna: siatka 5 na 5 z murem w kolumnie 2 (wiersze 0–3), droga z
punktu (0,0) do (4,0) musi obejść mur dołem.

```bash przepis
cat > siatka.gd <<'EOF'
extends SceneTree

func _init():
	var siatka := AStarGrid2D.new()
	siatka.region = Rect2i(0, 0, 5, 5)
	siatka.cell_size = Vector2(1, 1)
	siatka.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_NEVER
	siatka.update()
	for y in range(0, 4):
		siatka.set_point_solid(Vector2i(2, y), true)
	var droga := siatka.get_id_path(Vector2i(0, 0), Vector2i(4, 0))
	print("długość drogi: ", droga.size())
	print("przez dolny rząd: ", droga.has(Vector2i(2, 4)))
	quit()
EOF
timeout -k 3 30 godot --headless --no-header --script siatka.gd
# oczekiwane: długość drogi: 13
# oczekiwane: przez dolny rząd: true
```

### 5.6. Matematyka i siatki 3D bez renderowania

Obiekty 3D działają w trybie bez okna, o ile nie żąda się obrazu: obroty, wymiary brył, granice.

```bash przepis
cat > trzy_d.gd <<'EOF'
extends SceneTree

func _init():
	var obrot := Basis(Vector3.UP, deg_to_rad(90.0))
	var wynik := obrot * Vector3(1, 0, 0)
	print("obrót wektora X o 90 stopni wokół Y: ", wynik.snappedf(0.001))
	var bryla := BoxMesh.new()
	bryla.size = Vector3(2, 4, 6)
	print("wymiary bryły: ", bryla.get_aabb().size)
	quit()
EOF
timeout -k 3 30 godot --headless --no-header --script trzy_d.gd
# oczekiwane: (0.0, 0.0, -1.0)
# oczekiwane: wymiary bryły: (2.0, 4.0, 6.0)
```

### 5.7. Zasoby: zapis `.tres` i `.tscn`, odczyt JSON w `user://`

Skrypt tworzy zasób, zapisuje go przez `ResourceSaver`, wczytuje z powrotem, buduje scenę z kodu
i zapisuje stan gry jako JSON w katalogu danych gry.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Zasoby"
EOF
cat > zasoby.gd <<'EOF'
extends SceneTree

func _init():
	var kolory := Gradient.new()
	kolory.add_point(0.5, Color.RED)
	var kod := ResourceSaver.save(kolory, "res://gradient.tres")
	print("zapis gradientu: ", kod == OK)
	var wczytany: Gradient = load("res://gradient.tres")
	print("punkty gradientu: ", wczytany.get_point_count())

	var scena := PackedScene.new()
	var gracz := Node2D.new()
	gracz.name = "Gracz"
	scena.pack(gracz)
	ResourceSaver.save(scena, "res://gracz.tscn")
	print("scena zawiera węzeł Gracz: ", "Gracz" in FileAccess.get_file_as_string("res://gracz.tscn"))
	gracz.free()

	var stan := {"gracz": "Ala", "wynik": 120, "poziomy": [1, 2, 3]}
	var plik := FileAccess.open("user://stan.json", FileAccess.WRITE)
	plik.store_string(JSON.stringify(stan))
	plik.close()
	var odczyt: Variant = JSON.parse_string(FileAccess.get_file_as_string("user://stan.json"))
	print("odczyt: ", odczyt["gracz"], " ", odczyt["poziomy"].size(), " poziomy")
	quit()
EOF
timeout -k 3 30 godot --headless --no-header --path . --script zasoby.gd
# oczekiwane: zapis gradientu: true
# oczekiwane: punkty gradientu: 3
# oczekiwane: odczyt: Ala 3 poziomy
```

Domyślny gradient ma dwa punkty, więc po dodaniu jednego jest ich trzy. Plik `user://stan.json`
trafia do `$XDG_DATA_HOME/godot/app_userdata/Zasoby/` (nazwa katalogu to `config/name` projektu).

### 5.8. Sygnały, czasomierze i await

`create_timer` nie wymaga węzła. Przepis sprawdza, że sygnał dochodzi z wartością i że `await`
rzeczywiście odczekuje zadany czas.

```bash przepis
cat > sygnaly.gd <<'EOF'
extends SceneTree

signal wynik_gotowy(wartosc: int)

var odebrano := 0

func _initialize():
	wynik_gotowy.connect(func(w: int): odebrano = w)
	create_timer(0.1).timeout.connect(func(): wynik_gotowy.emit(42))
	await wynik_gotowy
	print("odebrano: ", odebrano)
	var przed := Time.get_ticks_msec()
	await create_timer(0.25).timeout
	print("odczekano co najmniej 250 ms: ", Time.get_ticks_msec() - przed >= 250)
	quit(0 if odebrano == 42 else 1)
EOF
timeout -k 3 30 godot --headless --no-header --script sygnaly.gd
# oczekiwane: odebrano: 42
# oczekiwane: odczekano co najmniej 250 ms: true
```

### 5.9. Zrzut sceny 2D pod Xvfb i sprawdzenie koloru piksela

Obraz powstaje tylko pod wirtualnym ekranem z rendererem OpenGL; polskie znaki w napisie
sprawdza się wzrokiem na zrzucie, a kolor tła — programowo, wczytując PNG drugim skryptem.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Zrzut"
run/main_scene="res://glowna.tscn"

[display]
window/size/viewport_width=640
window/size/viewport_height=360

[rendering]
renderer/rendering_method="gl_compatibility"
EOF
cat > glowna.tscn <<'EOF'
[gd_scene format=3]

[node name="Glowna" type="Control"]
layout_mode = 3
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0

[node name="Tlo" type="ColorRect" parent="."]
layout_mode = 1
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
color = Color(0.1, 0.3, 0.7, 1)

[node name="Napis" type="Label" parent="."]
layout_mode = 0
offset_left = 40.0
offset_top = 40.0
offset_right = 600.0
offset_bottom = 120.0
text = "Zażółć gęślą jaźń"
EOF
cat > zrzut.gd <<'EOF'
extends SceneTree

func _init():
	root.add_child(load("res://glowna.tscn").instantiate())
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var obraz := root.get_texture().get_image()
	obraz.save_png("zrzut.png")
	print("zapisano ", obraz.get_width(), "x", obraz.get_height())
	quit()
EOF
cat > odczyt.gd <<'EOF'
extends SceneTree

func _init():
	var obraz := Image.load_from_file(OS.get_cmdline_user_args()[0])
	print("rozmiar: ", obraz.get_size())
	print("tło: ", obraz.get_pixel(5, 5).to_html(false))
	quit()
EOF
timeout -k 3 60 godot --headless --no-header --path . --import > /dev/null 2>&1
timeout -k 3 60 xvfb-run -a -s "-screen 0 1280x720x24" godot --no-header --rendering-driver opengl3 --path . --script zrzut.gd 2>&1 | grep zapisano
file zrzut.png
timeout -k 3 30 godot --headless --no-header --script odczyt.gd -- zrzut.png
# oczekiwane: zapisano 640x360
# oczekiwane: PNG image data, 640 x 360
# oczekiwane: tło: 194db2
```

W tym przepisie nie ma opcji `--headless` przy zrzucie. Przy zrzucie wypisywane są nieszkodliwe
ostrzeżenia ALSA o braku karty dźwiękowej i o V-Sync; zrzut powstaje mimo nich, dlatego przepis
filtruje wyjście do wiersza z rozmiarem.

### 5.10. Zrzut sceny 3D z kamerą, światłem i materiałem

Scena budowana w całości w kodzie: kamera, światło kierunkowe i czerwony sześcian. Test sprawdza,
że środek obrazu jest czerwony, czyli że renderer 3D rzeczywiście narysował bryłę.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Szescian"

[rendering]
renderer/rendering_method="gl_compatibility"
EOF
cat > zrzut3d.gd <<'EOF'
extends SceneTree

func _init():
	var kamera := Camera3D.new()
	root.add_child(kamera)
	kamera.look_at_from_position(Vector3(3, 2, 4), Vector3.ZERO)
	var swiatlo := DirectionalLight3D.new()
	root.add_child(swiatlo)
	swiatlo.rotation_degrees = Vector3(-50, 30, 0)
	var bryla := MeshInstance3D.new()
	bryla.mesh = BoxMesh.new()
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.9, 0.2, 0.1)
	bryla.material_override = material
	root.add_child(bryla)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var obraz := root.get_texture().get_image()
	obraz.save_png("szescian.png")
	var srodek := obraz.get_pixel(obraz.get_width() / 2, obraz.get_height() / 2)
	print("środek czerwony: ", srodek.r > srodek.b)
	quit()
EOF
timeout -k 3 60 xvfb-run -a godot --no-header --rendering-driver opengl3 --path . --script zrzut3d.gd 2>&1 | grep "środek"
file szescian.png
# oczekiwane: środek czerwony: true
# oczekiwane: PNG image data
```

### 5.11. Eksport do Linuksa i uruchomienie wyniku

Minimalny projekt, ręcznie napisany `export_presets.cfg` z kluczami `include_filter` i
`exclude_filter` (bez nich eksport działa, ale wypisuje błędy o brakującym kluczu), eksport
w trybie wydania i uruchomienie pliku wynikowego bez okna.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Gra"
run/main_scene="res://glowna.tscn"
EOF
cat > glowna.tscn <<'EOF'
[gd_scene format=3]

[node name="Glowna" type="Node"]
EOF
cat > export_presets.cfg <<'EOF'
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
EOF
mkdir -p build/linux
timeout -k 3 180 godot --headless --no-header --path . --export-release Linux build/linux/gra.x86_64 > /dev/null 2>&1
echo "eksport: kod=$?"
ls -l build/linux
timeout -k 3 30 ./build/linux/gra.x86_64 --headless --quit-after 3
echo "uruchomienie: kod=$?"
# limit: 240
# oczekiwane: eksport: kod=0
# oczekiwane: gra.x86_64
# oczekiwane: Godot Engine v4.7.2
# oczekiwane: uruchomienie: kod=0
```

Wynik z `embed_pck=true` to jeden plik wykonywalny (ok. 73,5 MB dla pustego projektu, bo zawiera
cały silnik). Katalog docelowy musi istnieć przed eksportem.

### 5.12. Eksport do przeglądarki (Web, WASM)

Preset `Web` z `variant/thread_support=false`: wersja bez wątków działa na zwykłym hostingu
statycznym, bez nagłówków COOP i COEP. Przepis sprawdza komplet plików wynikowych.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Gra Web"
run/main_scene="res://glowna.tscn"

[rendering]
renderer/rendering_method="gl_compatibility"
EOF
cat > glowna.tscn <<'EOF'
[gd_scene format=3]

[node name="Glowna" type="Node"]
EOF
cat > export_presets.cfg <<'EOF'
[preset.0]
name="Web"
platform="Web"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/web/index.html"

[preset.0.options]
variant/thread_support=false
EOF
mkdir -p build/web
timeout -k 3 180 godot --headless --no-header --path . --export-release Web build/web/index.html > /dev/null 2>&1
echo "eksport web: kod=$?"
ls build/web
# limit: 240
# oczekiwane: eksport web: kod=0
# oczekiwane: index.wasm
# oczekiwane: index.pck
# oczekiwane: index.html
```

Do obejrzenia efektu: `python3 -m http.server --directory build/web 8000` w tle i zrzut przez
`playwright` (patrz sekcja 9). Plik `index.wasm` ma ok. 39,5 MB, więc na hostingu włącz kompresję
Brotli lub gzip.

### 5.13. Plik danych `.pck` i uruchomienie z niego

`--export-pack` zapisuje same dane gry. Sam `.pck` można uruchomić silnikiem przez `--main-pack`,
co przydaje się w testach i przy łataniu gry bez ponownego eksportu pliku wykonywalnego.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Paczka"
run/main_scene="res://glowna.tscn"
EOF
cat > glowna.gd <<'EOF'
extends Node

func _ready():
	print("start z paczki")
	get_tree().quit()
EOF
cat > glowna.tscn <<'EOF'
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://glowna.gd" id="1"]

[node name="Glowna" type="Node"]
script = ExtResource("1")
EOF
cat > export_presets.cfg <<'EOF'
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
EOF
mkdir -p build/pack
timeout -k 3 120 godot --headless --no-header --path . --export-pack Linux build/pack/gra.pck > /dev/null 2>&1
echo "pack: kod=$?"
timeout -k 3 30 godot --headless --no-header --main-pack build/pack/gra.pck
echo "z paczki: kod=$?"
# limit: 240
# oczekiwane: pack: kod=0
# oczekiwane: start z paczki
# oczekiwane: z paczki: kod=0
```

### 5.14. Krótki film ze sceny (`--write-movie`)

Silnik zapisuje klatki do pliku AVI (Motion JPEG) ze stałą liczbą klatek na sekundę, niezależnie
od szybkości renderera programowego. Film powstaje pod Xvfb.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Film"
run/main_scene="res://glowna.tscn"

[rendering]
renderer/rendering_method="gl_compatibility"
EOF
cat > glowna.tscn <<'EOF'
[gd_scene format=3]

[node name="Glowna" type="ColorRect"]
anchors_preset = 15
anchor_right = 1.0
anchor_bottom = 1.0
color = Color(0.8, 0.4, 0.1, 1)
EOF
timeout -k 3 60 godot --headless --no-header --path . --import > /dev/null 2>&1
timeout -k 3 90 xvfb-run -a godot --no-header --rendering-driver opengl3 --path . --write-movie film.avi --fixed-fps 10 --quit-after 20 > /dev/null 2>&1
echo "film: kod=$?"
file film.avi
# oczekiwane: film: kod=0
# oczekiwane: 10.00 fps
# oczekiwane: Motion JPEG
```

### 5.15. Weryfikacja API silnika w zrzucie JSON

Zamiast zgadywać, czy klasa lub metoda istnieje w 4.7.2, zrzuć API i sprawdź. Zapobiega to
użyciu nazw z innej wersji silnika.

```bash przepis
timeout -k 3 120 godot --headless --no-header --dump-extension-api > /dev/null 2>&1
echo "zrzut api: kod=$?"
python3 -I -c "
import json
api = json.load(open('extension_api.json'))
print('wersja:', api['header']['version_full_name'])
klasy = {k['name'] for k in api['classes']}
for nazwa in ('AStarGrid2D', 'WorkerThreadPool', 'ResourceSaver', 'NieIstniejacaKlasa'):
    print(nazwa, 'istnieje' if nazwa in klasy else 'brak')
"
# oczekiwane: wersja: Godot Engine v4.7.2.stable.official
# oczekiwane: AStarGrid2D istnieje
# oczekiwane: NieIstniejacaKlasa brak
```

### 5.16. Błędny preset eksportu i brak pliku presetów

Dwie najczęstsze przyczyny nieudanego eksportu dają czytelne komunikaty i kod 1. Przepis
potwierdza ich treść, żeby automatyzacja potrafiła je rozpoznać.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Presety"
EOF
timeout -k 3 60 godot --headless --no-header --path . --export-release Linux x 2>&1 | grep "export_presets.cfg"
cat > export_presets.cfg <<'EOF'
[preset.0]
name="Linux"
platform="Linux"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/gra.x86_64"

[preset.0.options]
binary_format/architecture="x86_64"
EOF
timeout -k 3 60 godot --headless --no-header --path . --export-release Brak x 2>&1 | grep "Invalid export preset name"
timeout -k 3 60 godot --headless --no-header --path . --export-release Linux build/gra.x86_64 2>&1 | grep -c "ścieżka eksportu nie istnieje"
echo "koniec"
# oczekiwane: This project doesn't have an `export_presets.cfg` file
# oczekiwane: Invalid export preset name: Brak
# oczekiwane: koniec
```

Trzeci komunikat (brak katalogu docelowego) jest po polsku, bo silnik używa ustawień językowych
konta; dlatego przepis tylko go zlicza i nie wymaga konkretnego wyniku.

### 5.17. Błąd składni w skrypcie sceny głównej zawiesza proces

To nie jest zachowanie do naśladowania, tylko pułapka do rozpoznania: gdy skrypt sceny głównej
nie parsuje się, silnik nie kończy pracy, a kod wyjścia daje dopiero `timeout`.

```bash przepis
cat > project.godot <<'EOF'
config_version=5

[application]
config/name="Zawieszenie"
run/main_scene="res://glowna.tscn"
EOF
cat > glowna.gd <<'EOF'
extends Node

func _ready():
	var x :=
	get_tree().quit()
EOF
cat > glowna.tscn <<'EOF'
[gd_scene load_steps=2 format=3]

[ext_resource type="Script" path="res://glowna.gd" id="1"]

[node name="Glowna" type="Node"]
script = ExtResource("1")
EOF
timeout -k 2 8 godot --headless --no-header --path . > /dev/null 2>&1
echo "kod=$?"
# oczekiwane: kod=124
```

Naprawa: przed uruchomieniem sceny sprawdź każdy skrypt przez `--check-only --script` (przepis 5.2)
i zawsze używaj `timeout`.

### 5.18. Przepis bez uruchomienia: eksport dla Windows i uruchomienie .exe

Eksport do pliku `.exe` działa na serwerze (szablony są w katalogu programu), ale uruchomienie
wyniku wymaga maszyny wirtualnej Windows, a ta nie może być uruchamiana w teście skilla.

```bash przepis-bez-uruchomienia
# powód: uruchomienie pliku .exe wymaga maszyny wirtualnej Windows (danaco-srodowisko windows start)
cat > export_presets.cfg <<'EOF'
[preset.0]
name="Windows"
platform="Windows Desktop"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="build/win/gra.exe"

[preset.0.options]
binary_format/architecture="x86_64"
binary_format/embed_pck=true
application/modify_resources=false
EOF
mkdir -p build/win
godot --headless --path . --export-release Windows build/win/gra.exe
danaco-srodowisko windows przeslij build/win/gra.exe
danaco-srodowisko windows ssh "gra.exe --headless --quit-after 30"
```

## 6. Eksport gier: presety, filtry, pliki wynikowe

Eksport w trybie bez okna wymaga trzech rzeczy: pliku `export_presets.cfg` w katalogu głównym
projektu, szablonów eksportu (na serwerze zapewnia je nakładka) i istniejącego katalogu docelowego.
Edytora graficznego nie trzeba: plik presetów pisze się ręcznie, a nazwa presetu (`name=`) jest tym,
co podaje się w `--export-release`.

### 6.1. Struktura `export_presets.cfg`

Każdy preset to para sekcji: `[preset.N]` z ustawieniami ogólnymi i `[preset.N.options]` z opcjami
platformy. Klucze ogólne używane w przepisach:

| Klucz | Znaczenie |
|---|---|
| `name` | nazwa presetu podawana w wierszu poleceń |
| `platform` | `Linux`, `Windows Desktop`, `Web` (także macOS, Android, iOS, jeśli są szablony i narzędzia) |
| `runnable` | czy preset może być uruchamiany jednym kliknięciem w edytorze |
| `export_filter` | `all_resources` wysyła wszystkie zasoby z katalogu projektu |
| `include_filter` | dodatkowe wzorce plików spoza zasobów rozpoznawanych przez silnik |
| `exclude_filter` | wzorce plików pomijanych w eksporcie, np. `*.md, doc/*, testy/*` |
| `export_path` | domyślna ścieżka wyniku (w wierszu poleceń podajesz ją jawnie) |

Opcje platformy, które sprawdzono: `binary_format/architecture` (`x86_64`),
`binary_format/embed_pck` (jeden plik zamiast pary program i `.pck`), `variant/thread_support`
(Web), `application/modify_resources` (Windows; `false`, bo zmiana ikony i zasobu wersji w
`.exe` wymaga zewnętrznego narzędzia `rcedit` albo `llvm-rc`).

### 6.2. Wynik zależy od `embed_pck`

- `embed_pck=true`: jeden plik, np. `gra.x86_64` (Linux, ok. 73,5 MB), `gra.exe` (Windows,
  ok. 109 MB).
- brak `embed_pck` lub `false`: plik programu i obok `gra.pck` z danymi gry. Rozmiar `.pck` zależy
  wyłącznie od zawartości projektu, patrz pułapka o zbędnych plikach w sekcji 7.

### 6.3. Web: wątki, nagłówki i rozmiar

Wersja Web składa się z `index.html`, `index.js`, `index.wasm` (ok. 39,5 MB), `index.pck`,
plików `index.audio.worklet.js` i `index.audio.position.worklet.js` oraz ikon. Dwa warianty:

- `variant/thread_support=false`: działa na dowolnym serwerze statycznym; to wariant zalecany
  domyślnie.
- `variant/thread_support=true`: wymaga, by serwer wysyłał nagłówki `Cross-Origin-Opener-Policy:
  same-origin` i `Cross-Origin-Embedder-Policy: require-corp`, inaczej strona nie uruchomi gry.

Do przeglądarki zalecany jest renderer `gl_compatibility` (ustawienie
`renderer/rendering_method` w `project.godot`), bo tylko on jest dostępny w pełni w wersji Web.

### 6.4. Windows i inne platformy

Eksport do `.exe` przechodzi na serwerze, ale każdą wersję sprawdza się na platformie docelowej:
eksport „udany” bywa grą, która się nie uruchamia. Windows: maszyna `maszyna-windows` (przepis 5.18).
Web: przeglądarka (sekcja 9). Linux: uruchomienie pliku z `--headless --quit-after N` (przepis 5.11).

## 7. Pułapki: objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Identifier "Koszyk" not declared in the current scope` w świeżym projekcie | rejestr klas `class_name` jest tworzony przy imporcie | `godot --headless --path . --import` przed pierwszym uruchomieniem |
| proces nie kończy się, kod 124 z `timeout` | skrypt nie wywołuje `quit()` albo skrypt sceny głównej ma błąd składni | jawne `quit()` lub `get_tree().quit()`; `--check-only --script` przed uruchomieniem; zawsze `timeout -k 3 N` |
| zrzut ekranu zawiesza proces w `--headless` | sterownik atrapa nie produkuje klatki do przechwycenia | zrzuty tylko bez `--headless`: `xvfb-run -a godot --rendering-driver opengl3 ...` |
| `Unable to start the timer because it's not inside the scene tree` | węzeł `Timer` dodany do `root` w `_init()` skryptu `SceneTree` | użyj `create_timer(s)` albo scenę z `_ready()` |
| `This project doesn't have an export_presets.cfg file` | brak pliku presetów w katalogu głównym projektu | napisz plik ręcznie (sekcja 6.1) |
| `Invalid export preset name: X` | nazwa w poleceniu nie zgadza się z `name=` w presecie | użyj nazwy z listy wypisanej w komunikacie |
| `Przygotuj szablon: Podana ścieżka eksportu nie istnieje` | katalog docelowy nie istnieje | `mkdir -p` przed eksportem |
| `Couldn't find the given section "preset.0" and key "include_filter"` | preset bez kluczy `include_filter` i `exclude_filter` | dodaj oba klucze (mogą być puste) |
| plik `.pck` wielokrotnie większy niż gra | `export_filter="all_resources"` obejmuje każdy plik w katalogu projektu, także zrzuty, filmy i `extension_api.json` | trzymaj pliki robocze poza projektem albo wpisz je w `exclude_filter` |
| `--check-only` nie wykonuje sceny, a oczekiwano wykonania | opcja z `--script` tylko parsuje i kończy | do uruchomienia użyj samego `--script` |
| ostrzeżenia ALSA o braku karty dźwiękowej pod Xvfb | brak urządzenia audio na serwerze | nieszkodliwe; silnik przełącza się na sterownik atrapę; filtruj wyjście `grep` |
| komunikat `Could not set V-Sync mode` | llvmpipe nie obsługuje zmiany V-Sync | nieszkodliwe |
| wersja Web z wątkami pokazuje pustą stronę | brak nagłówków COOP i COEP na serwerze | `variant/thread_support=false` albo nagłówki po stronie serwera |
| `.exe` po eksporcie ma starą ikonę | `modify_resources=false` pomija zmianę zasobów | `rcedit` albo `llvm-rc` i `modify_resources=true` |
| scena `.tscn` nie wczytuje się, komunikat `Parse Error ... at: _parse_node_tag` | błąd składni w pliku sceny edytowanym ręcznie lub generowanym | komunikat wskazuje numer wiersza; popraw plik, uruchom ponownie |
| wynik testu raz przechodzi, raz nie | użycie `randf()` i czasu bez ustalonego ziarna | `RandomNumberGenerator` z `seed = 12345`; ten sam seed daje tę samą sekwencję |
| pliki `.uid` pojawiają się obok skryptów | import w 4.4 i nowszych nadaje stałe identyfikatory | zatwierdzaj je razem ze skryptami |

Ogólna zasada diagnozy: kod wyjścia 1 i komunikat `ERROR:` z numerem wiersza oznaczają błąd
w projekcie; kod 124 oznacza zawieszenie wykryte przez `timeout`; kod 0 bez oczekiwanego wyjścia
oznacza, że skrypt nie dotarł do wypisania wyniku (sprawdź `--quiet` i filtry `grep`).

## 8. Wydajność

Pomiary na danaco-nexus (32 rdzenie), wersja 4.7.2:

- Start silnika ze skryptem trywialnym w trybie `--headless`: ok. 1 s przy zimnym starcie; samo
  wykonanie skryptu jest szybsze, resztę zajmuje inicjalizacja silnika i systemu plików projektu.
- Pętla miliona iteracji z dzieleniem modulo w GDScript: od ok. 25 do ok. 70 ms, zależnie od
  obciążenia serwera. GDScript jest interpretowany, więc ciężkie obliczenia numeryczne warto
  przenieść do `WorkerThreadPool` (równoległe zadania grupowe) lub poza silnik.
- Eksport Linux małego projektu: ok. 2,7 s; Web i Windows podobnie, za to pliki wynikowe są duże
  (silnik jest w nich zawarty): Linux ok. 73,5 MB, Windows ok. 109 MB, Web `index.wasm` ok. 39,5 MB.
- Zrzut sceny pod Xvfb: ułamek sekundy dla sceny 2D 640x360; renderer llvmpipe działa na CPU, więc
  złożone sceny 3D i duże rozdzielczości rosną liniowo z liczbą pikseli i wielokątów.

Wskazówki:

- Używaj `--quit-after N` albo jawnego `quit()`, żeby nie czekać na `timeout`.
- Do testów wygląd bierz małe rozdzielczości (`--resolution 640x360`, rozmiar widoku w
  `project.godot`).
- `--fixed-fps` i `--write-movie` zapewniają powtarzalność kolejnych klatek niezależnie od tempa
  renderera.
- Pamięć podręczna importu (`.godot/`) przyspiesza kolejne uruchomienia projektu; nie usuwaj jej
  między krokami potoku, a w CI zapisuj ją w pamięci podręcznej zadań.
- Eksport Web: włącz kompresję Brotli lub gzip po stronie serwera; plik `.wasm` kompresuje się
  wielokrotnie.
- Pomiarów liczby klatek na sekundę z tego serwera nie traktuj jako miarodajnych: brak GPU.

## 9. Łączenie z innymi programami

- `blender`: render offline i film z treści 3D. Godot służy do interaktywnych gier i aplikacji;
  model przygotowany w Blenderze eksportuj do glTF i wczytaj w Godot.
- `playwright`: test wersji Web w prawdziwej przeglądarce. Podaj `index.html` przez serwer
  (`python3 -m http.server --directory build/web 8000`) i zrób zrzut strony.
- `maszyna-windows`: uruchomienie wyeksportowanego `.exe` na Windows 11 (przepis 5.18).
- `ffmpeg`: obróbka filmu AVI z `--write-movie`: konwersja do MP4, cięcie, napisy.
- `magick`: porównanie zrzutów przy regresji wizualnej (`magick compare`).
- `git`: projekty Godot to drzewa plików tekstowych (`.gd`, `.tscn`, `.tres`, `project.godot`),
  które dobrze się wersjonują; do repozytorium trafiają pliki `.uid`, a `.godot/` do `.gitignore`.
- `openscad`: parametryczny model CAD eksportowany do STL; Godot nie czyta STL natywnie, więc
  do gry przekonwertuj siatkę do glTF.
- `xvfb-run`: wirtualny ekran dla zrzutów i filmów; zawsze z `-a` (automatyczny numer ekranu), by
  równoległe zadania nie kolidowały.

Przykład potoku: skrypt testowy sprawdza logikę (`quit(1)` przy błędzie), `--check-only` pilnuje
składni, `--export-release Web` buduje wersję przeglądarkową, `playwright` robi zrzut, a `magick
compare` porównuje go ze wzorcem.

## 10. Weryfikacja wyniku

1. **Kod wyjścia**: 0 po jawnym `quit()`; 1 z `quit(1)` przy nieudanych testach; 124 z `timeout`
   oznacza zawieszenie.
2. **Treść wyjścia**: wypisane `print()` jako główny kanał dowodu; w testach wiersz podsumowania
   (`wynik: 0 błędów`).
3. **Brak `ERROR:` i `Parse Error:`** w wyjściu przy plikach edytowanych poza edytorem graficznym.
4. **Obraz**: zrzut sprawdzony programowo (kolor piksela, rozmiar) i obejrzany; film sprawdzony
   poleceniem `file` (liczba klatek na sekundę, kodek).
5. **Eksport**: `ls -l` pliku wynikowego, uruchomienie `--headless --quit-after 3` dla Linuksa,
   kontrola kompletu plików Web, test na platformie docelowej dla Windows.
6. **Zgodność wersji**: `godot --headless --version` i `--dump-extension-api` przed użyciem klasy
   lub metody z cudzej instrukcji; Godot 4.x nie gwarantuje zgodności projektów między wersjami
   mniejszymi.

## 11. Licencja programu

Godot Engine jest udostępniany na licencji **MIT**: wolna, permisywna, bez opłat i bez
ograniczeń użycia komercyjnego. Gry i aplikacje wyeksportowane z Godota nie dziedziczą licencji
silnika, ale pliki wykonywalne zawierają kod silnika, więc wymagane jest dołączenie jego
informacji o licencji; silnik zwraca jej tekst programowo przez `Engine.get_license_text()`. Zasoby gry (grafika, dźwięk, czcionki) mają własne licencje
i trzeba je sprawdzić osobno; w grze warto umieścić plik z listą autorów i licencji, bo wiele
licencji (np. CC BY) wymaga wskazania autora.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `SKILL.md`
