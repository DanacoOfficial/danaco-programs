# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/model-info.gd
extends SceneTree
# Wczytuje glTF/GLB bez okna i wypisuje liczbę siatek, materiałów, tekstur, wierzchołków i obwiednię siatek.
# Wywołanie: godot --headless --no-header --script model-info.gd -- model.glb

func _initialize():
	var argumenty := OS.get_cmdline_user_args()
	if argumenty.is_empty():
		printerr("użycie: -- model.glb")
		quit(2)
		return
	var dokument := GLTFDocument.new()
	var stan := GLTFState.new()
	stan.handle_binary_image = GLTFState.HANDLE_BINARY_IMAGE_MODE_EMBED_AS_UNCOMPRESSED
	var kod := dokument.append_from_file(argumenty[0], stan)
	if kod != OK:
		printerr("nie wczytano ", argumenty[0], ": ", error_string(kod))
		quit(1)
		return
	# W trybie --headless serwer renderowania jest atrapą, więc wierzchołki czytamy z ImporterMesh (pamięć CPU).
	var wierzcholki := 0
	var obwiednia := AABB()
	var pierwszy := true
	for gltf_siatka in stan.get_meshes():
		var siatka: ImporterMesh = gltf_siatka.mesh
		for p in siatka.get_surface_count():
			var punkty: PackedVector3Array = siatka.get_surface_arrays(p)[Mesh.ARRAY_VERTEX]
			wierzcholki += punkty.size()
			for v in punkty:
				if pierwszy:
					obwiednia = AABB(v, Vector3.ZERO)
					pierwszy = false
				else:
					obwiednia = obwiednia.expand(v)
	print("siatki: ", stan.get_meshes().size(), " materiały: ", stan.get_materials().size(), " tekstury: ", stan.get_textures().size())
	print("wierzchołki: ", wierzcholki, " obwiednia siatek: ", obwiednia.size.snappedf(0.01))
	print("animacje: ", stan.get_animations().size(), " węzły: ", stan.get_nodes().size())
	quit()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/model-info.gd`
