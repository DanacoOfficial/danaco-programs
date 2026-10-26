# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/gra-szablon/skrypty/stan_gry.gd
class_name StanGry
extends RefCounted

signal wynik_zmieniony(wynik: int, mnoznik: int)
signal czas_zmieniony(pozostalo: float)
signal koniec(wynik: int)

const CZAS_RUNDY := 45.0
const OKNO_SERII := 1.6
const MAKS_MNOZNIK := 5

var wynik: int = 0
var mnoznik: int = 1
var pozostalo: float = CZAS_RUNDY
var trwa: bool = true
var _od_ostatniej: float = INF


func zbierz(wartosc: int) -> void:
	if not trwa:
		return
	if _od_ostatniej <= OKNO_SERII:
		mnoznik = mini(mnoznik + 1, MAKS_MNOZNIK)
	else:
		mnoznik = 1
	_od_ostatniej = 0.0
	wynik += wartosc * mnoznik
	wynik_zmieniony.emit(wynik, mnoznik)


func uplyw(dt: float) -> void:
	if not trwa:
		return
	pozostalo = maxf(pozostalo - dt, 0.0)
	_od_ostatniej += dt
	if mnoznik != 1 and _od_ostatniej > OKNO_SERII:
		mnoznik = 1
		wynik_zmieniony.emit(wynik, mnoznik)
	czas_zmieniony.emit(pozostalo)
	if pozostalo <= 0.0:
		trwa = false
		koniec.emit(wynik)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/gra-szablon/skrypty/stan_gry.gd`
