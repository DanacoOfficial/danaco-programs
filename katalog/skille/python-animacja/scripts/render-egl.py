# skill: python-animacja
# danaco-id: danaco-id-1154
# program: python-animacja
# plik: scripts/render-egl.py
# Render OpenGL bez ekranu (moderngl, backend EGL, programowy Mesa llvmpipe na CPU): kolorowy trójkąt do PNG.
# Bez backend="egl" moderngl szuka serwera X11 i kończy się błędem "cannot open display".
# Obraz z bufora ma wiersze od dołu, więc przed zapisem jest odwracany w pionie.
# Użycie: python-animacja render-egl.py WYNIK.png
import sys

import moderngl
import numpy as np
from PIL import Image

WIERZCHOLKI = np.array([-0.8, -0.8, 1, 0, 0, 0.8, -0.8, 0, 1, 0, 0, 0.8, 0, 0, 1], dtype="f4")


def main():
    kontekst = moderngl.create_standalone_context(backend="egl")
    print(kontekst.info["GL_VERSION"], "|", kontekst.info["GL_RENDERER"])
    program = kontekst.program(
        vertex_shader="#version 330\nin vec2 p; in vec3 c; out vec3 k; void main(){ gl_Position=vec4(p,0,1); k=c; }",
        fragment_shader="#version 330\nin vec3 k; out vec4 f; void main(){ f=vec4(k,1); }",
    )
    siatka = kontekst.vertex_array(program, [(kontekst.buffer(WIERZCHOLKI.tobytes()), "2f 3f", "p", "c")])
    bufor = kontekst.simple_framebuffer((320, 240))
    bufor.use()
    kontekst.clear(1, 1, 1)
    siatka.render()
    obraz = Image.frombytes("RGB", bufor.size, bufor.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)
    obraz.save(sys.argv[1])
    print("zapisano", sys.argv[1], obraz.size)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-animacja` · danaco-id-1154 · plik `scripts/render-egl.py`
