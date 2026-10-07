# Kontrola modelu przed oddaniem (druk 3D, dostawca, wycena): poprawność bryły, wymiary, objętość, masa,
# szczelność siatki. Użycie: freecadcmd kontrola_bryly.py  (ścieżki w zmiennej MODELE, rozdzielone ":")
#   MODELE=/abs/a.step:/abs/b.stl freecadcmd /danaco/programy/katalog/skille/freecad/references/kontrola_bryly.py 2>&1 | grep -v '%)'
# Kod wyjścia 1 = model nie nadaje się do druku/wymiany. Sprawdzone 01.10.2026 (FreeCAD 1.1.3).
import os, sys, FreeCAD as App, Part, Mesh, MeshPart
GESTOSC = {'PLA': 1.24, 'PETG': 1.27, 'ABS': 1.04, 'aluminium': 2.70, 'stal': 7.85}   # g/cm³
zle = False
for p in os.environ.get('MODELE', '').split(':'):
    if not p: continue
    print('==', os.path.basename(p))
    if p.lower().endswith(('.stl', '.obj', '.ply')):
        m = Mesh.Mesh(p)
        print(f'  siatka: {m.CountFacets} trojkatow, szczelna(solid)={m.isSolid()}, nonmanifold={m.hasNonManifolds()}, '
              f'samoprzeciecia={m.hasSelfIntersections()}')
        bb = m.BoundBox; vol = m.Volume
        if not m.isSolid() or m.hasNonManifolds(): zle = True
    else:
        s = Part.read(p) if not p.endswith('.FCStd') else App.openDocument(p).Objects[-1].Shape
        print(f'  bryla: valid={s.isValid()}, solids={len(s.Solids)}, shells={len(s.Shells)}, closed={s.isClosed() if s.Shells else False}')
        if not s.isValid() or len(s.Solids) == 0: zle = True
        if len(s.Solids) > 1: print('  UWAGA: kilka brył — przy druku zleją się albo slicer zgłosi błąd; połącz fuse().removeSplitter()')
        bb = s.BoundBox; vol = s.Volume
    print(f'  wymiary {bb.XLength:.2f} x {bb.YLength:.2f} x {bb.ZLength:.2f} mm, objetosc {vol/1000:.2f} cm3')
    print('  masa: ' + ', '.join(f'{k} {vol/1000*g:.1f} g' for k, g in GESTOSC.items()))
sys.stdout.flush()
sys.exit(1 if zle else 0)
