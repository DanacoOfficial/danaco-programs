# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/zrzut-sceny.gd
extends SceneTree
# Zrzut sceny projektu do PNG: wczytuje scenę, czeka na trzy klatki i zapisuje teksturę widoku.
# Wywołanie pod wirtualnym ekranem (nie --headless): godot --rendering-driver opengl3 --path projekt --script zrzut-sceny.gd -- res://scena.tscn wynik.png

func _initialize():
	var argumenty := OS.get_cmdline_user_args()
	if argumenty.size() < 2:
		printerr("użycie: -- res://scena.tscn wynik.png")
		quit(2)
		return
	var zasob: PackedScene = load(argumenty[0])
	if zasob == null:
		printerr("nie wczytano sceny ", argumenty[0])
		quit(1)
		return
	root.add_child(zasob.instantiate())
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var obraz := root.get_texture().get_image()
	var kod := obraz.save_png(argumenty[1])
	if kod != OK:
		printerr("nie zapisano ", argumenty[1], ": ", error_string(kod))
		quit(1)
		return
	print("zapisano ", argumenty[1], " ", obraz.get_width(), "x", obraz.get_height())
	quit()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/zrzut-sceny.gd`
