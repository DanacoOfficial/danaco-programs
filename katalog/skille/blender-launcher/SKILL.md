---
name: blender-launcher
description: "Skrypt startowy z paczki Blendera 5.2.1: dopisuje własny katalog lib do LD_LIBRARY_PATH, ładuje systemową bibliotekę TBB, jeśli jest nowsza, i uruchamia blender z tymi samymi opcjami, więc na serwerze działa tak samo jak blender. Sięgnij po ten skill, gdy Blender nie startuje z powodu konfliktu biblioteki TBB albo zlecenie wprost wymaga uruchomienia przez blender-launcher, jak ze skrótu w menu; opisuje też render bez okna, skrypty bpy, eksport glTF, STL i OBJ oraz animację klatek wywoływane przez to polecenie. Zwykła praca i render idą przez polecenie blender, packshot i mockupy przez jego skill."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0007
  program: blender-launcher
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# Blender-launcher

## Do czego służy i kiedy go użyć

Polecenie `blender-launcher` to skrypt startowy dołączony do paczki Blendera 5.2.1. Przed
uruchomieniem `blender` robi dwie rzeczy: dopisuje własny katalog `lib` paczki do
`LD_LIBRARY_PATH` i ładuje systemową bibliotekę TBB, jeśli jest nowsza od dostarczonej. Potem
startuje `blender` z tymi samymi opcjami, które mu podano. Na serwerze danaco-nexus
`blender-launcher` zachowuje się tak samo jak `blender`: te same opcje, te same silniki, te same
skrypty Pythona. Nie dodaje żadnych własnych opcji ani funkcji.

Używaj `blender-launcher`, gdy:

- uruchamiasz Blendera tak, jak robi to skrót w menu systemowym,
- `blender` zgłasza konflikt biblioteki TBB przy starcie (biblioteki systemowe wchodzą w
  konflikt z dostarczonymi),
- zlecenie wprost wymaga tego polecenia.

W pozostałych przypadkach używaj `blender`: to to samo bez dodatkowej warstwy skryptu. Skill
programu `blender` opisuje ponadto packshot produktu, obrót 360°, mockupy identyfikacji i
szacunek czasu renderu; ten skill ich nie powtarza.

Kiedy sięgnąć po inny program serwera:

- szybki podgląd modelu bez sceny i świateł: `f3d`,
- fotorealistyczne szkło i metale referencyjnie: `python-mitsuba` lub `pbrt`,
- logo 3D: `logo3d`; sam moduł `bpy` w zwykłym Pythonie: `python-bpy`,
- zbieranie danych do zgłoszenia błędu Blendera: `blender-system-info.sh`,
- grafika 2D: `magick`, `inkscape`; wideo z klatek: `ffmpeg`.

## Instalacja i ścieżki na serwerze

| Co | Ścieżka |
|---|---|
| polecenie `blender-launcher` | `/danaco-nexus/danaco-programs/bin/blender-launcher` |
| polecenie `blender` | `/danaco-nexus/danaco-programs/bin/blender` |
| program Blendera | `/danaco-nexus/danaco-programs/3d/blender/program/blender` |
| Python Blendera | `/danaco-nexus/danaco-programs/3d/blender/program/5.2/python/bin/python3.13` |
| HDRI (997 plików 2k) | `/danaco-nexus/danaco-programs/zasoby/media/blender/polyhaven-hdri-pelne/<nazwa>_2k.hdr` |

Program nie zapisuje niczego w katalogu programów. Katalog domowy konta jest zamknięty do
zapisu, więc konfigurację i pamięć podręczną Blendera przenosi skrypt
`$SKILL_DIR/scripts/ograniczony-start.sh` (zmienne `XDG_CACHE_HOME` i `BLENDER_USER_RESOURCES`).
Polecenie `blender-launcher` zostało dodane do katalogu jako zależność innego środowiska
(skrypt startowy z paczki Blendera), więc może zniknąć przy jego przebudowie.

## Najważniejsze opcje

Opcje przekazywane są do `blender` bez zmian:

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | bez okna; plik opcjonalny |
| `-P skrypt.py`, `--python-expr "…"` | Python po wczytaniu sceny; argumenty skryptu po `--` |
| `-E CYCLES`, `-E BLENDER_EEVEE`, `-E BLENDER_WORKBENCH` | silnik renderu |
| `-o WZÓR` (`####` = numer klatki), `-F PNG`, `-f N`, `-a` | wyjście, format, klatka, animacja |
| `-t N` | liczba wątków; bez niej Cycles bierze wszystkie wątki serwera |
| `--factory-startup`, `-noaudio` | powtarzalność, bez dźwięku |
| `--python-exit-code 1` | błąd skryptu kończy proces kodem różnym od zera |
| `-- --cycles-device CPU` | wskazanie CPU dla Cycles; bez tego render szuka GPU |

Pełną tabelę, kolejność przetwarzania opcji i sprawdzone fakty zawiera
`references/opcje-wiersza-polecen.md`.

## Model mentalny

1. Skrypt startowy nie zmienia wyniku pracy; zmienia tylko to, jakie biblioteki widzi proces.
   Jeśli `blender` działa poprawnie, `blender-launcher` nie jest potrzebny.
2. Silnik, scenę i opcje podawaj jawnie. Błędna nazwa po `-E` jest po cichu ignorowana, a plik
   inny niż `.blend` nie daje błędu.
3. Tanio iteruj, drogo finalizuj: podgląd w niskiej rozdzielczości i z kilkunastoma próbkami,
   potem finał pod `nice` i `timeout`.
4. Weryfikuj plik wynikowy i obraz, nie kod wyjścia.

## Uruchamianie na serwerze współdzielonym

`bash $SKILL_DIR/scripts/ograniczony-start.sh [plik.blend] [argumenty]` wywołuje
`blender-launcher -b --factory-startup -noaudio -t 8 --python-exit-code 1` pod `nice 19`,
`ionice` w klasie idle i `timeout` (zmienna `LIMIT`, domyślnie 1800 s). Liczbę wątków zmienia
zmienna `WATKI`. Zasady ciężkich renderów (jeden naraz, limit czasu): `references/render-na-serwerze.md`.

## Przepisy sprawdzalne

### Render Workbench do PNG

```bash przepis
blender-launcher -b --factory-startup -o "$PWD/r####" -F PNG -E BLENDER_WORKBENCH -f 1
test -s r0001.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Scena od zera i render Cycles na CPU

```bash przepis
blender-launcher -b --factory-startup -noaudio --python-exit-code 1 -t 4 -P "$SKILL_DIR/scripts/scena-kula.py" -- "$PWD/kula.png"
test -s kula.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Eksport siatki do STL

```bash przepis
cat > eksport.py <<'PY'
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_monkey_add()
bpy.ops.wm.stl_export(filepath=sys.argv[sys.argv.index("--") + 1])
PY
blender-launcher -b --factory-startup --python-exit-code 1 -P eksport.py -- "$PWD/malpa.stl"
test -s malpa.stl && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Eksport GLB i ponowny import

```bash przepis
cat > glb.py <<'PY'
import bpy, sys
sciezka = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_monkey_add()
bpy.ops.export_scene.gltf(filepath=sciezka, export_format="GLB")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sciezka)
print("siatki:", len([o for o in bpy.data.objects if o.type == "MESH"]))
PY
blender-launcher -b --factory-startup --python-exit-code 1 -P glb.py -- "$PWD/malpa.glb"
test -s malpa.glb && echo plik-utworzony
# oczekiwane: siatki: 1
# oczekiwane: plik-utworzony
```

### Animacja kluczami i sekwencja klatek

```bash przepis
blender-launcher -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/klatki-animacji.py" -- "$PWD/k_"
ls k_*.png | wc -l
# oczekiwane: 3
```

### Nazwy silników renderu

```bash przepis
cat > silniki.py <<'PY'
import bpy
s = bpy.context.scene
for nazwa in ("CYCLES", "BLENDER_EEVEE", "BLENDER_WORKBENCH", "BLENDER_EEVEE_NEXT"):
    try:
        s.render.engine = nazwa
        print("silnik dostępny:", s.render.engine)
    except TypeError:
        print("silnik nieznany:", nazwa)
PY
blender-launcher -b --factory-startup -P silniki.py > silniki.txt 2>&1
grep silnik silniki.txt
# oczekiwane: silnik dostępny: CYCLES
# oczekiwane: silnik nieznany: BLENDER_EEVEE_NEXT
```

Wyliczenie `RenderSettings.bl_rna.properties['engine'].enum_items` w trybie `-b` pokazuje tylko
`BLENDER_EEVEE`, więc dostępność silnika sprawdzaj przypisaniem, jak wyżej.

### Render pliku .blend z ograniczeniami serwera

```bash przepis-bez-uruchomienia
# powód: wymaga istniejącej sceny scena.blend klienta, której przepis nie tworzy, i długiego renderu
bash "$SKILL_DIR/scripts/ograniczony-start.sh" scena.blend -E CYCLES -o "$PWD/render/klatka_####" -F PNG -f 1 -- --cycles-device CPU
```

Skrypt `scena-kula.py` buduje kulę z materiałem Principled, światło Area i kamerę, a potem
renderuje 480×360 przy 16 próbkach z odszumianiem. Skrypt `klatki-animacji.py` wstawia klucze
położenia sześcianu w klatkach 1 i 3 i renderuje klatki 1–3. Wzorce i operatory:
`references/skrypty-bpy-i-eksport.md`.

## Najczęstsze pułapki

- `blender-launcher` nie dodaje niczego ponad `blender`; jeśli problemem nie jest konflikt TBB,
  zmiana polecenia nic nie da.
- Zawsze `-b`; bez `--cycles-device CPU` po `--` render szuka GPU.
- Ścieżki wyjścia z `//` są względne wobec pliku `.blend`; bez niego daje to błąd
  `Couldn't create directory`, więc używaj ścieżek bezwzględnych.
- `-E` z błędną nazwą silnika po cichu bierze domyślny; `BLENDER_EEVEE_NEXT` w 5.2.1 nie istnieje.
- `Action.fcurves` w 5.2 nie istnieje; krzywe leżą w `layers`, `strips`, `channelbags`.

Katalog objaw, przyczyna, naprawa: `references/pulapki-i-bledy.md`.

## Weryfikacja wyniku

1. Plik istnieje i nie jest pusty (`test -s`), wymiary zgadzają się (`magick identify`).
2. Obraz obejrzany w pełnym rozmiarze; odchylenie standardowe jasności nie odróżnia pustej
   klatki od jednolitej sceny.
3. Dla animacji liczba plików klatek zgadza się z zakresem (`ls k_*.png | wc -l`).
4. Dla wideo `ffprobe`: kodek, `yuv420p`, liczba klatek.
5. Próby z `$TMPDIR` usunięte przez `rm`, scena `.blend` zachowana w projekcie.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/opcje-wiersza-polecen.md` | dobór opcji, kolejność ich przetwarzania, sprawdzone fakty o silnikach i urządzeniach |
| `references/skrypty-bpy-i-eksport.md` | skrypt sceny od zera, import i eksport modeli, animacja kluczami w API 5.x |
| `references/render-na-serwerze.md` | ciężki render na serwerze współdzielonym, szacunek czasu, składanie wideo z klatek |
| `references/pulapki-i-bledy.md` | coś nie działa: objaw, przyczyna, naprawa |
| `scripts/ograniczony-start.sh` | uruchomienie `blender-launcher` z limitem wątków, `nice`, `timeout` i katalogami poza `~` |
| `scripts/scena-kula.py` | wzorzec sceny budowanej kodem, używany w przepisie renderu Cycles |
| `scripts/klatki-animacji.py` | wzorzec animacji kluczami i renderu sekwencji, używany w przepisie animacji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-launcher` · danaco-id-0007 · plik `SKILL.md`
