---
name: refinemesh
description: "Dopasowuje siatkę z ReconstructMesh do zdjęć źródłowych optymalizacją fotometryczną w kilku skalach (OpenMVS RefineMesh), czwarty, opcjonalny etap gęstej fotogrametrii na CPU przed TextureMesh. Używaj, gdy model ze zdjęć ma być oglądany z bliska albo drukowany, gdy siatka po ReconstructMesh jest rozmyta, gdy trzeba zdecydować, czy pominąć ten etap, dobrać decymację, liczbę skal i wagę regularyzacji albo ocenić, czy dopasowanie poprawiło siatkę, czy ją zaszumiło. Paczka mierzy wynik i pokazuje go na obrazie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0004
  program: RefineMesh
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "OpenMVS 2.4.0"
---

# RefineMesh — dopasowanie siatki do zdjęć

Siatka z `ReconstructMesh` wynika z chmury punktów i bywa miękka na krawędziach. `RefineMesh`
przesuwa jej wierzchołki tak, by rzuty na pary zdjęć były ze sobą zgodne (optymalizacja
fotometryczna), zaczynając od zmniejszonych zdjęć i przechodząc do pełnych. Najpierw decymuje
siatkę, więc wynik jest zarazem lżejszy. Na powierzchniach o małej fakturze z wartościami
domyślnymi potrafi siatkę zaszumić zamiast poprawić — dlatego paczka każe wynik zmierzyć i obejrzeć.

## Miejsce w potoku

`colmap` → `InterfaceCOLMAP` → `DensifyPointCloud` → `ReconstructMesh` → **`RefineMesh`**
(opcjonalnie) → `TextureMesh`.

## Koncepcja przed uruchomieniem

RefineMesh kosztuje minuty do godzin. Zanim go uruchomisz:

1. **Cel modelu.** Podgląd i strona: pomiń etap. Zbliżenie, druk albo pomiar: uruchom.
2. **Faktura zdjęć.** Powierzchnia gładka (beton, gips, plastik) wymaga `--regularity-weight` 1–3;
   faktura bogata (kamień, tkanina) znosi wartość domyślną.
3. **Próba na małym wejściu.** `--resolution-level 1`, jedna skala, ocena miarą i obrazem; dopiero potem
   pełny przebieg.
4. **Ocena po przebiegu.** Miary i obraz (`references/ocena-wyniku.md`); wynik gorszy od wejścia odrzucasz.

Banały do ominięcia: uruchamianie z wartościami domyślnymi „bo etap jest w potoku”, ocena po samej
liczbie wierzchołków, brak oględzin obrazu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `RefineMesh` (OpenMVS x64 v2.4.0, CPU) |
| czas | zestaw próbny (36 zdjęć 480×360, siatka 61 tys. ścian): 14–50 s przy 4 wątkach zależnie od obciążenia serwera; 48 zdjęć 1200×900: 236 s |
| wynik domyślny | `--decimate 0` = decymacja automatyczna: 30 518 → 4 920 wierzchołków (9 836 ścian) |
| nazwa wyniku | `-o nazwa.mvs` zapisuje siatkę `nazwa.ply` |
| dziennik | `RefineMesh-<znacznik>.log` w katalogu roboczym (skrypt paczki go usuwa) |
| zestaw próbny | `/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs` |

Program czyta `images/` względem katalogu roboczego i po błędzie ładowania zdjęcia potrafi zawisnąć bez
kodu błędu. Opcja `-w` zmienia ten katalog i psuje ścieżki względne. `scripts/dopasuj-siatke.sh` pracuje
w katalogu projektu, ogranicza wątki i czas oraz sprawdza, czy siatka została zapisana.

## Opcje (wpływ na wynik: `references/dobor-parametrow.md`)

| Opcja | Działanie |
|---|---|
| `scena_dense.mvs` | projekt z kamerami i zdjęciami (ten sam, który czytał `ReconstructMesh`) |
| `-m`, `--mesh-file siatka.ply` | siatka do dopasowania |
| `-o nazwa.mvs` | nazwa wyniku (`nazwa.ply`) |
| `--decimate 0` | 0 — automatycznie, 1 — bez decymacji, ułamek — zostawia tyle ścian |
| `--scales 2`, `--scale-step 0.5` | liczba skal i zmniejszenie zdjęć między nimi; mniej skal = szybciej |
| `--regularity-weight 0.2` | waga wygładzania; 1–3 usuwa szum na gładkich powierzchniach |
| `--resolution-level 0`, `--min-resolution 640` | zmniejszenie zdjęć przed dopasowaniem |
| `--max-views 8` | liczba sąsiednich zdjęć |
| `--close-holes 30` | domykanie małych dziur przed dopasowaniem |
| `--export-type ply\|obj` | format wyniku |
| `--max-threads 4` | limit wątków; na współdzielonym serwerze zawsze |

## Przepisy

### Wersja OpenMVS

```bash przepis
RefineMesh --help > pomoc.txt 2>&1 || true
grep -o 'OpenMVS x64 v2.4.0' pomoc.txt | head -n 1
grep -o -- '--regularity-weight' pomoc.txt | head -n 1
# oczekiwane: OpenMVS x64 v2.4.0
# oczekiwane: --regularity-weight
```

### Dopasowanie z decymacją automatyczną

```bash przepis
# limit: 600
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_dense_mesh.ply" . && cp -r "$F/images" .
RefineMesh scena_dense.mvs --mesh-file scena_dense_mesh.ply -o dopasowana.mvs --max-threads 4 > a.log 2>&1
grep -o "Mesh 'dopasowana.ply' saved: [0-9]* vertices, [0-9]* faces" a.log
# oczekiwane: saved: 4920 vertices, 9836 faces
```

### Więcej geometrii: decymacja do połowy, jedna skala

```bash przepis
# limit: 600
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_dense_mesh.ply" . && cp -r "$F/images" .
RefineMesh scena_dense.mvs --mesh-file scena_dense_mesh.ply --decimate 0.5 --scales 1 -o gesta.mvs --max-threads 4 > b.log 2>&1
grep -o "Mesh 'gesta.ply' saved: [0-9]* vertices, [0-9]* faces" b.log
# oczekiwane: saved: 14767 vertices, 29530 faces
```

Decymacja automatyczna zostawia mało ścian (tu 1/6) — dobre dla strony, za mało dla zbliżeń.
Gdy liczy się detal, podaj ułamek `--decimate` albo `1`.

### Skrypt paczki i ocena wyniku

```bash przepis
# limit: 600
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_dense_mesh.ply" . && cp -r "$F/images" .
bash $SKILL_DIR/scripts/dopasuj-siatke.sh scena_dense.mvs scena_dense_mesh.ply gladka.mvs --decimate 1 --scales 1 --regularity-weight 3
python-3d $SKILL_DIR/scripts/porownaj-siatki.py scena_dense_mesh.ply gladka.ply 2>/dev/null
# oczekiwane: saved: 30669 vertices, 61334 faces
# oczekiwane: szczelna True
# oczekiwane: odleglosc w % przekatnej
```

Na zestawie próbnym (beton, mała faktura) waga 3 obniżyła średni kąt między sąsiednimi ścianami z 5,4° do 2,7°
i usunęła szum, który widać na obrazie porównania przy wartościach domyślnych.

### Skrypt wykrywa projekt bez zdjęć, zanim program się zawiesi

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense_mesh.ply" .
bash $SKILL_DIR/scripts/dopasuj-siatke.sh scena_dense.mvs scena_dense_mesh.ply x.mvs 2>&1 || echo "kod=$?"
# oczekiwane: brak katalogu images/
# oczekiwane: kod=2
```

### Kontrola stabilności po dopasowaniu

```bash przepis
# limit: 600
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_dense_mesh.ply" . && cp -r "$F/images" .
bash $SKILL_DIR/scripts/dopasuj-siatke.sh scena_dense.mvs scena_dense_mesh.ply ok.mvs --decimate 1 --scales 1 --regularity-weight 3 > /dev/null
bash $SKILL_DIR/scripts/dopasuj-siatke.sh scena_dense.mvs scena_dense_mesh.ply zly.mvs --decimate 1 --scales 1 --regularity-weight 5 > /dev/null
python-3d $SKILL_DIR/scripts/sprawdz-stabilnosc.py scena_dense_mesh.ply ok.ply | tail -n 1
python-3d $SKILL_DIR/scripts/sprawdz-stabilnosc.py scena_dense_mesh.ply zly.ply > zly.txt || echo "kod=$?"
tail -n 1 zly.txt
# oczekiwane: wynik: stabilny
# oczekiwane: wynik: ROZBIEG
# oczekiwane: kod=1
```

Waga regularyzacji powyżej 3 rozbiega się numerycznie na zestawie próbnym, a program nie zgłasza błędu.

## Kiedy pominąć RefineMesh

| Cel | Decyzja |
|---|---|
| szybki podgląd, model na stronę po decymacji | pomiń: `TextureMesh` na siatce z `ReconstructMesh --target-face-num 20000` |
| zbliżenia, druk 3D, pomiary kształtu | zostaw `RefineMesh`, decymacja ułamkiem albo `1`, waga 1–3 na gładkich powierzchniach |
| zdjęcia z niestałym światłem | wynik dopasowania gorszy — popraw sesję zamiast podkręcać parametry |

Pomiar na 48 zdjęciach 1200×900: teksturowanie surowej siatki trwało 20 s zamiast 236 + 4,5 s
i dało wizualnie podobny model, ale sześć razy cięższy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik ma kilka tysięcy wierzchołków | `--decimate 0` (automatycznie) | `--decimate 0.5` albo `1` |
| bardzo długi czas | duże zdjęcia, wiele skal | `--resolution-level 1`, `--scales 1`, mniejsza siatka wejściowa |
| `failed loading image`, program wisi | projekt bez `images/` w katalogu roboczym | uruchamiaj w katalogu projektu (skrypt paczki robi to sam) |
| `unable to open file` przy opcji `-w` | `-w` zmienia katalog, względem którego program czyta `.mvs` i `images/` | nie używaj `-w`; skrypt paczki podaje ścieżki bezwzględne |
| szum „skórki pomarańczy” na gładkich powierzchniach | mała faktura zdjęć, waga 0,2 | `--regularity-weight 1`–`3` albo pominięcie etapu |
| wynik o współrzędnych rzędu milionów, mimo zapisu bez błędu | `--regularity-weight` 4 i więcej rozbiega się numerycznie | waga najwyżej 3; `sprawdz-stabilnosc.py` odrzuca taki wynik |
| przybywa plików `RefineMesh-*.log` | dziennik każdego uruchomienia | skrypt paczki przenosi je do katalogu tymczasowego |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/dobor-parametrow.md` | wybór decymacji, skal i wagi regularyzacji dla celu; tabela pomiarów; czas i pamięć |
| `references/ocena-wyniku.md` | po przebiegu: miary, oględziny obrazu, objawy wad, decyzja o odrzuceniu etapu |
| `scripts/dopasuj-siatke.sh` | uruchomienie z limitem wątków i czasu, bez dziennika w katalogu projektu, z kontrolą wyniku |
| `scripts/porownaj-siatki.py` | porównanie siatki przed i po (liczebność, szczelność, szorstkość, odległość) i obraz obok siebie; uruchamiaj przez `python-3d` |
| `references/granice-stabilnosci.md` | gdy rozważasz wagę regularyzacji powyżej 3, wynik ma dziwne wymiary albo potrzebna jest kontrola odrzucająca rozbieg; pomiary pozostałych opcji |
| `scripts/sprawdz-stabilnosc.py` | po przebiegu: pole i względna długość krawędzi przed i po, kod 1 przy rozbiegu numerycznym; uruchamiaj przez `python-3d` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `refinemesh` · danaco-id-0004 · plik `SKILL.md`
