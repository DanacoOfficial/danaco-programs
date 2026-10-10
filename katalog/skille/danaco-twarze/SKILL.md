---
name: danaco-twarze
description: "Interpreter Pythona środowiska twarzy z wagami z dysku, bez sieci, na CPU (danaco-twarze): GFPGAN 1.4 przywraca i powiększa rozmyte, zaszumione, archiwalne twarze z zachowaniem tożsamości, facexlib (RetinaFace) wykrywa twarze do wycięcia albo anonimizacji, Real-ESRGAN powiększa tło. Sięgaj po ten skill, gdy trzeba poprawić twarz na starym lub słabym zdjęciu, przygotować portret lub awatar, wyciąć twarze ze zdjęcia grupowego albo zamazać twarze przed publikacją, także na klatkach wideo. Powiększenie zdjęcia bez twarzy robi realesrgan, usunięcie tła rembg, zamiana twarzy i animacja należą do programów awatarów."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka ustawia TORCH_HOME i FACEXLIB_CACHE_DIR na katalog wag); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0098
  program: danaco-twarze
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "gfpgan 1.3.8, facexlib 0.3.0"
---

# danaco-twarze

`danaco-twarze` to nakładka uruchamiająca Pythona środowiska `/danaco-nexus/danaco-programs/obraz/twarze`
z katalogiem wag `/danaco-nexus/danaco-programs/modele/twarze` — dzięki niej GFPGAN i facexlib nie
próbują niczego pobierać. Pracujesz skryptami z `scripts/` albo własnym kodem (`danaco-twarze skrypt.py`,
`danaco-twarze -c "…"`). Tylko CPU: `nice -n 10`, `OMP_NUM_THREADS` najwyżej 8, jeden proces na wiele plików.

## Kiedy danaco-twarze, a kiedy inny program

| Zadanie | Program |
|---|---|
| poprawa twarzy na słabym, starym, rozmytym zdjęciu, portret, awatar | `danaco-twarze` (GFPGAN) |
| wykrycie, wycięcie albo zamazanie twarzy | `danaco-twarze` (facexlib) |
| powiększenie zdjęcia bez twarzy (produkt, krajobraz) | `realesrgan` |
| usunięcie tła | `rembg` (po przywróceniu twarzy, nie przed) |
| zamiana twarzy, animacja, synchronizacja ust | programy awatarów |
| CodeFormer | niedostępny: są wagi, nie ma kodu (`references/gfpgan-parametry.md`) |

## Przepisy

### Przywrócenie twarzy na portrecie i zdjęciu grupowym

```bash przepis
# limit: 300
export OMP_NUM_THREADS=8
danaco-twarze -c "import cv2, numpy as np; a = cv2.imread('$SKILL_DIR/assets/portret-slaby.jpg'); cv2.imwrite('grupa.png', np.hstack([a, a]))"
nice -n 10 danaco-twarze "$SKILL_DIR/scripts/przywroc-twarze.py" "$SKILL_DIR/assets/portret-slaby.jpg" grupa.png --twarze 2>/dev/null
ls wyniki | paste -sd' '
# oczekiwane: portret-slaby: twarzy 1
# oczekiwane: 512x512
# oczekiwane: grupa: twarzy 2
# oczekiwane: grupa.png grupa_twarz0.png grupa_twarz1.png portret-slaby.png portret-slaby_twarz0.png
```

Portret 256 px wychodzi jako 512×512 (`--upscale 2`); `--twarze` zapisuje każdą twarz osobno 512×512.

### Brak twarzy w kadrze

```bash przepis
# limit: 300
danaco-twarze -c "import cv2, numpy as np; cv2.imwrite('sciana.png', np.full((200, 200, 3), 200, np.uint8))"
nice -n 10 danaco-twarze "$SKILL_DIR/scripts/przywroc-twarze.py" sciana.png 2>/dev/null || echo "kod=$?"
# oczekiwane: sciana: twarzy 0
# oczekiwane: kod=2
```

Gdy detektor nic nie znajdzie, GFPGAN zwraca tylko powiększony obraz — kod 2 nie pozwala przyjąć go
za poprawione zdjęcie. Przyczyny: twarz za mała, obrócona, z profilu, zasłonięta.

### Anonimizacja twarzy przed publikacją

```bash przepis
# limit: 300
danaco-twarze -c "import cv2, numpy as np; a = cv2.imread('$SKILL_DIR/assets/portret-slaby.jpg'); cv2.imwrite('grupa.png', np.hstack([a, a]))"
nice -n 10 danaco-twarze "$SKILL_DIR/scripts/anonimizuj-twarze.py" grupa.png anonim.png --prostokat 2>/dev/null
danaco-twarze -c "import cv2; a = cv2.imread('anonim.png'); print('srodek twarzy', a[60, 112].tolist())"
# oczekiwane: twarzy: 2
# oczekiwane: srodek twarzy [128, 128, 128]
```

### Warianty siły i zestawienie do oceny

```bash przepis
# limit: 400
export OMP_NUM_THREADS=8
P="$SKILL_DIR/assets/portret-slaby.jpg"
nice -n 10 danaco-twarze "$SKILL_DIR/scripts/przywroc-twarze.py" "$P" --mieszanie 0.6 --wyjscie m06 2>/dev/null > /dev/null
nice -n 10 danaco-twarze "$SKILL_DIR/scripts/przywroc-twarze.py" "$P" --wyjscie m10 2>/dev/null > /dev/null
danaco-twarze "$SKILL_DIR/scripts/zestawienie.py" porownanie.jpg "$P" m06/portret-slaby.png m10/portret-slaby.png 2>/dev/null
# oczekiwane: zestawienie 1536x540
```

Zestawienie obejrzyj (oczy, zęby, granica twarzy z włosami) i przy zdjęciach rodzinnych daj klientowi
wybór wariantu — pełna siła potrafi zmienić rysy. Parametr `weight` GFPGAN v1.4 niczego nie zmienia,
dlatego siłę ustala mieszanie z oryginałem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Downloading: … detection_Resnet50_Final.pth`, błąd zapisu | interpreter środowiska bez nakładki (`python-twarze`) | zawsze `danaco-twarze` |
| `twarzy 0`, kod 2 | twarz za mała, obrócona, z profilu | przytnij i obróć kadr, `--srodkowa` dla portretu w tłumie |
| tło i ubranie nadal zaszumione | GFPGAN zmienia tylko twarz | `--tlo` (ok. 4–5 razy wolniej) albo osobne powiększenie całości |
| „plastikowa” albo obca twarz | pełna siła rekonstrukcji | `--mieszanie 0.5–0.7`, wybór z zestawienia |
| `Can't call numpy() on Tensor that requires grad` | facexlib bez `torch.no_grad()` | skrypt paczki albo `with torch.no_grad():` |
| `ModuleNotFoundError: codeformer` | brak kodu CodeFormer | GFPGAN |
| ostrzeżenia `torchvision … deprecated` | stare API w basicsr | nieszkodliwe; `2>/dev/null` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/przywroc-twarze.py` | przywrócenie twarzy na wielu zdjęciach jednym procesem: `--upscale`, `--tlo`, `--mieszanie`, `--twarze`, `--srodkowa`; kod 2 przy braku twarzy |
| `scripts/anonimizuj-twarze.py` | zamazanie albo zamalowanie twarzy z progiem pewności i marginesem; kod 2 przy braku twarzy |
| `scripts/zestawienie.py` | obrazy obok siebie z podpisami do oceny przed i po oraz wyboru wariantu |
| `assets/portret-slaby.jpg` | zaszumiony, rozmyty portret 256×256 do prób i przepisów |
| `references/gfpgan-parametry.md` | API GFPGANer i facexlib, modele na dysku, zgodność checkpointu, tło Real-ESRGAN, CodeFormer |
| `references/jakosc-i-ocena.md` | kolejność obróbki, siła rekonstrukcji, ocena wyniku, czasy na CPU, dane osobowe |
| `references/anonimizacja.md` | próg, margines, rozmycie a zamalowanie, kontrola wyniku, anonimizacja wideo |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-twarze` · danaco-id-0098 · plik `SKILL.md`
