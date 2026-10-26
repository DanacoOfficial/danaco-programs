# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/gra-szablon/skrypty/generator_iskier.gd
class_name GeneratorIskier
extends RefCounted

const PROBY := 24


static func pozycja(rng: RandomNumberGenerator, obszar: Rect2, unikaj: Vector2, min_dystans: float) -> Vector2:
	var kandydat := Vector2.ZERO
	for _i in PROBY:
		kandydat = Vector2(
			rng.randf_range(obszar.position.x, obszar.end.x),
			rng.randf_range(obszar.position.y, obszar.end.y))
		if kandydat.distance_to(unikaj) >= min_dystans:
			return kandydat
	return kandydat

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/gra-szablon/skrypty/generator_iskier.gd`
