---
skill: blender-system-info-sh
danaco-id: danaco-id-0009
program: blender-system-info.sh
plik: references/minimalne-odtworzenie.md
temat: "Najmniejsza scena odtwarzająca błąd renderu, eksportu lub animacji w Blenderze 5.2.1"
---

# Minimalne odtworzenie błędu

**Kiedy czytać ten plik.** Gdy znane pułapki nie tłumaczą objawu, a zgłoszenie błędu wymaga
sceny, na której twórcy zobaczą problem bez Twoich plików. Opisuje metodę zmniejszania sceny i
gotowe fragmenty dla renderu, eksportu i animacji w wersji 5.2.1.

## Zasada

Odtworzenie jest dobre, gdy: buduje scenę od zera, ma kilka linii, działa na ustawieniach
fabrycznych (`--factory-startup`) i pokazuje błąd przy każdym uruchomieniu. Każdy element,
którego usunięcie nie usuwa błędu, usuń.

## Metoda zmniejszania

1. Zacznij od sceny, w której błąd widać (plik `.blend` albo skrypt).
2. Usuń dodatki i materiały; sprawdź, czy błąd został.
3. Zastąp modele klienta elementami wbudowanymi: kula (`primitive_uv_sphere_add`), sześcian
   (`primitive_cube_add`), małpa (`primitive_monkey_add`).
4. Zmniejsz rozdzielczość (na przykład 160×120) i liczbę próbek (na przykład 8).
5. Zamień silnik na inny i sprawdź, czy błąd zależy od silnika.
6. Zapisz skrypt budujący scenę od zera; sprawdź, że błąd powtarza się po jego uruchomieniu.
7. Zapisz dokładny wiersz poleceń razem z opcjami.

## Render: gotowy skrypt

`$SKILL_DIR/scripts/minimalny-render.py` buduje kulę, światło Area i kamerę, ustawia silnik z
argumentu i renderuje obraz 160×120. Dla Cycles ustawia CPU, 8 próbek i odszumianie.

```bash
blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/minimalny-render.py" -- BLENDER_WORKBENCH "$PWD/wynik.png"
```

Argumenty po `--`: nazwa silnika (`CYCLES`, `BLENDER_EEVEE` albo `BLENDER_WORKBENCH`) i ścieżka
bezwzględna pliku wynikowego. Przy złej liczbie argumentów skrypt kończy się komunikatem, a
`--python-exit-code 1` zamienia to na kod wyjścia różny od zera.

## Eksport: gotowy fragment

Eksport STL siatki wbudowanej:

```python
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_monkey_add()
bpy.ops.wm.stl_export(filepath=sys.argv[sys.argv.index("--") + 1])
```

Eksport GLB z ponownym importem:

```python
bpy.ops.export_scene.gltf(filepath=sciezka, export_format="GLB")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sciezka)
```

Jeśli błąd pojawia się dopiero na modelu klienta, a nie na małpie, to jest dana: napisz, co
różni model (liczba wierzchołków, materiały, modyfikatory) i dołącz najmniejszy model, który
błąd wywołuje, zbudowany od zera.

Operatory 5.x to `wm.stl_export`, `wm.obj_export`, `export_scene.gltf`; stary `export_mesh.stl`
nie istnieje, więc jego brak nie jest błędem programu.

## Animacja: gotowy fragment

Klucze położenia i render sekwencji (zakres 1–3):

```python
o.keyframe_insert("location", frame=1)
o.location.z = 2
o.keyframe_insert("location", frame=3)
scena.frame_start, scena.frame_end = 1, 3
bpy.ops.render.render(animation=True)
```

Dostęp do krzywych w 5.x: `act.layers`, `strips`, `channelbags`, `fcurves`. Kod odwołujący się
do `Action.fcurves` zawodzi w tej wersji i nie jest podstawą zgłoszenia.

Po renderze zlicz pliki klatek: `ls k_*.png | wc -l` powinno dać liczbę klatek zakresu.

## Opis kroków odtworzenia

Wzór opisu:

1. Uruchom `blender` z wierszem poleceń: `blender -b --factory-startup --python-exit-code 1 -P odtworzenie.py -- <argumenty>`.
2. Skrypt `odtworzenie.py` buduje scenę: <opis jednym zdaniem>.
3. Obserwuj: <komunikat błędu, kod wyjścia, obraz>.
4. Oczekiwano: <wynik prawidłowy>.
5. Zmiana silnika na <inny> usuwa albo nie usuwa błędu.

## Kontrola odtworzenia

- [ ] Skrypt ma kilka linii i nie odwołuje się do plików klienta.
- [ ] Uruchomienie na `--factory-startup` daje ten sam objaw co najmniej dwa razy.
- [ ] Wiersz poleceń zapisany w całości, z opcjami.
- [ ] Sprawdzono co najmniej dwa silniki lub zapisano, dlaczego jeden.
- [ ] Wynik oceniony po pliku i obrazie, nie po kodzie wyjścia.
- [ ] Dane środowiska z `blender-system-info.sh` i `dane-srodowiska.py` dołączone.

## Czas i zasoby

Minimalny render Workbench trwa ułamki sekundy, minimalny Cycles przy 8 próbkach kilka sekund
(sprawdzone czasy referencyjne: kula w Cycles 480×360 przy 16 próbkach trwa 2,0 s). Długi czas
na tak małej scenie jest sam w sobie objawem; zapisz go razem z obciążeniem serwera i liczbą
wątków (`-t`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-system-info-sh` · danaco-id-0009 · plik `references/minimalne-odtworzenie.md`
