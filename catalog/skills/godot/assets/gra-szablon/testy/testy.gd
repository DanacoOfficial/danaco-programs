# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: assets/gra-szablon/testy/testy.gd
extends SceneTree

var bledy: int = 0


func sprawdz(nazwa: String, warunek: bool) -> void:
	print(("OK    " if warunek else "BŁĄD  ") + nazwa)
	if not warunek:
		bledy += 1


func _init() -> void:
	test_serii_mnoznika()
	test_wygasniecia_serii()
	test_konca_rundy()
	test_rozmieszczenia()
	test_wczytania_scen()
	await test_ruchu_gracza()
	print("wynik: ", bledy, " błędów")
	quit(1 if bledy > 0 else 0)


func test_serii_mnoznika() -> void:
	var stan := StanGry.new()
	stan.zbierz(10)
	stan.uplyw(0.5)
	stan.zbierz(10)
	stan.uplyw(0.5)
	stan.zbierz(10)
	sprawdz("seria: 10 + 20 + 30", stan.wynik == 60 and stan.mnoznik == 3)


func test_wygasniecia_serii() -> void:
	var stan := StanGry.new()
	stan.zbierz(10)
	stan.uplyw(StanGry.OKNO_SERII + 0.1)
	sprawdz("mnożnik wraca do 1 po przerwie", stan.mnoznik == 1)
	stan.zbierz(10)
	sprawdz("po przerwie seria zaczyna od nowa", stan.wynik == 20)


func test_konca_rundy() -> void:
	var stan := StanGry.new()
	var wynik_koncowy := [-1]
	stan.koniec.connect(func(w: int) -> void: wynik_koncowy[0] = w)
	stan.zbierz(50)
	stan.uplyw(StanGry.CZAS_RUNDY + 1.0)
	stan.zbierz(50)
	sprawdz("koniec rundy zgłasza wynik", wynik_koncowy[0] == 50)
	sprawdz("po końcu punkty nie rosną", stan.wynik == 50 and not stan.trwa)


func test_rozmieszczenia() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 12345
	var obszar := Rect2(60, 130, 1160, 530)
	var gracz := Vector2(640, 400)
	var wszystkie_w_obszarze := true
	var wszystkie_z_dala := true
	for _i in 200:
		var p := GeneratorIskier.pozycja(rng, obszar, gracz, 140.0)
		wszystkie_w_obszarze = wszystkie_w_obszarze and obszar.has_point(p)
		wszystkie_z_dala = wszystkie_z_dala and p.distance_to(gracz) >= 140.0
	sprawdz("iskry w obszarze planszy", wszystkie_w_obszarze)
	sprawdz("iskry nie pojawiają się pod graczem", wszystkie_z_dala)


func test_wczytania_scen() -> void:
	for sciezka: String in ["res://sceny/plansza.tscn", "res://sceny/gracz.tscn", "res://sceny/iskra.tscn", "res://sceny/hud.tscn"]:
		var scena: PackedScene = load(sciezka)
		var korzen: Node = scena.instantiate() if scena != null else null
		sprawdz("scena wczytuje się: " + sciezka, korzen != null)
		if korzen != null:
			korzen.free()


func test_ruchu_gracza() -> void:
	var gracz: Gracz = (load("res://sceny/gracz.tscn") as PackedScene).instantiate()
	root.add_child(gracz)
	gracz.position = Vector2(300, 300)
	Input.action_press("ruch_prawo")
	for _i in 12:
		await physics_frame
	Input.action_release("ruch_prawo")
	sprawdz("gracz porusza się w prawo po wciśnięciu akcji", gracz.position.x > 300.0 and is_equal_approx(gracz.position.y, 300.0))
	gracz.free()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `assets/gra-szablon/testy/testy.gd`
