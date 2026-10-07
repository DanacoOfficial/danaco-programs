extends SceneTree
func _init():
	await process_frame
	await process_frame
	var img = get_root().get_texture().get_image()
	img.save_png("res://zrzut.png")
	print("zapisano zrzut, rozmiar pliku:")
	quit()
