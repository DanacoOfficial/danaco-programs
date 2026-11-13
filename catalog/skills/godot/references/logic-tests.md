---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/logic-tests.md
temat: "Testy logiki gry z kodem wyjścia: wzorce, determinizm, sceny, CI"
---

# Testy logiki gry z kodem wyjścia

Kiedy czytać ten plik: gdy dodajesz zasadę gry (punkty, czas, kolizja z regułą, rozmieszczenie) albo przed oddaniem
projektu. Test z kodem wyjścia to jedyny dowód, że zasady działają: zrzut pokazuje wygląd, nie wynik punktacji.
Szkielet testu i polecenia podstawowe są w `SKILL.md` (przepis „Testy logiki z kodem wyjścia dla CI”) i `gdscript-patterns.md`; tu wzorce dla gier.

## Spis treści

1. Uruchomienie: `scripts/testy.sh`
2. Struktura skryptu testowego
3. Determinizm: czas i losowość
4. Co testować
5. Test sceny z wejściem
6. Zęby testów
7. CI

## 1. Uruchomienie: `scripts/testy.sh`

```bash
cd projekt && bash $SKILL_DIR/scripts/testy.sh          # domyślnie testy/testy.gd
```

Skrypt robi trzy rzeczy w stałej kolejności: `--import` (rejestr `class_name`, bez niego `Identifier "Koszyk" not declared`),
`--check-only` dla każdego `.gd` w projekcie (błąd składni daje kod 1 i listę plików; przy `untyped_declaration=2` także
brak typów), skrypt testowy z `quit(1)` przy nieudanym teście. Kod 124 oznacza zawieszenie (brak `quit()`).

## 2. Struktura skryptu testowego

```gdscript
extends SceneTree

var bledy: int = 0

func sprawdz(nazwa: String, warunek: bool) -> void:
	print(("OK    " if warunek else "BŁĄD  ") + nazwa)
	if not warunek:
		bledy += 1

func _init() -> void:
	test_serii_mnoznika()
	await test_ruchu_gracza()
	print("wynik: ", bledy, " błędów")
	quit(1 if bledy > 0 else 0)
```

Jeden test = jedna funkcja = jedna zasada; nazwa wypisana przy `OK`/`BŁĄD` mówi, co się zepsuło bez czytania kodu.

## 3. Determinizm: czas i losowość

- **Czas**: logika przyjmuje `dt` jawnie (`stan.uplyw(0.5)`), nie czyta zegara. Test „seria wygasa po 1,6 s” to dwie linie.
- **Losowość**: `RandomNumberGenerator` z `seed = 12345` w testach i `@export var ziarno` w grze. Ten sam ziarno daje tę samą
  sekwencję, więc test nie jest raz zielony, raz czerwony. Testy właściwości (200 losowań) sprawdzają niezmiennik
  („zawsze w obszarze”, „zawsze dalej niż 140 px od gracza”), nie konkretną wartość.
- Liczby zmiennoprzecinkowe: `is_equal_approx`, kwoty `snappedf(x, 0.01)`.

## 4. Co testować

| Zasada | Przykład testu | Błąd, który łapie |
|---|---|---|
| punktacja i mnożnik | 3 zbiórki co 0,5 s dają 10 + 20 + 30 | mnożnik liczony przed dodaniem punktów |
| wygaszanie serii | przerwa dłuższa niż okno resetuje mnożnik | mnożnik rośnie bez końca |
| koniec rundy | po 45 s sygnał `koniec` z wynikiem; po nim punkty nie rosną | podwójne zakończenie, punkty po końcu |
| rozmieszczenie | 200 losowań w obszarze i poza strefą wokół gracza | obiekt pod graczem w chwili pojawienia się |
| wczytanie scen | każda scena instancjonuje się bez `null` | literówka w ścieżce, błąd parsowania `.tscn` |
| wejście | akcja wciśnięta przesuwa gracza w odpowiednią stronę | zła nazwa akcji, brak wpisu w mapie wejścia |

## 5. Test sceny z wejściem

Scena nie potrzebuje okna: dodaj ją do `root`, wciśnij akcję i odczekaj kroki fizyki.

```gdscript
func test_ruchu_gracza() -> void:
	var gracz: Gracz = (load("res://sceny/gracz.tscn") as PackedScene).instantiate()
	root.add_child(gracz)
	gracz.position = Vector2(300, 300)
	Input.action_press("ruch_prawo")
	for _i in 12:
		await physics_frame
	Input.action_release("ruch_prawo")
	sprawdz("gracz porusza się w prawo", gracz.position.x > 300.0)
	gracz.free()
```

`_init()` wywołuje taki test przez `await`, a `quit()` stoi dopiero po nim. Nie testuj liczby klatek na sekundę ani
wyglądu (serwer bez GPU, renderer programowy).

## 6. Zęby testów

Test, który nie potrafi zawieść, nie dowodzi niczego. Po napisaniu testu **zepsuj zasadę celowo** (np. zmień `+ 1` na `+ 0`
w mnożniku) i sprawdź, że kod wyjścia jest 1; potem cofnij zmianę. Nie zmieniaj testu tak, by przechodził, zamiast naprawić kod.

## 7. CI

Kod wyjścia 0 albo 1 wystarcza dowolnemu CI: `bash scripts/testy.sh` w kroku budowy, eksport dopiero po zielonych
testach. Limit czasu na krok (`LIMIT=60`) chroni przed zawieszeniem przy braku `quit()`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/logic-tests.md`
