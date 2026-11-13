---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/tscn-scenes-as-text.md
temat: "Sceny .tscn i zasoby .tres pisane tekstowo: format, układ, weryfikacja"
---

# Sceny `.tscn` i zasoby `.tres` pisane tekstowo

Kiedy czytać ten plik: gdy tworzysz lub zmieniasz scenę, motyw albo zasób bez edytora graficznego. Pliki Godot są
tekstem o stałej gramatyce; model, który pisze je z pamięci, myli kolejność sekcji, ścieżki rodzica i identyfikatory,
a błąd wychodzi dopiero przy uruchomieniu (`Parse Error ... at: _parse_node_tag`). Wzorce do skopiowania leżą w
`assets/gra-szablon/sceny/` i `assets/gra-szablon/motyw.tres`.

## Spis treści

1. Gramatyka pliku sceny
2. Ścieżki rodzica, instancje, nazwy unikalne
3. Układ interfejsu: `layout_mode` i kotwice
4. Zasoby wbudowane i zewnętrzne
5. Motyw `.tres`
6. Sygnały w pliku sceny
7. Weryfikacja sceny bez edytora

## 1. Gramatyka pliku sceny

```
[gd_scene format=3]                                  nagłówek; load_steps i uid można pominąć

[ext_resource type="Script" path="res://skrypty/gracz.gd" id="1"]
[sub_resource type="CircleShape2D" id="ksztalt"]     zasoby wbudowane przed węzłami
radius = 14.0

[node name="Gracz" type="CharacterBody2D"]           pierwszy węzeł: korzeń, bez parent
script = ExtResource("1")

[node name="Ksztalt" type="CollisionShape2D" parent="."]   dziecko korzenia: parent="."
shape = SubResource("ksztalt")
```

Kolejność: nagłówek, `ext_resource`, `sub_resource` (zasób użyty musi być zdefiniowany wcześniej niż jego użycie,
także w innym `sub_resource`), węzły od korzenia w dół, potem `[connection]`. Wartości są literałami Godot:
`Vector2(640, 400)`, `Color(1, 0.7, 0.28, 1)`, `PackedFloat32Array(0, 1)`, `NodePath("../X")`, ciągi w cudzysłowie
(UTF-8, polskie znaki dozwolone). Identyfikatory zasobów są dowolnymi ciągami, ale w obrębie pliku unikalnymi.

## 2. Ścieżki rodzica, instancje, nazwy unikalne

- `parent="."` to korzeń; dla głębszych: `parent="Korzen/Margines"` (ścieżka od korzenia, bez nazwy korzenia).
  Rodzic musi być zapisany w pliku wcześniej niż dziecko.
- Instancja innej sceny: `[node name="Hud" parent="." instance=ExtResource("3")]` (bez `type`); pod spodem możesz
  nadpisać właściwości (`position = ...`).
- `unique_name_in_owner = true` w węźle pozwala w skrypcie pisać `%Wynik` zamiast długiej ścieżki
  (`@onready var etykieta: Label = %Wynik`). Ścieżki z napisów (`$Korzen/Margines/Pasek/Lewa/Wynik`) pękają przy
  każdej zmianie układu; `%` nie. Nazwa unikalna obowiązuje w obrębie sceny, w której została zapisana.

## 3. Układ interfejsu: `layout_mode` i kotwice

Dla węzłów `Control` plik trzyma `layout_mode`: `0` pozycja bezwzględna, `1` kotwice, `2` pod kontenerem, `3` korzeń bez
rodzica-kontenera. Wartości `anchors_preset` używane najczęściej: `15` pełny ekran, `10` górny pasek, `8` środek,
`7` dolny środek. Zasady:

1. **Kontenery zamiast współrzędnych.** `MarginContainer` > `HBoxContainer` > `VBoxContainer` > `Label`: układ
   rozciąga się z oknem i nie wymaga liczenia pikseli. `size_flags_horizontal = 3` rozciąga dziecko (równe kolumny:
   trzy dzieci z flagą 3 dzielą szerokość po równo; lewa kolumna wyrównana w lewo, prawa `horizontal_alignment = 2`).
2. Korzeń interfejsu pełnoekranowy (`anchors_preset = 15`, `mouse_filter = 2`, żeby nie zasłaniał myszy planszy).
3. Panel w środku ekranu: `CenterContainer` pełnoekranowy z jednym `PanelContainer`.
4. W projekcie `window/stretch/mode="canvas_items"` i `aspect="keep"`: ta sama scena działa w każdym oknie,
   a układ liczysz w rozdzielczości bazowej.

## 4. Zasoby wbudowane i zewnętrzne

Mały zasób (kształt kolizji, gradient, materiał) jako `sub_resource` w scenie; zasób współdzielony (motyw, dane
fali) jako osobny `.tres`. Przykłady zweryfikowane w szablonie: `GradientTexture2D` z `Gradient` (radialna poświata:
`fill = 1`, `fill_from`, `fill_to`), `CanvasItemMaterial` z `blend_mode = 1` (dodawanie, czyli światło),
`CircleShape2D`. Nazwy właściwości sprawdzaj w zrzucie API: `godot --headless --dump-extension-api`.

## 5. Motyw `.tres`

Jeden motyw w `project.godot` (`[gui] theme/custom="res://motyw.tres"`) stylizuje cały interfejs; własności węzła
(`theme_override_*`) zostawiasz na wyjątki (rozmiar bohatera, kolor wyniku). W motywie: krój
(`default_font`), rozmiar domyślny, kolory `Label`, `StyleBoxFlat` panelu (tło z lekką przezroczystością, obrys
1 px, promień 14 px, wewnętrzne marginesy 32–40 px) i przycisku w stanach `normal`, `hover`, `pressed`, `focus`.
Styl fokusu jest obowiązkowy: bez niego nawigacja klawiaturą jest niewidoczna. Klucze: `Button/styles/focus`,
`Button/colors/font_hover_color`, `PanelContainer/styles/panel`, `Label/colors/font_color`.

## 6. Sygnały w pliku sceny

Połączenie można zapisać w scenie (`[connection signal="pressed" from="Ponow" to="." method="_na_ponow"]`, na końcu
pliku), ale czytelniejsze i odporne na przemianowanie jest `przycisk.pressed.connect(ponow.emit)` w `_ready()`
skryptu: połączenie widać obok kodu i testuje się je bez sceny. W szablonie wszystkie połączenia są w kodzie.

## 7. Weryfikacja sceny bez edytora

1. `godot --headless --path . --import` przy każdej zmianie zasobów (rejestr klas, pliki `.uid`).
2. Test wczytania: `(load("res://sceny/plansza.tscn") as PackedScene).instantiate()` nie zwraca `null`
   (szablon: `test_wczytania_scen` w `testy/testy.gd`).
3. Błędy składni pliku sceny: komunikat z numerem wiersza i `_parse_node_tag`; popraw wiersz i powtórz.
4. Zrzut sceny (`scripts/zrzut-sekwencji.sh`) obejrzany: układ, który ładuje się bez błędu, nadal może być krzywy.
5. Instancję sceny w teście zwalniaj `free()`, jeśli nie trafiła do drzewa; w drzewie `queue_free()`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/tscn-scenes-as-text.md`
