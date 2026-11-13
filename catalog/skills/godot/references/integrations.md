---
skill: godot
danaco-id: danaco-id-0020
program: godot
plik: references/integrations.md
temat: "Współpraca z innymi programami serwera: modele, optymalizacja, serwowanie, kontrola Web, film"
---

# Współpraca z innymi programami serwera

Kiedy czytać ten plik: gdy gra potrzebuje modelu 3D, grafiki, optymalizacji zasobów, serwowania eksportu Web, kontroli
w przeglądarce albo filmu z rozgrywki. Paczka `godot` odsyła do paczek tych programów i nie powtarza ich wiedzy.

| Potrzeba | Program | Kiedy sięgnąć | Przekazanie do Godot |
|---|---|---|---|
| model 3D z kodu, scena, render offline | `blender` | model postaci, rekwizytu, otoczenia | eksport `.glb` (`export_scene.gltf`), jednostki w metrach, oś Y w górę |
| siatki i skrypty modeli w Pythonie | `python-3d` | proceduralna geometria, konwersje | zapis do glTF, wczytanie `scripts/model-info.gd` |
| model ze zdjęcia lub opisu | `hunyuan3d`, `sf3d` | prototyp postaci, gdy nie ma modelera | glTF, sprawdź `model-info.gd` |
| odchudzenie i kompresja modelu | `gltf-transform`, `gltfpack` | ciężki model do gry Web | po kompresji uruchom `scripts/model-info.gd` na wyniku; walidacja `gltf-waliduj` |
| ikony, znaki, grafika wektorowa | `inkscape` | znak gry, ikona okna, tło | SVG lub PNG do projektu; import SVG wbudowany |
| kroje | zasoby `kroje` (`/danaco-nexus/danaco-programs/assets/kroje/`) | motyw interfejsu | kopia pliku `.ttf` do `czcionki/` projektu |
| serwowanie eksportu Web | `caddy` | wdrożenie z nagłówkami COOP/COEP | `assets/Caddyfile.web`, walidacja `caddy validate` |
| kontrola Web w przeglądarce | `playwright` | zrzut i test wyeksportowanej gry | `scripts/kontrola-web.sh`, dalsze scenariusze w paczce `playwright` |
| film z rozgrywki, przekodowanie | `ffmpeg9` | MP4 z `FILM=...avi`, arkusz klatek | `ffmpeg9 -i film.avi -c:v libx264 -pix_fmt yuv420p film.mp4` |
| porównanie zrzutów, kadrowanie | `magick` | arkusz porównawczy przed/po | PNG ze zrzutów |
| przegląd wzorców i ocena estetyki | `wzorce-przegladaj`, `ocena-estetyki` | przed pracą wizualną i po zrzucie | hook wymaga przeglądu; ocena estetyki jest dodatkiem do ośmiu pytań w `screenshots-and-evaluation.md` |
| dźwięk i muzyka | dział `dzwiek` | lektor, efekty, muzyka | `.ogg` lub `.wav` do projektu |
| uruchomienie `.exe` | strefa `windows` (`danaco-vm`) | sprawdzenie eksportu Windows | `danaco-vm windows przeslij ...` |

Zasady styku:

1. Model wchodzi do gry jako `.glb`; sprawdź go `scripts/model-info.gd` (siatki, materiały, tekstury, wierzchołki,
   obwiednia) zanim zbudujesz wokół niego scenę.
2. Zasób z zewnątrz ma nazwę pliku opisową i leży w katalogu projektu (`modele/`, `grafika/`, `czcionki/`), inaczej nie
   trafi do eksportu.
3. Zrzut modelu w silniku (`scripts/zrzut-modelu.gd`) oceń wzrokiem; render offline ma inne światło niż silnik gry.
4. Eksport Web serwowany przez `caddy` ma COOP i COEP; do prób lokalnych wystarcza `scripts/serwer-web.py`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `references/integrations.md`
