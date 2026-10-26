# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/gra-szablon/skrypty/plansza.gd
extends Node2D

const SCENA_ISKRY: PackedScene = preload("res://sceny/iskra.tscn")
const OBSZAR := Rect2(60, 130, 1160, 530)
const MAKS_ISKIER := 6
const KOLOR_SIATKI := Color(0.16, 0.2, 0.33, 0.55)
const ODSTEP_SIATKI := 80

@export var ziarno: int = 20261010

var stan := StanGry.new()
var _losowanie := RandomNumberGenerator.new()

@onready var gracz: Gracz = $Gracz
@onready var iskry: Node2D = $Iskry
@onready var hud: Hud = $Hud
@onready var rozstawianie: Timer = $Rozstawianie


func _ready() -> void:
	_losowanie.seed = ziarno
	gracz.obszar = OBSZAR
	stan.wynik_zmieniony.connect(hud.pokaz_wynik)
	stan.czas_zmieniony.connect(hud.pokaz_czas)
	stan.koniec.connect(_przy_koncu)
	hud.ponow.connect(get_tree().reload_current_scene)
	rozstawianie.timeout.connect(_dodaj_iskre)
	hud.pokaz_wynik(stan.wynik, stan.mnoznik)
	hud.pokaz_czas(stan.pozostalo)
	for _i in 3:
		_dodaj_iskre()


func _process(delta: float) -> void:
	stan.uplyw(delta)


func _dodaj_iskre() -> void:
	if not stan.trwa or iskry.get_child_count() >= MAKS_ISKIER:
		return
	var iskra: Iskra = SCENA_ISKRY.instantiate()
	iskra.position = GeneratorIskier.pozycja(_losowanie, OBSZAR, gracz.position, 140.0)
	iskra.zebrana.connect(stan.zbierz)
	iskry.add_child(iskra)


func _przy_koncu(wynik: int) -> void:
	rozstawianie.stop()
	gracz.set_physics_process(false)
	hud.pokaz_koniec(wynik)


func _draw() -> void:
	var prostokat := get_viewport_rect()
	for x in range(0, int(prostokat.size.x) + 1, ODSTEP_SIATKI):
		draw_line(Vector2(x, 0), Vector2(x, prostokat.size.y), KOLOR_SIATKI, 1.0)
	for y in range(0, int(prostokat.size.y) + 1, ODSTEP_SIATKI):
		draw_line(Vector2(0, y), Vector2(prostokat.size.x, y), KOLOR_SIATKI, 1.0)
	draw_rect(OBSZAR, Color("2b3a63"), false, 2.0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/gra-szablon/skrypty/plansza.gd`
