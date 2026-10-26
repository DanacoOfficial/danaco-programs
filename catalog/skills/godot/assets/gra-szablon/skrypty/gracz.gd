# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/gra-szablon/skrypty/gracz.gd
class_name Gracz
extends CharacterBody2D

@export var predkosc: float = 300.0
@export var przyspieszenie: float = 2400.0
@export var obszar: Rect2 = Rect2(60, 130, 1160, 530)

const PROMIEN := 14.0
const KOLOR_CIALA := Color("ffb347")
const KOLOR_RDZENIA := Color("fff3d6")


func _physics_process(delta: float) -> void:
	var kierunek := Input.get_vector("ruch_lewo", "ruch_prawo", "ruch_gora", "ruch_dol")
	velocity = velocity.move_toward(kierunek * predkosc, przyspieszenie * delta)
	move_and_slide()
	position = position.clamp(obszar.position, obszar.end)


func _draw() -> void:
	draw_circle(Vector2.ZERO, PROMIEN, KOLOR_CIALA)
	draw_circle(Vector2.ZERO, PROMIEN * 0.5, KOLOR_RDZENIA)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/gra-szablon/skrypty/gracz.gd`
