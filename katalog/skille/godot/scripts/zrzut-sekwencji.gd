# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/zrzut-sekwencji.gd
extends SceneTree
# Uruchamia scenę z wstrzykiwanymi akcjami wejścia i zapisuje zrzuty w wybranych klatkach.
# Wywołanie pod Xvfb, w katalogu projektu: godot --rendering-driver opengl3 --fixed-fps 30 --path . --script zrzut-sekwencji.gd -- res://sceny/plansza.tscn zrzuty/gra "30:-;90:ruch_prawo+ruch_gora;200:x20"
# Plan: lista "klatka:akcje" rozdzielona średnikami. Akcje łączy plus, "-" zwalnia wszystkie, "xN" ustawia Engine.time_scale.

func _initialize() -> void:
	var argumenty := OS.get_cmdline_user_args()
	if argumenty.size() < 3:
		printerr("użycie: -- res://scena.tscn prefiks_wyjscia plan")
		quit(2)
		return
	var zasob: PackedScene = load(argumenty[0])
	if zasob == null:
		printerr("nie wczytano sceny ", argumenty[0])
		quit(1)
		return
	var plan: Array[Dictionary] = []
	for wpis in argumenty[2].split(";", false):
		var czesci := wpis.split(":", true, 1)
		if czesci.size() != 2 or not czesci[0].is_valid_int():
			printerr("zły wpis planu: ", wpis)
			quit(2)
			return
		plan.append({"klatka": int(czesci[0]), "akcje": czesci[1]})
	plan.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.klatka < b.klatka)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(argumenty[1]).get_base_dir())
	root.add_child(zasob.instantiate())
	var klatka := 0
	for wpis in plan:
		while klatka < wpis.klatka:
			await process_frame
			klatka += 1
		_ustaw_akcje(wpis.akcje)
		await process_frame
		await RenderingServer.frame_post_draw
		var sciezka := "%s-%04d.png" % [argumenty[1], wpis.klatka]
		var kod := root.get_texture().get_image().save_png(sciezka)
		if kod != OK:
			printerr("nie zapisano ", sciezka, ": ", error_string(kod))
			quit(1)
			return
		print("zapisano ", sciezka)
	quit()


func _ustaw_akcje(opis: String) -> void:
	for akcja in InputMap.get_actions():
		if Input.is_action_pressed(akcja):
			Input.action_release(akcja)
	for token in opis.split("+", false):
		if token == "-":
			continue
		if token.begins_with("x") and token.substr(1).is_valid_float():
			Engine.time_scale = float(token.substr(1))
		elif InputMap.has_action(token):
			Input.action_press(token)
		else:
			printerr("nieznana akcja: ", token)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/zrzut-sekwencji.gd`
