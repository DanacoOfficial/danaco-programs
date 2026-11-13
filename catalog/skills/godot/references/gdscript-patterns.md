---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/gdscript-patterns.md
temat: "GDScript bez okna: tryby uruchomienia, cykl życia i wzorce"
---
# GDScript bez okna: tryby uruchomienia, cykl życia i wzorce

Kiedy czytać ten plik: gdy piszesz skrypt GDScript uruchamiany przez `--script` albo scenę główną,
proces nie kończy się, klasa `class_name` nie jest widoczna, potrzebujesz wzorca dla sygnałów,
czasomierzy, zasobów `.tres`/`.tscn`, JSON w `user://`, wyszukiwania drogi, matematyki 3D albo
sprawdzenia, czy klasa istnieje w Godot 4.7.2. Przykłady sprawdzono 2026-10-01 i 2026-10-10.

## Spis treści

1. Trzy tryby uruchomienia
2. Cykl życia i zakończenie
3. Import i klasy globalne
4. `_init` a `_initialize`
5. Scena główna projektu
6. Wyszukiwanie drogi (AStarGrid2D)
7. Matematyka i siatki 3D bez renderowania
8. Zasoby `.tres`, `.tscn` i JSON w `user://`
9. Sygnały, czasomierze i await
10. Scena 3D z kodu: kamera, światło, materiał
11. Weryfikacja API silnika w zrzucie JSON
12. Błąd składni w scenie głównej zawiesza proces

## 1. Trzy tryby uruchomienia

1. **Scena główna projektu**: `godot --headless --path katalog`. Silnik wczytuje `project.godot`,
   ładuje scenę z `run/main_scene` i pracuje, dopóki skrypt nie wywoła `get_tree().quit()`.
2. **Samodzielny skrypt**: `godot --headless --script narzedzie.gd`. Skrypt dziedziczy po
   `SceneTree`; kod wykonuje się w `_init()` lub `_initialize()`. Nie potrzeba sceny ani
   zasobów. To najprostszy i najbezpieczniejszy tryb dla narzędzi i testów.
3. **Samodzielny skrypt w projekcie**: `godot --headless --path katalog --script testy.gd`.
   Skrypt ma dostęp do zasobów projektu (`res://`), klas `class_name` i ustawień z
   `project.godot`.

## 2. Cykl życia i zakończenie

Silnik działa w pętli klatek. Proces kończy się tylko wtedy, gdy kod wywoła `quit()` (w skrypcie
dziedziczącym po `SceneTree`) albo `get_tree().quit()` (w węźle sceny), albo gdy podano
`--quit` lub `--quit-after`. Bez tego proces czeka na kolejną klatkę w nieskończoność. Dlatego
każde wywołanie w automatyzacji owijaj w `timeout -k 3 N`, a skrypty kończ jawnym `quit(kod)`.
`quit(kod)` przekazuje kod wyjścia do powłoki, co pozwala budować testy dla CI.

## 3. Import i klasy globalne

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

## 4. `_init` a `_initialize`

W skrypcie dziedziczącym po `SceneTree` oba punkty wejścia działają dla zwykłej logiki. Węzły
dodawane do `root` w `_init()` nie są jeszcze w drzewie sceny, więc na przykład `Timer`
uruchomiony po `root.add_child(...)` zgłasza błąd „not inside the scene tree”. Dla opóźnień używaj
`create_timer(sekundy)`, który nie wymaga węzła, a dla scen z węzłami — skryptu sceny z `_ready()`.

## 5. Scena główna projektu

Projekt z jedną sceną i skryptem w węźle. Skrypt wypisuje wynik i kończy proces przez
`get_tree().quit()`.

```bash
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
# wynik: pole koła: 19.63
# wynik: kod=0
```

## 6. Wyszukiwanie drogi (AStarGrid2D)

Typowa logika gry sprawdzana bez okna: siatka 5 na 5 z murem w kolumnie 2 (wiersze 0–3), droga z
punktu (0,0) do (4,0) musi obejść mur dołem.

```bash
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
# wynik: długość drogi: 13
# wynik: przez dolny rząd: true
```

## 7. Matematyka i siatki 3D bez renderowania

Obiekty 3D działają w trybie bez okna, o ile nie żąda się obrazu: obroty, wymiary brył, granice.

```bash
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
# wynik: (0.0, 0.0, -1.0)
# wynik: wymiary bryły: (2.0, 4.0, 6.0)
```

## 8. Zasoby `.tres`, `.tscn` i JSON w `user://`

Skrypt tworzy zasób, zapisuje go przez `ResourceSaver`, wczytuje z powrotem, buduje scenę z kodu
i zapisuje stan gry jako JSON w katalogu danych gry.

```bash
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
# wynik: zapis gradientu: true
# wynik: punkty gradientu: 3
# wynik: odczyt: Ala 3 poziomy
```

Domyślny gradient ma dwa punkty, więc po dodaniu jednego jest ich trzy. Plik `user://stan.json`
trafia do `$XDG_DATA_HOME/godot/app_userdata/Zasoby/` (nazwa katalogu to `config/name` projektu).

## 9. Sygnały, czasomierze i await

`create_timer` nie wymaga węzła. Przepis sprawdza, że sygnał dochodzi z wartością i że `await`
rzeczywiście odczekuje zadany czas.

```bash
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
# wynik: odebrano: 42
# wynik: odczekano co najmniej 250 ms: true
```

## 10. Scena 3D z kodu: kamera, światło, materiał

Scena budowana w całości w kodzie: kamera, światło kierunkowe i czerwony sześcian. Test sprawdza,
że środek obrazu jest czerwony, czyli że renderer 3D rzeczywiście narysował bryłę.

```bash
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
# wynik: środek czerwony: true
# wynik: PNG image data
```

## 11. Weryfikacja API silnika w zrzucie JSON

Zamiast zgadywać, czy klasa lub metoda istnieje w 4.7.2, zrzuć API i sprawdź. Zapobiega to
użyciu nazw z innej wersji silnika.

```bash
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
# wynik: wersja: Godot Engine v4.7.2.stable.official
# wynik: AStarGrid2D istnieje
# wynik: NieIstniejacaKlasa brak
```

## 12. Błąd składni w scenie głównej zawiesza proces

To nie jest zachowanie do naśladowania, tylko pułapka do rozpoznania: gdy skrypt sceny głównej
nie parsuje się, silnik nie kończy pracy, a kod wyjścia daje dopiero `timeout`.

```bash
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
# wynik: kod=124
```

Naprawa: przed uruchomieniem sceny sprawdź każdy skrypt przez `--check-only --script` (`--check-only --script`)
i zawsze używaj `timeout`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/gdscript-patterns.md`
