---
skill: python-mitsuba
danaco-id: danaco-id-0029
program: python-mitsuba
plik: references/api-pitfalls.md
temat: "Pułapki API Mitsuby: leniwy render, asynchroniczny zapis, mi.traverse, błędy wejścia, scena XML"
---

# Pułapki API

**Kiedy czytać ten plik.** Sięgnij po niego, gdy mierzysz czas renderu, gdy kolejny krok potoku nie widzi pliku zapisanego przez `write_bitmap`, gdy chcesz zmieniać parametry sceny bez jej przeładowania albo gdy Mitsuba zgłasza błąd przy ładowaniu. Opisane zachowania sprawdzono 01.10.2026 w Mitsubie 3.9.1, wariant `llvm_ad_rgb`.

## A. Pułapka krytyczna: mi.render() jest leniwy

```python
t = time.time()
img = mi.render(scene)          # stoper zatrzymany tutaj jest zwodniczy
dt = time.time() - t
arr = np.array(img)             # prawdziwe obliczenia dzieją się dopiero tutaj
```

Dowód w jednym, wewnętrznie spójnym pomiarze: stoper zatrzymany zaraz po `mi.render()`, przed jakimkolwiek odczytem danych, dał 0,16–0,17 s niezależnie od ustawień. Przy `spp=16`, `spp=128` i `spp=512` (960×640) czas był taki sam, choć 512 to 32 razy więcej próbek, a zmiana rozdzielczości z 960×640 na 1920×1280 (4 razy więcej pikseli) też go nie ruszyła. Dla prawdziwych obliczeń jest to niemożliwe, więc `mi.render()` zwraca leniwy tensor `drjit`, którego zawartość w chwili zwrotu nie jest jeszcze policzona. Dla porównania scena tej samej klasy (512 spp, 960×640) zmierzona poprawnie, ze stoperem zatrzymanym po wymuszeniu ewaluacji przez `np.array(img).mean()` w mierzonej sekcji, dała 2,616 s, czyli rząd wielkości więcej.

**Wniosek:** każdy pomiar czasu renderu musi wymusić ewaluację wewnątrz mierzonego bloku: przez `np.array(img)`, `img.numpy()`, `dr.eval(img)` albo przez wywołanie `mi.util.write_bitmap(...)` przed zatrzymaniem stopera (tak robi przykład `przyklad-produkt.py` z rejestru i skrypt `produkt.py`). Pomiar samego `mi.render()` jest bezwartościowy i może zaniżyć czas nawet o rząd wielkości.

## B. Zapis pliku przez write_bitmap jest asynchroniczny

```python
mi.util.write_bitmap("wynik.png", img)
print(os.path.exists("wynik.png"))   # sprawdzone 6 ms po wywołaniu
```

Wynik próby: 6 ms po wywołaniu `write_bitmap` plik jeszcze nie istnieje na dysku (`os.path.exists` zwraca `False`), a dopiero po około sekundzie jest kompletny (152 809 B, stabilny rozmiar). Zapis jest realizowany w tle, a nie w linii wywołania.

**Wniosek:** jeśli kolejny krok (`magick`, `exiftool`, wysyłka) ma natychmiast przetworzyć plik zapisany przez `write_bitmap`, nie polegaj na nim w tym samym procesie Pythona bez opóźnienia. Najbezpieczniej zakończ proces Pythona (zakończenie procesu wymusza pełny zrzut na dysk) i dopiero potem z osobnego kroku powłoki operuj na pliku. W skrypcie jednorazowym wystarczy krótkie `time.sleep(1)` po ostatnim `write_bitmap`.

```bash przepis
# limit: 600
python-mitsuba "$SKILL_DIR/scripts/produkt.py" mat:#7C5CFF mat.png --spp 32 --szer 320 --wys 240
python-mitsuba -c "
from PIL import Image
obraz = Image.open('mat.png')
print('%dx%d %s' % (obraz.width, obraz.height, obraz.mode))
"
# oczekiwane: 320x240 RGB
```

Drugi krok działa w osobnym procesie, po zakończeniu pierwszego, więc plik jest kompletny; to właśnie zalecany wzorzec.

## C. Edycja parametrów bez przeładowania: mi.traverse

```python
params = mi.traverse(scene)
print(len(params.keys()))                              # ile parametrów ma scena
k = 'obj.bsdf.specular_reflectance.value'
params[k] = mi.Color3f(0.1, 0.9, 0.2)
params.update()
img2 = mi.render(scene)                                # render ze zmienionym kolorem
```

Scena z kulą, podłogą i dwoma światłami miała 38 parametrów dostępnych przez `traverse()`, między innymi `sensor.film.size`, `sensor.near_clip`, kolory i szorstkości materiałów. Zmiana koloru materiału `obj` (z `[0.49, 0.36, 1.0]` na zielony) i ponowny render bez przebudowy sceny zakończyły się poprawnie w 0,16 s, z nową średnią jasnością obrazu.

**Wniosek:** do iteracji nad wariantami tego samego ujęcia (seria packshotów w różnych kolorach) `mi.traverse()` z `params.update()` jest szybszy i czystszy niż budowanie sceny od nowa. Nazwa klucza zależy od nazw obiektów w Twojej scenie, więc najpierw wypisz `params.keys()`. Pamiętaj o liniowości kolorów (`references/materials-and-lighting.md`).

```bash przepis-bez-uruchomienia
# powód: klucz parametru zależy od nazw obiektów w scenie użytkownika (tu obj.bsdf.specular_reflectance.value)
python-mitsuba - <<'EOF'
import mitsuba as mi

mi.set_variant("llvm_ad_rgb")
scena = mi.load_file("scena.xml")
parametry = mi.traverse(scena)
print(list(parametry.keys()))
parametry["obj.bsdf.specular_reflectance.value"] = mi.Color3f(0.1, 0.9, 0.2)
parametry.update()
mi.util.write_bitmap("wariant.png", mi.render(scena))
EOF
```

## D. Błędy wejścia są natychmiastowe i jednoznaczne

- Brak pliku XML: `RuntimeError: … file does not exist!`.
- Zła nazwa wariantu: `ImportError: Requested an unsupported variant … The following variants are available: …` z listą wariantów.
- Wariant `cuda_*` bez GPU: `ImportError … CUDA backend hasn't been initialized`.

```bash przepis
{ python-mitsuba -c "import mitsuba as mi; mi.set_variant('nie_ma_takiego')" 2>&1 || true; } | grep -o 'unsupported variant' | sort -u
{ python-mitsuba -c "import mitsuba as mi; mi.set_variant('llvm_ad_rgb'); mi.load_file('brak.xml')" 2>&1 || true; } | grep -o 'does not exist' | sort -u
# oczekiwane: unsupported variant
# oczekiwane: does not exist
```

Oba polecenia kończą się błędem Pythona; konstrukcja `|| true` w nawiasach klamrowych pozwala zbadać komunikat, a blok kończy się kodem 0.

## E. Scena z pliku XML

`mi.load_file("scena.xml")` buduje ten sam model sceny co słownik. Jest przydatne, gdy scena pochodzi z eksportu (na przykład z dodatku Mitsuba dla Blendera). Ścieżki do tekstur i modeli w XML są liczone względem pliku XML. Przed `load_file` zawsze ustaw wariant.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-mitsuba` · danaco-id-0029 · plik `references/api-pitfalls.md`
