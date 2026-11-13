---
skill: glslviewer
danaco-id: danaco-id-0565
program: glslViewer
plik: references/textures-and-geometry.md
temat: "Tekstury, efekty na obrazie i geometria 3D w glslViewer"
---

# Tekstury, efekty na obrazie i geometria 3D w glslViewer

## Kiedy czytać ten plik

Czytaj go, gdy shader ma działać na istniejącym obrazie (negatyw, zniekształcenie, kolorowanie, ziarno), gdy wynik wychodzi odwrócony do góry
nogami albo gdy renderujesz własny model `.obj` ze stylizowanym shaderem wierzchołków i fragmentów.

## Efekt na obrazie

`assets/efekt-negatyw.frag` czyta `u_tex0` i zwraca `1.0 - kolor`:

```bash
env -u DISPLAY glslViewer efekt-negatyw.frag -vFlip zdjecie.png --headless -w 1600 -h 900 -E screenshot,wynik.png
```

Bez `-vFlip` przed plikiem obrazu wynik jest odwrócony pionowo (shader kopiujący teksturę dał na górze kolor, który w źródle był na dole). `-vFlip` działa na wszystkie
tekstury podane po nim. Plik obrazu jako argument to kolejne `u_tex0`, `u_tex1`, …; własna nazwa: `-u_logo logo.png`. Ustaw `-w` i `-h` w proporcjach
obrazu, inaczej się rozciągnie. Obrazy 16-bitowe wczytują się poprawnie, zapis wyniku jest 8-bitowy.

## Geometria 3D z własnym shaderem

```bash
env -u DISPLAY glslViewer geo.frag geo.vert model.obj --headless -w 800 -h 800 --fxaa -E screenshot,bryla.png
```

glslViewer dostarcza `u_modelViewProjectionMatrix`; `-C mapa.hdr` wskazuje mapę środowiska (cubemap), np. HDRI z
`/danaco-nexus/danaco-programs/assets/media/blender/polyhaven-hdri-pelne/*.hdr`. Do zdjęć produktów lepszy jest `f3d` lub `blender-produkt`: tu tylko efekty stylizowane.
Ten przepis jest opisany z dokumentacji programu i nie ma pliku wzorcowego w paczce.

## Te same shadery w WebGL

Shadery działają w three.js (`ShaderMaterial`) po zamianie `gl_FragColor` i `texture2D` zgodnie z wersją GLSL.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glslviewer` · danaco-id-0565 · plik `references/textures-and-geometry.md`