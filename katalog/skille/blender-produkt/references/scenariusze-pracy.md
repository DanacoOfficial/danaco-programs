---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/scenariusze-pracy.md
temat: "Scenariusze: obrót produktu do wideo, płaskorzeźba, materiały ambientCG, kontrola do druku 3D"
---

# Scenariusze pracy

## Kiedy czytać ten plik

Czytaj go, gdy zlecenie wykracza poza pojedynczy packshot: trzeba zbudować obrotową prezentację produktu,
wytłoczyć znak, nałożyć materiał z ambientCG albo ocenić, czy model nadaje się do druku 3D. Kod
przepisów jest w `SKILL.md` (przepisy 4, 6, 7 i 8); ten plik wyjaśnia decyzje i interpretację wyników.

## Obrót produktu (turntable) do wideo

Przepis 7 z `SKILL.md` renderuje obrót opcją `--klatki`, a ten fragment tłumaczy dlaczego tak i jak
złożyć wynik w wideo.

### Obracaj produkt, nie kamerę

Obrót kamery wokół produktu (kamera jako dziecko obracanego pustego obiektu) dał w próbie klatki z
tyłu tła z łukiem: ciemną ścianę i odwrócone światło. Obrót produktu zostawia tło i światło w miejscu,
więc oświetlenie jest we wszystkich klatkach takie samo. Dlatego skrypt `scena-produkt.py` tworzy pusty
obiekt `produkt` jako rodzica siatek, a przy `--klatki` obraca właśnie ten obiekt. Butelkę-wzorzec skrypt
również podpina pod `produkt`.

### Parametry obrotu

| Element | Wartość | Powód |
|---|---|---|
| liczba klatek | `--klatki N` | N klatek na pełny obrót; 4 s przy 30 kl/s to `--klatki 120` |
| kąt klatki numer n (od 0) | 360° × n / N wokół osi Z | równe kroki; klatka 360° nie jest dublowana, więc pętla jest płynna |
| pliki klatek | `WYJSCIE-0001.png`, `WYJSCIE-0002.png` itd. | prefiks z nazwy wyjścia, numer czterocyfrowy od 0001 |
| ścieżka | zamieniana na bezwzględną | ścieżka względna bez pliku `.blend` kończy się błędem zapisu |

Skrypt renderuje każdą klatkę osobnym wywołaniem renderu z ustawionym kątem obrotu produktu, więc nie
używa kluczy animacji i nie zależy od zmian w akcjach Blendera 5 (pole `action.fcurves` tam nie istnieje,
bo akcje są warstwowe).

### Koszt i montaż

Koszt to liczba klatek razy czas jednej klatki. Najpierw zrób podgląd przy 8–16 próbkach i małym kadrze
(czasy zależnie od liczby próbek: `references/kolor-i-probki.md`). Klatki składa w film `ffmpeg9`, a numer
w nazwie pliku wskazuje wzorzec `%04d`, na przykład dla `--klatki 120` i wyjścia `obrot.png`:

`ffmpeg9 -framerate 30 -i obrot-%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 obrot.mp4`

Jeśli wideo ma być odtwarzane w przeglądarce, dodatek `BL_FastStart` przenosi `moov` na początek MP4 po
renderze (to ustawienie w preferencjach, nie operator).

## Płaskorzeźba i tłoczenie ze zdjęcia

Dodatek `bas_relief` działa w dwóch krokach: `basrelief.create_depth_map` tworzy mapę głębi z obrazu, a
`basrelief.run_bas_relief` buduje z niej relief. Ścieżka sprawdzona jest tylko do poziomu włączenia
dodatku, więc po pierwszym wykonaniu obejrzyj wynik, zanim przekażesz go klientowi.

Oświetlenie tłoczenia jest inne niż packshotu: jedno źródło pod kątem 10–20° nad płaszczyzną reliefu
(światło grabiące). Przy świetle padającym z góry lub z przodu relief jest niewidoczny, bo nie daje
cienia na krawędziach wypukłości. Nie używaj więc do tłoczenia trzech świateł ze skryptu `scena-produkt.py`;
ustaw jedno światło powierzchniowe nisko nad płaszczyzną. Pozostałe parametry (ogniskowa 70–105 mm, widok
`Standard` dla wierności koloru) stosuj jak w packshocie.

## Materiał z ambientCG

Dodatek `ambientcg_material_importer` czyta konfigurację z właściwości sceny:

| Właściwość sceny | Przykład | Znaczenie |
|---|---|---|
| `ambientcg_material_name` | `Concrete025` | nazwa materiału w katalogu ambientCG |
| `ambientcg_resolution` | `1K` | rozdzielczość tekstur |
| `ambientcg_format` | `JPG` | format tekstur |

Po ustawieniu właściwości wywołaj `bpy.ops.material.fetch_and_create()`. Operator nie przyjmuje
argumentów, a po powodzeniu w `bpy.data.materials` pojawia się materiał o podanej nazwie (przepis 6 z
`SKILL.md` sprawdza to asercją). Pobranie z utworzeniem materiału zajęło 1,7 s. Materiały są na licencji
CC0, więc nie wymagają podpisu. Do blatu pod produkt wystarczy 1K; 2K i 4K stosuj tylko przy zbliżeniach.
Przy braku sieci użyj lokalnej kopii `zasoby/3d/ambientcg` i dodatku `BAM` (AutoMat), który buduje materiał
z kompletu tekstur.

## Kontrola modelu do druku 3D

Dodatek `print3d_toolbox` uruchamiasz operatorem `bpy.ops.mesh.print3d_check_all()` na aktywnym obiekcie, a
wyniki czytasz z modułu `bl_ext.system.print3d_toolbox.report` funkcją `get()`. Każda pozycja ma pola
`name` i `value` (kod: `SKILL.md`, przepis 4).

### Wynik wzorcowy: małpka Suzanne

| Pozycja raportu | Wartość | Znaczenie |
|---|---|---|
| Non-manifold Edges | 42 | krawędzie nierozmaitościowe: siatka nie jest szczelna |
| Intersect Faces | 52 | przecinające się ściany |
| Shells | 3 | liczba oddzielnych powłok |
| Thin Faces | 17 | ściany zbyt cienkie |
| Overhang Faces | 58 | ściany z nawisem |

Model jest nieszczelny, więc przed drukiem wymaga naprawy; operator naprawczy to
`print3d_clean_non_manifold`. Dalsze prace nad siatką: `python-3d`, `freecad`, `openscad`.

### Kryterium przydatności do druku

Do druku wymagane jest 0 krawędzi nierozmaitościowych i 0 przecięć ścian. Pozostałe pozycje (cienkie
ściany, nawisy, liczba powłok) ocenia się pod kątem technologii druku. Ponieważ rozszerzenie przy imporcie
zapisywało plik w katalogu tylko do odczytu, poprawiono je 02.10.2026 (opis w `references/dodatki.md`), więc
przed pierwszym użyciem nie trzeba nic konfigurować.

## Rigi kamer i formaty papieru

`add_camera_rigs` (`build_camera_rig`) buduje rig kamery typu dolly lub crane na potrzeby animacji ruchu
kamery. `add_std_paper_size` (`add_paper_mesh`) dodaje siatkę w standardowym formacie papieru, co przydaje
się przy makietach wydruków, a `printing_helper` dostarcza presety wydruku (wymaga argumentu `preset`).
Szczegóły i ograniczenia: `references/dodatki.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/scenariusze-pracy.md`
