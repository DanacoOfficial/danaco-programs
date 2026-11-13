---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/typed-gdscript.md
temat: "GDScript z typowaniem: styl, sygnały, zasoby, podział logiki i węzłów"
---

# GDScript z typowaniem: styl, sygnały, zasoby, podział logiki i węzłów

Kiedy czytać ten plik: gdy piszesz skrypty gry. Ten plik uczy stylu i architektury; tryby uruchomienia, cykl życia
procesu i przepisy skryptów narzędziowych są w `gdscript-patterns.md`. Model piszący GDScript z pamięci miesza składnię
Godot 3 i 4 (`export var`, `onready`, `yield`, `connect("sygnał", self, "metoda")`), pomija typy i wkłada całą
logikę do węzłów, więc nic nie da się przetestować bez sceny.

## Spis treści

1. Typowanie jako kontrola jakości
2. Styl i nazwy
3. Sygnały
4. Podział: logika, węzły, interfejs
5. Zasoby własne (`Resource`)
6. Pułapki składni
7. Dwa tryby czasu: `_process` i `_physics_process`

## 1. Typowanie jako kontrola jakości

Typy łapią błędy przed uruchomieniem i dają podpowiedzi. Włącz je jako błąd w `project.godot`:

```
[debug]
gdscript/warnings/untyped_declaration=2
```

Wartość `2` to błąd: `var x = 5` i funkcja bez `-> void` nie przejdą `--check-only`
(`Variable "x" has no static type. (Warning treated as error.)`). Wymagania wtedy: zmienne `var x: int` albo `var x := 5`;
parametry z typem; zwracany typ każdej funkcji i lambdy (`func(w: int) -> void: ...`); zmienna pętli nad tablicą
`for s: String in [...]` (pętla po `range` i liczbie typuje się sama). Szablon przechodzi tę kontrolę w całości,
`scripts/testy.sh` sprawdza składnię każdego `.gd` przed testami.

## 2. Styl i nazwy

- Wcięcia tabulatorami, nazwy plików i zmiennych `snake_case`, klasy `PascalCase`, stałe `WIELKIE_LITERY`.
  Jeden język identyfikatorów w projekcie (w szablonie polski bez polskich znaków: `stan_gry.gd`, `zbierz`).
- `class_name Gracz` dla klas używanych w innych plikach (po zmianie: `--import`). `extends` w osobnym wierszu.
- `@export var predkosc: float = 300.0` dla wartości strojonych w scenie; `@onready var etykieta: Label = %Wynik`
  dla węzłów; `const SCENA: PackedScene = preload("res://sceny/iskra.tscn")` dla zasobów znanych w czasie kompilacji.
- Liczby strojone (prędkość, czas życia, rozmiar obszaru) to `@export` albo `const` na górze pliku, nie wartości
  rozsiane w ciele funkcji.
- Typowane tablice: `Array[Vector2]`, `PackedVector2Array` dla wielu punktów.

## 3. Sygnały

`signal wynik_zmieniony(wynik: int, mnoznik: int)` z typami parametrów. Zasada **„wołaj w dół, sygnalizuj w górę”**:
rodzic zna dzieci i wywołuje ich metody; dziecko niczego nie wie o rodzicu i zgłasza zdarzenie sygnałem. Podłączenia
w `_ready()` rodzica: `iskra.zebrana.connect(stan.zbierz)` (ten sam typ parametru po obu stronach). Sygnał bez
odbiorcy jest dozwolony, więc scenę da się uruchomić osobno. Wzorzec jednorazowy: `await stan.koniec`.
Lambdy w sygnałach przechwytują wartości, nie zmienne: licznik w teście trzymaj w tablicy (`var licznik := [0]`).

## 4. Podział: logika, węzły, interfejs

| Warstwa | Typ | Zawiera | Testuje się |
|---|---|---|---|
| logika | `RefCounted` z `class_name` | punkty, czas, zasady, rozmieszczenie; sygnały zdarzeń | `testy/testy.gd`, bez sceny, w ułamku sekundy |
| świat | `Node2D`, `CharacterBody2D`, `Area2D` | ruch, kolizje, rysowanie, wiązanie wejścia | test sceny z `Input.action_press` |
| interfejs | `CanvasLayer` + `Control` | wyświetlanie stanu, przyciski; zero reguł | zrzut i obejrzenie |

Szablon: `StanGry` (logika) → `Plansza` (łączy) → `Hud` (pokazuje). `StanGry.uplyw(dt)` liczy czas jawnie, więc test
„po 45 s kończy się runda” trwa mikrosekundy. Funkcje bez stanu (`GeneratorIskier.pozycja`) są `static`.

## 5. Zasoby własne (`Resource`)

Dane do strojenia (fale, poziomy, parametry broni) jako klasa `Resource` z polami `@export`, zapisywana w `.tres`:

```gdscript
class_name DaneFali
extends Resource

@export var nazwa: String = ""
@export var liczba_iskier: int = 3
@export var czas_zycia: float = 6.0
```

`ResourceSaver.save(dane, "res://fala.tres")` i `load("res://fala.tres") as DaneFali` (po `--import`, bo to `class_name`).
Plik `.tres` jest tekstem, więc dane poziomów generujesz skryptem albo piszesz ręcznie, a w grze nie ma tabel
w kodzie. Dane gry zapisywane w trakcie rozgrywki (wynik, ustawienia) idą do JSON w `user://` (`gdscript-patterns.md`, sekcja „Zasoby `.tres`, `.tscn` i JSON w `user://`”).

## 6. Pułapki składni

| Z pamięci (Godot 3) | Godot 4.7 |
|---|---|
| `export var x = 1` | `@export var x: int = 1` |
| `onready var n = $N` | `@onready var n: Node = $N` |
| `yield(get_tree().create_timer(1), "timeout")` | `await get_tree().create_timer(1.0).timeout` |
| `button.connect("pressed", self, "_na_klik")` | `button.pressed.connect(_na_klik)` |
| `KinematicBody2D`, `move_and_slide(v)` | `CharacterBody2D`, `velocity = v; move_and_slide()` |
| `OS.get_ticks_msec()` | `Time.get_ticks_msec()` |
| `rand_range(a, b)` | `randf_range(a, b)` albo `rng.randf_range(a, b)` |
| `get_node("A/B")` | `%B` (nazwa unikalna) albo `$A/B` |

Sprawdzanie nazwy klasy i metody w zrzucie API (`gdscript-patterns.md`, sekcja „Weryfikacja API silnika w zrzucie JSON”) zamiast zgadywania.

## 7. Dwa tryby czasu: `_process` i `_physics_process`

Ruch ciał (`move_and_slide`) w `_physics_process(delta)`; rysowanie, liczniki i interfejs w `_process(delta)`.
Każdą zmianę położenia mnóż przez `delta` (albo użyj `move_and_slide`, który robi to sam), inaczej gra zależy od
liczby klatek. W zrzutach pod Xvfb stały krok (`--fixed-fps 30`) daje powtarzalny czas gry.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/typed-gdscript.md`
