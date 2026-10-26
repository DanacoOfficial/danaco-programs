# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/projekt-testy/logika.gd
class_name Koszyk
extends RefCounted

var pozycje: Array = []

func dodaj(cena: float, ilosc: int) -> void:
	pozycje.append({"cena": cena, "ilosc": ilosc})

func suma() -> float:
	var s := 0.0
	for p in pozycje:
		s += p.cena * p.ilosc
	return snappedf(s, 0.01)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/projekt-testy/logika.gd`
