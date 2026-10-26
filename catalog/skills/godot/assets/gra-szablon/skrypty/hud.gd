# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/gra-szablon/skrypty/hud.gd
class_name Hud
extends CanvasLayer

signal ponow

@onready var etykieta_wynik: Label = %Wynik
@onready var etykieta_mnoznik: Label = %Mnoznik
@onready var etykieta_czas: Label = %Czas
@onready var panel_konca: PanelContainer = %PanelKonca
@onready var etykieta_koniec: Label = %WynikKoncowy
@onready var przycisk_ponow: Button = %Ponow


func _ready() -> void:
	przycisk_ponow.pressed.connect(ponow.emit)
	panel_konca.visible = false


func pokaz_wynik(wynik: int, mnoznik: int) -> void:
	etykieta_wynik.text = "%d" % wynik
	etykieta_mnoznik.text = "x%d" % mnoznik
	etykieta_mnoznik.modulate.a = 1.0 if mnoznik > 1 else 0.35


func pokaz_czas(pozostalo: float) -> void:
	etykieta_czas.text = "%d s" % ceili(pozostalo)


func pokaz_koniec(wynik: int) -> void:
	etykieta_koniec.text = "Wynik: %d" % wynik
	panel_konca.visible = true
	przycisk_ponow.grab_focus()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/gra-szablon/skrypty/hud.gd`
