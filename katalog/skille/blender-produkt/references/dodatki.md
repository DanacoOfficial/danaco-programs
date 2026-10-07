---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/dodatki.md
temat: "17 rozszerzeń Blendera: identyfikatory, przeznaczenie, sprawdzone wywołania i ograniczenia"
---

# Dodatki programu blender-produkt

## Kiedy czytać ten plik

Czytaj go, gdy potrzebujesz konkretnego operatora z któregoś z 17 rozszerzeń, gdy operator zgłasza błąd
albo gdy nie wiesz, które rozszerzenie rozwiązuje zadanie. Stan opisano po naprawie z 02.10.2026.

## Stan dostępności

Wszystkie 17 rozszerzeń włącza się bez błędu. Sprawdzano to pętlą `addon_utils.enable` po katalogu
`extensions/system`, a wynik to `OK 17`. Do 01.10.2026 dwa rozszerzenia, `print3d_toolbox` i `BAM`, padały na
`PermissionError`, ponieważ przy imporcie zapisywały plik we własnym katalogu, który jest tylko do odczytu.
Poprawiono to 02.10.2026: zapis owinięto w `try/except OSError`. Rozszerzenie BAM trzyma presety
użytkownika w katalogu `~/.config/blender/5.2/config/BAM/presets`.

Identyfikator rozszerzenia w poleceniach to `bl_ext.system.<identyfikator>`, na przykład
`bl_ext.system.light_it_up`.

## Tabela rozszerzeń

| Identyfikator | Do czego | Wywołanie (sprawdzone) |
|---|---|---|
| `light_it_up` | rigi światła portretowego | `bpy.ops.light_it_up.split_light()` tworzy 2 światła w czasie krótszym niż 0,01 s |
| `Quick_Studio_Light`, `rolllux` | szybkie zestawy świateł | operatory `lighting_gadgets.*` i `wm.rolllux_generate`; nie testowano głębiej |
| `add_camera_rigs` | rig kamery (dolly, crane) | `bpy.ops.object.build_camera_rig()` |
| `camera_aspect_ratio_guides` | prowadnice kadru | `bpy.ops.camera_guides.add_guide()`; wymaga aktywnej kamery |
| `turntable_camera` | kamera obrotowa | panele UI na `OBJECT_PG_turntable`; programowo prościej animować obrót produktu |
| `ambientcg_material_importer` | materiał PBR z ambientcg.com (CC0, sieć) | właściwości sceny i `bpy.ops.material.fetch_and_create()` |
| `bas_relief` | płaskorzeźba z obrazu | `basrelief.create_depth_map`, potem `basrelief.run_bas_relief` |
| `BAM_Decalit` | naklejki i etykiety na siatce | `bam_decalit.create_decal_collection`, potem `bam_decalit.add_decal` |
| `BAM` | AutoMat: materiał z kompletu tekstur | operatory `bam.*` |
| `print3d_toolbox` | kontrola siatki do druku 3D | `bpy.ops.mesh.print3d_check_all()` i raport |
| `add_std_paper_size`, `printing_helper` | formaty papieru, presety wydruku | `bpy.ops.mesh.add_paper_mesh()`; `render.set_preset` wymaga argumentu `preset` |
| `k_tools_render_preset_manager` | presety renderu | `render_preset.load_default()`; na czystym starcie jest 0 presetów |
| `amaranth` | narzędzia pomocnicze | na przykład `bpy.ops.mesh.make_symmetric()` bez argumentów; `direction=` daje `TypeError` |
| `export_render_as_dng` | DNG z renderu | nie działa w trybie `-b`: czyta `context.space_data` edytora obrazu; zapisuj EXR lub PNG |
| `BL_FastStart` | `moov` na początek MP4 po renderze | ustawienie w preferencjach dodatku, nie operator |

Tabela ma 15 wierszy, bo dwa wiersze opisują po dwa rozszerzenia (`Quick_Studio_Light` i `rolllux`,
`add_std_paper_size` i `printing_helper`); razem to 17 rozszerzeń.

## Zasada wywoływania operatorów

Nie zgaduj nazw parametrów operatora. Wywołaj go bez argumentów. Gdy coś nie działa, szukaj w źródle
rozszerzenia: wyszukaj w plikach `.py` katalogu `extensions/system/<identyfikator>` frazy
`context.scene.` oraz `bpy.props`. Rozszerzenia pisane najpierw jako panel interfejsu często czytają
konfigurację z właściwości sceny, a nie z parametrów operatora. Przykład: `ambientcg_material_importer`
czyta nazwę materiału, rozdzielczość i format z `sc.ambientcg_material_name`, `sc.ambientcg_resolution`
i `sc.ambientcg_format`, a operator `fetch_and_create` nie przyjmuje argumentów.

Typowe błędy z tabeli:

| Komunikat lub skutek | Przyczyna | Co zrobić |
|---|---|---|
| operator nie istnieje | rozszerzenie nie włączone | `--addons bl_ext.system.<id>` albo `addon_utils.enable(..., default_set=True, persistent=False)` |
| `TypeError` przy `make_symmetric` | podano `direction=` | wywołaj bez argumentów |
| odmowa `render.set_preset` | brak argumentu `preset` | podaj `preset` |
| brak wyniku z `camera_guides.add_guide` | brak aktywnej kamery | ustaw `sc.camera` i aktywny obiekt kamery |
| `export_render_as_dng` kończy się błędem | brak edytora obrazu w trybie `-b` | zapisz EXR lub PNG |

## Opis wybranych rozszerzeń

### light_it_up

Tworzy światła portretowe. `split_light` buduje dwa światła skierowane na aktywny obiekt. Nie ma
wypełnienia, więc kontrast jest wysoki. Do packshotu sklepowego użyj raczej trzech świateł ze skryptu
`scena-produkt.py` (uzasadnienie w `references/swiatlo-tlo-kadr.md`).

### add_camera_rigs i camera_aspect_ratio_guides

`build_camera_rig` buduje rig kamery typu dolly lub crane, przydatny, gdy kamera ma jechać po torze w
animacji. `camera_guides.add_guide` dodaje prowadnice kadru, ale wymaga aktywnej kamery. Do zwykłego
packshotu nie są potrzebne: skrypt ustawia kamerę z ograniczeniem `TRACK_TO`.

### turntable_camera

Dodatek ma panele w interfejsie (grupa właściwości `OBJECT_PG_turntable`). W skrypcie bez okna prościej
animować obrót produktu kluczami `rotation_euler` niż konfigurować panele; sposób pokazuje
`references/scenariusze-pracy.md`.

### ambientcg_material_importer

Pobiera materiał PBR z ambientcg.com na licencji CC0 i wymaga sieci. Czas jednego pobrania z utworzeniem
materiału wyniósł 1,7 s. Do blatu pod produkt wystarcza rozdzielczość 1K; 2K lub 4K tylko przy
zbliżeniach. Bez sieci używaj lokalnej kopii `zasoby/3d/ambientcg`.

### bas_relief i BAM_Decalit

`bas_relief` tworzy płaskorzeźbę z obrazu w dwóch krokach: mapa głębi, potem właściwe tłoczenie. Ścieżka
sprawdzona jest tylko do poziomu włączenia dodatku. `BAM_Decalit` zakłada kolekcję naklejek
(`create_decal_collection`) i dodaje naklejkę (`add_decal`). `BAM` (AutoMat) buduje materiał z kompletu
tekstur i trzyma presety w katalogu konfiguracji użytkownika, jak wyżej.

### print3d_toolbox

Sprawdza siatkę pod kątem druku 3D. Sposób użycia i wynik wzorcowy dla małpki Suzanne: `SKILL.md`,
przepis 4, oraz `references/scenariusze-pracy.md`.

### add_std_paper_size, printing_helper, k_tools_render_preset_manager

`add_paper_mesh` dodaje siatkę o standardowym formacie papieru. `printing_helper` dostarcza presety
wydruku. Menedżer presetów renderu na czystym starcie nie ma żadnych presetów (`load_default` ładuje 0),
więc nie licz na gotowy preset po `--factory-startup`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/dodatki.md`
