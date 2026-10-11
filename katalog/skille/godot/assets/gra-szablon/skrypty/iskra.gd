# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/gra-szablon/skrypty/iskra.gd
class_name Iskra
extends Area2D

signal zebrana(wartosc: int)
signal zgasla

@export var wartosc: int = 10
@export var czas_zycia: float = 6.0

const KOLOR := Color("4fd1c5")
const PROMIEN := 14.0

var _wiek: float = 0.0


func _ready() -> void:
	body_entered.connect(_przy_wejsciu)


func _process(delta: float) -> void:
	_wiek += delta
	if _wiek >= czas_zycia:
		zgasla.emit()
		queue_free()
		return
	var zostalo := 1.0 - _wiek / czas_zycia
	modulate.a = 1.0 if zostalo > 0.25 else 0.4 + 0.6 * absf(sin(_wiek * 14.0))
	queue_redraw()


func _draw() -> void:
	var zostalo := 1.0 - _wiek / czas_zycia
	var rombu := PackedVector2Array([
		Vector2(0, -PROMIEN), Vector2(PROMIEN * 0.7, 0),
		Vector2(0, PROMIEN), Vector2(-PROMIEN * 0.7, 0)])
	draw_colored_polygon(rombu, KOLOR)
	draw_arc(Vector2.ZERO, PROMIEN + 8.0, -PI / 2.0, -PI / 2.0 + TAU * zostalo, 32, KOLOR, 2.0, true)


func _przy_wejsciu(cialo: Node2D) -> void:
	if cialo is Gracz:
		zebrana.emit(wartosc)
		queue_free()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/gra-szablon/skrypty/iskra.gd`
