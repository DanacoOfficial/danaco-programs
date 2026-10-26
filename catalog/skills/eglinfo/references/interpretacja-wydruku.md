---
skill: eglinfo
danaco-id: danaco-id-0548
program: eglinfo
plik: references/interpretacja-wydruku.md
temat: "Czytanie wydruku eglinfo i objawy problemów z OpenGL bez ekranu"
---

# Czytanie wydruku eglinfo i objawy problemów z OpenGL bez ekranu

## Kiedy czytać ten plik

Czytaj go, gdy `eglinfo` wypisuje błędy `eglInitialize failed`, gdy shader, WebGL w Chromium lub render 3D nie działa na serwerze bez ekranu
albo gdy trzeba sprawdzić wersje OpenGL, OpenGL ES i limity (największa tekstura, bufory) dostępne w renderze programowym.

## Platformy w wydruku

Bez `-p` program próbuje po kolei platform GBM, Wayland, X11 i Surfaceless. Na serwerze bez ekranu GBM i Wayland kończą się
`eglinfo: eglInitialize failed` (to normalne), X11 pokazuje wynik przez DISPLAY, a platforma Surfaceless daje czysty wynik renderera
programowego. Zmienna `EGL_PLATFORM=surfaceless` w tej wersji eglinfo nie zawęża wydruku; do tego służy opcja `-p surfaceless`. Ostrzeżenia
`libEGL warning: DRI3 error: Could not get DRI3 device` dotyczą platformy X11 i są nieszkodliwe.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-B` | tylko podstawy: wersje EGL, rendererów i profili |
| `-p surfaceless` | tylko wybrana platforma (`gbm`, `wayland`, `x11`, `surfaceless`) |
| `-a gl\|glcore\|gles` | tylko wybrane API |
| `-l` | ciekawe limity OpenGL (`GL_MAX_TEXTURE_SIZE = 16384`, `GL_MAX_TEXTURE_BUFFER_SIZE`, …) |
| `-s` | jedno rozszerzenie na wiersz |
| `-v` | konfiguracje wizualne w postaci rozwlekłej |

Pełny wydruk bez `-B` to ponad tysiąc wierszy rozszerzeń; szukaj w nim `renderer` i `version`.

## Oczekiwany wynik na tym serwerze

Platforma Surfaceless, sterownik `swrast`: EGL 1.5, renderer `llvmpipe (LLVM 21.1.8, 256 bits)`, OpenGL core 4.5 (GLSL 4.50), profil zgodności 4.5, OpenGL ES 3.2 (GLSL ES 3.20),
Mesa 26.0.8. Ten sam renderer wykorzystują `glslViewer`, WebGL w Chromium i render 3D bez ekranu. Vulkan programowy (lavapipe) ma wpis `lvp_icd.json` w `/usr/share/vulkan/icd.d`.

## Interpretacja

| Wynik | Znaczenie | Działanie |
|---|---|---|
| `llvmpipe` na platformie Surfaceless | środowisko graficzne działa | problem leży w konkretnym programie, nie w OpenGL |
| brak `llvmpipe`, wszędzie `eglInitialize failed` | zepsute środowisko Mesa | zgłoś administratorowi |
| `eglInitialize failed` tylko dla GBM i Wayland | brak karty i kompozytora | normalne na serwerze |
| WebGL w przeglądarce nie działa przy `llvmpipe` | problem przeglądarki | `chrome://gpu` w programie `chrome` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `eglinfo` · danaco-id-0548 · plik `references/interpretacja-wydruku.md`
