---
name: eglinfo
description: "eglinfo (Mesa 26.0.8) pokazuje, czy na serwerze bez ekranu i bez GPU działa programowy OpenGL, OpenGL ES i EGL (Mesa llvmpipe, platforma surfaceless): renderer, wersje API, limity tekstur i rozszerzenia. Używaj, gdy glslViewer, WebGL w Chromium albo render 3D bez ekranu nie renderuje i trzeba sprawdzić środowisko graficzne, gdy wydruk zawiera eglInitialize failed i trzeba rozstrzygnąć, czy to normalne, albo przy pytaniu, jaką wersję OpenGL i jaki limit tekstury ma render programowy. Paczka daje skrypt diagnoza-opengl.sh z werdyktem. Sam render shaderów do PNG robi glslViewer, diagnozę WebGL w przeglądarce chrome (chrome://gpu)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0548
  program: eglinfo
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "Mesa 26.0.8"
---

# eglinfo

`eglinfo` wypisuje, co potrafi EGL i OpenGL na danej platformie. Na serwerze nie ma karty graficznej, więc jedynym rendererem jest Mesa llvmpipe
(LLVM 21.1.8, 256 bit) na platformie Surfaceless: OpenGL 4.5 core, OpenGL ES 3.2, GLSL 4.50. To na nim opierają się `glslViewer`, WebGL w Chromium i render 3D
bez ekranu. Program nic nie renderuje; służy do rozstrzygnięcia, czy środowisko jest zdrowe.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `eglinfo` → `/danaco-nexus/danaco-programs/bin/eglinfo` (pakiet Mesa) |
| właściwa platforma | `-p surfaceless`; zmienna `EGL_PLATFORM=surfaceless` nie zawęża wydruku tej wersji |
| bez `-p` | GBM i Wayland kończą się `eglInitialize failed` (normalne), X11 daje ostrzeżenie DRI3 (nieszkodliwe) |
| renderer | `llvmpipe (LLVM 21.1.8, 256 bits)`, sterownik `swrast` |
| Vulkan | programowy lavapipe (`lvp_icd.json` w `/usr/share/vulkan/icd.d`) |

Kiedy co innego: sam render shadera do PNG — `glslViewer`; diagnoza WebGL w przeglądarce — `chrome` (strona `chrome://gpu`); informacje o procesorze i pamięci — `lshw`.

## Przepisy

### Szybka diagnoza z werdyktem

```bash przepis
$SKILL_DIR/scripts/diagnoza-opengl.sh
# oczekiwane: renderer: llvmpipe
# oczekiwane: OpenGL: 4.5 (Core Profile)
# oczekiwane: WYNIK: programowy OpenGL działa (llvmpipe)
```

Kod 0 oznacza, że działa llvmpipe; kod 1, że brak renderera programowego i środowisko wymaga naprawy.

### Podstawowy wydruk jednej platformy

```bash przepis
eglinfo -B -p surfaceless | grep -E "renderer|version"
# oczekiwane: OpenGL core profile renderer: llvmpipe
# oczekiwane: OpenGL ES profile version: OpenGL ES 3.2
```

### Wybrane API i limity

```bash przepis
eglinfo -B -p surfaceless -a gles | grep -c "ES profile renderer"
eglinfo -l -p surfaceless -a glcore | grep -w GL_MAX_TEXTURE_SIZE
# oczekiwane: 1
# oczekiwane: GL_MAX_TEXTURE_SIZE = 16384
```

`-a gl|glcore|gles` zawęża do jednego API, `-l` dopisuje limity (największa tekstura 16384 px, bufor tekstury 134 217 728 B).

### Szum, który nie jest awarią

```bash przepis
eglinfo -B 2>&1 | grep -c "eglInitialize failed" || true
# oczekiwane: 2
```

Dwa błędy (GBM i Wayland) to stan normalny serwera bez ekranu. Awarią jest dopiero brak `llvmpipe` w wydruku platformy Surfaceless.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| setki wierszy rozszerzeń | brak `-B` | `-B` i filtr `grep -E "renderer\|version"` |
| `eglInitialize failed` dla GBM i Wayland | brak karty i kompozytora | normalne; czytaj platformę Surfaceless |
| `EGL_PLATFORM=surfaceless` nic nie zmienia | ta wersja ignoruje zmienną przy wydruku | opcja `-p surfaceless` |
| `libEGL warning: DRI3 error` | platforma X11 bez sprzętu | nieszkodliwe |

Interpretacja wyników i tabela objawów: `references/interpretacja-wydruku.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/diagnoza-opengl.sh` | szybka diagnoza z werdyktem i kodem wyjścia |
| `references/interpretacja-wydruku.md` | platformy w wydruku, opcje, oczekiwany wynik, tabela interpretacji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `eglinfo` · danaco-id-0548 · plik `SKILL.md`
