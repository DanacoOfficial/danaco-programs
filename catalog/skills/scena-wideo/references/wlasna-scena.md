---
skill: scena-wideo
danaco-id: danaco-id-1168
program: scena-wideo
plik: references/wlasna-scena.md
temat: "Własna scena three.js dla scena-wideo: kontrakt strony, moduł nagranie.js, zasoby, pętla bez szwu, powtarzalność"
---

# Własna scena

## Kiedy czytać ten plik

Czytaj, gdy gotowe sceny paczki nie wystarczają: potrzebna jest własna bryła, model, tekstura, inny ruch albo inne efekty.

## Kontrakt strony

`scena-wideo` wymaga od strony dwóch rzeczy:

1. `window.uruchom = async (parametry) => {...}` — rysuje klatki, koduje je i zwraca obiekt
   `{ pliki: { "scena.mp4": "<base64>", "kadr.png": "data:image/png;base64,…" }, …metadane }`; każdy klucz `pliki`
   trafia do katalogu `-o`, pozostałe pola wychodzą jako wiersz JSON.
2. `window.gotowe = true` po zarejestrowaniu `uruchom`.

Parametry z `-p '{"klucz":wartość}'` przychodzą jako obiekt; to jedyny sposób, by z wiersza poleceń zmienić rozmiar,
czas i kolory (płótno `<canvas>` i zmienne sceny ustawiasz w kodzie na podstawie parametrów).

## Moduł `assets/nagranie.js`

| Funkcja | Zadanie |
|---|---|
| `przygotuj(par)` | tworzy renderer na płótnie `#c`, scenę z tłem, kamerę, kompozytor z poświatą i winietą; zwraca `{THREE, canvas, scena, kamera, kompozytor, sekundy, fps, W, H}` |
| `nagraj({canvas, klatka, sekundy, fps})` | woła `klatka(t, i, n)` dla każdej klatki, koduje do MP4 (H.264; WebM przy braku kodera) i zwraca obiekt dla `scena-wideo` |

Szkielet własnej sceny (obok niej leży skopiowany `nagranie.js`):

```js
import { przygotuj, nagraj } from "./nagranie.js";
window.uruchom = async (par = {}) => {
  const s = przygotuj(par), { THREE } = s;
  s.kamera.position.set(0, 0, 6);
  const bryla = new THREE.Mesh(new THREE.IcosahedronGeometry(1.5, 1),
    new THREE.MeshStandardMaterial({ color: par.kolor ?? "#8b7cf6", flatShading: true }));
  s.scena.add(bryla, new THREE.PointLight("#ffffff", 80), new THREE.AmbientLight("#ffffff", 0.4));
  const klatka = (t) => {
    bryla.rotation.y = (2 * Math.PI * t) / s.sekundy;
    s.kompozytor.render(1 / s.fps);
  };
  return nagraj({ canvas: s.canvas, klatka, sekundy: s.sekundy, fps: s.fps });
};
window.gotowe = true;
```

Strona potrzebuje importmapy z szablonu (`three`, `postprocessing`, `mediabunny` → `/node_modules/…`); skopiuj
nagłówek z `assets/scena-torus.html`.

## Pętla bez szwu

Film powtarzany w kółko nie może skakać na styku ostatniej i pierwszej klatki. Warunek: każda zmienna w czasie ma
okres będący całkowitym ułamkiem czasu filmu. Praktycznie:

- obrót: `kat = 2π · k · t / sekundy`, k całkowite;
- oscylacja: `sin(2π · k · t / sekundy + faza)`;
- przesuwana fala: faza `2π · t / sekundy` (jeden okres w filmie);
- ruchy jednokierunkowe (`t * 0.9`) nie zapętlają się; w pętli użyj tylko okresowych.

Sprawdzenie: `scripts/kontrola-petli.sh scena.mp4` porównuje różnicę ostatniej klatki od pierwszej ze zwykłym
krokiem między klatkami; `petla-ze-skokiem` oznacza, że któraś zmienna nie wraca do wartości początkowej.

## Zasoby w scenie

- Modele (`.glb`), tekstury i skrypty ładuj ścieżką względną do katalogu HTML (`fetch("./model.glb")`); serwer strony
  zna też `/node_modules/three/examples/jsm/…` (np. `GLTFLoader`) po dopisaniu do importmapy.
- Poczekaj na załadowanie zasobów przed `nagraj` (`await` na loaderze); render startuje od klatki 0 po wejściu w `nagraj`.
- Losowość rób generatorem z ziarnem (jak w `scena-czastki.html`), nie `Math.random`; wtedy każdy render jest taki sam.

## Efekty

`przygotuj` składa kompozytor z `BloomEffect` i `VignetteEffect`. Dodatkowe efekty z biblioteki `postprocessing` (np.
`ChromaticAberrationEffect`) dopisujesz do `EffectPass` w kopii `nagranie.js` albo tworzysz własny kompozytor w scenie.
Poświata podbija jasne elementy; jeśli scena ma tło jaśniejsze niż `#303030`, zmniejsz `poswiata` do 0,5–1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scena-wideo` · danaco-id-1168 · plik `references/wlasna-scena.md`
