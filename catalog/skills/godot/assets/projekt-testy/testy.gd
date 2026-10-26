# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/projekt-testy/testy.gd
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

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/projekt-testy/testy.gd`
