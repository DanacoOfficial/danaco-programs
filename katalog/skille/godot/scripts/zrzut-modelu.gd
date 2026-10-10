# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/zrzut-modelu.gd
extends SceneTree
# Zrzut modelu glTF/GLB: kamera dopasowana do obwiedni, światło kierunkowe, tło jednolite.
# Wywołanie w katalogu z project.godot (renderer gl_compatibility) pod wirtualnym ekranem:
# xvfb-run -a godot --rendering-driver opengl3 --path . --script zrzut-modelu.gd -- model.glb wynik.png [azymut]
# Rozmiar obrazu: --resolution SZERxWYS albo ustawienia widoku w project.godot.

func _initialize():
	var argumenty := OS.get_cmdline_user_args()
	if argumenty.size() < 2:
		printerr("użycie: -- model.glb wynik.png [azymut]")
		quit(2)
		return
	var dokument := GLTFDocument.new()
	var stan := GLTFState.new()
	stan.handle_binary_image = GLTFState.HANDLE_BINARY_IMAGE_MODE_EMBED_AS_UNCOMPRESSED
	if dokument.append_from_file(argumenty[0], stan) != OK:
		printerr("nie wczytano modelu ", argumenty[0])
		quit(1)
		return
	var model := dokument.generate_scene(stan)
	root.add_child(model)
	await process_frame
	# Bez project.godot Godot 4.7 tworzy z glTF węzły ImporterMeshInstance3D, które nie są rysowane: zamiana na MeshInstance3D.
	for wezel in model.find_children("*", "ImporterMeshInstance3D", true, false):
		var rysowana := MeshInstance3D.new()
		rysowana.mesh = wezel.mesh.get_mesh()
		rysowana.transform = wezel.transform
		wezel.get_parent().add_child(rysowana)
		wezel.queue_free()
	await process_frame
	var obwiednia := AABB()
	var siatki := model.find_children("*", "MeshInstance3D", true, false)
	for i in siatki.size():
		var a: AABB = siatki[i].global_transform * siatki[i].get_aabb()
		obwiednia = a if i == 0 else obwiednia.merge(a)
	if obwiednia.size == Vector3.ZERO:
		printerr("model bez widocznych siatek albo bez obwiedni: ", argumenty[0])
		quit(1)
		return
	var srodek := obwiednia.get_center()
	var promien := obwiednia.size.length() * 0.5
	var azymut := deg_to_rad(float(argumenty[2]) if argumenty.size() > 2 else 35.0)
	var kamera := Camera3D.new()
	kamera.fov = 35.0
	root.add_child(kamera)
	var odleglosc := promien / sin(deg_to_rad(kamera.fov * 0.5)) * 0.8
	var kierunek := Vector3(sin(azymut), 0.35, cos(azymut)).normalized()
	kamera.look_at_from_position(srodek + kierunek * odleglosc, srodek)
	var swiatlo := DirectionalLight3D.new()
	swiatlo.rotation_degrees = Vector3(-45, 30, 0)
	root.add_child(swiatlo)
	var otoczenie := WorldEnvironment.new()
	otoczenie.environment = Environment.new()
	otoczenie.environment.background_mode = Environment.BG_COLOR
	otoczenie.environment.background_color = Color(0.16, 0.17, 0.2)
	otoczenie.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	otoczenie.environment.ambient_light_color = Color(0.6, 0.6, 0.65)
	root.add_child(otoczenie)
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	var obraz := root.get_texture().get_image()
	obraz.save_png(argumenty[1])
	print("zapisano ", argumenty[1], " ", obraz.get_width(), "x", obraz.get_height(), " siatek ", siatki.size())
	quit()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/zrzut-modelu.gd`
