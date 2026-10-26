# skill: freecadcmd
# danaco-id: danaco-id-0016
# program: freecadcmd
# plik: scripts/kontrola_bryly.py
"""Kontrola modelu przed oddaniem (druk 3D, dostawca, wycena): poprawność bryły, wymiary,
objętość, masa, szczelność siatki.

Ścieżki bezwzględne w zmiennej MODELE, rozdzielone dwukropkiem. Kod wyjścia 1 oznacza model
nieprzydatny do druku ani wymiany.
Uruchomienie: MODELE=/abs/a.step:/abs/b.stl bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/kontrola_bryly.py
Przed zakończeniem opróżnia stdout, bo freecadcmd gubi wydruki z nieopróżnionego bufora.
"""
import os
import sys

import FreeCAD as App
import Mesh
import Part

GESTOSC = {'PLA': 1.24, 'PETG': 1.27, 'ABS': 1.04, 'aluminium': 2.70, 'stal': 7.85}  # g/cm³
ROZSZERZENIA_SIATEK = ('.stl', '.obj', '.ply')

sciezki = [s for s in os.environ.get('MODELE', '').split(':') if s]
if not sciezki:
    print('zmienna MODELE jest pusta: podaj ścieżki bezwzględne rozdzielone dwukropkiem')
    sys.stdout.flush()
    sys.exit(1)

zle = False

for sciezka in sciezki:
    print('==', os.path.basename(sciezka))
    if not os.path.isfile(sciezka):
        print('  brak pliku')
        zle = True
        continue
    if sciezka.lower().endswith(ROZSZERZENIA_SIATEK):
        siatka = Mesh.Mesh(sciezka)
        print(f'  siatka: {siatka.CountFacets} trojkatow, szczelna(solid)={siatka.isSolid()}, '
              f'nonmanifold={siatka.hasNonManifolds()}, samoprzeciecia={siatka.hasSelfIntersections()}')
        bbox = siatka.BoundBox
        objetosc = siatka.Volume
        if not siatka.isSolid() or siatka.hasNonManifolds():
            zle = True
    else:
        if sciezka.endswith('.FCStd'):
            ksztalt = App.openDocument(sciezka).Objects[-1].Shape
        else:
            ksztalt = Part.read(sciezka)
        print(f'  bryla: valid={ksztalt.isValid()}, solids={len(ksztalt.Solids)}, '
              f'shells={len(ksztalt.Shells)}, closed={ksztalt.isClosed() if ksztalt.Shells else False}')
        if not ksztalt.isValid() or len(ksztalt.Solids) == 0:
            zle = True
        if len(ksztalt.Solids) > 1:
            print('  UWAGA: kilka brył, przy druku zleją się albo slicer zgłosi błąd; połącz fuse().removeSplitter()')
        bbox = ksztalt.BoundBox
        objetosc = ksztalt.Volume
    print(f'  wymiary {bbox.XLength:.2f} x {bbox.YLength:.2f} x {bbox.ZLength:.2f} mm, '
          f'objetosc {objetosc / 1000:.2f} cm3')
    print('  masa: ' + ', '.join(f'{nazwa} {objetosc / 1000 * g:.1f} g' for nazwa, g in GESTOSC.items()))

sys.stdout.flush()
sys.exit(1 if zle else 0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `freecadcmd` · danaco-id-0016 · plik `scripts/kontrola_bryly.py`
